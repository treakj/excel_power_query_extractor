# Error Codes Reference

This reference document provides detailed information about error codes used by Excel Power Query Extractor. Understanding these error codes helps with troubleshooting and debugging issues.

## Overview

Excel Power Query Extractor uses a hierarchical error code system to provide clear and actionable error information. Each error code follows a consistent naming convention and includes detailed context information.

## Error Code Structure

Error codes follow the pattern: `CATEGORY_ERROR` where:

- **CATEGORY**: Indicates the functional area where the error occurred
- **ERROR**: Describes the specific type of error

## Error Categories

### File Processing Errors

#### FILE_VALIDATION_ERROR
- **Description**: File validation failed
- **Severity**: Medium
- **Common Causes**: 
  - Invalid file format
  - Corrupted file
  - File size exceeds limits
  - Missing required file components
- **Resolution**: 
  - Verify file format and integrity
  - Check file size against configuration limits
  - Use file validation tools

#### EXTRACTION_ERROR
- **Description**: Excel data extraction failed
- **Severity**: High
- **Common Causes**: 
  - Unsupported Excel format
  - COM integration issues (Windows)
  - File access permissions
  - Memory constraints during extraction
- **Resolution**: 
  - Verify Excel file compatibility
  - Check system permissions
  - Increase memory limits in configuration
  - Try alternative extraction methods

### Parsing Errors

#### PARSING_ERROR
- **Description**: M code parsing failed
- **Severity**: High
- **Common Causes**: 
  - Invalid M syntax
  - Unsupported M language features
  - Encoding issues
  - Malformed Power Query connections
- **Resolution**: 
  - Validate M code syntax
  - Check for encoding problems
  - Update to latest M parser version
  - Simplify complex queries

### Analysis Errors

#### DEPENDENCY_ANALYSIS_ERROR
- **Description**: Dependency analysis failed
- **Severity**: Medium
- **Common Causes**: 
  - Circular dependencies
  - Invalid query references
  - Complex dependency chains
  - Missing referenced queries
- **Resolution**: 
  - Resolve circular dependencies
  - Verify query references
  - Simplify dependency structure
  - Check for missing queries

#### SECURITY_SCAN_ERROR
- **Description**: Security scanning failed
- **Severity**: High
- **Common Causes**: 
  - Invalid security patterns
  - Pattern matching errors
  - Memory issues during scanning
  - Corrupted pattern files
- **Resolution**: 
  - Validate security pattern files
  - Check pattern syntax
  - Increase memory allocation
  - Update security patterns

### Reporting Errors

#### REPORT_GENERATION_ERROR
- **Description**: Report generation failed
- **Severity**: Medium
- **Common Causes**: 
  - Invalid template files
  - Insufficient disk space
  - Permission issues
  - Template rendering errors
- **Resolution**: 
  - Validate template files
  - Check disk space availability
  - Verify write permissions
  - Update template syntax

### Configuration Errors

#### CONFIGURATION_ERROR
- **Description**: Configuration is invalid or missing
- **Severity**: High
- **Common Causes**: 
  - Missing required configuration keys
  - Invalid configuration values
  - Syntax errors in config files
  - Inaccessible configuration files
- **Resolution**: 
  - Validate configuration syntax
  - Check for required keys
  - Verify file permissions
  - Use configuration validation tools

### Resource Errors

#### MEMORY_ERROR
- **Description**: Memory limits exceeded
- **Severity**: Critical
- **Common Causes**: 
  - Large file processing
  - Insufficient system memory
  - Memory leaks
  - Concurrent processing overload
- **Resolution**: 
  - Increase memory limits
  - Process files in smaller batches
  - Optimize memory usage
  - Add more system memory

#### TIMEOUT_ERROR
- **Description**: Operations exceeded time limits
- **Severity**: Medium
- **Common Causes**: 
  - Large file processing
  - Slow system performance
  - Network latency (for remote operations)
  - Complex query execution
- **Resolution**: 
  - Increase timeout values
  - Optimize processing performance
  - Process files in smaller chunks
  - Check system resources

### Integration Errors

#### PLUGIN_ERROR
- **Description**: Plugin operations failed
- **Severity**: Medium
- **Common Causes**: 
  - Invalid plugin code
  - Plugin compatibility issues
  - Missing plugin dependencies
  - Plugin timeout exceeded
- **Resolution**: 
  - Validate plugin code
  - Check plugin compatibility
  - Install missing dependencies
  - Increase plugin timeout

#### CACHE_ERROR
- **Description**: Cache operations failed
- **Severity**: Low
- **Common Causes**: 
  - Disk space issues
  - Permission problems
  - Corrupted cache files
  - Cache directory inaccessible
- **Resolution**: 
  - Free up disk space
  - Check directory permissions
  - Clear cache directory
  - Verify cache configuration

### Authentication Errors

#### AUTHENTICATION_ERROR
- **Description**: Authentication failed
- **Severity**: High
- **Common Causes**: 
  - Invalid credentials
  - Expired authentication tokens
  - Authentication service unavailable
  - Incorrect authentication method
- **Resolution**: 
  - Verify credentials
  - Refresh authentication tokens
  - Check authentication service status
  - Use correct authentication method

#### AUTHORIZATION_ERROR
- **Description**: Authorization failed
- **Severity**: High
- **Common Causes**: 
  - Insufficient permissions
  - Invalid user roles
  - Access control misconfiguration
  - Resource accessNow let me create the Error Codes reference documentation:

<write_to_file>
<path>docs/reference/error-codes.md</path>
<content>
# Error Codes Reference

This reference document provides detailed information about error codes used by Excel Power Query Extractor. Understanding these error codes helps with troubleshooting and debugging issues.

## Overview

Excel Power Query Extractor uses a hierarchical error code system to provide clear and actionable error information. Each error code follows a consistent naming convention and includes detailed context information.

## Error Code Structure

Error codes follow the pattern: `[CATEGORY_ERROR]`

Where CATEGORY represents the functional area where the error occurred:
- `FILE` - File-related errors
- `EXTRACTION` - Data extraction errors
- `PARSING` - M code parsing errors
- `DEPENDENCY` - Dependency analysis errors
- `SECURITY` - Security scanning errors
- `REPORT` - Report generation errors
- `CONFIG` - Configuration errors
- `MEMORY` - Memory-related errors
- `TIMEOUT` - Timeout errors
- `PLUGIN` - Plugin-related errors
- `CACHE` - Cache-related errors
- `AUTH` - Authentication/authorization errors

## Error Categories

### File Validation Errors (FILE_VALIDATION_ERROR)

Raised when file validation fails during processing.

**Common Causes:**
- Invalid file format
- Corrupted Excel files
- File access permissions
- File size limits exceeded

**Example:**
```
[FILE_VALIDATION_ERROR] File 'data.xlsx' is not a valid Excel file: Unsupported format .xls
```

**Resolution:**
- Verify file format is supported (.xlsx, .xlsm, .xlsb)
- Check file integrity
- Ensure proper file permissions
- Verify file size is within limits

### Extraction Errors (EXTRACTION_ERROR)

Raised when Excel data extraction fails.

**Common Causes:**
- Excel application integration issues
- File corruption
- Unsupported Excel features
- Memory limitations

**Example:**
```
[EXTRACTION_ERROR] Failed to extract data from 'report.xlsx' during metadata extraction: COM object error
```

**Resolution:**
- Verify Excel is properly installed (Windows)
- Check file for corruption
- Try alternative extraction methods
- Increase memory limits

### Parsing Errors (PARSING_ERROR)

Raised when M code parsing fails.

**Common Causes:**
- Invalid M syntax
- Unsupported M language features
- Encoding issues
- Parser limitations

**Example:**
```
[PARSING_ERROR] Failed to parse M code at line 15, column 23: Unexpected token 'let'
```

**Resolution:**
- Validate M code syntax
- Check for encoding issues
- Review unsupported language features
- Simplify complex expressions

### Dependency Analysis Errors (DEPENDENCY_ANALYSIS_ERROR)

Raised when dependency analysis fails.

**Common Causes:**
- Circular dependencies
- Invalid query references
- Complex dependency graphs
- Memory limitations

**Example:**
```
[DEPENDENCY_ANALYSIS_ERROR] Circular dependency detected in query 'Query1': Query1 → Query2 → Query1
```

**Resolution:**
- Resolve circular dependencies
- Verify query references
- Simplify dependency structures
- Increase memory allocation

### Security Scan Errors (SECURITY_SCAN_ERROR)

Raised when security scanning fails.

**Common Causes:**
- Invalid security patterns
- Pattern compilation errors
- Memory limitations
- Timeout issues

**Example:**
```
[SECURITY_SCAN_ERROR] Failed to compile pattern 'custom_api_key': Invalid regex syntax
```

**Resolution:**
- Validate security pattern syntax
- Check pattern complexity
- Increase memory limits
- Adjust timeout settings

### Report Generation Errors (REPORT_GENERATION_ERROR)

Raised when report generation fails.

**Common Causes:**
- Template errors
- Invalid data formats
- Disk space issues
- Permission problems

**Example:**
```
[REPORT_GENERATION_ERROR] Failed to generate HTML report: Template 'detailed.html' not found
```

**Resolution:**
- Verify template existence
- Check data format validity
- Ensure sufficient disk space
- Validate file permissions

### Configuration Errors (CONFIGURATION_ERROR)

Raised when configuration is invalid or missing.

**Common Causes:**
- Invalid YAML syntax
- Missing required keys
- Type mismatches
- File access issues

**Example:**
```
[CONFIGURATION_ERROR] Invalid configuration value for 'processing.max_file_size_mb': Expected integer, got string
```

**Resolution:**
- Validate YAML syntax
- Check required configuration keys
- Verify data types
- Ensure file accessibility

### Memory Errors (MEMORY_ERROR)

Raised when memory limits are exceeded.

**Common Causes:**
- Large file processing
- Complex analysis operations
- Insufficient system memory
- Memory leaks

**Example:**
```
[MEMORY_ERROR] Memory limit exceeded: Used 2048 MB, Limit 2048 MB
```

**Resolution:**
- Increase memory limits
- Process smaller files
- Enable streaming processing
- Optimize memory usage

### Timeout Errors (TIMEOUT_ERROR)

Raised when operations exceed time limits.

**Common Causes:**
- Large file processing
- Complex operations
- System performance issues
- Network latency

**Example:**
```
[TIMEOUT_ERROR] Operation 'file_analysis' timed out after 1800 seconds
```

**Resolution:**
- Increase timeout limits
- Optimize processing operations
- Check system performance
- Process files in smaller batches

### Plugin Errors (PLUGIN_ERROR)

Raised when plugin operations fail.

**Common Causes:**
- Invalid plugin code
- Missing dependencies
- Version incompatibilities
- Permission issues

**Example:**
```
[PLUGIN_ERROR] Plugin 'custom_extractor' failed during initialization: Module not found
```

**Resolution:**
- Verify plugin code validity
- Install missing dependencies
- Check version compatibility
- Validate permissions

### Cache Errors (CACHE_ERROR)

Raised when cache operations fail.

**Common Causes:**
- Disk space issues
- Permission problems
- Cache corruption
- Size limitations

**Example:**
```
[CACHE_ERROR] Failed to write cache entry 'file_metadata': Insufficient disk space
```

**Resolution:**
- Ensure sufficient disk space
- Check cache directory permissions
- Clear corrupted cache entries
- Increase cache size limits

### Authentication Errors (AUTHENTICATION_ERROR)

Raised when authentication fails.

**Common Causes:**
- Invalid credentials
- Expired tokens
- Authentication service issues
- Network connectivity

**Example:**
```
[AUTHENTICATION_ERROR] Failed to authenticate user 'admin': Invalid username or password
```

**Resolution:**
- Verify credentials
- Refresh authentication tokens
- Check authentication service status
- Validate network connectivity

### Authorization Errors (AUTHORIZATION_ERROR)

Raised when authorization fails.

**Common Causes:**
- Insufficient permissions
- Role misconfigurations
- Access control issues
- Policy violations

**Example:**
```
[AUTHORIZATION_ERROR] User 'analyst' lacks required permission 'admin_access'
```

**Resolution:**
- Verify user permissions
- Check role assignments
- Review access control policies
- Contact system administrator

### File Restriction Errors (FILE_RESTRICTION_ERROR)

Raised when file access is restricted by mode or policy.

**Common Causes:**
- Mode restrictions
- File type policies
- Security policies
- Access control lists

**Example:**
```
[FILE_RESTRICTION_ERROR] Access to file 'sensitive.xlsx' restricted by security policy
```

**Resolution:**
- Check mode restrictions
- Review file type policies
- Validate security policies
- Request appropriate access

## Error Handling Best Practices

### Error Logging

All errors should be logged with sufficient context for debugging:

```python
try:
    # Operation that may fail
    result = process_file(file_path)
except ExcelPQExtractorError as e:
    logger.error(
        f"Processing failed for {file_path}",
        error_code=e.error_code,
        details=e.details,
        exc_info=True
    )
    raise
```

### Error Recovery

Implement appropriate error recovery mechanisms:

```python
def robust_file_processing(file_path, max_retries=3):
    for attempt in range(max_retries):
        try:
            return process_file(file_path)
        except FileValidationError as e:
            # Non-retryable error
            logger.error(f"File validation failed: {e}")
            raise
        except ExtractionError as e:
            # Retryable error
            if attempt < max_retries - 1:
                logger.warning(f"Extraction failed, retrying: {e}")
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                logger.error(f"Extraction failed after {max_retries} attempts: {e}")
                raise
```

### User-Friendly Error Messages

Provide clear, actionable error messages for end users:

```python
def handle_error(error):
    if isinstance(error, FileValidationError):
        return f"Invalid file: {error.message}. Please check the file format and try again."
    elif isinstance(error, MemoryError):
        return f"Insufficient memory: {error.message}. Try processing smaller files or increasing memory limits."
    else:
        return f"Processing failed: {error.message}. Please contact support with error code [{error.error_code}]."
```

## Error Code Debugging

### CLI Error Analysis

Use CLI commands to analyze errors:

```bash
# Show detailed error information
excel-pq-extractor analyze file.xlsx --verbose

# Enable debug logging
excel-pq-extractor analyze file.xlsx --log-level DEBUG

# Save error logs
excel-pq-extractor analyze file.xlsx --log-file error-analysis.log
```

### Programmatic Error Handling

Handle errors programmatically in custom integrations:

```python
from excel_pq_extractor.core.exceptions import (
    ExcelPQExtractorError,
    FileValidationError,
    ExtractionError,
    ParsingError
)

try:
    result = orchestrator.process_file("data.xlsx")
except FileValidationError as e:
    print(f"File validation error [{e.error_code}]: {e.message}")
    print(f"File: {e.file_path}")
    print(f"Details: {e.details}")
except ExtractionError as e:
    print(f"Extraction error [{e.error_code}]: {e.message}")
    print(f"File: {e.file_path}")
    print(f"Stage: {e.extraction_stage}")
except ExcelPQExtractorError as e:
    print(f"General error [{e.error_code}]: {e.message}")
    print(f"Details: {e.details}")
```

## Error Monitoring and Metrics

### Error Rate Monitoring

Monitor error rates to identify system issues:

```python
# Example error monitoring implementation
class ErrorMonitor:
    def __init__(self):
        self.error_counts = {}
        self.error_timestamps = {}
    
    def record_error(self, error_code):
        self.error_counts[error_code] = self.error_counts.get(error_code, 0) + 1
        self.error_timestamps[error_code] = datetime.utcnow()
    
    def get_error_rate(self, error_code, time_window_hours=1):
        # Calculate error rate over time window
        pass
```

### Alerting on Critical Errors

Set up alerts for critical error conditions:

```python
def should_alert_on_error(error):
    # Alert on critical errors
    critical_errors = [
        "MEMORY_ERROR",
        "SECURITY_SCAN_ERROR",
        "AUTHENTICATION_ERROR"
    ]
    
    return error.error_code in critical_errors
```

## Error Code Evolution

### Version Compatibility

Error codes may evolve between versions:

- **Minor versions**: New error codes may be added
- **Major versions**: Error codes may be deprecated or modified
- **Patch versions**: Error codes should remain stable

### Deprecation Policy

Deprecated error codes follow a clear deprecation policy:

1. **Announcement**: Deprecated in release notes
2. **Warning period**: Warning messages for deprecated codes
3. **Removal**: Removed in next major version

## Resources

### Related Documentation
- [Troubleshooting Guide](../user/troubleshooting.md)
- [Configuration Guide](../administrator/configuration.md)
- [Security Guide](../administrator/security.md)
- [Performance Optimization](../developer/performance-optimization.md)

### External Resources
- [Error Handling Best Practices](https://docs.python.org/3/tutorial/errors.html)
- [Logging Best Practices](https://docs.python.org/3/howto/logging.html)