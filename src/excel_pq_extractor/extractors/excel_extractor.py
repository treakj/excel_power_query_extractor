"""
Main Excel extractor for Excel Power Query Extractor.

This module provides the primary interface for extracting data from Excel files,
coordinating between different adapters and extraction strategies using the
adapter pattern with factory-based extractor selection.
"""

import asyncio
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional, Dict, Any, Callable

import structlog

from ..core.exceptions import ExtractionError, TimeoutError
from ..core.models import ExcelMetadata, PowerQueryConnection, ProcessingStatus
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.memory import get_memory_manager


logger = get_logger(__name__)


class IExcelExtractor(ABC):
    """Abstract interface for Excel extractors."""
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the extractor."""
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        pass
    
    @abstractmethod
    async def validate_file(self, file_path: Path) -> bool:
        """Validate if the Excel file can be processed."""
        pass
    
    @abstractmethod
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """Extract Excel file metadata and properties."""
        pass
    
    @abstractmethod
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """Extract Power Query connections from the Excel file."""
        pass


class ProgressCallback:
    """Progress tracking callback for extraction operations."""
    
    def __init__(self, callback: Optional[Callable[[str, float, Dict[str, Any]], None]] = None):
        """
        Initialize progress callback.
        
        Args:
            callback: Optional callback function (operation, progress, details)
        """
        self.callback = callback
        self.current_operation = ""
        self.current_progress = 0.0
    
    def update(self, operation: str, progress: float, details: Optional[Dict[str, Any]] = None):
        """
        Update progress.
        
        Args:
            operation: Current operation description
            progress: Progress value (0.0 to 1.0)
            details: Optional additional details
        """
        self.current_operation = operation
        self.current_progress = progress
        
        if self.callback:
            self.callback(operation, progress, details or {})
        
        logger.debug(
            "Extraction progress update",
            operation=operation,
            progress=progress,
            details=details
        )


class ExcelExtractor(IExcelExtractor):
    """
    Main Excel extractor with multi-adapter support.
    
    Coordinates extraction using different adapters based on file type,
    platform capabilities, and fallback strategies. Uses the factory pattern
    to select the most appropriate extractor implementation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize Excel extractor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self._initialized = False
        self._factory = None
        
        # Configuration settings
        self.timeout_seconds = config_manager.get("processing.timeout_seconds", 1800)
        self.enable_progress_tracking = config_manager.get("processing.enable_progress_tracking", True)
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        
        # Supported formats
        self.supported_formats = config_manager.get(
            "excel.supported_formats",
            [".xlsx", ".xlsm", ".xlsb"]
        )
        
        # Progress tracking
        self._progress_callback: Optional[ProgressCallback] = None
    
    async def initialize(self) -> None:
        """Initialize the extractor and its factory."""
        if self._initialized:
            return
        
        logger.info("Initializing Excel extractor with factory pattern")
        
        try:
            # Import and initialize factory (avoid circular imports)
            from .extractor_factory import get_extractor_factory
            
            self._factory = await get_extractor_factory(self.config)
            
            self._initialized = True
            logger.info("Excel extractor initialized successfully")
            
        except Exception as e:
            logger.error("Excel extractor initialization failed", error=str(e))
            raise ExtractionError(f"Extractor initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        logger.info("Cleaning up Excel extractor")
        
        if self._factory:
            await self._factory.cleanup()
        
        self._initialized = False
    
    def set_progress_callback(self, callback: Callable[[str, float, Dict[str, Any]], None]) -> None:
        """
        Set progress tracking callback.
        
        Args:
            callback: Progress callback function
        """
        self._progress_callback = ProgressCallback(callback)
    
    async def validate_file(self, file_path: Path) -> bool:
        """
        Validate if the Excel file can be processed.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if file can be processed
        """
        if not self._initialized:
            await self.initialize()
        
        try:
            # Basic validation
            if not file_path.exists() or not file_path.is_file():
                return False
            
            # Check file extension
            if file_path.suffix.lower() not in self.supported_formats:
                return False
            
            # Check file size
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            if file_size_mb > self.max_file_size_mb:
                logger.warning(
                    "File size exceeds limit",
                    file_path=str(file_path),
                    size_mb=file_size_mb,
                    limit_mb=self.max_file_size_mb
                )
                return False
            
            # Use factory to validate with appropriate extractor
            return self._factory.validate_file_support(file_path)
            
        except Exception as e:
            logger.error("File validation failed", file_path=str(file_path), error=str(e))
            return False
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """
        Extract Excel file metadata and properties.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            ExcelMetadata object with file information
            
        Raises:
            ExtractionError: If metadata extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Excel metadata", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("metadata_extraction"):
            try:
                # Update progress
                if self._progress_callback:
                    self._progress_callback.update("Validating file", 0.1)
                
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                # Get appropriate extractor from factory
                if self._progress_callback:
                    self._progress_callback.update("Selecting extractor", 0.2)
                
                extractor = self._factory.get_extractor(file_path)
                
                # Initialize extractor if needed
                await extractor.initialize()
                
                try:
                    # Extract metadata with timeout
                    if self._progress_callback:
                        self._progress_callback.update("Extracting metadata", 0.5)
                    
                    metadata = await asyncio.wait_for(
                        extractor.extract_metadata(file_path),
                        timeout=self.timeout_seconds
                    )
                    
                    if self._progress_callback:
                        self._progress_callback.update("Metadata extraction complete", 1.0)
                    
                    logger.debug("Excel metadata extracted successfully", file_path=str(file_path))
                    return metadata
                    
                finally:
                    # Clean up extractor
                    await extractor.cleanup()
                
            except asyncio.TimeoutError:
                raise TimeoutError(
                    f"Metadata extraction timed out after {self.timeout_seconds} seconds",
                    operation="metadata_extraction",
                    timeout_seconds=self.timeout_seconds
                )
            except Exception as e:
                logger.error("Metadata extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Metadata extraction failed for {file_path}: {e}")
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections from the Excel file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
            
        Raises:
            ExtractionError: If connection extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Power Query connections", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("connection_extraction"):
            try:
                # Update progress
                if self._progress_callback:
                    self._progress_callback.update("Validating file", 0.1)
                
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                # Get appropriate extractor from factory
                if self._progress_callback:
                    self._progress_callback.update("Selecting extractor", 0.2)
                
                extractor = self._factory.get_extractor(file_path)
                
                # Initialize extractor if needed
                await extractor.initialize()
                
                try:
                    # Extract connections with timeout
                    if self._progress_callback:
                        self._progress_callback.update("Extracting connections", 0.5)
                    
                    connections = await asyncio.wait_for(
                        extractor.extract_connections(file_path),
                        timeout=self.timeout_seconds
                    )
                    
                    if self._progress_callback:
                        self._progress_callback.update("Connection extraction complete", 1.0, {
                            'connection_count': len(connections)
                        })
                    
                    logger.debug(
                        "Power Query connections extracted successfully",
                        file_path=str(file_path),
                        connection_count=len(connections)
                    )
                    return connections
                    
                finally:
                    # Clean up extractor
                    await extractor.cleanup()
                
            except asyncio.TimeoutError:
                raise TimeoutError(
                    f"Connection extraction timed out after {self.timeout_seconds} seconds",
                    operation="connection_extraction",
                    timeout_seconds=self.timeout_seconds
                )
            except Exception as e:
                logger.error("Connection extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Connection extraction failed for {file_path}: {e}")
    
    async def extract_all(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract both metadata and connections from the Excel file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Dictionary containing metadata and connections
            
        Raises:
            ExtractionError: If extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info("Performing complete extraction", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("complete_extraction"):
            try:
                # Update progress
                if self._progress_callback:
                    self._progress_callback.update("Starting complete extraction", 0.0)
                
                # Extract metadata
                if self._progress_callback:
                    self._progress_callback.update("Extracting metadata", 0.2)
                
                metadata = await self.extract_metadata(file_path)
                
                # Extract connections
                if self._progress_callback:
                    self._progress_callback.update("Extracting connections", 0.6)
                
                connections = await self.extract_connections(file_path)
                
                # Compile results
                if self._progress_callback:
                    self._progress_callback.update("Compiling results", 0.9)
                
                results = {
                    'metadata': metadata,
                    'connections': connections,
                    'extraction_summary': {
                        'file_path': str(file_path),
                        'file_format': file_path.suffix.lower(),
                        'connection_count': len(connections),
                        'worksheet_count': metadata.worksheet_count,
                        'has_macros': metadata.has_macros,
                        'has_external_connections': metadata.has_external_connections,
                        'extractor_capabilities': self._factory.get_extraction_capabilities(file_path)
                    }
                }
                
                if self._progress_callback:
                    self._progress_callback.update("Complete extraction finished", 1.0, {
                        'connection_count': len(connections),
                        'worksheet_count': metadata.worksheet_count
                    })
                
                logger.info(
                    "Complete extraction successful",
                    file_path=str(file_path),
                    connection_count=len(connections),
                    worksheet_count=metadata.worksheet_count
                )
                
                return results
                
            except Exception as e:
                logger.error("Complete extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Complete extraction failed for {file_path}: {e}")
    
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported file formats.
        
        Returns:
            List of supported file extensions
        """
        return self.supported_formats.copy()
    
    def get_extraction_capabilities(self, file_path: Path) -> Dict[str, Any]:
        """
        Get extraction capabilities for a specific file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Dictionary describing extraction capabilities
        """
        if not self._factory:
            return {'error': 'Factory not initialized'}
        
        return self._factory.get_extraction_capabilities(file_path)
    
    def get_available_extractors(self) -> List[Dict[str, Any]]:
        """
        Get information about all available extractors.
        
        Returns:
            List of extractor information dictionaries
        """
        if not self._factory:
            return []
        
        return self._factory.get_available_extractors()