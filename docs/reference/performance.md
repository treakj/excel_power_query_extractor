# Performance Reference

This reference document provides detailed information about performance characteristics, optimization techniques, and monitoring capabilities of Excel Power Query Extractor.

## Overview

Excel Power Query Extractor is designed for efficient processing of Excel files with Power Query connections. This document covers performance metrics, optimization strategies, and monitoring techniques to help you achieve optimal performance.

## Performance Metrics

### Processing Time

Processing time varies based on file complexity and system resources:

| File Type | Size Range | Typical Processing Time |
|-----------|------------|------------------------|
| Simple files | < 1 MB | 1-5 seconds |
| Medium files | 1-10 MB | 5-30 seconds |
| Large files | 10-50 MB | 30-120 seconds |
| Very large files | > 50 MB | 120+ seconds |

### Memory Usage

Memory consumption depends on file size and analysis complexity:

| File Size | Memory Usage (Approximate) |
|-----------|---------------------------|
| < 1 MB | 50-100 MB |
| 1-10 MB | 100-500 MB |
| 10-50 MB | 500-2000 MB |
| > 50 MB | 2000+ MB |

### CPU Utilization

CPU usage patterns during processing:

- **File Extraction**: 20-40% CPU utilization
- **M Code Parsing**: 40-60% CPU utilization
- **Dependency Analysis**: 30-50% CPU utilization
- **Security Scanning**: 50-80% CPU utilization
- **Report Generation**: 20-40% CPU utilization

## Performance Optimization

### Configuration-Based Optimization

#### Memory Management

Optimize memory usage through configuration:

```yaml
# config/performance-optimized.yaml
processing:
  max_memory_mb: 4096
  enable_streaming: true
  chunk_size_mb: 25

caching:
  enabled: true
  max_size_mb: 1000
  l1_max_size_mb: 200
  l2_max_size_mb: 800

performance:
  enable_gc_optimization: true
  adaptive_tuning_enabled: true
  memory_warning_threshold: 0.7
  memory_critical_threshold: 0.85
```

#### Parallel Processing

Configure parallel processing for batch operations:

```bash
# Optimize for system resources
CPU_CORES=$(nproc)
OPTIMAL_PARALLEL=$((CPU_CORES * 2))

excel-pq-extractor batch ./files/ \
  --parallel $OPTIMAL_PARALLEL \
  --config config/high-performance.yaml
```

#### Streaming Processing

Enable streaming for large files:

```yaml
# config/streaming.yaml
processing:
  enable_streaming: true
  chunk_size_mb: 50
  max_memory_mb: 2048

caching:
  enabled: true
  max_size_mb: 500
```

### System-Level Optimization

#### Resource Allocation

Calculate optimal resource allocation:

```bash
# Calculate memory per concurrent process
TOTAL_RAM=$(free -m | awk '/^Mem:/{print $2}')
CONCURRENT_PROCESSES=10
MEMORY_PER_PROCESS=$((TOTAL_RAM / CONCURRENT_PROCESSES / 2))

# Set environment variables
export EXCEL_PQ_PROCESSING_MAX_MEMORY_MB=$MEMORY_PER_PROCESS
export EXCEL_PQ_PROCESSING_CONCURRENT_FILES=$CONCURRENT_PROCESSES
```

#### File System Optimization

Optimize file system for processing:

```bash
# Use SSD storage for processing directory
# Mount with optimized options
mount -o noatime,data=writeback /dev/ssd /processing

# Set appropriate I/O scheduler
echo deadline > /sys/block/sda/queue/scheduler
```

### Algorithmic Optimization

#### Query Optimization

Optimize M code for better performance:

```m
// Inefficient - Processes all rows
let
    Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
    FilteredRows = Table.SelectRows(Source, each [Status] = "Active")
in
    FilteredRows

// Efficient - Uses indexed filtering when possible
let
    Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
    // Ensure Status column is properly typed
    TypedData = Table.TransformColumnTypes(Source, {{"Status", type text}}),
    FilteredRows = Table.SelectRows(TypedData, each [Status] = "Active")
in
    FilteredRows
```

#### Dependency Analysis Optimization

Optimize dependency analysis for complex queries:

```python
# Reduce dependency analysis complexity
def optimize_dependency_analysis(queries):
    # Group related queries
    query_groups = group_queries_by_complexity(queries)
    
    # Process simple queries first
    simple_results = analyze_simple_dependencies(query_groups['simple'])
    
    # Process complex queries with additional resources
    complex_results = analyze_complex_dependencies(
        query_groups['complex'],
        max_memory=4096,
        timeout=3600
    )
    
    return merge_analysis_results(simple_results, complex_results)
```

## Performance Monitoring

### Built-in Monitoring

Excel Power Query Extractor includes built-in performance monitoring:

```yaml
# config/monitoring.yaml
performance:
  enable_monitoring: true
  metrics_collection_interval: 30
  enable_detailed_profiling: true
  
logging:
  level: "INFO"
  file_enabled: true
  file_path: "logs/performance.log"
```

### Custom Monitoring Integration

Integrate with external monitoring systems:

```python
# prometheus_metrics.py
from prometheus_client import Counter, Histogram, Gauge
import time

# Define metrics
files_processed = Counter('excel_pq_files_processed_total', 'Total files processed')
processing_time = Histogram('excel_pq_processing_duration_seconds', 'Processing time distribution')
memory_usage = Gauge('excel_pq_memory_usage_mb', 'Current memory usage')

class PerformanceMonitor:
    def __init__(self):
        self.start_time = None
    
    def start_processing(self, file_path):
        self.start_time = time.time()
        files_processed.inc()
    
    def end_processing(self, success=True):
        if self.start_time:
            duration = time.time() - self.start_time
            processing_time.observe(duration)
            if success:
                processing_time.labels(status='success').observe(duration)
            else:
                processing_time.labels(status='failure').observe(duration)
```

### Performance Profiling

Profile performance bottlenecks:

```bash
# Enable detailed profiling
excel-pq-extractor analyze file.xlsx --profile --log-level DEBUG

# Generate performance report
excel-pq-extractor benchmark file.xlsx --iterations 10 --output performance-report.json
```

## Scalability Considerations

### Horizontal Scaling

Scale processing across multiple machines:

```bash
# Distribute files across multiple processors
find ./large-batch/ -name "*.xlsx" | split -l 100 - batch-

# Process each batch on different machines
for batch in batch-*; do
    ssh processor-$(shuf -i 1-5 -n 1) \
        "excel-pq-extractor batch $batch --output results/$batch/"
done
```

### Vertical Scaling

Scale processing on a single machine:

```yaml
# config/high-performance.yaml
processing:
  max_file_size_mb: 200
  max_memory_mb: 8192
  timeout_seconds: 14400
  concurrent_files: 20

performance:
  enable_monitoring: true
  adaptive_tuning_enabled: true
  enable_gc_optimization: true
```

### Cloud Scaling

Deploy in cloud environments for elastic scaling:

```yaml
# Kubernetes deployment configuration
apiVersion: apps/v1
kind: Deployment
metadata:
  name: excel-pq-processor
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: excel-pq-extractor
        image: excel-pq-extractor:latest
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
        env:
        - name: EXCEL_PQ_PROCESSING_MAX_MEMORY_MB
          value: "3072"
        - name: EXCEL_PQ_PROCESSING_CONCURRENT_FILES
          value: "5"
```

## Performance Testing

### Benchmarking Framework

Use built-in benchmarking tools:

```bash
# Run performance benchmark
excel-pq-extractor benchmark sample-file.xlsx \
  --iterations 100 \
  --profile \
  --output benchmark-results.json

# Compare performance between versions
excel-pq-extractor benchmark sample-file.xlsx \
  --compare-versions v1.0 v1.1 \
  --output comparison-report.html
```

### Load Testing

Perform load testing with multiple concurrent operations:

```python
# load_test.py
import asyncio
import time
from pathlib import Path

async def load_test(files, concurrent_operations=10):
    """Perform load testing with concurrent operations."""
    semaphore = asyncio.Semaphore(concurrent_operations)
    
    async def process_with_limit(file_path):
        async with semaphore:
            start_time = time.time()
            try:
                # Process file
                result = await process_file(file_path)
                duration = time.time() - start_time
                return {
                    'file': file_path,
                    'success': True,
                    'duration': duration,
                    'result': result
                }
            except Exception as e:
                duration = time.time() - start_time
                return {
                    'file': file_path,
                    'success': False,
                    'duration': duration,
                    'error': str(e)
                }
    
    # Process all files concurrently
    tasks = [process_with_limit(file) for file in files]
    results = await asyncio.gather(*tasks)
    
    return