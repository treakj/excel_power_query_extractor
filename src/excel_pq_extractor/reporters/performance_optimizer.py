"""
Performance optimization system for Excel Power Query Extractor reports.

This module provides performance optimization capabilities including streaming
generation, parallel processing, memory management, and progress tracking.
"""

import asyncio
import gc
import multiprocessing as mp
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, AsyncGenerator, Callable, Dict, List, Optional, Tuple, Union
import time

import structlog
import psutil

from ..core.exceptions import ReportGenerationError, MemoryError, TimeoutError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.memory import MemoryManager


logger = get_logger(__name__)


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization."""
    
    # Parallel processing
    max_workers: Optional[int] = None
    use_process_pool: bool = True
    chunk_size: int = 100
    
    # Memory management
    max_memory_mb: int = 1024
    memory_check_interval: int = 10
    enable_gc_optimization: bool = True
    
    # Streaming
    enable_streaming: bool = True
    stream_buffer_size: int = 8192
    stream_chunk_size: int = 1000
    
    # Progress tracking
    enable_progress_tracking: bool = True
    progress_update_interval: float = 1.0
    
    # Timeouts
    operation_timeout: int = 300
    chunk_timeout: int = 60
    
    # Caching
    enable_result_caching: bool = True
    cache_intermediate_results: bool = True


@dataclass
class ProgressInfo:
    """Progress tracking information."""
    
    current_step: str
    completed_items: int
    total_items: int
    elapsed_time: float
    estimated_remaining: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    
    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage."""
        if self.total_items == 0:
            return 100.0
        return (self.completed_items / self.total_items) * 100.0


class ProgressTracker:
    """Progress tracking for long-running operations."""
    
    def __init__(self, total_items: int, update_interval: float = 1.0):
        """
        Initialize progress tracker.
        
        Args:
            total_items: Total number of items to process
            update_interval: Interval between progress updates in seconds
        """
        self.total_items = total_items
        self.update_interval = update_interval
        self.completed_items = 0
        self.current_step = "Initializing"
        self.start_time = time.time()
        self.last_update = 0
        self.callbacks: List[Callable[[ProgressInfo], None]] = []
    
    def add_callback(self, callback: Callable[[ProgressInfo], None]) -> None:
        """Add a progress update callback."""
        self.callbacks.append(callback)
    
    def update(self, completed: int, step: str = None) -> None:
        """Update progress."""
        self.completed_items = completed
        if step:
            self.current_step = step
        
        current_time = time.time()
        if current_time - self.last_update >= self.update_interval:
            self._notify_callbacks()
            self.last_update = current_time
    
    def increment(self, step: str = None) -> None:
        """Increment progress by one."""
        self.update(self.completed_items + 1, step)
    
    def _notify_callbacks(self) -> None:
        """Notify all registered callbacks."""
        elapsed_time = time.time() - self.start_time
        
        # Estimate remaining time
        estimated_remaining = None
        if self.completed_items > 0:
            rate = self.completed_items / elapsed_time
            remaining_items = self.total_items - self.completed_items
            estimated_remaining = remaining_items / rate if rate > 0 else None
        
        # Get memory usage
        memory_usage_mb = psutil.Process().memory_info().rss / (1024 * 1024)
        
        progress_info = ProgressInfo(
            current_step=self.current_step,
            completed_items=self.completed_items,
            total_items=self.total_items,
            elapsed_time=elapsed_time,
            estimated_remaining=estimated_remaining,
            memory_usage_mb=memory_usage_mb
        )
        
        for callback in self.callbacks:
            try:
                callback(progress_info)
            except Exception as e:
                logger.warning("Progress callback failed", error=str(e))


class StreamingReportGenerator:
    """Streaming report generator for large datasets."""
    
    def __init__(self, config: PerformanceConfig):
        """
        Initialize streaming generator.
        
        Args:
            config: Performance configuration
        """
        self.config = config
        self.buffer_size = config.stream_buffer_size
        self.chunk_size = config.stream_chunk_size
    
    async def generate_json_stream(
        self,
        data: ConsolidatedReport,
        output_path: Path,
        progress_tracker: Optional[ProgressTracker] = None
    ) -> None:
        """
        Generate JSON report using streaming.
        
        Args:
            data: Consolidated report data
            output_path: Output file path
            progress_tracker: Optional progress tracker
        """
        logger.debug("Starting streaming JSON generation")
        
        try:
            with open(output_path, 'w', encoding='utf-8', buffering=self.buffer_size) as f:
                # Write opening brace
                f.write('{\n')
                
                # Stream metadata
                await self._stream_json_section(f, "metadata", data.metadata, progress_tracker)
                f.write(',\n')
                
                # Stream queries in chunks
                await self._stream_queries_json(f, data.queries, progress_tracker)
                f.write(',\n')
                
                # Stream other sections
                if data.parsed_code:
                    await self._stream_json_section(f, "parsed_code", data.parsed_code, progress_tracker)
                    f.write(',\n')
                
                if data.dependencies:
                    await self._stream_json_section(f, "dependencies", data.dependencies, progress_tracker)
                    f.write(',\n')
                
                if data.security:
                    await self._stream_json_section(f, "security", data.security, progress_tracker)
                    f.write(',\n')
                
                # Stream statistics
                await self._stream_json_section(f, "statistics", data.statistics, progress_tracker)
                f.write(',\n')
                
                # Write generation timestamp
                f.write(f'"generation_timestamp": "{data.generation_timestamp.isoformat()}"\n')
                
                # Write closing brace
                f.write('}\n')
            
            logger.debug("Streaming JSON generation completed")
            
        except Exception as e:
            logger.error("Streaming JSON generation failed", error=str(e))
            raise ReportGenerationError(f"Streaming JSON generation failed: {e}")
    
    async def _stream_json_section(
        self,
        file_handle,
        section_name: str,
        data: Any,
        progress_tracker: Optional[ProgressTracker] = None
    ) -> None:
        """Stream a JSON section."""
        import json
        
        if progress_tracker:
            progress_tracker.update(progress_tracker.completed_items, f"Streaming {section_name}")
        
        # Write section header
        file_handle.write(f'"{section_name}": ')
        
        # Serialize and write data
        json_data = json.dumps(data, default=str, ensure_ascii=False)
        file_handle.write(json_data)
        
        # Yield control to allow other operations
        await asyncio.sleep(0)
    
    async def _stream_queries_json(
        self,
        file_handle,
        queries: List,
        progress_tracker: Optional[ProgressTracker] = None
    ) -> None:
        """Stream queries in chunks to manage memory."""
        import json
        
        file_handle.write('"queries": [\n')
        
        total_queries = len(queries)
        for i in range(0, total_queries, self.chunk_size):
            chunk = queries[i:i + self.chunk_size]
            
            for j, query in enumerate(chunk):
                if i + j > 0:  # Add comma for all but first item
                    file_handle.write(',\n')
                
                # Serialize query
                query_dict = {
                    "connection_id": query.connection_id,
                    "name": query.name,
                    "description": query.description,
                    "connection_type": query.connection_type,
                    "m_code_length": len(query.m_code_raw),
                    "last_refresh": query.last_refresh.isoformat() if query.last_refresh else None,
                }
                
                json_data = json.dumps(query_dict, default=str, ensure_ascii=False, indent=2)
                file_handle.write(json_data)
                
                if progress_tracker:
                    progress_tracker.increment(f"Processing query {i + j + 1}/{total_queries}")
            
            # Flush buffer and yield control
            file_handle.flush()
            await asyncio.sleep(0)
            
            # Force garbage collection for large chunks
            if self.config.enable_gc_optimization and i % (self.chunk_size * 10) == 0:
                gc.collect()
        
        file_handle.write('\n]')


class ParallelReportProcessor:
    """Parallel processing for report generation."""
    
    def __init__(self, config: PerformanceConfig):
        """
        Initialize parallel processor.
        
        Args:
            config: Performance configuration
        """
        self.config = config
        self.max_workers = config.max_workers or min(32, (mp.cpu_count() or 1) + 4)
        self.use_process_pool = config.use_process_pool
        self.chunk_size = config.chunk_size
    
    async def generate_multiple_formats(
        self,
        data: ConsolidatedReport,
        formats: List[str],
        output_dir: Path,
        progress_tracker: Optional[ProgressTracker] = None
    ) -> Dict[str, Path]:
        """
        Generate multiple report formats in parallel.
        
        Args:
            data: Consolidated report data
            formats: List of formats to generate
            output_dir: Output directory
            progress_tracker: Optional progress tracker
            
        Returns:
            Dictionary mapping format names to output paths
        """
        logger.debug("Starting parallel format generation", formats=formats)
        
        try:
            # Prepare tasks
            tasks = []
            for format_name in formats:
                output_path = output_dir / f"report.{self._get_file_extension(format_name)}"
                task = self._create_format_task(data, format_name, output_path)
                tasks.append((format_name, task))
            
            # Execute tasks in parallel
            results = {}
            
            if self.use_process_pool:
                results = await self._execute_with_process_pool(tasks, progress_tracker)
            else:
                results = await self._execute_with_thread_pool(tasks, progress_tracker)
            
            logger.debug("Parallel format generation completed", results=list(results.keys()))
            return results
            
        except Exception as e:
            logger.error("Parallel format generation failed", error=str(e))
            raise ReportGenerationError(f"Parallel format generation failed: {e}")
    
    async def process_queries_parallel(
        self,
        queries: List,
        processor_func: Callable,
        progress_tracker: Optional[ProgressTracker] = None
    ) -> List[Any]:
        """
        Process queries in parallel chunks.
        
        Args:
            queries: List of queries to process
            processor_func: Function to process each query
            progress_tracker: Optional progress tracker
            
        Returns:
            List of processed results
        """
        logger.debug("Starting parallel query processing", total_queries=len(queries))
        
        try:
            # Split queries into chunks
            chunks = [
                queries[i:i + self.chunk_size]
                for i in range(0, len(queries), self.chunk_size)
            ]
            
            # Process chunks in parallel
            results = []
            
            executor_class = ProcessPoolExecutor if self.use_process_pool else ThreadPoolExecutor
            
            with executor_class(max_workers=self.max_workers) as executor:
                # Submit all chunks
                future_to_chunk = {
                    executor.submit(self._process_query_chunk, chunk, processor_func): chunk
                    for chunk in chunks
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_chunk, timeout=self.config.operation_timeout):
                    chunk = future_to_chunk[future]
                    try:
                        chunk_results = future.result(timeout=self.config.chunk_timeout)
                        results.extend(chunk_results)
                        
                        if progress_tracker:
                            progress_tracker.update(
                                len(results),
                                f"Processed {len(results)}/{len(queries)} queries"
                            )
                        
                    except Exception as e:
                        logger.error("Query chunk processing failed", error=str(e))
                        raise
            
            logger.debug("Parallel query processing completed", total_results=len(results))
            return results
            
        except Exception as e:
            logger.error("Parallel query processing failed", error=str(e))
            raise ReportGenerationError(f"Parallel query processing failed: {e}")
    
    def _create_format_task(self, data: ConsolidatedReport, format_name: str, output_path: Path) -> Callable:
        """Create a task for generating a specific format."""
        def task():
            # This would be implemented to call the appropriate reporter
            # For now, return a placeholder
            return output_path
        
        return task
    
    async def _execute_with_process_pool(
        self,
        tasks: List[Tuple[str, Callable]],
        progress_tracker: Optional[ProgressTracker] = None
    ) -> Dict[str, Path]:
        """Execute tasks using process pool."""
        results = {}
        
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_format = {
                executor.submit(task): format_name
                for format_name, task in tasks
            }
            
            # Collect results
            for future in as_completed(future_to_format, timeout=self.config.operation_timeout):
                format_name = future_to_format[future]
                try:
                    result = future.result(timeout=self.config.chunk_timeout)
                    results[format_name] = result
                    
                    if progress_tracker:
                        progress_tracker.increment(f"Completed {format_name} format")
                    
                except Exception as e:
                    logger.error("Format generation task failed", format=format_name, error=str(e))
                    raise
        
        return results
    
    async def _execute_with_thread_pool(
        self,
        tasks: List[Tuple[str, Callable]],
        progress_tracker: Optional[ProgressTracker] = None
    ) -> Dict[str, Path]:
        """Execute tasks using thread pool."""
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_format = {
                executor.submit(task): format_name
                for format_name, task in tasks
            }
            
            # Collect results
            for future in as_completed(future_to_format, timeout=self.config.operation_timeout):
                format_name = future_to_format[future]
                try:
                    result = future.result(timeout=self.config.chunk_timeout)
                    results[format_name] = result
                    
                    if progress_tracker:
                        progress_tracker.increment(f"Completed {format_name} format")
                    
                except Exception as e:
                    logger.error("Format generation task failed", format=format_name, error=str(e))
                    raise
        
        return results
    
    def _process_query_chunk(self, chunk: List, processor_func: Callable) -> List[Any]:
        """Process a chunk of queries."""
        return [processor_func(query) for query in chunk]
    
    def _get_file_extension(self, format_name: str) -> str:
        """Get file extension for format."""
        extensions = {
            "json": "json",
            "html": "html",
            "excel": "xlsx",
            "csv": "csv",
            "pdf": "pdf",
            "markdown": "md"
        }
        return extensions.get(format_name, "txt")


class PerformanceOptimizer:
    """
    Main performance optimization coordinator.
    
    Coordinates streaming, parallel processing, memory management,
    and progress tracking for optimal report generation performance.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize performance optimizer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self._initialized = False
        
        # Load performance configuration
        self.perf_config = self._load_performance_config()
        
        # Initialize components
        self.streaming_generator = StreamingReportGenerator(self.perf_config)
        self.parallel_processor = ParallelReportProcessor(self.perf_config)
        self.memory_manager = MemoryManager(self.perf_config.max_memory_mb)
    
    async def initialize(self) -> None:
        """Initialize the performance optimizer."""
        if self._initialized:
            return
        
        logger.info("Initializing performance optimizer")
        
        try:
            await self.memory_manager.initialize()
            self._initialized = True
            logger.info("Performance optimizer initialized successfully")
            
        except Exception as e:
            logger.error("Performance optimizer initialization failed", error=str(e))
            raise ReportGenerationError(f"Performance optimizer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up optimizer resources."""
        logger.info("Cleaning up performance optimizer")
        
        if hasattr(self, 'memory_manager'):
            await self.memory_manager.cleanup()
        
        # Force garbage collection
        if self.perf_config.enable_gc_optimization:
            gc.collect()
        
        self._initialized = False
    
    async def optimize_report_generation(
        self,
        data: ConsolidatedReport,
        formats: List[str],
        output_dir: Path,
        progress_callback: Optional[Callable[[ProgressInfo], None]] = None
    ) -> Dict[str, Path]:
        """
        Generate reports with performance optimization.
        
        Args:
            data: Consolidated report data
            formats: List of formats to generate
            output_dir: Output directory
            progress_callback: Optional progress callback
            
        Returns:
            Dictionary mapping format names to output paths
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Starting optimized report generation", formats=formats)
        
        try:
            # Set up progress tracking
            progress_tracker = None
            if self.perf_config.enable_progress_tracking:
                progress_tracker = ProgressTracker(
                    total_items=len(formats),
                    update_interval=self.perf_config.progress_update_interval
                )
                if progress_callback:
                    progress_tracker.add_callback(progress_callback)
            
            # Monitor memory usage
            memory_monitor = None
            if self.perf_config.max_memory_mb:
                memory_monitor = self._start_memory_monitoring()
            
            try:
                # Determine optimization strategy
                if len(formats) > 1:
                    # Multiple formats - use parallel processing
                    results = await self.parallel_processor.generate_multiple_formats(
                        data, formats, output_dir, progress_tracker
                    )
                else:
                    # Single format - use streaming if appropriate
                    format_name = formats[0]
                    output_path = output_dir / f"report.{self.parallel_processor._get_file_extension(format_name)}"
                    
                    if format_name == "json" and self.perf_config.enable_streaming:
                        await self.streaming_generator.generate_json_stream(
                            data, output_path, progress_tracker
                        )
                    else:
                        # Use regular generation
                        # This would call the appropriate reporter
                        pass
                    
                    results = {format_name: output_path}
                
                logger.debug("Optimized report generation completed", results=list(results.keys()))
                return results
                
            finally:
                # Stop memory monitoring
                if memory_monitor:
                    self._stop_memory_monitoring(memory_monitor)
            
        except Exception as e:
            logger.error("Optimized report generation failed", error=str(e))
            raise ReportGenerationError(f"Optimized report generation failed: {e}")
    
    def _load_performance_config(self) -> PerformanceConfig:
        """Load performance configuration from config manager."""
        return PerformanceConfig(
            max_workers=self.config_manager.get("performance.max_workers"),
            use_process_pool=self.config_manager.get("performance.use_process_pool", True),
            chunk_size=self.config_manager.get("performance.chunk_size", 100),
            max_memory_mb=self.config_manager.get("performance.max_memory_mb", 1024),
            enable_streaming=self.config_manager.get("performance.enable_streaming", True),
            enable_progress_tracking=self.config_manager.get("performance.enable_progress_tracking", True),
            operation_timeout=self.config_manager.get("performance.operation_timeout", 300),
            enable_result_caching=self.config_manager.get("performance.enable_result_caching", True),
        )
    
    def _start_memory_monitoring(self) -> threading.Thread:
        """Start memory monitoring thread."""
        def monitor_memory():
            while getattr(threading.current_thread(), "do_run", True):
                try:
                    memory_usage = psutil.Process().memory_info().rss / (1024 * 1024)
                    if memory_usage > self.perf_config.max_memory_mb:
                        logger.warning("Memory usage exceeded limit", 
                                     usage_mb=memory_usage, 
                                     limit_mb=self.perf_config.max_memory_mb)
                        
                        # Force garbage collection
                        if self.perf_config.enable_gc_optimization:
                            gc.collect()
                    
                    time.sleep(self.perf_config.memory_check_interval)
                    
                except Exception as e:
                    logger.error("Memory monitoring error", error=str(e))
                    break
        
        monitor_thread = threading.Thread(target=monitor_memory, daemon=True)
        monitor_thread.start()
        return monitor_thread
    
    def _stop_memory_monitoring(self, monitor_thread: threading.Thread) -> None:
        """Stop memory monitoring thread."""
        monitor_thread.do_run = False
        monitor_thread.join(timeout=1.0)


# Utility functions for performance optimization
def optimize_for_large_datasets(data: ConsolidatedReport) -> ConsolidatedReport:
    """Optimize report data for large datasets."""
    # Implement data optimization strategies
    # For example, truncate very long M code, limit query details, etc.
    return data


def estimate_memory_usage(data: ConsolidatedReport) -> float:
    """Estimate memory usage for report data in MB."""
    import sys
    
    # Rough estimation based on object sizes
    total_size = sys.getsizeof(data)
    
    # Add size of queries and M code
    for query in data.queries:
        total_size += sys.getsizeof(query)
        total_size += len(query.m_code_raw.encode('utf-8'))
    
    # Add size of parsed code
    for ast in data.parsed_code:
        total_size += sys.getsizeof(ast)
    
    # Convert to MB
    return total_size / (1024 * 1024)


def should_use_streaming(data: ConsolidatedReport, format_name: str) -> bool:
    """Determine if streaming should be used for the given data and format."""
    # Use streaming for large datasets or specific formats
    estimated_memory = estimate_memory_usage(data)
    
    # Use streaming if estimated memory > 100MB or many queries
    return (
        estimated_memory > 100 or
        len(data.queries) > 1000 or
        format_name in ["json", "csv"]
    )