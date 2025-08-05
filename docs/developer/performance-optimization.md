# Performance Optimization Guide

This guide provides comprehensive information on optimizing the performance of Excel Power Query Extractor. It covers profiling techniques, optimization strategies, and best practices for handling large files and complex workloads.

## Table of Contents

1. [Performance Overview](#performance-overview)
2. [Profiling and Monitoring](#profiling-and-monitoring)
3. [Memory Optimization](#memory-optimization)
4. [CPU Optimization](#cpu-optimization)
5. [I/O Optimization](#io-optimization)
6. [Batch Processing Optimization](#batch-processing-optimization)
7. [Caching Strategies](#caching-strategies)
8. [Concurrency and Parallelization](#concurrency-and-parallelization)
9. [Resource Management](#resource-management)
10. [Benchmarking](#benchmarking)

## Performance Overview

Excel Power Query Extractor is designed to handle large Excel files efficiently, but performance can vary based on file complexity, system resources, and configuration. Understanding the performance characteristics is crucial for optimizing processing times and resource usage.

### Key Performance Metrics

- **Processing Time**: Time to analyze a single file
- **Memory Usage**: RAM consumption during processing
- **CPU Utilization**: CPU efficiency and bottlenecks
- **I/O Throughput**: Disk read/write performance
- **Concurrency**: Ability to process multiple files simultaneously

### Performance Targets

- Process 50MB files in <30 seconds
- Use <2GB RAM maximum for single file processing
- Support up to 10 concurrent files
- Maintain <80% CPU utilization during normal operation

## Profiling and Monitoring

### Built-in Profiling

The application includes built-in performance monitoring:

```python
from excel_pq_extractor.utils.performance import PerformanceMonitor

# Enable performance monitoring
monitor = PerformanceMonitor()
monitor.start_monitoring()

# Your processing code here
result = await orchestrator.process_file(file_path)

# Get performance metrics
metrics = monitor.get_metrics()
print(f"Processing time: {metrics.processing_time}")
print(f"Memory usage: {metrics.memory_peak} MB")
```

### Python Profiling Tools

#### cProfile

Built-in Python profiler:

```bash
python -m cProfile -o profile_output.prof script.py
```

Analyze results:

```python
import pstats
from pstats import SortKey

stats = pstats.Stats('profile_output.prof')
stats.sort_stats(SortKey.CUMULATIVE)
stats.print_stats(20)  # Top 20 functions
```

#### line_profiler

Line-by-line profiling:

```bash
pip install line_profiler
```

```python
@profile
def slow_function():
    # Code to profile
    pass
```

```bash
kernprof -l -v script.py
```

#### memory_profiler

Memory usage profiling:

```bash
pip install memory-profiler
```

```python
from memory_profiler import profile

@profile
def memory_intensive_function():
    # Code to profile
    pass
```

```bash
python -m memory_profiler script.py
```

### Custom Performance Metrics

Implement custom metrics collection:

```python
from excel_pq_extractor.utils.performance import PerformanceMetric

class CustomPerformanceAnalyzer:
    def __init__(self):
        self.metrics = []
    
    def start_timing(self, operation_name: str):
        """Start timing an operation."""
        metric = PerformanceMetric(
            metric_name=operation_name,
            value=0,
            unit="seconds",
            context={"start_time": time.time()}
        )
        self.metrics.append(metric)
    
    def end_timing(self, operation_name: str):
        """End timing an operation."""
        for metric in self.metrics:
            if metric.metric_name == operation_name and "start_time" in metric.context:
                elapsed = time.time() - metric.context["start_time"]
                metric.value = elapsed
                metric.context["end_time"] = time.time()
```

## Memory Optimization

### Memory Monitoring

Monitor memory usage during processing:

```python
from excel_pq_extractor.utils.memory import MemoryMonitor

# Monitor memory usage
memory_monitor = MemoryMonitor()
memory_monitor.start_monitoring()

# Check memory usage periodically
current_usage = memory_monitor.get_memory_usage()
if current_usage > 1500:  # 1.5GB
    # Trigger garbage collection or optimize
    import gc
    gc.collect()
```

### Memory-Efficient Processing

#### Streaming Large Files

Process large files in chunks:

```python
class StreamingProcessor:
    def __init__(self, chunk_size: int = 1024 * 1024):  # 1MB chunks
        self.chunk_size = chunk_size
    
    async def process_large_file(self, file_path: Path):
        """Process large file in chunks."""
        async with aiofiles.open(file_path, 'rb') as f:
            while True:
                chunk = await f.read(self.chunk_size)
                if not chunk:
                    break
                # Process chunk
                await self.process_chunk(chunk)
```

#### Object Pooling

Reuse expensive objects:

```python
class ObjectPool:
    def __init__(self, create_func, max_size: int = 10):
        self.create_func = create_func
        self.pool = []
        self.max_size = max_size
        self.in_use = 0
    
    def acquire(self):
        """Acquire an object from the pool."""
        if self.pool:
            obj = self.pool.pop()
        else:
            obj = self.create_func()
        self.in_use += 1
        return obj
    
    def release(self, obj):
        """Release an object back to the pool."""
        self.in_use -= 1
        if len(self.pool) < self.max_size:
            self.pool.append(obj)
```

### Garbage Collection Optimization

Configure garbage collection for performance:

```python
import gc

# Adjust garbage collection thresholds
gc.set_threshold(700, 10, 10)

# Disable garbage collection during critical sections
gc.disable()
try:
    # Performance-critical code
    pass
finally:
    gc.enable()
    gc.collect()  # Force collection after critical section
```

## CPU Optimization

### Algorithm Optimization

#### Efficient Data Structures

Use appropriate data structures for performance:

```python
# Use sets for membership testing
valid_names = {"name1", "name2", "name3"}
if name in valid_names:  # O(1) lookup
    pass

# Use dictionaries for key-value lookups
lookup_table = {"key1": "value1", "key2": "value2"}
value = lookup_table.get("key1")  # O(1) lookup

# Use collections.deque for queues
from collections import deque
queue = deque()
queue.append(item)
item = queue.popleft()
```

#### Avoiding Redundant Operations

Cache expensive computations:

```python
from functools import lru_cache

class OptimizedProcessor:
    @lru_cache(maxsize=128)
    def expensive_computation(self, param):
        # Expensive computation
        return result
    
    def process_data(self, data):
        # Use cached results when possible
        result = self.expensive_computation(data.param)
        return result
```

### Parallel Processing

Use multiprocessing for CPU-intensive tasks:

```python
from multiprocessing import Pool
from concurrent.futures import ProcessPoolExecutor

class ParallelProcessor:
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or os.cpu_count()
    
    def process_in_parallel(self, items, process_func):
        """Process items in parallel using multiple processes."""
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            results = list(executor.map(process_func, items))
        return results
```

## I/O Optimization

### File I/O Optimization

#### Asynchronous I/O

Use async I/O for better performance:

```python
import aiofiles

class AsyncFileProcessor:
    async def process_file_async(self, file_path: Path):
        """Process file using async I/O."""
        async with aiofiles.open(file_path, 'r') as f:
            content = await f.read()
            # Process content
            return result
```

#### Buffered I/O

Use buffered reading for large files:

```python
class BufferedFileProcessor:
    def __init__(self, buffer_size: int = 8192):
        self.buffer_size = buffer_size
    
    def process_large_file(self, file_path: Path):
        """Process large file with buffering."""
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(self.buffer_size)
                if not chunk:
                    break
                # Process chunk
```

### Memory-Mapped Files

For very large files, use memory mapping:

```python
import mmap

class MemoryMappedProcessor:
    def process_with_mmap(self, file_path: Path):
        """Process file using memory mapping."""
        with open(file_path, 'rb') as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mmapped_file:
                # Process mmapped_file
                pass
```

## Batch Processing Optimization

### Concurrent File Processing

Process multiple files concurrently:

```python
import asyncio
from asyncio import Semaphore

class BatchProcessor:
    def __init__(self, max_concurrent: int = 5):
        self.max_concurrent = max_concurrent
        self.semaphore = Semaphore(max_concurrent)
    
    async def process_batch(self, file_paths: List[Path]):
        """Process multiple files concurrently."""
        tasks = [self.process_file_with_limit(path) for path in file_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    
    async def process_file_with_limit(self, file_path: Path):
        """Process file with concurrency limit."""
        async with self.semaphore:
            return await self.process_file(file_path)
```

### Resource-Aware Scheduling

Adjust concurrency based on system resources:

```python
from excel_pq_extractor.utils.memory import MemoryMonitor

class AdaptiveBatchProcessor:
    def __init__(self):
        self.memory_monitor = MemoryMonitor()
        self.base_concurrency = 5
        self.max_concurrency = 10
    
    def get_optimal_concurrency(self):
        """Determine optimal concurrency based on system resources."""
        memory_usage = self.memory_monitor.get_memory_usage_percent()
        
        if memory_usage > 80:
            return 2  # Reduce concurrency
        elif memory_usage > 60:
            return self.base_concurrency
        else:
            return self.max_concurrency
```

## Caching Strategies

### Multi-Level Caching

Implement caching at multiple levels:

```python
from diskcache import Cache

class MultiLevelCache:
    def __init__(self, cache_dir: Path = ".cache"):
        self.memory_cache = {}
        self.disk_cache = Cache(cache_dir)
        self.max_memory_entries = 1000
    
    def get(self, key: str):
        """Get value from cache."""
        # Check memory cache first
        if key in self.memory_cache:
            return self.memory_cache[key]
        
        # Check disk cache
        value = self.disk_cache.get(key)
        if value is not None:
            # Promote to memory cache
            self.memory_cache[key] = value
            if len(self.memory_cache) > self.max_memory_entries:
                # Remove oldest entry
                oldest_key = next(iter(self.memory_cache))
                del self.memory_cache[oldest_key]
        
        return value
    
    def set(self, key