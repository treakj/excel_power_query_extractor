"""
Report generation modules for Excel Power Query Extractor.

This package contains comprehensive components for generating reports in multiple formats,
including JSON, HTML, Excel, PDF, CSV, and Markdown outputs with customizable templates,
performance optimization, and advanced customization features.
"""

from .report_manager import ReportManager
from .json_reporter import JSONReporter
from .html_reporter import HTMLReporter
from .excel_reporter import ExcelReporter
from .csv_reporter import CSVReporter
from .pdf_reporter import PDFReporter
from .markdown_reporter import MarkdownReporter
from .template_engine import TemplateEngine
from .report_customizer import (
    ReportCustomizer,
    ReportCustomization,
    ReportFilter,
    BrandingConfig,
    ContentConfig,
    FilterPresets,
    BrandingThemes
)
from .performance_optimizer import (
    PerformanceOptimizer,
    ProgressTracker,
    ProgressInfo,
    PerformanceConfig
)

__all__ = [
    # Core components
    "ReportManager",
    
    # Format-specific reporters
    "JSONReporter",
    "HTMLReporter",
    "ExcelReporter",
    "CSVReporter",
    "PDFReporter",
    "MarkdownReporter",
    
    # Supporting components
    "TemplateEngine",
    "ReportCustomizer",
    "PerformanceOptimizer",
    
    # Configuration classes
    "ReportCustomization",
    "ReportFilter",
    "BrandingConfig",
    "ContentConfig",
    "PerformanceConfig",
    
    # Utility classes
    "ProgressTracker",
    "ProgressInfo",
    "FilterPresets",
    "BrandingThemes",
]