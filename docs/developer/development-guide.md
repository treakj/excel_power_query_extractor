# Development Guide

This guide provides comprehensive information for developers who want to contribute to or extend Excel Power Query Extractor. It covers setup, coding standards, testing, and contribution guidelines.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Environment](#development-environment)
3. [Project Structure](#project-structure)
4. [Coding Standards](#coding-standards)
5. [Testing](#testing)
6. [Documentation](#documentation)
7. [Contributing](#contributing)
8. [Release Process](#release-process)

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- Poetry (recommended) or pip
- Node.js and npm (for frontend components)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
   cd excel-pq-extractor
   ```

2. **Install dependencies with Poetry (recommended):**
   ```bash
   poetry install
   ```

3. **Or install with pip:**
   ```bash
   pip install -e .
   pip install -r requirements-dev.txt
   ```

4. **Install pre-commit hooks:**
   ```bash
   pre-commit install
   ```

### Quick Start

1. **Run tests:**
   ```bash
   poetry run pytest
   ```

2. **Run CLI:**
   ```bash
   poetry run excel-pq-extractor --help
   ```

3. **Run development server:**
   ```bash
   poetry run excel-pq-extractor --interface api
   ```

## Development Environment

### Setting Up Poetry

If you don't have Poetry installed:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### Virtual Environment

Poetry automatically manages virtual environments. To activate:

```bash
poetry shell
```

### IDE Configuration

#### VS Code

Recommended extensions:
- Python
- Pylance
- Black Formatter
- Ruff
- MyPy

Configuration in `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": ".venv/bin/python",
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.linting.mypyEnabled": true
}
```

#### PyCharm

- Configure interpreter to use Poetry environment
- Enable Black and Ruff formatting on save
- Configure MyPy for type checking

### Environment Variables

Create a `.env` file for local development:

```bash
# Development configuration
EXCEL_PQ_ENV=development
EXCEL_PQ_LOGGING_LEVEL=DEBUG
EXCEL_PQ_PROCESSING_MAX_FILE_SIZE_MB=100
```

## Project Structure

```
excel-pq-extractor/
├── src/
│   └── excel_pq_extractor/
│       ├── __init__.py
│       ├── main.py
│       ├── core/
│       ├── extractors/
│       ├── parsers/
│       ├── analyzers/
│       ├── reporters/
│       ├── security/
│       ├── interfaces/
│       └── utils/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── performance/
│   └── utils/
├── docs/
├── examples/
├── config/
├── templates/
├── scripts/
├── .github/
├── pyproject.toml
├── poetry.lock
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Core Modules

- **core/**: Core business logic and data models
- **extractors/**: Excel file extraction components
- **parsers/**: M language parsing and analysis
- **analyzers/**: Data analysis and dependency detection
- **reporters/**: Report generation in multiple formats
- **security/**: Security scanning and vulnerability detection
- **interfaces/**: User interface implementations (CLI, GUI, API)
- **utils/**: Utility functions and common services

## Coding Standards

### Python Style Guide

Follow PEP 8 with these additional guidelines:

1. **Line Length**: Maximum 100 characters
2. **Naming Conventions**:
   - Classes: `PascalCase`
   - Functions and variables: `snake_case`
   - Constants: `UPPER_SNAKE_CASE`
3. **Type Hints**: Required for all function signatures
4. **Docstrings**: Use Google-style docstrings

### Code Formatting

#### Black

All code is formatted with Black:

```bash
poetry run black src tests
```

#### Ruff

Code is linted with Ruff:

```bash
poetry run ruff check src tests
```

#### MyPy

Type checking with MyPy:

```bash
poetry run mypy src
```

### Pre-commit Hooks

Pre-commit hooks automatically format and lint code:

```bash
# Install hooks
poetry run pre-commit install

# Run manually
poetry run pre-commit run --all-files
```

### Example Code Style

```python
from typing import List, Optional
from pathlib import Path

class DataProcessor:
    """Processes Excel data and extracts Power Query connections."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize the data processor.
        
        Args:
            config_path: Optional path to configuration file
            
        Raises:
            ConfigurationError: If configuration is invalid
        """
        self.config_path = config_path
        self._validate_config()
    
    async def process_file(self, file_path: Path) -> ProcessingResult:
        """Process an Excel file and extract Power Query connections.
        
        Args:
            file_path: Path to Excel file to process
            
        Returns:
            ProcessingResult containing analysis results
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ProcessingError: If processing fails
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Implementation here
        pass
```

## Testing

### Test Structure

```
tests/
├── unit/              # Unit tests for individual components
├── integration/       # Integration tests for combined components
├── performance/        # Performance and benchmark tests
├── conftest.py        # Test configuration and fixtures
└── utils/             # Test utilities and mock data
```

### Running Tests

#### All Tests

```bash
poetry run pytest
```

#### Unit Tests Only

```bash
poetry run pytest tests/unit/
```

#### Integration Tests

```bash
poetry run pytest tests/integration/
```

#### Performance Tests

```bash
poetry run pytest tests/performance/ -m benchmark
```

#### With Coverage

```bash
poetry run pytest --cov=src/excel_pq_extractor --cov-report=html
```

### Writing Tests

#### Unit Test Example

```python
import pytest
from pathlib import Path
from excel_pq_extractor.extractors.openpyxl_extractor import OpenPyxlExtractor
from excel_pq_extractor.core.models import ExcelMetadata

class TestOpenPyxlExtractor:
    """Test OpenPyxlExtractor functionality."""
    
    def test_extract_metadata(self, sample_excel_file: Path):
        """Test metadata extraction from Excel file."""
        extractor = OpenPyxlExtractor()
        
        # Act
        metadata = extractor.extract_metadata(sample_excel_file)
        
        # Assert
        assert isinstance(metadata, ExcelMetadata)
        assert metadata.worksheet_count > 0
        assert metadata.file_info.file_path == sample_excel_file

    def test_extract_connections(self, sample_excel_file: Path):
        """Test Power Query connection extraction."""
        extractor = OpenPyxlExtractor()
        
        # Act
        connections = extractor.extract_connections(sample_excel_file)
        
        # Assert
        assert isinstance(connections, list)
        # Add more specific assertions based on expected content
```

#### Integration Test Example

```python
import pytest
from pathlib import Path
from excel_pq_extractor import OrchestrationManager, ConfigurationManager

class TestEndToEndProcessing:
    """End-to-end integration tests."""
    
    @pytest.fixture
    async def orchestrator(self):
        """Create and initialize orchestrator."""
        config = ConfigurationManager()
        await config.initialize()
        
        orchestrator = OrchestrationManager(config)
        await orchestrator.initialize()
        
        yield orchestrator
        
        await orchestrator.cleanup()
    
    async def test_process_sample_file(self, sample_excel_file: Path, orchestrator):
        """Test complete file processing workflow."""
        # Act
        result = await orchestrator.process_file(sample_excel_file)
        
        # Assert
        assert result.success
        assert result.data is not None
        assert len(result.data.queries) >= 0
```

### Test Fixtures

Common fixtures in `conftest.py`:

```python
import pytest
from pathlib import Path

@pytest.fixture
def sample_excel_file() -> Path:
    """Provide path to sample Excel file for testing."""
    return Path("tests/data/sample.xlsx")

@pytest.fixture
def mock_config() -> dict:
    """Provide mock configuration for testing."""
    return {
        "processing": {
            "max_file_size_mb": 50,
            "timeout_seconds": 300
        },
        "security": {
            "scan_enabled": True
        }
    }
```

## Documentation

### Documentation Structure

Documentation follows the Diátaxis framework:
- **Tutorials**: Learning-oriented guides
- **How-to Guides**: Problem-solving guides
- **Technical Reference**: Information-oriented reference
- **Explanation**: Understanding-oriented discussion

### Writing Documentation

#### Markdown Style

Use MyST Markdown for documentation:

```markdown
# Page Title

## Section

This is a paragraph with **bold** and *italic* text.

### Subsection

Here's a code block:

```python
def example_function(param: str) -> bool:
    """Example function docstring."""
    return True
```

Here's a table:

| Column 1 | Column 2 |
|----------|----------|
| Value 1  | Value 2  |

Here's a note:

```{note}
This is a note.
```
```

#### API Documentation

API documentation is generated from docstrings using Sphinx autodoc:

```python
class ExampleClass:
    """Example class for demonstrating docstrings.
    
    This class shows how to write proper docstrings for
    Sphinx autodoc generation.
    
    Attributes:
        attribute1: Description of attribute1.
        attribute2: Description of attribute2.
    """
    
    def example_method(self, param1: str, param2: int = 10) -> bool:
        """Example method.
        
        This method demonstrates proper docstring formatting
        for methods.
        
        Args:
            param1: Description of param1.
            param2: Description of param2. Defaults to 10.
            
        Returns:
            Description of return value.
            
        Raises:
            ValueError: Description of when this error is raised.
        """
        pass
```

### Building Documentation

```bash
# Install documentation dependencies
poetry install --with docs

# Build documentation
poetry run sphinx-build -b html docs/ docs/_build/html/

# Serve documentation locally
poetry run sphinx-autobuild docs/ docs/_build/html/
```

## Contributing

### Contribution Workflow

1. **Fork the repository**
2. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
4. **Add tests for new functionality**
5. **Ensure all tests pass:**
   ```bash
   poetry run pytest
   ```

6. **Format code:**
   ```bash
   poetry run black src tests
   ```

7. **Lint code:**
   ```bash
   poetry run ruff check src tests
   ```

8. **Type check:**
   ```bash
   poetry run mypy src
   ```

9. **Commit changes:**
   ```bash
   git commit -m "Add feature: brief description"
   ```

10. **Push to your fork:**
    ```bash
    git push origin feature/your-feature-name
    ```

11. **Create Pull Request**

### Pull Request Guidelines

- Include a clear description of changes
- Reference any related issues
- Ensure all tests pass
- Follow coding standards
- Add tests for new functionality
- Update documentation as needed

### Code Review Process

1. **Automated Checks**
   - Pre-commit hooks pass
   - All tests pass
   - Code coverage maintained
   - No linting errors

2. **Manual Review**
   - Code quality and readability
   - Adherence to architecture principles
   - Security considerations
   - Performance implications

### Commit Message Guidelines

Follow conventional commit format:

```
type(scope): brief description

Detailed description of changes.
Include any breaking changes or migration notes.

Fixes #123
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test changes
- `chore`: Maintenance tasks

## Release Process

### Versioning

Follow Semantic Versioning (SemVer):
- MAJOR version for incompatible API changes
- MINOR version for backward-compatible functionality
- PATCH version for backward-compatible bug fixes

### Release Steps

1. **Update version in `pyproject.toml`**
2. **Update changelog**
3. **Create release branch:**
   ```bash
   git checkout -b release/v1.2.3
   ```

4. **Run release tests:**
   ```bash
   poetry run pytest
   ```

5. **Create GitHub release**
6. **Publish to PyPI:**
   ```bash
   poetry build
   poetry publish
   ```

7. **Update documentation**
8. **Merge release branch**

### Changelog Format

```
## [1.2.3] - 2025-01-15

### Added
- New feature description

### Changed
- Updated behavior description

### Fixed
- Bug fix description

### Security
- Security improvement description
```

## Development Tools

### Debugging

Use Python debugger (pdb):

```python
import pdb; pdb.set_trace()
```

Or with logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```

### Profiling

Performance profiling with cProfile:

```bash
python -m cProfile -o profile.out script.py
```

Analyze results:

```python
import pstats
stats = pstats.Stats('profile.out')
stats.sort_stats('cumulative')
stats.print_stats(20)
```

### Memory Profiling

Memory profiling with memory_profiler:

```bash
pip install memory-profiler
python -m memory_profiler script.py
```

## Best Practices

### Error Handling

Always handle exceptions appropriately:

```python
try:
    result = process_file(file_path)
except FileNotFoundError:
    logger.error(f"File not found: {file_path}")
    raise
except ProcessingError as e:
    logger.error(f"Processing failed: {e}")
    # Handle specific error cases
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise ProcessingError(f"Failed to process {file_path}: {e}")
```

### Resource Management

Use context managers for resource cleanup:

```python
class ResourceManager:
    def __enter__(self):
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()
        
# Usage
with ResourceManager() as manager:
    # Use manager
    pass
# Cleanup happens automatically
```

### Asynchronous Programming

Use async/await for I/O bound operations:

```python
import asyncio

class AsyncProcessor:
    async def process_files(self, file_paths: List[Path]):
        """Process multiple files concurrently."""
        tasks = [self.process_file(path) for path in file_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    
    async def process_file(self, file_path: Path):
        """Process a single file asynchronously."""
        # Async file operations
        async with aiofiles.open(file_path, 'r') as f:
            content = await f.read()
        # Process content
        return result
```

### Configuration Management

Use the configuration manager for all settings:

```python
from excel_pq_extractor.utils.config import ConfigurationManager

class ConfigurableComponent:
    def __init__(self, config_manager: ConfigurationManager):
        self.config = config_manager
        self.max_file_size = self.config.get("processing.max_file_size_mb", 50)
        self.timeout = self.config.get("processing.timeout_seconds", 300)
```

## Conclusion

This development guide provides a comprehensive overview of how to contribute to Excel Power Query Extractor. By following these guidelines, you can ensure your contributions align with project standards and can be easily integrated into the codebase.

For architectural information, see the [Architecture Documentation](architecture.md). For API details, see the [API Reference](api-reference.md).