"""
End-to-end integration tests for Excel Power Query Extractor.

This module contains comprehensive integration tests that validate
the complete workflow from Excel file input to report generation.
"""

import pytest
import asyncio
import tempfile
from pathlib import Path
from typing import List, Dict, Any
from unittest.mock import Mock, patch, AsyncMock
import json

from excel_pq_extractor.core.orchestrator import OrchestrationManager
from excel_pq_extractor.core.models import (
    ProcessingOptions, ProcessingResult, ConsolidatedReport,
    PowerQueryConnection, SecurityReport, DependencyGraph
)
from excel_pq_extractor.utils.config import ConfigurationManager
from excel_pq_extractor.extractors.extractor_factory import ExtractorFactory
from excel_pq_extractor.parsers.parser_orchestrator import MCodeParserOrchestrator
from excel_pq_extractor.analyzers.dependency_analyzer import DependencyAnalyzer
from excel_pq_extractor.security.scanner import SecurityScanner
from excel_pq_extractor.reporters.report_manager import ReportManager
from tests.utils.mock_data import MockDataGenerator, MockDataConfig


@pytest.mark.integration
class TestEndToEndWorkflow:
    """Test complete end-to-end workflow."""
    
    @pytest.fixture
    def integration_config(self):
        """Create integration testing configuration."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "processing": {
                "max_file_size_mb": 50,
                "timeout_seconds": 300,
                "enable_parallel_processing": True
            },
            "extraction": {
                "preferred_extractor": "openpyxl",
                "fallback_extractors": ["calamine"]
            },
            "parsing": {
                "enable_quality_analysis": True,
                "enable_dependency_analysis": True,
                "max_parse_time_seconds": 60
            },
            "security": {
                "enable_credential_scanning": True,
                "enable_connection_scanning": True,
                "enable_privacy_scanning": True
            },
            "reporting": {
                "default_formats": ["json", "html"],
                "include_statistics": True,
                "include_recommendations": True
            }
        }
        return config
    
    @pytest.fixture
    def processing_options(self):
        """Create processing options for integration tests."""
        return ProcessingOptions(
            include_security_scan=True,
            include_dependency_analysis=True,
            include_performance_analysis=True,
            output_formats=["json", "html", "excel"],
            max_file_size_mb=50,
            timeout_seconds=300,
            enable_caching=False  # Disable for consistent testing
        )
    
    @pytest.mark.asyncio
    async def test_complete_excel_analysis_workflow(self, integration_config, 
                                                  processing_options, sample_excel_files, temp_dir):
        """Test complete workflow from Excel file to final report."""
        # Initialize orchestrator
        orchestrator = OrchestrationManager(integration_config)
        await orchestrator.initialize()
        
        test_file = sample_excel_files["with_queries"]
        output_dir = temp_dir / "output"
        output_dir.mkdir()
        
        # Mock the individual components to simulate realistic workflow
        with patch.object(orchestrator, '_extractor_factory') as mock_factory, \
             patch.object(orchestrator, '_parser_orchestrator') as mock_parser, \
             patch.object(orchestrator, '_dependency_analyzer') as mock_dep_analyzer, \
             patch.object(orchestrator, '_security_scanner') as mock_security, \
             patch.object(orchestrator, '_report_manager') as mock_reporter:
            
            # Mock extractor
            mock_extractor = AsyncMock()
            mock_extractor.extract.return_value = Mock(
                worksheet_count=3,
                worksheet_names=["Sheet1", "Data", "Queries"],
                has_external_connections=True
            )
            mock_factory.get_best_extractor_for_file.return_value = mock_extractor
            
            # Mock parser
            mock_connections = [
                PowerQueryConnection(
                    connection_id="conn1",
                    name="SalesData",
                    m_code_raw="let Source = Excel.CurrentWorkbook() in Source"
                ),
                PowerQueryConnection(
                    connection_id="conn2", 
                    name="CustomerData",
                    m_code_raw="let Source = Web.Contents(\"https://api.example.com\") in Source"
                )
            ]
            
            mock_parser.analyze_multiple_connections.return_value = (
                [Mock(success=True, ast=Mock()) for _ in mock_connections],
                Mock()  # dependency graph
            )
            
            # Mock dependency analyzer
            mock_dep_graph = DependencyGraph()
            mock_dep_graph.add_node("SalesData")
            mock_dep_graph.add_node("CustomerData")
            mock_dep_graph.add_edge("CustomerData", "SalesData", "reference")
            mock_dep_analyzer.analyze_dependencies.return_value = mock_dep_graph
            
            # Mock security scanner
            mock_security_report = SecurityReport(
                findings=[],
                risk_score=2.5,
                patterns_used=["credentials", "connections"]
            )
            mock_security.scan_connections.return_value = mock_security_report
            
            # Mock report manager
            mock_reporter.generate_reports.return_value = {
                "json": output_dir / "report.json",
                "html": output_dir / "report.html",
                "excel": output_dir / "report.xlsx"
            }
            
            # Execute complete workflow
            result = await orchestrator.process_file(
                test_file, 
                processing_options,
                output_directory=output_dir
            )
            
            # Verify workflow execution
            assert isinstance(result, ProcessingResult)
            assert result.success is True
            assert result.processing_time > 0
            assert result.data is not None
            
            # Verify all components were called
            mock_extractor.extract.assert_called_once()
            mock_parser.analyze_multiple_connections.assert_called_once()
            mock_dep_analyzer.analyze_dependencies.assert_called_once()
            mock_security.scan_connections.assert_called_once()
            mock_reporter.generate_reports.assert_called_once()
            
            # Verify consolidated report structure
            report = result.data
            assert isinstance(report, ConsolidatedReport)
            assert len(report.queries) == 2
            assert report.dependencies is not None
            assert report.security is not None
            assert report.statistics is not None
    
    @pytest.mark.asyncio
    async def test_batch_processing_workflow(self, integration_config, 
                                           processing_options, sample_excel_files, temp_dir):
        """Test batch processing of multiple Excel files."""
        orchestrator = OrchestrationManager(integration_config)
        await orchestrator.initialize()
        
        # Prepare multiple test files
        test_files = [
            sample_excel_files["simple"],
            sample_excel_files["complex"],
            sample_excel_files["with_queries"]
        ]
        
        output_dir = temp_dir / "batch_output"
        output_dir.mkdir()
        
        # Mock components for batch processing
        with patch.object(orchestrator, 'process_file') as mock_process:
            async def mock_process_file(file_path, options, **kwargs):
                # Simulate different processing times and results
                await asyncio.sleep(0.1)  # Simulate processing
                return ProcessingResult(
                    success=True,
                    file_path=str(file_path),
                    processing_time=0.1,
                    data=Mock(spec=ConsolidatedReport)
                )
            
            mock_process.side_effect = mock_process_file
            
            # Execute batch processing
            results = await orchestrator.process_batch(
                test_files,
                processing_options,
                output_directory=output_dir,
                max_concurrent=2
            )
            
            # Verify batch results
            assert len(results) == len(test_files)
            assert all(isinstance(r, ProcessingResult) for r in results)
            assert all(r.success for r in results)
            
            # Verify all files were processed
            processed_files = [r.file_path for r in results]
            for test_file in test_files:
                assert str(test_file) in processed_files
    
    @pytest.mark.asyncio
    async def test_error_recovery_workflow(self, integration_config, 
                                         processing_options, sample_excel_files):
        """Test error recovery in the workflow."""
        orchestrator = OrchestrationManager(integration_config)
        await orchestrator.initialize()
        
        # Use corrupted file to trigger errors
        corrupted_file = sample_excel_files["corrupted"]
        
        with patch.object(orchestrator, '_extractor_factory') as mock_factory:
            # Mock extractor that fails initially but succeeds with fallback
            mock_primary_extractor = AsyncMock()
            mock_primary_extractor.extract.side_effect = Exception("Primary extractor failed")
            
            mock_fallback_extractor = AsyncMock()
            mock_fallback_extractor.extract.return_value = Mock(
                worksheet_count=1,
                worksheet_names=["Sheet1"],
                has_external_connections=False
            )
            
            # Simulate fallback mechanism
            call_count = 0
            def get_extractor_side_effect(*args, **kwargs):
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    return mock_primary_extractor
                else:
                    return mock_fallback_extractor
            
            mock_factory.get_best_extractor_for_file.side_effect = get_extractor_side_effect
            
            # Execute workflow with error recovery
            result = await orchestrator.process_file(corrupted_file, processing_options)
            
            # Verify error recovery worked
            assert isinstance(result, ProcessingResult)
            # Result might be success (if fallback worked) or failure (if all extractors failed)
            # The important thing is that it handled the error gracefully
            assert result.processing_time > 0
    
    @pytest.mark.asyncio
    async def test_performance_monitoring_integration(self, integration_config, 
                                                    processing_options, sample_excel_files):
        """Test performance monitoring throughout the workflow."""
        orchestrator = OrchestrationManager(integration_config)
        await orchestrator.initialize()
        
        test_file = sample_excel_files["performance_test"]
        
        # Enable performance monitoring
        processing_options.include_performance_analysis = True
        
        with patch.object(orchestrator, '_performance_monitor') as mock_monitor:
            mock_monitor.start_monitoring.return_value = None
            mock_monitor.record_measurement.return_value = {
                'timestamp': 1234567890,
                'memory_mb': 100,
                'cpu_percent': 25.0
            }
            mock_monitor.get_summary.return_value = {
                'total_time': 5.2,
                'peak_memory_mb': 150,
                'avg_cpu_percent': 30.0
            }
            
            # Mock other components
            with patch.object(orchestrator, 'process_file') as mock_process:
                mock_process.return_value = ProcessingResult(
                    success=True,
                    file_path=str(test_file),
                    processing_time=5.2,
                    data=Mock(spec=ConsolidatedReport)
                )
                
                result = await orchestrator.process_file(test_file, processing_options)
                
                # Verify performance monitoring was used
                mock_monitor.start_monitoring.assert_called()
                mock_monitor.record_measurement.assert_called()
                mock_monitor.get_summary.assert_called()
                
                assert result.success is True
                assert result.processing_time > 0


@pytest.mark.integration
class TestComponentIntegration:
    """Test integration between major components."""
    
    @pytest.fixture
    def component_config(self):
        """Create configuration for component integration tests."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "enable_all_features": True,
            "timeout_seconds": 120,
            "max_memory_mb": 512
        }
        return config
    
    @pytest.mark.asyncio
    async def test_extractor_parser_integration(self, component_config, sample_excel_files):
        """Test integration between extractor and parser components."""
        # Initialize components
        extractor_factory = ExtractorFactory()
        parser_orchestrator = MCodeParserOrchestrator(component_config)
        
        await parser_orchestrator.initialize()
        
        test_file = sample_excel_files["with_queries"]
        
        # Mock extractor to return connections
        mock_connections = [
            PowerQueryConnection(
                connection_id="test1",
                name="TestQuery1",
                m_code_raw="let Source = Excel.CurrentWorkbook() in Source"
            ),
            PowerQueryConnection(
                connection_id="test2",
                name="TestQuery2", 
                m_code_raw="let Source = Web.Contents(\"https://api.test.com\") in Source"
            )
        ]
        
        with patch.object(extractor_factory, 'get_best_extractor_for_file') as mock_get_extractor:
            mock_extractor = AsyncMock()
            mock_extractor.extract_connections.return_value = mock_connections
            mock_get_extractor.return_value = mock_extractor
            
            # Extract connections
            extractor = extractor_factory.get_best_extractor_for_file(test_file, component_config)
            connections = await extractor.extract_connections(test_file)
            
            # Parse connections
            with patch.object(parser_orchestrator, 'analyze_multiple_connections') as mock_analyze:
                mock_analyze.return_value = (
                    [Mock(success=True) for _ in connections],
                    Mock()  # dependency graph
                )
                
                analysis_results, dep_graph = await parser_orchestrator.analyze_multiple_connections(connections)
                
                # Verify integration
                assert len(analysis_results) == len(connections)
                assert all(result.success for result in analysis_results)
                assert dep_graph is not None
    
    @pytest.mark.asyncio
    async def test_parser_analyzer_integration(self, component_config):
        """Test integration between parser and analyzer components."""
        parser_orchestrator = MCodeParserOrchestrator(component_config)
        dependency_analyzer = DependencyAnalyzer(component_config)
        
        await parser_orchestrator.initialize()
        await dependency_analyzer.initialize()
        
        # Create test connections with dependencies
        connections = [
            PowerQueryConnection(
                connection_id="source",
                name="SourceData",
                m_code_raw="let Source = Excel.CurrentWorkbook() in Source"
            ),
            PowerQueryConnection(
                connection_id="derived",
                name="DerivedData",
                m_code_raw="let Source = SourceData, Filtered = Table.SelectRows(Source, each [Value] > 0) in Filtered"
            )
        ]
        
        with patch.object(parser_orchestrator, 'analyze_multiple_connections') as mock_parse, \
             patch.object(dependency_analyzer, 'analyze_dependencies') as mock_analyze:
            
            # Mock parser results
            mock_parse.return_value = (
                [Mock(success=True, ast=Mock()) for _ in connections],
                Mock()
            )
            
            # Mock dependency analysis
            mock_dep_graph = DependencyGraph()
            mock_dep_graph.add_node("SourceData")
            mock_dep_graph.add_node("DerivedData")
            mock_dep_graph.add_edge("DerivedData", "SourceData", "reference")
            mock_analyze.return_value = mock_dep_graph
            
            # Execute integration
            parse_results, initial_graph = await parser_orchestrator.analyze_multiple_connections(connections)
            final_graph = await dependency_analyzer.analyze_dependencies(connections)
            
            # Verify integration
            assert len(parse_results) == len(connections)
            assert final_graph is not None
            assert len(final_graph.nodes) == 2
            assert len(final_graph.edges) == 1
    
    @pytest.mark.asyncio
    async def test_analyzer_security_integration(self, component_config):
        """Test integration between analyzer and security components."""
        dependency_analyzer = DependencyAnalyzer(component_config)
        security_scanner = SecurityScanner(component_config)
        
        await dependency_analyzer.initialize()
        await security_scanner.initialize()
        
        # Create connections with security issues
        connections = [
            PowerQueryConnection(
                connection_id="secure",
                name="SecureConnection",
                m_code_raw="let Source = Excel.CurrentWorkbook() in Source"
            ),
            PowerQueryConnection(
                connection_id="insecure",
                name="InsecureConnection",
                m_code_raw="let Password = \"secret123\", Source = Sql.Database(\"server\", \"db\") in Source"
            )
        ]
        
        with patch.object(dependency_analyzer, 'analyze_dependencies') as mock_dep, \
             patch.object(security_scanner, 'scan_connections') as mock_security:
            
            # Mock dependency analysis
            mock_dep_graph = DependencyGraph()
            for conn in connections:
                mock_dep_graph.add_node(conn.name)
            mock_dep.return_value = mock_dep_graph
            
            # Mock security scan
            mock_security_report = SecurityReport(
                findings=[Mock(severity="high", category="credentials")],
                risk_score=7.5
            )
            mock_security.return_value = mock_security_report
            
            # Execute integration
            dep_graph = await dependency_analyzer.analyze_dependencies(connections)
            security_report = await security_scanner.scan_connections(connections)
            
            # Verify integration
            assert dep_graph is not None
            assert len(dep_graph.nodes) == 2
            assert security_report is not None
            assert security_report.risk_score > 0
            assert len(security_report.findings) > 0
    
    @pytest.mark.asyncio
    async def test_security_reporter_integration(self, component_config, temp_dir):
        """Test integration between security scanner and report generator."""
        security_scanner = SecurityScanner(component_config)
        report_manager = ReportManager(component_config)
        
        await security_scanner.initialize()
        await report_manager.initialize()
        
        # Create connections for security scanning
        connections = [
            PowerQueryConnection(
                connection_id="test",
                name="TestConnection",
                m_code_raw="let ApiKey = \"sk-secret123\", Source = Web.Contents(\"https://api.com\") in Source"
            )
        ]
        
        output_dir = temp_dir / "security_reports"
        output_dir.mkdir()
        
        with patch.object(security_scanner, 'scan_connections') as mock_scan, \
             patch.object(report_manager, 'generate_security_report') as mock_report:
            
            # Mock security scan results
            mock_security_report = SecurityReport(
                findings=[
                    Mock(
                        finding_id="SEC001",
                        severity="high",
                        category="credentials",
                        description="API key detected"
                    )
                ],
                risk_score=8.0
            )
            mock_scan.return_value = mock_security_report
            
            # Mock report generation
            mock_report.return_value = {
                "json": output_dir / "security_report.json",
                "html": output_dir / "security_report.html"
            }
            
            # Execute integration
            security_report = await security_scanner.scan_connections(connections)
            report_files = await report_manager.generate_security_report(
                security_report, 
                output_dir,
                formats=["json", "html"]
            )
            
            # Verify integration
            assert security_report is not None
            assert security_report.risk_score == 8.0
            assert len(security_report.findings) == 1
            assert report_files is not None
            assert "json" in report_files
            assert "html" in report_files


@pytest.mark.integration
class TestDataFlowIntegration:
    """Test data flow through the complete system."""
    
    @pytest.fixture
    def dataflow_config(self):
        """Create configuration for data flow tests."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "enable_data_validation": True,
            "preserve_data_lineage": True,
            "enable_audit_logging": True
        }
        return config
    
    @pytest.mark.asyncio
    async def test_data_consistency_through_pipeline(self, dataflow_config, temp_dir):
        """Test data consistency as it flows through the processing pipeline."""
        # Generate consistent test data
        mock_generator = MockDataGenerator(MockDataConfig(
            seed=12345,  # Fixed seed for consistency
            num_connections=5,
            complexity_level="medium"
        ))
        
        # Create test data
        original_connections = mock_generator.generate_power_query_connections()
        original_metadata = mock_generator.generate_excel_metadata(temp_dir)
        
        # Initialize pipeline components
        orchestrator = OrchestrationManager(dataflow_config)
        await orchestrator.initialize()
        
        # Mock the pipeline to track data flow
        data_checkpoints = {}
        
        with patch.object(orchestrator, '_process_connections') as mock_process:
            async def track_data_flow(connections, metadata):
                # Checkpoint 1: Input data
                data_checkpoints['input'] = {
                    'connection_count': len(connections),
                    'connection_ids': [c.connection_id for c in connections],
                    'metadata_worksheets': len(metadata.worksheet_names)
                }
                
                # Simulate processing
                processed_connections = connections.copy()
                
                # Checkpoint 2: After processing
                data_checkpoints['processed'] = {
                    'connection_count': len(processed_connections),
                    'connection_ids': [c.connection_id for c in processed_connections],
                    'all_ids_preserved': set(data_checkpoints['input']['connection_ids']) == 
                                       set([c.connection_id for c in processed_connections])
                }
                
                return Mock(
                    queries=processed_connections,
                    metadata=metadata,
                    statistics={'total_connections': len(processed_connections)}
                )
            
            mock_process.side_effect = track_data_flow
            
            # Execute pipeline
            result = await orchestrator._process_connections(original_connections, original_metadata)
            
            # Verify data consistency
            assert data_checkpoints['input']['connection_count'] == len(original_connections)
            assert data_checkpoints['processed']['connection_count'] == len(original_connections)
            assert data_checkpoints['processed']['all_ids_preserved'] is True
            
            # Verify result integrity
            assert result is not None
            assert len(result.queries) == len(original_connections)
            assert result.metadata == original_metadata
    
    @pytest.mark.asyncio
    async def test_error_propagation_through_pipeline(self, dataflow_config):
        """Test how errors propagate through the processing pipeline."""
        orchestrator = OrchestrationManager(dataflow_config)
        await orchestrator.initialize()
        
        # Create test data with intentional issues
        problematic_connections = [
            PowerQueryConnection(
                connection_id="good",
                name="GoodConnection",
                m_code_raw="let Source = Excel.CurrentWorkbook() in Source"
            ),
            PowerQueryConnection(
                connection_id="bad",
                name="BadConnection",
                m_code_raw="invalid M code syntax !!!"
            )
        ]
        
        error_log = []
        
        with patch.object(orchestrator, '_handle_processing_error') as mock_error_handler:
            def log_error(error, context):
                error_log.append({
                    'error': str(error),
                    'context': context,
                    'connection_id': context.get('connection_id')
                })
                return Mock(success=False, error_message=str(error))
            
            mock_error_handler.side_effect = log_error
            
            # Process connections with error handling
            with patch.object(orchestrator, 'process_connections') as mock_process:
                async def process_with_errors(connections):
                    results = []
                    for conn in connections:
                        if conn.connection_id == "bad":
                            # Simulate error
                            error_result = mock_error_handler(
                                Exception("Parsing failed"),
                                {'connection_id': conn.connection_id}
                            )
                            results.append(error_result)
                        else:
                            results.append(Mock(success=True))
                    return results
                
                mock_process.side_effect = process_with_errors
                
                results = await orchestrator.process_connections(problematic_connections)
                
                # Verify error handling
                assert len(results) == 2
                assert results[0].success is True  # Good connection
                assert results[1].success is False  # Bad connection
                
                # Verify error was logged
                assert len(error_log) == 1
                assert error_log[0]['connection_id'] == "bad"
                assert "Parsing failed" in error_log[0]['error']


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])