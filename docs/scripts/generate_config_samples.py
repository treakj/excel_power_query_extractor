#!/usr/bin/env python3
"""
Generate sample configuration files for documentation.

This script creates sample configuration files for different environments
and use cases to be included in the documentation.
"""

import os
import yaml
from pathlib import Path


def create_sample_configs():
    """Create sample configuration files."""
    
    # Ensure output directory exists
    output_dir = Path("_static/generated")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Development configuration
    dev_config = {
        "application": {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0",
            "environment": "development",
            "debug_mode": True
        },
        "processing": {
            "max_file_size_mb": 25,
            "timeout_seconds": 900,
            "concurrent_files": 2
        },
        "logging": {
            "level": "DEBUG",
            "console_enabled": True,
            "console_format": "colored",
            "file_enabled": True
        },
        "caching": {
            "enabled": True,
            "ttl_hours": 1,
            "max_size_mb": 100
        },
        "security": {
            "scan_enabled": True,
            "enable_audit_logging": False
        }
    }
    
    # Production configuration
    prod_config = {
        "application": {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0",
            "environment": "production",
            "debug_mode": False
        },
        "processing": {
            "max_file_size_mb": 100,
            "timeout_seconds": 3600,
            "concurrent_files": 10
        },
        "logging": {
            "level": "WARNING",
            "console_enabled": False,
            "file_enabled": True,
            "max_file_size_mb": 50,
            "backup_count": 10
        },
        "caching": {
            "enabled": True,
            "ttl_hours": 48,
            "max_size_mb": 1000
        },
        "security": {
            "scan_enabled": True,
            "enable_audit_logging": True,
            "encrypt_sensitive_data": True
        },
        "performance": {
            "enable_monitoring": True,
            "adaptive_tuning_enabled": True
        }
    }
    
    # High-security configuration
    security_config = {
        "application": {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0",
            "environment": "production"
        },
        "security": {
            "scan_enabled": True,
            "enable_audit_logging": True,
            "encrypt_sensitive_data": True,
            "sanitize_output": True,
            "enable_gdpr_checks": True,
            "enable_hipaa_checks": True,
            "enable_sox_checks": True,
            "risk_thresholds": {
                "low": 0.1,
                "medium": 0.3,
                "high": 0.5
            },
            "enable_anomaly_detection": True,
            "anomaly_sensitivity": 0.9,
            "quarantine_suspicious_files": True
        },
        "logging": {
            "level": "INFO",
            "audit_enabled": True,
            "audit_events": [
                "file_processed",
                "security_scan",
                "configuration_changed",
                "user_action",
                "api_access",
                "authentication"
            ]
        },
        "api": {
            "enable_authentication": True,
            "auth_method": "oauth2",
            "enable_rate_limiting": True,
            "requests_per_minute": 30
        }
    }
    
    # Performance-optimized configuration
    performance_config = {
        "application": {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0",
            "environment": "production"
        },
        "processing": {
            "max_file_size_mb": 200,
            "max_memory_mb": 4096,
            "concurrent_files": 20,
            "enable_parallel_processing": True
        },
        "caching": {
            "enabled": True,
            "max_size_mb": 2000,
            "l1_max_size_mb": 500,
            "l2_max_size_mb": 1500,
            "l2_compression": True
        },
        "performance": {
            "enable_monitoring": True,
            "adaptive_tuning_enabled": True,
            "enable_query_optimization": True,
            "enable_dependency_caching": True,
            "enable_parallel_extraction": True
        },
        "excel": {
            "use_com_integration": True,
            "fallback_to_openpyxl": True,
            "ignore_calculation_errors": True
        }
    }
    
    # Docker configuration
    docker_config = {
        "application": {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0",
            "environment": "production"
        },
        "processing": {
            "max_file_size_mb": 100,
            "timeout_seconds": 3600,
            "concurrent_files": 5
        },
        "logging": {
            "level": "INFO",
            "console_enabled": True,
            "file_enabled": False,
            "format": "json"
        },
        "caching": {
            "enabled": True,
            "cache_dir": "/app/cache",
            "max_size_mb": 500
        },
        "api": {
            "host": "0.0.0.0",
            "port": 8000,
            "enable_cors": True
        },
        "reporting": {
            "output_dir": "/app/output"
        }
    }
    
    # Save configuration files
    configs = {
        "development.yaml": dev_config,
        "production.yaml": prod_config,
        "high-security.yaml": security_config,
        "performance.yaml": performance_config,
        "docker.yaml": docker_config
    }
    
    for filename, config in configs.items():
        output_path = output_dir / filename
        with open(output_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False, indent=2)
        print(f"Generated: {output_path}")
    
    # Generate environment variable examples
    env_examples = {
        "development.env": [
            "# Development Environment Variables",
            "EXCEL_PQ_ENV=development",
            "EXCEL_PQ_LOG_LEVEL=DEBUG",
            "EXCEL_PQ_MAX_FILE_SIZE_MB=25",
            "EXCEL_PQ_TIMEOUT_SECONDS=900",
            "EXCEL_PQ_CACHE_ENABLED=true",
            "EXCEL_PQ_SECURITY_SCAN_ENABLED=true"
        ],
        "production.env": [
            "# Production Environment Variables",
            "EXCEL_PQ_ENV=production",
            "EXCEL_PQ_LOG_LEVEL=WARNING",
            "EXCEL_PQ_MAX_FILE_SIZE_MB=100",
            "EXCEL_PQ_TIMEOUT_SECONDS=3600",
            "EXCEL_PQ_CONCURRENT_FILES=10",
            "EXCEL_PQ_CACHE_ENABLED=true",
            "EXCEL_PQ_SECURITY_SCAN_ENABLED=true",
            "EXCEL_PQ_AUDIT_LOGGING_ENABLED=true"
        ],
        "docker.env": [
            "# Docker Environment Variables",
            "EXCEL_PQ_ENV=production",
            "EXCEL_PQ_LOG_LEVEL=INFO",
            "EXCEL_PQ_LOG_FORMAT=json",
            "EXCEL_PQ_API_HOST=0.0.0.0",
            "EXCEL_PQ_API_PORT=8000",
            "EXCEL_PQ_CACHE_DIR=/app/cache",
            "EXCEL_PQ_OUTPUT_DIR=/app/output"
        ]
    }
    
    for filename, lines in env_examples.items():
        output_path = output_dir / filename
        with open(output_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        print(f"Generated: {output_path}")


if __name__ == "__main__":
    create_sample_configs()
    print("Configuration samples generated successfully!")