"""
Comprehensive unit tests for core data models.

This module tests all core data models including validation, serialization,
and business logic methods.
"""

import pytest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import tempfile
import json

from excel_pq_extractor.core.models import (
    FileType, ConnectionType, SecuritySeverity, ProcessingStatus,
    FileInput, ExcelMetadata, PowerQueryConnection, MCodeFunction,
    MCodeStep, MCodeAST, QueryDependency, DependencyGraph,
    SecurityPattern, SecurityFinding, SecurityReport, ProcessingOptions,
    ProcessingResult, ConsolidatedReport, PerformanceMetric, HealthCheck,
    AuditEvent
)
from excel_pq_extractor.core.exceptions import ValidationError


class TestEnums:
    """Test enum classes."""
    
    def test_file_type_enum(self):
        """Test FileType enum values."""
        assert FileType.XLSX == ".xlsx"
        assert FileType.XLSM == ".xlsm"
        assert FileType.XLSB == ".xlsb"
        
        # Test all values are valid
        valid_types = [FileType.XLSX, FileType.XLSM, FileType.XLSB]
        assert len(valid_types) == 3
    
    def test_connection_type_enum(self):
        """Test ConnectionType enum values."""
        assert ConnectionType.TABLE == "table"
        assert ConnectionType.FUNCTION == "function"
        assert ConnectionType.PARAMETER == "parameter"
        assert ConnectionType.QUERY == "query"
        assert ConnectionType.OTHER == "other"
    
    def test_security_severity_enum(self):
        """Test SecuritySeverity enum values."""
        assert SecuritySeverity.LOW == "low"
        assert SecuritySeverity.MEDIUM == "medium"
        assert SecuritySeverity.HIGH == "high"
        assert SecuritySeverity.CRITICAL == "critical"
    
    def test_processing_status_enum(self):
        """Test ProcessingStatus enum values."""
        assert ProcessingStatus.PENDING == "pending"
        assert ProcessingStatus.PROCESSING == "processing"
        assert ProcessingStatus.COMPLETED == "completed"
        assert ProcessingStatus.FAILED == "failed"
        assert ProcessingStatus.CANCELLED == "cancelled"


class TestFileInput:
    """Test FileInput dataclass."""
    
    def test_file_input_creation(self, temp_dir):
        """Test FileInput creation with valid data."""
        test_file = temp_dir / "test.xlsx"
        test_file.write_bytes(b"test content")
        
        file_input = FileInput(
            file_path=test_file,
            file_size=1024,
            file_type=".xlsx",
            checksum="abc123",
            timestamp=datetime.now()
        )
        
        assert file_input.file_path == test_file
        assert file_input.file_size == 1024
        assert file_input.file_type == ".xlsx"
        assert file_input.checksum == "abc123"
        assert isinstance(file_input.timestamp, datetime)
    
    def test_file_input_nonexistent_file(self, temp_dir):
        """Test FileInput with non-existent file raises error."""
        nonexistent_file = temp_dir / "nonexistent.xlsx"
        
        with pytest.raises(FileNotFoundError):
            FileInput(
                file_path=nonexistent_file,
                file_size=1024,
                file_type=".xlsx",
                checksum="abc123",
                timestamp=datetime.now()
            )
    
    def test_file_input_invalid_type(self, temp_dir):
        """Test FileInput with invalid file type raises error."""
        test_file = temp_dir / "test.txt"
        test_file.write_bytes(b"test content")
        
        with pytest.raises(ValueError, match="Unsupported file type"):
            FileInput(
                file_path=test_file,
                file_size=1024,
                file_type=".txt",
                checksum="abc123",
                timestamp=datetime.now()
            )


class TestExcelMetadata:
    """Test ExcelMetadata model."""
    
    def test_excel_metadata_creation(self, temp_dir):
        """Test ExcelMetadata creation with valid data."""
        test_file = temp_dir / "test.xlsx"
        test_file.write_bytes(b"test content")
        
        file_input = FileInput(
            file_path=test_file,
            file_size=1024,
            file_type=".xlsx",
            checksum="abc123",
            timestamp=datetime.now()
        )
        
        metadata = ExcelMetadata(
            file_info=file_input,
            workbook_properties={"title": "Test Workbook"},
            worksheet_count=3,
            worksheet_names=["Sheet1", "Sheet2", "Sheet3"],
            has_macros=True,
            has_external_connections=True,
            creation_date=datetime(2023, 1, 1),
            last_modified=datetime(2023, 12, 1),
            author="Test Author",
            application="Microsoft Excel"
        )
        
        assert metadata.file_info == file_input
        assert metadata.workbook_properties["title"] == "Test Workbook"
        assert metadata.worksheet_count == 3
        assert len(metadata.worksheet_names) == 3
        assert metadata.has_macros is True
        assert metadata.has_external_connections is True
        assert metadata.author == "Test Author"
    
    def test_excel_metadata_defaults(self, temp_dir):
        """Test ExcelMetadata with default values."""
        test_file = temp_dir / "test.xlsx"
        test_file.write_bytes(b"test content")
        
        file_input = FileInput(
            file_path=test_file,
            file_size=1024,
            file_type=".xlsx",
            checksum="abc123",
            timestamp=datetime.now()
        )
        
        metadata = ExcelMetadata(file_info=file_input)
        
        assert metadata.workbook_properties == {}
        assert metadata.worksheet_count == 0
        assert metadata.worksheet_names == []
        assert metadata.has_macros is False
        assert metadata.has_external_connections is False
        assert metadata.creation_date is None
        assert metadata.author is None


class TestPowerQueryConnection:
    """Test PowerQueryConnection dataclass."""
    
    def test_connection_creation(self):
        """Test PowerQueryConnection creation with valid data."""
        connection = PowerQueryConnection(
            connection_id="conn_001",
            name="Test Connection",
            description="Test description",
            connection_type=ConnectionType.TABLE.value,
            source_info={"table": "TestTable"},
            last_refresh=datetime.now(),
            refresh_status="success",
            m_code_raw="let Source = Table1 in Source"
        )
        
        assert connection.connection_id == "conn_001"
        assert connection.name == "Test Connection"
        assert connection.description == "Test description"
        assert connection.connection_type == "table"
        assert connection.source_info["table"] == "TestTable"
        assert connection.refresh_status == "success"
        assert "let" in connection.m_code_raw
    
    def test_connection_empty_id_raises_error(self):
        """Test that empty connection ID raises error."""
        with pytest.raises(ValueError, match="Connection ID cannot be empty"):
            PowerQueryConnection(
                connection_id="",
                name="Test Connection"
            )
    
    def test_connection_empty_name_raises_error(self):
        """Test that empty connection name raises error."""
        with pytest.raises(ValueError, match="Connection name cannot be empty"):
            PowerQueryConnection(
                connection_id="conn_001",
                name=""
            )
    
    def test_connection_defaults(self):
        """Test PowerQueryConnection with default values."""
        connection = PowerQueryConnection(
            connection_id="conn_001",
            name="Test Connection"
        )
        
        assert connection.description is None
        assert connection.connection_type == ConnectionType.QUERY.value
        assert connection.source_info == {}
        assert connection.last_refresh is None
        assert connection.refresh_status == "unknown"
        assert connection.m_code_raw == ""


class TestMCodeModels:
    """Test M code related models."""
    
    def test_mcode_function_creation(self):
        """Test MCodeFunction creation."""
        function = MCodeFunction(
            name="Table.SelectRows",
            parameters=["table", "condition"],
            return_type="table",
            description="Filters table rows",
            is_custom=False
        )
        
        assert function.name == "Table.SelectRows"
        assert len(function.parameters) == 2
        assert function.return_type == "table"
        assert function.is_custom is False
    
    def test_mcode_step_creation(self):
        """Test MCodeStep creation."""
        step = MCodeStep(
            step_name="FilteredRows",
            expression="Table.SelectRows(Source, each [Value] > 0)",
            depends_on=["Source"],
            step_type="filter"
        )
        
        assert step.step_name == "FilteredRows"
        assert "Table.SelectRows" in step.expression
        assert "Source" in step.depends_on
        assert step.step_type == "filter"
    
    def test_mcode_ast_creation(self):
        """Test MCodeAST creation."""
        ast = MCodeAST(
            connection_id="conn_001",
            raw_code="let Source = Table1 in Source",
            parsed_tree={"type": "let_expression"},
            variables=["Source"],
            functions_used=["Table.SelectRows"],
            data_sources=["Excel"],
            parameters=["StartDate"],
            steps=[{"name": "Source", "type": "source"}]
        )
        
        assert ast.connection_id == "conn_001"
        assert "let" in ast.raw_code
        assert ast.parsed_tree["type"] == "let_expression"
        assert "Source" in ast.variables
        assert "Table.SelectRows" in ast.functions_used
        assert "Excel" in ast.data_sources
    
    def test_mcode_ast_empty_connection_id_raises_error(self):
        """Test that empty connection ID raises error."""
        with pytest.raises(ValueError, match="Connection ID cannot be empty"):
            MCodeAST(
                connection_id="",
                raw_code="let Source = Table1 in Source"
            )


class TestDependencyModels:
    """Test dependency-related models."""
    
    def test_query_dependency_creation(self):
        """Test QueryDependency creation."""
        dependency = QueryDependency(
            source_query="Query1",
            target_query="Query2",
            dependency_type="reference",
            strength=0.8
        )
        
        assert dependency.source_query == "Query1"
        assert dependency.target_query == "Query2"
        assert dependency.dependency_type == "reference"
        assert dependency.strength == 0.8
    
    def test_query_dependency_strength_validation(self):
        """Test QueryDependency strength validation."""
        # Valid strength values
        QueryDependency(source_query="Q1", target_query="Q2", strength=0.0)
        QueryDependency(source_query="Q1", target_query="Q2", strength=1.0)
        QueryDependency(source_query="Q1", target_query="Q2", strength=0.5)
        
        # Invalid strength values should be handled by Pydantic
        with pytest.raises(ValueError):
            QueryDependency(source_query="Q1", target_query="Q2", strength=-0.1)
        
        with pytest.raises(ValueError):
            QueryDependency(source_query="Q1", target_query="Q2", strength=1.1)
    
    def test_dependency_graph_creation(self):
        """Test DependencyGraph creation and methods."""
        graph = DependencyGraph()
        
        # Test initial state
        assert graph.nodes == []
        assert graph.edges == []
        assert graph.cycles == []
        assert graph.root_queries == []
        assert graph.leaf_queries == []
        assert graph.depth_levels == {}
        
        # Test adding nodes
        graph.add_node("Query1")
        graph.add_node("Query2")
        assert len(graph.nodes) == 2
        assert "Query1" in graph.nodes
        assert "Query2" in graph.nodes
        
        # Test adding duplicate node
        graph.add_node("Query1")
        assert len(graph.nodes) == 2  # Should not duplicate
        
        # Test adding edges
        graph.add_edge("Query1", "Query2", "reference")
        assert len(graph.edges) == 1
        assert graph.edges[0].source_query == "Query1"
        assert graph.edges[0].target_query == "Query2"
        assert graph.edges[0].dependency_type == "reference"
        
        # Adding edge should also add nodes if they don't exist
        graph.add_edge("Query3", "Query4", "reference")
        assert len(graph.nodes) == 4
        assert "Query3" in graph.nodes
        assert "Query4" in graph.nodes


class TestSecurityModels:
    """Test security-related models."""
    
    def test_security_pattern_creation(self):
        """Test SecurityPattern creation."""
        pattern = SecurityPattern(
            pattern_id="PAT001",
            name="Hardcoded Password",
            regex_pattern=r"password\s*=\s*['\"][^'\"]+['\"]",
            severity=SecuritySeverity.HIGH,
            category="credentials",
            description="Detects hardcoded passwords",
            recommendation="Use secure credential storage"
        )
        
        assert pattern.pattern_id == "PAT001"
        assert pattern.name == "Hardcoded Password"
        assert pattern.severity == SecuritySeverity.HIGH
        assert pattern.category == "credentials"
    
    def test_security_finding_creation(self):
        """Test SecurityFinding creation."""
        finding = SecurityFinding(
            finding_id="SEC001",
            severity="high",
            category="credentials",
            description="Hardcoded password detected",
            location="Query: TestQuery",
            recommendation="Use secure storage",
            pattern_matched="password=.*",
            confidence=0.95
        )
        
        assert finding.finding_id == "SEC001"
        assert finding.severity == "high"
        assert finding.category == "credentials"
        assert finding.confidence == 0.95
    
    def test_security_finding_invalid_severity(self):
        """Test SecurityFinding with invalid severity."""
        with pytest.raises(ValueError, match="Invalid severity"):
            SecurityFinding(
                finding_id="SEC001",
                severity="invalid",
                category="credentials",
                description="Test",
                location="Test",
                recommendation="Test"
            )
    
    def test_security_finding_invalid_confidence(self):
        """Test SecurityFinding with invalid confidence."""
        with pytest.raises(ValueError, match="Confidence must be between 0.0 and 1.0"):
            SecurityFinding(
                finding_id="SEC001",
                severity="high",
                category="credentials",
                description="Test",
                location="Test",
                recommendation="Test",
                confidence=1.5
            )
    
    def test_security_report_creation(self):
        """Test SecurityReport creation."""
        findings = [
            SecurityFinding(
                finding_id="SEC001",
                severity="high",
                category="credentials",
                description="Test finding",
                location="Test location",
                recommendation="Test recommendation"
            )
        ]
        
        report = SecurityReport(
            findings=findings,
            risk_score=7.5,
            scan_timestamp=datetime.now(),
            patterns_used=["credentials", "api_keys"]
        )
        
        assert len(report.findings) == 1
        assert report.risk_score == 7.5
        assert isinstance(report.scan_timestamp, datetime)
        assert "credentials" in report.patterns_used
    
    def test_security_report_risk_score_validation(self):
        """Test SecurityReport risk score validation."""
        # Valid risk scores
        SecurityReport(risk_score=0.0)
        SecurityReport(risk_score=10.0)
        SecurityReport(risk_score=5.5)
        
        # Invalid risk scores
        with pytest.raises(ValueError, match="Risk score must be between 0.0 and 10.0"):
            SecurityReport(risk_score=-0.1)
        
        with pytest.raises(ValueError, match="Risk score must be between 0.0 and 10.0"):
            SecurityReport(risk_score=10.1)


class TestProcessingModels:
    """Test processing-related models."""
    
    def test_processing_options_creation(self):
        """Test ProcessingOptions creation."""
        options = ProcessingOptions(
            include_security_scan=True,
            include_dependency_analysis=True,
            include_performance_analysis=False,
            output_formats=["json", "html"],
            max_file_size_mb=100,
            timeout_seconds=3600,
            enable_caching=True
        )
        
        assert options.include_security_scan is True
        assert options.include_dependency_analysis is True
        assert options.include_performance_analysis is False
        assert "json" in options.output_formats
        assert "html" in options.output_formats
        assert options.max_file_size_mb == 100
        assert options.timeout_seconds == 3600
        assert options.enable_caching is True
    
    def test_processing_options_defaults(self):
        """Test ProcessingOptions with default values."""
        options = ProcessingOptions()
        
        assert options.include_security_scan is True
        assert options.include_dependency_analysis is True
        assert options.include_performance_analysis is False
        assert options.output_formats == ["json"]
        assert options.max_file_size_mb == 50
        assert options.timeout_seconds == 1800
        assert options.enable_caching is True
    
    def test_processing_options_invalid_format(self):
        """Test ProcessingOptions with invalid output format."""
        with pytest.raises(ValueError, match="Invalid output format"):
            ProcessingOptions(output_formats=["json", "invalid_format"])
    
    def test_processing_result_creation(self):
        """Test ProcessingResult creation."""
        result = ProcessingResult(
            success=True,
            file_path="/path/to/file.xlsx",
            processing_time=2.5,
            data=None,
            error_message=None,
            warnings=["Warning 1", "Warning 2"]
        )
        
        assert result.success is True
        assert result.file_path == "/path/to/file.xlsx"
        assert result.processing_time == 2.5
        assert result.data is None
        assert result.error_message is None
        assert len(result.warnings) == 2


class TestConsolidatedReport:
    """Test ConsolidatedReport model."""
    
    def test_consolidated_report_creation(self, temp_dir, mock_excel_metadata, 
                                        mock_power_query_connections, mock_security_findings):
        """Test ConsolidatedReport creation."""
        # Create mock ASTs
        parsed_code = [
            MCodeAST(
                connection_id=conn.connection_id,
                raw_code=conn.m_code_raw,
                variables=["Source", "Result"],
                functions_used=["Table.SelectRows"],
                data_sources=["Excel"]
            )
            for conn in mock_power_query_connections
        ]
        
        # Create mock dependency graph
        dependency_graph = DependencyGraph()
        for conn in mock_power_query_connections:
            dependency_graph.add_node(conn.name)
        
        # Create security report
        security_report = SecurityReport(
            findings=mock_security_findings,
            risk_score=5.5,
            patterns_used=["credentials", "api_keys"]
        )
        
        # Create statistics
        statistics = {
            "total_connections": len(mock_power_query_connections),
            "security_findings": len(mock_security_findings),
            "processing_time": 10.5
        }
        
        report = ConsolidatedReport(
            metadata=mock_excel_metadata,
            queries=mock_power_query_connections,
            parsed_code=parsed_code,
            dependencies=dependency_graph,
            security=security_report,
            statistics=statistics,
            generation_timestamp=datetime.now(),
            processing_options=ProcessingOptions()
        )
        
        assert report.metadata == mock_excel_metadata
        assert len(report.queries) == len(mock_power_query_connections)
        assert len(report.parsed_code) == len(parsed_code)
        assert report.dependencies == dependency_graph
        assert report.security == security_report
        assert report.statistics["total_connections"] == len(mock_power_query_connections)
        assert isinstance(report.generation_timestamp, datetime)
    
    def test_consolidated_report_methods(self, temp_dir, mock_excel_metadata):
        """Test ConsolidatedReport utility methods."""
        # Create mock connections
        connections = [
            PowerQueryConnection(connection_id=f"conn_{i}", name=f"Query{i}")
            for i in range(3)
        ]
        
        # Create mock security report
        security_findings = [
            SecurityFinding(
                finding_id="SEC001",
                severity="high",
                category="credentials",
                description="Test",
                location="Test",
                recommendation="Test"
            )
        ]
        security_report = SecurityReport(
            findings=security_findings,
            risk_score=7.5
        )
        
        # Create mock dependency graph with cycles
        dependency_graph = DependencyGraph()
        dependency_graph.cycles = [["Query1", "Query2"]]
        
        report = ConsolidatedReport(
            metadata=mock_excel_metadata,
            queries=connections,
            dependencies=dependency_graph,
            security=security_report
        )
        
        # Test methods
        assert report.get_query_count() == 3
        assert report.get_security_risk_score() == 7.5
        assert report.has_circular_dependencies() is True
        
        # Test without security report
        report_no_security = ConsolidatedReport(
            metadata=mock_excel_metadata,
            queries=connections
        )
        assert report_no_security.get_security_risk_score() == 0.0
        
        # Test without cycles
        report_no_cycles = ConsolidatedReport(
            metadata=mock_excel_metadata,
            queries=connections,
            dependencies=DependencyGraph()
        )
        assert report_no_cycles.has_circular_dependencies() is False


class TestUtilityModels:
    """Test utility models."""
    
    def test_performance_metric_creation(self):
        """Test PerformanceMetric creation."""
        metric = PerformanceMetric(
            metric_name="processing_time",
            value=2.5,
            unit="seconds",
            timestamp=datetime.now(),
            context={"file_size": 1024, "query_count": 5}
        )
        
        assert metric.metric_name == "processing_time"
        assert metric.value == 2.5
        assert metric.unit == "seconds"
        assert isinstance(metric.timestamp, datetime)
        assert metric.context["file_size"] == 1024
    
    def test_health_check_creation(self):
        """Test HealthCheck creation."""
        health_check = HealthCheck(
            check_name="database_connection",
            status="healthy",
            message="Database connection is working",
            timestamp=datetime.now(),
            details={"response_time": 0.1, "connection_pool": "available"}
        )
        
        assert health_check.check_name == "database_connection"
        assert health_check.status == "healthy"
        assert "working" in health_check.message
        assert health_check.details["response_time"] == 0.1
    
    def test_audit_event_creation(self):
        """Test AuditEvent creation."""
        audit_event = AuditEvent(
            event_id="AUD001",
            event_type="file_analysis",
            user_id="user123",
            resource="test.xlsx",
            action="analyze",
            result="success",
            timestamp=datetime.now(),
            details={"processing_time": 5.2, "findings_count": 3}
        )
        
        assert audit_event.event_id == "AUD001"
        assert audit_event.event_type == "file_analysis"
        assert audit_event.user_id == "user123"
        assert audit_event.resource == "test.xlsx"
        assert audit_event.action == "analyze"
        assert audit_event.result == "success"
        assert audit_event.details["processing_time"] == 5.2


class TestModelSerialization:
    """Test model serialization and deserialization."""
    
    def test_pydantic_model_serialization(self):
        """Test Pydantic model JSON serialization."""
        metadata = ExcelMetadata(
            file_info=FileInput(
                file_path=Path("test.xlsx"),
                file_size=1024,
                file_type=".xlsx",
                checksum="abc123",
                timestamp=datetime.now()
            ),
            worksheet_count=3,
            worksheet_names=["Sheet1", "Sheet2", "Sheet3"]
        )
        
        # Test JSON serialization
        json_data = metadata.model_dump()
        assert isinstance(json_data, dict)
        assert json_data["worksheet_count"] == 3
        assert len(json_data["worksheet_names"]) == 3
        
        # Test JSON string serialization
        json_str = metadata.model_dump_json()
        assert isinstance(json_str, str)
        
        # Test deserialization
        parsed_data = json.loads(json_str)
        assert parsed_data["worksheet_count"] == 3
    
    def test_dataclass_serialization(self):
        """Test dataclass serialization (manual)."""
        connection = PowerQueryConnection(
            connection_id="conn_001",
            name="Test Connection",
            connection_type="table",
            m_code_raw="let Source = Table1 in Source"
        )
        
        # Manual serialization for dataclass
        serialized = {
            "connection_id": connection.connection_id,
            "name": connection.name,
            "connection_type": connection.connection_type,
            "m_code_raw": connection.m_code_raw
        }
        
        assert serialized["connection_id"] == "conn_001"
        assert serialized["name"] == "Test Connection"
        assert serialized["connection_type"] == "table"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])