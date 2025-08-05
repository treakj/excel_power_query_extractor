"""
REST API interface for Excel Power Query Extractor.

This package provides a FastAPI-based REST API for programmatic access
to Excel Power Query extraction and analysis functionality.
"""

from .app import api_main

__all__ = [
    "api_main",
]