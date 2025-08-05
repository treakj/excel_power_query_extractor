# Code Examples

This guide provides practical code examples demonstrating how to use Excel Power Query Extractor in various scenarios. These examples will help you understand how to integrate the tool into your workflows and extend its functionality.

## Table of Contents

1. [Basic Usage Examples](#basic-usage-examples)
2. [Advanced Analysis Examples](#advanced-analysis-examples)
3. [Custom Integration Examples](#custom-integration-examples)
4. [Plugin Development Examples](#plugin-development-examples)
5. [Performance Optimization Examples](#performance-optimization-examples)

## Basic Usage Examples

### Simple File Analysis

```python
import asyncio
from pathlib import Path
from excel_pq_extractor import OrchestrationManager, ConfigurationManager, ProcessingOptions

async def basic_analysis():
    """Basic example of analyzing a single Excel file."""
    # Initialize configuration
    config = ConfigurationManager()
    await config.initialize()
    
    # Create orchestrator
    orchestrator = OrchestrationManager(config)
    await orchestrator.initialize()
    
    # Set processing options
    options = ProcessingOptions(
        include_security_scan=True,
        include_dependency_analysis=True,
        output_formats=["json", "html"]
    )
    
    # Process file
    result = await orchestrator.process_file(
        Path("example.xlsx"), 
        options
    )
    
    if result.success:
        print(f"Found {len(result.data.queries)} Power Query connections")
        print(f"Security risk score: {result.data.get_security_risk_score():.2f}/10.0")
    
    await orchestrator.cleanup()

# Run analysis
asyncio.run(basic_analysis())
```

### Batch Processing

```python
import asyncio
from pathlib import Path
from excel_pq_extractor import OrchestrationManager, ConfigurationManager, ProcessingOptions

async def batch_analysis():
    """Example of batch processing multiple Excel files."""
    # Initialize configuration
    config = ConfigurationManager()
    await config.initialize()
    
    # Create orchestrator
    orchestrator = OrchestrationManager(config)
    await orchestrator.initialize()
    
    # Find Excel files
    excel_files = list(Path(".").glob("*.xlsx"))
    
    # Set processing options
    options = ProcessingOptions(
        include_security_scan=True,
        include_dependency_analysis=True,
        output_formats=["json"]
    )
    
    # Process files
    results = await orchestrator.process_batch(excel_files, options)
    
    # Analyze results
    successful = sum(1 for r in results if r.success)
    print(f"Processed {len(results)} files, {successful} successful")
    
    await orchestrator.cleanup()

# Run batch analysis
asyncio.run(batch_analysis())
```

### CLI Integration

```python
import subprocess
import json
from pathlib import Path

def cli_analysis(file_path: str):
    """Example of using CLI interface from Python."""
    # Run CLI command
    result = subprocess.run([
        "excel-pq-extractor", 
        "analyze", 
        file_path,
        "--format", "json",
        "--no-security"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        # Parse JSON output
        data = json.loads(result.stdout)
        print(f"Analysis completed for {file_path}")
        return data
    else:
        print(f"Analysis failed: {result.stderr}")
        return None

# Run CLI analysis
result = cli_analysis("example.xlsx")
```

## Advanced Analysis Examples

### Custom Dependency Analysis

```python
from excel_pq_extractor.analyzers.dependency_analyzer import DependencyAnalyzer
from excel_pq_extractor.core.models import PowerQueryConnection
from typing import List
import networkx as nx

class CustomDependencyAnalyzer(DependencyAnalyzer):
    """Custom dependency analyzer with additional metrics."""
    
    def analyze_with_metrics(self, connections: List[PowerQueryConnection]):
        """Analyze dependencies with custom metrics."""
        # Get base dependency graph
        graph = self.analyze(connections)
        
        # Calculate additional metrics
        metrics = {
            "total_nodes": len(graph.nodes),
            "total_edges": len(graph.edges),
            "density": nx.density(graph),
            "avg_degree": sum(dict(graph.degree()).values()) / len(graph.nodes) if graph.nodes else 0,
            "centralization": self._calculate_centralization(graph)
        }
        
        return graph, metrics
    
    def _calculate_centralization(self, graph: nx.DiGraph) -> float:
        """Calculate graph centralization."""
        if len(graph.nodes) <= 1:
            return 0.0
        
        # Calculate centralization based on degree centrality
        degrees = [graph.degree(n) for n in graph.nodes()]
        max_degree = max(degrees) if degrees else 0
        total_degree = sum(degrees)
        
        if total_degree == 0:
            return 0.0
        
        # Centralization formula
        centralization = (len(graph.nodes) * max_degree - total_degree) / (len(graph.nodes) - 1) / (len(graph.nodes) - 2)
        return centralization

# Usage
analyzer = CustomDependencyAnalyzer()
# graph, metrics = analyzer.analyze_with_metrics(connections)
```

### Security Pattern Customization

```python
from excel_pq_extractor.security.scanner import SecurityScanner
from excel_pq_extractor.security.patterns import SecurityPattern
from excel_pq_extractor.core.models import SecuritySeverity

def add_custom_security_patterns(scanner: SecurityScanner):
    """Add custom security patterns to scanner."""
    # Define custom pattern
    custom_pattern = SecurityPattern(
        pattern_id="custom_api_key",
        name="Custom API Key Pattern",
        regex_pattern=r'["\'](?:api[_-]?key|access[_-]?token)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']',
        severity=SecuritySeverity.HIGH,
        category="credentials",
        description="Detects custom API key patterns",
        recommendation="Remove hardcoded API keys from M code"
    )
    
    # Add to scanner
    scanner.add_pattern(custom_pattern)
    
    return scanner

# Usage
# scanner = SecurityScanner(config)
# scanner = add_custom_security_patterns(scanner)
```

### Performance Analysis

```python
from excel_pq_extractor.analyzers.quality_analyzer import QualityAnalyzer
from excel_pq_extractor.core.models import PowerQueryConnection
from typing import List, Dict

class PerformanceAnalyzer(QualityAnalyzer):
    """Performance analyzer for Power Query connections."""
    
    def analyze_performance(self, connections: List[PowerQueryConnection]) -> Dict[str, any]:
        """Analyze performance characteristics of queries."""
        performance_metrics = {
            "total_queries": len(connections),
            "complex_queries": 0,
            "simple_queries": 0,
            "average_complexity": 0,
            "performance_issues": []
        }
        
        total_complexity = 0
        
        for connection in connections:
            # Analyze M code complexity
            complexity = self._calculate_complexity(connection.m_code_raw)
            total_complexity += complexity
            
            # Categorize complexity
            if complexity > 50:
                performance_metrics["complex_queries"] += 1
                performance_metrics["performance_issues"].append({
                    "query": connection.name,
                    "complexity": complexity,
                    "issue": "High complexity query"
                })
            else:
                performance_metrics["simple_queries"] += 1
        
        # Calculate average
        if connections:
            performance_metrics["average_complexity"] = total_complexity / len(connections)
        
        return performance_metrics
    
    def _calculate_complexity(self, m_code: str) -> int:
        """Calculate complexity score for M code."""
        # Simple complexity calculation based on lines and keywords
        lines = m_code.count('\n')
        keywords = len([w for w in ['Table.Transform', 'Table.SelectRows', 'Table.Group', 'Table.Join'] 
                       if w in m_code])
        
        return lines + keywords * 5

# Usage
# analyzer = PerformanceAnalyzer()
# metrics = analyzer.analyze_performance(connections)
```

## Custom Integration Examples

### Web Service Integration

```python
from fastapi import FastAPI, UploadFile, File
from excel_pq_extractor.interfaces.api.app import create_app
from excel_pq_extractor.core.models import ProcessingOptions
import tempfile
import os

app = create_app()

@app.post("/analyze-file")
async def analyze_uploaded_file(file: UploadFile = File(...)):
    """Web service endpoint for file analysis."""
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_file_path = tmp_file.name
    
    try:
        # Process file
        options = ProcessingOptions(
            include_security_scan=True,
            include_dependency_analysis=True
        )
        
        # Note: This would need proper initialization of orchestrator
        # result = await orchestrator.process_file(tmp_file_path, options)
        
        # Return analysis results
        return {
            "filename": file.filename,
            "status": "processed",
            "results": "analysis_data"  # Replace with actual results
        }
    finally:
        # Clean up temporary file
        os.unlink(tmp_file_path)

# Run with: uvicorn main:app --reload
```

### Database Integration

```python
import sqlite3
from excel_pq_extractor.core.models import ConsolidatedReport
from typing import List

class DatabaseReporter:
    """Save analysis results to database."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS analysis_results (
                    id INTEGER PRIMARY KEY,
                    filename TEXT,
                    timestamp DATETIME,
                    query_count INTEGER,
                    security_score REAL,
                    has_dependencies BOOLEAN,
                    raw_data TEXT
                )
            """)
            conn.commit()
    
    def save_report(self, report: ConsolidatedReport, filename: str):
        """Save analysis report to database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO analysis_results 
                (filename, timestamp, query_count, security_score, has_dependencies, raw_data)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                filename,
                report.generation_timestamp.isoformat(),
                report.get_query_count(),
                report.get_security_risk_score(),
                report.has_circular_dependencies(),
                str(report)  # Serialize report data
            ))
            conn.commit()

# Usage
# db_reporter = DatabaseReporter("analysis.db")
# db_reporter.save_report(consolidated_report, "example.xlsx")
```

### Dashboard Integration

```python
import plotly.graph_objects as go
from excel_pq_extractor.core.models import ConsolidatedReport
from typing import List

class DashboardGenerator:
    """Generate dashboard visualizations from analysis results."""
    
    def create_security_dashboard(self, reports: List[ConsolidatedReport]):
        """Create security dashboard from multiple reports."""
        # Extract security scores
        filenames = [r.metadata.file_info.file_path.name for r in reports]
        scores = [r.get_security_risk_score() for r in reports]
        
        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=filenames,
                y=scores,
                marker_color=['red' if s > 7 else 'orange' if s > 4 else 'green' for s in scores]
            )
        ])
        
        fig.update_layout(
            title="Security Risk Scores by File",
            xaxis_title="Files",
            yaxis_title="Risk Score (0-10)"
        )
        
        return fig
    
    def create_dependency_dashboard(self, reports: List[ConsolidatedReport]):
        """Create dependency analysis dashboard."""
        # Extract dependency metrics
        filenames = [r.metadata.file_info.file_path.name for r in reports]
        query_counts = [r.get_query_count() for r in reports]
        has_dependencies = [1 if r.dependencies and r.dependencies.edges else 0 for r in reports]
        
        # Create subplot
        from plotly.subplots import make_subplots
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=("Query Count by File", "Files with Dependencies")
        )
        
        # Query count bar chart
        fig.add_trace(
            go.Bar(x=filenames, y=query_counts, name="Query Count"),
            row=1, col=1
        )
        
        # Dependency indicator
        fig.add_trace(
            go.Bar(x=filenames, y=has_dependencies, name="Has Dependencies"),
            row=1, col=2
        )
        
        fig.update_layout(title="Dependency Analysis Dashboard")
        return fig

# Usage
# dashboard = DashboardGenerator()
# security_fig = dashboard.create_security_dashboard(reports)
# dependency_fig = dashboard.create_dependency_dashboard(reports)
```

## Plugin Development Examples

### Custom Extractor Plugin

```python
from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor
from excel_pq_extractor.core.models import ExcelMetadata, PowerQueryConnection
from pathlib import Path
from typing import List

class CustomExcelExtractor(ExcelExtractor):
    """Custom extractor for specialized Excel formats."""
    
    def __init__(self, config: dict):
        self.config = config
        self.name = "CustomExcelExtractor"
        self.version = "1.0.0"
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """Extract metadata with custom logic."""
        # Custom metadata extraction
        metadata = await super().extract_metadata(file_path)
        
        # Add custom metadata
        custom_properties = self._extract_custom_properties(file_path)
        metadata.workbook_properties.update(custom_properties)
        
        return metadata
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """Extract connections with custom processing."""
        connections = await super().extract_connections(file_path)
        
        # Process connections with custom logic
        processed_connections = []
        for conn in connections:
            # Add custom processing
            processed_conn = self._process_connection(conn)
            processed_connections.append(processed_conn)
        
        return processed_connections
    
    def _extract_custom_properties(self, file_path: Path) -> dict:
        """Extract custom file properties."""
        # Custom property extraction logic
        return {
            "custom_property_1": "value1",
            "custom_property_2": "value2"
        }
    
    def _process_connection(self, connection: PowerQueryConnection) -> PowerQueryConnection:
        """Process connection with custom logic."""
        # Custom connection processing
        connection.description = f"Processed: {connection.description}"
        return connection

# Plugin registration
def register_plugin():
    return CustomExcelExtractor
```

### Custom Reporter Plugin

```python
from excel_pq_extractor.reporters.json_reporter import JSONReporter
from excel_pq_extractor.core.models import ConsolidatedReport
from pathlib import Path
import json

class CustomJSONReporter(JSONReporter):
    """Custom JSON reporter with additional formatting."""
    
    def __init__(self, config: dict):
        self.config = config
        self.name = "CustomJSONReporter"
        self.version = "1.0.0"
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate custom formatted JSON report."""
        # Custom report structure
        custom_report = {
            "summary": {
                "file": str(data.metadata.file_info.file_path),
                "queries": data.get_query_count(),
                "security_score": data.get_security_risk_score(),
                "timestamp": data.generation_timestamp.isoformat()
            },
            "detailed_analysis": self._create_detailed_analysis(data),
            "recommendations": self._generate_recommendations(data)
        }
        
        # Write to file
        output_file = output_path.with_suffix('.custom.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(custom_report, f, indent=2, default=str)
        
        return output_file
    
    def _create_detailed_analysis(self, data: ConsolidatedReport) -> dict:
        """Create detailed analysis section."""
        return {
            "queries": [
                {
                    "name": q.name,
                    "type": q.connection_type,
                    "m_code_length": len(q.m_code_raw)
                }
                for q in data.queries
            ],
            "security_findings": [
                {
                    "severity": f.severity,
                    "category": f.category,
                    "description": f.description
                }
                for f in (data.security.findings if data.security else [])
            ]
        }
    
    def _generate_recommendations(self, data: ConsolidatedReport) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        if data.get_security_risk_score() > 5:
            recommendations.append("Review security findings and address high-risk items")
        
        if data.has_circular_dependencies():
            recommendations.append("Resolve circular dependencies in queries")
        
        return recommendations

# Plugin registration
def register_plugin():
    return CustomJSONReporter
```

## Performance Optimization Examples

### Memory-Efficient Processing

```python
from excel_pq_extractor.core.models import ProcessingOptions
from excel_pq_extractor.utils.memory import MemoryMonitor
from typing import List
import gc

class OptimizedProcessor:
    """Memory-optimized processor for large files."""
    
    def __init__(self, config):
        self.config = config
        self.memory_monitor = MemoryMonitor()
    
    async def process_large_batch(self, file_paths: List[Path], batch_size: int = 5):
        """Process large batch with memory optimization."""
        results = []
        
        for i in range(0, len(file_paths), batch_size):
            batch = file_paths[i:i + batch_size]
            
            # Check memory before processing
            if self.memory_monitor.get_memory_usage_percent() > 80:
                await self._optimize_memory()
            
            # Process batch
            batch_results = await self._process_batch(batch)
            results.extend(batch_results)
            
            # Force garbage collection
            gc.collect()
        
        return results
    
    async def _process_batch(self, file_paths: List[Path]):
        """Process a batch of files."""
        # Implementation would use orchestrator to process batch
        pass
    
    async def _optimize_memory(self):
        """Optimize memory usage."""
        # Clear caches
        # Clear temporary data
        # Force garbage collection
        gc.collect()
        
        # Log memory optimization
        print("Memory optimized, continuing processing")

# Usage
# processor = OptimizedProcessor(config)
# results = await processor.process_large_batch(large_file_list)
```

### Parallel Processing Optimization

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List
import multiprocessing

class ParallelProcessor:
    """Optimized parallel processor."""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(32, (multiprocessing.cpu_count() or 1) + 4)
        self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
    
    async def process_with_optimization(self, tasks: List, processing_function):
        """Process tasks with optimized parallel execution."""
        # Use asyncio for I/O bound tasks
        if self._is_io_bound(processing_function):
            return await self._process_asyncio(tasks, processing_function)
        else:
            # Use thread pool for CPU bound tasks
            return await self._process_threadpool(tasks, processing_function)
    
    async def _process_asyncio(self, tasks: List, processing_function):
        """Process tasks using asyncio."""
        semaphore = asyncio.Semaphore(self.max_workers)
        
        async def process_with_semaphore(task):
            async with semaphore:
                return await processing_function(task)
        
        # Create tasks
        processing_tasks = [process_with_semaphore(task) for task in tasks]
        
        # Wait for all tasks to complete
        results = await asyncio.gather(*processing_tasks, return_exceptions=True)
        return results
    
    async def _process_threadpool(self, tasks: List, processing_function):
        """Process tasks using thread pool."""
        loop = asyncio.get_event_loop()
        results = []
        
        for task in tasks:
            # Run in thread pool
            result = await loop.run_in_executor(
                self.executor, 
                processing_function, 
                task
            )
            results.append(result)
        
        return results
    
    def _is_io_bound(self, processing_function) -> bool:
        """Determine if function is I/O bound."""
        # Heuristic to determine if function is I/O bound
        # This could be based on function name, annotations, etc.
        io_bound_indicators = ['read', 'write', 'fetch', 'download', 'upload']
        func_name = processing_function.__name__.lower()
        return any(indicator in func_name for indicator in io_bound_indicators)

# Usage
# processor = ParallelProcessor(max_workers=10)
# results = await processor.process_with_optimization(tasks, processing_function)
```

## Best Practices Examples

### Error Handling

```python
from excel_pq_extractor.core.exceptions import ProcessingError
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

async def robust_analysis(file_path: Path):
    """Robust analysis with comprehensive error handling."""
    try:
        # Validate input
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.suffix.lower() in ['.xlsx', '.xlsm', '.xlsb']:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")
        
        # Process file with timeout
        try:
            # result = await asyncio.wait_for(
            #     orchestrator.process_file(file_path, options),
            #     timeout=300  # 5 minute timeout
            # )
            pass
        except asyncio.TimeoutError:
            logger.error(f"Processing timeout for {file_path}")
            raise ProcessingError(f"Processing timeout for {file_path}")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        raise
    except ValueError as e:
        logger.error(f"Invalid input: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing {file_path}: {e}")
        raise ProcessingError(f"Failed to process {file_path}: {str(e)}")

# Usage with proper error handling
try:
    # await robust_analysis(Path("example.xlsx"))
    pass
except ProcessingError as e:
    print(f"Processing failed: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### Configuration Management

```python
from excel_pq_extractor.utils.config import ConfigurationManager
from typing import Dict, Any

class ConfigManager:
    """Advanced configuration manager."""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        self.config_manager = ConfigurationManager()
    
    async def load_optimized_config(self, environment: str = None) -> Dict[str, Any]:
        """Load optimized configuration based on environment."""
        # Load base configuration
        await self.config_manager.initialize(environment)
        
        # Apply environment-specific optimizations
        if environment == "production":
            self._apply_production_config()
        elif environment == "development":
            self._apply_development_config()
        elif environment == "high_performance":
            self._apply_performance_config()
        
        return self.config_manager.get_all()
    
    def _apply_production_config(self):
        """Apply production-specific configuration."""
        self.config_manager.set("processing.concurrent_files", 10)
        self.config_manager.set("logging.level", "WARNING")
        self.config_manager.set("caching.enabled", True)
    
    def _apply_development_config(self):
        """Apply development-specific configuration."""
        self.config_manager.set("processing.concurrent_files", 2)
        self.config_manager.set("logging.level", "DEBUG")
        self.config_manager.set("caching.enabled", False)
    
    def _apply_performance_config(self):
        """Apply performance-optimized configuration."""
        self.config_manager.set("processing.concurrent_files", 20)
        self.config_manager.set("caching.max_size_mb", 1000)
        self.config_manager.set("performance.enable_monitoring", False)

# Usage
# config_manager = ConfigManager()
# config = await config_manager.load_optimized_config("production")
```

## Conclusion

These code examples demonstrate various ways to use and extend Excel Power Query Extractor. From basic file analysis to advanced custom integrations, these patterns can help you build powerful solutions tailored to your specific needs.

For more detailed information about the API and available options, refer to the [API Reference](api-reference.rst) and [Development Guide](development-guide.md).