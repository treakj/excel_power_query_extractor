# Frequently Asked Questions (FAQ)

This FAQ document addresses common questions about Excel Power Query Extractor, covering installation, usage, features, troubleshooting, and best practices.

## Table of Contents

1. [General Questions](#general-questions)
2. [Installation and Setup](#installation-and-setup)
3. [Usage and Features](#usage-and-features)
4. [File Processing](#file-processing)
5. [Security Analysis](#security-analysis)
6. [Reporting](#reporting)
7. [Performance](#performance)
8. [Integration](#integration)
9. [Licensing](#licensing)
10. [Support](#support)

## General Questions

### What is Excel Power Query Extractor?

Excel Power Query Extractor is a comprehensive tool designed to analyze Excel files and extract, organize, and document all Power Query connections and their associated M code. It provides advanced features including security scanning, dependency analysis, and multi-format reporting.

### What file formats does it support?

The tool supports the following Excel file formats:
- **.xlsx**: Excel Workbook (Office Open XML)
- **.xlsm**: Excel Macro-Enabled Workbook
- **.xlsb**: Excel Binary Workbook

### What operating systems are supported?

Excel Power Query Extractor is cross-platform and supports:
- **Windows**: Windows 10, 11
- **macOS**: macOS 10.15 (Catalina) and later
- **Linux**: Ubuntu 20.04+, CentOS 8+, Debian 11+

### Is there a graphical user interface?

Yes, the tool provides multiple interfaces:
- **Command Line Interface (CLI)**: Full-featured terminal interface
- **Graphical User Interface (GUI)**: Desktop application (install with `[gui]` extra)
- **Web API**: RESTful API interface (install with `[api]` extra)

### What programming language is it written in?

Excel Power Query Extractor is written in Python 3.9+ and uses various Python libraries for Excel processing, data analysis, and web services.

## Installation and Setup

### How do I install Excel Power Query Extractor?

The recommended installation method is using pip:

```bash
# Basic installation
pip install excel-pq-extractor

# Installation with all optional features
pip install excel-pq-extractor[all]

# Development installation
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor
pip install -e .
```

### What are the system requirements?

Minimum requirements:
- Python 3.9 or higher
- 4 GB RAM
- 2 GB free disk space

Recommended requirements:
- Python 3.11 or higher
- 8 GB RAM or more
- 5 GB free disk space (SSD recommended)

### Do I need Microsoft Excel installed?

No, Microsoft Excel is not required. The tool uses Python libraries to read Excel files directly. However, for some advanced features on Windows, having Excel installed may provide additional capabilities.

### How do I verify the installation?

```bash
# Check version
excel-pq-extractor --version

# Get help
excel-pq-extractor --help

# Run basic test
excel-pq-extractor --help analyze
```

### Can I install it in a virtual environment?

Yes, it's recommended to use virtual environments:

```bash
# Create virtual environment
python -m venv excel_pq_env

# Activate virtual environment
source excel_pq_env/bin/activate  # Linux/macOS
# Or on Windows:
# excel_pq_env\Scripts\activate

# Install in virtual environment
pip install excel-pq-extractor
```

## Usage and Features

### How do I analyze a single Excel file?

```bash
# Basic analysis
excel-pq-extractor analyze myfile.xlsx

# Analysis with HTML report
excel-pq-extractor analyze myfile.xlsx --format html

# Analysis without security scanning (faster)
excel-pq-extractor analyze myfile.xlsx --no-security
```

### How do I process multiple files?

```bash
# Process all Excel files in directory
excel-pq-extractor batch /path/to/files/

# Process recursively
excel-pq-extractor batch /path/to/files/ --recursive

# Process with parallel execution
excel-pq-extractor batch /path/to/files/ --parallel 5
```

### What information does the tool extract?

The tool extracts comprehensive information including:
- Power Query connection names and IDs
- M language code for each query
- Connection types and source information
- Refresh status and timestamps
- Dependency relationships between queries
- Security vulnerabilities and risks
- Performance characteristics

### Can I compare two Excel files?

Yes, you can compare Power Query connections between files:

```bash
# Compare two files
excel-pq-extractor compare old.xlsx new.xlsx

# Detailed comparison
excel-pq-extractor compare old.xlsx new.xlsx --detailed

# Generate comparison report
excel-pq-extractor compare old.xlsx new.xlsx --format html --output comparison.html
```

## File Processing

### What is the maximum file size I can process?

By default, the tool can process files up to 50 MB. This limit can be configured:

```bash
# Increase maximum file size
excel-pq-extractor analyze large-file.xlsx \
  --config processing.max_file_size_mb=100
```

For very large files, consider:
- Enabling streaming processing
- Increasing memory limits
- Processing during off-peak hours

### How does the tool handle password-protected files?

The tool does not support password-protected Excel files. You need to remove password protection before processing:

1. Open the file in Excel
2. Save as unprotected format
3. Process the unprotected file

### Can I process files with macros?

Yes, the tool can process .xlsm files containing macros. However:
- Macros themselves are not executed
- Macro-related Power Query connections are analyzed
- Security scanning will flag macro-related risks

### What happens if a file is corrupted?

If a file is corrupted:
- The tool will attempt to process as much as possible
- Errors will be logged with details
- Partial results may be generated
- The process will continue with other files in batch mode

## Security Analysis

### What types of security issues does it detect?

The security scanner detects:
- **Hardcoded credentials**: Passwords, API keys, tokens
- **Sensitive data exposure**: Personal information, financial data
- **Insecure data sources**: Unencrypted connections, risky protocols
- **Vulnerable patterns**: Outdated functions, insecure practices
- **Compliance violations**: GDPR, SOX, HIPAA related issues

### How accurate are the security findings?

Security scanning accuracy depends on:
- Pattern quality and coverage
- Context of the M code
- False positive/negative rates

Best practices:
- Review all findings carefully
- Customize patterns for your environment
- Validate critical findings manually

### Can I customize security patterns?

Yes, you can create custom security patterns:

```yaml
# custom-security.yaml
security:
  patterns:
    - pattern_id: "custom_pattern"
      name: "Custom Security Pattern"
      regex_pattern: 'YourCustomPattern'
      severity: "high"
      category: "vulnerability"
      description: "Description of the security issue"
      recommendation: "How to fix the issue"
```

### How often are security patterns updated?

Security patterns are updated:
- With each major release
- As new vulnerabilities are discovered
- Based on community feedback

To update:
```bash
pip install --upgrade excel-pq-extractor
```

## Reporting

### What report formats are available?

The tool supports multiple report formats:
- **JSON**: Structured data for programmatic processing
- **HTML**: Interactive web-based reports with visualizations
- **Excel**: Spreadsheet format with multiple worksheets
- **CSV**: Comma-separated values for data analysis
- **PDF**: Print-ready portable documents
- **Markdown**: Lightweight text-based documentation

### Can I customize report appearance?

Yes, you can customize reports through:
- Built-in templates
- Custom HTML/CSS templates
- Configuration settings
- Organization branding

```bash
# Use built-in template
excel-pq-extractor report generate analysis.json --format html --template executive

# Interactive customization
excel-pq-extractor report generate analysis.json --format html --customize
```

### How do I automate report generation?

You can automate report generation using:
- Shell scripts
- Cron jobs
- CI/CD pipelines
- Custom applications

Example script:
```bash
#!/bin/bash
# daily-report.sh
excel-pq-extractor batch /data/daily/ \
  --format html \
  --output /reports/$(date +%Y%m%d)/ \
  --recursive
```

### Can reports be exported to other systems?

Yes, reports can be exported to:
- Email systems
- Cloud storage (AWS, Azure, GCP)
- Document management systems
- BI platforms
- Ticketing systems

## Performance

### How long does file processing take?

Processing time depends on:
- File size and complexity
- System resources
- Enabled features

Typical performance targets:
- Small files (<10 MB): <30 seconds
- Medium files (10-50 MB): 30-120 seconds
- Large files (>50 MB): 2-10 minutes

### How can I improve processing speed?

To improve processing speed:
- Use SSD storage
- Close other applications
- Increase parallel processing
- Enable streaming for large files
- Process during off-peak hours

### What is the memory usage?

Memory usage varies based on:
- File size and complexity
- Enabled features
- Concurrent processing

Typical memory usage:
- Small files: 512 MB - 1 GB
- Medium files: 1-2 GB
- Large files: 2-4 GB

### Can I process files in parallel?

Yes, batch processing supports parallel execution:

```bash
# Process 5 files in parallel
excel-pq-extractor batch /path/to/files/ --parallel 5

# Adjust based on system capabilities
excel-pq-extractor batch /path/to/files/ --parallel $(nproc)
```

## Integration

### Can I integrate with existing systems?

Yes, integration options include:
- **REST API**: Programmatic access to all features
- **Command Line**: Scriptable interface
- **Python Library**: Direct integration in Python applications
- **File Output**: Process reports with other tools

### Is there an API available?

Yes, the tool provides a REST API:

```bash
# Start API server
excel-pq-extractor --interface api

# API documentation available at:
# http://localhost:8000/docs
```

API endpoints include:
- `/analyze` - File analysis
- `/health` - Health check
- `/config` - Configuration management

### Can I use it in automated workflows?

Yes, the tool is designed for automation:
- CI/CD pipeline integration
- Scheduled batch processing
- Event-driven processing
- Custom workflow engines

Example GitHub Actions workflow:
```yaml
- name: Analyze Excel files
  run: |
    excel-pq-extractor batch ./excel-files/ \
      --format json \
      --output ./reports/
```

### How do I handle errors in automated workflows?

Error handling in automated workflows:
- Check exit codes (0 = success, non-zero = error)
- Parse JSON output for structured error information
- Implement retry logic for transient failures
- Log errors for troubleshooting

```bash
# Check exit code
excel-pq-extractor analyze file.xlsx
if [ $? -ne 0 ]; then
  echo "Analysis failed"
  exit 1
fi
```

## Licensing

### What license is the tool released under?

Excel Power Query Extractor is released under the MIT License, which allows:
- Free use for personal and commercial purposes
- Modification and distribution
- Use in proprietary software
- No warranty provided

### Can I use it in commercial projects?

Yes, the MIT License allows commercial use without restrictions.

### Do I need to pay for support?

Community support is free through:
- GitHub issues
- Documentation
- Community forums

Professional support is available through:
- Commercial support agreements
- Consulting services
- Training programs

### Can I modify and redistribute the tool?

Yes, the MIT License allows modification and redistribution, provided:
- The original copyright notice is included
- The license text is included
- Modifications are clearly indicated

## Support

### Where can I get help?

Support options include:
- **Documentation**: Comprehensive guides and references
- **GitHub Issues**: Bug reports and feature requests
- **Community Forums**: User discussions and Q&A
- **Professional Support**: Commercial support agreements

### How do I report bugs?

To report bugs:
1. Check existing issues on GitHub
2. Include version information
3. Provide detailed reproduction steps
4. Include error messages and logs
5. Share sample files (if possible)

```bash
# Include this information when reporting bugs
excel-pq-extractor --version
uname -a  # System information
excel-pq-extractor analyze file.xlsx --verbose --log-file error.log
```

### How do I request new features?

Feature requests can be submitted through:
- GitHub issues with "enhancement" label
- Community forums
- Professional support channels

When requesting features, include:
- Clear description of the need
- Use cases and benefits
- Suggested implementation approach
- Priority level

### Is there training available?

Training options include:
- **Documentation**: Self-paced learning
- **Tutorials**: Step-by-step guides
- **Workshops**: Hands-on training sessions
- **Consulting**: Custom training programs

### How often are updates released?

Update frequency:
- **Bug fixes**: As needed (monthly or more frequently)
- **Minor features**: Quarterly
- **Major releases**: Annually or bi-annually

To update:
```bash
pip install --upgrade excel-pq-extractor
```

## Conclusion

This FAQ covers the most frequently asked questions about Excel Power Query Extractor. For more detailed information about specific topics, please refer to the other documentation sections:

- [Getting Started Guide](getting-started.md)
- [User Manual](user-manual.md)
- [CLI Reference](cli-reference.md)
- [Report Guide](report-generator-guide.md)
- [Troubleshooting Guide](troubleshooting.md)