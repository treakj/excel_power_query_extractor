"""
Extractor factory for Excel Power Query Extractor.

This module provides a factory pattern implementation for selecting and creating
the most appropriate Excel extractor based on file type, platform capabilities,
and library availability.
"""

import platform
from pathlib import Path
from typing import List, Optional, Type, Dict, Any

import structlog

from ..core.exceptions import ExtractionError, ConfigurationError
from ..core.models import FileType
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .excel_extractor import IExcelExtractor
from .openpyxl_extractor import OpenPyXLExtractor
from .xlwings_extractor import XLWingsExtractor
from .calamine_extractor import CalamineExtractor

logger = get_logger(__name__)


class ExtractorStrategy:
    """
    Represents an extraction strategy with priority and capabilities.
    """
    
    def __init__(
        self,
        extractor_class: Type[IExcelExtractor],
        priority: int,
        supported_formats: List[str],
        platform_requirements: Optional[List[str]] = None,
        description: str = ""
    ):
        """
        Initialize extractor strategy.
        
        Args:
            extractor_class: Extractor class
            priority: Priority level (lower = higher priority)
            supported_formats: List of supported file formats
            platform_requirements: Required platforms (None = all platforms)
            description: Human-readable description
        """
        self.extractor_class = extractor_class
        self.priority = priority
        self.supported_formats = supported_formats
        self.platform_requirements = platform_requirements or []
        self.description = description
        self.is_available = False
        self._extractor_instance: Optional[IExcelExtractor] = None
    
    def check_availability(self, config_manager: ConfigurationManager) -> bool:
        """
        Check if this extractor strategy is available.
        
        Args:
            config_manager: Configuration manager instance
            
        Returns:
            True if extractor is available
        """
        try:
            # Check platform requirements
            current_platform = platform.system()
            if self.platform_requirements and current_platform not in self.platform_requirements:
                logger.debug(
                    "Extractor not available on current platform",
                    extractor=self.extractor_class.__name__,
                    current_platform=current_platform,
                    required_platforms=self.platform_requirements
                )
                return False
            
            # Try to create extractor instance
            extractor = self.extractor_class(config_manager)
            
            # Check if extractor reports itself as available
            if hasattr(extractor, 'is_available'):
                self.is_available = extractor.is_available
            else:
                self.is_available = True
            
            if self.is_available:
                self._extractor_instance = extractor
                logger.debug(
                    "Extractor available",
                    extractor=self.extractor_class.__name__,
                    priority=self.priority
                )
            else:
                logger.debug(
                    "Extractor not available",
                    extractor=self.extractor_class.__name__,
                    reason="Library dependencies not met"
                )
            
            return self.is_available
            
        except Exception as e:
            logger.debug(
                "Extractor availability check failed",
                extractor=self.extractor_class.__name__,
                error=str(e)
            )
            self.is_available = False
            return False
    
    def get_extractor(self, config_manager: ConfigurationManager) -> IExcelExtractor:
        """
        Get extractor instance.
        
        Args:
            config_manager: Configuration manager instance
            
        Returns:
            Extractor instance
            
        Raises:
            ExtractionError: If extractor is not available
        """
        if not self.is_available:
            raise ExtractionError(f"Extractor {self.extractor_class.__name__} is not available")
        
        if self._extractor_instance is None:
            self._extractor_instance = self.extractor_class(config_manager)
        
        return self._extractor_instance
    
    def supports_format(self, file_format: str) -> bool:
        """
        Check if this strategy supports the given file format.
        
        Args:
            file_format: File format (e.g., '.xlsx')
            
        Returns:
            True if format is supported
        """
        return file_format.lower() in [fmt.lower() for fmt in self.supported_formats]


class ExtractorFactory:
    """
    Factory for creating and selecting Excel extractors.
    
    Implements a strategy pattern to automatically select the best available
    extractor based on file type, platform capabilities, and configuration.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize extractor factory.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._strategies: List[ExtractorStrategy] = []
        self._initialized = False
        
        # Configuration settings
        self.prefer_native_com = config_manager.get("excel.use_com_integration", True)
        self.enable_fallback = config_manager.get("excel.fallback_to_openpyxl", True)
        
        # Initialize strategies
        self._register_strategies()
    
    def _register_strategies(self) -> None:
        """Register all available extraction strategies."""
        
        # Strategy 1: XLWings (highest priority for .xlsm/.xlsb on Windows)
        self._strategies.append(ExtractorStrategy(
            extractor_class=XLWingsExtractor,
            priority=1,
            supported_formats=[FileType.XLSM.value, FileType.XLSB.value],
            platform_requirements=["Windows"],
            description="Native Excel COM integration via XLWings (Windows only)"
        ))
        
        # Strategy 2: OpenPyXL (high priority for .xlsx files)
        self._strategies.append(ExtractorStrategy(
            extractor_class=OpenPyXLExtractor,
            priority=2,
            supported_formats=[FileType.XLSX.value],
            platform_requirements=None,  # Cross-platform
            description="OpenPyXL-based extraction for .xlsx files"
        ))
        
        # Strategy 3: XLWings for .xlsx (if COM is preferred and available)
        self._strategies.append(ExtractorStrategy(
            extractor_class=XLWingsExtractor,
            priority=3,
            supported_formats=[FileType.XLSX.value],
            platform_requirements=["Windows"],
            description="Native Excel COM integration for .xlsx files (Windows only)"
        ))
        
        # Strategy 4: Calamine (fallback for all formats)
        self._strategies.append(ExtractorStrategy(
            extractor_class=CalamineExtractor,
            priority=10,  # Lower priority (fallback)
            supported_formats=[FileType.XLSX.value, FileType.XLSM.value, FileType.XLSB.value],
            platform_requirements=None,  # Cross-platform
            description="Calamine-based fallback extraction for all Excel formats"
        ))
    
    async def initialize(self) -> None:
        """Initialize the factory and check strategy availability."""
        if self._initialized:
            return
        
        logger.info("Initializing extractor factory")
        
        # Check availability of all strategies
        available_strategies = []
        for strategy in self._strategies:
            if strategy.check_availability(self.config):
                available_strategies.append(strategy)
        
        if not available_strategies:
            raise ConfigurationError("No Excel extractors are available")
        
        # Sort strategies by priority
        self._strategies = sorted(available_strategies, key=lambda s: s.priority)
        
        logger.info(
            "Extractor factory initialized",
            available_extractors=[s.extractor_class.__name__ for s in self._strategies],
            total_strategies=len(self._strategies)
        )
        
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up factory resources."""
        logger.info("Cleaning up extractor factory")
        
        # Clean up all extractor instances
        for strategy in self._strategies:
            if strategy._extractor_instance:
                try:
                    await strategy._extractor_instance.cleanup()
                except Exception as e:
                    logger.warning(
                        "Error cleaning up extractor",
                        extractor=strategy.extractor_class.__name__,
                        error=str(e)
                    )
        
        self._initialized = False
    
    def get_extractor(self, file_path: Path) -> IExcelExtractor:
        """
        Get the best available extractor for the given file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Best available extractor instance
            
        Raises:
            ExtractionError: If no suitable extractor is available
        """
        if not self._initialized:
            raise ExtractionError("Extractor factory not initialized")
        
        file_format = file_path.suffix.lower()
        
        logger.debug("Selecting extractor", file_path=str(file_path), file_format=file_format)
        
        # Find suitable strategies for this file format
        suitable_strategies = [
            strategy for strategy in self._strategies
            if strategy.supports_format(file_format) and strategy.is_available
        ]
        
        if not suitable_strategies:
            raise ExtractionError(
                f"No suitable extractor available for file format: {file_format}"
            )
        
        # Apply preference logic
        selected_strategy = self._select_best_strategy(suitable_strategies, file_format)
        
        logger.info(
            "Selected extractor",
            extractor=selected_strategy.extractor_class.__name__,
            file_path=str(file_path),
            file_format=file_format,
            priority=selected_strategy.priority
        )
        
        return selected_strategy.get_extractor(self.config)
    
    def _select_best_strategy(
        self, 
        strategies: List[ExtractorStrategy], 
        file_format: str
    ) -> ExtractorStrategy:
        """
        Select the best strategy from available options.
        
        Args:
            strategies: List of suitable strategies
            file_format: File format being processed
            
        Returns:
            Best strategy to use
        """
        # Apply configuration preferences
        if self.prefer_native_com and platform.system() == "Windows":
            # Prefer XLWings on Windows if available
            xlwings_strategies = [
                s for s in strategies 
                if s.extractor_class == XLWingsExtractor
            ]
            if xlwings_strategies:
                return min(xlwings_strategies, key=lambda s: s.priority)
        
        # For .xlsx files, prefer OpenPyXL if available
        if file_format == FileType.XLSX.value:
            openpyxl_strategies = [
                s for s in strategies 
                if s.extractor_class == OpenPyXLExtractor
            ]
            if openpyxl_strategies:
                return min(openpyxl_strategies, key=lambda s: s.priority)
        
        # Default: select by priority
        return min(strategies, key=lambda s: s.priority)
    
    def get_available_extractors(self) -> List[Dict[str, Any]]:
        """
        Get information about all available extractors.
        
        Returns:
            List of extractor information dictionaries
        """
        return [
            {
                'name': strategy.extractor_class.__name__,
                'priority': strategy.priority,
                'supported_formats': strategy.supported_formats,
                'platform_requirements': strategy.platform_requirements,
                'description': strategy.description,
                'is_available': strategy.is_available
            }
            for strategy in self._strategies
        ]
    
    def get_extractor_for_format(self, file_format: str) -> Optional[IExcelExtractor]:
        """
        Get the best extractor for a specific file format.
        
        Args:
            file_format: File format (e.g., '.xlsx')
            
        Returns:
            Best extractor for the format, or None if none available
        """
        if not self._initialized:
            return None
        
        suitable_strategies = [
            strategy for strategy in self._strategies
            if strategy.supports_format(file_format) and strategy.is_available
        ]
        
        if not suitable_strategies:
            return None
        
        best_strategy = self._select_best_strategy(suitable_strategies, file_format)
        return best_strategy.get_extractor(self.config)
    
    def validate_file_support(self, file_path: Path) -> bool:
        """
        Check if any extractor can handle the given file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if file can be processed
        """
        try:
            extractor = self.get_extractor(file_path)
            return extractor is not None
        except ExtractionError:
            return False
    
    def get_extraction_capabilities(self, file_path: Path) -> Dict[str, Any]:
        """
        Get extraction capabilities for a specific file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Dictionary describing extraction capabilities
        """
        try:
            extractor = self.get_extractor(file_path)
            extractor_name = extractor.__class__.__name__
            
            # Define capabilities by extractor type
            capabilities = {
                'OpenPyXLExtractor': {
                    'metadata_extraction': 'full',
                    'power_query_detection': 'good',
                    'm_code_extraction': 'limited',
                    'connection_metadata': 'good',
                    'performance': 'good',
                    'platform_support': 'cross-platform'
                },
                'XLWingsExtractor': {
                    'metadata_extraction': 'full',
                    'power_query_detection': 'excellent',
                    'm_code_extraction': 'excellent',
                    'connection_metadata': 'excellent',
                    'performance': 'good',
                    'platform_support': 'windows-only'
                },
                'CalamineExtractor': {
                    'metadata_extraction': 'basic',
                    'power_query_detection': 'limited',
                    'm_code_extraction': 'none',
                    'connection_metadata': 'limited',
                    'performance': 'excellent',
                    'platform_support': 'cross-platform'
                }
            }
            
            return {
                'extractor': extractor_name,
                'file_format': file_path.suffix.lower(),
                'capabilities': capabilities.get(extractor_name, {}),
                'recommended_use': self._get_recommended_use(extractor_name)
            }
            
        except ExtractionError:
            return {
                'extractor': None,
                'file_format': file_path.suffix.lower(),
                'capabilities': {},
                'recommended_use': 'File format not supported'
            }
    
    def _get_recommended_use(self, extractor_name: str) -> str:
        """
        Get recommended use case for an extractor.
        
        Args:
            extractor_name: Name of the extractor class
            
        Returns:
            Recommended use description
        """
        recommendations = {
            'OpenPyXLExtractor': 'Best for .xlsx files requiring good Power Query detection',
            'XLWingsExtractor': 'Best for comprehensive Power Query analysis on Windows',
            'CalamineExtractor': 'Best for basic extraction and cross-platform compatibility'
        }
        
        return recommendations.get(extractor_name, 'General purpose extraction')


# Global factory instance
_global_factory: Optional[ExtractorFactory] = None


async def get_extractor_factory(config_manager: ConfigurationManager) -> ExtractorFactory:
    """
    Get the global extractor factory instance.
    
    Args:
        config_manager: Configuration manager instance
        
    Returns:
        Initialized ExtractorFactory instance
    """
    global _global_factory
    
    if _global_factory is None:
        _global_factory = ExtractorFactory(config_manager)
        await _global_factory.initialize()
    
    return _global_factory


async def cleanup_extractor_factory() -> None:
    """Clean up the global extractor factory."""
    global _global_factory
    
    if _global_factory:
        await _global_factory.cleanup()
        _global_factory = None