"""
Excel data extraction modules for Excel Power Query Extractor.

This package contains components for extracting data from Excel files,
including metadata extraction, Power Query connection detection,
multi-adapter support for different Excel formats, validation,
and performance optimization.
"""

from .excel_extractor import ExcelExtractor, IExcelExtractor, ProgressCallback
from .connection_extractor import ConnectionExtractor, MCodeAnalyzer
from .metadata_extractor import MetadataExtractor
from .openpyxl_extractor import OpenPyXLExtractor
from .xlwings_extractor import XLWingsExtractor
from .calamine_extractor import CalamineExtractor
from .extractor_factory import ExtractorFactory, ExtractorStrategy, get_extractor_factory, cleanup_extractor_factory
from .validation import FileValidator, ValidationError, validate_excel_file
from .performance import (
    PerformanceMonitor, StreamingProcessor, PerformanceOptimizer,
    PerformanceMetrics, get_performance_monitor, cleanup_performance_monitor
)

__all__ = [
    # Main interfaces
    "ExcelExtractor",
    "IExcelExtractor",
    "ConnectionExtractor",
    "MetadataExtractor",
    
    # Concrete extractors
    "OpenPyXLExtractor",
    "XLWingsExtractor",
    "CalamineExtractor",
    
    # Factory and strategy
    "ExtractorFactory",
    "ExtractorStrategy",
    "get_extractor_factory",
    "cleanup_extractor_factory",
    
    # Validation
    "FileValidator",
    "ValidationError",
    "validate_excel_file",
    
    # Performance optimization
    "PerformanceMonitor",
    "StreamingProcessor",
    "PerformanceOptimizer",
    "PerformanceMetrics",
    "get_performance_monitor",
    "cleanup_performance_monitor",
    
    # Utilities
    "ProgressCallback",
    "MCodeAnalyzer",
]