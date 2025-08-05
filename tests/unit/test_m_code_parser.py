"""
Comprehensive tests for M language code parser.

This module contains unit tests for all components of the M language parser,
including grammar validation, AST generation, function analysis, dependency
analysis, quality analysis, and performance optimization.
"""

import pytest
import asyncio
import time
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path

from src.excel_pq_extractor.core.models import (
    MCodeAST, PowerQueryConnection, ExcelMetadata, FileInput
)
from src.excel_pq_extractor.core.exceptions import ParsingError, DependencyAnalysisError
from src.excel_pq_extractor.utils.config import ConfigurationManager
from src.excel_pq_extractor.parsers.m_code_parser import MCodeParser
from src.excel_pq_extractor.parsers.function_analyzer import FunctionAnalyzer
from src.excel_pq_extractor.parsers.m_function_library import get_function_library
from src.excel_pq_extractor.analyzers.dependency_analyzer import DependencyAnalyzer
from src.excel_pq_extractor.analyzers.quality_analyzer import QualityAnalyzer
from src.excel_pq_extractor.parsers.performance_optimizer import PerformanceOptimizer
from src.excel_pq_extractor.parsers.parser_orchestrator import MCodeParserOrchestrator


class TestMCodeParser:
    """Test cases for M language code parser."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.max_memory_mb = 1024
        config.max_parse_time_seconds = 30
        config.enable_caching = True
        return config
    
    @pytest.fixture
    def parser(self, config_manager):
        """Create M code parser instance."""
        return MCodeParser(config_manager)
    
    @pytest.fixture
    def sample_m_code(self):
        """Sample M language code for testing."""
        return '''
        let
            Source = Excel.Workbook(File.Contents("C:\\Data\\Sales.xlsx"), null, true),
            Sheet1_Table = Source{[Item="Sheet1",Kind="Table"]}[Data],
            #"Promoted Headers" = Table.PromoteHeaders(Sheet1_Table, [PromoteAllScalars=true]),
            #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"Date", type date}, {"Sales", type number}}),
            #"Filtered Rows" = Table.SelectRows(#"Changed Type", each [Sales] > 1000),
            #"Added Custom" = Table.AddColumn(#"Filtered Rows", "Category", each if [Sales] > 5000 then "High" else "Medium")
        in
            #"Added Custom"
        '''
    
    @pytest.fixture
    def complex_m_code(self):
        """Complex M language code for advanced testing."""
        return '''
        section Section1;
        
        shared MyFunction = (input as text) => 
            let
                cleaned = Text.Trim(input),
                result = if Text.Length(cleaned) > 0 then cleaned else "Empty"
            in
                result;
        
        let
            // Data source connection
            Source = Sql.Database("localhost", "AdventureWorks"),
            dbo_Product = Source{[Schema="dbo",Item="Product"]}[Data],
            
            // Apply transformations
            FilteredProducts = Table.SelectRows(dbo_Product, each [ListPrice] > 100),
            GroupedData = Table.Group(FilteredProducts, {"ProductSubcategoryID"}, 
                {{"Count", Table.RowCount, Int64.Type}, 
                 {"AvgPrice", each List.Average([ListPrice]), type number}}),
            
            // Custom function usage
            ProcessedData = Table.TransformColumns(GroupedData, 
                {{"ProductSubcategoryID", each MyFunction(Text.From(_))}}),
            
            // Error handling
            SafeData = try ProcessedData otherwise #table({"Error"}, {{"Failed to process data"}}),
            
            // Final result
            Result = Table.Buffer(SafeData)
        in
            Result
        '''
    
    @pytest.mark.asyncio
    async def test_parser_initialization(self, parser):
        """Test parser initialization."""
        await parser.initialize()
        assert parser._initialized is True
        
        await parser.cleanup()
        assert parser._initialized is False
    
    @pytest.mark.asyncio
    async def test_simple_m_code_parsing(self, parser, sample_m_code):
        """Test parsing of simple M language code."""
        await parser.initialize()
        
        ast = await parser.parse_code(sample_m_code, "test_connection")
        
        assert isinstance(ast, MCodeAST)
        assert ast.connection_id == "test_connection"
        assert ast.raw_code == sample_m_code
        assert len(ast.functions_used) > 0
        assert len(ast.variables) > 0
        
        # Check for expected functions
        expected_functions = ["Excel.Workbook", "File.Contents", "Table.PromoteHeaders", 
                            "Table.TransformColumnTypes", "Table.SelectRows", "Table.AddColumn"]
        for func in expected_functions:
            assert any(func in used_func for used_func in ast.functions_used), f"Function {func} not found"
    
    @pytest.mark.asyncio
    async def test_complex_m_code_parsing(self, parser, complex_m_code):
        """Test parsing of complex M language code with sections and custom functions."""
        await parser.initialize()
        
        ast = await parser.parse_code(complex_m_code, "complex_test")
        
        assert isinstance(ast, MCodeAST)
        assert len(ast.functions_used) > 5
        assert len(ast.variables) > 3
        
        # Check for database functions
        assert any("Sql.Database" in func for func in ast.functions_used)
        assert any("Table.Group" in func for func in ast.functions_used)
        assert any("Table.Buffer" in func for func in ast.functions_used)
    
    @pytest.mark.asyncio
    async def test_syntax_validation(self, parser):
        """Test M code syntax validation."""
        await parser.initialize()
        
        # Valid syntax
        valid_code = 'let x = 1 in x'
        assert parser.validate_syntax(valid_code) is True
        
        # Invalid syntax
        invalid_code = 'let x = in x'
        assert parser.validate_syntax(invalid_code) is False
    
    @pytest.mark.asyncio
    async def test_function_extraction(self, parser, sample_m_code):
        """Test extraction of functions from parsed AST."""
        await parser.initialize()
        
        ast = await parser.parse_code(sample_m_code, "test_connection")
        functions = await parser.extract_functions(ast)
        
        assert isinstance(functions, list)
        assert len(functions) > 0
    
    @pytest.mark.asyncio
    async def test_data_source_extraction(self, parser, sample_m_code):
        """Test extraction of data sources from parsed AST."""
        await parser.initialize()
        
        ast = await parser.parse_code(sample_m_code, "test_connection")
        data_sources = await parser.extract_data_sources(ast)
        
        assert isinstance(data_sources, list)
        # Should detect Excel as data source
        assert any("Excel" in source for source in data_sources)
    
    @pytest.mark.asyncio
    async def test_complexity_metrics(self, parser, complex_m_code):
        """Test calculation of complexity metrics."""
        await parser.initialize()
        
        ast = await parser.parse_code(complex_m_code, "complex_test")
        metrics = await parser.get_complexity_metrics(ast)
        
        assert isinstance(metrics, dict)
        assert 'cyclomatic_complexity' in metrics
        assert 'nesting_depth' in metrics
        assert 'function_count' in metrics
        assert 'variable_count' in metrics
        assert metrics['cyclomatic_complexity'] > 1
    
    @pytest.mark.asyncio
    async def test_parsing_error_handling(self, parser):
        """Test error handling for malformed M code."""
        await parser.initialize()
        
        malformed_code = "let x = [ invalid syntax"
        
        with pytest.raises(ParsingError):
            await parser.parse_code(malformed_code, "error_test")


class TestFunctionAnalyzer:
    """Test cases for M language function analyzer."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        return Mock(spec=ConfigurationManager)
    
    @pytest.fixture
    def analyzer(self, config_manager):
        """Create function analyzer instance."""
        return FunctionAnalyzer(config_manager)
    
    @pytest.fixture
    def sample_ast(self):
        """Create sample AST for testing."""
        return MCodeAST(
            connection_id="test",
            raw_code="let x = Table.FromRows({{1,2}}) in x",
            parsed_tree={},
            variables=["x"],
            functions_used=["Table.FromRows", "CustomFunction"],
            data_sources=["Excel"],
            parameters=[],
            steps=[]
        )
    
    @pytest.mark.asyncio
    async def test_analyzer_initialization(self, analyzer):
        """Test function analyzer initialization."""
        await analyzer.initialize()
        assert analyzer._initialized is True
        
        await analyzer.cleanup()
        assert analyzer._initialized is False
    
    @pytest.mark.asyncio
    async def test_function_analysis(self, analyzer, sample_ast):
        """Test analysis of functions in AST."""
        await analyzer.initialize()
        
        functions = await analyzer.analyze_functions(sample_ast)
        
        assert isinstance(functions, list)
        assert len(functions) > 0
        
        # Check that built-in and custom functions are identified
        builtin_functions = [f for f in functions if not f.is_custom]
        custom_functions = [f for f in functions if f.is_custom]
        
        assert len(builtin_functions) > 0
        assert len(custom_functions) > 0
    
    @pytest.mark.asyncio
    async def test_custom_function_detection(self, analyzer, sample_ast):
        """Test detection of custom functions."""
        await analyzer.initialize()
        
        custom_functions = await analyzer.detect_custom_functions(sample_ast)
        
        assert isinstance(custom_functions, list)
    
    def test_function_categories(self, analyzer):
        """Test function categorization."""
        categories = analyzer.get_function_categories()
        
        assert isinstance(categories, dict)
        assert len(categories) > 0
        assert "Table" in categories or "Access Data" in categories
    
    def test_security_sensitive_functions(self, analyzer):
        """Test identification of security-sensitive functions."""
        sensitive_functions = analyzer.get_security_sensitive_functions()
        
        assert isinstance(sensitive_functions, list)
    
    def test_high_performance_impact_functions(self, analyzer):
        """Test identification of high-performance impact functions."""
        high_impact_functions = analyzer.get_high_performance_impact_functions()
        
        assert isinstance(high_impact_functions, list)


class TestMFunctionLibrary:
    """Test cases for M function library."""
    
    def test_function_library_initialization(self):
        """Test function library initialization."""
        library = get_function_library()
        
        assert library is not None
        assert library.get_function_count() > 100  # Should have 200+ functions
    
    def test_function_lookup(self):
        """Test function lookup by name."""
        library = get_function_library()
        
        # Test built-in function
        table_from_rows = library.get_function("Table.FromRows")
        assert table_from_rows is not None
        assert table_from_rows.name == "Table.FromRows"
        assert not table_from_rows.is_custom
    
    def test_function_categories(self):
        """Test function categorization."""
        library = get_function_library()
        
        categories = library.get_categories()
        assert len(categories) > 5  # Should have multiple categories
        
        table_functions = library.get_functions_by_category(categories[0])
        assert len(table_functions) > 0
    
    def test_function_search(self):
        """Test function search functionality."""
        library = get_function_library()
        
        # Search for table functions
        table_functions = library.search_functions("table")
        assert len(table_functions) > 0
        
        # Search for text functions
        text_functions = library.search_functions("text")
        assert len(text_functions) > 0
    
    def test_performance_impact_functions(self):
        """Test performance impact classification."""
        library = get_function_library()
        
        high_impact = library.get_high_performance_impact_functions()
        assert len(high_impact) > 0
    
    def test_security_sensitive_functions(self):
        """Test security-sensitive function identification."""
        library = get_function_library()
        
        sensitive = library.get_security_sensitive_functions()
        assert len(sensitive) > 0
    
    def test_library_statistics(self):
        """Test library statistics."""
        library = get_function_library()
        
        stats = library.get_statistics()
        assert isinstance(stats, dict)
        assert stats['total_functions'] > 100
        assert 'functions_by_category' in stats
        assert 'performance_impact' in stats


class TestDependencyAnalyzer:
    """Test cases for dependency analyzer."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        return Mock(spec=ConfigurationManager)
    
    @pytest.fixture
    def analyzer(self, config_manager):
        """Create dependency analyzer instance."""
        return DependencyAnalyzer(config_manager)
    
    @pytest.fixture
    def sample_connections(self):
        """Create sample connections for testing."""
        return [
            PowerQueryConnection(
                connection_id="conn1",
                name="Query1",
                m_code_raw="let Source = Excel.Workbook(File.Contents(\"data.xlsx\")) in Source"
            ),
            PowerQueryConnection(
                connection_id="conn2", 
                name="Query2",
                m_code_raw="let Source = Query1, Filtered = Table.SelectRows(Source, each [Value] > 0) in Filtered"
            ),
            PowerQueryConnection(
                connection_id="conn3",
                name="Query3", 
                m_code_raw="let Combined = Table.Combine({Query1, Query2}) in Combined"
            )
        ]
    
    @pytest.mark.asyncio
    async def test_analyzer_initialization(self, analyzer):
        """Test dependency analyzer initialization."""
        await analyzer.initialize()
        assert analyzer._initialized is True
        
        await analyzer.cleanup()
        assert analyzer._initialized is False
    
    @pytest.mark.asyncio
    async def test_dependency_analysis(self, analyzer, sample_connections):
        """Test dependency analysis across connections."""
        await analyzer.initialize()
        
        dependency_graph = await analyzer.analyze_dependencies(sample_connections)
        
        assert dependency_graph is not None
        assert len(dependency_graph.nodes) == 3
        assert len(dependency_graph.edges) > 0
        
        # Query1 should be a root query (no dependencies)
        assert "Query1" in dependency_graph.root_queries
        
        # Query3 should depend on both Query1 and Query2
        query3_deps = [edge.target_query for edge in dependency_graph.edges if edge.source_query == "Query3"]
        assert "Query1" in query3_deps or "Query2" in query3_deps
    
    @pytest.mark.asyncio
    async def test_circular_dependency_detection(self, analyzer):
        """Test detection of circular dependencies."""
        await analyzer.initialize()
        
        # Create connections with circular dependency
        circular_connections = [
            PowerQueryConnection(
                connection_id="c1",
                name="QueryA",
                m_code_raw="let Source = QueryB in Source"
            ),
            PowerQueryConnection(
                connection_id="c2",
                name="QueryB", 
                m_code_raw="let Source = QueryA in Source"
            )
        ]
        
        dependency_graph = await analyzer.analyze_dependencies(circular_connections)
        
        assert len(dependency_graph.cycles) > 0
    
    @pytest.mark.asyncio
    async def test_parameter_dependency_analysis(self, analyzer, sample_connections):
        """Test parameter dependency analysis."""
        await analyzer.initialize()
        
        param_deps = await analyzer.analyze_parameter_dependencies(sample_connections)
        
        assert isinstance(param_deps, dict)
    
    @pytest.mark.asyncio
    async def test_external_dependency_analysis(self, analyzer, sample_connections):
        """Test external dependency analysis."""
        await analyzer.initialize()
        
        external_deps = await analyzer.analyze_external_dependencies(sample_connections)
        
        assert isinstance(external_deps, dict)


class TestQualityAnalyzer:
    """Test cases for quality analyzer."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        return Mock(spec=ConfigurationManager)
    
    @pytest.fixture
    def analyzer(self, config_manager):
        """Create quality analyzer instance."""
        return QualityAnalyzer(config_manager)
    
    @pytest.fixture
    def sample_ast(self):
        """Create sample AST for testing."""
        return MCodeAST(
            connection_id="test",
            raw_code="""
            let
                Source = Excel.Workbook(File.Contents("data.xlsx")),
                Table1 = Source{[Item="Sheet1"]}[Data],
                Filtered = Table.SelectRows(Table1, each [Value] > 100),
                Result = if Table.RowCount(Filtered) > 0 then Filtered else #table({"Error"}, {{"No data"}})
            in
                Result
            """,
            parsed_tree={},
            variables=["Source", "Table1", "Filtered", "Result"],
            functions_used=["Excel.Workbook", "File.Contents", "Table.SelectRows", "Table.RowCount"],
            data_sources=["Excel"],
            parameters=[],
            steps=[]
        )
    
    @pytest.fixture
    def sample_connection(self):
        """Create sample connection for testing."""
        return PowerQueryConnection(
            connection_id="test",
            name="TestQuery",
            m_code_raw="let x = 1 in x"
        )
    
    @pytest.mark.asyncio
    async def test_analyzer_initialization(self, analyzer):
        """Test quality analyzer initialization."""
        await analyzer.initialize()
        assert analyzer._initialized is True
        
        await analyzer.cleanup()
        assert analyzer._initialized is False
    
    @pytest.mark.asyncio
    async def test_quality_analysis(self, analyzer, sample_ast, sample_connection):
        """Test comprehensive quality analysis."""
        await analyzer.initialize()
        
        metrics, issues = await analyzer.analyze_quality(sample_ast, sample_connection)
        
        assert metrics is not None
        assert isinstance(issues, list)
        assert metrics.overall_quality_score >= 0
        assert metrics.overall_quality_score <= 100
    
    @pytest.mark.asyncio
    async def test_complexity_analysis(self, analyzer, sample_ast, sample_connection):
        """Test complexity analysis."""
        await analyzer.initialize()
        
        metrics, issues = await analyzer.analyze_quality(sample_ast, sample_connection)
        
        assert metrics.cyclomatic_complexity > 0
        assert metrics.function_count > 0
        assert metrics.variable_count > 0
    
    @pytest.mark.asyncio
    async def test_performance_analysis(self, analyzer, sample_ast, sample_connection):
        """Test performance analysis."""
        await analyzer.initialize()
        
        metrics, issues = await analyzer.analyze_quality(sample_ast, sample_connection)
        
        assert metrics.performance_score >= 0
        assert metrics.performance_score <= 100


class TestPerformanceOptimizer:
    """Test cases for performance optimizer."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.max_memory_mb = 1024
        config.max_parse_time_seconds = 30
        config.enable_caching = True
        config.enable_parallel_processing = True
        config.enable_chunking = True
        return config
    
    @pytest.fixture
    def optimizer(self, config_manager):
        """Create performance optimizer instance."""
        return PerformanceOptimizer(config_manager)
    
    @pytest.fixture
    def mock_parser_func(self):
        """Create mock parser function."""
        async def mock_parse(m_code, connection_id):
            # Simulate parsing time
            await asyncio.sleep(0.01)
            return MCodeAST(
                connection_id=connection_id,
                raw_code=m_code,
                parsed_tree={},
                variables=[],
                functions_used=[],
                data_sources=[],
                parameters=[],
                steps=[]
            )
        return mock_parse
    
    @pytest.mark.asyncio
    async def test_optimized_parsing(self, optimizer, mock_parser_func):
        """Test optimized parsing with caching."""
        test_code = "let x = 1 in x"
        connection_id = "test"
        
        # First parse - should miss cache
        ast1 = await optimizer.optimized_parse(test_code, connection_id, mock_parser_func)
        assert ast1.connection_id == connection_id
        
        # Second parse - should hit cache
        ast2 = await optimizer.optimized_parse(test_code, connection_id, mock_parser_func)
        assert ast2.connection_id == connection_id
    
    @pytest.mark.asyncio
    async def test_chunked_parsing(self, optimizer, mock_parser_func):
        """Test parsing of large code using chunking."""
        # Create large M code
        large_code = "let x = 1 in x\n" * 10000  # Large enough to trigger chunking
        connection_id = "large_test"
        
        ast = await optimizer.optimized_parse(large_code, connection_id, mock_parser_func)
        assert ast.connection_id == connection_id
    
    @pytest.mark.asyncio
    async def test_batch_parsing(self, optimizer, mock_parser_func):
        """Test batch parsing of multiple connections."""
        connections = [
            PowerQueryConnection(
                connection_id=f"conn_{i}",
                name=f"Query{i}",
                m_code_raw=f"let x = {i} in x"
            )
            for i in range(5)
        ]
        
        results = await optimizer.batch_parse(connections, mock_parser_func, batch_size=2)
        
        assert len(results) == 5
        assert all(isinstance(ast, MCodeAST) for ast in results)
    
    def test_performance_report(self, optimizer):
        """Test performance reporting."""
        report = optimizer.get_performance_report()
        
        assert isinstance(report, dict)
        assert 'performance_metrics' in report
        assert 'cache_statistics' in report
        assert 'system_metrics' in report
        assert 'configuration' in report
    
    def test_optimization_modes(self, optimizer):
        """Test different optimization modes."""
        # Test large file optimization
        optimizer.optimize_for_large_files()
        assert optimizer.enable_chunking is True
        assert optimizer.enable_caching is True
        
        # Test memory-constrained optimization
        optimizer.optimize_for_memory_constrained()
        assert optimizer.enable_caching is False
        assert optimizer.max_memory_mb <= 512
        
        # Test speed optimization
        optimizer.optimize_for_speed()
        assert optimizer.enable_parallel_processing is True
        assert optimizer.enable_caching is True


class TestParserOrchestrator:
    """Test cases for parser orchestrator."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.enable_quality_analysis = True
        config.enable_dependency_analysis = True
        config.enable_security_analysis = True
        config.enable_performance_optimization = True
        config.enable_error_recovery = True
        config.max_concurrent_analyses = 3
        config.analysis_timeout_seconds = 60
        return config
    
    @pytest.fixture
    def orchestrator(self, config_manager):
        """Create parser orchestrator instance."""
        return MCodeParserOrchestrator(config_manager)
    
    @pytest.fixture
    def sample_connection(self):
        """Create sample connection for testing."""
        return PowerQueryConnection(
            connection_id="test",
            name="TestQuery",
            m_code_raw="""
            let
                Source = Excel.Workbook(File.Contents("data.xlsx")),
                Result = Table.SelectRows(Source, each [Value] > 0)
            in
                Result
            """
        )
    
    @pytest.fixture
    def sample_metadata(self):
        """Create sample Excel metadata."""
        file_input = FileInput(
            file_path=Path("test.xlsx"),
            file_size=1024,
            file_type=".xlsx",
            checksum="abc123",
            timestamp=time.time()
        )
        return ExcelMetadata(file_info=file_input)
    
    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self, orchestrator):
        """Test orchestrator initialization."""
        await orchestrator.initialize()
        assert orchestrator._initialized is True
        
        await orchestrator.cleanup()
        assert orchestrator._initialized is False
    
    @pytest.mark.asyncio
    async def test_single_connection_analysis(self, orchestrator, sample_connection):
        """Test analysis of single connection."""
        # Mock the parser components to avoid actual parsing
        with patch.object(orchestrator._parser, 'parse_code', new_callable=AsyncMock) as mock_parse:
            mock_parse.return_value = MCodeAST(
                connection_id=sample_connection.connection_id,
                raw_code=sample_connection.m_code_raw,
                parsed_tree={},
                variables=["Source", "Result"],
                functions_used=["Excel.Workbook", "File.Contents", "Table.SelectRows"],
                data_sources=["Excel"],
                parameters=[],
                steps=[]
            )
            
            with patch.object(orchestrator._function_analyzer, 'analyze_functions', new_callable=AsyncMock) as mock_func:
                mock_func.return_value = []
                
                await orchestrator.initialize()
                result = await orchestrator.analyze_single_connection(sample_connection)
                
                assert result.success is True
                assert result.ast.connection_id == sample_connection.connection_id
                assert result.analysis_time > 0
    
    @pytest.mark.asyncio
    async def test_multiple_connection_analysis(self, orchestrator):
        """Test analysis of multiple connections."""
        connections = [
            PowerQueryConnection(
                connection_id=f"conn_{i}",
                name=f"Query{i}",
                m_code_raw=f"let x = {i} in x"
            )
            for i in range(3)
        ]
        
        # Mock the components
        with patch.object(orchestrator._parser, 'parse_code', new_callable=AsyncMock) as mock_parse:
            mock_parse.side_effect = lambda code, conn_id: MCodeAST(
                connection_id=conn_id,
                raw_code=code,
                parsed_tree={},
                variables=["x"],
                functions_used=[],
                data_sources=[],
                parameters=[],
                steps=[]
            )
            
            with patch.object(orchestrator._function_analyzer, 'analyze_functions', new_callable=AsyncMock) as mock_func:
                mock_func.return_value = []
                
                await orchestrator.initialize()
                results, dependency_graph = await orchestrator.analyze_multiple_connections(connections)
                
                assert len(results) == 3
                assert all(result.success for result in results)
    
    @pytest.mark.asyncio
    async def test_consolidated_report_creation(self, orchestrator, sample_metadata):
        """Test creation of consolidated report."""
        connections = [
            PowerQueryConnection(
                connection_id="test",
                name="TestQuery",
                m_code_raw="let x = 1 in x"
            )
        ]
        
        # Create mock analysis results
        from src.excel_pq_extractor.parsers.parser_orchestrator import AnalysisResult
        from src.excel_pq_extractor.analyzers.quality_analyzer import QualityMetrics
        
        analysis_results = [
            AnalysisResult(
                ast=MCodeAST(
                    connection_id="test",
                    raw_code="let x = 1 in x",
                    parsed_tree={},
                    variables=["x"],
                    functions_used=[],
                    data_sources=[],
                    parameters=[],
                    steps=[]
                ),
                quality_metrics=QualityMetrics(),
                quality_issues=[],
                function_analysis=[],
                success=True
            )
        ]
        
        report = await orchestrator.create_consolidated_report(
            sample_metadata, connections, analysis_results
        )
        
        assert report is not None
        assert len(report.queries) == 1
        assert len(report.parsed_code) == 1
        assert 'total_connections' in report.statistics
    
    def test_analysis_statistics(self, orchestrator):
        """Test analysis statistics retrieval."""
        stats = orchestrator.get_analysis_statistics()
        
        assert isinstance(stats, dict)
        assert 'configuration' in stats


@pytest.mark.integration
class TestIntegrationScenarios:
    """Integration tests for complete parsing scenarios."""
    
    @pytest.fixture
    def config_manager(self):
        """Create configuration manager for integration tests."""
        config = Mock(spec=ConfigurationManager)
        config.enable_quality_analysis = True
        config.enable_dependency_analysis = True
        config.enable_security_analysis = True
        config.enable_performance_optimization = True
        config.enable_error_recovery = True
        config.max_concurrent_analyses = 2
        config.analysis_timeout_seconds = 30
        config.max_memory_mb = 512
        config.max_parse_time_seconds = 10
        config.enable_caching = True
        return config
    
    @pytest.mark.asyncio
    async def test_end_to_end_parsing_workflow(self, config_manager):
        """Test complete end-to-end parsing workflow."""
        orchestrator = MCodeParserOrchestrator(config_manager)
        
        # Create realistic test data
        connections = [
            PowerQueryConnection(
                connection_id="sales_data",
                name="SalesData",
                m_code_raw="""
                let
                    Source = Excel.Workbook(File.Contents("C:\\Data\\Sales.xlsx"), null, true),
                    SalesTable = Source{[Item="Sales",Kind="Table"]}[Data],
                    PromotedHeaders = Table.PromoteHeaders(SalesTable, [PromoteAllScalars=true]),
                    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
                        {"Date", type date},
                        {"Amount", type number},
                        {"Region", type text}
                    }),
                    FilteredData = Table.SelectRows(ChangedTypes, each [Amount] > 1000)
                in
                    FilteredData
                """
            ),
            PowerQueryConnection(
                connection_id="customer_data",
                name="CustomerData",
                m_code_raw="""
                let
                    Source = Sql.Database("localhost", "CRM"),
                    CustomerTable = Source{[Schema="dbo",Item="Customers"]}[Data],
                    ActiveCustomers = Table.SelectRows(CustomerTable, each [Status] = "Active")
                in
                    ActiveCustomers
                """
            ),
            PowerQueryConnection(
                connection_id="combined_report",
                name="CombinedReport",
                m_code_raw="""
                let
                    Sales = SalesData,
                    Customers = CustomerData,
                    JoinedData = Table.NestedJoin(Sales, {"CustomerID"}, Customers, {"ID"}, "CustomerInfo", JoinKind.LeftOuter),
                    ExpandedData = Table.ExpandTableColumn(JoinedData, "CustomerInfo", {"Name", "Region"}, {"CustomerName", "CustomerRegion"}),
                    FinalReport = Table.Group(ExpandedData, {"CustomerRegion"}, {
                        {"TotalSales", each List.Sum([Amount]), type number},
                        {"CustomerCount", each Table.RowCount(_), Int64.Type}
                    })
                in
                    FinalReport
                """
            )
        ]
        
        # Mock the parser components to avoid actual Lark parsing
        with patch.object(orchestrator._parser, 'parse_code', new_callable=AsyncMock) as mock_parse:
            def create_mock_ast(m_code, connection_id):
                # Extract basic info from M code for realistic testing
                functions_used = []
                variables = []
                data_sources = []
                
                # Simple pattern matching for testing
                if "Excel.Workbook" in m_code:
                    functions_used.extend(["Excel.Workbook", "File.Contents", "Table.PromoteHeaders"])
                    data_sources.append("Excel")
                if "Sql.Database" in m_code:
                    functions_used.extend(["Sql.Database", "Table.SelectRows"])
                    data_sources.append("SQL Server")
                if "Table.NestedJoin" in m_code:
                    functions_used.extend(["Table.NestedJoin", "Table.ExpandTableColumn", "Table.Group"])
                
                # Extract variable names (simplified)
                import re
                var_matches = re.findall(r'(\w+)\s*=', m_code)
                variables.extend(var_matches)
                
                return MCodeAST(
                    connection_id=connection_id,
                    raw_code=m_code,
                    parsed_tree={"mock": True},
                    variables=list(set(variables)),
                    functions_used=list(set(functions_used)),
                    data_sources=list(set(data_sources)),
                    parameters=[],
                    steps=[]
                )
            
            mock_parse.side_effect = create_mock_ast
            
            with patch.object(orchestrator._function_analyzer, 'analyze_functions', new_callable=AsyncMock) as mock_func:
                mock_func.return_value = []
                
                with patch.object(orchestrator._dependency_analyzer, 'analyze_dependencies', new_callable=AsyncMock) as mock_dep:
                    from src.excel_pq_extractor.core.models import DependencyGraph, QueryDependency
                    
                    # Create realistic dependency graph
                    dep_graph = DependencyGraph()
                    dep_graph.add_node("SalesData")
                    dep_graph.add_node("CustomerData")
                    dep_graph.add_node("CombinedReport")
                    dep_graph.add_edge("CombinedReport", "SalesData", "reference")
                    dep_graph.add_edge("CombinedReport", "CustomerData", "reference")
                    dep_graph.root_queries = ["SalesData", "CustomerData"]
                    dep_graph.leaf_queries = ["CombinedReport"]
                    
                    mock_dep.return_value = dep_graph
                    
                    await orchestrator.initialize()
                    
                    # Test single connection analysis
                    single_result = await orchestrator.analyze_single_connection(connections[0])
                    assert single_result.success is True
                    assert single_result.ast.connection_id == "sales_data"
                    assert len(single_result.ast.functions_used) > 0
                    
                    # Test multiple connection analysis
                    results, dependency_graph = await orchestrator.analyze_multiple_connections(connections)
                    
                    assert len(results) == 3
                    assert all(result.success for result in results)
                    assert dependency_graph is not None
                    assert len(dependency_graph.nodes) == 3
                    assert len(dependency_graph.root_queries) == 2
                    assert len(dependency_graph.leaf_queries) == 1
                    
                    # Test consolidated report creation
                    file_input = FileInput(
                        file_path=Path("test.xlsx"),
                        file_size=1024,
                        file_type=".xlsx",
                        checksum="abc123",
                        timestamp=time.time()
                    )
                    metadata = ExcelMetadata(file_info=file_input)
                    
                    report = await orchestrator.create_consolidated_report(
                        metadata, connections, results, dependency_graph
                    )
                    
                    assert report is not None
                    assert len(report.queries) == 3
                    assert len(report.parsed_code) == 3
                    assert report.dependencies is not None
                    assert report.statistics['total_connections'] == 3
                    assert report.statistics['successful_analyses'] == 3
                    assert report.statistics['has_circular_dependencies'] is False
                    
                    await orchestrator.cleanup()
    
    @pytest.mark.asyncio
    async def test_performance_validation(self, config_manager):
        """Test performance requirement validation."""
        orchestrator = MCodeParserOrchestrator(config_manager)
        
        # Create test connections of various sizes
        test_connections = []
        
        # Small file
        small_code = "let x = 1 in x"
        test_connections.append(PowerQueryConnection(
            connection_id="small",
            name="SmallQuery",
            m_code_raw=small_code
        ))
        
        # Medium file
        medium_code = "let x = 1 in x\n" * 1000  # ~15KB
        test_connections.append(PowerQueryConnection(
            connection_id="medium",
            name="MediumQuery",
            m_code_raw=medium_code
        ))
        
        # Large file (simulated)
        large_code = "let x = 1 in x\n" * 10000  # ~150KB
        test_connections.append(PowerQueryConnection(
            connection_id="large",
            name="LargeQuery",
            m_code_raw=large_code
        ))
        
        # Mock the parser to simulate realistic timing
        with patch.object(orchestrator._parser, 'parse_code', new_callable=AsyncMock) as mock_parse:
            async def timed_parse(m_code, connection_id):
                # Simulate parsing time based on code size
                code_size = len(m_code)
                if code_size < 1000:
                    await asyncio.sleep(0.01)  # 10ms for small
                elif code_size < 10000:
                    await asyncio.sleep(0.1)   # 100ms for medium
                else:
                    await asyncio.sleep(1.0)   # 1s for large
                
                return MCodeAST(
                    connection_id=connection_id,
                    raw_code=m_code,
                    parsed_tree={},
                    variables=["x"],
                    functions_used=[],
                    data_sources=[],
                    parameters=[],
                    steps=[]
                )
            
            mock_parse.side_effect = timed_parse
            
            with patch.object(orchestrator._function_analyzer, 'analyze_functions', new_callable=AsyncMock) as mock_func:
                mock_func.return_value = []
                
                await orchestrator.initialize()
                
                # Run performance validation
                performance_results = await orchestrator.validate_performance_requirements(test_connections)
                
                assert 'total_tests' in performance_results
                assert 'average_parse_time' in performance_results
                assert 'max_parse_time' in performance_results
                assert 'success_rate' in performance_results
                assert 'requirement_compliance_rate' in performance_results
                
                # All tests should succeed
                assert performance_results['success_rate'] == 1.0
                
                # Most should meet the 5-second requirement
                assert performance_results['requirement_compliance_rate'] > 0.5
                
                await orchestrator.cleanup()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])