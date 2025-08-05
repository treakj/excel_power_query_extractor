"""
Input validation module for Excel Power Query Extractor.

This module provides comprehensive validation for input files, processing options,
and configuration parameters to ensure data integrity and security.
"""

import hashlib
import os
from pathlib import Path
from typing import List, Optional

import structlog

from .exceptions import FileValidationError, ConfigurationError
from .models import FileInput, FileType, ProcessingOptions
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class InputValidator:
    """
    Validates input files and processing parameters.
    
    Performs comprehensive validation including file existence, format support,
    size limits, security checks, and configuration validation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize the input validator.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.supported_formats = [ft.value for ft in FileType]
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        self.max_file_size_bytes = self.max_file_size_mb * 1024 * 1024
    
    async def validate_file(
        self,
        file_path: Path,
        options: Optional[ProcessingOptions] = None
    ) -> FileInput:
        """
        Validate an input Excel file.
        
        Args:
            file_path: Path to the Excel file
            options: Processing options (optional)
            
        Returns:
            FileInput object with validated file information
            
        Raises:
            FileValidationError: If validation fails
        """
        validation_errors = []
        
        logger.debug("Validating input file", file_path=str(file_path))
        
        try:
            # Check file existence
            if not file_path.exists():
                validation_errors.append(f"File does not exist: {file_path}")
            
            # Check if it's a file (not directory)
            if file_path.exists() and not file_path.is_file():
                validation_errors.append(f"Path is not a file: {file_path}")
            
            # Check file extension
            file_extension = file_path.suffix.lower()
            if file_extension not in self.supported_formats:
                validation_errors.append(
                    f"Unsupported file format: {file_extension}. "
                    f"Supported formats: {', '.join(self.supported_formats)}"
                )
            
            # Check file size
            if file_path.exists():
                file_size = file_path.stat().st_size
                
                # Check against global limit
                if file_size > self.max_file_size_bytes:
                    validation_errors.append(
                        f"File size ({file_size / (1024*1024):.1f} MB) exceeds "
                        f"maximum allowed size ({self.max_file_size_mb} MB)"
                    )
                
                # Check against options limit if provided
                if options and hasattr(options, 'max_file_size_mb'):
                    options_max_bytes = options.max_file_size_mb * 1024 * 1024
                    if file_size > options_max_bytes:
                        validation_errors.append(
                            f"File size ({file_size / (1024*1024):.1f} MB) exceeds "
                            f"request limit ({options.max_file_size_mb} MB)"
                        )
            
            # Check file permissions
            if file_path.exists():
                if not os.access(file_path, os.R_OK):
                    validation_errors.append(f"File is not readable: {file_path}")
            
            # If there are validation errors, raise exception
            if validation_errors:
                raise FileValidationError(
                    f"File validation failed: {'; '.join(validation_errors)}",
                    file_path=str(file_path),
                    validation_errors=validation_errors
                )
            
            # Calculate file checksum for caching and integrity
            checksum = await self._calculate_file_checksum(file_path)
            
            # Create FileInput object
            file_input = FileInput(
                file_path=file_path,
                file_size=file_path.stat().st_size,
                file_type=file_extension,
                checksum=checksum,
                timestamp=file_path.stat().st_mtime
            )
            
            logger.debug(
                "File validation successful",
                file_path=str(file_path),
                file_size_mb=file_input.file_size / (1024*1024),
                file_type=file_input.file_type,
                checksum=checksum[:8]  # Log first 8 chars of checksum
            )
            
            return file_input
            
        except FileValidationError:
            raise
        except Exception as e:
            logger.error("Unexpected error during file validation", error=str(e))
            raise FileValidationError(f"Validation error: {e}", file_path=str(file_path))
    
    async def validate_batch_files(
        self,
        file_paths: List[Path],
        options: Optional[ProcessingOptions] = None
    ) -> List[FileInput]:
        """
        Validate multiple input files.
        
        Args:
            file_paths: List of file paths to validate
            options: Processing options (optional)
            
        Returns:
            List of validated FileInput objects
            
        Raises:
            FileValidationError: If any validation fails
        """
        logger.debug("Validating batch files", file_count=len(file_paths))
        
        validated_files = []
        validation_errors = []
        
        for file_path in file_paths:
            try:
                file_input = await self.validate_file(file_path, options)
                validated_files.append(file_input)
            except FileValidationError as e:
                validation_errors.extend(e.validation_errors)
        
        if validation_errors:
            raise FileValidationError(
                f"Batch validation failed: {len(validation_errors)} errors",
                validation_errors=validation_errors
            )
        
        logger.debug("Batch file validation successful", validated_count=len(validated_files))
        return validated_files
    
    def validate_processing_options(self, options: ProcessingOptions) -> List[str]:
        """
        Validate processing options.
        
        Args:
            options: Processing options to validate
            
        Returns:
            List of validation warnings (empty if all valid)
        """
        warnings = []
        
        # Validate file size limits
        if options.max_file_size_mb > self.max_file_size_mb:
            warnings.append(
                f"Requested file size limit ({options.max_file_size_mb} MB) "
                f"exceeds system maximum ({self.max_file_size_mb} MB)"
            )
        
        # Validate timeout
        max_timeout = self.config.get("processing.max_timeout_seconds", 3600)
        if options.timeout_seconds > max_timeout:
            warnings.append(
                f"Requested timeout ({options.timeout_seconds}s) "
                f"exceeds system maximum ({max_timeout}s)"
            )
        
        # Validate output formats
        supported_formats = self.config.get("reporting.supported_formats", ["json", "html", "excel"])
        for fmt in options.output_formats:
            if fmt not in supported_formats:
                warnings.append(f"Unsupported output format: {fmt}")
        
        return warnings
    
    def validate_configuration(self) -> List[str]:
        """
        Validate system configuration.
        
        Returns:
            List of configuration issues (empty if all valid)
        """
        issues = []
        
        try:
            # Check required configuration sections
            required_sections = [
                "application",
                "processing",
                "excel",
                "security"
            ]
            
            for section in required_sections:
                if not self.config.has_section(section):
                    issues.append(f"Missing required configuration section: {section}")
            
            # Validate processing configuration
            processing_config = self.config.get("processing", {})
            
            if "max_file_size_mb" not in processing_config:
                issues.append("Missing processing.max_file_size_mb configuration")
            elif processing_config["max_file_size_mb"] <= 0:
                issues.append("processing.max_file_size_mb must be positive")
            
            if "max_memory_mb" not in processing_config:
                issues.append("Missing processing.max_memory_mb configuration")
            elif processing_config["max_memory_mb"] <= 0:
                issues.append("processing.max_memory_mb must be positive")
            
            # Validate Excel configuration
            excel_config = self.config.get("excel", {})
            
            if "supported_formats" not in excel_config:
                issues.append("Missing excel.supported_formats configuration")
            
            # Validate security configuration
            security_config = self.config.get("security", {})
            
            if "scan_enabled" not in security_config:
                issues.append("Missing security.scan_enabled configuration")
            
        except Exception as e:
            issues.append(f"Configuration validation error: {e}")
        
        return issues
    
    async def _calculate_file_checksum(self, file_path: Path) -> str:
        """
        Calculate SHA-256 checksum of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Hexadecimal checksum string
        """
        sha256_hash = hashlib.sha256()
        
        try:
            with open(file_path, "rb") as f:
                # Read file in chunks to handle large files
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            return sha256_hash.hexdigest()
            
        except Exception as e:
            logger.error("Failed to calculate file checksum", file_path=str(file_path), error=str(e))
            raise FileValidationError(f"Checksum calculation failed: {e}", file_path=str(file_path))
    
    def is_file_supported(self, file_path: Path) -> bool:
        """
        Check if a file format is supported.
        
        Args:
            file_path: Path to check
            
        Returns:
            True if file format is supported
        """
        return file_path.suffix.lower() in self.supported_formats
    
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported file formats.
        
        Returns:
            List of supported file extensions
        """
        return self.supported_formats.copy()