# User Manual

This comprehensive user manual provides detailed information about all features and functionality of Excel Power Query Extractor. It covers installation, configuration, analysis features, reporting capabilities, and advanced usage scenarios.

## Table of Contents

1. [Overview](#overview)
2. [Installation and Setup](#installation-and-setup)
3. [Interfaces](#interfaces)
4. [Core Features](#core-features)
5. [Analysis Capabilities](#analysis-capabilities)
6. [Security Features](#security-features)
7. [Reporting](#reporting)
8. [Configuration](#configuration)
9. [Advanced Features](#advanced-features)
10. [Performance Optimization](#performance-optimization)
11. [Troubleshooting](#troubleshooting)
12. [Best Practices](#best-practices)

## Overview

Excel Power Query Extractor is a comprehensive tool designed to analyze Excel files and extract, organize, and document all Power Query connections and their associated M code. The tool provides advanced features including security scanning, dependency analysis, and multi-format reporting.

### Key Features

- **Multi-Format Support**: Analyze .xlsx, .xlsm, and .xlsb Excel files
- **Power Query Extraction**: Extract all Power Query connections and M code
- **Dependency Analysis**: Build dependency graphs with cycle detection
- **Security Scanning**: Detect embedded credentials and security vulnerabilities
- **Multiple Interfaces**: CLI, GUI, and REST API interfaces
- **Multi-Format Reports**: Generate reports in JSON, HTML, Excel, and CSV formats
- **Cross-Platform**: Supports Windows, macOS, and Linux
- **Performance Optimized**: Handle large files efficiently with memory management

### System Requirements

- **Operating System**: Windows 10/11, macOS 10.15+, Linux (Ubuntu 20.04+)
- **Python**: 3.9 or higher
- **Memory**: 4GB RAM minimum (8GB recommended)
- **Disk Space**: 2GB free space minimum

## Installation and Setup

### Prerequisites

Before installing, ensure you have:
- Python 3.9 or higher installed
- pip package manager available
- Sufficient disk space and memory

### Installation Methods

#### Using pip (Recommended)

```bash
# Install from PyPI
pip install excel-pq-extractor

# Install with optional features
pip install excel-pq-extractor[gui,api,visualization]
```

#### Using Poetry (Development)

```bash
# Clone repository
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install dependencies
poetry install --extras "all"
```

### Verification

Verify installation:

```bash
# Check version
excel-pq-extractor --version

# Get help
excel-pq-extractor --help
```

## Interfaces

### Command Line Interface (CLI)

The CLI provides comprehensive access to all features:

```bash
# Basic analysis
excel-pq-extractor analyze myfile.xlsx

# Batch processing
excel-pq-extractor batch /path/to/files/

# Security scanning
excel-pq-extractor security scan myfile.xlsx

# Report generation
excel-pq-extractor report generate analysis.json
```

### Graphical User Interface (GUI)

Launch the GUI interface:

```bash
# Install GUI dependencies
pip install excel-pq-extractor[gui]

# Launch GUI
excel-pq-extractor --interface gui
```

The GUI provides:
- File browser and selection
- Visual progress indicators
- Interactive results viewing
- Report preview and export
- Configuration management

### REST API Interface

Start the API server:

```bash
# Install API dependencies
pip install excel-pq-extractor[api]

# Start API server
excel-pq-extractor --interface api

# Access API documentation
# Open http://localhost:8000/docs in your browser
```

API endpoints include:
- `/analyze` - File analysis
- `/health` - Health check
- `/config` - Configuration management
- `/formats` - Supported formats

## Core Features

### File Analysis

Analyze individual Excel files:

```bash
# Basic analysis
excel-pq-extractor analyze myfile.xlsx

# Analysis with specific options
excel-pq-extractor analyze myfile.xlsx \
  --format html \
  --format json \
  --output ./results/

# Analysis without security scanning
excel-pq-extractor analyze myfile.xlsx --no-security

# Analysis without dependency analysis
excel-pq-extractor analyze myfile.xlsx --no-dependencies
```

### Batch Processing

Process multiple files:

```bash
# Process all Excel files in directory
excel-pq-extractor batch ./excel-files/

# Process recursively
excel-pq-extractor batch ./files/ --recursive

# Process with specific pattern
excel-pq-extractor batch ./files/ --pattern "*.xlsm"

# Process with parallel execution
excel-pq-extractor batch ./files/ --parallel 5

# Limit number of files
excel-pq-extractor batch ./files/ --max-files 100
```

### File Comparison

Compare Power Query connections between files:

```bash
# Compare two files
excel-pq-extractor compare old.xlsx new.xlsx

# Detailed comparison
excel-pq-extractor compare old.xlsx new.xlsx --detailed

# Generate comparison report
excel-pq-extractor compare old.xlsx new.xlsx \
  --output comparison.html \
  --format html
```

### File Validation

Validate files before analysis:

```bash
# Basic validation
excel-pq-extractor validate myfile.xlsx

# Security validation
excel-pq-extractor validate myfile.xlsx --check-security

# Performance validation
excel-pq-extractor validate myfile.xlsx --check-performance

# Attempt to fix issues
excel-pq-extractor validate myfile.xlsx --fix-issues
```

### File Information

Display file information:

```bash
# Basic file info
excel-pq-extractor info myfile.xlsx

# Detailed information
excel-pq-extractor info myfile.xlsx --detailed

# Show only connections
excel-pq-extractor info myfile.xlsx --connections-only
```

## Analysis Capabilities

### Power Query Extraction

The tool extracts comprehensive information about Power Query connections:

- Connection names and IDs
- M language code
- Connection types (table, function, parameter)
- Source information
- Refresh status and timestamps
- Description and metadata

### Dependency Analysis

Analyze relationships between queries:

```bash
# Dependency analysis is enabled by default
excel-pq-extractor analyze myfile.xlsx

# Generate dependency graphs
excel-pq-extractor analyze myfile.xlsx --format html
```

Dependency analysis provides:
- Query reference relationships
- Circular dependency detection
- Dependency depth levels
- Root and leaf query identification
- Visual dependency graphs

### Performance Analysis

Analyze query performance characteristics:

```bash
# Enable performance analysis
excel-pq-extractor analyze myfile.xlsx \
  --include-performance-analysis
```

Performance analysis includes:
- Query complexity metrics
- Resource usage estimation
- Optimization recommendations
- Bottleneck identification

### Quality Assessment

Assess code quality and best practices:

```bash
# Quality analysis is included by default
excel-pq-extractor analyze myfile.xlsx
```

Quality assessment covers:
- Code complexity scores
- Best practices compliance
- Maintainability metrics
- Documentation completeness

## Security Features

### Credential Detection

Detect embedded credentials in M code:

```bash
# Security scanning is enabled by default
excel-pq-extractor analyze myfile.xlsx

# Focused credential scanning
excel-pq-extractor security scan myfile.xlsx \
  --scan-type credentials
```

Credential detection identifies:
- API keys and secrets
- Database connection strings
- Hardcoded passwords
- File paths and network locations

### Vulnerability Assessment

Assess security vulnerabilities:

```bash
# Comprehensive security scan
excel-pq-extractor security scan myfile.xlsx

# Focused vulnerability scanning
excel-pq-extractor security scan myfile.xlsx \
  --scan-type vulnerabilities
```

Vulnerability assessment includes:
- Insecure data sources
- Weak authentication methods
- Exposed internal logic
- Misconfigured connections

### Compliance Checking

Check compliance with security standards:

```bash
# Compliance scanning
excel-pq-extractor security scan myfile.xlsx \
  --scan-type compliance

# Include compliance in regular analysis
excel-pq-extractor analyze myfile.xlsx
```

Compliance checking covers:
- Data privacy regulations (GDPR, CCPA)
- Industry-specific requirements (SOX, HIPAA)
- Internal security policies
- Best practices guidelines

### Privacy Analysis

Analyze data privacy considerations:

```bash
# Privacy scanning
excel-pq-extractor security scan myfile.xlsx \
  --scan-type privacy
```

Privacy analysis identifies:
- Personal data handling
- Data transfer patterns
- Privacy policy compliance
- Risk assessment

## Reporting

### Report Formats

Generate reports in multiple formats:

```bash
# Generate JSON report (default)
excel-pq-extractor analyze myfile.xlsx

# Generate HTML report
excel-pq-extractor analyze myfile.xlsx --format html

# Generate Excel report
excel-pq-extractor analyze myfile.xlsx --format excel

# Generate multiple formats
excel-pq-extractor analyze myfile.xlsx \
  --format json \
  --format html \
  --format excel \
  --format csv
```

### Report Customization

Customize report appearance and content:

```bash
# Use custom template
excel-pq-extractor report generate analysis.json \
  --template executive \
  --output custom-report.html

# Interactive customization
excel-pq-extractor report generate analysis.json \
  --customize
```

### Report Management

Manage report templates and formats:

```bash
# List available templates
excel-pq-extractor report list

# List specific format templates
excel-pq-extractor report list --format html
```

## Configuration

### Configuration Files

The tool uses hierarchical YAML configuration:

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

### Environment Variables

Configure using environment variables:

```bash
# Set processing timeout
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Enable security scanning
export EXCEL_PQ_SECURITY_SCAN_ENABLED=true

# Set maximum file size
export EXCEL_PQ_PROCESSING_MAX_FILE_SIZE_MB=100
```

### Configuration Management

Manage configuration through CLI:

```bash
# Show current configuration
excel-pq-extractor config show

# Show specific section
excel-pq-extractor config show processing

# Show all configuration
excel-pq-extractor config show --all

# Set configuration value
excel-pq-extractor config set processing.timeout_seconds 3600

# Validate configuration
excel-pq-extractor config validate
```

## Advanced Features

### Directory Watching

Watch directories for file changes:

```bash
# Watch directory
excel-pq-extractor watch ./excel-files/

# Auto-analyze new files
excel-pq-extractor watch ./files/ --auto-analyze

# Show desktop notifications
excel-pq-extractor watch ./files/ --notify

# Custom check interval
excel-pq-extractor watch ./files/ --interval 30
```

### Performance Benchmarking

Benchmark file processing performance:

```bash
# Benchmark file
excel-pq-extractor benchmark myfile.xlsx

# Multiple iterations
excel-pq-extractor benchmark myfile.xlsx --iterations 10

# Detailed profiling
excel-pq-extractor benchmark myfile.xlsx --profile
```

### Shell Completion

Generate shell completion scripts:

```bash
# Generate bash completion
excel-pq-extractor completion bash

# Generate and install zsh completion
excel-pq-extractor completion zsh --install

# Generate fish completion
excel-pq-extractor completion fish
```

## Performance Optimization

### Memory Management

Optimize memory usage:

```bash
# Adjust memory limits
excel-pq-extractor analyze myfile.xlsx \
  --config processing.max_memory_mb=1024

# Enable streaming for large files
excel-pq-extractor analyze large-file.xlsx \
  --config processing.enable_streaming=true
```

### Concurrency Control

Control parallel processing:

```bash
# Limit concurrent files
excel-pq-extractor batch ./files/ --parallel 3

# Adjust processing options
excel-pq-extractor analyze myfile.xlsx \
  --config processing.concurrent_files=2
```

### Caching

Configure caching for better performance:

```yaml
# config/caching.yaml
caching:
  enabled: true
  cache_dir: ".cache"
  max_size_mb: 500
  ttl_hours: 24
```

## Troubleshooting

### Common Issues

#### File Processing Errors

```bash
# Check file permissions
ls -la myfile.xlsx

# Verify file format
file --mime-type myfile.xlsx

# Use verbose output
excel-pq-extractor analyze myfile.xlsx --verbose
```

#### Memory Issues

```bash
# Reduce memory usage
excel-pq-extractor analyze myfile.xlsx \
  --config processing.max_memory_mb=1024

# Process smaller files
excel-pq-extractor analyze myfile.xlsx \
  --config processing.max_file_size_mb=25
```

#### Security Scanning Issues

```bash
# Disable security scanning for faster processing
excel-pq-extractor analyze myfile.xlsx --no-security

# Validate security configuration
excel-pq-extractor security validate-config
```

### Log Analysis

Analyze application logs:

```bash
# Check application logs
tail -f /var/log/excel-pq-extractor/app.log

# Enable debug logging
excel-pq-extractor analyze myfile.xlsx --log-level DEBUG

# Save logs to file
excel-pq-extractor analyze myfile.xlsx --log-file debug.log
```

## Best Practices

### File Processing

1. **Start with small files** to understand tool behavior
2. **Review security findings** carefully to distinguish true issues
3. **Use appropriate output formats** for your intended use case
4. **Monitor system resources** during processing
5. **Keep the tool updated** for latest features and security patterns

### Security Analysis

1. **Review all security findings** with appropriate stakeholders
2. **Prioritize critical and high-severity issues** for immediate remediation
3. **Customize security patterns** for your organization's specific requirements
4. **Integrate with existing security workflows** and ticketing systems
5. **Regularly update** to get the latest security patterns

### Performance Optimization

1. **Process files in batches** rather than individually for better efficiency
2. **Adjust concurrency settings** based on your system capabilities
3. **Use SSD storage** for temporary files and output
4. **Monitor memory usage** and adjust limits as needed
5. **Implement error handling** in automated workflows

### Reporting

1. **Use HTML reports** for interactive analysis and visualization
2. **Generate JSON reports** for programmatic processing
3. **Create Excel reports** for sharing with non-technical stakeholders
4. **Customize templates** to match your organization's branding
5. **Automate report generation** in your workflows

## Conclusion

This user manual provides comprehensive information about Excel Power Query Extractor features and capabilities. By following the guidelines and best practices outlined in this document, you can effectively use the tool to analyze Excel files, identify security issues, and generate detailed reports.

For more detailed information about specific topics, please refer to the other documentation sections:

- [Getting Started Guide](getting-started.md)
- [CLI Reference](cli-reference.md)
- [Report Guide](report-generator-guide.md)
- [Troubleshooting Guide](troubleshooting.md)
- [FAQ](faq.md)