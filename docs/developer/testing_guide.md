# Comprehensive Testing Guide

## Overview

This document provides a complete guide to the testing infrastructure for the Excel Power Query Extractor application. The testing suite is designed to ensure reliability, performance, and security across all components.

## Test Architecture

### Test Categories

1. **Unit Tests** (`tests/unit/`)
   - Core model validation and serialization
   - Individual component functionality
   - Business logic verification
   - Error handling and edge cases

2. **Integration Tests** (`tests/integration/`)
   - Component interaction validation
   - End-to-end workflow testing
   - Data flow consistency
   - Cross-component error handling

3. **Performance Tests** (`tests/performance/`)
   - Baseline performance validation
   - Scalability testing
   - Memory usage monitoring
   - Throughput measurement

4. **Security Tests** (`tests/unit/test_security.py`)
   - Vulnerability detection accuracy
   - Credential scanning validation
   - Compliance checking
   - Security pattern matching

## Test Infrastructure

### Configuration

The testing infrastructure is configured through several key files:

- **`pytest.ini`**: Main pytest configuration with markers, coverage settings, and test discovery
- **`tests/conftest.py`**: Shared fixtures, test utilities, and mock data generators
- **`tests/utils/`**: Testing utilities and helper functions

### Key Features

- **Comprehensive Coverage**: 90%+ code coverage requirement with branch coverage
- **Performance Monitoring**: Built-in performance tracking and regression detection
- **Mock Data Generation**: Realistic test data generation for various scenarios
- **Cross-Platform Testing**: Validation across Windows, macOS, and Linux
- **Parallel Execution**: Concurrent test execution for faster feedback

## Running Tests

### Prerequisites

```bash
# Install development dependencies
poetry install --with dev

# Or using pip
pip install -r requirements-dev.txt
```

### Basic Test Execution

```bash
# Run all tests
pytest

# Run specific test categories
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m performance   # Performance tests only
pytest -m security      # Security tests only

# Run tests with coverage
pytest --cov=src/excel_pq_extractor --cov-report=html

# Run tests in parallel
pytest -n auto
```

### Advanced Test Options

```bash
# Run tests with detailed output
pytest -v --tb=long

# Run only fast tests (exclude slow/performance tests)
pytest -m "not slow"

# Run tests with memory profiling
pytest --memray

# Run specific test file
pytest tests/unit/test_core_models.py

# Run specific test method
pytest tests/unit/test_core_models.py::TestFileInput::test_file_input_creation
```

## Test Categories in Detail

### Unit Tests

#### Core Models (`tests/unit/test_core_models.py`)
- **FileInput**: File validation, type checking, existence verification
- **ExcelMetadata**: Metadata extraction and validation
- **PowerQueryConnection**: Connection validation and M code handling
- **SecurityFinding**: Security issue representation and validation
- **DependencyGraph**: Graph operations and cycle detection

#### Extractors (`tests/unit/test_extractors.py`)
- **ExcelExtractor**: Base extractor functionality
- **OpenpyxlExtractor**: OpenPyXL-based extraction
- **CalamineExtractor**: Calamine-based extraction for binary formats
- **MetadataExtractor**: File metadata and properties extraction
- **ConnectionExtractor**: Power Query connection extraction

#### Security (`tests/unit/test_security.py`)
- **SecurityScanner**: Main security scanning orchestration
- **CredentialScanner**: Hardcoded credential detection
- **ConnectionScanner**: Insecure connection detection
- **PrivacyScanner**: PII and privacy violation detection
- **ComplianceChecker**: Regulatory compliance validation

### Integration Tests

#### End-to-End Workflow (`tests/integration/test_end_to_end.py`)
- **Complete Analysis Pipeline**: File input → extraction → parsing → analysis → reporting
- **Batch Processing**: Multiple file processing with error handling
- **Error Recovery**: Graceful degradation and fallback mechanisms
- **Performance Monitoring**: Resource usage tracking throughout pipeline

#### Component Integration
- **Extractor-Parser Integration**: Data flow between extraction and parsing
- **Parser-Analyzer Integration**: AST to dependency graph conversion
- **Analyzer-Security Integration**: Dependency analysis with security scanning
- **Security-Reporter Integration**: Security findings to report generation

### Performance Tests

#### Baseline Performance (`tests/performance/test_performance.py`)
- **Single File Processing**: Performance benchmarks for individual files
- **Batch Processing**: Concurrent file processing performance
- **Memory Usage**: Memory consumption monitoring and leak detection
- **Scalability**: Performance with large datasets and high connection counts

#### Performance Metrics
- **Execution Time**: Processing time for various file sizes
- **Memory Usage**: Peak and average memory consumption
- **CPU Utilization**: Processor usage during operations
- **Throughput**: Files/connections processed per second

### Security Tests

#### Vulnerability Detection
- **Credential Scanning**: Detection of hardcoded passwords, API keys, secrets
- **Connection Security**: Insecure protocols, blocked domains, SSL validation
- **Privacy Compliance**: PII detection, GDPR/CCPA compliance checking
- **Pattern Matching**: Security pattern accuracy and false positive rates

## Test Data and Fixtures

### Mock Data Generation

The testing suite includes comprehensive mock data generators:

```python
from tests.utils.mock_data import MockDataGenerator, MockDataConfig

# Generate test connections
generator = MockDataGenerator(MockDataConfig(
    num_connections=10,
    complexity_level="medium",
    include_vulnerabilities=True
))

connections = generator.generate_power_query_connections()
```

### Test Fixtures

Key fixtures available in `tests/conftest.py`:

- **`temp_dir`**: Temporary directory for test files
- **`test_data_dir`**: Structured test data directory
- **`sample_excel_files`**: Mock Excel files with various characteristics
- **`sample_m_code`**: Collection of M language code samples
- **`mock_power_query_connections`**: Realistic Power Query connections
- **`performance_monitor`**: Performance tracking utilities

### Excel File Generation

The test suite can generate realistic Excel files:

```python
from tests.utils.excel_generators import ExcelFileGenerator

# Create Excel file with Power Query content
content = ExcelFileGenerator.create_mock_excel_content(
    size=1024*1024,  # 1MB
    has_power_queries=True,
    is_corrupted=False
)
```

## Continuous Integration

### GitHub Actions Workflow

The CI/CD pipeline (`.github/workflows/test-suite.yml`) includes:

1. **Multi-Platform Testing**: Ubuntu, Windows, macOS
2. **Multi-Python Version**: Python 3.9, 3.10, 3.11, 3.12
3. **Parallel Execution**: Concurrent test execution for faster feedback
4. **Coverage Reporting**: Automated coverage reports to Codecov
5. **Performance Regression**: Automated performance regression detection
6. **Security Scanning**: Automated security vulnerability scanning

### Test Stages

1. **Unit Tests**: Fast, isolated component tests
2. **Integration Tests**: Component interaction validation
3. **Performance Tests**: Baseline and regression testing
4. **Security Tests**: Vulnerability and compliance validation
5. **Cross-Platform Tests**: Multi-OS compatibility validation
6. **Code Quality**: Linting, formatting, and type checking
7. **Deployment Tests**: Package building and smoke testing

### Quality Gates

- **Coverage Threshold**: Minimum 90% code coverage
- **Performance Regression**: Maximum 10% performance degradation
- **Security Scanning**: No high-severity vulnerabilities
- **Code Quality**: All linting and formatting checks pass

## Test Markers

The testing suite uses pytest markers for test categorization:

```python
@pytest.mark.unit           # Unit tests
@pytest.mark.integration    # Integration tests
@pytest.mark.performance    # Performance tests
@pytest.mark.security       # Security tests
@pytest.mark.slow           # Slow-running tests
@pytest.mark.memory_intensive # Memory-intensive tests
@pytest.mark.network        # Tests requiring network access
@pytest.mark.windows        # Windows-specific tests
@pytest.mark.regression     # Regression tests
@pytest.mark.smoke          # Smoke tests
```

## Performance Benchmarking

### Baseline Requirements

- **Single File Processing**: < 5 seconds for files up to 10MB
- **Batch Processing**: < 30 seconds for 10 files
- **Memory Usage**: < 500MB peak memory for typical workloads
- **Concurrent Processing**: Support for 10+ concurrent operations

### Performance Monitoring

```python
from tests.utils.performance import PerformanceMonitor

monitor = PerformanceMonitor()
monitor.start_monitoring()

# ... perform operations ...

summary = monitor.get_summary()
assert summary['peak_memory_mb'] < 500
assert summary['total_time'] < 30.0
```

## Security Testing

### Vulnerability Categories

1. **Credentials**: Hardcoded passwords, API keys, secrets
2. **Connections**: Insecure protocols, untrusted domains
3. **Privacy**: PII exposure, data leakage
4. **Injection**: SQL injection, code injection vulnerabilities
5. **Compliance**: GDPR, HIPAA, SOX, PCI-DSS violations

### Security Test Data

```python
# Test M code with security vulnerabilities
vulnerable_code = '''
let
    Password = "secret123",
    ApiKey = "sk-1234567890abcdef",
    Source = Web.Contents("http://insecure.com/api")
in
    Source
'''
```

## Troubleshooting

### Common Issues

1. **Test Failures on Windows**
   - Path separator issues: Use `Path` objects instead of string concatenation
   - File locking: Ensure proper file handle cleanup

2. **Memory Test Failures**
   - Garbage collection: Force `gc.collect()` before memory measurements
   - Background processes: Run tests in isolated environment

3. **Performance Test Variability**
   - System load: Run performance tests on dedicated CI runners
   - Timing precision: Use appropriate time measurement granularity

### Debugging Tests

```bash
# Run tests with debugging
pytest --pdb                    # Drop into debugger on failure
pytest --pdb-trace             # Drop into debugger on start
pytest -s                      # Don't capture output
pytest --lf                    # Run last failed tests only
pytest --tb=long               # Detailed traceback
```

## Contributing to Tests

### Writing New Tests

1. **Follow Naming Conventions**
   ```python
   def test_specific_functionality_with_expected_outcome():
       """Test description explaining what is being tested."""
   ```

2. **Use Appropriate Markers**
   ```python
   @pytest.mark.unit
   @pytest.mark.asyncio
   async def test_async_functionality():
   ```

3. **Include Docstrings**
   ```python
   def test_file_validation():
       """Test that file validation correctly identifies invalid files."""
   ```

4. **Use Fixtures Appropriately**
   ```python
   def test_with_temp_file(temp_dir):
       test_file = temp_dir / "test.xlsx"
       # ... test implementation
   ```

### Test Review Checklist

- [ ] Test has clear, descriptive name
- [ ] Test includes docstring explaining purpose
- [ ] Appropriate markers are applied
- [ ] Fixtures are used correctly
- [ ] Assertions are specific and meaningful
- [ ] Error cases are tested
- [ ] Performance implications are considered
- [ ] Test is deterministic and repeatable

## Metrics and Reporting

### Coverage Reports

Coverage reports are generated in multiple formats:
- **Terminal**: Real-time coverage feedback
- **HTML**: Detailed line-by-line coverage (`htmlcov/index.html`)
- **XML**: Machine-readable format for CI integration

### Performance Reports

Performance metrics are tracked and reported:
- **Execution Time**: Per-test and aggregate timing
- **Memory Usage**: Peak and average memory consumption
- **Resource Utilization**: CPU and I/O usage patterns

### Test Results

Test results are available in multiple formats:
- **JUnit XML**: For CI/CD integration
- **JSON**: For programmatic analysis
- **HTML**: For human-readable reports

## Best Practices

### Test Design

1. **Isolation**: Tests should not depend on each other
2. **Determinism**: Tests should produce consistent results
3. **Speed**: Unit tests should be fast (< 1 second each)
4. **Clarity**: Test intent should be obvious from the code
5. **Coverage**: Aim for high coverage but focus on critical paths

### Mock Usage

1. **External Dependencies**: Mock external services and APIs
2. **File System**: Use temporary directories and mock files
3. **Time-Dependent Code**: Mock datetime for consistent results
4. **Random Data**: Use fixed seeds for reproducible results

### Performance Testing

1. **Baseline Establishment**: Set clear performance baselines
2. **Regression Detection**: Monitor for performance degradation
3. **Resource Monitoring**: Track memory and CPU usage
4. **Scalability Validation**: Test with realistic data volumes

## Conclusion

The comprehensive testing suite ensures the Excel Power Query Extractor maintains high quality, performance, and security standards. Regular execution of the full test suite provides confidence in the application's reliability and helps prevent regressions.

For questions or issues with the testing infrastructure, please refer to the project documentation or open an issue in the project repository.