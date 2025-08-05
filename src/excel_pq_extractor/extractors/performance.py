"""
Performance optimization utilities for Excel Power Query Extractor.

This module provides performance optimization features including streaming
processing, async coordination, performance monitoring, and resource management.
"""

import asyncio
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Optional, Callable, Union
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading

import structlog

from ..core.exceptions import MemoryError, TimeoutError, ExtractionError
from ..core.models import PowerQueryConnection, ExcelMetadata, ProcessingStatus
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.memory import get_memory_manager, MemoryManager

logger = get_logger(__name__)


@dataclass
class PerformanceMetrics:
    """Performance metrics for extraction operations."""
    
    operation_name: str
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    duration: Optional[float] = None
    memory_start_mb: float = 0.0
    memory_peak_mb: float = 0.0
    memory_end_mb: float = 0.0
    items_processed: int = 0
    throughput_items_per_sec: float = 0.0
    status: ProcessingStatus = ProcessingStatus.PENDING
    error_message: Optional[str] = None
    
    def complete(self, status: ProcessingStatus = ProcessingStatus.COMPLETED, error: Optional[str] = None):
        """Mark the operation as complete and calculate final metrics."""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time
        self.status = status
        self.error_message = error
        
        if self.duration > 0 and self.items_processed > 0:
            self.throughput_items_per_sec = self.items_processed / self.duration
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            'operation_name': self.operation_name,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration': self.duration,
            'memory_start_mb': self.memory_start_mb,
            'memory_peak_mb': self.memory_peak_mb,
            'memory_end_mb': self.memory_end_mb,
            'items_processed': self.items_processed,
            'throughput_items_per_sec': self.throughput_items_per_sec,
            'status': self.status.value,
            'error_message': self.error_message
        }


class PerformanceMonitor:
    """
    Performance monitoring and optimization coordinator.
    
    Provides real-time performance monitoring, resource management,
    and optimization recommendations for extraction operations.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize performance monitor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        
        # Configuration settings
        self.enable_monitoring = config_manager.get("performance.enable_monitoring", True)
        self.metrics_collection_interval = config_manager.get("performance.metrics_collection_interval", 30)
        self.max_concurrent_operations = config_manager.get("processing.concurrent_files", 5)
        self.enable_streaming = config_manager.get("processing.enable_streaming", True)
        self.chunk_size_mb = config_manager.get("processing.chunk_size_mb", 10)
        
        # Performance tracking
        self._active_operations: Dict[str, PerformanceMetrics] = {}
        self._completed_operations: List[PerformanceMetrics] = []
        self._operation_lock = threading.Lock()
        
        # Resource pools
        self._thread_pool: Optional[ThreadPoolExecutor] = None
        self._process_pool: Optional[ProcessPoolExecutor] = None
        
        # Monitoring task
        self._monitoring_task: Optional[asyncio.Task] = None
        self._monitoring_active = False
    
    async def initialize(self) -> None:
        """Initialize performance monitor."""
        if self.enable_monitoring:
            logger.info("Initializing performance monitor")
            
            # Initialize resource pools
            self._thread_pool = ThreadPoolExecutor(
                max_workers=self.max_concurrent_operations,
                thread_name_prefix="excel_extractor"
            )
            
            # Start monitoring task
            await self.start_monitoring()
    
    async def cleanup(self) -> None:
        """Clean up performance monitor resources."""
        logger.info("Cleaning up performance monitor")
        
        # Stop monitoring
        await self.stop_monitoring()
        
        # Shutdown resource pools
        if self._thread_pool:
            self._thread_pool.shutdown(wait=True)
        
        if self._process_pool:
            self._process_pool.shutdown(wait=True)
    
    async def start_monitoring(self) -> None:
        """Start background performance monitoring."""
        if not self.enable_monitoring or self._monitoring_active:
            return
        
        self._monitoring_active = True
        self._monitoring_task = asyncio.create_task(self._monitoring_loop())
        logger.info("Performance monitoring started")
    
    async def stop_monitoring(self) -> None:
        """Stop background performance monitoring."""
        if not self._monitoring_active:
            return
        
        self._monitoring_active = False
        
        if self._monitoring_task and not self._monitoring_task.done():
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Performance monitoring stopped")
    
    @asynccontextmanager
    async def monitor_operation(self, operation_name: str):
        """
        Context manager for monitoring an operation.
        
        Args:
            operation_name: Name of the operation to monitor
        """
        operation_id = f"{operation_name}_{int(time.time() * 1000)}"
        metrics = PerformanceMetrics(operation_name=operation_name)
        
        # Record initial memory state
        memory_stats = self.memory_manager.get_memory_stats()
        metrics.memory_start_mb = memory_stats.process_memory_mb
        metrics.memory_peak_mb = memory_stats.process_memory_mb
        
        with self._operation_lock:
            self._active_operations[operation_id] = metrics
        
        logger.debug("Started monitoring operation", operation_id=operation_id, operation_name=operation_name)
        
        try:
            yield metrics
            metrics.complete(ProcessingStatus.COMPLETED)
        except Exception as e:
            metrics.complete(ProcessingStatus.FAILED, str(e))
            raise
        finally:
            # Record final memory state
            final_memory_stats = self.memory_manager.get_memory_stats()
            metrics.memory_end_mb = final_memory_stats.process_memory_mb
            
            # Move to completed operations
            with self._operation_lock:
                if operation_id in self._active_operations:
                    completed_metrics = self._active_operations.pop(operation_id)
                    self._completed_operations.append(completed_metrics)
                    
                    # Keep only recent completed operations
                    if len(self._completed_operations) > 100:
                        self._completed_operations = self._completed_operations[-50:]
            
            logger.debug(
                "Completed monitoring operation",
                operation_id=operation_id,
                duration=metrics.duration,
                status=metrics.status.value
            )
    
    async def _monitoring_loop(self) -> None:
        """Background monitoring loop."""
        while self._monitoring_active:
            try:
                await self._collect_metrics()
                await asyncio.sleep(self.metrics_collection_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Performance monitoring error", error=str(e))
                await asyncio.sleep(self.metrics_collection_interval)
    
    async def _collect_metrics(self) -> None:
        """Collect performance metrics."""
        try:
            # Update memory metrics for active operations
            current_memory = self.memory_manager.get_memory_stats()
            
            with self._operation_lock:
                for metrics in self._active_operations.values():
                    if current_memory.process_memory_mb > metrics.memory_peak_mb:
                        metrics.memory_peak_mb = current_memory.process_memory_mb
            
            # Log performance summary
            active_count = len(self._active_operations)
            if active_count > 0:
                logger.debug(
                    "Performance monitoring update",
                    active_operations=active_count,
                    memory_mb=current_memory.process_memory_mb,
                    memory_available_mb=current_memory.system_available_mb
                )
        
        except Exception as e:
            logger.debug("Failed to collect performance metrics", error=str(e))
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get performance summary.
        
        Returns:
            Dictionary with performance metrics
        """
        with self._operation_lock:
            active_ops = list(self._active_operations.values())
            completed_ops = self._completed_operations.copy()
        
        # Calculate summary statistics
        if completed_ops:
            durations = [op.duration for op in completed_ops if op.duration]
            throughputs = [op.throughput_items_per_sec for op in completed_ops if op.throughput_items_per_sec > 0]
            
            avg_duration = sum(durations) / len(durations) if durations else 0
            avg_throughput = sum(throughputs) / len(throughputs) if throughputs else 0
            
            success_count = len([op for op in completed_ops if op.status == ProcessingStatus.COMPLETED])
            failure_count = len([op for op in completed_ops if op.status == ProcessingStatus.FAILED])
            success_rate = success_count / len(completed_ops) if completed_ops else 0
        else:
            avg_duration = 0
            avg_throughput = 0
            success_count = 0
            failure_count = 0
            success_rate = 0
        
        return {
            'monitoring_active': self._monitoring_active,
            'active_operations': len(active_ops),
            'completed_operations': len(completed_ops),
            'success_count': success_count,
            'failure_count': failure_count,
            'success_rate': success_rate,
            'average_duration_seconds': avg_duration,
            'average_throughput_items_per_sec': avg_throughput,
            'memory_summary': self.memory_manager.get_performance_summary(),
            'resource_pools': {
                'thread_pool_active': self._thread_pool is not None,
                'process_pool_active': self._process_pool is not None
            }
        }
    
    async def execute_with_thread_pool(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function in thread pool.
        
        Args:
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
        """
        if not self._thread_pool:
            raise ExtractionError("Thread pool not initialized")
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self._thread_pool, func, *args, **kwargs)


class StreamingProcessor:
    """
    Streaming processor for large Excel files.
    
    Provides memory-efficient processing of large Excel files by
    processing data in chunks and streaming results.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize streaming processor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self.performance_monitor = PerformanceMonitor(config_manager)
        
        # Configuration settings
        self.chunk_size_mb = config_manager.get("processing.chunk_size_mb", 10)
        self.max_memory_mb = config_manager.get("processing.max_memory_mb", 2048)
        self.enable_compression = config_manager.get("processing.enable_compression", True)
    
    async def initialize(self) -> None:
        """Initialize streaming processor."""
        await self.performance_monitor.initialize()
    
    async def cleanup(self) -> None:
        """Clean up streaming processor."""
        await self.performance_monitor.cleanup()
    
    async def stream_connections(
        self, 
        file_path: Path, 
        extractor_func: Callable[[Path], List[PowerQueryConnection]]
    ) -> AsyncGenerator[PowerQueryConnection, None]:
        """
        Stream Power Query connections from file.
        
        Args:
            file_path: Path to Excel file
            extractor_func: Function to extract connections
            
        Yields:
            PowerQueryConnection objects
        """
        async with self.performance_monitor.monitor_operation("stream_connections") as metrics:
            try:
                # Execute extraction in thread pool to avoid blocking
                connections = await self.performance_monitor.execute_with_thread_pool(
                    extractor_func, file_path
                )
                
                metrics.items_processed = len(connections)
                
                # Stream connections one by one
                for connection in connections:
                    # Check memory limits
                    self.memory_manager.check_memory_limits()
                    
                    yield connection
                    
                    # Allow other tasks to run
                    await asyncio.sleep(0)
                
            except Exception as e:
                logger.error("Streaming connections failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Streaming connections failed: {e}")
    
    async def process_batch(
        self, 
        file_paths: List[Path], 
        extractor_func: Callable[[Path], Dict[str, Any]],
        max_concurrent: Optional[int] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process multiple files in batches with concurrency control.
        
        Args:
            file_paths: List of file paths to process
            extractor_func: Function to extract data from each file
            max_concurrent: Maximum concurrent operations
            
        Yields:
            Extraction results for each file
        """
        max_concurrent = max_concurrent or self.performance_monitor.max_concurrent_operations
        
        async with self.performance_monitor.monitor_operation("batch_processing") as metrics:
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def process_single_file(file_path: Path) -> Dict[str, Any]:
                async with semaphore:
                    try:
                        # Check memory before processing
                        self.memory_manager.check_memory_limits()
                        
                        # Execute extraction
                        result = await self.performance_monitor.execute_with_thread_pool(
                            extractor_func, file_path
                        )
                        
                        return {
                            'file_path': str(file_path),
                            'status': 'success',
                            'result': result
                        }
                        
                    except Exception as e:
                        logger.error("File processing failed", file_path=str(file_path), error=str(e))
                        return {
                            'file_path': str(file_path),
                            'status': 'error',
                            'error': str(e)
                        }
            
            # Process files concurrently
            tasks = [process_single_file(file_path) for file_path in file_paths]
            
            # Yield results as they complete
            for coro in asyncio.as_completed(tasks):
                result = await coro
                metrics.items_processed += 1
                yield result
                
                # Allow other tasks to run
                await asyncio.sleep(0)


class PerformanceOptimizer:
    """
    Performance optimizer that provides recommendations and automatic optimizations.
    
    Analyzes performance patterns and suggests or applies optimizations
    to improve extraction performance.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize performance optimizer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self.performance_monitor = PerformanceMonitor(config_manager)
    
    async def analyze_performance(self, metrics: List[PerformanceMetrics]) -> Dict[str, Any]:
        """
        Analyze performance metrics and provide recommendations.
        
        Args:
            metrics: List of performance metrics to analyze
            
        Returns:
            Analysis results with recommendations
        """
        analysis = {
            'summary': {},
            'bottlenecks': [],
            'recommendations': [],
            'optimizations': []
        }
        
        if not metrics:
            return analysis
        
        # Calculate summary statistics
        durations = [m.duration for m in metrics if m.duration]
        memory_peaks = [m.memory_peak_mb for m in metrics]
        throughputs = [m.throughput_items_per_sec for m in metrics if m.throughput_items_per_sec > 0]
        
        analysis['summary'] = {
            'total_operations': len(metrics),
            'avg_duration': sum(durations) / len(durations) if durations else 0,
            'max_duration': max(durations) if durations else 0,
            'avg_memory_peak': sum(memory_peaks) / len(memory_peaks) if memory_peaks else 0,
            'max_memory_peak': max(memory_peaks) if memory_peaks else 0,
            'avg_throughput': sum(throughputs) / len(throughputs) if throughputs else 0
        }
        
        # Identify bottlenecks
        if analysis['summary']['avg_duration'] > 60:  # More than 1 minute average
            analysis['bottlenecks'].append('slow_processing')
            analysis['recommendations'].append('Consider enabling streaming processing for large files')
        
        if analysis['summary']['max_memory_peak'] > self.memory_manager.max_memory_mb * 0.8:
            analysis['bottlenecks'].append('high_memory_usage')
            analysis['recommendations'].append('Reduce chunk size or enable more aggressive memory management')
        
        if analysis['summary']['avg_throughput'] < 1:  # Less than 1 item per second
            analysis['bottlenecks'].append('low_throughput')
            analysis['recommendations'].append('Consider increasing concurrency or optimizing extraction logic')
        
        # Suggest optimizations
        failed_operations = [m for m in metrics if m.status == ProcessingStatus.FAILED]
        if len(failed_operations) / len(metrics) > 0.1:  # More than 10% failure rate
            analysis['optimizations'].append('improve_error_handling')
            analysis['recommendations'].append('Implement more robust error handling and retry logic')
        
        return analysis
    
    async def apply_automatic_optimizations(self) -> Dict[str, Any]:
        """
        Apply automatic performance optimizations.
        
        Returns:
            Dictionary describing applied optimizations
        """
        optimizations_applied = {
            'memory_optimizations': [],
            'processing_optimizations': [],
            'configuration_changes': []
        }
        
        try:
            # Get current performance summary
            perf_summary = self.performance_monitor.get_performance_summary()
            memory_summary = perf_summary['memory_summary']
            
            # Apply memory optimizations
            if memory_summary.get('memory_utilization', 0) > 0.8:
                self.memory_manager.optimize_for_large_files()
                optimizations_applied['memory_optimizations'].append('enabled_large_file_mode')
            
            # Apply processing optimizations based on success rate
            if perf_summary.get('success_rate', 1.0) < 0.9:
                # Reduce concurrency to improve stability
                if self.performance_monitor.max_concurrent_operations > 2:
                    self.performance_monitor.max_concurrent_operations -= 1
                    optimizations_applied['processing_optimizations'].append('reduced_concurrency')
            
            logger.info("Applied automatic optimizations", optimizations=optimizations_applied)
            
        except Exception as e:
            logger.error("Failed to apply automatic optimizations", error=str(e))
            optimizations_applied['error'] = str(e)
        
        return optimizations_applied


# Global performance monitor instance
_global_performance_monitor: Optional[PerformanceMonitor] = None


async def get_performance_monitor(config_manager: ConfigurationManager) -> PerformanceMonitor:
    """
    Get global performance monitor instance.
    
    Args:
        config_manager: Configuration manager instance
        
    Returns:
        PerformanceMonitor instance
    """
    global _global_performance_monitor
    
    if _global_performance_monitor is None:
        _global_performance_monitor = PerformanceMonitor(config_manager)
        await _global_performance_monitor.initialize()
    
    return _global_performance_monitor


async def cleanup_performance_monitor() -> None:
    """Clean up global performance monitor."""
    global _global_performance_monitor
    
    if _global_performance_monitor:
        await _global_performance_monitor.cleanup()
        _global_performance_monitor = None