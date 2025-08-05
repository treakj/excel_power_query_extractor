# Excel Power Query Extractor

A comprehensive application designed to analyze Excel files (.xlsx, .xlsm, .xlsb) and extract, organize, and document all Power Query connections and their associated M code.

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Features

- **Multi-Format Support**: Analyze .xlsx, .xlsm, and .xlsb Excel files
- **Power Query Extraction**: Extract all Power Query connections and M code
- **Dependency Analysis**: Build dependency graphs with cycle detection
- **Security Scanning**: Detect embedded credentials and security vulnerabilities
- **Multiple Interfaces**: CLI, GUI, and REST API interfaces
- **Multi-Format Reports**: Generate reports in JSON, HTML, Excel, and CSV formats
- **Cross-Platform**: Supports Windows, macOS, and Linux
- **Performance Optimized**: Handle large files efficiently with memory management

## Quick Start

### Installation

```bash
# Install from PyPI (when available)
pip install excel-pq-extractor

# Or install from source
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor
pip install -e .
```

### Basic Usage

#### Command Line Interface

```bash
# Analyze a single Excel file
excel-pq-extractor analyze myfile.xlsx

# Analyze with specific output formats
excel-pq-extractor analyze myfile.xlsx --format json --format html

# Batch analyze all Excel files in a directory
excel-pq-extractor batch /path/to/excel/files --recursive

# Get help
excel-pq-extractor --help
```

#### Python API

```python
import asyncio
from pathlib import Path
from excel_pq_extractor import OrchestrationManager, ConfigurationManager, ProcessingOptions

async def analyze_file():
    # Initialize configuration
    config = ConfigurationManager()
    await config.initialize()
    
    # Create orchestrator
    orchestrator = OrchestrationManager(config)
    await orchestrator.initialize()
    
    # Set processing options
    options = ProcessingOptions(
        include_security_scan=True,
        include_dependency_analysis=True,
        output_formats=["json", "html"]
    )
    
    # Process file
    result = await orchestrator.process_file(
        Path("myfile.xlsx"), 
        options
    )
    
    if result.success:
        print(f"Found {len(result.data.queries)} Power Query connections")
        print(f"Security risk score: {result.data.get_security_risk_score():.2f}/10.0")
    
    await orchestrator.cleanup()

# Run analysis
asyncio.run(analyze_file())
```

#### GUI Interface

```bash
# Launch GUI application
excel-pq-extractor --interface gui
```

#### REST API

```bash
# Start API server
excel-pq-extractor --interface api

# API will be available at http://localhost:8000
# Interactive docs at http://localhost:8000/docs
```

## Installation Options

### Basic Installation

```bash
pip install excel-pq-extractor
```

### With Optional Features

```bash
# Install with GUI support
pip install excel-pq-extractor[gui]

# Install with API support
pip install excel-pq-extractor[api]

# Install with visualization support
pip install excel-pq-extractor[visualization]

# Install with Windows-specific Excel integration
pip install excel-pq-extractor[windows]

# Install everything
pip install excel-pq-extractor[all]
```

### Development Installation

```bash
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install with Poetry (recommended)
poetry install --extras "all"

# Or with pip
pip install -e .[all]
pip install -r requirements-dev.txt
```

## Architecture

The application follows a modular architecture with clear separation of concerns:

- **Core Layer**: Business logic, data models, and orchestration
- **Extractors**: Excel file processing and Power Query extraction
- **Parsers**: M language code parsing and AST generation
- **Analyzers**: Dependency analysis and security scanning
- **Reporters**: Multi-format report generation
- **Interfaces**: CLI, GUI, and API user interfaces
- **Utils**: Configuration, logging, caching, and utilities

## Configuration

The application uses hierarchical YAML configuration:

```yaml
# config/default.yaml
processing:
  max_file_size_mb: 50
  max_memory_mb: 2048
  timeout_seconds: 1800

security:
  scan_enabled: true
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8

reporting:
  supported_formats: ["json", "html", "excel", "csv"]
  default_format: "json"
```

Environment-specific overrides:
- `config/development.yaml`
- `config/production.yaml`
- Environment variables with `EXCEL_PQ_` prefix

## Output Formats

### JSON Report
```json
{
  "metadata": {
    "file_info": {
      "path": "example.xlsx",
      "size_mb": 2.5
    },
    "worksheet_count": 3
  },
  "queries": [
    {
      "connection_id": "Query1",
      "name": "Sales Data",
      "connection_type": "table",
      "m_code_raw": "let Source = Excel.CurrentWorkbook()..."
    }
  ],
  "security": {
    "risk_score": 3.2,
    "findings": []
  }
}
```

### HTML Report
Interactive HTML report with:
- Summary dashboard
- Query details with syntax highlighting
- Dependency graph visualization
- Security findings with recommendations

### Excel Report
Formatted Excel workbook with:
- Summary worksheet
- Query inventory
- Security analysis
- Dependency matrix

## Security Features

- **Credential Detection**: Identify hardcoded passwords, API keys, and tokens
- **Path Analysis**: Detect hardcoded file paths and network locations
- **Risk Scoring**: Calculate overall security risk scores
- **Audit Logging**: Comprehensive audit trail for compliance
- **Local Processing**: All processing happens locally, no data leaves your environment

## Performance

- **Memory Efficient**: Streaming processing for large files
- **Concurrent Processing**: Handle multiple files simultaneously
- **Caching**: Multi-level caching for improved performance
- **Resource Monitoring**: Built-in memory and performance monitoring

### Performance Targets
- Process 50MB files in <30 seconds
- Use <2GB RAM maximum
- Support up to 5 concurrent files

## Development

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install --extras "all"

# Install pre-commit hooks
poetry run pre-commit install

# Run tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src/excel_pq_extractor
```

### Code Quality

The project uses several tools to maintain code quality:

- **Black**: Code formatting
- **Ruff**: Fast Python linter
- **MyPy**: Static type checking
- **Pre-commit**: Git hooks for quality checks

```bash
# Format code
poetry run black src tests

# Lint code
poetry run ruff check src tests

# Type checking
poetry run mypy src
```

### Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src/excel_pq_extractor --cov-report=html

# Run specific test categories
poetry run pytest -m "not slow"  # Skip slow tests
poetry run pytest tests/unit/     # Unit tests only
poetry run pytest tests/integration/  # Integration tests only
```

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass (`poetry run pytest`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: [Read the Docs](https://excel-pq-extractor.readthedocs.io)
- **Issues**: [GitHub Issues](https://github.com/excel-pq-extractor/excel-pq-extractor/issues)
- **Discussions**: [GitHub Discussions](https://github.com/excel-pq-extractor/excel-pq-extractor/discussions)

## Roadmap

- [ ] Enhanced M language parser with complete grammar support
- [ ] Plugin system for custom extractors and analyzers
- [ ] Real-time collaboration features
- [ ] Integration with popular BI tools
- [ ] Advanced visualization capabilities
- [ ] Machine learning-based anomaly detection

## Acknowledgments

- Microsoft for the Power Query M language specification
- The Python community for excellent libraries
- Contributors and users who provide feedback and improvements

---

**Excel Power Query Extractor** - Making Power Query analysis simple and comprehensive.