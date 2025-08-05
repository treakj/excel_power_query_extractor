# Troubleshooting Guide

This guide provides solutions to common issues you may encounter when using Excel Power Query Extractor. It covers installation problems, file processing errors, security scanning issues, reporting problems, and performance concerns.

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [File Processing Problems](#file-processing-problems)
3. [Security Scanning Issues](#security-scanning-issues)
4. [Reporting Problems](#reporting-problems)
5. [Performance Issues](#performance-issues)
6. [Network and API Issues](#network-and-api-issues)
7. [Configuration Problems](#configuration-problems)
8. [System Resource Issues](#system-resource-issues)
9. [Advanced Troubleshooting](#advanced-troubleshooting)
10. [Getting Help](#getting-help)

## Installation Issues

### Python Version Compatibility

**Problem**: Installation fails with Python version errors.

**Solution**:
```bash
# Check Python version
python --version

# Install compatible Python version (3.9+)
# On Ubuntu/Debian:
sudo apt update
sudo apt install python3.9 python3.9-pip

# On macOS with Homebrew:
brew install python@3.9

# On Windows, download from python.org

# Use specific Python version
python3.9 -m pip install excel-pq-extractor
```

### Permission Errors

**Problem**: Installation fails with permission denied errors.

**Solution**:
```bash
# Install with user flag
pip install --user excel-pq-extractor

# Or use virtual environment
python -m venv excel_pq_env
source excel_pq_env/bin/activate  # On Windows: excel_pq_env\Scripts\activate
pip install excel-pq-extractor

# On Linux/macOS, fix permissions
sudo chown -R $USER ~/.local/
```

### Dependency Conflicts

**Problem**: Installation fails due to conflicting dependencies.

**Solution**:
```bash
# Create clean virtual environment
python -m venv clean_env
source clean_env/bin/activate
pip install excel-pq-extractor

# Or upgrade pip first
pip install --upgrade pip
pip install excel-pq-extractor

# Force reinstall
pip install --force-reinstall excel-pq-extractor
```

### Missing System Dependencies

**Problem**: Installation fails with missing system libraries.

**Solution**:
```bash
# On Ubuntu/Debian:
sudo apt update
sudo apt install build-essential libxml2-dev libxslt1-dev python3-dev

# On CentOS/RHEL:
sudo yum groupinstall "Development Tools"
sudo yum install libxml2-devel libxslt-devel python3-devel

# On macOS:
xcode-select --install

# Then reinstall
pip install --upgrade pip
pip install excel-pq-extractor
```

## File Processing Problems

### File Not Found Errors

**Problem**: "File not found" or "No such file or directory" errors.

**Solution**:
```bash
# Verify file exists
ls -la /path/to/your/file.xlsx

# Use absolute paths
excel-pq-extractor analyze /full/path/to/file.xlsx

# Check file permissions
ls -l /path/to/your/file.xlsx
chmod +r /path/to/your/file.xlsx  # Add read permission

# Check working directory
pwd
excel-pq-extractor analyze ./relative/path/to/file.xlsx
```

### Unsupported File Format

**Problem**: "Unsupported file format" errors.

**Solution**:
```bash
# Check file extension
file --mime-type /path/to/your/file.xlsx

# Supported formats: .xlsx, .xlsm, .xlsb
# Convert unsupported formats using Excel or online converters

# Verify file is not corrupted
# Try opening in Excel first
```

### Password-Protected Files

**Problem**: Cannot process password-protected Excel files.

**Solution**:
```bash
# The tool does not support password-protected files
# Remove password protection in Excel before processing

# Alternative approach using command line (requires unoconv):
# Convert to unprotected format
unoconv -f xlsx --password=yourpassword protected.xlsx
excel-pq-extractor analyze unprotected.xlsx
```

### Large File Processing

**Problem**: Processing fails or is extremely slow for large files.

**Solution**:
```bash
# Increase timeout
excel-pq-extractor analyze large-file.xlsx --timeout 7200

# Adjust memory limits
excel-pq-extractor analyze large-file.xlsx \
  --config processing.max_memory_mb=4096

# Enable streaming for large files
excel-pq-extractor analyze large-file.xlsx \
  --config processing.enable_streaming=true

# Process during off-peak hours
# Close other applications to free resources
```

### Memory Errors

**Problem**: "MemoryError" or "Out of memory" errors.

**Solution**:
```bash
# Reduce maximum file size
excel-pq-extractor analyze file.xlsx \
  --config processing.max_file_size_mb=25

# Reduce concurrent processing
excel-pq-extractor batch ./files/ --parallel 2

# Increase system swap space (Linux)
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Monitor memory usage
free -h
htop
```

## Security Scanning Issues

### False Positive Security Findings

**Problem**: Security scanner reports legitimate code as security issues.

**Solution**:
```bash
# Review findings carefully
excel-pq-extractor security scan file.xlsx --detailed

# Customize security patterns
# Create custom security configuration
cat > custom-security.yaml << EOF
security:
  patterns:
    - pattern_id: "ignore_internal_refs"
      name: "Ignore Internal References"
      regex_pattern: 'Internal\.Reference\.Function'
      severity: "low"
      category: "false_positive"
      description: "Internal reference, not security issue"
      recommendation: "No action required"
EOF

# Use custom configuration
excel-pq-extractor security scan file.xlsx --config-file custom-security.yaml
```

### Missing Security Patterns

**Problem**: Security scanner doesn't detect known vulnerabilities.

**Solution**:
```bash
# Update to latest version
pip install --upgrade excel-pq-extractor

# Validate security configuration
excel-pq-extractor security validate-config

# List available patterns
excel-pq-extractor security list-patterns

# Create custom patterns for organization-specific issues
```

### Security Scan Performance

**Problem**: Security scanning takes too long.

**Solution**:
```bash
# Disable specific scan types
excel-pq-extractor analyze file.xlsx --no-security

# Or run focused scans
excel-pq-extractor security focused-scan file.xlsx --scan-type credentials

# Adjust timeout
excel-pq-extractor security scan file.xlsx --timeout 3600

# Process during off-peak hours
```

## Reporting Problems

### Report Generation Failures

**Problem**: Reports fail to generate or are incomplete.

**Solution**:
```bash
# Check available formats
excel-pq-extractor report list

# Verify analysis data
excel-pq-extractor analyze file.xlsx --format json

# Check disk space
df -h

# Use verbose output to see errors
excel-pq-extractor report generate analysis.json --format html --verbose
```

### HTML Report Display Issues

**Problem**: HTML reports don't display correctly in browsers.

**Solution**:
```bash
# Check browser compatibility
# Reports work best in modern browsers (Chrome, Firefox, Edge)

# Open report in different browser
google-chrome report.html

# Check for JavaScript errors in browser console (F12)

# Regenerate report
excel-pq-extractor report generate analysis.json --format html --output new-report.html
```

### Excel Report Formatting

**Problem**: Excel reports have formatting issues.

**Solution**:
```bash
# Open report in compatible Excel version
# Reports tested with Excel 2016+

# Check for Excel add-ins that might interfere
# Try opening in safe mode

# Regenerate report
excel-pq-extractor report generate analysis.json --format excel
```

### PDF Generation Issues

**Problem**: PDF reports fail to generate or are corrupted.

**Solution**:
```bash
# Install additional dependencies for PDF generation
pip install excel-pq-extractor[visualization]

# Check system resources
free -h

# Try alternative format
excel-pq-extractor report generate analysis.json --format html

# Convert HTML to PDF using external tools
# Install wkhtmltopdf
sudo apt install wkhtmltopdf
wkhtmltopdf report.html report.pdf
```

## Performance Issues

### Slow Processing Speed

**Problem**: File processing is slower than expected.

**Solution**:
```bash
# Monitor system resources during processing
htop
iotop
vmstat 5

# Reduce concurrent processing
excel-pq-extractor batch ./files/ --parallel 2

# Use SSD storage for temporary files
excel-pq-extractor analyze file.xlsx \
  --config processing.temp_dir=/fast-ssd/temp/

# Close other applications
# Process during off-peak hours
```

### High CPU Usage

**Problem**: Excessive CPU usage during processing.

**Solution**:
```bash
# Limit concurrent files
excel-pq-extractor analyze file.xlsx \
  --config processing.concurrent_files=2

# Use nice to lower process priority
nice -n 10 excel-pq-extractor analyze file.xlsx

# Monitor CPU usage
top -p $(pgrep excel-pq-extractor)

# Process during off-peak hours
```

### High Memory Usage

**Problem**: Excessive memory consumption.

**Solution**:
```bash
# Reduce memory limits
excel-pq-extractor analyze file.xlsx \
  --config processing.max_memory_mb=1024

# Enable garbage collection optimization
excel-pq-extractor analyze file.xlsx \
  --config performance.enable_gc_optimization=true

# Monitor memory usage
ps aux --sort=-%mem | grep excel-pq-extractor

# Restart service to clear memory
systemctl restart excel-pq-extractor  # If running as service
```

## Network and API Issues

### API Connection Problems

**Problem**: Cannot connect to API or API returns errors.

**Solution**:
```bash
# Check if API is running
curl -f http://localhost:8000/health

# Check port availability
netstat -tuln | grep 8000

# Start API with verbose logging
excel-pq-extractor --interface api --verbose

# Check firewall settings
sudo ufw status
```

### File Upload Issues

**Problem**: Cannot upload files to API.

**Solution**:
```bash
# Check file size limits
excel-pq-extractor config show api.max_request_size_mb

# Use smaller files for testing
# Split large files into smaller parts

# Check network connectivity
ping your-api-server.com

# Use direct file processing for large files
excel-pq-extractor analyze large-file.xlsx
```

### Authentication Errors

**Problem**: API authentication failures.

**Solution**:
```bash
# Check API key configuration
export EXCEL_PQ_API_KEY="your-api-key"

# Verify authentication method
curl -H "Authorization: Bearer $EXCEL_PQ_API_KEY" http://localhost:8000/health

# Check API documentation for correct authentication method
excel-pq-extractor --interface api --help
```

## Configuration Problems

### Configuration Validation Errors

**Problem**: Configuration validation fails.

**Solution**:
```bash
# Validate configuration
excel-pq-extractor config validate

# Check configuration syntax
# Ensure YAML is properly formatted

# Validate specific configuration file
excel-pq-extractor config validate --config-file ./my-config.yaml

# Check configuration values
excel-pq-extractor config show --all
```

### Environment Variable Issues

**Problem**: Environment variables not being applied.

**Solution**:
```bash
# Check environment variables
env | grep EXCEL_PQ

# Export variables correctly
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Use .env file for persistent environment variables
cat > .env << EOF
EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600
EXCEL_PQ_SECURITY_SCAN_ENABLED=true
EOF

# Load environment variables
source .env
```

### Configuration Override Problems

**Problem**: Configuration overrides not working as expected.

**Solution**:
```bash
# Check configuration precedence
# Order: Environment Variables > Environment Config > Default Config > Built-in Defaults

# Use verbose output to see applied configuration
excel-pq-extractor analyze file.xlsx --verbose

# Check specific configuration value
excel-pq-extractor config show processing.timeout_seconds
```

## System Resource Issues

### Disk Space Problems

**Problem**: Insufficient disk space for processing or reports.

**Solution**:
```bash
# Check disk space
df -h

# Clean up temporary files
rm -rf /tmp/excel-pq-*
find /tmp -name "excel-pq-*" -type f -mtime +1 -delete

# Clean up old reports
find ./reports -name "*.json" -mtime +30 -delete

# Increase disk space
# Add more storage or clean up other files
```

### File Handle Limits

**Problem**: "Too many open files" errors.

**Solution**:
```bash
# Check current limits
ulimit -n

# Increase file handle limit (Linux)
sudo sh -c 'echo "* soft nofile 65536" >> /etc/security/limits.conf'
sudo sh -c 'echo "* hard nofile 65536" >> /etc/security/limits.conf'

# Restart session or system for changes to take effect

# Process fewer files concurrently
excel-pq-extractor batch ./files/ --parallel 3
```

### Permission Issues

**Problem**: Permission denied errors when accessing files or directories.

**Solution**:
```bash
# Check file permissions
ls -la /path/to/file.xlsx

# Fix file permissions
chmod +r /path/to/file.xlsx
chmod +rx /path/to/directory

# Run with appropriate user
sudo -u excel-pq-user excel-pq-extractor analyze file.xlsx

# Check directory permissions
ls -ld /path/to/directory
```

## Advanced Troubleshooting

### Enabling Debug Logging

Enable detailed logging for troubleshooting:

```bash
# Enable debug logging
excel-pq-extractor analyze file.xlsx --log-level DEBUG

# Save logs to file
excel-pq-extractor analyze file.xlsx --log-file debug.log --verbose

# Check application logs
tail -f /var/log/excel-pq-extractor/app.log
```

### Profiling Performance

Profile application performance:

```bash
# Run with profiling
excel-pq-extractor benchmark file.xlsx --profile

# Analyze profile results
python -m pstats profile_output.prof

# Use cProfile for detailed profiling
python -m cProfile -o profile.prof -m excel_pq_extractor.main analyze file.xlsx
```

### Memory Profiling

Profile memory usage:

```bash
# Install memory profiler
pip install memory-profiler

# Run with memory profiling
python -m memory_profiler script.py

# Monitor memory usage during processing
watch -n 5 'ps -p $(pgrep excel-pq-extractor) -o pid,vsz,rss,comm'
```

### System Monitoring

Monitor system during processing:

```bash
# Monitor CPU, memory, and I/O
htop
iotop
vmstat 5

# Monitor network traffic
iftop
nethogs

# Monitor disk I/O
iostat -x 5
```

## Getting Help

### Community Support

If you're unable to resolve your issue:

1. **Check GitHub Issues**: https://github.com/excel-pq-extractor/excel-pq-extractor/issues
2. **Search Documentation**: Review all documentation guides
3. **Community Forums**: Check community discussion boards

### Reporting Issues

When reporting issues, include:

```bash
# Version information
excel-pq-extractor --version

# System information
uname -a  # Linux/macOS
systeminfo  # Windows

# Error output with verbose logging
excel-pq-extractor analyze file.xlsx --verbose --log-file error.log

# Configuration information
excel-pq-extractor config show --all
```

### Professional Support

For enterprise users:

1. **Contact Support**: support@excel-pq-extractor.com
2. **SLA Information**: Review your support agreement
3. **Consulting Services**: Available for complex deployments

### Contributing Fixes

If you've found a solution:

1. **Fork Repository**: Create a fork on GitHub
2. **Create Pull Request**: Submit your fix
3. **Documentation Updates**: Include documentation changes
4. **Tests**: Add tests for your fix

## Conclusion

This troubleshooting guide covers the most common issues you may encounter when using Excel Power Query Extractor. By following these solutions, you should be able to resolve most problems.

For more information about specific features, see the related documentation:
- [Getting Started Guide](getting-started.md)
- [User Manual](user-manual.md)
- [CLI Reference](cli-reference.md)
- [Report Guide](report-generator-guide.md)
- [FAQ](faq.md)