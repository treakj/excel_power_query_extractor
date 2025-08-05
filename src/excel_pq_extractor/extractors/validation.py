"""
File validation and error handling for Excel Power Query Extractor.

This module provides comprehensive validation capabilities for Excel files,
including format validation, corruption detection, and security checks.
"""

import asyncio
import mimetypes
import os
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import structlog

from ..core.exceptions import FileValidationError, ExtractionError
from ..core.models import FileType
from ..utils.config import ConfigurationManager
from ..utils.file_utils import FileUtils
from ..utils.logging import get_logger
from ..utils.memory import get_memory_manager

logger = get_logger(__name__)


class FileValidator:
    """
    Comprehensive file validator for Excel files.
    
    Provides validation for file format, integrity, security,
    and compatibility with extraction processes.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize file validator.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        
        # Configuration settings
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        self.enable_security_checks = config_manager.get("security.scan_enabled", True)
        self.enable_integrity_checks = config_manager.get("validation.enable_integrity_checks", True)
        self.enable_format_validation = config_manager.get("validation.enable_format_validation", True)
        
        # Supported formats and their characteristics
        self.supported_formats = {
            FileType.XLSX.value: {
                'mime_types': [
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ],
                'magic_bytes': [b'PK\x03\x04'],  # ZIP signature
                'required_files': [
                    'xl/workbook.xml',
                    '[Content_Types].xml',
                    '_rels/.rels'
                ],
                'max_size_mb': self.max_file_size_mb
            },
            FileType.XLSM.value: {
                'mime_types': [
                    'application/vnd.ms-excel.sheet.macroEnabled.12'
                ],
                'magic_bytes': [b'PK\x03\x04'],  # ZIP signature
                'required_files': [
                    'xl/workbook.xml',
                    '[Content_Types].xml',
                    '_rels/.rels'
                ],
                'max_size_mb': self.max_file_size_mb
            },
            FileType.XLSB.value: {
                'mime_types': [
                    'application/vnd.ms-excel.sheet.binary.macroEnabled.12'
                ],
                'magic_bytes': [b'PK\x03\x04'],  # ZIP signature
                'required_files': [
                    'xl/workbook.bin',
                    '[Content_Types].xml',
                    '_rels/.rels'
                ],
                'max_size_mb': self.max_file_size_mb
            }
        }
        
        # Security patterns to check for
        self.security_patterns = [
            b'<script',
            b'javascript:',
            b'vbscript:',
            b'ActiveXObject',
            b'eval(',
            b'document.write'
        ]
    
    async def validate_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Perform comprehensive file validation.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Dictionary with validation results
            
        Raises:
            FileValidationError: If validation fails
        """
        logger.debug("Starting file validation", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("file_validation"):
            validation_results = {
                'file_path': str(file_path),
                'is_valid': False,
                'validation_errors': [],
                'validation_warnings': [],
                'file_info': {},
                'format_validation': {},
                'integrity_validation': {},
                'security_validation': {},
                'compatibility_validation': {}
            }
            
            try:
                # Basic file existence and accessibility
                basic_validation = await self._validate_basic_file_properties(file_path)
                validation_results['file_info'] = basic_validation
                
                if not basic_validation['exists']:
                    validation_results['validation_errors'].append("File does not exist")
                    return validation_results
                
                if not basic_validation['readable']:
                    validation_results['validation_errors'].append("File is not readable")
                    return validation_results
                
                # File format validation
                if self.enable_format_validation:
                    format_validation = await self._validate_file_format(file_path)
                    validation_results['format_validation'] = format_validation
                    
                    if not format_validation['is_valid_format']:
                        validation_results['validation_errors'].extend(
                            format_validation.get('errors', [])
                        )
                
                # File integrity validation
                if self.enable_integrity_checks:
                    integrity_validation = await self._validate_file_integrity(file_path)
                    validation_results['integrity_validation'] = integrity_validation
                    
                    if not integrity_validation['is_intact']:
                        validation_results['validation_errors'].extend(
                            integrity_validation.get('errors', [])
                        )
                
                # Security validation
                if self.enable_security_checks:
                    security_validation = await self._validate_file_security(file_path)
                    validation_results['security_validation'] = security_validation
                    
                    if not security_validation['is_safe']:
                        validation_results['validation_errors'].extend(
                            security_validation.get('errors', [])
                        )
                        validation_results['validation_warnings'].extend(
                            security_validation.get('warnings', [])
                        )
                
                # Compatibility validation
                compatibility_validation = await self._validate_compatibility(file_path)
                validation_results['compatibility_validation'] = compatibility_validation
                
                if not compatibility_validation['is_compatible']:
                    validation_results['validation_warnings'].extend(
                        compatibility_validation.get('warnings', [])
                    )
                
                # Overall validation result
                validation_results['is_valid'] = len(validation_results['validation_errors']) == 0
                
                if validation_results['is_valid']:
                    logger.debug("File validation successful", file_path=str(file_path))
                else:
                    logger.warning(
                        "File validation failed",
                        file_path=str(file_path),
                        errors=validation_results['validation_errors']
                    )
                
                return validation_results
                
            except Exception as e:
                logger.error("File validation error", file_path=str(file_path), error=str(e))
                validation_results['validation_errors'].append(f"Validation error: {e}")
                return validation_results
    
    async def _validate_basic_file_properties(self, file_path: Path) -> Dict[str, Any]:
        """Validate basic file properties."""
        try:
            file_info = FileUtils.get_file_info(file_path)
            
            # Check file size
            size_mb = file_info['size_mb']
            size_valid = size_mb <= self.max_file_size_mb
            
            return {
                'exists': file_info['exists'],
                'is_file': file_info['is_file'],
                'readable': file_info['readable'],
                'writable': file_info['writable'],
                'size_bytes': file_info['size_bytes'],
                'size_mb': size_mb,
                'size_valid': size_valid,
                'max_size_mb': self.max_file_size_mb,
                'created_time': file_info['created_time'],
                'modified_time': file_info['modified_time']
            }
            
        except Exception as e:
            logger.error("Failed to validate basic file properties", error=str(e))
            return {
                'exists': False,
                'error': str(e)
            }
    
    async def _validate_file_format(self, file_path: Path) -> Dict[str, Any]:
        """Validate file format and structure."""
        validation = {
            'is_valid_format': False,
            'detected_format': None,
            'mime_type': None,
            'magic_bytes_valid': False,
            'structure_valid': False,
            'errors': [],
            'warnings': []
        }
        
        try:
            file_extension = file_path.suffix.lower()
            
            # Check if extension is supported
            if file_extension not in self.supported_formats:
                validation['errors'].append(f"Unsupported file format: {file_extension}")
                return validation
            
            format_spec = self.supported_formats[file_extension]
            validation['detected_format'] = file_extension
            
            # Check MIME type
            mime_type, _ = mimetypes.guess_type(str(file_path))
            validation['mime_type'] = mime_type
            
            if mime_type and mime_type not in format_spec['mime_types']:
                validation['warnings'].append(f"Unexpected MIME type: {mime_type}")
            
            # Check magic bytes
            magic_bytes_valid = await self._check_magic_bytes(file_path, format_spec['magic_bytes'])
            validation['magic_bytes_valid'] = magic_bytes_valid
            
            if not magic_bytes_valid:
                validation['errors'].append("Invalid file signature (magic bytes)")
                return validation
            
            # Check internal structure for Office formats
            if file_extension in ['.xlsx', '.xlsm', '.xlsb']:
                structure_validation = await self._validate_office_structure(
                    file_path, format_spec['required_files']
                )
                validation['structure_valid'] = structure_validation['is_valid']
                
                if not structure_validation['is_valid']:
                    validation['errors'].extend(structure_validation['errors'])
                else:
                    validation['is_valid_format'] = True
            
        except Exception as e:
            validation['errors'].append(f"Format validation error: {e}")
        
        return validation
    
    async def _check_magic_bytes(self, file_path: Path, expected_signatures: List[bytes]) -> bool:
        """Check file magic bytes against expected signatures."""
        try:
            with open(file_path, 'rb') as f:
                file_header = f.read(8)  # Read first 8 bytes
            
            for signature in expected_signatures:
                if file_header.startswith(signature):
                    return True
            
            return False
            
        except Exception as e:
            logger.debug("Failed to check magic bytes", error=str(e))
            return False
    
    async def _validate_office_structure(
        self, 
        file_path: Path, 
        required_files: List[str]
    ) -> Dict[str, Any]:
        """Validate Office Open XML structure."""
        validation = {
            'is_valid': False,
            'errors': [],
            'found_files': [],
            'missing_files': []
        }
        
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                zip_contents = zip_file.namelist()
                validation['found_files'] = zip_contents
                
                # Check for required files
                missing_files = []
                for required_file in required_files:
                    if required_file not in zip_contents:
                        missing_files.append(required_file)
                
                validation['missing_files'] = missing_files
                
                if missing_files:
                    validation['errors'].append(f"Missing required files: {missing_files}")
                else:
                    validation['is_valid'] = True
                
                # Additional checks
                if '[Content_Types].xml' in zip_contents:
                    try:
                        content_types = zip_file.read('[Content_Types].xml')
                        if b'spreadsheetml' not in content_types:
                            validation['errors'].append("Invalid content types - not a spreadsheet")
                    except Exception as e:
                        validation['errors'].append(f"Failed to read content types: {e}")
                
        except zipfile.BadZipFile:
            validation['errors'].append("File is not a valid ZIP archive")
        except Exception as e:
            validation['errors'].append(f"Structure validation error: {e}")
        
        return validation
    
    async def _validate_file_integrity(self, file_path: Path) -> Dict[str, Any]:
        """Validate file integrity and detect corruption."""
        validation = {
            'is_intact': False,
            'errors': [],
            'warnings': [],
            'checksum': None,
            'zip_integrity': None
        }
        
        try:
            # Calculate file checksum
            checksum = await asyncio.get_event_loop().run_in_executor(
                None, FileUtils.calculate_file_hash, file_path
            )
            validation['checksum'] = checksum
            
            # For Office formats, check ZIP integrity
            if file_path.suffix.lower() in ['.xlsx', '.xlsm', '.xlsb']:
                zip_validation = await self._validate_zip_integrity(file_path)
                validation['zip_integrity'] = zip_validation
                
                if not zip_validation['is_valid']:
                    validation['errors'].extend(zip_validation['errors'])
                else:
                    validation['is_intact'] = True
            else:
                validation['is_intact'] = True
            
        except Exception as e:
            validation['errors'].append(f"Integrity validation error: {e}")
        
        return validation
    
    async def _validate_zip_integrity(self, file_path: Path) -> Dict[str, Any]:
        """Validate ZIP file integrity for Office formats."""
        validation = {
            'is_valid': False,
            'errors': [],
            'file_count': 0,
            'compressed_size': 0,
            'uncompressed_size': 0
        }
        
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                # Test ZIP integrity
                bad_files = zip_file.testzip()
                
                if bad_files:
                    validation['errors'].append(f"Corrupted files in archive: {bad_files}")
                else:
                    validation['is_valid'] = True
                
                # Collect ZIP statistics
                info_list = zip_file.infolist()
                validation['file_count'] = len(info_list)
                validation['compressed_size'] = sum(info.compress_size for info in info_list)
                validation['uncompressed_size'] = sum(info.file_size for info in info_list)
                
        except zipfile.BadZipFile:
            validation['errors'].append("Invalid ZIP file structure")
        except Exception as e:
            validation['errors'].append(f"ZIP validation error: {e}")
        
        return validation
    
    async def _validate_file_security(self, file_path: Path) -> Dict[str, Any]:
        """Validate file security and detect potential threats."""
        validation = {
            'is_safe': True,
            'errors': [],
            'warnings': [],
            'security_issues': [],
            'has_macros': False,
            'has_external_links': False,
            'suspicious_content': []
        }
        
        try:
            # Check for macros based on file extension
            if file_path.suffix.lower() in ['.xlsm']:
                validation['has_macros'] = True
                validation['warnings'].append("File contains macros - exercise caution")
            
            # Scan file content for suspicious patterns
            suspicious_content = await self._scan_for_suspicious_content(file_path)
            validation['suspicious_content'] = suspicious_content
            
            if suspicious_content:
                validation['warnings'].append(f"Suspicious content detected: {suspicious_content}")
            
            # For Office formats, check for external links and connections
            if file_path.suffix.lower() in ['.xlsx', '.xlsm', '.xlsb']:
                external_links = await self._check_external_links(file_path)
                validation['has_external_links'] = len(external_links) > 0
                
                if external_links:
                    validation['warnings'].append(f"External links detected: {external_links}")
            
            # Determine overall safety
            critical_issues = [issue for issue in validation['security_issues'] if issue.get('severity') == 'critical']
            if critical_issues:
                validation['is_safe'] = False
                validation['errors'].extend([issue['description'] for issue in critical_issues])
            
        except Exception as e:
            validation['warnings'].append(f"Security validation error: {e}")
        
        return validation
    
    async def _scan_for_suspicious_content(self, file_path: Path) -> List[str]:
        """Scan file for suspicious content patterns."""
        suspicious_findings = []
        
        try:
            # Read file in chunks to avoid memory issues
            chunk_size = 8192
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    
                    # Check for suspicious patterns
                    for pattern in self.security_patterns:
                        if pattern in chunk.lower():
                            suspicious_findings.append(pattern.decode('utf-8', errors='ignore'))
            
        except Exception as e:
            logger.debug("Failed to scan for suspicious content", error=str(e))
        
        return list(set(suspicious_findings))
    
    async def _check_external_links(self, file_path: Path) -> List[str]:
        """Check for external links in Office documents."""
        external_links = []
        
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                # Check for external links in relationships
                if 'xl/_rels/workbook.xml.rels' in zip_file.namelist():
                    rels_content = zip_file.read('xl/_rels/workbook.xml.rels')
                    
                    # Simple check for external targets
                    if b'TargetMode="External"' in rels_content:
                        external_links.append("External relationships detected")
                
                # Check for connections.xml
                if 'xl/connections.xml' in zip_file.namelist():
                    external_links.append("Data connections detected")
                
                # Check for external links directory
                external_files = [f for f in zip_file.namelist() if f.startswith('xl/externalLinks/')]
                if external_files:
                    external_links.append(f"External link files: {len(external_files)}")
            
        except Exception as e:
            logger.debug("Failed to check external links", error=str(e))
        
        return external_links
    
    async def _validate_compatibility(self, file_path: Path) -> Dict[str, Any]:
        """Validate compatibility with extraction processes."""
        validation = {
            'is_compatible': True,
            'warnings': [],
            'extractor_compatibility': {},
            'feature_support': {}
        }
        
        try:
            file_extension = file_path.suffix.lower()
            
            # Check extractor compatibility
            if file_extension == '.xlsx':
                validation['extractor_compatibility'] = {
                    'openpyxl': 'full',
                    'xlwings': 'full' if os.name == 'nt' else 'not_available',
                    'calamine': 'basic'
                }
            elif file_extension == '.xlsm':
                validation['extractor_compatibility'] = {
                    'openpyxl': 'limited',
                    'xlwings': 'full' if os.name == 'nt' else 'not_available',
                    'calamine': 'basic'
                }
            elif file_extension == '.xlsb':
                validation['extractor_compatibility'] = {
                    'openpyxl': 'not_supported',
                    'xlwings': 'full' if os.name == 'nt' else 'not_available',
                    'calamine': 'basic'
                }
            
            # Check feature support
            validation['feature_support'] = {
                'power_query_extraction': file_extension in ['.xlsx', '.xlsm', '.xlsb'],
                'm_code_extraction': file_extension in ['.xlsx', '.xlsm', '.xlsb'],
                'macro_detection': file_extension in ['.xlsm'],
                'external_connections': file_extension in ['.xlsx', '.xlsm', '.xlsb']
            }
            
            # Add warnings for limited compatibility
            limited_extractors = [
                name for name, support in validation['extractor_compatibility'].items()
                if support in ['limited', 'not_supported', 'not_available']
            ]
            
            if limited_extractors:
                validation['warnings'].append(
                    f"Limited extractor support: {limited_extractors}"
                )
            
        except Exception as e:
            validation['warnings'].append(f"Compatibility validation error: {e}")
        
        return validation


class ValidationError(Exception):
    """Custom exception for validation errors."""
    
    def __init__(self, message: str, validation_results: Optional[Dict[str, Any]] = None):
        """
        Initialize validation error.
        
        Args:
            message: Error message
            validation_results: Optional validation results
        """
        super().__init__(message)
        self.validation_results = validation_results or {}


async def validate_excel_file(
    file_path: Path, 
    config_manager: ConfigurationManager
) -> Dict[str, Any]:
    """
    Convenience function to validate an Excel file.
    
    Args:
        file_path: Path to the Excel file
        config_manager: Configuration manager instance
        
    Returns:
        Validation results dictionary
        
    Raises:
        ValidationError: If validation fails critically
    """
    validator = FileValidator(config_manager)
    results = await validator.validate_file(file_path)
    
    # Check for critical errors
    critical_errors = [
        error for error in results['validation_errors']
        if any(keyword in error.lower() for keyword in ['corrupt', 'invalid', 'missing'])
    ]
    
    if critical_errors:
        raise ValidationError(
            f"Critical validation errors: {critical_errors}",
            validation_results=results
        )
    
    return results