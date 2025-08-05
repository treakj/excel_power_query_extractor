"""
Core data models for Excel Power Query Extractor.

This module defines the primary data structures used throughout the application,
including file inputs, Power Query connections, M code AST, dependency graphs,
security findings, and consolidated reports.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, validator


class FileType(str, Enum):
    """Supported Excel file types."""
    XLSX = ".xlsx"
    XLSM = ".xlsm"
    XLSB = ".xlsb"


class ConnectionType(str, Enum):
    """Power Query connection types."""
    TABLE = "table"
    FUNCTION = "function"
    PARAMETER = "parameter"
    QUERY = "query"
    OTHER = "other"


class SecuritySeverity(str, Enum):
    """Security finding severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ProcessingStatus(str, Enum):
    """Processing status for files and operations."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class FileInput:
    """Input file information and metadata."""
    file_path: Path
    file_size: int
    file_type: str
    checksum: str
    timestamp: datetime
    
    def __post_init__(self):
        """Validate file input after initialization."""
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        if self.file_type not in [ft.value for ft in FileType]:
            raise ValueError(f"Unsupported file type: {self.file_type}")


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
    
    class Config:
        arbitrary_types_allowed = True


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
    
    def __post_init__(self):
        """Validate connection after initialization."""
        if not self.connection_id:
            raise ValueError("Connection ID cannot be empty")
        if not self.name:
            raise ValueError("Connection name cannot be empty")


class MCodeFunction(BaseModel):
    """M language function information."""
    name: str
    parameters: List[str] = Field(default_factory=list)
    return_type: Optional[str] = None
    description: Optional[str] = None
    is_custom: bool = False


class MCodeStep(BaseModel):
    """Individual step in M code query."""
    step_name: str
    expression: str
    depends_on: List[str] = Field(default_factory=list)
    step_type: str = "transformation"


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
    
    def __post_init__(self):
        """Validate AST after initialization."""
        if not self.connection_id:
            raise ValueError("Connection ID cannot be empty")


class QueryDependency(BaseModel):
    """Dependency relationship between queries."""
    source_query: str
    target_query: str
    dependency_type: str = "reference"
    strength: float = Field(default=1.0, ge=0.0, le=1.0)


@dataclass
class DependencyGraph:
    """Dependency graph for Power Query connections."""
    nodes: List[str] = field(default_factory=list)
    edges: List[QueryDependency] = field(default_factory=list)
    cycles: List[List[str]] = field(default_factory=list)
    root_queries: List[str] = field(default_factory=list)
    leaf_queries: List[str] = field(default_factory=list)
    depth_levels: Dict[str, int] = field(default_factory=dict)
    
    def add_node(self, node_id: str) -> None:
        """Add a node to the graph."""
        if node_id not in self.nodes:
            self.nodes.append(node_id)
    
    def add_edge(self, source: str, target: str, dependency_type: str = "reference") -> None:
        """Add an edge to the graph."""
        self.add_node(source)
        self.add_node(target)
        
        dependency = QueryDependency(
            source_query=source,
            target_query=target,
            dependency_type=dependency_type
        )
        self.edges.append(dependency)


class SecurityPattern(BaseModel):
    """Security pattern for vulnerability detection."""
    pattern_id: str
    name: str
    regex_pattern: str
    severity: SecuritySeverity
    category: str
    description: str
    recommendation: str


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
    
    def __post_init__(self):
        """Validate security finding after initialization."""
        if self.severity not in [s.value for s in SecuritySeverity]:
            raise ValueError(f"Invalid severity: {self.severity}")
        
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError("Confidence must be between 0.0 and 1.0")


class SecurityReport(BaseModel):
    """Consolidated security report."""
    findings: List[SecurityFinding] = Field(default_factory=list)
    risk_score: float = Field(default=0.0, ge=0.0, le=10.0)
    scan_timestamp: datetime = Field(default_factory=datetime.now)
    patterns_used: List[str] = Field(default_factory=list)
    
    @validator('risk_score')
    def validate_risk_score(cls, v):
        if not (0.0 <= v <= 10.0):
            raise ValueError('Risk score must be between 0.0 and 10.0')
        return v


class ProcessingOptions(BaseModel):
    """Options for file processing."""
    include_security_scan: bool = True
    include_dependency_analysis: bool = True
    include_performance_analysis: bool = False
    output_formats: List[str] = Field(default_factory=lambda: ["json"])
    max_file_size_mb: int = 50
    timeout_seconds: int = 1800
    enable_caching: bool = True
    
    @validator('output_formats')
    def validate_output_formats(cls, v):
        valid_formats = ["json", "html", "excel", "csv"]
        for fmt in v:
            if fmt not in valid_formats:
                raise ValueError(f"Invalid output format: {fmt}")
        return v


class ProcessingResult(BaseModel):
    """Result of file processing operation."""
    success: bool
    file_path: str
    processing_time: float
    data: Optional['ConsolidatedReport'] = None
    error_message: Optional[str] = None
    warnings: List[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True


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
    
    def get_query_count(self) -> int:
        """Get total number of queries."""
        return len(self.queries)
    
    def get_security_risk_score(self) -> float:
        """Get overall security risk score."""
        return self.security.risk_score if self.security else 0.0
    
    def has_circular_dependencies(self) -> bool:
        """Check if there are circular dependencies."""
        return bool(self.dependencies and self.dependencies.cycles)


class PerformanceMetric(BaseModel):
    """Performance monitoring metric."""
    metric_name: str
    value: float
    unit: str
    timestamp: datetime = Field(default_factory=datetime.now)
    context: Dict[str, Any] = Field(default_factory=dict)


class HealthCheck(BaseModel):
    """System health check result."""
    check_name: str
    status: str  # "healthy", "warning", "critical"
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)
    details: Dict[str, Any] = Field(default_factory=dict)


class AuditEvent(BaseModel):
    """Audit log event."""
    event_id: str
    event_type: str
    user_id: Optional[str] = None
    resource: str
    action: str
    result: str
    timestamp: datetime = Field(default_factory=datetime.now)
    details: Dict[str, Any] = Field(default_factory=dict)


# Update forward references
ProcessingResult.model_rebuild()