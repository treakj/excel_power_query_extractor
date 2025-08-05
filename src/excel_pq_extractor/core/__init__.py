"""
Core business logic modules for Excel Power Query Extractor.

This package contains the central orchestration and coordination logic,
data models, validation, and exception handling.
"""

from .models import (
    FileInput,
    PowerQueryConnection,
    MCodeAST,
    DependencyGraph,
    SecurityFinding,
    ConsolidatedReport,
    ProcessingOptions,
    ProcessingResult,
    ExcelMetadata,
    SecurityReport,
)
from .orchestrator import OrchestrationManager
from .validator import InputValidator
from .exceptions import (
    ExcelPQExtractorError,
    FileValidationError,
    ExtractionError,
    ParsingError,
    SecurityScanError,
    ConfigurationError,
)

__all__ = [
    # Data Models
    "FileInput",
    "PowerQueryConnection",
    "MCodeAST",
    "DependencyGraph",
    "SecurityFinding",
    "ConsolidatedReport",
    "ProcessingOptions",
    "ProcessingResult",
    "ExcelMetadata",
    "SecurityReport",
    
    # Core Components
    "OrchestrationManager",
    "InputValidator",
    
    # Exceptions
    "ExcelPQExtractorError",
    "FileValidationError",
    "ExtractionError",
    "ParsingError",
    "SecurityScanError",
    "ConfigurationError",
]