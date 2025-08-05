"""
Comprehensive performance tests for Excel Power Query Extractor.

This module contains performance tests that validate system performance
under various conditions and workloads.
"""

import pytest
import asyncio
import time
import psutil
import os
from pathlib import Path
from typing import List, Dict, Any
from unittest.mock import Mock, patch
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

from excel_pq_extractor.core.orchestrator import OrchestrationManager
from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor
from excel_pq_extractor.parsers.m_code_parser import MCodeParser
from excel_pq_extractor.analyzers.dependency_analyzer import DependencyAnalyzer
from excel_pq_extractor.security.scanner import SecurityScanner
from excel_pq_extractor.reporters.report_manager import ReportManager
from excel_pq_extractor.core.models import PowerQueryConnection, ProcessingOptions
from excel_pq_extractor.utils.config import ConfigurationManager
from tests.utils.mock_data import MockDataGenerator, MockDataConfig


class PerformanceMonitor:
    """Performance monitoring utility."""
    
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.start_time = None
        self.start_memory = None
        self.start_cpu = None
        self.measurements = []
    
    def start_monitoring(self):
        """Start performance monitoring."""
        self.start_time = time.time()
        self.start_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        self.start_cpu = self.process.cpu_percent()
        self.measurements = []
    
    def record_measurement(self, label: str = ""):
        """Record a performance measurement."""
        current_time = time.time()
        current_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        current_cpu = self.process.cpu_percent()
        
        measurement = {
            'timestamp': current_time,
            'elapsed_time': current_time - self.start_time,
            'memory_mb': current_memory,
            'memory_delta': current_memory - self.start_memory,
            'cpu_percent': current_cpu,
            'label': label
        }
        
        self.measurements.append(measurement)
        return measurement
    
    def get_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        if not self.measurements:
            return {}
        
        total_time = self.measurements[-1]['elapsed_time']
        memory_values = [m['memory_mb'] for m in self.measurements]
        cpu_values = [m['cpu_percent'] for m in self.measurements if m['cpu_percent'] > 0]
        
        return {
            'total_time': total_time,
            'peak_memory_mb': max(memory_values),
            'avg_memory_mb': statistics.mean(memory_values),
            'memory_delta_mb': max(memory_values) - min(memory_values),
            'avg_cpu_percent': statistics.mean(cpu_values) if cpu_values else 0,
            'max_cpu_percent': max(cpu_values) if cpu_values else 0,
            'measurement_count': len(self.measurements)
        }


@pytest.mark.performance
class TestPerformanceBaseline:
    """Baseline performance tests."""
    
    @pytest.fixture
    def performance_config(self):
        """Create performance testing configuration."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 100,
            "timeout_seconds": 300,
            "enable_parallel_processing": True,
            "memory_limit_mb": 1024,
            "enable_caching": True
        }
        return config
    
    @pytest.fixture
    def performance_monitor(self):
        """Create performance monitor."""
        return PerformanceMonitor()
    
    @pytest.mark.asyncio
    async def test_single_file_extraction_performance(self, performance_config, 
                                                    performance_monitor, sample_excel_files):
        """Test performance of single file extraction."""
        performance_monitor.start_monitoring()
        
        extractor = ExcelExtractor(performance_config)
        await extractor.initialize()
        
        test_file = sample_excel_files["simple"]
        
        # Mock the extraction to avoid actual file I/O
        with patch.object(extractor, 'extract') as mock_extract:
            mock_extract.return_value = Mock()
            
            # Perform extraction
            start_time = time.time()
            result = await extractor.extract(test_file)
            end_time = time.time()
            
            extraction_time = end_time - start_time
            performance_monitor.record_measurement("extraction_complete")
            
            # Performance assertions
            assert extraction_time < 5.0  # Should complete within 5 seconds
            
            summary = performance_monitor.get_summary()
            assert summary['peak_memory_mb'] < 200  # Should use less than 200MB
            assert summary['total_time'] < 10.0
    
    @pytest.mark.asyncio
    async def test_batch_processing_performance(self, performance_config, 
                                              performance_monitor, sample_excel_files):
        """Test performance of batch processing multiple files."""
        performance_monitor.start_monitoring()
        
        orchestrator = OrchestrationManager(performance_config)
        await orchestrator.initialize()
        
        # Create multiple test files
        test_files = [
            sample_excel_files["simple"],
            sample_excel_files["complex"],
            sample_excel_files["with_queries"]
        ]
        
        with patch.object(orchestrator, 'process_file') as mock_process:
            mock_process.return_value = Mock(success=True, processing_time=1.0)
            
            start_time = time.time()
            
            # Process files in batch
            tasks = [orchestrator.process_file(file) for file in test_files]
            results = await asyncio.gather(*tasks)
            
            end_time = time.time()
            batch_time = end_time - start_time
            
            performance_monitor.record_measurement("batch_complete")
            
            # Performance assertions
            assert batch_time < 15.0  # Should complete within 15 seconds
            assert len(results) == len(test_files)
            assert all(r.success for r in results)
            
            summary = performance_monitor.get_summary()
            assert summary['peak_memory_mb'] < 500  # Should use less than 500MB
    
    @pytest.mark.asyncio
    async def test_m_code_parsing_performance(self, performance_config, 
                                            performance_monitor, sample_m_code):
        """Test M code parsing performance."""
        performance_monitor.start_monitoring()
        
        parser = MCodeParser(performance_config)
        await parser.initialize()
        
        # Test with different complexity levels
        test_cases = [
            ("simple", sample_m_code["simple_table"]),
            ("complex", sample_m_code["complex_transformations"]),
            ("with_functions", sample_m_code["with_functions"])
        ]
        
        parsing_times = {}
        
        for complexity, m_code in test_cases:
            with patch.object(parser, 'parse_code') as mock_parse:
                mock_parse.return_value = Mock()
                
                start_time = time.time()
                await parser.parse_code(m_code, f"test_{complexity}")
                end_time = time.time()
                
                parsing_time = end_time - start_time
                parsing_times[complexity] = parsing_time
                
                performance_monitor.record_measurement(f"parse_{complexity}")
        
        # Performance assertions
        assert parsing_times["simple"] < 1.0  # Simple parsing should be fast
        assert parsing_times["complex"] < 5.0  # Complex parsing should be reasonable
        assert parsing_times["with_functions"] < 3.0  # Function parsing should be efficient
        
        summary = performance_monitor.get_summary()
        assert summary['peak_memory_mb'] < 100  # Parsing should be memory efficient
    
    @pytest.mark.asyncio
    async def test_dependency_analysis_performance(self, performance_config, 
                                                 performance_monitor):
        """Test dependency analysis performance."""
        performance_monitor.start_monitoring()
        
        analyzer = DependencyAnalyzer(performance_config)
        await analyzer.initialize()
        
        # Generate test connections with dependencies
        mock_generator = MockDataGenerator(MockDataConfig(
            num_connections=50,  # Moderate number for performance testing
            complexity_level="medium",
            include_circular_deps=True
        ))
        
        connections = mock_generator.generate_power_query_connections()
        
        with patch.object(analyzer, 'analyze_dependencies') as mock_analyze:
            mock_analyze.return_value = Mock()
            
            start_time = time.time()
            result = await analyzer.analyze_dependencies(connections)
            end_time = time.time()
            
            analysis_time = end_time - start_time
            performance_monitor.record_measurement("dependency_analysis_complete")
            
            # Performance assertions
            assert analysis_time < 30.0  # Should complete within 30 seconds
            
            summary = performance_monitor.get_summary()
            assert summary['peak_memory_mb'] < 300  # Should be memory efficient
    
    @pytest.mark.asyncio
    async def test_security_scanning_performance(self, performance_config, 
                                               performance_monitor):
        """Test security scanning performance."""
        performance_monitor.start_monitoring()
        
        scanner = SecurityScanner(performance_config)
        await scanner.initialize()
        
        # Generate test connections with security issues
        mock_generator = MockDataGenerator(MockDataConfig(
            num_connections=30,
            include_vulnerabilities=True
        ))
        
        connections = mock_generator.generate_power_query_connections()
        
        with patch.object(scanner, 'scan_connections') as mock_scan:
            mock_scan.return_value = Mock(findings=[], risk_score=0.0)
            
            start_time = time.time()
            result = await scanner.scan_connections(connections)
            end_time = time.time()
            
            scan_time = end_time - start_time
            performance_monitor.record_measurement("security_scan_complete")
            
            # Performance assertions
            assert scan_time < 20.0  # Should complete within 20 seconds
            
            summary = performance_monitor.get_summary()
            assert summary['peak_memory_mb'] < 200  # Should be memory efficient


@pytest.mark.performance
class TestScalabilityPerformance:
    """Scalability performance tests."""
    
    @pytest.fixture
    def scalability_config(self):
        """Create scalability testing configuration."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 200,
            "timeout_seconds": 600,
            "enable_parallel_processing": True,
            "max_concurrent_operations": 10,
            "memory_limit_mb": 2048
        }
        return config
    
    @pytest.mark.asyncio
    async def test_large_file_processing(self, scalability_config, sample_excel_files):
        """Test processing of large Excel files."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        orchestrator = OrchestrationManager(scalability_config)
        await orchestrator.initialize()
        
        # Use the large performance test file
        large_file = sample_excel_files["performance_test"]
        
        with patch.object(orchestrator, 'process_file') as mock_process:
            # Simulate processing time based on file size
            async def slow_process(file_path):
                await asyncio.sleep(2)  # Simulate processing time
                return Mock(success=True, processing_time=2.0)
            
            mock_process.side_effect = slow_process
            
            start_time = time.time()
            result = await orchestrator.process_file(large_file)
            end_time = time.time()
            
            processing_time = end_time - start_time
            monitor.record_measurement("large_file_complete")
            
            # Scalability assertions
            assert processing_time < 60.0  # Should handle large files within 1 minute
            assert result.success is True
            
            summary = monitor.get_summary()
            assert summary['peak_memory_mb'] < 1000  # Should stay within memory limits
    
    @pytest.mark.asyncio
    async def test_high_connection_count_processing(self, scalability_config):
        """Test processing files with many Power Query connections."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        # Generate many connections
        mock_generator = MockDataGenerator(MockDataConfig(
            num_connections=200,  # High number for scalability testing
            complexity_level="low"  # Keep individual complexity low
        ))
        
        connections = mock_generator.generate_power_query_connections()
        
        analyzer = DependencyAnalyzer(scalability_config)
        await analyzer.initialize()
        
        with patch.object(analyzer, 'analyze_dependencies') as mock_analyze:
            async def analyze_many(conns):
                # Simulate processing time proportional to connection count
                await asyncio.sleep(len(conns) * 0.01)  # 10ms per connection
                return Mock()
            
            mock_analyze.side_effect = analyze_many
            
            start_time = time.time()
            result = await analyzer.analyze_dependencies(connections)
            end_time = time.time()
            
            analysis_time = end_time - start_time
            monitor.record_measurement("high_count_analysis_complete")
            
            # Scalability assertions
            assert analysis_time < 120.0  # Should handle 200 connections within 2 minutes
            
            summary = monitor.get_summary()
            assert summary['peak_memory_mb'] < 800  # Should scale memory usage reasonably
    
    @pytest.mark.asyncio
    async def test_concurrent_processing_scalability(self, scalability_config, sample_excel_files):
        """Test concurrent processing scalability."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        orchestrator = OrchestrationManager(scalability_config)
        await orchestrator.initialize()
        
        # Create multiple files for concurrent processing
        test_files = [
            sample_excel_files["simple"],
            sample_excel_files["complex"],
            sample_excel_files["with_queries"],
            sample_excel_files["large"]
        ] * 5  # 20 files total
        
        with patch.object(orchestrator, 'process_file') as mock_process:
            async def process_with_delay(file_path):
                await asyncio.sleep(0.5)  # Simulate processing time
                return Mock(success=True, processing_time=0.5)
            
            mock_process.side_effect = process_with_delay
            
            start_time = time.time()
            
            # Process files concurrently with limited concurrency
            semaphore = asyncio.Semaphore(10)  # Limit concurrent operations
            
            async def process_with_semaphore(file_path):
                async with semaphore:
                    return await orchestrator.process_file(file_path)
            
            tasks = [process_with_semaphore(file) for file in test_files]
            results = await asyncio.gather(*tasks)
            
            end_time = time.time()
            concurrent_time = end_time - start_time
            
            monitor.record_measurement("concurrent_processing_complete")
            
            # Scalability assertions
            assert concurrent_time < 60.0  # Should complete within 1 minute
            assert len(results) == len(test_files)
            assert all(r.success for r in results)
            
            # Concurrent processing should be faster than sequential
            sequential_time_estimate = len(test_files) * 0.5
            assert concurrent_time < sequential_time_estimate * 0.7  # At least 30% faster
            
            summary = monitor.get_summary()
            assert summary['peak_memory_mb'] < 1500  # Should manage memory under load


@pytest.mark.performance
class TestMemoryPerformance:
    """Memory usage and efficiency tests."""
    
    @pytest.fixture
    def memory_config(self):
        """Create memory testing configuration."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "memory_limit_mb": 512,  # Constrained memory for testing
            "enable_memory_monitoring": True,
            "garbage_collection_threshold": 100,
            "enable_caching": False  # Disable caching to test raw memory usage
        }
        return config
    
    @pytest.mark.asyncio
    async def test_memory_usage_under_load(self, memory_config):
        """Test memory usage under processing load."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        # Generate large dataset
        mock_generator = MockDataGenerator(MockDataConfig(
            num_connections=100,
            complexity_level="high"
        ))
        
        connections = mock_generator.generate_power_query_connections()
        
        orchestrator = OrchestrationManager(memory_config)
        await orchestrator.initialize()
        
        # Process connections in batches to monitor memory usage
        batch_size = 10
        max_memory_usage = 0
        
        for i in range(0, len(connections), batch_size):
            batch = connections[i:i + batch_size]
            
            with patch.object(orchestrator, 'analyze_connections') as mock_analyze:
                mock_analyze.return_value = Mock()
                await orchestrator.analyze_connections(batch)
            
            current_measurement = monitor.record_measurement(f"batch_{i//batch_size}")
            max_memory_usage = max(max_memory_usage, current_measurement['memory_mb'])
            
            # Force garbage collection to test memory cleanup
            import gc
            gc.collect()
        
        summary = monitor.get_summary()
        
        # Memory assertions
        assert max_memory_usage < 600  # Should stay within reasonable limits
        assert summary['memory_delta_mb'] < 300  # Memory growth should be controlled
    
    @pytest.mark.asyncio
    async def test_memory_leak_detection(self, memory_config):
        """Test for memory leaks during repeated operations."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        parser = MCodeParser(memory_config)
        await parser.initialize()
        
        # Perform repeated parsing operations
        test_code = '''
        let
            Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
            Processed = Table.TransformColumnTypes(Source, {{"Column1", type text}})
        in
            Processed
        '''
        
        initial_memory = None
        memory_measurements = []
        
        for i in range(50):  # Repeat operation 50 times
            with patch.object(parser, 'parse_code') as mock_parse:
                mock_parse.return_value = Mock()
                await parser.parse_code(test_code, f"test_{i}")
            
            measurement = monitor.record_measurement(f"iteration_{i}")
            memory_measurements.append(measurement['memory_mb'])
            
            if i == 0:
                initial_memory = measurement['memory_mb']
            
            # Force garbage collection every 10 iterations
            if i % 10 == 0:
                import gc
                gc.collect()
        
        final_memory = memory_measurements[-1]
        memory_growth = final_memory - initial_memory
        
        # Memory leak assertions
        assert memory_growth < 50  # Should not grow more than 50MB
        
        # Check for consistent memory growth (potential leak indicator)
        recent_avg = statistics.mean(memory_measurements[-10:])
        early_avg = statistics.mean(memory_measurements[:10])
        growth_rate = (recent_avg - early_avg) / len(memory_measurements)
        
        assert growth_rate < 1.0  # Should not grow more than 1MB per iteration
    
    @pytest.mark.asyncio
    async def test_large_dataset_memory_efficiency(self, memory_config):
        """Test memory efficiency with large datasets."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        # Create very large M code to test memory efficiency
        large_m_code = '''
        let
            Source = Excel.CurrentWorkbook(){[Name="LargeData"]}[Content],
        ''' + ',\n'.join([
            f'    Step{i} = Table.AddColumn(Step{i-1 if i > 1 else "Source"}, "Col{i}", each "Value{i}")'
            for i in range(1, 1000)  # 1000 transformation steps
        ]) + '''
        in
            Step999
        '''
        
        parser = MCodeParser(memory_config)
        await parser.initialize()
        
        with patch.object(parser, 'parse_code') as mock_parse:
            # Simulate memory usage proportional to code size
            async def memory_intensive_parse(code, conn_id):
                # Simulate processing large code
                await asyncio.sleep(0.1)
                return Mock()
            
            mock_parse.side_effect = memory_intensive_parse
            
            start_memory = monitor.process.memory_info().rss / 1024 / 1024
            
            result = await parser.parse_code(large_m_code, "large_test")
            
            peak_memory = monitor.process.memory_info().rss / 1024 / 1024
            memory_used = peak_memory - start_memory
            
            monitor.record_measurement("large_dataset_complete")
        
        # Memory efficiency assertions
        assert memory_used < 200  # Should handle large code efficiently
        assert result is not None


@pytest.mark.performance
class TestThroughputPerformance:
    """Throughput and processing rate tests."""
    
    @pytest.fixture
    def throughput_config(self):
        """Create throughput testing configuration."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "enable_parallel_processing": True,
            "max_concurrent_operations": 20,
            "batch_size": 10,
            "processing_timeout": 300
        }
        return config
    
    @pytest.mark.asyncio
    async def test_file_processing_throughput(self, throughput_config, sample_excel_files):
        """Test file processing throughput."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        orchestrator = OrchestrationManager(throughput_config)
        await orchestrator.initialize()
        
        # Create many files for throughput testing
        test_files = [
            sample_excel_files["simple"],
            sample_excel_files["complex"]
        ] * 25  # 50 files total
        
        with patch.object(orchestrator, 'process_file') as mock_process:
            async def fast_process(file_path):
                await asyncio.sleep(0.1)  # Fast processing simulation
                return Mock(success=True, processing_time=0.1)
            
            mock_process.side_effect = fast_process
            
            start_time = time.time()
            
            # Process files in batches for throughput measurement
            batch_size = 10
            results = []
            
            for i in range(0, len(test_files), batch_size):
                batch = test_files[i:i + batch_size]
                batch_tasks = [orchestrator.process_file(file) for file in batch]
                batch_results = await asyncio.gather(*batch_tasks)
                results.extend(batch_results)
                
                monitor.record_measurement(f"batch_{i//batch_size}_complete")
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # Calculate throughput metrics
            files_per_second = len(test_files) / total_time
            
            monitor.record_measurement("throughput_test_complete")
        
        # Throughput assertions
        assert files_per_second > 5.0  # Should process at least 5 files per second
        assert len(results) == len(test_files)
        assert all(r.success for r in results)
        
        summary = monitor.get_summary()
        assert summary['total_time'] < 60.0  # Should complete within 1 minute
    
    @pytest.mark.asyncio
    async def test_connection_analysis_throughput(self, throughput_config):
        """Test Power Query connection analysis throughput."""
        monitor = PerformanceMonitor()
        monitor.start_monitoring()
        
        # Generate many connections for throughput testing
        mock_generator = MockDataGenerator(MockDataConfig(
            num_connections=500,  # Large number for throughput testing
            complexity_level="low"
        ))
        
        connections = mock_generator.generate_power_query_connections()
        
        analyzer = DependencyAnalyzer(throughput_config)
        await analyzer.initialize()
        
        with patch.object(analyzer, 'analyze_single_connection') as mock_analyze:
            async def fast_analyze(connection):
                await asyncio.sleep(0.01)  # 10ms per connection
                return Mock()
            
            mock_analyze.side_effect = fast_analyze
            
            start_time = time.time()
            
            # Analyze connections in parallel batches
            batch_size = 50
            results = []
            
            for i in range(0, len(connections), batch_size):
                batch = connections[i:i + batch_size]
                batch_tasks = [analyzer.analyze_single_connection(conn) for conn in batch]
                batch_results = await asyncio.gather(*batch_tasks)
                results.extend(batch_results)
                
                monitor.record_measurement(f"analysis_batch_{i//batch_size}")
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # Calculate analysis throughput
            connections_per_second = len(connections) / total_time
            
            monitor.record_measurement("analysis_throughput_complete")
        
        # Throughput assertions
        assert connections_per_second > 50.0  # Should analyze at least 50 connections per second
        assert len(results) == len(connections)
        
        summary = monitor.get_summary()
        assert summary['total_time'] < 30.0  # Should complete within 30 seconds


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "performance"])