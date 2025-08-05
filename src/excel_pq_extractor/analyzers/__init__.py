"""
Analysis modules for Excel Power Query Extractor.

This package contains components for analyzing extracted data,
including dependency analysis, security scanning, and performance analysis.
"""

from .dependency_analyzer import DependencyAnalyzer
from .security_analyzer import SecurityAnalyzer

__all__ = [
    "DependencyAnalyzer",
    "SecurityAnalyzer",
]