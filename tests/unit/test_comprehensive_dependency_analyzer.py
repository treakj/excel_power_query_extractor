"""
Comprehensive tests for the enhanced dependency analyzer.

This module provides extensive test coverage for the ComprehensiveDependencyAnalyzer
including all advanced features like circular dependency detection, impact analysis,
and optimization recommendations.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from typing import List, Dict, Set

from src.excel_pq_extractor.analyzers.dependency_analyzer import (
    ComprehensiveDependencyAnalyzer,
    DependencyAnalyzer,
    EnhancedDependencyNode,
    DependencyType,
    DependencyStrength,
    DependencyEdge,
    CircularDependencyInfo,
    DependencyImpactAnalysis,
    DependencyOptimization
)
from src.excel_pq_extractor.core.models import PowerQueryConnection, DependencyGraph
from src.excel_pq_extractor.core.exceptions import DependencyAnalysisError
from src.excel_pq_extractor.utils.config import ConfigurationManager
from src.excel_pq_extractor.utils.cache import CacheManager


class TestComprehensiveDependencyAnalyzer:
    """Test suite for ComprehensiveDependencyAnalyzer."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        return config
    
    @pytest.fixture
    def cache_manager(self):
        """Create a mock cache manager."""
        cache = Mock(spec=CacheManager)
        cache.initialize = AsyncMock()
        cache.cleanup = AsyncMock()
        return cache
    
    @pytest.fixture
    def analyzer(self, config_manager, cache_manager):
        """Create a ComprehensiveDependencyAnalyzer instance."""
        return ComprehensiveDependencyAnalyzer(config_manager, cache_manager)
    
    @pytest.fixture
    def sample_connections(self):
        """Create sample PowerQuery connections for testing."""
        connections = [
            PowerQueryConnection(
                connection_id="conn1",
                name="SourceData",
                connection_type="table",
                m_code_raw="""
                let
                    Source = Excel.Workbook(File.Contents("C:\\data\\source.xlsx")),
                    Table1 = Source{[Item="Sheet1",Kind="Sheet"]}[Data]
                in
                    Table1
                """
            ),
            PowerQueryConnection(
                connection_id="conn2", 
                name="ProcessedData",
                connection_type="table",
                m_code_raw="""
                let
                    Source = SourceData,
                    FilteredRows = Table.SelectRows(Source, each [Amount] > 100),
                    AddedColumn = Table.AddColumn(FilteredRows, "Category", each "High Value")
                in
                    AddedColumn
                """
            ),
            PowerQueryConnection(
                connection_id="conn3",
                name="Summary",
                connection_type="table", 
                m_code_raw="""
                let
                    Source = ProcessedData,
                    Grouped = Table.Group(Source, {"Category"}, {{"Count", each Table.RowCount(_), Int64.Type}})
                in
                    Grouped
                """
            ),
            PowerQueryConnection(
                connection_id="conn4",
                name="CircularA",
                connection_type="table",
                m_code_raw="""
                let
                    Source = CircularB,
                    Result = Table.AddColumn(Source, "FromA", each "A")
                in
                    Result
                """
            ),
            PowerQueryConnection(
                connection_id="conn5",
                name="CircularB", 
                connection_type="table",
                m_code_raw="""
                let
                    Source = CircularA,
                    Result = Table.AddColumn(Source, "FromB", each "B")
                in
                    Result
                """
            )
        ]
        return connections
    
    @pytest.mark.asyncio
    async def test_initialization(self, analyzer, cache_manager):
        """Test analyzer initialization."""
        await analyzer.initialize()
        
        assert analyzer._initialized is True
        cache_manager.initialize.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_cleanup(self, analyzer, cache_manager):
        """Test analyzer cleanup."""
        await analyzer.initialize()
        await analyzer.cleanup()
        
        assert analyzer._initialized is False
        cache_manager.cleanup.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_comprehensive_dependency_analysis(self, analyzer, sample_connections):
        """Test comprehensive dependency analysis."""
        graph, nodes = await analyzer.analyze_comprehensive_dependencies(sample_connections)
        
        # Verify graph structure
        assert isinstance(graph, DependencyGraph)
        assert len(nodes) == 5
        
        # Verify nodes are enhanced
        for node in nodes.values():
            assert isinstance(node, EnhancedDependencyNode)
            assert hasattr(node, 'complexity_score')
            assert hasattr(node, 'health_score')
            assert hasattr(node, 'performance_impact')
        
        # Verify dependencies are detected
        assert "SourceData" in nodes["ProcessedData"].dependencies
        assert "ProcessedData" in nodes["Summary"].dependencies
        
        # Verify circular dependencies are detected
        assert nodes["CircularA"].in_cycle
        assert nodes["CircularB"].in_cycle
        assert len(graph.cycles) > 0
    
    @pytest.mark.asyncio
    async def test_enhanced_node_creation(self, analyzer, sample_connections):
        """Test enhanced node creation with metadata."""
        graph = DependencyGraph()
        nodes = {}
        
        await analyzer._create_enhanced_nodes(sample_connections, nodes, graph)
        
        # Verify all nodes created
        assert len(nodes) == 5
        
        # Verify node metadata
        source_node = nodes["SourceData"]
        assert "Excel" in source_node.data_sources
        assert source_node.complexity_score > 0
        
        processed_node = nodes["ProcessedData"]
        assert len(processed_node.functions_used) > 0
        assert "Table.SelectRows" in processed_node.functions_used
    
    @pytest.mark.asyncio
    async def test_dependency_extraction_parallel(self, analyzer, sample_connections):
        """Test parallel dependency extraction."""
        # Create many connections to trigger parallel processing
        many_connections = sample_connections * 20  # 100 connections
        
        graph = DependencyGraph()
        nodes = {conn.name: EnhancedDependencyNode(conn.connection_id, conn.name) 
                for conn in many_connections}
        
        await analyzer._extract_comprehensive_dependencies(many_connections, nodes, graph)
        
        # Verify dependencies were extracted
        assert len(graph.edges) > 0
    
    @pytest.mark.asyncio
    async def test_circular_dependency_detection(self, analyzer, sample_connections):
        """Test enhanced circular dependency detection."""
        graph = DependencyGraph()
        nodes = {}
        
        # Create nodes
        await analyzer._create_enhanced_nodes(sample_connections, nodes, graph)
        
        # Extract dependencies
        await analyzer._extract_comprehensive_dependencies(sample_connections, nodes, graph)
        
        # Detect circular dependencies
        circular_deps = await analyzer._detect_enhanced_circular_dependencies(graph, nodes)
        
        # Verify circular dependency detection
        assert len(circular_deps) > 0
        
        circular_dep = circular_deps[0]
        assert isinstance(circular_dep, CircularDependencyInfo)
        assert len(circular_dep.cycle_path) >= 2
        assert circular_dep.severity in ["low", "medium", "high", "critical"]
        assert len(circular_dep.breaking_suggestions) > 0
    
    def test_dependency_strength_calculation(self, analyzer):
        """Test dependency strength calculation."""
        import re
        
        # Test direct reference strength
        match = re.search(r'SourceData', 'let Source = SourceData in Source')
        strength = analyzer._calculate_dependency_strength(
            DependencyType.DIRECT_REFERENCE, match, 'let Source = SourceData in Source'
        )
        assert strength == DependencyStrength.CRITICAL
        
        # Test parameter dependency strength
        match = re.search(r'param', 'optional param as text')
        strength = analyzer._calculate_dependency_strength(
            DependencyType.PARAMETER_DEPENDENCY, match, 'optional param as text'
        )
        assert strength == DependencyStrength.MODERATE
    
    def test_confidence_calculation(self, analyzer):
        """Test confidence score calculation."""
        import re
        
        # Test high confidence match
        match = re.search(r'TableName', 'TableName')
        confidence = analyzer._calculate_confidence(DependencyType.DIRECT_REFERENCE, match)
        assert 0.8 <= confidence <= 1.0
        
        # Test lower confidence for short match
        match = re.search(r'ab', 'ab')
        confidence = analyzer._calculate_confidence(DependencyType.DIRECT_REFERENCE, match)
        assert confidence < 0.9
    
    def test_complexity_score_calculation(self, analyzer):
        """Test complexity score calculation."""
        # Simple code
        simple_code = "let Source = Table1 in Source"
        simple_score = analyzer._calculate_complexity_score(simple_code)
        
        # Complex code
        complex_code = """
        let
            Source = Excel.Workbook(File.Contents("path")),
            Step1 = Table.SelectRows(Source, each [Col1] > 100),
            Step2 = Table.AddColumn(Step1, "New", each if [Col2] = "A" then "High" else "Low"),
            Step3 = Table.Group(Step2, {"Category"}, {{"Sum", each List.Sum([Amount]), type number}}),
            Step4 = try Table.Sort(Step3, "Sum") otherwise Step3
        in
            Step4
        """
        complex_score = analyzer._calculate_complexity_score(complex_code)
        
        assert complex_score > simple_score
        assert 0 <= simple_score <= 1
        assert 0 <= complex_score <= 1
    
    def test_data_source_extraction(self, analyzer):
        """Test data source extraction."""
        m_code = """
        let
            ExcelSource = Excel.Workbook(File.Contents("file.xlsx")),
            WebSource = Web.Contents("https://api.example.com"),
            SqlSource = Sql.Database("server", "database")
        in
            ExcelSource
        """
        
        data_sources = analyzer._extract_data_sources(m_code)
        
        assert "Excel" in data_sources
        assert "Web" in data_sources
        assert "SQL Server" in data_sources
    
    def test_function_extraction(self, analyzer):
        """Test function extraction."""
        m_code = """
        let
            Source = Table.FromRows({}),
            Filtered = Table.SelectRows(Source, each [Col] > 0),
            Custom = MyCustomFunction([Col])
        in
            Filtered
        """
        
        functions = analyzer._extract_functions_used(m_code)
        
        assert "Table.FromRows" in functions
        assert "Table.SelectRows" in functions
        assert "MyCustomFunction" in functions
    
    def test_parameter_extraction(self, analyzer):
        """Test parameter extraction."""
        m_code = """
        (StartDate as date, optional EndDate as date, FilterValue as text) =>
        let
            Source = Table1,
            Filtered = Table.SelectRows(Source, each [Date] >= StartDate)
        in
            Filtered
        """
        
        parameters = analyzer._extract_parameters(m_code)
        
        assert "StartDate" in parameters
        assert "EndDate" in parameters
        assert "FilterValue" in parameters
    
    def test_valid_reference_checking(self, analyzer):
        """Test valid reference checking."""
        connection_names = {"Table1", "Table2", "CustomQuery"}
        
        # Valid references
        assert analyzer._is_valid_reference("Table1", connection_names)
        assert analyzer._is_valid_reference("CustomQuery", connection_names)
        
        # Invalid references
        assert not analyzer._is_valid_reference("let", connection_names)  # Keyword
        assert not analyzer._is_valid_reference("Table.AddColumn", connection_names)  # Built-in function
        assert not analyzer._is_valid_reference("x", connection_names)  # Too short
        assert not analyzer._is_valid_reference("NonExistent", connection_names)  # Not in connections
    
    @pytest.mark.asyncio
    async def test_performance_metrics_calculation(self, analyzer, sample_connections):
        """Test performance metrics calculation."""
        nodes = {}
        
        # Create enhanced nodes
        for conn in sample_connections:
            node = EnhancedDependencyNode(conn.connection_id, conn.name)
            node.data_sources = analyzer._extract_data_sources(conn.m_code_raw)
            node.complexity_score = analyzer._calculate_complexity_score(conn.m_code_raw)
            nodes[conn.name] = node
        
        await analyzer._calculate_performance_metrics(nodes, sample_connections)
        
        # Verify performance metrics are calculated
        for node in nodes.values():
            assert 0 <= node.performance_impact <= 1
            assert 0 <= node.health_score <= 1
    
    @pytest.mark.asyncio
    async def test_optimization_recommendations(self, analyzer, sample_connections):
        """Test optimization recommendations generation."""
        graph = DependencyGraph()
        nodes = {}
        
        # Create nodes with various characteristics
        for conn in sample_connections:
            node = EnhancedDependencyNode(conn.connection_id, conn.name)
            node.complexity_score = 0.8  # High complexity
            node.dependencies = {"dep1", "dep2", "dep3", "dep4", "dep5", "dep6", "dep7", "dep8", "dep9"}  # Many deps
            node.performance_impact = 0.7  # High performance impact
            node.health_score = 0.6  # Low health score
            nodes[conn.name] = node
        
        await analyzer._generate_optimization_recommendations(nodes, graph)
        
        # Verify recommendations are generated
        for node in nodes.values():
            assert len(node.optimization_opportunities) > 0
            assert any("complex" in rec.lower() for rec in node.optimization_opportunities)
    
    @pytest.mark.asyncio
    async def test_visualization_data_generation(self, analyzer, sample_connections):
        """Test visualization data generation."""
        graph, nodes = await analyzer.analyze_comprehensive_dependencies(sample_connections)
        
        viz_data = await analyzer.generate_visualization_data(graph, nodes)
        
        # Verify visualization data structure
        assert "nodes" in viz_data
        assert "edges" in viz_data
        assert "clusters" in viz_data
        assert "layouts" in viz_data
        assert "metrics" in viz_data
        
        # Verify node data
        assert len(viz_data["nodes"]) == len(nodes)
        for node_data in viz_data["nodes"]:
            assert "id" in node_data
            assert "complexity" in node_data
            assert "health" in node_data
        
        # Verify layout data
        assert "hierarchical" in viz_data["layouts"]
        assert "force_directed" in viz_data["layouts"]
        assert "circular" in viz_data["layouts"]
    
    @pytest.mark.asyncio
    async def test_export_functionality(self, analyzer, sample_connections, tmp_path):
        """Test graph export functionality."""
        graph, nodes = await analyzer.analyze_comprehensive_dependencies(sample_connections)
        
        # Test GraphML export
        graphml_path = tmp_path / "test_graph.graphml"
        await analyzer.export_to_graphml(graph, nodes, str(graphml_path))
        assert graphml_path.exists()
        
        # Test DOT export
        dot_path = tmp_path / "test_graph.dot"
        await analyzer.export_to_dot(graph, nodes, str(dot_path))
        assert dot_path.exists()
        
        # Verify DOT file content
        dot_content = dot_path.read_text()
        assert "digraph DependencyGraph" in dot_content
        assert "SourceData" in dot_content


class TestDependencyAnalyzerLegacy:
    """Test suite for legacy DependencyAnalyzer compatibility."""
    
    @pytest.fixture
    def config_manager(self):
        """Create a mock configuration manager."""
        return Mock(spec=ConfigurationManager)
    
    @pytest.fixture
    def legacy_analyzer(self, config_manager):
        """Create a legacy DependencyAnalyzer instance."""
        return DependencyAnalyzer(config_manager)
    
    @pytest.fixture
    def simple_connections(self):
        """Create simple connections for legacy testing."""
        return [
            PowerQueryConnection(
                connection_id="1",
                name="Source",
                m_code_raw="let Source = Table1 in Source"
            ),
            PowerQueryConnection(
                connection_id="2", 
                name="Processed",
                m_code_raw="let Source = Source, Result = Table.AddColumn(Source, \"New\", each 1) in Result"
            )
        ]
    
    @pytest.mark.asyncio
    async def test_legacy_compatibility(self, legacy_analyzer, simple_connections):
        """Test that legacy interface still works."""
        graph = await legacy_analyzer.analyze_dependencies(simple_connections)
        
        assert isinstance(graph, DependencyGraph)
        assert len(graph.nodes) == 2
        assert len(graph.edges) >= 0  # May have dependencies detected
    
    @pytest.mark.asyncio
    async def test_parameter_analysis_legacy(self, legacy_analyzer, simple_connections):
        """Test legacy parameter analysis."""
        result = await legacy_analyzer.analyze_parameter_dependencies(simple_connections)
        
        assert isinstance(result, dict)
        assert len(result) == len(simple_connections)
    
    @pytest.mark.asyncio
    async def test_external_dependencies_legacy(self, legacy_analyzer, simple_connections):
        """Test legacy external dependency analysis."""
        result = await legacy_analyzer.analyze_external_dependencies(simple_connections)
        
        assert isinstance(result, dict)
    
    def test_impact_analysis_legacy(self, legacy_analyzer):
        """Test legacy impact analysis."""
        # Create a simple graph
        graph = DependencyGraph()
        graph.add_node("A")
        graph.add_node("B")
        graph.add_edge("A", "B", "reference")
        
        result = legacy_analyzer.get_dependency_impact_analysis(graph, "A")
        
        assert isinstance(result, dict)
        assert "query_name" in result
        assert "risk_level" in result


class TestErrorHandling:
    """Test error handling in dependency analysis."""
    
    @pytest.fixture
    def config_manager(self):
        return Mock(spec=ConfigurationManager)
    
    @pytest.fixture
    def analyzer(self, config_manager):
        return ComprehensiveDependencyAnalyzer(config_manager)
    
    @pytest.mark.asyncio
    async def test_initialization_error(self, analyzer):
        """Test initialization error handling."""
        # Mock cache to raise an error
        analyzer.cache = Mock()
        analyzer.cache.initialize = AsyncMock(side_effect=Exception("Cache error"))
        
        with pytest.raises(DependencyAnalysisError):
            await analyzer.initialize()
    
    @pytest.mark.asyncio
    async def test_analysis_error_handling(self, analyzer):
        """Test analysis error handling with invalid connections."""
        # Create invalid connection
        invalid_connection = PowerQueryConnection(
            connection_id="",  # Invalid empty ID
            name="",  # Invalid empty name
            m_code_raw="invalid M code syntax !!!"
        )
        
        with pytest.raises(DependencyAnalysisError):
            await analyzer.analyze_comprehensive_dependencies([invalid_connection])
    
    @pytest.mark.asyncio
    async def test_export_error_handling(self, analyzer, tmp_path):
        """Test export error handling."""
        graph = DependencyGraph()
        nodes = {}
        
        # Test with invalid path
        invalid_path = "/invalid/path/that/does/not/exist/file.graphml"
        
        with pytest.raises(DependencyAnalysisError):
            await analyzer.export_to_graphml(graph, nodes, invalid_path)


if __name__ == "__main__":
    pytest.main([__file__])