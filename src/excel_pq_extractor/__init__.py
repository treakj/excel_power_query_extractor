"""
Excel Power Query Extractor

A comprehensive application designed to analyze Excel files (.xlsx, .xlsm, .xlsb) 
and extract, organize, and document all Power Query connections and their associated M code.
"""

__version__ = "1.0.0"
__author__ = "Excel PQ Extractor Team"
__email__ = "support@excel-pq-extractor.com"
__description__ = "Excel Power Query Extractor and Analyzer"

from .core.models import (
    FileInput,
    PowerQueryConnection,
    MCodeAST,
    DependencyGraph,
    SecurityFinding,
    ConsolidatedReport,
)

__all__ = [
    "FileInput",
    "PowerQueryConnection", 
    "MCodeAST",
    "DependencyGraph",
    "SecurityFinding",
    "ConsolidatedReport",
]