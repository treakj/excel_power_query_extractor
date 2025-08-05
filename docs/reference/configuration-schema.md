# Configuration Schema Reference

This reference document provides detailed information about the configuration schema used by Excel Power Query Extractor. Understanding the configuration options allows you to customize the tool's behavior for your specific needs.

## Overview

Excel Power Query Extractor uses YAML configuration files to control its behavior. The configuration system supports:

- **Hierarchical settings** organized by functional areas
- **Environment-specific overrides** for development, testing, and production
- **Environment variable mapping** for runtime configuration
- **Default values** that provide sensible out-of-the-box behavior

## Configuration File Locations

Configuration files are loaded in the following order (later files override earlier ones):

1. **Default Configuration**: `config/default.yaml` - Base configuration
2. **Environment Configuration**: `config/{environment}.yaml` - Environment-specific overrides
3. **User Configuration**: `~/.excel_pq_extractor/config.yaml` - User-specific settings
4. **Command Line**: `--config-file` option - Runtime configuration

## Environment Variable Mapping

Configuration values can also be set using environment variables with the `EXCEL_PQ_` prefix. For example:

```bash
# Set maximum file size
export EXCEL_PQ_PROCESSING_MAX_FILE_SIZE_MB=100

# Enable audit logging
export EXCEL_PQ_SECURITY_ENABLE_AUDIT_LOGGING=true

# Set log level
export EXCEL_PQ_LOGGING_LEVEL=DEBUG
```

## Configuration Schema

### Application Settings

```yaml
application:
  name: "Excel Power Query Extractor"
  version: "1.0.0"
  environment: "development"
  description: "Extract, analyze, and document Power Query connections from Excel files"
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `name` | string | "Excel Power Query Extractor" | Application name |
| `version` | string | "1.0.0" | Application version |
| `environment` | string | "development" | Runtime environment (development, testing, production) |
| `description` | string | "Extract, analyze..." | Application description |

### Processing Settings

```yaml
processing:
  max_file_size_mb: 50
  max_memory_mb: 2048
  timeout_seconds: 1800
  concurrent_files: 5
  enable_streaming: true
  chunk_size_mb: 10
  enable_parallel_processing: true
  max_retries: 3
  retry_delay_seconds: 1
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `max_file_size_mb` | integer | 50 | Maximum file size in MB |
| `max_memory_mb` | integer | 2048 | Maximum memory usage in MB |
| `timeout_seconds` | integer | 1800 | Processing timeout in seconds |
| `concurrent_files` | integer | 5 | Number of files to process concurrently |
| `enable_streaming` | boolean | true | Enable streaming processing for large files |
| `chunk_size_mb` | integer | 10 | Chunk size for streaming processing |
| `enable_parallel_processing` | boolean | true | Enable parallel processing |
| `max_retries` | integer | 3 | Maximum number of retry attempts |
| `retry_delay_seconds` | integer | 1 | Delay between retry attempts |

### Excel Settings

```yaml
excel:
  supported_formats:
    - ".xlsx"
    - ".xlsm" 
    - ".xlsb"
  use_com_integration: true
  fallback_to_openpyxl: true
  enable_macro_detection: true
  validate_file_integrity: true
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `supported_formats` | array | [".xlsx", ".xlsm", ".xlsb"] | Supported Excel file formats |
| `use_com_integration` | boolean | true | Use COM integration for Excel processing (Windows only) |
| `fallback_to_openpyxl` | boolean | true | Fallback to openpyxl for file processing |
| `enable_macro_detection` | boolean | true | Enable macro detection in Excel files |
| `validate_file_integrity` | boolean | true | Validate file integrity before processing |

### Security Settings

```yaml
security:
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `scan_enabled` | boolean | true | Enable security scanning |
| `credential_patterns_file` | string | "patterns/credentials.yaml" | Credential detection patterns file |
| `risk_thresholds.low` | float | 0.3 | Low risk threshold |
| `risk_thresholds.medium` | float | 0.6 | Medium risk threshold |
| `risk_thresholds.high` | float | 0.8 | High risk threshold |
| `enable_audit_logging` | boolean | true | Enable security audit logging |
| `encrypt_sensitive_data` | boolean | true | Encrypt sensitive data in reports |
| `sanitize_output` | boolean | true | Sanitize output to remove sensitive information |

### Caching Settings

```yaml
caching:
  enabled: true
  cache_dir: ".cache"
  max_size_mb: 500
  ttl_hours: 24
  cleanup_interval_hours: 6
  l1_max_size_mb: 100
  l2_max_size_mb: 400
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enabled` | boolean | true | Enable caching |
| `cache_dir` | string | ".cache" | Cache directory |
| `max_size_mb` | integer | 500 | Maximum cache size in MB |
| `ttl_hours` | integer | 24 | Cache time-to-live in hours |
| `cleanup_interval_hours` | integer | 6 | Cache cleanup interval in hours |
| `l1_max_size_mb` | integer | 100 | L1 (memory) cache maximum size |
| `l2_max_size_mb` | integer | 400 | L2 (disk) cache maximum size |

### Logging Settings

```yaml
logging:
  level: "INFO"
  format: "json"
  file_enabled: true
  file_path: "logs/excel_pq_extractor.log"
  max_file_size_mb: 10
  backup_count: 5
  console_enabled: true
  console_format: "colored"
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `level` | string | "INFO" | Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL) |
| `format` | string | "json" | Log format (json, text, colored) |
| `file_enabled` | boolean | true | Enable file logging |
| `file_path` | string | "logs/excel_pq_extractor.log" | Log file path |
| `max_file_size_mb` | integer | 10 | Maximum log file size |
| `backup_count` | integer | 5 | Number of backup log files to keep |
| `console_enabled` | boolean | true | Enable console logging |
| `console_format` | string | "colored" | Console log format |

### Reporting Settings

```yaml
reporting:
  supported_formats:
    - "json"
    - "html"
    - "excel"
    - "csv"
  default_format: "json"
  template_dir: "templates/reports"
  output_dir: "output"
  include_charts: true
  include_visualizations: true
  compress_large_reports: true
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `supported_formats` | array | ["json", "html", "excel", "csv"] | Supported report formats |
| `default_format` | string | "json" | Default report format |
| `template_dir` | string | "templates/reports" | Report template directory |
| `output_dir` | string | "output" | Report output directory |
| `include_charts` | boolean | true | Include charts in reports |
| `include_visualizations` | boolean | true | Include visualizations in reports |
| `compress_large_reports` | boolean | true | Compress large reports |

### Performance Settings

```yaml
performance:
  enable_monitoring: true
  metrics_collection_interval: 30
  memory_warning_threshold: 0.8
  memory_critical_threshold: 0.9
  enable_gc_optimization: true
  adaptive_tuning_enabled: true
  profile_operations: false
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enable_monitoring` | boolean | true | Enable performance monitoring |
| `metrics_collection_interval` | integer | 30 | Metrics collection interval in seconds |
| `memory_warning_threshold` | float | 0.8 | Memory usage warning threshold |
| `memory_critical_threshold` | float | 0.9 | Memory usage critical threshold |
| `enable_gc_optimization` | boolean | true | Enable garbage collection optimization |
| `adaptive_tuning_enabled` | boolean | true | Enable adaptive performance tuning |
| `profile_operations` | boolean | false | Profile individual operations |

### API Settings

```yaml
api:
  host: "0.0.0.0"
  port: 8000
  workers: 1
  enable_cors: true
  enable_compression: true
  max_request_size_mb: 100
  enable_rate_limiting: false
  requests_per_minute: 60
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `host` | string | "0.0.0.0" | API server host |
| `port` | integer | 8000 | API server port |
| `workers` | integer | 1 | Number of API worker processes |
| `enable_cors` | boolean | true | Enable CORS support |
| `enable_compression` | boolean | true | Enable response compression |
| `max_request_size_mb` | integer | 100 | Maximum request size |
| `enable_rate_limiting` | boolean | false | Enable rate limiting |
| `requests_per_minute` | integer | 60 | Maximum requests per minute |

### GUI Settings

```yaml
gui:
  theme: "system"
  window_size: "1200x800"
  remember_settings: true
  enable_drag_drop: true
  show_progress_details: true
  auto_save_results: false
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `theme` | string | "system" | GUI theme (system, light, dark) |
| `window_size` | string | "1200x800" | Default window size |
| `remember_settings` | boolean | true | Remember user settings |
| `enable_drag_drop` | boolean | true | Enable drag and drop functionality |
| `show_progress_details` | boolean | true | Show detailed progress information |
| `auto_save_results` | boolean | false | Automatically save results |

### Plugin Settings

```yaml
plugins:
  enabled: false
  plugin_directories:
    - "plugins"
    - "~/.excel_pq_extractor/plugins"
  allow_unsigned_plugins: false
  plugin_timeout_seconds: 30
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enabled` | boolean | false | Enable plugin system |
| `plugin_directories` | array | ["plugins", "~/.excel_pq_extractor/plugins"] | Plugin directories |
| `allow_unsigned_plugins` | boolean | false | Allow unsigned plugins |
| `plugin_timeout_seconds` | integer | 30 | Plugin execution timeout |

## Environment-Specific Configuration

### Development Configuration

```yaml
# config/development.yaml
processing:
  max_file_size_mb: 50
  timeout_seconds: 300
  concurrent_files: 2

logging:
  level: "DEBUG"
  console_enabled: true
  file_enabled: true

security:
  scan_enabled: true
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
```

### Production Configuration

```yaml
# config/production.yaml
processing:
  max_file_size_mb: 200
  timeout_seconds: 7200
  concurrent_files: 10

logging:
  level: "WARNING"
  file_enabled: true
  console_enabled: false

security:
  scan_enabled: true
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true

performance:
  enable_monitoring: true
  adaptive_tuning_enabled: true
```

### Testing Configuration

```yaml
# config/testing.yaml
processing:
  max_file_size_mb: 10
  timeout_seconds: 60
  concurrent_files: 1

logging:
  level: "INFO"
  console_enabled: true
  file_enabled: false

caching:
  enabled: false
```

## Configuration Validation

The application validates configuration files at startup and provides detailed error messages for invalid configurations:

```bash
# Validate configuration
excel-pq-extractor config validate

# Validate specific configuration file
excel-pq-extractor config validate --config-file custom-config.yaml
```

## Configuration Best Practices

### Security Best Practices

1. **Separate sensitive settings**: Store sensitive configuration in secure locations
2. **Use environment variables**: For runtime secrets and environment-specific settings
3. **Enable encryption**: Encrypt sensitive data in reports and logs
4. **Audit logging**: Enable audit logging for security-sensitive operations

### Performance Best Practices

1. **Resource limits**: Set appropriate memory and file size limits
2. **Caching**: Enable caching for repeated operations
3. **Parallel processing**: Configure concurrent processing based on system resources
4. **Monitoring**: Enable performance monitoring for production environments

### Maintenance Best Practices

1. **Version control**: Keep configuration files in version control
2. **Documentation**: Document custom configuration changes
3. **Testing**: Test configuration changes in development before production
4. **Backup**: Regularly backup production configuration files

## Configuration Examples

### High-Performance Configuration

```yaml
# High-performance configuration for large-scale processing
processing:
  max_file_size_mb: 500
  max_memory_mb: 8192
  timeout_seconds: 14400
  concurrent_files: 20
  enable_streaming: true
  chunk_size_mb: 50

caching:
  enabled: true
  max_size_mb: 2000
  l1_max_size_mb: 500
  l2_max_size_mb: 1500

performance:
  enable_monitoring: true
  memory_warning_threshold: 0.7
  memory_critical_threshold: 0.85
  enable_gc_optimization: true
  adaptive_tuning_enabled: true
```

### Security-Focused Configuration

```yaml
# Security-focused configuration for sensitive environments
security:
  scan_enabled: true
  credential_patterns_file: "patterns/custom-credentials.yaml"
  risk_thresholds:
    low: 0.2
    medium: 0.5
    high: 0.7
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true

logging:
  level: "INFO"
  format: "json"
  file_enabled: true
  file_path: "/var/log/excel-pq-extractor/security.log"
  max_file_size_mb: 50
  backup_count: 10
  console_enabled: false
```

### Resource-Constrained Configuration

```yaml
# Resource-constrained configuration for limited environments
processing:
  max_file_size_mb: 25
  max_memory_mb: 1024
  timeout_seconds: 900
  concurrent_files: 2
  enable_streaming: true
  chunk_size_mb: 5

caching:
  enabled: true
  max_size_mb: 100
  l1_max_size_mb: 50
  l2_max_size_mb: 50

performance:
  enable_monitoring: false
  enable_gc_optimization: true
  adaptive_tuning_enabled: false
```

## Troubleshooting Configuration Issues

### Common Configuration Errors

1. **Invalid YAML syntax**: Check for proper indentation and syntax
2. **Missing required keys**: Ensure all required configuration keys are present
3. **Type mismatches**: Verify data types match expected values
4. **File path issues**: Check that file paths exist and are accessible

### Configuration Debugging

```bash
# Show current configuration
excel-pq-extractor config show

# Show configuration with sources
excel-pq-extractor config show --verbose

# Validate configuration
excel-pq-extractor config validate

# Export current configuration
excel-pq-extractor config export --output current-config.yaml
```

## Resources

### Related Documentation
- [Installation Guide](../administrator/installation.md)
- [Security Guide](../administrator/security.md)
- [Performance Optimization](../developer/performance-optimization.md)

### External Resources
- [YAML Specification](https://yaml.org/spec/)
- [Configuration Management Best Practices](https://12factor.net/config)