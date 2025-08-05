# API Reference

This document provides a comprehensive reference for the Excel Power Query Extractor API. It details all public classes, functions, and modules available for integration and extension.

## Table of Contents

1. [Core Modules](#core-modules)
2. [Extractor Modules](#extractor-modules)
3. [Parser Modules](#parser-modules)
4. [Analyzer Modules](#analyzer-modules)
5. [Reporter Modules](#reporter-modules)
6. [Security Modules](#security-modules)
7. [Interface Modules](#interface-modules)
8. [Utility Modules](#utility-modules)

## Core Modules

### Core Models

The core models define the primary data structures used throughout the application.

#### FileInput

```python
@dataclass
class FileInput:
    """Input file information and metadata."""
    file_path: Path
    file_size: int
    file_type: str
    checksum: str
    timestamp: datetime
```

**Attributes:**
- `file_path` (Path): Path to the input file
- `file_size` (int): Size of the file in bytes
- `file_type` (str): File type extension
- `checksum` (str): File checksum for integrity verification
- `timestamp` (datetime): Timestamp of file processing

#### ExcelMetadata

```python
class ExcelMetadata(BaseModel):
    """Excel workbook metadata and properties."""
    file_info: FileInput
    workbook_properties: Dict[str, Any] = Field(default_factory=dict)
    worksheet_count: int = 0
    worksheet_names: List[str] = Field(default_factory=list)
    has_macros: bool = False
    has_external_connections: bool = False
    creation_date: Optional[datetime] = None
    last_modified: Optional[datetime] = None
    author: Optional[str] = None
    application: Optional[str] = None
```

**Attributes:**
- `file_info` (FileInput): Input file information
- `workbook_properties` (Dict[str, Any]): Workbook properties
- `worksheet_count` (int): Number of worksheets
- `worksheet_names` (List[str]): Names of worksheets
- `has_macros` (bool): Whether workbook contains macros
- `has_external_connections` (bool): Whether workbook has external connections
- `creation_date` (Optional[datetime]): Workbook creation date
- `last_modified` (Optional[datetime]): Last modification date
- `author` (Optional[str]): Workbook author
- `application` (Optional[str]): Creating application

#### PowerQueryConnection

```python
@dataclass
class PowerQueryConnection:
    """Power Query connection information."""
    connection_id: str
    name: str
    description: Optional[str] = None
    connection_type: str = ConnectionType.QUERY.value
    source_info: Dict[str, Any] = field(default_factory=dict)
    last_refresh: Optional[datetime] = None
    refresh_status: str = "unknown"
    m_code_raw: str = ""
```

**Attributes:**
- `connection_id` (str): Unique connection identifier
- `name` (str): Connection name
- `description` (Optional[str]): Connection description
- `connection_type` (str): Type of connection
- `source_info` (Dict[str, Any]): Source information
- `last_refresh` (Optional[datetime]): Last refresh timestamp
- `refresh_status` (str): Refresh status
- `m_code_raw` (str): Raw M code

#### MCodeAST

```python
@dataclass
class MCodeAST:
    """Abstract Syntax Tree for M language code."""
    connection_id: str
    raw_code: str
    parsed_tree: Dict[str, Any] = field(default_factory=dict)
    variables: List[str] = field(default_factory=list)
    functions_used: List[str] = field(default_factory=list)
    data_sources: List[str] = field(default_factory=list)
    parameters: List[str] = field(default_factory=list)
    steps: List[Dict[str, Any]] = field(default_factory=list)
```

**Attributes:**
- `connection_id` (str): Connection identifier
- `raw_code` (str): Raw M code
- `parsed_tree` (Dict[str, Any]): Parsed AST tree
- `variables` (List[str]): Variable names
- `functions_used` (List[str]): Functions used in code
- `data_sources` (List[str]): Data sources referenced
- `parameters` (List[str]): Parameters used
- `steps` (List[Dict[str, Any]]): Processing steps

#### DependencyGraph

```python
@dataclass
class DependencyGraph:
    """Dependency graph for Power Query connections."""
    nodes: List[str] = field(default_factory=list)
    edges: List[QueryDependency] = field(default_factory=list)
    cycles: List[List[str]] = field(default_factory=list)
    root_queries: List[str] = field(default_factory=list)
    leaf_queries: List[str] = field(default_factory=list)
    depth_levels: Dict[str, int] = field(default_factory=dict)
```

**Attributes:**
- `nodes` (List[str]): Graph nodes
- `edges` (List[QueryDependency]): Graph edges
- `cycles` (List[List[str]]): Circular dependencies
- `root_queries` (List[str]): Root queries
- `leaf_queries` (List[str]): Leaf queries
- `depth_levels` (Dict[str, int]): Query depth levels

#### SecurityFinding

```python
@dataclass
class SecurityFinding:
    """Security vulnerability finding."""
    finding_id: str
    severity: str
    category: str
    description: str
    location: str
    recommendation: str
    pattern_matched: Optional[str] = None
    confidence: float = 1.0
```

**Attributes:**
- `finding_id` (str): Unique finding identifier
- `severity` (str): Finding severity level
- `category` (str): Finding category
- `description` (str): Finding description
- `location` (str): Finding location
- `recommendation` (str): Remediation recommendation
- `pattern_matched` (Optional[str]): Matched pattern
- `confidence` (float): Confidence level (0.0-1.0)

#### ConsolidatedReport

```python
@dataclass
class ConsolidatedReport:
    """Consolidated analysis report for an Excel file."""
    metadata: ExcelMetadata
    queries: List[PowerQueryConnection] = field(default_factory=list)
    parsed_code: List[MCodeAST] = field(default_factory=list)
    dependencies: Optional[DependencyGraph] = None
    security: Optional[SecurityReport] = None
    statistics: Dict[str, Any] = field(default_factory=dict)
    generation_timestamp: datetime = field(default_factory=datetime.now)
    processing_options: Optional[ProcessingOptions] = None
```

**Attributes:**
- `metadata` (ExcelMetadata): File metadata
- `queries` (List[PowerQueryConnection]): Power Query connections
- `parsed_code` (List[MCodeAST]): Parsed M code
- `dependencies` (Optional[DependencyGraph]): Dependency graph
- `security` (Optional[SecurityReport]): Security report
- `statistics` (Dict[str, Any]): Processing statistics
- `generation_timestamp` (datetime): Report generation timestamp
- `processing_options` (Optional[ProcessingOptions]): Processing options

### Core Exceptions

#### ProcessingError

```python
class ProcessingError(Exception):
    """Base exception for processing errors."""
    pass
```

#### ConfigurationError

```python
class ConfigurationError(Exception):
    """Exception for configuration errors."""
    pass
```

#### ValidationError

```python
class ValidationError(Exception):
    """Exception for validation errors."""
    pass
```

### Core Orchestrator

#### OrchestrationManager

```python
class OrchestrationManager:
    """Main orchestrator for processing Excel files."""
    
    async def initialize(self) -> None:
        """Initialize the orchestrator."""
        pass
    
    async def process_file(self, file_path: Path, options: ProcessingOptions) -> ProcessingResult:
        """Process a single Excel file."""
        pass
    
    async def process_batch(self, file_paths: List[Path], options: ProcessingOptions) -> List[ProcessingResult]:
        """Process multiple Excel files."""
        pass
    
    async def cleanup(self) -> None:
        """Clean up resources."""
        pass
```

**Methods:**
- `initialize()`: Initialize the orchestrator
- `process_file()`: Process a single file
- `process_batch()`: Process multiple files
- `cleanup()`: Clean up resources

## Extractor Modules

### ExcelExtractor

```python
class ExcelExtractor(ABC):
    """Base class for Excel file extractors."""
    
    @abstractmethod
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """Extract metadata from Excel file."""
        pass
    
    @abstractmethod
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """Extract Power Query connections from Excel file."""
        pass
```

### OpenPyxlExtractor

```python
class OpenPyxlExtractor(ExcelExtractor):
    """Extractor using openpyxl library."""
    pass
```

### XlWingsExtractor

```python
class XlWingsExtractor(ExcelExtractor):
    """Extractor using xlwings library (Windows only)."""
    pass
```

### CalamineExtractor

```python
class CalamineExtractor(ExcelExtractor):
    """Extractor using calamine library."""
    pass
```

## Parser Modules

### MCodeParser

```python
class MCodeParser:
    """Parser for M language code."""
    
    def parse(self, m_code: str) -> MCodeAST:
        """Parse M code into AST."""
        pass
    
    def extract_functions(self, m_code: str) -> List[str]:
        """Extract function calls from M code."""
        pass
    
    def extract_variables(self, m_code: str) -> List[str]:
        """Extract variable definitions from M code."""
        pass
```

### FunctionAnalyzer

```python
class FunctionAnalyzer:
    """Analyzer for M language functions."""
    
    def analyze_complexity(self, ast: MCodeAST) -> Dict[str, Any]:
        """Analyze function complexity."""
        pass
    
    def analyze_performance(self, ast: MCodeAST) -> Dict[str, Any]:
        """Analyze function performance characteristics."""
        pass
```

## Analyzer Modules

### DependencyAnalyzer

```python
class DependencyAnalyzer:
    """Analyzer for query dependencies."""
    
    def analyze(self, connections: List[PowerQueryConnection]) -> DependencyGraph:
        """Analyze dependencies between queries."""
        pass
    
    def detect_cycles(self, graph: DependencyGraph) -> List[List[str]]:
        """Detect circular dependencies."""
        pass
```

### SecurityAnalyzer

```python
class SecurityAnalyzer:
    """Analyzer for security vulnerabilities."""
    
    def analyze(self, connections: List[PowerQueryConnection]) -> SecurityReport:
        """Analyze security vulnerabilities in queries."""
        pass
    
    def scan_credentials(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]:
        """Scan for embedded credentials."""
        pass
```

### QualityAnalyzer

```python
class QualityAnalyzer:
    """Analyzer for code quality metrics."""
    
    def analyze_quality(self, connections: List[PowerQueryConnection]) -> Dict[str, Any]:
        """Analyze code quality metrics."""
        pass
```

## Reporter Modules

### JSONReporter

```python
class JSONReporter:
    """Reporter for JSON format output."""
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate JSON report."""
        pass
```

### HTMLReporter

```python
class HTMLReporter:
    """Reporter for HTML format output."""
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate HTML report."""
        pass
```

### ExcelReporter

```python
class ExcelReporter:
    """Reporter for Excel format output."""
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate Excel report."""
        pass
```

### CSVReporter

```python
class CSVReporter:
    """Reporter for CSV format output."""
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate CSV report."""
        pass
```

## Security Modules

### SecurityScanner

```python
class SecurityScanner:
    """Main security scanner."""
    
    async def initialize(self) -> None:
        """Initialize security scanner."""
        pass
    
    def scan(self, connections: List[PowerQueryConnection]) -> SecurityReport:
        """Scan connections for security issues."""
        pass
    
    def add_pattern(self, pattern: SecurityPattern) -> None:
        """Add custom security pattern."""
        pass
```

### CredentialScanner

```python
class CredentialScanner:
    """Scanner for embedded credentials."""
    
    def scan_m_code(self, m_code: str) -> List[SecurityFinding]:
        """Scan M code for credentials."""
        pass
```

### MCodeScanner

```python
class MCodeScanner:
    """Scanner for M code security issues."""
    
    def scan(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]:
        """Scan M code for security issues."""
        pass
```

## Interface Modules

### CLI Interface

#### cli_main

```python
def cli_main(config_path: Optional[Path] = None) -> None:
    """Main entry point for CLI interface."""
    pass
```

### API Interface

#### api_main

```python
def api_main(config_path: Optional[Path] = None, host: str = "0.0.0.0", port: int = 8000) -> None:
    """Main entry point for API interface."""
    pass
```

### GUI Interface

#### gui_main

```python
def gui_main(config_path: Optional[Path] = None) -> None:
    """Main entry point for GUI interface."""
    pass
```

## Utility Modules

### Configuration

#### ConfigurationManager

```python
class ConfigurationManager:
    """Manages application configuration."""
    
    async def initialize(self, environment: Optional[str] = None) -> None:
        """Initialize configuration."""
        pass
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        pass
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        pass
```

### Logging

#### setup_logging

```python
def setup_logging(config: Dict[str, Any]) -> None:
    """Set up application logging."""
    pass
```

#### get_logger

```python
def get_logger(name: str) -> structlog.BoundLogger:
    """Get configured logger."""
    pass
```

### Caching

#### CacheManager

```python
class CacheManager:
    """Manages application caching."""
    
    async def initialize(self) -> None:
        """Initialize cache."""
        pass
    
    def get(self, key: str) -> Any:
        """Get value from cache."""
        pass
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        pass
```

### File Utilities

#### FileUtils

```python
class FileUtils:
    """Utility functions for file operations."""
    
    @staticmethod
    def validate_file(file_path: Path) -> bool:
        """Validate file exists and is accessible."""
        pass
    
    @staticmethod
    def get_file_checksum(file_path: Path) -> str:
        """Calculate file checksum."""
        pass
```

## Enumerations

### FileType

```python
class FileType(str, Enum):
    """Supported Excel file types."""
    XLSX = ".xlsx"
    XLSM = ".xlsm"
    XLSB = ".xlsb"
```

### ConnectionType

```python
class ConnectionType(str, Enum):
    """Power Query connection types."""
    TABLE = "table"
    FUNCTION = "function"
    PARAMETER = "parameter"
    QUERY = "query"
    OTHER = "other"
```

### SecuritySeverity

```python
class SecuritySeverity(str, Enum):
    """Security finding severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
```

### ProcessingStatus

```python
class ProcessingStatus(str, Enum):
    """Processing status for files and operations."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
```

## Data Classes

### ProcessingOptions

```python
class ProcessingOptions(BaseModel):
    """Options for file processing."""
    include_security_scan: bool = True
    include_dependency_analysis: bool = True
    include_performance_analysis: bool = False
    output_formats: List[str] = Field(default_factory=lambda: ["json"])
    max_file_size_mb: int = 50
    timeout_seconds: int = 1800
    enable_caching: bool = True
```

### ProcessingResult

```python
class ProcessingResult(BaseModel):
    """Result of file processing operation."""
    success: bool
    file_path: str
    processing_time: float
    data: Optional[ConsolidatedReport] = None
    error_message: Optional[str] = None
    warnings: List[str] = Field(default_factory=list)
```

## Constants

### Default Values

```python
# Default processing options
DEFAULT_MAX_FILE_SIZE_MB = 50
DEFAULT_TIMEOUT_SECONDS = 1800
DEFAULT_CONCURRENT_FILES = 5

# Default security settings
DEFAULT_SECURITY_SCAN_ENABLED = True
DEFAULT_RISK_THRESHOLDS = {
    "low": 0.3,
    "medium": 0.6,
    "high": 0.8
}

# Default caching settings
DEFAULT_CACHE_ENABLED = True
DEFAULT_CACHE_TTL_HOURS = 24
```

## Error Handling

All public API functions should properly handle and propagate exceptions:

```python
try:
    result = await orchestrator.process_file(file_path, options)
    if not result.success:
        print(f"Processing failed: {result.error_message}")
except ProcessingError as e:
    print(f"Processing error: {e}")
except ConfigurationError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Best Practices

### Resource Management

Always properly initialize and clean up resources:

```python
# Initialize components
config_manager = ConfigurationManager()
await config_manager.initialize()

orchestrator = OrchestrationManager(config_manager)
await orchestrator.initialize()

try:
    # Process files
    result = await orchestrator.process_file(file_path, options)
finally:
    # Clean up resources
    await orchestrator.cleanup()
```

### Configuration

Use the configuration manager for all settings:

```python
# Get configuration values
max_file_size = config.get("processing.max_file_size_mb", 50)
timeout_seconds = config.get("processing.timeout_seconds", 1800)
security_enabled = config.get("security.scan_enabled", True)
```

### Error Handling

Implement comprehensive error handling:

```python
async def robust_processing(file_path: Path, options: ProcessingOptions):
    """Process file with comprehensive error handling."""
    try:
        # Validate input
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Process file with timeout
        try:
            result = await asyncio.wait_for(
                orchestrator.process_file(file_path, options),
                timeout=options.timeout_seconds
            )
            return result
        except asyncio.TimeoutError:
            raise ProcessingError(f"Processing timeout for {file_path}")
            
    except Exception as e:
        logger.error(f"Processing failed for {file_path}: {e}")
        raise
```

## Version Compatibility

The API is designed to be backward compatible within major versions. Breaking changes will be introduced only in major version updates with proper deprecation warnings.

## Further Reading

For implementation details and usage examples, see:
- [Development Guide](development-guide.md)
- [Extensions Guide](extensions.md)
- [Code Examples](code-examples.md)

For architectural information, see:
- [Architecture Documentation](architecture.md)