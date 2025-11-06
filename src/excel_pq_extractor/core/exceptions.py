"""
Custom exception classes for Excel Power Query Extractor.

This module defines all custom exceptions used throughout the application
to provide clear error handling and debugging information.
"""

from typing import Any, Dict, Optional


class ExcelPQExtractorError(Exception):
    """Base exception class for all Excel PQ Extractor errors."""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
    
    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class FileValidationError(ExcelPQExtractorError):
    """Raised when file validation fails."""

    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        validation_errors: Optional[list] = None
    ):
        super().__init__(message, "FILE_VALIDATION_ERROR")
        self.file_path = file_path
        self.validation_errors = validation_errors or []


# Alias for compatibility
ValidationError = FileValidationError


class ExtractionError(ExcelPQExtractorError):
    """Raised when Excel data extraction fails."""
    
    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        extraction_stage: Optional[str] = None
    ):
        super().__init__(message, "EXTRACTION_ERROR")
        self.file_path = file_path
        self.extraction_stage = extraction_stage


class ParsingError(ExcelPQExtractorError):
    """Raised when M code parsing fails."""
    
    def __init__(
        self,
        message: str,
        m_code: Optional[str] = None,
        line_number: Optional[int] = None,
        column_number: Optional[int] = None
    ):
        super().__init__(message, "PARSING_ERROR")
        self.m_code = m_code
        self.line_number = line_number
        self.column_number = column_number


class DependencyAnalysisError(ExcelPQExtractorError):
    """Raised when dependency analysis fails."""
    
    def __init__(
        self,
        message: str,
        query_name: Optional[str] = None,
        analysis_stage: Optional[str] = None
    ):
        super().__init__(message, "DEPENDENCY_ANALYSIS_ERROR")
        self.query_name = query_name
        self.analysis_stage = analysis_stage


class SecurityScanError(ExcelPQExtractorError):
    """Raised when security scanning fails."""
    
    def __init__(
        self,
        message: str,
        scan_type: Optional[str] = None,
        pattern_id: Optional[str] = None
    ):
        super().__init__(message, "SECURITY_SCAN_ERROR")
        self.scan_type = scan_type
        self.pattern_id = pattern_id


class ReportGenerationError(ExcelPQExtractorError):
    """Raised when report generation fails."""
    
    def __init__(
        self,
        message: str,
        report_format: Optional[str] = None,
        generation_stage: Optional[str] = None
    ):
        super().__init__(message, "REPORT_GENERATION_ERROR")
        self.report_format = report_format
        self.generation_stage = generation_stage


class ConfigurationError(ExcelPQExtractorError):
    """Raised when configuration is invalid or missing."""
    
    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
        config_file: Optional[str] = None
    ):
        super().__init__(message, "CONFIGURATION_ERROR")
        self.config_key = config_key
        self.config_file = config_file


class MemoryError(ExcelPQExtractorError):
    """Raised when memory limits are exceeded."""
    
    def __init__(
        self,
        message: str,
        memory_used_mb: Optional[float] = None,
        memory_limit_mb: Optional[float] = None
    ):
        super().__init__(message, "MEMORY_ERROR")
        self.memory_used_mb = memory_used_mb
        self.memory_limit_mb = memory_limit_mb


class TimeoutError(ExcelPQExtractorError):
    """Raised when operations exceed time limits."""
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        timeout_seconds: Optional[int] = None
    ):
        super().__init__(message, "TIMEOUT_ERROR")
        self.operation = operation
        self.timeout_seconds = timeout_seconds


class PluginError(ExcelPQExtractorError):
    """Raised when plugin operations fail."""
    
    def __init__(
        self,
        message: str,
        plugin_name: Optional[str] = None,
        plugin_operation: Optional[str] = None
    ):
        super().__init__(message, "PLUGIN_ERROR")
        self.plugin_name = plugin_name
        self.plugin_operation = plugin_operation


class CacheError(ExcelPQExtractorError):
    """Raised when cache operations fail."""
    
    def __init__(
        self,
        message: str,
        cache_key: Optional[str] = None,
        cache_operation: Optional[str] = None
    ):
        super().__init__(message, "CACHE_ERROR")
        self.cache_key = cache_key
        self.cache_operation = cache_operation


class AuthenticationError(ExcelPQExtractorError):
    """Raised when authentication fails."""
    
    def __init__(
        self,
        message: str,
        user_id: Optional[str] = None,
        auth_method: Optional[str] = None
    ):
        super().__init__(message, "AUTHENTICATION_ERROR")
        self.user_id = user_id
        self.auth_method = auth_method


class AuthorizationError(ExcelPQExtractorError):
    """Raised when authorization fails."""
    
    def __init__(
        self,
        message: str,
        user_id: Optional[str] = None,
        required_permission: Optional[str] = None
    ):
        super().__init__(message, "AUTHORIZATION_ERROR")
        self.user_id = user_id
        self.required_permission = required_permission


class FileRestrictionError(ExcelPQExtractorError):
    """Raised when file access is restricted by mode or policy."""
    
    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        restriction_type: Optional[str] = None
    ):
        super().__init__(message, "FILE_RESTRICTION_ERROR")
        self.file_path = file_path
        self.restriction_type = restriction_type