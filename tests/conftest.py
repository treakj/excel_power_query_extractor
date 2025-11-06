"""
Pytest configuration and shared fixtures for Excel Power Query Extractor tests.

This module provides common test fixtures, configuration, and utilities
used across all test modules.
"""

import asyncio
import pytest
import tempfile
import time
import json
import hashlib
from pathlib import Path
from typing import AsyncGenerator, Generator, Dict, List, Any
from unittest.mock import Mock, AsyncMock, MagicMock
from datetime import datetime, timedelta
import io
import zipfile

from excel_pq_extractor.core.orchestrator import OrchestrationManager
from excel_pq_extractor.utils.config import ConfigurationManager
from excel_pq_extractor.core.models import (
    FileInput, ExcelMetadata, PowerQueryConnection, MCodeAST, 
    SecurityFinding, DependencyGraph, ConsolidatedReport,
    ProcessingOptions, ProcessingResult, SecurityReport
)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_config() -> AsyncGenerator[ConfigurationManager, None]:
    """Test configuration fixture with testing environment settings."""
    config_manager = ConfigurationManager()
    
    # Override with test-specific settings
    await config_manager.initialize("testing")
    
    # Set test-specific overrides
    config_manager.set("processing.max_file_size_mb", 10)
    config_manager.set("processing.max_memory_mb", 512)
    config_manager.set("processing.timeout_seconds", 60)
    config_manager.set("logging.level", "DEBUG")
    config_manager.set("caching.enabled", False)  # Disable caching in tests
    
    yield config_manager


@pytest.fixture
async def orchestrator(test_config: ConfigurationManager) -> AsyncGenerator[OrchestrationManager, None]:
    """Orchestrator fixture for integration tests."""
    orchestrator = OrchestrationManager(test_config)
    await orchestrator.initialize()
    
    yield orchestrator
    
    await orchestrator.cleanup()


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Temporary directory fixture for test files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def test_data_dir(temp_dir: Path) -> Path:
    """Create a test data directory with structured test files."""
    data_dir = temp_dir / "test_data"
    data_dir.mkdir(exist_ok=True)
    
    # Create subdirectories for different test scenarios
    (data_dir / "excel_files").mkdir()
    (data_dir / "m_code_samples").mkdir()
    (data_dir / "security_patterns").mkdir()
    (data_dir / "performance_data").mkdir()
    (data_dir / "mock_outputs").mkdir()
    
    return data_dir


@pytest.fixture
def sample_excel_files(test_data_dir: Path) -> Dict[str, Path]:
    """Sample Excel files for testing with realistic content."""
    files = {}
    excel_dir = test_data_dir / "excel_files"
    
    # Create different types of Excel files for testing
    file_configs = [
        ("simple", ".xlsx", 1024, False),
        ("complex", ".xlsm", 5120, True),
        ("large", ".xlsb", 10240, False),
        ("encrypted", ".xlsx", 2048, False),
        ("with_queries", ".xlsx", 3072, True),
        ("corrupted", ".xlsx", 512, False),
        ("empty", ".xlsx", 256, False),
        ("performance_test", ".xlsx", 51200, True)  # 50MB file
    ]
    
    for name, suffix, size, has_queries in file_configs:
        file_path = excel_dir / f"{name}_powerquery{suffix}"
        
        # Create a more realistic Excel file structure
        content = ExcelFileGenerator.create_mock_excel_content(
            size=size, 
            has_power_queries=has_queries,
            is_corrupted=(name == "corrupted")
        )
        file_path.write_bytes(content)
        files[name] = file_path
    
    return files


@pytest.fixture
def sample_m_code() -> Dict[str, str]:
    """Comprehensive sample M language code for testing."""
    return {
        "simple_table": '''
            let
                Source = Excel.CurrentWorkbook(){[Name="Table1"]}[Content],
                #"Changed Type" = Table.TransformColumnTypes(Source,{{"Column1", type text}})
            in
                #"Changed Type"
        ''',
        
        "web_source": '''
            let
                Source = Web.Contents("https://api.example.com/data"),
                #"Imported JSON" = Json.Document(Source),
                #"Converted to Table" = Table.FromRecords({#"Imported JSON"})
            in
                #"Converted to Table"
        ''',
        
        "file_source": '''
            let
                Source = Csv.Document(File.Contents("C:\\Data\\sales.csv"),[Delimiter=",", Columns=3, Encoding=1252, QuoteStyle=QuoteStyle.None]),
                #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
            in
                #"Promoted Headers"
        ''',
        
        "with_parameters": '''
            let
                StartDate = #date(2023, 1, 1),
                EndDate = #date(2023, 12, 31),
                Source = Excel.CurrentWorkbook(){[Name="Sales"]}[Content],
                #"Filtered Rows" = Table.SelectRows(Source, each [Date] >= StartDate and [Date] <= EndDate)
            in
                #"Filtered Rows"
        ''',
        
        "complex_transformations": '''
            let
                Source = Sql.Database("localhost", "AdventureWorks"),
                dbo_Product = Source{[Schema="dbo",Item="Product"]}[Data],
                #"Filtered Rows" = Table.SelectRows(dbo_Product, each [ListPrice] > 100),
                #"Added Custom" = Table.AddColumn(#"Filtered Rows", "PriceCategory", 
                    each if [ListPrice] > 1000 then "Premium" 
                         else if [ListPrice] > 500 then "Standard" 
                         else "Budget"),
                #"Grouped Rows" = Table.Group(#"Added Custom", {"PriceCategory"}, 
                    {{"Count", each Table.RowCount(_), Int64.Type},
                     {"AvgPrice", each List.Average([ListPrice]), type number}}),
                #"Sorted Rows" = Table.Sort(#"Grouped Rows",{{"AvgPrice", Order.Descending}})
            in
                #"Sorted Rows"
        ''',
        
        "with_functions": '''
            section Section1;
            
            shared MyCustomFunction = (input as text) => 
                let
                    cleaned = Text.Trim(input),
                    result = if Text.Length(cleaned) > 0 then cleaned else "Empty"
                in
                    result;
            
            let
                Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
                #"Applied Function" = Table.TransformColumns(Source, 
                    {{"TextColumn", each MyCustomFunction(_)}})
            in
                #"Applied Function"
        ''',
        
        "error_handling": '''
            let
                Source = try Excel.Workbook(File.Contents("C:\\MayNotExist.xlsx")) 
                         otherwise #table({"Error"}, {{"File not found"}}),
                SafeData = try Table.PromoteHeaders(Source) 
                          otherwise Source,
                Result = if Table.RowCount(SafeData) > 0 then SafeData 
                        else #table({"Message"}, {{"No data available"}})
            in
                Result
        ''',
        
        "security_vulnerable": '''
            let
                // This contains security vulnerabilities for testing
                ConnectionString = "Server=localhost;Database=TestDB;User Id=admin;Password=password123;",
                Source = Sql.Database("localhost", "TestDB", [Query="SELECT * FROM Users WHERE Password = 'hardcoded'"]),
                ApiKey = "sk-1234567890abcdef",
                WebSource = Web.Contents("https://api.example.com/data?key=" & ApiKey),
                FilePath = "C:\\Users\\Administrator\\Documents\\sensitive_data.xlsx"
            in
                Source
        ''',
        
        "circular_dependency_a": '''
            let
                Source = CircularDependencyB,
                Result = Table.AddColumn(Source, "FromA", each "A")
            in
                Result
        ''',
        
        "circular_dependency_b": '''
            let
                Source = CircularDependencyA,
                Result = Table.AddColumn(Source, "FromB", each "B")
            in
                Result
        '''
    }


@pytest.fixture
def mock_power_query_connections() -> List[PowerQueryConnection]:
    """Mock Power Query connections for testing."""
    return [
        PowerQueryConnection(
            connection_id="Query1",
            name="Sales Data",
            description="Monthly sales data from Excel table",
            connection_type="table",
            source_info={"table_name": "Sales", "worksheet": "Data"},
            last_refresh=datetime(2023, 12, 1, 10, 30),
            refresh_status="success",
            m_code_raw='''
                let
                    Source = Excel.CurrentWorkbook(){[Name="Sales"]}[Content],
                    #"Changed Type" = Table.TransformColumnTypes(Source,{{"Amount", type number}})
                in
                    #"Changed Type"
            '''
        ),
        
        PowerQueryConnection(
            connection_id="Query2", 
            name="Customer Data",
            description="Customer information from web API",
            connection_type="web",
            source_info={"url": "https://api.example.com/customers"},
            last_refresh=datetime(2023, 12, 1, 11, 0),
            refresh_status="success",
            m_code_raw='''
                let
                    Source = Web.Contents("https://api.example.com/customers"),
                    #"Imported JSON" = Json.Document(Source)
                in
                    #"Imported JSON"
            '''
        ),
        
        PowerQueryConnection(
            connection_id="Query3",
            name="Database Connection",
            description="SQL Server database connection",
            connection_type="database",
            source_info={"server": "localhost", "database": "TestDB"},
            last_refresh=datetime(2023, 12, 1, 12, 0),
            refresh_status="success",
            m_code_raw='''
                let
                    Source = Sql.Database("localhost", "TestDB"),
                    Table1 = Source{[Schema="dbo",Item="Products"]}[Data]
                in
                    Table1
            '''
        )
    ]


@pytest.fixture
def mock_security_findings() -> List[SecurityFinding]:
    """Mock security findings for testing."""
    return [
        SecurityFinding(
            finding_id="SEC001",
            severity="high",
            category="credentials",
            description="Hardcoded password detected in connection string",
            location="Query: DatabaseConnection",
            recommendation="Use secure credential storage instead of hardcoded passwords",
            confidence=0.95,
            pattern_matched="Password=.*"
        ),
        
        SecurityFinding(
            finding_id="SEC002",
            severity="medium", 
            category="hardcoded_paths",
            description="Hardcoded file path detected",
            location="Query: FileSource",
            recommendation="Use relative paths or configuration-based paths",
            confidence=0.85,
            pattern_matched="C:\\\\.*"
        ),
        
        SecurityFinding(
            finding_id="SEC003",
            severity="critical",
            category="api_keys",
            description="API key exposed in query",
            location="Query: WebSource",
            recommendation="Store API keys in secure configuration",
            confidence=0.98,
            pattern_matched="sk-[a-zA-Z0-9]+"
        )
    ]


@pytest.fixture
def mock_dependency_graph() -> DependencyGraph:
    """Mock dependency graph for testing."""
    graph = DependencyGraph()
    
    # Add nodes
    nodes = ["SourceData", "ProcessedData", "Summary", "Report"]
    for node in nodes:
        graph.add_node(node)
    
    # Add edges (dependencies)
    graph.add_edge("ProcessedData", "SourceData", "reference")
    graph.add_edge("Summary", "ProcessedData", "reference")
    graph.add_edge("Report", "Summary", "reference")
    graph.add_edge("Report", "SourceData", "reference")
    
    # Set root and leaf queries
    graph.root_queries = ["SourceData"]
    graph.leaf_queries = ["Report"]
    
    # Set depth levels
    graph.depth_levels = {
        "SourceData": 0,
        "ProcessedData": 1,
        "Summary": 2,
        "Report": 3
    }
    
    return graph


@pytest.fixture
def mock_excel_metadata(temp_dir: Path) -> ExcelMetadata:
    """Mock Excel metadata for testing."""
    test_file = temp_dir / "test.xlsx"
    test_file.write_bytes(b"PK\x03\x04")  # Minimal ZIP header
    
    file_input = FileInput(
        file_path=test_file,
        file_size=1024,
        file_type=".xlsx",
        checksum="abc123def456",
        timestamp=datetime.now()
    )
    
    return ExcelMetadata(
        file_info=file_input,
        workbook_properties={"title": "Test Workbook", "subject": "Testing"},
        worksheet_count=3,
        worksheet_names=["Sheet1", "Data", "Summary"],
        has_macros=False,
        has_external_connections=True,
        creation_date=datetime(2023, 1, 1),
        last_modified=datetime(2023, 12, 1),
        author="Test User",
        application="Microsoft Excel"
    )


@pytest.fixture
def mock_processing_options() -> ProcessingOptions:
    """Mock processing options for testing."""
    return ProcessingOptions(
        include_security_scan=True,
        include_dependency_analysis=True,
        include_performance_analysis=True,
        output_formats=["json", "html"],
        max_file_size_mb=50,
        timeout_seconds=300,
        enable_caching=False
    )


# Test markers for different test categories
pytestmark = [
    pytest.mark.asyncio,
]


# Custom test utilities
class TestHelpers:
    """Helper utilities for tests."""
    
    @staticmethod
    def create_test_excel_file(file_path: Path, with_power_query: bool = True, size_kb: int = 1) -> None:
        """Create a test Excel file with optional Power Query content."""
        content = ExcelFileGenerator.create_mock_excel_content(
            size=size_kb * 1024,
            has_power_queries=with_power_query
        )
        file_path.write_bytes(content)
    
    @staticmethod
    def assert_valid_m_code(m_code: str) -> None:
        """Assert that M code has valid basic structure."""
        assert "let" in m_code.lower()
        assert "in" in m_code.lower()
    
    @staticmethod
    def assert_valid_json_report(report_data: dict) -> None:
        """Assert that a JSON report has required structure."""
        required_keys = ["metadata", "queries", "statistics", "generation_timestamp"]
        for key in required_keys:
            assert key in report_data, f"Missing required key: {key}"
    
    @staticmethod
    def create_mock_ast(connection_id: str, m_code: str) -> MCodeAST:
        """Create a mock AST for testing."""
        return MCodeAST(
            connection_id=connection_id,
            raw_code=m_code,
            parsed_tree={"mock": True},
            variables=["Source", "Result"],
            functions_used=["Table.SelectRows", "Table.AddColumn"],
            data_sources=["Excel"],
            parameters=[],
            steps=[]
        )
    
    @staticmethod
    def create_mock_security_report(findings: List[SecurityFinding]) -> SecurityReport:
        """Create a mock security report."""
        risk_score = sum(
            {"low": 1, "medium": 3, "high": 7, "critical": 10}.get(f.severity, 0) 
            for f in findings
        ) / len(findings) if findings else 0
        
        return SecurityReport(
            findings=findings,
            risk_score=min(risk_score, 10.0),
            scan_timestamp=datetime.now(),
            patterns_used=["credentials", "hardcoded_paths", "api_keys"]
        )
    
    @staticmethod
    def assert_performance_within_limits(execution_time: float, memory_mb: float, 
                                       max_time: float = 5.0, max_memory: float = 100.0) -> None:
        """Assert that performance metrics are within acceptable limits."""
        assert execution_time <= max_time, f"Execution time {execution_time}s exceeds limit {max_time}s"
        assert memory_mb <= max_memory, f"Memory usage {memory_mb}MB exceeds limit {max_memory}MB"
    
    @staticmethod
    def create_large_m_code(size_kb: int = 10) -> str:
        """Create large M code for performance testing."""
        steps = []
        for i in range(1, (size_kb * 1024) // 100):  # Approximate size
            prev = f"Step{i-1}" if i > 1 else "Source"
            steps.append(f'Step{i} = Table.AddColumn({prev}, "Column{i}", each "Value{i}")')

        steps_joined = ",\n            ".join(steps)
        return f'''
        let
            Source = Excel.CurrentWorkbook(){{[Name="Table1"]}}[Content],
            {steps_joined},
            Result = Step{len(steps)}
        in
            Result
        '''


class ExcelFileGenerator:
    """Utility class for generating mock Excel files."""
    
    @staticmethod
    def create_mock_excel_content(size: int, has_power_queries: bool = False, 
                                is_corrupted: bool = False) -> bytes:
        """Create mock Excel file content."""
        if is_corrupted:
            return b"corrupted_content_not_valid_zip"
        
        # Create a minimal ZIP structure that mimics Excel format
        buffer = io.BytesIO()
        
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            # Add basic Excel structure
            zf.writestr('[Content_Types].xml', ExcelFileGenerator._content_types_xml())
            zf.writestr('_rels/.rels', ExcelFileGenerator._rels_xml())
            zf.writestr('xl/workbook.xml', ExcelFileGenerator._workbook_xml(has_power_queries))
            zf.writestr('xl/worksheets/sheet1.xml', ExcelFileGenerator._worksheet_xml())
            
            if has_power_queries:
                zf.writestr('xl/queryTables/queryTable1.xml', ExcelFileGenerator._query_table_xml())
                zf.writestr('xl/connections.xml', ExcelFileGenerator._connections_xml())
            
            # Pad to desired size
            padding_size = max(0, size - buffer.tell())
            if padding_size > 0:
                zf.writestr('xl/padding.txt', 'x' * padding_size)
        
        return buffer.getvalue()
    
    @staticmethod
    def _content_types_xml() -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>
    <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
</Types>'''
    
    @staticmethod
    def _rels_xml() -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>'''
    
    @staticmethod
    def _workbook_xml(has_power_queries: bool) -> str:
        connections = '''
        <connections>
            <connection id="1" name="Query - Table1" type="5" refreshedVersion="3" background="1">
                <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=Table1"/>
            </connection>
        </connections>''' if has_power_queries else ''
        
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheets>
        <sheet name="Sheet1" sheetId="1" r:id="rId1"/>
    </sheets>
    {connections}
</workbook>'''
    
    @staticmethod
    def _worksheet_xml() -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheetData>
        <row r="1">
            <c r="A1" t="inlineStr"><is><t>Test Data</t></is></c>
        </row>
    </sheetData>
</worksheet>'''
    
    @staticmethod
    def _query_table_xml() -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<queryTable xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <queryTableRefresh preserveFormatting="1" fieldIdWrapped="0" headersInFirstResultRow="1" backgroundQuery="1" firstBackgroundRefresh="0" refreshOnLoad="0" growShrinkType="insertDelete" sourceConnectionId="1" sourceDataFile="connections.xml"/>
</queryTable>'''
    
    @staticmethod
    def _connections_xml() -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<connections xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <connection id="1" name="Query - Table1" type="5" refreshedVersion="3" background="1">
        <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=Table1"/>
    </connection>
</connections>'''


@pytest.fixture
def test_helpers() -> TestHelpers:
    """Test helper utilities fixture."""
    return TestHelpers()


# Performance monitoring fixtures
@pytest.fixture
def performance_monitor():
    """Performance monitoring fixture."""
    import psutil
    import time
    
    class PerformanceMonitor:
        def __init__(self):
            self.start_time = None
            self.start_memory = None
            self.process = psutil.Process()
        
        def start(self):
            self.start_time = time.time()
            self.start_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        
        def stop(self):
            end_time = time.time()
            end_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            
            return {
                'execution_time': end_time - self.start_time,
                'memory_used': end_memory - self.start_memory,
                'peak_memory': end_memory
            }
    
    return PerformanceMonitor()


# Mock factories for complex objects
@pytest.fixture
def mock_factories():
    """Factory functions for creating mock objects."""
    
    class MockFactories:
        @staticmethod
        def create_consolidated_report(
            num_queries: int = 3,
            has_security_issues: bool = True,
            has_dependencies: bool = True
        ) -> ConsolidatedReport:
            """Create a mock consolidated report."""
            # This would be implemented with proper mock data
            pass
        
        @staticmethod
        def create_processing_result(
            success: bool = True,
            processing_time: float = 1.5
        ) -> ProcessingResult:
            """Create a mock processing result."""
            pass
    
    return MockFactories()