# Architecture Documentation

This document provides a comprehensive overview of the Excel Power Query Extractor architecture, including system components, data flow, and design patterns.

## Table of Contents

1. [System Overview](#system-overview)
2. [Core Architecture](#core-architecture)
3. [Component Architecture](#component-architecture)
4. [Data Flow](#data-flow)
5. [Design Patterns](#design-patterns)
6. [Extensibility](#extensibility)
7. [Performance Considerations](#performance-considerations)
8. [Security Architecture](#security-architecture)

## System Overview

Excel Power Query Extractor is a modular application designed to analyze Excel files and extract Power Query connections and their associated M code. The system follows a layered architecture with clear separation of concerns between different components.

### Key Features

- Multi-format Excel file support (.xlsx, .xlsm, .xlsb)
- Power Query connection extraction
- M language code parsing and analysis
- Dependency graph generation
- Security vulnerability scanning
- Multi-format reporting (JSON, HTML, Excel, CSV)
- Multiple interface options (CLI, GUI, API)
- Plugin architecture for extensibility

### System Requirements

- Python 3.9+
- Windows, macOS, or Linux
- Minimum 4GB RAM recommended
- Minimum 2GB free disk space for caching

## Core Architecture

The system is built on a modular, layered architecture with the following core layers:

### 1. Interface Layer

Handles user interaction through multiple interfaces:
- **CLI**: Command-line interface for automation
- **GUI**: Graphical user interface for interactive use
- **API**: RESTful API for integration with other systems

### 2. Core Layer

Contains the main business logic and orchestration:
- **Orchestrator**: Coordinates processing workflows
- **Models**: Core data structures and domain models
- **Exceptions**: Custom exception hierarchy
- **Validator**: Input validation and file verification

### 3. Processing Layer

Performs specialized processing tasks:
- **Extractors**: Excel file parsing and data extraction
- **Parsers**: M language code parsing and analysis
- **Analyzers**: Dependency analysis, security scanning, quality assessment
- **Reporters**: Report generation in multiple formats

### 4. Utility Layer

Provides common services and utilities:
- **Configuration**: Hierarchical configuration management
- **Logging**: Structured logging with multiple outputs
- **Caching**: Multi-level caching for performance
- **File Utilities**: Common file operations and management

## Component Architecture

### Extractor Components

```
Extractor Interface
├── ExcelExtractor (Abstract Base)
│   ├── OpenPyxlExtractor
│   ├── XlWingsExtractor (Windows only)
│   └── CalamineExtractor
└── ExtractorFactory
```

### Parser Components

```
Parser Components
├── MCodeParser
├── FunctionAnalyzer
├── ParserOrchestrator
└── PerformanceOptimizer
```

### Analyzer Components

```
Analyzer Components
├── DependencyAnalyzer
├── SecurityAnalyzer
├── QualityAnalyzer
└── AnalyzerOrchestrator
```

### Reporter Components

```
Reporter Components
├── ReportManager
├── TemplateEngine
├── JSONReporter
├── HTMLReporter
├── ExcelReporter
├── CSVReporter
├── MarkdownReporter
├── PDFReporter
└── ReportCustomizer
```

### Security Components

```
Security Components
├── SecurityScanner
├── CredentialScanner
├── MCodeScanner
├── ConnectionScanner
├── PrivacyScanner
├── AnomalyDetector
├── ComplianceChecker
├── PatternMatcher
├── RecommendationEngine
└── ReportGenerator
```

## Data Flow

### File Processing Workflow

1. **Input Validation**
   - File format verification
   - File integrity checking
   - Size and permission validation

2. **Metadata Extraction**
   - Workbook properties extraction
   - Worksheet enumeration
   - Connection detection

3. **Connection Extraction**
   - Power Query connection identification
   - M code extraction
   - Connection metadata parsing

4. **Code Analysis**
   - M code parsing into AST
   - Function and variable identification
   - Data source detection

5. **Dependency Analysis**
   - Query relationship mapping
   - Circular dependency detection
   - Dependency graph generation

6. **Security Scanning**
   - Credential detection
   - Vulnerability assessment
   - Compliance checking

7. **Quality Assessment**
   - Code complexity analysis
   - Performance metrics calculation
   - Best practices evaluation

8. **Report Generation**
   - Consolidated report creation
   - Format-specific report generation
   - Output file creation

### Data Structures

#### FileInput
Represents input file information and metadata.

#### ExcelMetadata
Contains workbook-level metadata and properties.

#### PowerQueryConnection
Represents a single Power Query connection with associated data.

#### MCodeAST
Abstract Syntax Tree representation of parsed M code.

#### DependencyGraph
Directed graph representing query dependencies and relationships.

#### SecurityFinding
Individual security vulnerability or issue detection.

#### ConsolidatedReport
Complete analysis results for a single Excel file.

## Design Patterns

### Factory Pattern

Used in the ExtractorFactory to create appropriate extractor instances based on file type and system capabilities.

```python
class ExtractorFactory:
    @staticmethod
    def create_extractor(file_type: str, config: Dict) -> ExcelExtractor:
        # Factory logic to select appropriate extractor
        pass
```

### Strategy Pattern

Implemented in the reporter system where different reporting strategies can be selected based on output requirements.

```python
class ReportManager:
    def generate_report(self, data: ConsolidatedReport, format: str):
        # Select appropriate reporter strategy
        reporter = self._get_reporter(format)
        return reporter.generate(data)
```

### Observer Pattern

Used in the event system for plugins and monitoring components.

```python
class EventManager:
    def subscribe(self, event_type: str, handler: Callable):
        # Subscribe to events
        pass
    
    def publish(self, event_type: str, data: Any):
        # Publish events to subscribers
        pass
```

### Decorator Pattern

Applied to enhance core components with additional functionality like caching or logging.

```python
class CachedExtractor(ExcelExtractor):
    def __init__(self, extractor: ExcelExtractor):
        self.extractor = extractor
        self.cache = {}
    
    async def extract_metadata(self, file_path: Path):
        if file_path in self.cache:
            return self.cache[file_path]
        
        result = await self.extractor.extract_metadata(file_path)
        self.cache[file_path] = result
        return result
```

### Singleton Pattern

Used for configuration and logging managers to ensure consistent state across the application.

```python
class ConfigurationManager:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
```

## Extensibility

### Plugin System

The application supports a plugin architecture that allows extending functionality without modifying core code.

#### Plugin Types

1. **Extractor Plugins**: Add support for new file formats
2. **Analyzer Plugins**: Implement custom analysis algorithms
3. **Reporter Plugins**: Add new report formats
4. **Security Plugins**: Implement custom security scanners

#### Plugin Interface

```python
class PluginInterface(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        pass
    
    @abstractmethod
    async def initialize(self, config: Dict[str, Any]) -> None:
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        pass
```

### Extension Points

1. **Custom Extractors**: Implement new file format support
2. **Custom Analyzers**: Add domain-specific analysis
3. **Custom Reporters**: Create specialized report formats
4. **Custom Security Scanners**: Implement industry-specific security checks

## Performance Considerations

### Memory Management

- Streaming processing for large files
- Multi-level caching (memory and disk)
- Automatic resource cleanup
- Memory usage monitoring and alerts

### Concurrency

- Asynchronous processing with asyncio
- Concurrent file processing with configurable limits
- Thread pool for CPU-intensive operations
- Semaphore-based resource limiting

### Optimization Strategies

1. **Lazy Loading**: Load components only when needed
2. **Caching**: Cache results of expensive operations
3. **Batch Processing**: Process multiple files concurrently
4. **Resource Pooling**: Reuse expensive resources like database connections

### Performance Metrics

- Processing time per file
- Memory usage monitoring
- CPU utilization tracking
- I/O operation efficiency

## Security Architecture

### Security Layers

1. **Input Validation**: Validate all inputs to prevent injection attacks
2. **File Processing**: Process files in isolated environments
3. **Data Handling**: Encrypt sensitive data in transit and at rest
4. **Access Control**: Role-based access to features and data
5. **Audit Logging**: Comprehensive logging of all operations

### Security Components

#### Credential Scanner

Detects embedded credentials in M code:
- API keys and secrets
- Database connection strings
- File paths and network locations
- Hardcoded passwords

#### Vulnerability Scanner

Identifies common security vulnerabilities:
- Insecure data sources
- Weak authentication methods
- Exposed internal logic
- Misconfigured connections

#### Compliance Checker

Ensures adherence to security standards:
- Data privacy regulations (GDPR, CCPA)
- Industry-specific requirements (SOX, HIPAA)
- Internal security policies

#### Anomaly Detector

Identifies unusual patterns that may indicate security issues:
- Unusual query complexity
- Unexpected data sources
- Abnormal refresh patterns
- Suspicious function usage

### Security Best Practices

1. **Local Processing**: All processing occurs locally, no data leaves the system
2. **Encryption**: Sensitive configuration data is encrypted
3. **Access Controls**: Role-based access to features
4. **Audit Trail**: Comprehensive logging of all operations
5. **Regular Updates**: Security patterns updated regularly

## Deployment Architecture

### Container Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "-m", "excel_pq_extractor.interfaces.api.app"]
```

### Cloud Deployment

Supports deployment to major cloud platforms:
- AWS Elastic Beanstalk
- Azure App Service
- Google Cloud Run
- Kubernetes clusters

### Scaling Considerations

- Horizontal scaling for batch processing
- Vertical scaling for large file processing
- Load balancing for API endpoints
- Auto-scaling based on resource usage

## Monitoring and Observability

### Metrics Collection

- Processing time and throughput
- Resource utilization (CPU, memory, disk)
- Error rates and failure patterns
- Security scan results and findings

### Logging

Structured logging with multiple levels:
- Debug: Detailed diagnostic information
- Info: General operational information
- Warning: Warning conditions
- Error: Error conditions
- Critical: Critical conditions

### Health Checks

- API endpoint health
- Database connectivity
- File system access
- External service availability

## Conclusion

The Excel Power Query Extractor architecture is designed for modularity, extensibility, and performance. The layered approach ensures clear separation of concerns while the plugin system allows for easy customization and extension. Security and performance considerations are built into every layer of the system.

For implementation details, see the [API Reference](api-reference.md) and [Development Guide](development-guide.md).