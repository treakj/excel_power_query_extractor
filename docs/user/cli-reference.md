# CLI Reference

This comprehensive reference guide documents all command-line interface (CLI) commands, options, and usage patterns for Excel Power Query Extractor. It provides detailed information about each command and its parameters.

## Table of Contents

1. [Overview](#overview)
2. [Global Options](#global-options)
3. [Main Commands](#main-commands)
4. [Analysis Commands](#analysis-commands)
5. [Security Commands](#security-commands)
6. [Report Commands](#report-commands)
7. [Configuration Commands](#configuration-commands)
8. [Advanced Commands](#advanced-commands)
9. [Examples](#examples)
10. [Environment Variables](#environment-variables)

## Overview

The Excel Power Query Extractor CLI provides a comprehensive set of commands for analyzing Excel files, managing security scans, generating reports, and configuring the application. All commands follow a consistent structure:

```bash
excel-pq-extractor [GLOBAL_OPTIONS] COMMAND [COMMAND_OPTIONS] [ARGUMENTS]
```

### Getting Help

```bash
# Show general help
excel-pq-extractor --help

# Show help for specific command
excel-pq-extractor COMMAND --help

# Show version information
excel-pq-extractor --version
```

## Global Options

These options apply to all commands:

| Option | Description | Default |
|--------|-------------|---------|
| `--config`, `-c` PATH | Configuration file path | None |
| `--verbose`, `-v` | Enable verbose output | False |
| `--quiet`, `-q` | Suppress output except errors | False |
| `--json` | Output results in JSON format | False |
| `--version` | Show version and exit | False |
| `--help` | Show help message and exit | False |

### Examples

```bash
# Use custom configuration file
excel-pq-extractor --config ./my-config.yaml analyze myfile.xlsx

# Enable verbose output
excel-pq-extractor --verbose analyze myfile.xlsx

# Suppress normal output
excel-pq-extractor --quiet analyze myfile.xlsx

# Get JSON output
excel-pq-extractor --json analyze myfile.xlsx
```

## Main Commands

### analyze

Analyze a single Excel file for Power Query connections.

```bash
excel-pq-extractor analyze [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file to analyze | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output`, `-o` PATH | Output directory for reports | Current directory |
| `--format`, `-f` FORMAT | Output format(s) (json, html, excel, csv, pdf, markdown) | json |
| `--no-security` | Skip security scanning | False |
| `--no-dependencies` | Skip dependency analysis | False |
| `--timeout` SECONDS | Processing timeout in seconds | 1800 |
| `--save-analysis` PATH | Save analysis data to file | None |

#### Examples

```bash
# Basic analysis
excel-pq-extractor analyze myfile.xlsx

# Analysis with multiple output formats
excel-pq-extractor analyze myfile.xlsx --format html --format json

# Analysis with custom output directory
excel-pq-extractor analyze myfile.xlsx --output ./reports/

# Analysis without security scanning
excel-pq-extractor analyze myfile.xlsx --no-security

# Analysis with custom timeout
excel-pq-extractor analyze myfile.xlsx --timeout 3600

# Save analysis data for later use
excel-pq-extractor analyze myfile.xlsx --save-analysis analysis.json
```

### batch

Analyze multiple Excel files in a directory.

```bash
excel-pq-extractor batch [OPTIONS] DIRECTORY
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `DIRECTORY` | Directory containing Excel files | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output`, `-o` PATH | Output directory for reports | Current directory |
| `--format`, `-f` FORMAT | Output format(s) (json, html, excel, csv, pdf, markdown) | json |
| `--pattern`, `-p` PATTERN | File pattern to match | *.xlsx |
| `--recursive`, `-r` | Search recursively | False |
| `--no-security` | Skip security scanning | False |
| `--no-dependencies` | Skip dependency analysis | False |
| `--max-files` COUNT | Maximum number of files to process | None |
| `--parallel` COUNT | Number of files to process in parallel | 5 |
| `--timeout` SECONDS | Processing timeout per file in seconds | 1800 |

#### Examples

```bash
# Process all Excel files in directory
excel-pq-extractor batch ./excel-files/

# Process recursively with specific pattern
excel-pq-extractor batch ./files/ --recursive --pattern "*.xlsm"

# Process with parallel execution
excel-pq-extractor batch ./files/ --parallel 10

# Limit number of files processed
excel-pq-extractor batch ./files/ --max-files 50

# Process without security scanning
excel-pq-extractor batch ./files/ --no-security

# Custom output directory and formats
excel-pq-extractor batch ./files/ --output ./reports/ --format html --format excel
```

### compare

Compare Power Query connections between two Excel files.

```bash
excel-pq-extractor compare [OPTIONS] FILE1 FILE2
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE1` | First Excel file to compare | Yes |
| `FILE2` | Second Excel file to compare | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output`, `-o` PATH | Output file for comparison report | None |
| `--format`, `-f` FORMAT | Output format (json, html, markdown) | html |
| `--detailed` | Include detailed comparison information | False |

#### Examples

```bash
# Basic comparison
excel-pq-extractor compare old.xlsx new.xlsx

# Detailed comparison
excel-pq-extractor compare old.xlsx new.xlsx --detailed

# Comparison with custom output
excel-pq-extractor compare old.xlsx new.xlsx --output comparison.html --format html

# JSON format comparison
excel-pq-extractor compare old.xlsx new.xlsx --format json
```

### validate

Validate Excel file before analysis.

```bash
excel-pq-extractor validate [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file to validate | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--check-security` | Include security validation | False |
| `--check-performance` | Include performance validation | False |
| `--fix-issues` | Attempt to fix validation issues | False |

#### Examples

```bash
# Basic validation
excel-pq-extractor validate myfile.xlsx

# Security validation
excel-pq-extractor validate myfile.xlsx --check-security

# Performance validation
excel-pq-extractor validate myfile.xlsx --check-performance

# Attempt to fix issues
excel-pq-extractor validate myfile.xlsx --fix-issues

# Comprehensive validation
excel-pq-extractor validate myfile.xlsx --check-security --check-performance
```

### info

Display information about an Excel file.

```bash
excel-pq-extractor info [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--detailed` | Show detailed file information | False |
| `--connections-only` | Show only Power Query connections | False |

#### Examples

```bash
# Basic file information
excel-pq-extractor info myfile.xlsx

# Detailed information
excel-pq-extractor info myfile.xlsx --detailed

# Show only connections
excel-pq-extractor info myfile.xlsx --connections-only
```

## Analysis Commands

### watch

Watch directory for Excel file changes.

```bash
excel-pq-extractor watch [OPTIONS] DIRECTORY
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `DIRECTORY` | Directory to watch | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--auto-analyze` | Automatically analyze new/changed files | False |
| `--notify` | Show desktop notifications | False |
| `--interval` SECONDS | Check interval in seconds | 5 |

#### Examples

```bash
# Watch directory
excel-pq-extractor watch ./excel-files/

# Auto-analyze new files
excel-pq-extractor watch ./files/ --auto-analyze

# Show notifications
excel-pq-extractor watch ./files/ --notify

# Custom check interval
excel-pq-extractor watch ./files/ --interval 10
```

### benchmark

Benchmark file processing performance.

```bash
excel-pq-extractor benchmark [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file to benchmark | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--iterations` COUNT | Number of benchmark iterations | 5 |
| `--profile` | Enable detailed profiling | False |

#### Examples

```bash
# Basic benchmark
excel-pq-extractor benchmark myfile.xlsx

# Multiple iterations
excel-pq-extractor benchmark myfile.xlsx --iterations 10

# Detailed profiling
excel-pq-extractor benchmark myfile.xlsx --profile
```

## Security Commands

### security scan

Perform comprehensive security scan on Excel file.

```bash
excel-pq-extractor security scan [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file to scan | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output`, `-o` PATH | Output directory for security reports | Current directory |
| `--format`, `-f` FORMAT | Output format(s) (json, html, csv, markdown) | json |
| `--severity`, `-s` LEVEL | Minimum severity level to report (LOW, MEDIUM, HIGH, CRITICAL) | MEDIUM |
| `--include-credentials` | Include credential detection scan | False |
| `--include-vulnerabilities` | Include vulnerability detection scan | False |
| `--include-compliance` | Include compliance checking | False |
| `--include-privacy` | Include data privacy analysis | False |
| `--include-anomalies` | Include anomaly detection | False |
| `--config-file` PATH | Security configuration file path | None |

#### Examples

```bash
# Basic security scan
excel-pq-extractor security scan myfile.xlsx

# Scan with specific severity level
excel-pq-extractor security scan myfile.xlsx --severity HIGH

# Include all scan types
excel-pq-extractor security scan myfile.xlsx \
  --include-credentials \
  --include-vulnerabilities \
  --include-compliance \
  --include-privacy \
  --include-anomalies

# Custom output formats
excel-pq-extractor security scan myfile.xlsx --format html --format json

# Custom security configuration
excel-pq-extractor security scan myfile.xlsx --config-file ./custom-security.yaml
```

### security batch-scan

Perform batch security scanning on multiple Excel files.

```bash
excel-pq-extractor security batch-scan [OPTIONS] DIRECTORY
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `DIRECTORY` | Directory containing Excel files | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output`, `-o` PATH | Output directory for security reports | Current directory |
| `--format`, `-f` FORMAT | Output format(s) (json, html, csv, markdown) | json |
| `--pattern`, `-p` PATTERN | File pattern to match | *.xlsx |
| `--recursive`, `-r` | Search recursively | False |
| `--severity`, `-s` LEVEL | Minimum severity level to report (LOW, MEDIUM, HIGH, CRITICAL) | MEDIUM |
| `--max-files` COUNT | Maximum number of files to scan | None |
| `--parallel` COUNT | Number of files to scan in parallel | 5 |
| `--summary-only` | Generate only summary report | False |

#### Examples

```bash
# Basic batch scan
excel-pq-extractor security batch-scan ./excel-files/

# Recursive scan with specific pattern
excel-pq-extractor security batch-scan ./files/ --recursive --pattern "*.xlsm"

# Scan with parallel execution
excel-pq-extractor security batch-scan ./files/ --parallel 10

# High severity only
excel-pq-extractor security batch-scan ./files/ --severity HIGH

# Summary report only
excel-pq-extractor security batch-scan ./files/ --summary-only
```

### security focused-scan

Perform focused security scan on specific area.

```bash
excel-pq-extractor security focused-scan [OPTIONS] FILE_PATH
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `FILE_PATH` | Path to Excel file to scan | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--scan-type`, `-t` TYPE | Type of security scan to perform (credentials, vulnerabilities, compliance, privacy, anomalies) | None (required) |
| `--output`, `-o` PATH | Output file for scan results | None |
| `--detailed` | Include detailed scan information | False |

#### Examples

```bash
# Credential detection scan
excel-pq-extractor security focused-scan myfile.xlsx --scan-type credentials

# Vulnerability detection with detailed output
excel-pq-extractor security focused-scan myfile.xlsx --scan-type vulnerabilities --detailed

# Compliance checking with custom output
excel-pq-extractor security focused-scan myfile.xlsx --scan-type compliance --output compliance.json
```

### security report

Generate security reports from scan results.

```bash
excel-pq-extractor security report [OPTIONS] ANALYSIS_FILE
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `ANALYSIS_FILE` | Path to security analysis file | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--format`, `-f` FORMAT | Output format(s) (json, html, csv, markdown, pdf) | html |
| `--template`, `-t` NAME | Report template to use | None |
| `--output`, `-o` PATH | Output directory or file | Current directory |
| `--include-recommendations` | Include security recommendations | False |
| `--executive-summary` | Generate executive summary | False |

#### Examples

```bash
# Basic security report
excel-pq-extractor security report security_scan.json

# PDF and HTML reports
excel-pq-extractor security report security_scan.json --format pdf --format html

# Include recommendations
excel-pq-extractor security report security_scan.json --include-recommendations

# Executive summary
excel-pq-extractor security report security_scan.json --executive-summary
```

### security validate-config

Validate security configuration and patterns.

```bash
excel-pq-extractor security validate-config [OPTIONS]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--config-file` PATH | Security configuration file to validate | None |
| `--patterns-only` | Validate only security patterns | False |

#### Examples

```bash
# Validate default security configuration
excel-pq-extractor security validate-config

# Validate custom configuration
excel-pq-extractor security validate-config --config-file ./custom-security.yaml

# Validate only patterns
excel-pq-extractor security validate-config --patterns-only
```

### security list-patterns

List available security patterns.

```bash
excel-pq-extractor security list-patterns [OPTIONS]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--category`, `-c` CATEGORY | Filter patterns by category (credentials, vulnerabilities, compliance) | None |
| `--severity`, `-s` LEVEL | Filter patterns by severity (LOW, MEDIUM, HIGH, CRITICAL) | None |

#### Examples

```bash
# List all patterns
excel-pq-extractor security list-patterns

# Filter by category
excel-pq-extractor security list-patterns --category credentials

# Filter by severity
excel-pq-extractor security list-patterns --severity HIGH

# Filter by both category and severity
excel-pq-extractor security list-patterns --category vulnerabilities --severity MEDIUM
```

## Report Commands

### report generate

Generate reports from analysis data.

```bash
excel-pq-extractor report generate [OPTIONS] ANALYSIS_FILE
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `ANALYSIS_FILE` | Path to analysis data file | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--format`, `-f` FORMAT | Output format(s) (json, html, excel, csv, pdf, markdown) | html |
| `--template`, `-t` NAME | Template name to use | None |
| `--output`, `-o` PATH | Output directory or file | Current directory |
| `--customize` | Interactive customization before generation | False |

#### Examples

```bash
# Generate HTML report
excel-pq-extractor report generate analysis.json

# Generate multiple formats
excel-pq-extractor report generate analysis.json --format pdf --format excel

# Use custom template
excel-pq-extractor report generate analysis.json --template executive

# Interactive customization
excel-pq-extractor report generate analysis.json --customize
```

### report list

List available report templates and formats.

```bash
excel-pq-extractor report list [OPTIONS]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--format`, `-f` FORMAT | Filter by format (json, html, excel, csv, pdf, markdown) | None |

#### Examples

```bash
# List all templates
excel-pq-extractor report list

# List HTML templates
excel-pq-extractor report list --format html

# List Excel templates
excel-pq-extractor report list --format excel
```

## Configuration Commands

### config show

Display current configuration.

```bash
excel-pq-extractor config show [OPTIONS] [SECTION]
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `SECTION` | Configuration section to display | No |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--all` | Show complete configuration | False |

#### Examples

```bash
# Show current configuration
excel-pq-extractor config show

# Show specific section
excel-pq-extractor config show processing

# Show complete configuration
excel-pq-extractor config show --all
```

### config set

Set configuration value.

```bash
excel-pq-extractor config set [OPTIONS] KEY VALUE
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `KEY` | Configuration key | Yes |
| `VALUE` | Configuration value | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--type` TYPE | Value type (string, int, float, bool) | Auto-detected |

#### Examples

```bash
# Set string value
excel-pq-extractor config set reporting.default_format html

# Set integer value
excel-pq-extractor config set processing.timeout_seconds 3600 --type int

# Set boolean value
excel-pq-extractor config set security.scan_enabled true --type bool

# Set float value
excel-pq-extractor config set security.risk_thresholds.medium 0.7 --type float
```

### config validate

Validate current configuration.

```bash
excel-pq-extractor config validate [OPTIONS]
```

#### Examples

```bash
# Validate configuration
excel-pq-extractor config validate
```

## Advanced Commands

### completion

Generate shell completion scripts.

```bash
excel-pq-extractor completion [OPTIONS] SHELL
```

#### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `SHELL` | Shell type (bash, zsh, fish) | Yes |

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--install` | Install completion script | False |

#### Examples

```bash
# Generate bash completion
excel-pq-extractor completion bash

# Generate and install zsh completion
excel-pq-extractor completion zsh --install

# Generate fish completion
excel-pq-extractor completion fish
```

## Examples

### Basic Usage

```bash
# Analyze a single file
excel-pq-extractor analyze sales.xlsx

# Process multiple files
excel-pq-extractor batch ./reports/ --recursive

# Security scan
excel-pq-extractor security scan sensitive.xlsx --severity HIGH

# Generate report
excel-pq-extractor report generate analysis.json --format html --output report.html
```

### Advanced Usage

```bash
# Complex batch processing
excel-pq-extractor batch ./data/ \
  --recursive \
  --pattern "*.xlsm" \
  --parallel 10 \
  --format json \
  --format html \
  --output ./results/ \
  --no-security

# Comprehensive security analysis
excel-pq-extractor security scan file.xlsx \
  --include-credentials \
  --include-vulnerabilities \
  --include-compliance \
  --format html \
  --format json \
  --output ./security-reports/

# Custom configuration
excel-pq-extractor analyze large-file.xlsx \
  --config ./high-memory-config.yaml \
  --timeout 7200 \
  --format excel \
  --output ./large-file-analysis/
```

### Automation Scripts

```bash
#!/bin/bash
# daily-analysis.sh

# Process daily files
excel-pq-extractor batch ./daily-reports/ \
  --pattern "report_$(date +%Y%m%d)*.xlsx" \
  --format json \
  --format html \
  --output "./daily-results/$(date +%Y%m%d)/"

# Security scan results
excel-pq-extractor security batch-scan "./daily-results/$(date +%Y%m%d)/" \
  --severity MEDIUM \
  --format html \
  --output "./daily-security/$(date +%Y%m%d)/"

# Generate summary report
excel-pq-extractor report generate "./daily-results/$(date +%Y%m%d)/summary.json" \
  --template executive \
  --format pdf \
  --output "./daily-summaries/$(date +%Y%m%d)_summary.pdf"
```

## Environment Variables

The CLI can be configured using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `EXCEL_PQ_CONFIG` | Configuration file path | None |
| `EXCEL_PQ_VERBOSE` | Enable verbose output | False |
| `EXCEL_PQ_QUIET` | Suppress output | False |
| `EXCEL_PQ_JSON` | Output in JSON format | False |
| `EXCEL_PQ_ENV` | Environment name | development |

### Configuration Environment Variables

| Variable Prefix | Description |
|-----------------|-------------|
| `EXCEL_PQ_PROCESSING_` | Processing configuration |
| `EXCEL_PQ_SECURITY_` | Security configuration |
| `EXCEL_PQ_REPORTING_` | Reporting configuration |
| `EXCEL_PQ_LOGGING_` | Logging configuration |

### Examples

```bash
# Set processing timeout
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Enable security scanning
export EXCEL_PQ_SECURITY_SCAN_ENABLED=true

# Set output directory
export EXCEL_PQ_REPORTING_OUTPUT_DIR="./my-reports"

# Enable verbose mode
export EXCEL_PQ_VERBOSE=true
```

## Conclusion

This CLI reference provides comprehensive documentation for all Excel Power Query Extractor commands and options. By using these commands effectively, you can fully leverage the tool's capabilities for analyzing Excel files, performing security scans, and generating detailed reports.

For more information about specific features, see the related documentation:
- [Getting Started Guide](getting-started.md)
- [User Manual](user-manual.md)
- [Report Guide](report-generator-guide.md)