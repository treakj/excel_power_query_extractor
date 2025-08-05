# Configuration Guide

This guide provides comprehensive information about configuring Excel Power Query Extractor. It covers configuration sources, file formats, environment variables, and best practices for different deployment scenarios.

## Table of Contents

1. [Configuration Overview](#configuration-overview)
2. [Configuration Sources](#configuration-sources)
3. [Configuration File Format](#configuration-file-format)
4. [Environment Variables](#environment-variables)
5. [Configuration Sections](#configuration-sections)
6. [Security Configuration](#security-configuration)
7. [Performance Tuning](#performance-tuning)
8. [Multi-Tenant Configuration](#multi-tenant-configuration)
9. [Backup and Recovery](#backup-and-recovery)
10. [Best Practices](#best-practices)

## Configuration Overview

Excel Power Query Extractor uses a hierarchical configuration system that allows settings to be defined at multiple levels. The configuration system follows this precedence order (highest to lowest):

1. **Environment Variables** - Highest precedence
2. **Environment-Specific Files** - Per-environment settings
3. **Default Configuration File** - Base settings
4. **Built-in Defaults** - Fallback values

This approach allows for flexible configuration management across different environments while maintaining consistent base settings.

## Configuration Sources

### Configuration Directory Structure

The default configuration directory structure:

```
config/
├── default.yaml          # Base configuration
├── development.yaml      # Development environment overrides
├── production.yaml       # Production environment overrides
├── testing.yaml          # Testing environment overrides
└── security/
    ├── security_config.yaml
    └── patterns/
        ├── credentials.yaml
        ├── vulnerabilities.yaml
        └── compliance.yaml
```

### Loading Configuration

Configuration is loaded automatically when the application starts:

```python
from excel_pq_extractor.utils.config import ConfigurationManager

# Initialize configuration manager
config_manager = ConfigurationManager()
await config_manager.initialize()

# Or specify environment
config_manager = ConfigurationManager()
await config_manager.initialize(environment="production")
```

### Configuration File Locations

1. **Default Location**: `./config/` relative to application directory
2. **Custom Location**: Specify with `--config` CLI option
3. **Environment Variable**: `EXCEL_PQ_CONFIG_DIR`

## Configuration File Format

### YAML Format

Configuration files use YAML format for readability and flexibility:

```yaml
# config/default.yaml
application:
  name: "Excel Power Query Extractor"
  version: "1.0.0"
  environment: "development"

processing:
  max_file_size_mb: 50
  max_memory_mb: 2048
  timeout_seconds: 1800
  concurrent_files: 5
  enable_streaming: true
  chunk_size_mb: 10

security:
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
```

### Configuration Validation

Configuration files are validated at startup:

```bash
# Validate configuration
excel-pq-extractor config validate

# Validate specific configuration file
excel-pq-extractor config validate --config-file /path/to/custom-config.yaml
```

## Environment Variables

### Environment Variable Format

Environment variables use the prefix `EXCEL_PQ_` followed by the configuration key with dots replaced by underscores:

```bash
# Set processing timeout
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Enable security scanning
export EXCEL_PQ_SECURITY_SCAN_ENABLED=true

# Set maximum file size
export EXCEL_PQ_PROCESSING_MAX_FILE_SIZE_MB=100
```

### Common Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `EXCEL_PQ_ENV` | Environment name | `development` |
| `EXCEL_PQ_CONFIG_DIR` | Configuration directory | `./config/` |
| `EXCEL_PQ_LOG_LEVEL` | Logging level | `INFO` |
| `EXCEL_PQ_PROCESSING_MAX_FILE_SIZE_MB` | Maximum file size | `50` |
| `EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS` | Processing timeout | `1800` |
| `EXCEL_PQ_SECURITY_SCAN_ENABLED` | Enable security scanning | `true` |

### Setting Environment Variables

#### Linux/macOS

```bash
# Set in current session
export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Set in .bashrc or .zshrc for persistence
echo 'export EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600' >> ~/.bashrc
```

#### Windows

```bash
# Set in current session
set EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS=3600

# Set permanently
setx EXCEL_PQ_PROCESSING_TIMEOUT_SECONDS 3600
```

## Configuration Sections

### Application Configuration

```yaml
application:
  name: "Excel Power Query Extractor"
  version: "1.0.0"
  environment: "production"
  description: "Extract, analyze, and document Power Query connections"
```

### Processing Configuration

```yaml
processing:
  # File processing limits
  max_file_size_mb: 50
  max_memory_mb: 2048
  timeout_seconds: 1800
  concurrent_files: 5
  
  # Performance settings
  enable_streaming: true
  chunk_size_mb: 10
  enable_parallel_processing: true
  
  # Retry settings
  max_retries: 3
  retry_delay_seconds: 1
```

### Excel Configuration

```yaml
excel:
  # Supported Excel file formats
  supported_formats:
    - ".xlsx"
    - ".xlsm" 
    - ".xlsb"
  
  # Excel processing options
  use_com_integration: true  # Windows only
  fallback_to_openpyxl: true
  enable_macro_detection: true
  validate_file_integrity: true
```

### Caching Configuration

```yaml
caching:
  # Cache configuration
  enabled: true
  cache_dir: ".cache"
  max_size_mb: 500
  ttl_hours: 24
  cleanup_interval_hours: 6
  
  # Cache levels
  l1_max_size_mb: 100  # Memory cache
  l2_max_size_mb: 400  # Disk cache
```

### Logging Configuration

```yaml
logging:
  # Logging configuration
  level: "INFO"
  format: "json"
  
  # File logging
  file_enabled: true
  file_path: "logs/excel_pq_extractor.log"
  max_file_size_mb: 10
  backup_count: 5
  
  # Console logging
  console_enabled: true
  console_format: "colored"
```

### Reporting Configuration

```yaml
reporting:
  # Report generation settings
  supported_formats:
    - "json"
    - "html"
    - "excel"
    - "csv"
  
  default_format: "json"
  template_dir: "templates/reports"
  output_dir: "output"
  
  # Report options
  include_charts: true
  include_visualizations: true
  compress_large_reports: true
```

### API Configuration

```yaml
api:
  # API server configuration
  host: "0.0.0.0"
  port: 8000
  workers: 1
  
  # API features
  enable_cors: true
  enable_compression: true
  max_request_size_mb: 100
  
  # Rate limiting
  enable_rate_limiting: false
  requests_per_minute: 60
```

### GUI Configuration

```yaml
gui:
  # GUI configuration
  theme: "system"  # system, light, dark
  window_size: "1200x800"
  remember_settings: true
  
  # GUI features
  enable_drag_drop: true
  show_progress_details: true
  auto_save_results: false
```

## Security Configuration

### Security Configuration File

```yaml
# config/security/security_config.yaml
security:
  # Security scanning configuration
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  
  # Risk assessment thresholds
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
  
  # Security features
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true
  
  # Compliance settings
  compliance_standards:
    - "GDPR"
    - "SOX"
    - "HIPAA"
```

### Credential Patterns

```yaml
# config/security/patterns/credentials.yaml
patterns:
  - pattern_id: "api_key"
    name: "API Key Pattern"
    regex_pattern: '["\'](?:api[_-]?key|access[_-]?token)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']'
    severity: "high"
    category: "credentials"
    description: "Detects API key patterns"
    recommendation: "Remove hardcoded API keys from M code"
  
  - pattern_id: "password"
    name: "Password Pattern"
    regex_pattern: '["\'](?:password|pwd)["\']\s*[:=]\s*["\'][^"\']{4,}["\']'
    severity: "high"
    category: "credentials"
    description: "Detects password patterns"
    recommendation: "Remove hardcoded passwords from M code"
```

### Security Configuration Management

```bash
# Validate security configuration
excel-pq-extractor security validate-config

# List available security patterns
excel-pq-extractor security list-patterns

# Validate specific patterns
excel-pq-extractor security validate-config --patterns-only
```

## Performance Tuning

### Memory Configuration

```yaml
processing:
  max_memory_mb: 2048  # Adjust based on available system memory
  concurrent_files: 5   # Number of files to process concurrently

caching:
  max_size_mb: 500     # Total cache size
  l1_max_size_mb: 100  # Memory cache size
  l2_max_size_mb: 400  # Disk cache size
```

### CPU Configuration

```yaml
processing:
  enable_parallel_processing: true
  concurrent_files: 5  # Adjust based on CPU cores

performance:
  enable_monitoring: true
  metrics_collection_interval: 30
  
  # Memory management
  memory_warning_threshold: 0.8
  memory_critical_threshold: 0.9
```

### I/O Configuration

```yaml
processing:
  enable_streaming: true
  chunk_size_mb: 10  # Adjust chunk size for optimal I/O

caching:
  cache_dir: "/fast-ssd/cache"  # Use fast storage for cache
```

### Performance Monitoring

```python
from excel_pq_extractor.utils.performance import PerformanceMonitor

# Enable performance monitoring
monitor = PerformanceMonitor()
monitor.start_monitoring()

# Get performance metrics
metrics = monitor.get_metrics()
print(f"Memory usage: {metrics.memory_peak} MB")
print(f"Processing time: {metrics.processing_time} seconds")
```

## Multi-Tenant Configuration

### Tenant-Specific Configuration

```yaml
# config/tenant1.yaml
tenant:
  name: "Tenant 1"
  id: "tenant1"
  
security:
  scan_enabled: true
  risk_thresholds:
    low: 0.2
    medium: 0.5
    high: 0.8

reporting:
  template_dir: "templates/tenant1"
  output_dir: "output/tenant1"
```

### Dynamic Configuration Loading

```python
from excel_pq_extractor.utils.config import ConfigurationManager

class TenantConfigurationManager:
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.base_config = ConfigurationManager()
    
    async def load_tenant_config(self):
        """Load tenant-specific configuration."""
        # Load base configuration
        await self.base_config.initialize()
        
        # Load tenant-specific configuration
        tenant_config_file = f"config/{self.tenant_id}.yaml"
        if os.path.exists(tenant_config_file):
            self.base_config.load_config_file(tenant_config_file)
        
        return self.base_config
```

### Configuration Isolation

```python
# Ensure tenant configuration isolation
class IsolatedConfigurationManager:
    def __init__(self):
        self.tenant_configs = {}
    
    def get_tenant_config(self, tenant_id: str):
        """Get isolated configuration for tenant."""
        if tenant_id not in self.tenant_configs:
            config_manager = ConfigurationManager()
            # Load tenant-specific settings
            config_manager.load_config_file(f"config/{tenant_id}.yaml")
            self.tenant_configs[tenant_id] = config_manager
        
        return self.tenant_configs[tenant_id]
```

## Backup and Recovery

### Configuration Backup

```bash
# Backup current configuration
cp -r config/ config.backup.$(date +%Y%m%d)

# Export configuration to file
excel-pq-extractor config show --all > config.export.$(date +%Y%m%d).yaml
```

### Configuration Recovery

```bash
# Restore configuration from backup
cp -r config.backup.20250101 config/

# Restore from exported configuration
excel-pq-extractor config set --config-file config.export.20250101.yaml
```

### Configuration Versioning

```bash
# Use version control for configuration
git add config/
git commit -m "Configuration update for production deployment"

# Tag releases
git tag -a v1.0.0 -m "Production release v1.0.0"
```

## Best Practices

### Configuration Management

1. **Use Environment Variables for Secrets**:
   ```bash
   # Store sensitive configuration in environment variables
   export EXCEL_PQ_SECURITY_ENCRYPTION_KEY="your-encryption-key"
   ```

2. **Separate Configuration by Environment**:
   ```yaml
   # config/development.yaml
   processing:
     max_file_size_mb: 10  # Smaller for development
     timeout_seconds: 300   # Shorter timeout for development
   ```

3. **Validate Configuration Changes**:
   ```bash
   # Always validate after configuration changes
   excel-pq-extractor config validate
   ```

### Security Best Practices

1. **Encrypt Sensitive Configuration**:
   ```yaml
   security:
     encrypt_sensitive_data: true
     encryption_key: ${ENCRYPTION_KEY}  # From environment variable
   ```

2. **Regular Security Configuration Updates**:
   ```bash
   # Update security patterns regularly
   excel-pq-extractor security validate-config
   ```

### Performance Best Practices

1. **Monitor Resource Usage**:
   ```python
   # Enable performance monitoring in production
   performance:
     enable_monitoring: true
     metrics_collection_interval: 30
   ```

2. **Optimize Based on Workload**:
   ```yaml
   # Adjust for batch processing workloads
   processing:
     concurrent_files: 10  # Higher concurrency for batch jobs
     max_memory_mb: 4096   # More memory for large batches
   ```

### Documentation Best Practices

1. **Document Configuration Changes**:
   ```yaml
   # config/default.yaml
   # Added 2025-01-15: Increased timeout for large files
   # Based on customer feedback from Tenant A
   processing:
     timeout_seconds: 3600
   ```

2. **Version Control Configuration**:
   ```bash
   # Track configuration changes with git
   git add config/
   git commit -m "Update security thresholds based on Q1 audit"
   ```

## Conclusion

This configuration guide provides a comprehensive overview of how to configure Excel Power Query Extractor for different environments and use cases. By following these guidelines, you can ensure optimal performance, security, and maintainability of your deployment.

For installation instructions, see the [Installation Guide](installation.md). For security considerations, see the [Security Guide](security.md).