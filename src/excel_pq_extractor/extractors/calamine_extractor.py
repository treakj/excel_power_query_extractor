"""
Calamine-based Excel extractor for Excel Power Query Extractor.

This module provides Excel file extraction using the python-calamine library,
serving as a fallback option for all Excel formats (.xlsx, .xlsm, .xlsb).
Cross-platform implementation with good performance.
"""

import asyncio
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import structlog

from ..core.exceptions import ExtractionError, FileValidationError
from ..core.models import (
    ConnectionType, ExcelMetadata, FileInput, PowerQueryConnection
)
from ..utils.config import ConfigurationManager
from ..utils.file_utils import FileUtils
from ..utils.logging import get_logger
from ..utils.memory import get_memory_manager
from .excel_extractor import IExcelExtractor

logger = get_logger(__name__)

# Conditional import for python-calamine
try:
    from python_calamine import CalamineWorkbook
    CALAMINE_AVAILABLE = True
except ImportError:
    CALAMINE_AVAILABLE = False
    logger.warning("python-calamine not available - fallback extractor disabled")


class CalamineExtractor(IExcelExtractor):
    """
    Calamine-based Excel extractor for all Excel formats.
    
    Provides basic extraction capabilities using the python-calamine library,
    serving as a reliable fallback option when other extractors are not available
    or fail. Supports .xlsx, .xlsm, and .xlsb formats.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize Calamine extractor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self._initialized = False
        
        # Configuration settings
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        self.enable_streaming = config_manager.get("processing.enable_streaming", True)
        
        # Supported formats
        self.supported_formats = ['.xlsx', '.xlsm', '.xlsb']
        
        # Check library availability
        self.is_available = CALAMINE_AVAILABLE
    
    async def initialize(self) -> None:
        """Initialize the Calamine extractor."""
        if self._initialized:
            return
        
        if not self.is_available:
            raise ExtractionError(
                "Calamine extractor not available - requires python-calamine library"
            )
        
        logger.info("Initializing Calamine extractor")
        
        try:
            # Test Calamine availability
            _ = CalamineWorkbook
            
            self._initialized = True
            logger.info("Calamine extractor initialized successfully")
            
        except Exception as e:
            logger.error("Calamine extractor initialization failed", error=str(e))
            raise ExtractionError(f"Calamine extractor initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        logger.info("Cleaning up Calamine extractor")
        self._initialized = False
    
    async def validate_file(self, file_path: Path) -> bool:
        """
        Validate if the Excel file can be processed by Calamine.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if file can be processed
        """
        if not self.is_available:
            return False
        
        try:
            # Check file extension
            if file_path.suffix.lower() not in self.supported_formats:
                return False
            
            # Check file exists and is readable
            if not file_path.exists() or not file_path.is_file():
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
            
            # Try to open with Calamine (quick validation)
            try:
                workbook = CalamineWorkbook.from_path(str(file_path))
                sheet_names = workbook.sheet_names
                workbook.close()
                return len(sheet_names) > 0
            except Exception as e:
                logger.debug("Calamine validation failed", file_path=str(file_path), error=str(e))
                return False
            
        except Exception as e:
            logger.error("File validation error", file_path=str(file_path), error=str(e))
            return False
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """
        Extract Excel file metadata using Calamine.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            ExcelMetadata object with available file information
            
        Raises:
            ExtractionError: If metadata extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Excel metadata with Calamine", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("metadata_extraction"):
            try:
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                # Calculate file hash
                file_hash = await asyncio.get_event_loop().run_in_executor(
                    None, FileUtils.calculate_file_hash, file_path
                )
                
                # Create FileInput
                file_stat = file_path.stat()
                file_input = FileInput(
                    file_path=file_path,
                    file_size=file_stat.st_size,
                    file_type=file_path.suffix.lower(),
                    checksum=file_hash,
                    timestamp=datetime.fromtimestamp(file_stat.st_mtime)
                )
                
                # Extract metadata using Calamine
                metadata = await self._extract_workbook_metadata(file_path, file_input)
                
                logger.debug("Excel metadata extracted successfully", file_path=str(file_path))
                return metadata
                
            except Exception as e:
                logger.error("Metadata extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Metadata extraction failed for {file_path}: {e}")
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections using Calamine.
        
        Note: Calamine has limited ability to extract Power Query connections
        compared to native Excel interfaces. This provides basic detection only.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects (limited detection)
            
        Raises:
            ExtractionError: If connection extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Power Query connections with Calamine", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("connection_extraction"):
            try:
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                connections = []
                
                # Extract basic table information (limited Power Query detection)
                table_connections = await self._extract_table_connections(file_path)
                connections.extend(table_connections)
                
                # Extract named ranges that might indicate queries
                named_range_connections = await self._extract_named_range_connections(file_path)
                connections.extend(named_range_connections)
                
                logger.debug(
                    "Power Query connections extracted successfully",
                    file_path=str(file_path),
                    connection_count=len(connections)
                )
                
                logger.warning(
                    "Calamine extractor provides limited Power Query detection - "
                    "consider using OpenPyXL or XLWings extractors for comprehensive analysis"
                )
                
                return connections
                
            except Exception as e:
                logger.error("Connection extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Connection extraction failed for {file_path}: {e}")
    
    async def _extract_workbook_metadata(self, file_path: Path, file_input: FileInput) -> ExcelMetadata:
        """
        Extract workbook metadata using Calamine.
        
        Args:
            file_path: Path to the Excel file
            file_input: FileInput object with basic file info
            
        Returns:
            ExcelMetadata object
        """
        workbook = None
        try:
            # Open workbook with Calamine
            workbook = CalamineWorkbook.from_path(str(file_path))
            
            # Extract basic workbook information
            sheet_names = workbook.sheet_names
            worksheet_count = len(sheet_names)
            
            # Basic workbook properties (limited in Calamine)
            workbook_properties = {
                'title': file_path.stem,
                'application': 'Microsoft Excel',
                'extractor': 'Calamine',
                'format': file_path.suffix.lower()
            }
            
            # Detect macros based on file extension
            has_macros = file_path.suffix.lower() == '.xlsm'
            
            # Basic external connection detection (very limited)
            has_external_connections = await self._detect_external_connections(workbook)
            
            # File timestamps
            file_stat = file_path.stat()
            creation_date = datetime.fromtimestamp(file_stat.st_ctime)
            last_modified = datetime.fromtimestamp(file_stat.st_mtime)
            
            return ExcelMetadata(
                file_info=file_input,
                workbook_properties=workbook_properties,
                worksheet_count=worksheet_count,
                worksheet_names=sheet_names,
                has_macros=has_macros,
                has_external_connections=has_external_connections,
                creation_date=creation_date,
                last_modified=last_modified,
                author='',  # Not available in Calamine
                application='Microsoft Excel'
            )
            
        except Exception as e:
            raise ExtractionError(f"Failed to extract workbook metadata: {e}")
        finally:
            if workbook:
                workbook.close()
    
    async def _extract_table_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract table-based connections using Calamine.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        workbook = None
        
        try:
            workbook = CalamineWorkbook.from_path(str(file_path))
            
            for sheet_name in workbook.sheet_names:
                try:
                    # Get worksheet data
                    worksheet = workbook.get_sheet_by_name(sheet_name)
                    if not worksheet:
                        continue
                    
                    # Analyze worksheet for potential data tables
                    data_info = await self._analyze_worksheet_data(worksheet, sheet_name)
                    
                    if data_info['has_structured_data']:
                        connection = PowerQueryConnection(
                            connection_id=f"calamine_table_{sheet_name}_{hash(str(data_info))}",
                            name=f"Data Table: {sheet_name}",
                            description=f"Structured data detected in worksheet {sheet_name}",
                            connection_type=ConnectionType.TABLE.value,
                            source_info={
                                'worksheet': sheet_name,
                                'extractor': 'Calamine',
                                'row_count': data_info['row_count'],
                                'column_count': data_info['column_count'],
                                'has_headers': data_info['has_headers'],
                                'data_range': data_info['data_range']
                            },
                            m_code_raw=""  # M code not available through Calamine
                        )
                        connections.append(connection)
                
                except Exception as e:
                    logger.warning("Failed to analyze worksheet", sheet_name=sheet_name, error=str(e))
            
        except Exception as e:
            logger.warning("Failed to extract table connections", error=str(e))
        finally:
            if workbook:
                workbook.close()
        
        return connections
    
    async def _extract_named_range_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract named ranges that might indicate Power Query connections.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        workbook = None
        
        try:
            workbook = CalamineWorkbook.from_path(str(file_path))
            
            # Calamine has limited support for named ranges
            # This is a basic implementation that would need enhancement
            # based on actual Calamine API capabilities
            
            # For now, we'll create placeholder connections for common
            # Power Query naming patterns if we detect them in sheet names
            for sheet_name in workbook.sheet_names:
                # Look for common Power Query naming patterns
                if any(pattern in sheet_name.lower() for pattern in [
                    'query', 'data', 'source', 'connection', 'import', 'external'
                ]):
                    connection = PowerQueryConnection(
                        connection_id=f"calamine_named_{hash(sheet_name)}",
                        name=f"Potential Query: {sheet_name}",
                        description=f"Sheet name suggests Power Query usage: {sheet_name}",
                        connection_type=ConnectionType.QUERY.value,
                        source_info={
                            'worksheet': sheet_name,
                            'extractor': 'Calamine',
                            'detection_method': 'name_pattern',
                            'confidence': 'low'
                        },
                        m_code_raw=""
                    )
                    connections.append(connection)
            
        except Exception as e:
            logger.warning("Failed to extract named range connections", error=str(e))
        finally:
            if workbook:
                workbook.close()
        
        return connections
    
    async def _analyze_worksheet_data(self, worksheet: Any, sheet_name: str) -> Dict[str, Any]:
        """
        Analyze worksheet data to detect structured data patterns.
        
        Args:
            worksheet: Calamine worksheet object
            sheet_name: Name of the worksheet
            
        Returns:
            Dictionary with data analysis results
        """
        try:
            # Get worksheet dimensions
            data = worksheet.to_python()
            
            if not data or len(data) == 0:
                return {
                    'has_structured_data': False,
                    'row_count': 0,
                    'column_count': 0,
                    'has_headers': False,
                    'data_range': ''
                }
            
            row_count = len(data)
            column_count = max(len(row) for row in data) if data else 0
            
            # Simple heuristic for structured data detection
            has_structured_data = (
                row_count > 1 and 
                column_count > 1 and 
                row_count < 100000  # Reasonable size for analysis
            )
            
            # Simple header detection (first row has text, subsequent rows have mixed types)
            has_headers = False
            if row_count > 1 and column_count > 0:
                first_row = data[0] if data[0] else []
                second_row = data[1] if len(data) > 1 and data[1] else []
                
                # Check if first row looks like headers (mostly strings)
                first_row_strings = sum(1 for cell in first_row if isinstance(cell, str) and cell.strip())
                has_headers = first_row_strings > column_count * 0.5
            
            data_range = f"A1:{self._get_excel_column_name(column_count)}{row_count}"
            
            return {
                'has_structured_data': has_structured_data,
                'row_count': row_count,
                'column_count': column_count,
                'has_headers': has_headers,
                'data_range': data_range
            }
            
        except Exception as e:
            logger.warning("Failed to analyze worksheet data", sheet_name=sheet_name, error=str(e))
            return {
                'has_structured_data': False,
                'row_count': 0,
                'column_count': 0,
                'has_headers': False,
                'data_range': ''
            }
    
    async def _detect_external_connections(self, workbook: Any) -> bool:
        """
        Detect external connections (very basic detection with Calamine).
        
        Args:
            workbook: Calamine workbook object
            
        Returns:
            True if external connections might be present
        """
        try:
            # Very basic detection - look for sheets with names suggesting external data
            external_indicators = [
                'query', 'connection', 'external', 'data', 'import', 
                'source', 'refresh', 'pivot', 'table'
            ]
            
            for sheet_name in workbook.sheet_names:
                if any(indicator in sheet_name.lower() for indicator in external_indicators):
                    return True
            
            # Additional heuristics could be added here based on data patterns
            
        except Exception as e:
            logger.debug("Error detecting external connections", error=str(e))
        
        return False
    
    def _get_excel_column_name(self, column_number: int) -> str:
        """
        Convert column number to Excel column name (A, B, C, ..., AA, AB, etc.).
        
        Args:
            column_number: Column number (1-based)
            
        Returns:
            Excel column name
        """
        column_name = ""
        while column_number > 0:
            column_number -= 1
            column_name = chr(65 + (column_number % 26)) + column_name
            column_number //= 26
        return column_name or "A"