"""
Logging configuration and utilities for Excel Power Query Extractor.

This module provides structured logging setup with support for multiple outputs,
log rotation, and performance monitoring integration.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import structlog


def setup_logging(config: Optional[Dict[str, Any]] = None) -> None:
    """
    Set up structured logging for the application.
    
    Args:
        config: Logging configuration dictionary
    """
    if config is None:
        config = {}
    
    # Default configuration
    log_level = config.get("level", "INFO").upper()
    log_format = config.get("format", "json")
    file_enabled = config.get("file_enabled", True)
    file_path = config.get("file_path", "logs/excel_pq_extractor.log")
    max_file_size_mb = config.get("max_file_size_mb", 10)
    backup_count = config.get("backup_count", 5)
    
    # Configure standard library logging
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(message)s",
        stream=sys.stdout,
    )
    
    # Create logs directory if it doesn't exist
    if file_enabled:
        log_file_path = Path(file_path)
        log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure processors based on format
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if log_format.lower() == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(
            structlog.dev.ConsoleRenderer(
                colors=sys.stdout.isatty(),
                exception_formatter=structlog.dev.plain_traceback,
            )
        )
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Set up file logging if enabled
    if file_enabled:
        root_logger = logging.getLogger()
        
        # Remove existing handlers to avoid duplicates
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level))
        root_logger.addHandler(console_handler)
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            filename=file_path,
            maxBytes=max_file_size_mb * 1024 * 1024,
            backupCount=backup_count,
            encoding="utf-8",
        )
        file_handler.setLevel(getattr(logging, log_level))
        root_logger.addHandler(file_handler)
    
    # Log configuration
    logger = get_logger(__name__)
    logger.info(
        "Logging configured",
        level=log_level,
        format=log_format,
        file_enabled=file_enabled,
        file_path=file_path if file_enabled else None,
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured structlog logger
    """
    return structlog.get_logger(name)


class LoggingContext:
    """
    Context manager for adding structured logging context.
    
    Example:
        with LoggingContext(operation="file_processing", file_id="123"):
            logger.info("Processing started")
    """
    
    def __init__(self, **context):
        """
        Initialize logging context.
        
        Args:
            **context: Context key-value pairs
        """
        self.context = context
        self.logger = structlog.get_logger()
    
    def __enter__(self):
        """Enter context and bind context variables."""
        self.bound_logger = self.logger.bind(**self.context)
        return self.bound_logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context."""
        pass


class PerformanceLogger:
    """
    Logger for performance metrics and monitoring.
    """
    
    def __init__(self, logger_name: str = "performance"):
        """
        Initialize performance logger.
        
        Args:
            logger_name: Name for the performance logger
        """
        self.logger = get_logger(logger_name)
    
    def log_operation_start(self, operation: str, **context) -> str:
        """
        Log the start of an operation.
        
        Args:
            operation: Operation name
            **context: Additional context
            
        Returns:
            Operation ID for correlation
        """
        import uuid
        operation_id = str(uuid.uuid4())
        
        self.logger.info(
            "Operation started",
            operation=operation,
            operation_id=operation_id,
            **context
        )
        
        return operation_id
    
    def log_operation_end(
        self,
        operation: str,
        operation_id: str,
        duration_seconds: float,
        success: bool = True,
        **context
    ) -> None:
        """
        Log the end of an operation.
        
        Args:
            operation: Operation name
            operation_id: Operation ID from start
            duration_seconds: Operation duration
            success: Whether operation succeeded
            **context: Additional context
        """
        self.logger.info(
            "Operation completed",
            operation=operation,
            operation_id=operation_id,
            duration_seconds=duration_seconds,
            success=success,
            **context
        )
    
    def log_metric(self, metric_name: str, value: float, unit: str = "", **context) -> None:
        """
        Log a performance metric.
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Unit of measurement
            **context: Additional context
        """
        self.logger.info(
            "Performance metric",
            metric_name=metric_name,
            value=value,
            unit=unit,
            **context
        )


class AuditLogger:
    """
    Logger for security and audit events.
    """
    
    def __init__(self, logger_name: str = "audit"):
        """
        Initialize audit logger.
        
        Args:
            logger_name: Name for the audit logger
        """
        self.logger = get_logger(logger_name)
    
    def log_file_access(
        self,
        file_path: str,
        operation: str,
        user_id: Optional[str] = None,
        success: bool = True,
        **context
    ) -> None:
        """
        Log file access event.
        
        Args:
            file_path: Path to accessed file
            operation: Type of operation (read, write, delete, etc.)
            user_id: User performing the operation
            success: Whether operation succeeded
            **context: Additional context
        """
        self.logger.info(
            "File access",
            event_type="file_access",
            file_path=file_path,
            operation=operation,
            user_id=user_id,
            success=success,
            **context
        )
    
    def log_security_event(
        self,
        event_type: str,
        severity: str,
        description: str,
        user_id: Optional[str] = None,
        **context
    ) -> None:
        """
        Log security event.
        
        Args:
            event_type: Type of security event
            severity: Event severity (low, medium, high, critical)
            description: Event description
            user_id: User associated with event
            **context: Additional context
        """
        self.logger.warning(
            "Security event",
            event_type="security",
            security_event_type=event_type,
            severity=severity,
            description=description,
            user_id=user_id,
            **context
        )
    
    def log_configuration_change(
        self,
        config_key: str,
        old_value: Any,
        new_value: Any,
        user_id: Optional[str] = None,
        **context
    ) -> None:
        """
        Log configuration change.
        
        Args:
            config_key: Configuration key that changed
            old_value: Previous value
            new_value: New value
            user_id: User making the change
            **context: Additional context
        """
        self.logger.info(
            "Configuration change",
            event_type="config_change",
            config_key=config_key,
            old_value=str(old_value),
            new_value=str(new_value),
            user_id=user_id,
            **context
        )


def configure_third_party_logging() -> None:
    """Configure logging for third-party libraries."""
    # Reduce verbosity of third-party libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    
    # Excel-related libraries
    logging.getLogger("openpyxl").setLevel(logging.WARNING)
    logging.getLogger("xlwings").setLevel(logging.WARNING)
    
    # Parsing libraries
    logging.getLogger("lark").setLevel(logging.WARNING)
    
    # Web framework libraries
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("fastapi").setLevel(logging.INFO)


# Initialize third-party logging configuration
configure_third_party_logging()