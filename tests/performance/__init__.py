"""
Performance and load testing package for Excel Power Query Extractor.

This package contains performance tests, benchmarks, and load testing
utilities for validating system performance under various conditions.
"""

from .test_performance import PerformanceTestSuite
from .test_benchmarks import BenchmarkSuite
from .test_load import LoadTestSuite
from .test_memory import MemoryTestSuite
from .test_scalability import ScalabilityTestSuite

__all__ = [
    'PerformanceTestSuite',
    'BenchmarkSuite', 
    'LoadTestSuite',
    'MemoryTestSuite',
    'ScalabilityTestSuite'
]