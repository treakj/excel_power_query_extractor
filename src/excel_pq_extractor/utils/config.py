"""
Configuration management for Excel Power Query Extractor.

This module provides hierarchical configuration management with support for
environment-specific overrides, validation, and dynamic reloading.
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog

from ..core.exceptions import ConfigurationError


logger = structlog.get_logger(__name__)


class ConfigurationManager:
    """
    Manages application configuration with hierarchical loading and validation.
    
    Supports loading configuration from multiple sources with precedence:
    1. Environment variables
    2. Environment-specific config files
    3. Default configuration file
    4. Built-in defaults
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = config_dir or Path("config")
        self.environment = os.getenv("EXCEL_PQ_ENV", "development")
        self._config: Dict[str, Any] = {}
        self._initialized = False
        
        # Built-in default configuration
        self._defaults = {
            "application": {
                "name": "Excel Power Query Extractor",
                "version": "1.0.0",
                "environment": self.environment,
            },
            "processing": {
                "max_file_size_mb": 50,
                "max_memory_mb": 2048,
                "timeout_seconds": 1800,
                "concurrent_files": 5,
                "enable_streaming": True,
                "chunk_size_mb": 10,
            },
            "excel": {
                "supported_formats": [".xlsx", ".xlsm", ".xlsb"],
                "use_com_integration": True,
                "fallback_to_openpyxl": True,
                "enable_macro_detection": True,
            },
            "security": {
                "scan_enabled": True,
                "credential_patterns_file": "patterns/credentials.yaml",
                "risk_thresholds": {
                    "low": 0.3,
                    "medium": 0.6,
                    "high": 0.8,
                },
                "enable_audit_logging": True,
            },
            "caching": {
                "enabled": True,
                "cache_dir": ".cache",
                "max_size_mb": 500,
                "ttl_hours": 24,
                "cleanup_interval_hours": 6,
            },
            "logging": {
                "level": "INFO",
                "format": "json",
                "file_enabled": True,
                "file_path": "logs/excel_pq_extractor.log",
                "max_file_size_mb": 10,
                "backup_count": 5,
            },
            "reporting": {
                "supported_formats": ["json", "html", "excel", "csv"],
                "default_format": "json",
                "template_dir": "templates/reports",
                "output_dir": "output",
            },
            "performance": {
                "enable_monitoring": True,
                "metrics_collection_interval": 30,
                "memory_warning_threshold": 0.8,
                "memory_critical_threshold": 0.9,
            },
        }
    
    async def initialize(self, environment: Optional[str] = None) -> None:
        """
        Initialize configuration by loading from all sources.
        
        Args:
            environment: Override environment name
        """
        if self._initialized:
            return
        
        if environment:
            self.environment = environment
        
        logger.info("Initializing configuration", environment=self.environment)
        
        try:
            # Start with defaults
            self._config = self._deep_copy_dict(self._defaults)
            
            # Load default configuration file
            await self._load_config_file("default.yaml")
            
            # Load environment-specific configuration
            env_config_file = f"{self.environment}.yaml"
            await self._load_config_file(env_config_file, required=False)
            
            # Apply environment variable overrides
            self._apply_env_overrides()
            
            # Validate configuration
            validation_errors = self._validate_config()
            if validation_errors:
                raise ConfigurationError(
                    f"Configuration validation failed: {'; '.join(validation_errors)}"
                )
            
            self._initialized = True
            logger.info("Configuration initialized successfully")
            
        except Exception as e:
            logger.error("Configuration initialization failed", error=str(e))
            raise ConfigurationError(f"Failed to initialize configuration: {e}")
    
    async def reload(self) -> None:
        """Reload configuration from all sources."""
        logger.info("Reloading configuration")
        self._initialized = False
        await self.initialize()
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated key.
        
        Args:
            key: Configuration key (e.g., "processing.max_file_size_mb")
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        if not self._initialized:
            raise ConfigurationError("Configuration not initialized")
        
        keys = key.split(".")
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value by dot-separated key.
        
        Args:
            key: Configuration key
            value: Value to set
        """
        if not self._initialized:
            raise ConfigurationError("Configuration not initialized")
        
        keys = key.split(".")
        config = self._config
        
        # Navigate to parent dictionary
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
    
    def has_section(self, section: str) -> bool:
        """
        Check if configuration section exists.
        
        Args:
            section: Section name
            
        Returns:
            True if section exists
        """
        return section in self._config
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        Get entire configuration section.
        
        Args:
            section: Section name
            
        Returns:
            Section dictionary
        """
        return self._config.get(section, {})
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get complete configuration dictionary.
        
        Returns:
            Complete configuration
        """
        return self._deep_copy_dict(self._config)
    
    async def _load_config_file(self, filename: str, required: bool = True) -> None:
        """
        Load configuration from YAML file.
        
        Args:
            filename: Configuration file name
            required: Whether file is required to exist
        """
        config_path = self.config_dir / filename
        
        if not config_path.exists():
            if required:
                raise ConfigurationError(f"Required configuration file not found: {config_path}")
            else:
                logger.debug("Optional configuration file not found", file=str(config_path))
                return
        
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                file_config = yaml.safe_load(f) or {}
            
            # Merge with existing configuration
            self._config = self._deep_merge_dicts(self._config, file_config)
            
            logger.debug("Loaded configuration file", file=str(config_path))
            
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration file {config_path}: {e}")
    
    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides."""
        env_prefix = "EXCEL_PQ_"
        
        for env_var, value in os.environ.items():
            if env_var.startswith(env_prefix):
                # Convert environment variable to config key
                config_key = env_var[len(env_prefix):].lower().replace("_", ".")
                
                # Try to parse as appropriate type
                parsed_value = self._parse_env_value(value)
                
                # Set in configuration
                try:
                    self.set(config_key, parsed_value)
                    logger.debug("Applied environment override", key=config_key, value=parsed_value)
                except Exception as e:
                    logger.warning("Failed to apply environment override", key=config_key, error=str(e))
    
    def _parse_env_value(self, value: str) -> Any:
        """
        Parse environment variable value to appropriate type.
        
        Args:
            value: String value from environment
            
        Returns:
            Parsed value
        """
        # Try boolean
        if value.lower() in ("true", "false"):
            return value.lower() == "true"
        
        # Try integer
        try:
            return int(value)
        except ValueError:
            pass
        
        # Try float
        try:
            return float(value)
        except ValueError:
            pass
        
        # Return as string
        return value
    
    def _validate_config(self) -> List[str]:
        """
        Validate configuration values.
        
        Returns:
            List of validation errors
        """
        errors = []
        
        # Validate processing configuration
        processing = self._config.get("processing", {})
        
        if processing.get("max_file_size_mb", 0) <= 0:
            errors.append("processing.max_file_size_mb must be positive")
        
        if processing.get("max_memory_mb", 0) <= 0:
            errors.append("processing.max_memory_mb must be positive")
        
        if processing.get("timeout_seconds", 0) <= 0:
            errors.append("processing.timeout_seconds must be positive")
        
        if processing.get("concurrent_files", 0) <= 0:
            errors.append("processing.concurrent_files must be positive")
        
        # Validate security configuration
        security = self._config.get("security", {})
        thresholds = security.get("risk_thresholds", {})
        
        for threshold_name, threshold_value in thresholds.items():
            if not isinstance(threshold_value, (int, float)) or not (0 <= threshold_value <= 1):
                errors.append(f"security.risk_thresholds.{threshold_name} must be between 0 and 1")
        
        # Validate caching configuration
        caching = self._config.get("caching", {})
        
        if caching.get("max_size_mb", 0) <= 0:
            errors.append("caching.max_size_mb must be positive")
        
        if caching.get("ttl_hours", 0) <= 0:
            errors.append("caching.ttl_hours must be positive")
        
        return errors
    
    def _deep_merge_dicts(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """
        Deep merge two dictionaries.
        
        Args:
            base: Base dictionary
            override: Override dictionary
            
        Returns:
            Merged dictionary
        """
        result = self._deep_copy_dict(base)
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge_dicts(result[key], value)
            else:
                result[key] = self._deep_copy_dict(value) if isinstance(value, dict) else value
        
        return result
    
    def _deep_copy_dict(self, d: Any) -> Any:
        """
        Deep copy a dictionary or other value.
        
        Args:
            d: Value to copy
            
        Returns:
            Deep copy of value
        """
        if isinstance(d, dict):
            return {k: self._deep_copy_dict(v) for k, v in d.items()}
        elif isinstance(d, list):
            return [self._deep_copy_dict(item) for item in d]
        else:
            return d