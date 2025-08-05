"""
File utilities for Excel Power Query Extractor.

This module provides utility functions for file operations, path handling,
and Excel file discovery and validation.
"""

import hashlib
import os
from pathlib import Path
from typing import List, Optional, Set
import asyncio
import aiofiles
import structlog

from ..core.exceptions import FileValidationError


logger = structlog.get_logger(__name__)


class FileUtils:
    """Utility class for file operations and Excel file handling."""
    
    # Supported Excel file extensions
    EXCEL_EXTENSIONS = {'.xlsx', '.xlsm', '.xlsb'}
    
    def __init__(self):
        """Initialize FileUtils."""
        pass
    
    async def find_excel_files(
        self,
        directory: Path,
        pattern: str = "*.xlsx",
        recursive: bool = False,
        max_files: Optional[int] = None
    ) -> List[Path]:
        """
        Find Excel files in a directory.
        
        Args:
            directory: Directory to search in
            pattern: File pattern to match
            recursive: Whether to search recursively
            max_files: Maximum number of files to return
            
        Returns:
            List of Excel file paths
        """
        logger.debug("Finding Excel files", 
                    directory=str(directory), 
                    pattern=pattern, 
                    recursive=recursive)
        
        try:
            # Find files matching pattern
            if recursive:
                files = list(directory.rglob(pattern))
            else:
                files = list(directory.glob(pattern))
            
            # Filter for Excel files
            excel_files = [
                f for f in files 
                if f.is_file() and f.suffix.lower() in self.EXCEL_EXTENSIONS
            ]
            
            # Sort by name for consistent ordering
            excel_files.sort(key=lambda x: x.name.lower())
            
            # Apply max_files limit
            if max_files and len(excel_files) > max_files:
                excel_files = excel_files[:max_files]
                logger.info("Limited file list to maximum", 
                           found=len(excel_files), max_files=max_files)
            
            logger.info("Found Excel files", 
                       count=len(excel_files), 
                       directory=str(directory))
            
            return excel_files
            
        except Exception as e:
            logger.error("Failed to find Excel files", 
                        directory=str(directory), error=str(e))
            raise FileValidationError(f"Failed to find Excel files: {e}")
    
    async def calculate_file_checksum(self, file_path: Path) -> str:
        """
        Calculate SHA-256 checksum of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Hexadecimal checksum string
        """
        try:
            hash_sha256 = hashlib.sha256()
            
            async with aiofiles.open(file_path, 'rb') as f:
                # Read file in chunks to handle large files
                while chunk := await f.read(8192):
                    hash_sha256.update(chunk)
            
            checksum = hash_sha256.hexdigest()
            logger.debug("Calculated file checksum", 
                        file_path=str(file_path), checksum=checksum[:16] + "...")
            
            return checksum
            
        except Exception as e:
            logger.error("Failed to calculate checksum", 
                        file_path=str(file_path), error=str(e))
            raise FileValidationError(f"Failed to calculate checksum: {e}")
    
    def get_file_size(self, file_path: Path) -> int:
        """
        Get file size in bytes.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File size in bytes
        """
        try:
            return file_path.stat().st_size
        except Exception as e:
            logger.error("Failed to get file size", 
                        file_path=str(file_path), error=str(e))
            raise FileValidationError(f"Failed to get file size: {e}")
    
    def validate_file_path(self, file_path: Path) -> None:
        """
        Validate that a file path exists and is accessible.
        
        Args:
            file_path: Path to validate
            
        Raises:
            FileValidationError: If file is not valid
        """
        if not file_path.exists():
            raise FileValidationError(f"File does not exist: {file_path}")
        
        if not file_path.is_file():
            raise FileValidationError(f"Path is not a file: {file_path}")
        
        if not os.access(file_path, os.R_OK):
            raise FileValidationError(f"File is not readable: {file_path}")
        
        # Check if it's an Excel file
        if file_path.suffix.lower() not in self.EXCEL_EXTENSIONS:
            raise FileValidationError(
                f"File is not a supported Excel format: {file_path.suffix}"
            )
    
    def is_excel_file(self, file_path: Path) -> bool:
        """
        Check if a file is an Excel file based on extension.
        
        Args:
            file_path: Path to check
            
        Returns:
            True if file appears to be an Excel file
        """
        return file_path.suffix.lower() in self.EXCEL_EXTENSIONS
    
    def ensure_directory(self, directory: Path) -> None:
        """
        Ensure a directory exists, creating it if necessary.
        
        Args:
            directory: Directory path to ensure
        """
        try:
            directory.mkdir(parents=True, exist_ok=True)
            logger.debug("Ensured directory exists", directory=str(directory))
        except Exception as e:
            logger.error("Failed to create directory", 
                        directory=str(directory), error=str(e))
            raise FileValidationError(f"Failed to create directory: {e}")
    
    def get_safe_filename(self, filename: str, max_length: int = 255) -> str:
        """
        Create a safe filename by removing/replacing invalid characters.
        
        Args:
            filename: Original filename
            max_length: Maximum filename length
            
        Returns:
            Safe filename string
        """
        # Characters that are invalid in filenames on most systems
        invalid_chars = '<>:"/\\|?*'
        
        # Replace invalid characters with underscores
        safe_name = ''.join('_' if c in invalid_chars else c for c in filename)
        
        # Remove leading/trailing whitespace and dots
        safe_name = safe_name.strip(' .')
        
        # Ensure it's not empty
        if not safe_name:
            safe_name = "unnamed_file"
        
        # Truncate if too long
        if len(safe_name) > max_length:
            name_part, ext_part = os.path.splitext(safe_name)
            max_name_length = max_length - len(ext_part)
            safe_name = name_part[:max_name_length] + ext_part
        
        return safe_name
    
    def get_unique_filename(self, directory: Path, base_name: str) -> Path:
        """
        Get a unique filename in a directory by adding a counter if needed.
        
        Args:
            directory: Target directory
            base_name: Base filename
            
        Returns:
            Unique file path
        """
        file_path = directory / base_name
        
        if not file_path.exists():
            return file_path
        
        # Split name and extension
        name_part, ext_part = os.path.splitext(base_name)
        
        # Try adding numbers until we find a unique name
        counter = 1
        while file_path.exists():
            new_name = f"{name_part}_{counter}{ext_part}"
            file_path = directory / new_name
            counter += 1
            
            # Prevent infinite loop
            if counter > 9999:
                raise FileValidationError("Could not generate unique filename")
        
        return file_path
    
    async def copy_file_async(self, source: Path, destination: Path) -> None:
        """
        Copy a file asynchronously.
        
        Args:
            source: Source file path
            destination: Destination file path
        """
        try:
            # Ensure destination directory exists
            self.ensure_directory(destination.parent)
            
            async with aiofiles.open(source, 'rb') as src:
                async with aiofiles.open(destination, 'wb') as dst:
                    while chunk := await src.read(8192):
                        await dst.write(chunk)
            
            logger.debug("File copied successfully", 
                        source=str(source), destination=str(destination))
            
        except Exception as e:
            logger.error("Failed to copy file", 
                        source=str(source), destination=str(destination), error=str(e))
            raise FileValidationError(f"Failed to copy file: {e}")
    
    def get_file_info(self, file_path: Path) -> dict:
        """
        Get comprehensive file information.
        
        Args:
            file_path: Path to analyze
            
        Returns:
            Dictionary with file information
        """
        try:
            stat = file_path.stat()
            
            return {
                "path": str(file_path),
                "name": file_path.name,
                "stem": file_path.stem,
                "suffix": file_path.suffix,
                "size": stat.st_size,
                "size_mb": round(stat.st_size / (1024 * 1024), 2),
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "accessed": stat.st_atime,
                "is_excel": self.is_excel_file(file_path),
                "readable": os.access(file_path, os.R_OK),
                "writable": os.access(file_path, os.W_OK),
            }
            
        except Exception as e:
            logger.error("Failed to get file info", 
                        file_path=str(file_path), error=str(e))
            raise FileValidationError(f"Failed to get file info: {e}")
    
    def format_file_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        return f"{size:.1f} {size_names[i]}"
    
    async def validate_excel_file_structure(self, file_path: Path) -> dict:
        """
        Perform basic validation of Excel file structure.
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            Validation results dictionary
        """
        results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "file_info": {}
        }
        
        try:
            # Basic file validation
            self.validate_file_path(file_path)
            
            # Get file info
            results["file_info"] = self.get_file_info(file_path)
            
            # Check file size (warn if very large)
            file_size = results["file_info"]["size"]
            if file_size > 100 * 1024 * 1024:  # 100MB
                results["warnings"].append(
                    f"Large file size: {self.format_file_size(file_size)}"
                )
            
            # Check if file is empty
            if file_size == 0:
                results["errors"].append("File is empty")
                results["valid"] = False
            
            # Try to open as ZIP (Excel files are ZIP archives)
            try:
                import zipfile
                with zipfile.ZipFile(file_path, 'r') as zip_file:
                    # Check for required Excel components
                    required_files = ['[Content_Types].xml', '_rels/.rels']
                    missing_files = []
                    
                    zip_contents = zip_file.namelist()
                    for required_file in required_files:
                        if required_file not in zip_contents:
                            missing_files.append(required_file)
                    
                    if missing_files:
                        results["warnings"].append(
                            f"Missing standard Excel files: {', '.join(missing_files)}"
                        )
                    
                    # Check for workbook files
                    workbook_files = [f for f in zip_contents if 'workbook' in f.lower()]
                    if not workbook_files:
                        results["warnings"].append("No workbook files found")
                        
            except zipfile.BadZipFile:
                results["errors"].append("File is not a valid ZIP/Excel format")
                results["valid"] = False
            except Exception as e:
                results["warnings"].append(f"Could not validate internal structure: {e}")
            
        except FileValidationError as e:
            results["errors"].append(str(e))
            results["valid"] = False
        except Exception as e:
            results["errors"].append(f"Unexpected validation error: {e}")
            results["valid"] = False
        
        return results