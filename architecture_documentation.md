# Excel Power Query Extractor - Complete Architecture Documentation

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Architecture Principles](#architecture-principles)
4. [System Architecture](#system-architecture)
5. [Component Design](#component-design)
6. [Data Flow Architecture](#data-flow-architecture)
7. [Technology Stack](#technology-stack)
8. [Security Architecture](#security-architecture)
9. [Performance Architecture](#performance-architecture)
10. [Deployment Architecture](#deployment-architecture)
11. [Extensibility Framework](#extensibility-framework)
12. [Configuration Management](#configuration-management)
13. [Quality Assurance](#quality-assurance)
14. [Implementation Roadmap](#implementation-roadmap)
15. [Maintenance and Operations](#maintenance-and-operations)
16. [Appendices](#appendices)

---

## Executive Summary

### Project Overview
The Excel Power Query Extractor is a comprehensive application designed to analyze Excel files (.xlsx, .xlsm, .xlsb) and extract, organize, and document all Power Query connections and their associated M code. The system provides detailed analysis of data dependencies, security scanning, and multi-format reporting capabilities.

### Architecture Highlights
- **Modular Design**: Component-based architecture with clear separation of concerns
- **Hybrid Technology**: Python-based with optional .NET integration for enhanced Excel support
- **Cross-Platform**: Supports Windows 10+, macOS 10.15+, and Linux Ubuntu 20.04+
- **Performance Optimized**: Handles 50MB files in <30 seconds with <2GB RAM usage
- **Security First**: Local processing with comprehensive security scanning and audit logging
- **Extensible**: Plugin system for custom extractors, analyzers, and reporters

### Key Capabilities
- Extract Power Query connections from all modern Excel formats
- Parse and analyze M language code with AST generation
- Build dependency graphs with cycle detection
- Perform security scanning for credentials and vulnerabilities
- Generate reports in JSON, Excel, and HTML formats
- Provide CLI, GUI, and REST API interfaces

---

## System Overview

### System Context

```mermaid
graph TB
    subgraph "External Systems"
        EXCEL[Excel Files]
        USER[End Users]
        ADMIN[Administrators]
        AUDIT[Audit Systems]
    end
    
    subgraph "Excel Power Query Extractor"
        CLI[CLI Interface]
        GUI[GUI Interface]
        API[REST API]
        CORE[Core Processing Engine]
        STORAGE[Local Storage]
    end
    
    subgraph "Outputs"
        JSON[JSON Reports]
        HTML[HTML Reports]
        XLSX[Excel Reports]
        LOGS[Audit Logs]
    end
    
    EXCEL --> CORE
    USER --> CLI
    USER --> GUI
    ADMIN --> API
    
    CORE --> JSON
    CORE --> HTML
    CORE --> XLSX
    CORE --> LOGS
    
    LOGS --> AUDIT
    CORE --> STORAGE
```

### System Boundaries
- **Input Boundary**: Excel files (.xlsx, .xlsm, .xlsb) from local file system
- **Processing Boundary**: Local processing only, no external service dependencies
- **Output Boundary**: Reports and logs to local file system
- **User Boundary**: CLI, GUI, and API interfaces for different user types
- **Security Boundary**: All processing within local environment with audit logging

---

## Architecture Principles

### Core Principles

1. **Modularity**: Each component has a single responsibility and well-defined interfaces
2. **Extensibility**: Plugin architecture allows for custom functionality without core changes
3. **Performance**: Optimized for large file processing with memory and time constraints
4. **Security**: Local processing with comprehensive security scanning and data protection
5. **Reliability**: Robust error handling and recovery mechanisms
6. **Maintainability**: Clear code structure with comprehensive documentation
7. **Cross-Platform**: Consistent functionality across Windows, macOS, and Linux
8. **Scalability**: Concurrent processing with resource management

### Design Patterns

- **Plugin Pattern**: For extensible extractors, analyzers, and reporters
- **Strategy Pattern**: For different Excel processing approaches
- **Observer Pattern**: For event-driven hooks and monitoring
- **Factory Pattern**: For creating platform-specific components
- **Pipeline Pattern**: For sequential data processing stages
- **Repository Pattern**: For data access and caching

---

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        CLI[CLI Interface]
        GUI[GUI Interface]
        API[REST API]
    end
    
    subgraph "Application Layer"
        OM[Orchestration Manager]
        VL[Validation Layer]
        CM[Configuration Manager]
    end
    
    subgraph "Business Logic Layer"
        EE[Excel Extractor]
        MP[M Code Parser]
        DA[Dependency Analyzer]
        SS[Security Scanner]
        RG[Report Generator]
    end
    
    subgraph "Infrastructure Layer"
        LM[Logging Manager]
        CH[Cache Handler]
        PM[Performance Monitor]
        SM[Security Manager]
    end
    
    subgraph "Data Layer"
        FS[File System]
        CACHE[Cache Storage]
        CONFIG[Configuration Files]
    end
    
    CLI --> OM
    GUI --> OM
    API --> OM
    
    OM --> VL
    OM --> CM
    
    VL --> EE
    EE --> MP
    MP --> DA
    DA --> SS
    SS --> RG
    
    OM -.-> LM
    OM -.-> CH
    OM -.-> PM
    OM -.-> SM
    
    EE --> FS
    CH --> CACHE
    CM --> CONFIG
```

### Layer Responsibilities

#### Presentation Layer
- **CLI Interface**: Command-line interface for batch processing and automation
- **GUI Interface**: Desktop application for interactive analysis
- **REST API**: Web API for integration with other systems

#### Application Layer
- **Orchestration Manager**: Coordinates the entire processing workflow
- **Validation Layer**: Validates input files and processing parameters
- **Configuration Manager**: Manages application configuration and settings

#### Business Logic Layer
- **Excel Extractor**: Extracts data from Excel files using multiple adapters
- **M Code Parser**: Parses M language code into structured AST
- **Dependency Analyzer**: Analyzes query dependencies and relationships
- **Security Scanner**: Scans for security vulnerabilities and credentials
- **Report Generator**: Generates reports in multiple formats

#### Infrastructure Layer
- **Logging Manager**: Centralized logging and audit trail
- **Cache Handler**: Multi-level caching for performance optimization
- **Performance Monitor**: Monitors system performance and resource usage
- **Security Manager**: Handles encryption, access control, and data protection

#### Data Layer
- **File System**: Local file storage for inputs and outputs
- **Cache Storage**: Persistent cache for processed data
- **Configuration Files**: Application configuration and settings

---

## Component Design

### Core Components

#### Excel Extractor Module

```python
# Component Interface
class IExcelExtractor(ABC):
    @abstractmethod
    async def validate_file(self, file_path: Path) -> bool
    
    @abstractmethod
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata
    
    @abstractmethod
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]
```

**Responsibilities**:
- Validate Excel file format and accessibility
- Extract workbook metadata and properties
- Identify and extract Power Query connections
- Handle different Excel formats (.xlsx, .xlsm, .xlsb)

**Implementation Strategy**:
- **Primary Adapter**: OpenPyXL for cross-platform compatibility
- **Windows Adapter**: XLWings for enhanced COM integration
- **Performance Adapter**: Calamine for large .xlsb files
- **Fallback Chain**: Automatic fallback between adapters

#### M Code Parser Module

```python
# Component Interface
class IMCodeParser(ABC):
    @abstractmethod
    async def parse_code(self, m_code: str) -> MCodeAST
    
    @abstractmethod
    async def extract_functions(self, ast: MCodeAST) -> List[MCodeFunction]
    
    @abstractmethod
    async def extract_data_sources(self, ast: MCodeAST) -> List[str]
```

**Responsibilities**:
- Tokenize M language code
- Build Abstract Syntax Tree (AST)
- Extract function calls and parameters
- Identify data sources and connections
- Validate M code syntax

**Implementation Strategy**:
- **Parser Framework**: Lark parser with M language grammar
- **AST Generation**: Custom AST nodes for M language constructs
- **Function Library**: Comprehensive M function catalog
- **Error Recovery**: Graceful handling of syntax errors

#### Dependency Analyzer Module

```python
# Component Interface
class IDependencyAnalyzer(ABC):
    @abstractmethod
    async def build_dependency_graph(self, queries: List[MCodeAST]) -> DependencyGraph
    
    @abstractmethod
    async def detect_cycles(self, graph: DependencyGraph) -> List[List[str]]
    
    @abstractmethod
    async def calculate_impact(self, graph: DependencyGraph, query_name: str) -> List[str]
```

**Responsibilities**:
- Build dependency graphs from parsed queries
- Detect circular dependencies
- Calculate impact analysis for changes
- Determine optimal execution order
- Identify orphaned queries

**Implementation Strategy**:
- **Graph Library**: NetworkX for graph algorithms
- **Dependency Types**: Reference, merge, append relationships
- **Cycle Detection**: Depth-first search algorithms
- **Impact Analysis**: Forward and backward dependency traversal

#### Security Scanner Module

```python
# Component Interface
class ISecurityScanner(ABC):
    @abstractmethod
    async def scan_credentials(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]
    
    @abstractmethod
    async def scan_paths(self, ast_list: List[MCodeAST]) -> List[SecurityFinding]
    
    @abstractmethod
    async def calculate_risk_score(self, findings: List[SecurityFinding]) -> float
```

**Responsibilities**:
- Scan for embedded credentials
- Detect hardcoded file paths
- Identify suspicious URLs
- Calculate overall risk scores
- Generate security recommendations

**Implementation Strategy**:
- **Pattern Matching**: Regex patterns for credential detection
- **ML Enhancement**: Optional machine learning for anomaly detection
- **Risk Scoring**: Weighted scoring based on finding severity
- **Custom Patterns**: Extensible pattern library

#### Report Generator Module

```python
# Component Interface
class IReportGenerator(ABC):
    @abstractmethod
    async def generate_report(self, data: ConsolidatedReport, format_type: str) -> bytes
    
    @abstractmethod
    async def get_supported_formats(self) -> List[str]
```

**Responsibilities**:
- Consolidate analysis results
- Generate reports in multiple formats
- Apply report templates
- Create visualizations
- Export to various output formats

**Implementation Strategy**:
- **Template Engine**: Jinja2 for HTML reports
- **Excel Generation**: XlsxWriter for formatted Excel output
- **Visualization**: Plotly for interactive dependency graphs
- **JSON Output**: Structured data for API consumption

### Component Interactions

```mermaid
sequenceDiagram
    participant U as User Interface
    participant O as Orchestrator
    participant E as Excel Extractor
    participant P as M Parser
    participant D as Dependency Analyzer
    participant S as Security Scanner
    participant R as Report Generator
    
    U->>O: Process File Request
    O->>E: Extract Excel Data
    E-->>O: Excel Metadata + Connections
    O->>P: Parse M Code
    P-->>O: AST + Functions
    O->>D: Analyze Dependencies
    D-->>O: Dependency Graph
    O->>S: Security Scan
    S-->>O: Security Findings
    O->>R: Generate Report
    R-->>O: Report Files
    O-->>U: Processing Complete
```

---

## Data Flow Architecture

### Data Processing Pipeline

```mermaid
flowchart TD
    A[Excel File Input] --> B[File Validation]
    B --> C[Excel Extraction]
    C --> D[M Code Parsing]
    D --> E[Dependency Analysis]
    E --> F[Security Scanning]
    F --> G[Report Generation]
    G --> H[Multi-format Output]
    
    subgraph "Data Transformations"
        I[Raw Excel Data]
        J[Structured Metadata]
        K[Parsed M Code AST]
        L[Dependency Graph]
        M[Security Findings]
        N[Consolidated Report Data]
    end
    
    C --> I
    I --> J
    D --> K
    K --> L
    F --> M
    G --> N
```

### Data Models

#### Core Data Structures

```python
@dataclass
class FileInput:
    file_path: Path
    file_size: int
    file_type: str
    checksum: str
    timestamp: datetime

@dataclass
class PowerQueryConnection:
    connection_id: str
    name: str
    description: Optional[str]
    connection_type: str
    source_info: Dict[str, Any]
    last_refresh: Optional[datetime]
    refresh_status: str
    m_code_raw: str

@dataclass
class MCodeAST:
    connection_id: str
    raw_code: str
    parsed_tree: Dict[str, Any]
    variables: List[str]
    functions_used: List[str]
    data_sources: List[str]
    parameters: List[str]
    steps: List[Dict[str, Any]]

@dataclass
class DependencyGraph:
    nodes: List[str]
    edges: List[QueryDependency]
    cycles: List[List[str]]
    root_queries: List[str]
    leaf_queries: List[str]
    depth_levels: Dict[str, int]

@dataclass
class SecurityFinding:
    finding_id: str
    severity: str
    category: str
    description: str
    location: str
    recommendation: str

@dataclass
class ConsolidatedReport:
    metadata: ExcelMetadata
    queries: List[PowerQueryConnection]
    parsed_code: List[MCodeAST]
    dependencies: DependencyGraph
    security: SecurityReport
    statistics: Dict[str, Any]
    generation_timestamp: datetime
```

### Data Flow Patterns

#### Streaming Processing
For large files, data is processed in chunks to minimize memory usage:

```python
async def process_excel_stream(file_path: Path) -> AsyncIterator[ProcessingResult]:
    async for chunk in read_excel_chunks(file_path):
        with memory_context():
            result = await process_chunk(chunk)
            yield result
            await cleanup_chunk_memory()
```

#### Concurrent Processing
Multiple files are processed concurrently with resource management:

```python
async def process_files_concurrently(file_paths: List[Path]) -> List[ProcessingResult]:
    semaphore = asyncio.Semaphore(5)  # Max 5 concurrent files
    
    async def process_with_semaphore(file_path: Path):
        async with semaphore:
            return await process_excel_file(file_path)
    
    tasks = [process_with_semaphore(path) for path in file_paths]
    return await asyncio.gather(*tasks)
```

---

## Technology Stack

### Core Technologies

#### Programming Language
- **Python 3.9+**: Primary development language
- **Justification**: Cross-platform compatibility, rich ecosystem, excellent Excel libraries

#### Excel Processing Libraries
- **OpenPyXL 3.1+**: Primary Excel library for .xlsx/.xlsm files
- **XLWings 0.30+**: Windows-specific Excel integration via COM
- **Python-Calamine 0.1+**: High-performance .xlsb file reading
- **PythonNet 3.0+**: .NET integration for enhanced Windows support

#### Parsing and Analysis
- **Lark 1.1+**: Parser toolkit for M language grammar
- **NetworkX 3.1+**: Graph algorithms for dependency analysis
- **Pydantic 2.0+**: Data validation and serialization

#### User Interfaces
- **Click 8.1+**: CLI framework with rich command support
- **Rich 13.4+**: Enhanced terminal output and progress bars
- **CustomTkinter 5.2+**: Modern cross-platform GUI framework
- **FastAPI 0.100+**: Modern async web framework for REST API

#### Reporting and Visualization
- **Jinja2 3.1+**: Template engine for HTML reports
- **XlsxWriter 3.1+**: Excel report generation with formatting
- **Plotly 5.15+**: Interactive dependency graph visualizations

#### Infrastructure
- **Structlog 23.1+**: Structured logging for better observability
- **DiskCache 5.6+**: Persistent caching for performance
- **Cryptography 41.0+**: Security and encryption capabilities
- **PSUtil 5.9+**: System monitoring and resource management

### Development and Deployment

#### Package Management
- **Poetry 1.5+**: Modern dependency management and packaging
- **PyInstaller**: Binary executable generation
- **Docker**: Containerization for consistent deployment

#### Quality Assurance
- **Pytest 7.4+**: Testing framework with async support
- **Black 23.7+**: Code formatting
- **Ruff 0.0.280+**: Fast Python linter
- **MyPy 1.5+**: Static type checking

#### CI/CD
- **GitHub Actions**: Automated testing and deployment
- **Docker Hub**: Container image registry
- **PyPI**: Python package distribution

---

## Security Architecture

### Security Principles

1. **Local Processing Only**: No external service dependencies
2. **Data Protection**: Encryption at rest and in transit
3. **Access Control**: Role-based access with audit logging
4. **Vulnerability Detection**: Proactive security scanning
5. **Privacy Protection**: No data leaves local environment

### Security Components

#### Data Protection Manager

```python
class DataProtectionManager:
    def __init__(self, master_key: bytes):
        self.cipher = Fernet(master_key)
        self.policies: Dict[str, DataProtectionPolicy] = {}
    
    def encrypt_data(self, data: bytes, data_type: str) -> bytes
    def decrypt_data(self, encrypted_data: bytes, data_type: str) -> bytes
    def calculate_checksum(self, data: bytes) -> str
    def verify_integrity(self, data: bytes, expected_checksum: str) -> bool
```

#### Security Scanner

```python
class AdvancedSecurityScanner:
    def __init__(self, patterns_file: Path):
        self.patterns: Dict[str, List[SecurityPattern]] = {}
        self.ml_detector = None  # Optional ML-based detector
    
    async def scan_m_code(self, m_code: str, query_name: str) -> List[SecurityFinding]
    async def scan_connection_strings(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]
    def calculate_risk_score(self, findings: List[SecurityFinding]) -> float
```

#### Access Control Manager

```python
class AccessControlManager:
    def __init__(self):
        self.role_permissions = {
            Role.VIEWER: {Permission.READ_FILES, Permission.GENERATE_REPORTS},
            Role.ANALYST: {Permission.READ_FILES, Permission.EXTRACT_DATA, Permission.GENERATE_REPORTS},
            Role.ADMIN: set(Permission)  # All permissions
        }
    
    def check_permission(self, user: User, permission: Permission) -> bool
    def get_user_permissions(self, user: User) -> Set[Permission]
```

#### Audit Logger

```python
class AuditLogger:
    def __init__(self, log_file: Path, encryption_key: bytes = None):
        self.log_file = log_file
        self.encryption_key = encryption_key
        self.log_queue = asyncio.Queue()
    
    async def log_event(self, event_type: AuditEventType, user_id: str, resource: str, action: str, result: str)
```

### Security Patterns

#### Credential Detection Patterns
```yaml
credential_patterns:
  database_connections:
    - pattern: '(?i)(password|pwd|pass)\s*=\s*["\']([^"\']+)["\']'
      severity: "high"
      description: "Database password in connection string"
  
  api_keys:
    - pattern: '(?i)(api[_-]?key|apikey)\s*[=:]\s*["\']([a-zA-Z0-9]{20,})["\']'
      severity: "critical"
      description: "API key detected"
```

---

## Performance Architecture

### Performance Requirements
- **Processing Time**: < 30 seconds for 50MB files
- **Memory Usage**: < 2GB RAM maximum
- **Concurrency**: Support up to 5 simultaneous files
- **Scalability**: Handle multiple users and large datasets

### Performance Strategies

#### Memory Management

```python
class MemoryManager:
    def __init__(self, max_memory_mb: int = 2048):
        self.max_memory_mb = max_memory_mb
        self.memory_pools: Dict[str, List[Any]] = {}
        self.gc_threshold_mb = max_memory_mb * 0.8
    
    async def start_monitoring(self)
    def get_memory_stats(self) -> MemoryStats
    async def _aggressive_cleanup(self)
```

#### Streaming Processing

```python
class StreamingProcessor:
    def __init__(self, chunk_size_mb: int = 10):
        self.chunk_size_bytes = chunk_size_mb * 1024 * 1024
    
    async def process_excel_stream(self, file_path: Path, processor_func: Callable) -> AsyncIterator[Any]
```

#### Multi-Level Caching

```python
class MultiLevelCache:
    def __init__(self, l1_max_size_mb: int = 100, l2_max_size_mb: int = 500):
        self.l1_cache: Dict[str, CacheEntry] = {}  # Memory cache
        self.l2_cache_dir = Path(".cache/l2")      # Disk cache
    
    async def get(self, key: str) -> Optional[Any]
    async def set(self, key: str, value: Any, ttl: Optional[timedelta] = None) -> None
```

#### Concurrent Processing

```python
class ConcurrentProcessingManager:
    def __init__(self, max_concurrent_files: int = 5):
        self.semaphore = asyncio.Semaphore(max_concurrent_files)
        self.thread_pool = concurrent.futures.ThreadPoolExecutor()
        self.process_pool = concurrent.futures.ProcessPoolExecutor()
    
    async def process_files_concurrently(self, tasks: List[ProcessingTask]) -> List[Any]
```

### Performance Monitoring

#### Performance Profiler

```python
class PerformanceProfiler:
    def __init__(self):
        self.metrics: List[PerformanceMetric] = []
        self.operation_stats: Dict[str, List[float]] = {}
    
    @asynccontextmanager
    async def profile_operation(self, operation_name: str)
    
    def get_performance_summary(self) -> Dict[str, Any]
```

#### Adaptive Tuning

```python
class AdaptivePerformanceTuner:
    def __init__(self):
        self.tuning_parameters = {
            "chunk_size_mb": 10,
            "concurrent_files": 5,
            "cache_size_mb": 100
        }
    
    async def tune_parameters(self, recent_metrics: List[PerformanceMetric])
```

---

## Deployment Architecture

### Deployment Options

#### 1. Standalone Binary
- **Target**: Desktop users and simple deployments
- **Technology**: PyInstaller for cross-platform executables
- **Distribution**: GitHub releases with platform-specific binaries

#### 2. Python Package
- **Target**: Developers and Python environments
- **Technology**: Poetry for package management
- **Distribution**: PyPI for easy installation via pip

#### 3. Container Deployment
- **Target**: Server environments and cloud platforms
- **Technology**: Docker with multi-stage builds
- **Distribution**: Docker Hub with automated builds

#### 4. Platform Installers
- **Target**: End users preferring native installers
- **Technology**: Platform-specific installer tools
- **Distribution**: MSI (Windows), DMG (macOS), DEB (Linux)

### Container Architecture

#### Multi-Stage Dockerfile
```dockerfile
FROM python:3.11-slim as base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y gcc g++ libffi-dev libssl-dev

# Create non-root user
RUN useradd --create-home --shell /bin/bash app
USER app
WORKDIR /home/app

# Install Poetry
RUN pip install poetry==1.5.1
ENV PATH="/home/app/.local/bin:$PATH"

# Production stage
FROM base as production
COPY --chown=app:app pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false
RUN poetry install --no-dev --extras "api"

COPY --chown=app:app src/ ./src/
COPY --chown=app:app config/ ./config/
COPY --chown=app:app templates/ ./templates/

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "excel_pq_extractor.interfaces.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: excel-pq-extractor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: excel-pq-extractor
  template:
    metadata:
      labels:
        app: excel-pq-extractor
    spec:
      containers:
      - name: excel-pq-extractor
        image: company/excel-pq-extractor:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
```

### CI/CD Pipeline

#### GitHub Actions Workflow
```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
    tags: [ 'v*' ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python-version: ['3.9', '3.10', '3.11']
    
    steps:
    - uses: actions/checkout@v4
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install Poetry
      uses: snok/install-poetry@v1
    - name: Install dependencies
      run: poetry install --extras "all"
    - name: Run tests
      run: poetry run pytest --cov=src/excel_pq_extractor

  build:
    needs: test
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    
    steps:
    - uses: actions/checkout@v4
    - name: Build binary
      run: poetry run python scripts/build.py --binary
    - name: Upload artifacts
      uses: actions/upload-artifact@v3
      with:
        name: dist-${{ matrix.os }}
        path: dist/
```

---

## Extensibility Framework

### Plugin System Architecture

#### Plugin Interface
```python
class IPlugin(ABC):
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata
    
    @abstractmethod
    async def initialize(self, config: Dict[str, Any]) -> None
    
    @abstractmethod
    async def cleanup(self) -> None
    
    @abstractmethod
    def get_capabilities(self) -> List[str]
```

#### Plugin Manager
```python
class PluginManager:
    def __init__(self, plugin_directories: List[Path]):
        self.plugin_directories = plugin_directories
        self.registered_plugins: Dict[str, Type[IPlugin]] = {}
        self.active_plugins: Dict[str, IPlugin] = {}
    
    async def discover_plugins(self) -> List[PluginMetadata]
    async def load_plugin(self, plugin_name: str, config: Dict[str, Any] = None) -> bool
    async def unload_plugin(self, plugin_name: str) -> bool
```

### Hook System

#### Event-Driven Hooks
```python
class HookManager:
    def __init__(self):
        self.hooks: Dict[str, List[Hook]] = {}
    
    def register_hook(self, hook_name: str, callback: Callable, priority: HookPriority = HookPriority.NORMAL)
    async def execute_hook(self, hook_name: str, *args, **kwargs) -> List[Any]
```

#### System Hook Points
- **File Processing**: Before/after file processing, error handling
- **Extraction**: Custom extraction methods, format handlers
- **Parsing**: Custom M functions, syntax extensions
- **Analysis**: Custom analyzers, dependency rules
- **Security**: Custom security checks, pattern matching
- **Reporting**: Custom report formats, visualizations

### Extension Examples

#### Custom Extractor Plugin
```python
class CustomExcelExtractor(IPlugin, IExcelExtractor):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="custom_excel_extractor",
            version="1.0.0",
            description="Custom Excel extractor with advanced features",
            plugin_type=PluginType.EXTRACTOR,
            dependencies=["openpyxl>=3.1.0"]
        )
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        # Custom extraction logic
        pass
```

#### Custom Reporter Plugin
```python
class PDFReporter(IPlugin, IReportGenerator):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="pdf_reporter",
            version="1.0.0",
            description="PDF report generator",
            plugin_type=PluginType.REPORTER
        )
    
    async def generate_report(self, data: ConsolidatedReport, format_type: str) -> bytes:
        # PDF generation logic
        pass
```

---

## Configuration Management

### Configuration Architecture

#### Hierarchical Configuration
```yaml
# config/default.yaml - Base configuration
application:
  name: "Excel Power Query Extractor"
  version: "1.0.0"
  environment: "development"

processing:
  max_file_size_mb: 50
  max_memory_mb: 2048
  timeout_seconds: 1800
  concurrent_files: 5

excel:
  supported_formats: [".xlsx", ".xlsm", ".xlsb"]
  use_com_integration: true
  fallback_to_openpyxl: true

security:
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
```

#### Configuration Manager
```python
class ConfigurationManager:
    def __init__(self, config_dir: Path = Path("config")):
        self.config_dir = config_dir
        self._config: Optional[AppConfig] = None
    
    async def initialize(self, environment: str = None) -> None
    def get(self, key: str, default: Any = None) -> Any
    async def reload(self) -> None
    def validate(self) -> List[str]
```

#### Environment-Specific Overrides
- **Development**: Debug logging, reduced timeouts, small cache
- **Production**: Warning logging, full timeouts, large cache

---

## Quality Assurance

### Testing Strategy

#### Test Pyramid
```mermaid
graph TB
    subgraph "Test Pyramid"
        E2E[End-to-End Tests<br/>Integration & User Scenarios]
        INT[Integration Tests<br/>Component Interactions]
        UNIT[Unit Tests<br/>Individual Components]
    end
    
    subgraph "Test Types"
        FUNC[Functional Tests]
        PERF[Performance Tests]
        SEC[Security Tests]
        COMPAT[Compatibility Tests]
    end
    
    UNIT --> INT
    INT --> E2E
    
    FUNC -.-> UNIT
    FUNC -.-> INT
    FUNC -.-> E2E
    
    PERF -.-> INT
    PERF -.-> E2E
    
    SEC -.-> UNIT
    SEC -.-> INT
    
    COMPAT -.-> E2E
```

#### Testing Framework Configuration
```python
# conftest.py - Pytest configuration
import pytest
import asyncio
from pathlib import Path
from excel_pq_extractor.core.orchestrator import OrchestrationManager
from excel_pq_extractor.utils.config import ConfigurationManager

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def test_config():
    """Test configuration fixture"""
    config_manager = ConfigurationManager()
    await config_manager.initialize("testing")
    return config_manager

@pytest.fixture
async def orchestrator(test_config):
    """Orchestrator fixture for integration tests"""
    return OrchestrationManager(test_config)

@pytest.fixture
def sample_excel_files():
    """Sample Excel files for testing"""
    return {
        "simple": Path("tests/fixtures/simple_powerquery.xlsx"),
        "complex": Path("tests/fixtures/complex_dependencies.xlsm"),
        "large": Path("tests/fixtures/large_file.xlsb"),
        "encrypted": Path("tests/fixtures/encrypted_file.xlsx")
    }
```

#### Unit Testing Examples
```python
# tests/unit/test_extractors.py
import pytest
from pathlib import Path
from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor

class TestExcelExtractor:
    @pytest.fixture
    def extractor(self):
        return ExcelExtractor()
    
    @pytest.mark.asyncio
    async def test_validate_file_valid_xlsx(self, extractor, sample_excel_files):
        """Test file validation for valid XLSX file"""
        result = await extractor.validate_file(sample_excel_files["simple"])
        assert result is True
    
    @pytest.mark.asyncio
    async def test_extract_metadata(self, extractor, sample_excel_files):
        """Test metadata extraction"""
        metadata = await extractor.extract_metadata(sample_excel_files["simple"])
        assert metadata.file_info.file_type == ".xlsx"
        assert metadata.workbook_properties is not None
    
    @pytest.mark.asyncio
    async def test_extract_connections(self, extractor, sample_excel_files):
        """Test Power Query connection extraction"""
        connections = await extractor.extract_connections(sample_excel_files["simple"])
        assert len(connections) > 0
        assert all(conn.m_code_raw for conn in connections)
```

#### Integration Testing
```python
# tests/integration/test_end_to_end.py
import pytest
from pathlib import Path

class TestEndToEndProcessing:
    @pytest.mark.asyncio
    async def test_complete_processing_pipeline(self, orchestrator, sample_excel_files):
        """Test complete processing pipeline"""
        result = await orchestrator.process_file(
            sample_excel_files["simple"],
            ProcessingOptions(
                include_security_scan=True,
                include_dependency_analysis=True,
                output_formats=["json", "html"]
            )
        )
        
        assert result.success is True
        assert result.data is not None
        assert len(result.data.queries) > 0
        assert result.data.dependencies is not None
        assert result.data.security is not None
    
    @pytest.mark.asyncio
    async def test_batch_processing(self, orchestrator, sample_excel_files):
        """Test batch processing of multiple files"""
        files = [sample_excel_files["simple"], sample_excel_files["complex"]]
        results = await orchestrator.process_batch(files, ProcessingOptions())
        
        assert len(results) == 2
        assert all(result.success for result in results)
```

#### Performance Testing
```python
# tests/benchmarks/performance_tests.py
import pytest
import time
from pathlib import Path

class TestPerformance:
    @pytest.mark.benchmark
    def test_large_file_processing_time(self, benchmark, orchestrator, sample_excel_files):
        """Benchmark large file processing time"""
        def process_large_file():
            return asyncio.run(orchestrator.process_file(sample_excel_files["large"]))
        
        result = benchmark(process_large_file)
        assert result.processing_time < 30000  # Less than 30 seconds
    
    @pytest.mark.benchmark
    def test_memory_usage(self, orchestrator, sample_excel_files):
        """Test memory usage during processing"""
        import psutil
        process = psutil.Process()
        
        initial_memory = process.memory_info().rss
        
        # Process file
        asyncio.run(orchestrator.process_file(sample_excel_files["large"]))
        
        peak_memory = process.memory_info().rss
        memory_used_mb = (peak_memory - initial_memory) / (1024 * 1024)
        
        assert memory_used_mb < 2048  # Less than 2GB
```

### Code Quality Standards

#### Linting Configuration
```toml
# pyproject.toml - Ruff configuration
[tool.ruff]
line-length = 100
target-version = "py39"
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings
    "F",   # pyflakes
    "I",   # isort
    "B",   # flake8-bugbear
    "C4",  # flake8-comprehensions
    "UP",  # pyupgrade
]
ignore = [
    "E501",  # line too long, handled by black
    "B008",  # do not perform function calls in argument defaults
]

[tool.black]
line-length = 100
target-version = ['py39']
include = '\.pyi?$'

[tool.mypy]
python_version = "3.9"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

#### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
  
  - repo: https://github.com/psf/black
    rev: 23.7.0
    hooks:
      - id: black
  
  - repo: https://github.com/charliermarsh/ruff-pre-commit
    rev: v0.0.280
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
  
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.5.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
```

---

## Implementation Roadmap

### Development Phases

#### Phase 1: MVP Foundation (8 weeks)
**Objective**: Establish core functionality for basic Power Query extraction

**Week 1-2: Project Setup**
- [ ] Initialize project structure and development environment
- [ ] Set up CI/CD pipeline with GitHub Actions
- [ ] Configure development tools (Poetry, pre-commit, testing)
- [ ] Create basic project documentation

**Week 3-4: Core Extraction**
- [ ] Implement [`ExcelExtractor`](src/excel_pq_extractor/extractors/excel_extractor.py:1) with OpenPyXL adapter
- [ ] Develop [`ConnectionExtractor`](src/excel_pq_extractor/extractors/connection_extractor.py:1) for Power Query detection
- [ ] Create basic [`MCodeParser`](src/excel_pq_extractor/parsers/m_code_parser.py:1) with Lark grammar
- [ ] Implement file validation and error handling

**Week 5-6: Basic Analysis**
- [ ] Develop [`OrchestrationManager`](src/excel_pq_extractor/core/orchestrator.py:1) for workflow coordination
- [ ] Implement basic data models with Pydantic validation
- [ ] Create simple dependency detection algorithms
- [ ] Add basic logging and monitoring

**Week 7-8: CLI and Reporting**
- [ ] Implement [`CLI interface`](src/excel_pq_extractor/interfaces/cli/main.py:1) with Click
- [ ] Develop [`JSONReporter`](src/excel_pq_extractor/reporters/json_reporter.py:1) for structured output
- [ ] Add comprehensive unit tests (>80% coverage)
- [ ] Create user documentation and examples

**Deliverables**:
- Working CLI application
- Basic Power Query extraction
- JSON report generation
- Comprehensive test suite
- User documentation

#### Phase 2: Enhanced Analysis (6 weeks)
**Objective**: Add advanced analysis capabilities and additional interfaces

**Week 9-10: Advanced Parsing**
- [ ] Enhance M code parser with complete grammar support
- [ ] Implement [`FunctionAnalyzer`](src/excel_pq_extractor/parsers/function_analyzer.py:1) for M function detection
- [ ] Add support for custom M functions
- [ ] Implement AST-based code analysis

**Week 11-12: Dependency Analysis**
- [ ] Develop [`DependencyAnalyzer`](src/excel_pq_extractor/analyzers/dependency_analyzer.py:1) with NetworkX
- [ ] Implement cycle detection and impact analysis
- [ ] Create dependency graph visualization
- [ ] Add topological sorting for execution order

**Week 13-14: Security and GUI**
- [ ] Implement [`SecurityScanner`](src/excel_pq_extractor/analyzers/security_analyzer.py:1) with pattern matching
- [ ] Develop credential detection and risk scoring
- [ ] Create [`GUI interface`](src/excel_pq_extractor/interfaces/gui/main_window.py:1) with CustomTkinter
- [ ] Add interactive analysis features

**Deliverables**:
- Advanced M code analysis
- Dependency graph generation
- Security vulnerability detection
- Desktop GUI application
- Enhanced reporting formats

#### Phase 3: Performance and Integration (8 weeks)
**Objective**: Optimize performance and add enterprise features

**Week 15-16: Performance Optimization**
- [ ] Implement [`MemoryManager`](src/excel_pq_extractor/utils/memory.py:1) with monitoring
- [ ] Develop [`StreamingProcessor`](src/excel_pq_extractor/core/streaming.py:1) for large files
- [ ] Add [`MultiLevelCache`](src/excel_pq_extractor/utils/cache.py:1) system
- [ ] Implement concurrent processing capabilities

**Week 17-18: Additional Formats and Adapters**
- [ ] Add XLWings adapter for Windows COM integration
- [ ] Implement Calamine adapter for .xlsb support
- [ ] Develop [`ExcelReporter`](src/excel_pq_extractor/reporters/excel_reporter.py:1) and [`HTMLReporter`](src/excel_pq_extractor/reporters/html_reporter.py:1)
- [ ] Add interactive visualizations with Plotly

**Week 19-20: REST API**
- [ ] Implement [`FastAPI application`](src/excel_pq_extractor/interfaces/api/app.py:1)
- [ ] Add async processing with job queues
- [ ] Implement API authentication and rate limiting
- [ ] Create API documentation with OpenAPI

**Week 21-22: Batch Processing**
- [ ] Develop [`ConcurrentProcessingManager`](src/excel_pq_extractor/core/concurrent.py:1)
- [ ] Implement batch processing workflows
- [ ] Add progress tracking and status reporting
- [ ] Create batch processing CLI commands

**Deliverables**:
- High-performance processing engine
- REST API with async capabilities
- Batch processing functionality
- Multiple output formats
- Interactive visualizations

#### Phase 4: Enterprise Features (6 weeks)
**Objective**: Add enterprise-grade features and deployment options

**Week 23-24: Plugin System**
- [ ] Implement [`PluginManager`](src/excel_pq_extractor/plugins/manager.py:1) with discovery
- [ ] Develop plugin interfaces and base classes
- [ ] Create hook system for extensibility
- [ ] Add plugin configuration and validation

**Week 25-26: Advanced Security**
- [ ] Implement [`DataProtectionManager`](src/excel_pq_extractor/security/protection.py:1) with encryption
- [ ] Add [`AccessControlManager`](src/excel_pq_extractor/security/access.py:1) with RBAC
- [ ] Develop comprehensive audit logging
- [ ] Implement security monitoring and alerting

**Week 27-28: Deployment and Operations**
- [ ] Create Docker containers with multi-stage builds
- [ ] Develop Kubernetes deployment manifests
- [ ] Implement health checks and monitoring
- [ ] Add configuration management and secrets handling

**Deliverables**:
- Plugin system for extensibility
- Enterprise security features
- Container-based deployment
- Monitoring and operations tools

### Risk Mitigation Timeline

#### Technical Risks
| Week | Risk | Mitigation Activity |
|------|------|-------------------|
| 3-4 | Excel format compatibility | Implement multi-adapter pattern with fallbacks |
| 5-6 | M language parsing complexity | Create comprehensive test suite with real-world examples |
| 15-16 | Performance requirements | Implement streaming and memory management early |
| 19-20 | API scalability | Design async architecture from the start |

#### Business Risks
| Week | Risk | Mitigation Activity |
|------|------|-------------------|
| 7-8 | User adoption | Create intuitive CLI with rich output |
| 13-14 | GUI usability | Conduct user testing and feedback sessions |
| 21-22 | Enterprise requirements | Engage with enterprise users for feedback |
| 27-28 | Deployment complexity | Provide multiple deployment options |

### Success Metrics by Phase

#### Phase 1 Metrics
- [ ] Process 95% of test Excel files successfully
- [ ] Extract M code with 98% accuracy
- [ ] Complete processing in <60 seconds for 10MB files
- [ ] Achieve 80% unit test coverage

#### Phase 2 Metrics
- [ ] Detect 95% of query dependencies correctly
- [ ] Identify 90% of security vulnerabilities
- [ ] GUI usability score >7/10
- [ ] Support all modern Excel formats

#### Phase 3 Metrics
- [ ] Process 50MB files in <30 seconds
- [ ] Use <2GB RAM for large file processing
- [ ] Handle 5 concurrent file processing
- [ ] API response time <2 seconds

#### Phase 4 Metrics
- [ ] Plugin system supports 3rd party extensions
- [ ] Zero security vulnerabilities in audit
- [ ] Container startup time <30 seconds
- [ ] 99.9% uptime in production deployment

---

## Maintenance and Operations

### System Monitoring

#### Health Check System
```python
class SystemHealthMonitor:
    def __init__(self):
        self.health_checks: Dict[str, Callable] = {}
        self.health_history: List[HealthCheck] = []
    
    def register_health_check(self, name: str, check_func: Callable)
    async def run_health_checks(self) -> Dict[str, HealthCheck]
    def get_overall_health(self, results: Dict[str, HealthCheck]) -> HealthStatus
```

#### Built-in Health Checks
- **Memory Usage**: Monitor system and process memory consumption
- **Disk Space**: Check available disk space for cache and logs
- **File System**: Verify read/write access to required directories
- **Dependencies**: Validate external library availability
- **Configuration**: Ensure configuration files are valid and accessible

#### Performance Monitoring
```python
class PerformanceMonitor:
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()
    
    async def collect_metrics(self) -> Dict[str, Any]
    async def check_performance_thresholds(self, metrics: Dict[str, Any])
    async def generate_performance_report(self) -> str
```

### Logging and Audit

#### Structured Logging Configuration
```python
import structlog

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
```

#### Audit Event Types
- **File Access**: File read/write operations with checksums
- **Data Extraction**: Power Query extraction events
- **Security Scans**: Security vulnerability detection
- **Configuration Changes**: System configuration modifications
- **User Actions**: CLI/GUI/API user interactions
- **System Events**: Startup, shutdown, errors, warnings

### Backup and Recovery

#### Data Backup Strategy
```python
class BackupManager:
    def __init__(self, backup_dir: Path):
        self.backup_dir = backup_dir
        self.retention_days = 30
    
    async def backup_configuration(self) -> Path
    async def backup_cache_data(self) -> Path
    async def backup_audit_logs(self) -> Path
    async def cleanup_old_backups(self)
```

#### Recovery Procedures
1. **Configuration Recovery**: Restore from backup or regenerate defaults
2. **Cache Recovery**: Clear corrupted cache and rebuild from source
3. **Log Recovery**: Restore audit logs from backup if available
4. **Database Recovery**: Rebuild internal databases from source files

### Update and Migration

#### Version Management
```python
class VersionManager:
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.migrations: List[MigrationStep] = []
    
    async def migrate_to_version(self, target_version: str) -> bool
    def register_migration(self, migration: MigrationStep) -> None
```

#### Migration Examples
```python
# Example migration from v1.0 to v2.0
async def migrate_config_v1_to_v2():
    """Migrate configuration format from v1.0 to v2.0"""
    # Load old configuration
    old_config = load_config_v1()
    
    # Transform to new format
    new_config = transform_config_v1_to_v2(old_config)
    
    # Validate new configuration
    validate_config_v2(new_config)
    
    # Save new configuration
    save_config_v2(new_config)
    
    # Backup old configuration
    backup_config_v1(old_config)
```

### Troubleshooting Guide

#### Common Issues and Solutions

**Issue**: Excel file cannot be opened
- **Cause**: File corruption, unsupported format, or access permissions
- **Solution**: Verify file integrity, check format support, ensure read permissions
- **Diagnostic**: Run file validation with detailed error reporting

**Issue**: M code parsing fails
- **Cause**: Unsupported M language features or syntax errors
- **Solution**: Update parser grammar, add error recovery, report parsing issues
- **Diagnostic**: Enable debug logging for parser component

**Issue**: High memory usage
- **Cause**: Large files, memory leaks, or inefficient processing
- **Solution**: Enable streaming processing, check for memory leaks, tune garbage collection
- **Diagnostic**: Monitor memory usage with performance profiler

**Issue**: Slow processing performance
- **Cause**: Large files, inefficient algorithms, or resource contention
- **Solution**: Enable caching, optimize algorithms, increase resource limits
- **Diagnostic**: Run performance benchmarks and profiling

#### Diagnostic Tools
```python
class DiagnosticManager:
    async def collect_system_info(self) -> Dict[str, Any]
    async def generate_diagnostic_report(self) -> str
    async def run_connectivity_tests(self) -> Dict[str, bool]
    async def validate_installation(self) -> List[str]
```

### Support and Documentation

#### User Support Channels
- **Documentation**: Comprehensive user guides and API documentation
- **GitHub Issues**: Bug reports and feature requests
- **Community Forum**: User discussions and community support
- **Enterprise Support**: Dedicated support for enterprise customers

#### Documentation Maintenance
- **API Documentation**: Auto-generated from code annotations
- **User Guides**: Step-by-step tutorials and examples
- **Architecture Documentation**: Technical specifications and design decisions
- **Troubleshooting Guides**: Common issues and solutions
- **Release Notes**: Version changes and migration guides

---

## Appendices

### Appendix A: Project Structure Reference

```
excel_power_query_extractor/
├── README.md                           # Project overview and quick start
├── requirements.txt                    # Python dependencies
├── pyproject.toml                      # Poetry configuration and metadata
├── docker-compose.yml                  # Development environment setup
├── Dockerfile                          # Container image definition
│
├── src/excel_pq_extractor/            # Main application source code
│   ├── __init__.py                    # Package initialization
│   ├── main.py                        # Application entry point
│   │
│   ├── core/                          # Core business logic
│   │   ├── orchestrator.py            # Main workflow coordination
│   │   ├── validator.py               # Input validation
│   │   ├── exceptions.py              # Custom exception classes
│   │   └── models.py                  # Data models and schemas
│   │
│   ├── extractors/                    # Excel data extraction
│   │   ├── base_extractor.py          # Abstract base extractor
│   │   ├── excel_extractor.py         # Main Excel processing
│   │   ├── connection_extractor.py    # Power Query connections
│   │   └── metadata_extractor.py      # Excel metadata
│   │
│   ├── parsers/                       # M language parsing
│   │   ├── m_code_parser.py           # M language parser
│   │   ├── m_lexer.py                 # Lexical analysis
│   │   ├── m_ast.py                   # Abstract syntax tree
│   │   └── function_analyzer.py       # M function analysis
│   │
│   ├── analyzers/                     # Data analysis components
│   │   ├── dependency_analyzer.py     # Query dependencies
│   │   ├── security_analyzer.py       # Security scanning
│   │   ├── performance_analyzer.py    # Performance insights
│   │   └── graph_builder.py           # Dependency graphs
│   │
│   ├── reporters/                     # Report generation
│   │   ├── base_reporter.py           # Abstract reporter
│   │   ├── json_reporter.py           # JSON output
│   │   ├── excel_reporter.py          # Excel output
│   │   ├── html_reporter.py           # HTML output
│   │   └── template_manager.py        # Report templates
│   │
│   ├── interfaces/                    # User interfaces
│   │   ├── cli/                       # Command-line interface
│   │   ├── gui/                       # Desktop GUI
│   │   └── api/                       # REST API
│   │
│   ├── utils/                         # Utility modules
│   │   ├── config.py                  # Configuration management
│   │   ├── logging.py                 # Logging setup
│   │   ├── cache.py                   # Caching utilities
│   │   ├── file_utils.py              # File operations
│   │   └── platform_utils.py          # Platform-specific code
│   │
│   └── integrations/                  # External integrations
│       ├── dotnet/                    # .NET interop
│       └── native/                    # Native Excel APIs
│
├── tests/                             # Test suite
│   ├── unit/                          # Unit tests
│   ├── integration/                   # Integration tests
│   ├── benchmarks/                    # Performance tests
│   └── fixtures/                      # Test data files
│
├── docs/                              # Documentation
│   ├── architecture.md                # Architecture documentation
│   ├── api_reference.md               # API reference
│   ├── user_guide.md                  # User guide
│   └── developer_guide.md             # Developer guide
│
├── config/                            # Configuration files
│   ├── default.yaml                   # Default configuration
│   ├── development.yaml               # Development settings
│   └── production.yaml                # Production settings
│
├── templates/                         # Report templates
│   ├── reports/                       # Report templates
│   └── gui/                           # GUI templates
│
└── scripts/                           # Build and deployment scripts
    ├── build.py                       # Build automation
    ├── deploy.py                      # Deployment scripts
    └── benchmark.py                   # Performance benchmarking
```

### Appendix B: Technology Stack Summary

#### Core Dependencies
| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Language | Python | 3.9+ | Primary development language |
| Excel Processing | OpenPyXL | 3.1+ | Cross-platform Excel file handling |
| Excel Processing | XLWings | 0.30+ | Windows COM integration |
| Excel Processing | Calamine | 0.1+ | High-performance .xlsb reading |
| Parsing | Lark | 1.1+ | M language grammar parsing |
| Graph Analysis | NetworkX | 3.1+ | Dependency graph algorithms |
| Data Validation | Pydantic | 2.0+ | Type-safe data models |
| CLI Framework | Click | 8.1+ | Command-line interface |
| GUI Framework | CustomTkinter | 5.2+ | Modern desktop interface |
| Web Framework | FastAPI | 0.100+ | REST API development |
| Template Engine | Jinja2 | 3.1+ | Report template rendering |
| Visualization | Plotly | 5.15+ | Interactive graphs |

#### Development Tools
| Tool | Purpose | Configuration |
|------|---------|---------------|
| Poetry | Dependency management | pyproject.toml |
| Pytest | Testing framework | pytest.ini |
| Black | Code formatting | pyproject.toml |
| Ruff | Linting | pyproject.toml |
| MyPy | Type checking | mypy.ini |
| Pre-commit | Git hooks | .pre-commit-config.yaml |

### Appendix C: Performance Benchmarks

#### Target Performance Metrics
| Metric | Target | Measurement Method |
|--------|--------|--------------------|
| File Processing Time | <30s for 50MB files | End-to-end processing timer |
| Memory Usage | <2GB RAM peak | Process memory monitoring |
| Concurrent Files | 5 simultaneous | Resource utilization tracking |
| Cache Hit Rate | >80% for repeated files | Cache statistics |
| API Response Time | <2s for analysis requests | HTTP response timing |
| Startup Time | <10s for CLI/GUI | Application initialization timer |

#### Benchmark Test Cases
1. **Small Files** (1-5MB): Basic Power Query extraction
2. **Medium Files** (10-25MB): Complex dependency analysis
3. **Large Files** (50MB+): Memory-constrained processing
4. **Batch Processing**: Multiple files simultaneously
5. **Stress Testing**: Resource exhaustion scenarios

### Appendix D: Security Considerations

#### Security Threat Model
| Threat | Impact | Mitigation |
|--------|--------|------------|
| Malicious Excel Files | Code execution, data corruption | File validation, sandboxing |
| Credential Exposure | Data breach | Pattern detection, encryption |
| Path Traversal | Unauthorized file access | Path validation, sandboxing |
| Memory Exhaustion | Denial of service | Memory limits, monitoring |
| Configuration Tampering | System compromise | File integrity, access control |

#### Security Controls
- **Input Validation**: Comprehensive file and parameter validation
- **Access Control**: Role-based permissions with audit logging
- **Data Protection**: Encryption at rest and in transit
- **Monitoring**: Security event detection and alerting
- **Audit Trail**: Comprehensive logging of all operations

### Appendix E: Compliance and Standards

#### Standards Compliance
- **ISO 27001**: Information security management
- **GDPR**: Data protection and privacy
- **SOX**: Financial reporting controls
- **HIPAA**: Healthcare data protection (if applicable)

#### Code Quality Standards
- **PEP 8**: Python code style guidelines
- **Type Hints**: Full type annotation coverage
- **Documentation**: Comprehensive inline and external docs
- **Testing**: >90% code coverage with unit and integration tests

---

## Conclusion

This comprehensive architecture documentation provides a complete blueprint for implementing the Excel Power Query Extractor application. The design addresses all requirements from the PRD while providing a robust, scalable, and maintainable foundation for future enhancements.

### Key Architecture Strengths

1. **Modular Design**: Clear separation of concerns enables independent development and testing
2. **Extensibility**: Plugin system allows for custom functionality without core modifications
3. **Performance**: Optimized for large file processing with memory and time constraints
4. **Security**: Comprehensive security architecture with local processing and audit capabilities
5. **Cross-Platform**: Consistent functionality across Windows, macOS, and Linux
6. **Multiple Interfaces**: CLI, GUI, and API options for different user needs
7. **Enterprise Ready**: Scalable deployment options with monitoring and operations support

### Implementation Success Factors

- **Incremental Development**: Phased approach with clear milestones and deliverables
- **Quality Assurance**: Comprehensive testing strategy with automated CI/CD
- **Documentation**: Thorough documentation for users, developers, and operators
- **Community Engagement**: Open development process with user feedback integration
- **Performance Focus**: Continuous monitoring and optimization throughout development

This architecture provides a solid foundation for building a world-class Excel Power Query analysis tool that meets enterprise requirements while remaining accessible to individual users.

---

**Document Version**: 1.0
**Last Updated**: August 2025
**Authors**: Architecture Team
**Reviewers**: Technical Leadership, Product Management
**Status**: Approved for Implementation