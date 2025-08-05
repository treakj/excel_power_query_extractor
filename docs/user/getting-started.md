# Getting Started Guide

This guide provides step-by-step instructions to help you quickly install and start using Excel Power Query Extractor. It covers installation, basic configuration, and your first analysis.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Basic Configuration](#basic-configuration)
5. [First Analysis](#first-analysis)
6. [Understanding Results](#understanding-results)
7. [Next Steps](#next-steps)

## System Requirements

### Minimum Requirements

- **Operating System**: 
  - Windows 10/11
  - macOS 10.15+ (Catalina or later)
  - Linux (Ubuntu 20.04+, CentOS 8+, Debian 11+)
- **Processor**: 2 GHz dual-core or better
- **Memory**: 4 GB RAM
- **Disk Space**: 2 GB free space
- **Python**: 3.9 or higher

### Recommended Requirements

- **Operating System**: Latest stable versions
- **Processor**: Multi-core processor
- **Memory**: 8 GB RAM or more
- **Disk Space**: 5 GB free space (SSD recommended)
- **Python**: 3.11 or higher

## Installation

### Method 1: Using pip (Recommended)

```bash
# Install from PyPI
pip install excel-pq-extractor

# Verify installation
excel-pq-extractor --version
```

### Method 2: Using Poetry (Development)

```bash
# Clone repository
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Verify installation
excel-pq-extractor --version
```

### Installing Optional Features

```bash
# Install with GUI support
pip install excel-pq-extractor[gui]

# Install with API support
pip install excel-pq-extractor[api]

# Install with visualization support
pip install excel-pq-extractor[visualization]

# Install everything
pip install excel-pq-extractor[all]
```

## Quick Start

### Command Line Interface

After installation, you can immediately start using the CLI:

```bash
# Get help
excel-pq-extractor --help

# Analyze a single file
excel-pq-extractor analyze myfile.xlsx

# Process multiple files
excel-pq-extractor batch /path/to/excel/files

# Start GUI (if installed with GUI support)
excel-pq-extractor --interface gui

# Start API server (if installed with API support)
excel-pq-extractor --interface api
```

### Basic Analysis

Perform your first analysis:

```bash
# Analyze a single Excel file
excel-pq-extractor analyze sample.xlsx

# Analyze with specific output formats
excel-pq-extractor analyze sample.xlsx --format html --format json

# Analyze without security scanning (faster)
excel-pq-extractor analyze sample.xlsx --no-security
```

## Basic Configuration

### Configuration File

The application uses YAML configuration files. Create a basic configuration:

```yaml
# config/user.yaml
processing:
  max_file_size_mb: 100
  timeout_seconds: 3600

security:
  scan_enabled: true

reporting:
  default_format: "html"
  output_dir: "./reports"
```

### Environment Variables

You can also configure using environment variables:

```bash
# Set processing timeout
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Enable security scanning
export EXCEL_PQ_SECURITY_SCAN_ENABLED=true

# Set output directory
export EXCEL_PQ_REPORTING_OUTPUT_DIR="./my-reports"
```

### Configuration Validation

Validate your configuration:

```bash
# Validate default configuration
excel-pq-extractor config validate

# Validate custom configuration
excel-pq-extractor config validate --config-file ./config/user.yaml

# Show current configuration
excel-pq-extractor config show
```

## First Analysis

### Preparing Your Data

Before analysis, ensure your Excel file:
- Is in .xlsx, .xlsm, or .xlsb format
- Contains Power Query connections
- Is not password-protected
- Is accessible to the application

### Running Analysis

```bash
# Basic analysis
excel-pq-extractor analyze myfile.xlsx

# Analysis with custom configuration
excel-pq-extractor analyze myfile.xlsx --config ./config/user.yaml

# Analysis with multiple output formats
excel-pq-extractor analyze myfile.xlsx --format json --format html --format excel

# Analysis with custom output directory
excel-pq-extractor analyze myfile.xlsx --output ./my-analysis-results
```

### Batch Processing

Process multiple files at once:

```bash
# Process all Excel files in a directory
excel-pq-extractor batch ./excel-files/

# Process recursively
excel-pq-extractor batch ./excel-files/ --recursive

# Process with specific pattern
excel-pq-extractor batch ./files/ --pattern "*.xlsm"

# Process with parallel execution
excel-pq-extractor batch ./files/ --parallel 5
```

## Understanding Results

### Output Directory

By default, results are saved in the `output/` directory:

```
output/
├── analysis_myfile_20250115_103000.json
├── analysis_myfile_20250115_103000.html
├── analysis_myfile_20250115_103000.xlsx
└── logs/
    └── analysis_20250115_103000.log
```

### JSON Output

The JSON output contains structured data:

```json
{
  "metadata": {
    "file_info": {
      "path": "myfile.xlsx",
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

The HTML report provides an interactive dashboard:
- Summary statistics
- Query details with syntax highlighting
- Dependency visualization
- Security findings
- Export options

### Excel Report

The Excel report contains multiple worksheets:
- Summary dashboard
- Query inventory
- Security analysis
- Dependency matrix
- Raw data sheets

## Next Steps

### Exploring Features

After your first analysis, explore advanced features:

```bash
# Security scanning
excel-pq-extractor security scan myfile.xlsx

# Compare files
excel-pq-extractor compare old.xlsx new.xlsx

# Generate custom reports
excel-pq-extractor report generate analysis.json --format pdf

# Validate files
excel-pq-extractor validate myfile.xlsx
```

### Learning More

- Read the [User Manual](user-manual.md) for detailed feature descriptions
- Review the [CLI Reference](cli-reference.md) for all command options
- Check the [Troubleshooting Guide](troubleshooting.md) for common issues
- Explore the [FAQ](faq.md) for frequently asked questions

### Getting Help

```bash
# Get help for specific commands
excel-pq-extractor analyze --help
excel-pq-extractor batch --help
excel-pq-extractor security --help

# Check version
excel-pq-extractor --version

# Enable verbose output
excel-pq-extractor analyze myfile.xlsx --verbose
```

## Conclusion

You've successfully installed Excel Power Query Extractor and performed your first analysis. The tool is now ready for more advanced usage, including batch processing, security scanning, and custom reporting.

For more detailed information about specific features, please refer to the other documentation sections:

- [User Manual](user-manual.md)
- [CLI Reference](cli-reference.md)
- [Report Guide](report-generator-guide.md)
- [Troubleshooting Guide](troubleshooting.md)