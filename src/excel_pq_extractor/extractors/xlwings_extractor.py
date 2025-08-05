"""
XLWings-based Excel extractor for Excel Power Query Extractor.

This module provides Excel file extraction using XLWings with COM integration,
specifically optimized for .xlsm and .xlsb files and native Power Query access.
Windows-only implementation.
"""

import asyncio
import hashlib
import platform
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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

# Conditional imports for Windows-only dependencies
if platform.system() == "Windows":
    try:
        import xlwings as xw
        from xlwings import Book, App
        XLWINGS_AVAILABLE = True
    except ImportError:
        XLWINGS_AVAILABLE = False
        logger.warning("XLWings not available - Windows COM integration disabled")
else:
    XLWINGS_AVAILABLE = False
    logger.info("XLWings extractor not available on non-Windows platforms")


class XLWingsExtractor(IExcelExtractor):
    """
    XLWings-based Excel extractor for .xlsm and .xlsb files.
    
    Provides comprehensive extraction using Excel's native COM interface
    through XLWings, enabling access to Power Query connections, M code,
    and advanced Excel features. Windows-only implementation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize XLWings extractor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self._initialized = False
        self._excel_app: Optional[Any] = None
        
        # Configuration settings
        self.visible = config_manager.get("excel.com_visible", False)
        self.add_book = config_manager.get("excel.com_add_book", False)
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        
        # Supported formats for this extractor
        self.supported_formats = ['.xlsm', '.xlsb']
        
        # Check platform compatibility
        self.is_available = XLWINGS_AVAILABLE and platform.system() == "Windows"
    
    async def initialize(self) -> None:
        """Initialize the XLWings extractor."""
        if self._initialized:
            return
        
        if not self.is_available:
            raise ExtractionError(
                "XLWings extractor not available - requires Windows platform and XLWings library"
            )
        
        logger.info("Initializing XLWings extractor")
        
        try:
            # Initialize Excel application
            self._excel_app = xw.App(visible=self.visible, add_book=self.add_book)
            
            # Configure Excel application settings
            self._excel_app.display_alerts = False
            self._excel_app.screen_updating = False
            self._excel_app.calculation = 'manual'
            
            self._initialized = True
            logger.info("XLWings extractor initialized successfully")
            
        except Exception as e:
            logger.error("XLWings extractor initialization failed", error=str(e))
            raise ExtractionError(f"XLWings extractor initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        logger.info("Cleaning up XLWings extractor")
        
        try:
            if self._excel_app:
                # Close all workbooks
                for book in self._excel_app.books:
                    try:
                        book.close()
                    except Exception as e:
                        logger.warning("Failed to close workbook", error=str(e))
                
                # Quit Excel application
                self._excel_app.quit()
                self._excel_app = None
                
        except Exception as e:
            logger.warning("Error during XLWings cleanup", error=str(e))
        
        self._initialized = False
    
    async def validate_file(self, file_path: Path) -> bool:
        """
        Validate if the Excel file can be processed by XLWings.
        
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
            
            # Try to open with XLWings (quick validation)
            if not self._initialized:
                await self.initialize()
            
            try:
                book = self._excel_app.books.open(str(file_path), read_only=True)
                book.close()
                return True
            except Exception as e:
                logger.debug("XLWings validation failed", file_path=str(file_path), error=str(e))
                return False
            
        except Exception as e:
            logger.error("File validation error", file_path=str(file_path), error=str(e))
            return False
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """
        Extract Excel file metadata using XLWings.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            ExcelMetadata object with comprehensive file information
            
        Raises:
            ExtractionError: If metadata extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Excel metadata with XLWings", file_path=str(file_path))
        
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
                
                # Extract metadata using XLWings
                metadata = await self._extract_workbook_metadata(file_path, file_input)
                
                logger.debug("Excel metadata extracted successfully", file_path=str(file_path))
                return metadata
                
            except Exception as e:
                logger.error("Metadata extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Metadata extraction failed for {file_path}: {e}")
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections using XLWings COM interface.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
            
        Raises:
            ExtractionError: If connection extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Power Query connections with XLWings", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("connection_extraction"):
            try:
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                connections = []
                
                # Open workbook
                book = self._excel_app.books.open(str(file_path), read_only=True)
                
                try:
                    # Extract Power Query connections
                    pq_connections = await self._extract_power_query_connections(book)
                    connections.extend(pq_connections)
                    
                    # Extract other data connections
                    data_connections = await self._extract_data_connections(book)
                    connections.extend(data_connections)
                    
                    # Extract pivot table connections
                    pivot_connections = await self._extract_pivot_connections(book)
                    connections.extend(pivot_connections)
                    
                finally:
                    book.close()
                
                logger.debug(
                    "Power Query connections extracted successfully",
                    file_path=str(file_path),
                    connection_count=len(connections)
                )
                
                return connections
                
            except Exception as e:
                logger.error("Connection extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Connection extraction failed for {file_path}: {e}")
    
    async def _extract_workbook_metadata(self, file_path: Path, file_input: FileInput) -> ExcelMetadata:
        """
        Extract workbook metadata using XLWings.
        
        Args:
            file_path: Path to the Excel file
            file_input: FileInput object with basic file info
            
        Returns:
            ExcelMetadata object
        """
        book = None
        try:
            # Open workbook
            book = self._excel_app.books.open(str(file_path), read_only=True)
            
            # Extract built-in document properties
            builtin_props = book.api.BuiltinDocumentProperties
            workbook_properties = {}
            
            # Common built-in properties
            property_names = [
                'Title', 'Subject', 'Author', 'Keywords', 'Comments',
                'Category', 'Company', 'Manager', 'Application Name',
                'Creation Date', 'Last Save Time', 'Last Author'
            ]
            
            for prop_name in property_names:
                try:
                    prop_value = builtin_props(prop_name).Value
                    workbook_properties[prop_name.lower().replace(' ', '_')] = str(prop_value) if prop_value else ''
                except Exception:
                    workbook_properties[prop_name.lower().replace(' ', '_')] = ''
            
            # Extract worksheet information
            worksheet_names = [sheet.name for sheet in book.sheets]
            worksheet_count = len(worksheet_names)
            
            # Check for macros (VBA project)
            has_macros = False
            try:
                vba_project = book.api.VBProject
                has_macros = vba_project.VBComponents.Count > 1  # More than just ThisWorkbook
            except Exception:
                has_macros = file_path.suffix.lower() == '.xlsm'
            
            # Check for external connections
            has_external_connections = await self._has_external_connections(book)
            
            # Extract timestamps
            creation_date = None
            last_modified = None
            try:
                creation_date = builtin_props('Creation Date').Value
                last_modified = builtin_props('Last Save Time').Value
            except Exception:
                pass
            
            return ExcelMetadata(
                file_info=file_input,
                workbook_properties=workbook_properties,
                worksheet_count=worksheet_count,
                worksheet_names=worksheet_names,
                has_macros=has_macros,
                has_external_connections=has_external_connections,
                creation_date=creation_date,
                last_modified=last_modified,
                author=workbook_properties.get('author', ''),
                application=workbook_properties.get('application_name', 'Microsoft Excel')
            )
            
        except Exception as e:
            raise ExtractionError(f"Failed to extract workbook metadata: {e}")
        finally:
            if book:
                book.close()
    
    async def _extract_power_query_connections(self, book: Any) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections using Excel COM interface.
        
        Args:
            book: XLWings book object
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Access Excel's Workbook Queries collection (Power Query)
            workbook_queries = book.api.Queries
            
            for i in range(1, workbook_queries.Count + 1):
                try:
                    query = workbook_queries.Item(i)
                    
                    # Extract query information
                    query_name = query.Name
                    query_description = getattr(query, 'Description', '')
                    
                    # Extract M code (Formula)
                    m_code = ""
                    try:
                        m_code = query.Formula
                    except Exception as e:
                        logger.debug("Failed to extract M code", query_name=query_name, error=str(e))
                    
                    # Extract connection information
                    source_info = {
                        'query_type': 'Power Query',
                        'refresh_on_file_open': getattr(query, 'RefreshOnFileOpen', False),
                        'enable_refresh': getattr(query, 'EnableRefresh', True),
                    }
                    
                    # Get last refresh information
                    last_refresh = None
                    refresh_status = "unknown"
                    try:
                        # This might not be directly available, would need to check connections
                        pass
                    except Exception:
                        pass
                    
                    connection = PowerQueryConnection(
                        connection_id=f"pq_{hash(query_name)}",
                        name=query_name,
                        description=query_description or f"Power Query: {query_name}",
                        connection_type=ConnectionType.QUERY.value,
                        source_info=source_info,
                        last_refresh=last_refresh,
                        refresh_status=refresh_status,
                        m_code_raw=m_code
                    )
                    
                    connections.append(connection)
                    
                except Exception as e:
                    logger.warning("Failed to extract Power Query", index=i, error=str(e))
            
        except Exception as e:
            logger.warning("Failed to access Power Query connections", error=str(e))
        
        return connections
    
    async def _extract_data_connections(self, book: Any) -> List[PowerQueryConnection]:
        """
        Extract data connections from workbook.
        
        Args:
            book: XLWings book object
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Access Excel's WorkbookConnection collection
            workbook_connections = book.api.Connections
            
            for i in range(1, workbook_connections.Count + 1):
                try:
                    connection = workbook_connections.Item(i)
                    
                    conn_name = connection.Name
                    conn_description = getattr(connection, 'Description', '')
                    
                    # Extract connection details
                    source_info = {
                        'connection_type': 'Data Connection',
                        'ole_db_connection': hasattr(connection, 'OLEDBConnection'),
                        'odbc_connection': hasattr(connection, 'ODBCConnection'),
                        'text_connection': hasattr(connection, 'TextConnection'),
                        'web_connection': hasattr(connection, 'WebConnection'),
                    }
                    
                    # Extract specific connection properties
                    if hasattr(connection, 'OLEDBConnection'):
                        ole_conn = connection.OLEDBConnection
                        source_info.update({
                            'connection_string': getattr(ole_conn, 'Connection', ''),
                            'command_text': getattr(ole_conn, 'CommandText', ''),
                            'command_type': getattr(ole_conn, 'CommandType', '')
                        })
                    
                    if hasattr(connection, 'ODBCConnection'):
                        odbc_conn = connection.ODBCConnection
                        source_info.update({
                            'connection_string': getattr(odbc_conn, 'Connection', ''),
                            'sql': getattr(odbc_conn, 'Sql', '')
                        })
                    
                    if hasattr(connection, 'TextConnection'):
                        text_conn = connection.TextConnection
                        source_info.update({
                            'text_file_path': getattr(text_conn, 'TextFilePath', ''),
                            'text_file_column_data_types': getattr(text_conn, 'TextFileColumnDataTypes', ''),
                            'text_file_comma_delimiter': getattr(text_conn, 'TextFileCommaDelimiter', False)
                        })
                    
                    if hasattr(connection, 'WebConnection'):
                        web_conn = connection.WebConnection
                        source_info.update({
                            'url': getattr(web_conn, 'URL', ''),
                            'web_selection_type': getattr(web_conn, 'WebSelectionType', ''),
                            'web_formatting': getattr(web_conn, 'WebFormatting', '')
                        })
                    
                    # Get refresh information
                    last_refresh = None
                    refresh_status = "unknown"
                    try:
                        last_refresh = getattr(connection, 'RefreshDate', None)
                        refresh_status = "success" if last_refresh else "unknown"
                    except Exception:
                        pass
                    
                    connection_obj = PowerQueryConnection(
                        connection_id=f"data_conn_{hash(conn_name)}",
                        name=conn_name,
                        description=conn_description or f"Data Connection: {conn_name}",
                        connection_type=ConnectionType.QUERY.value,
                        source_info=source_info,
                        last_refresh=last_refresh,
                        refresh_status=refresh_status,
                        m_code_raw=""  # Data connections typically don't have M code
                    )
                    
                    connections.append(connection_obj)
                    
                except Exception as e:
                    logger.warning("Failed to extract data connection", index=i, error=str(e))
            
        except Exception as e:
            logger.warning("Failed to access data connections", error=str(e))
        
        return connections
    
    async def _extract_pivot_connections(self, book: Any) -> List[PowerQueryConnection]:
        """
        Extract pivot table connections that might use Power Query.
        
        Args:
            book: XLWings book object
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Check each worksheet for pivot tables
            for sheet in book.sheets:
                try:
                    pivot_tables = sheet.api.PivotTables()
                    
                    for i in range(1, pivot_tables.Count + 1):
                        try:
                            pivot_table = pivot_tables.Item(i)
                            pivot_name = pivot_table.Name
                            
                            # Check if pivot table uses external data
                            source_info = {
                                'pivot_table': True,
                                'worksheet': sheet.name,
                                'pivot_name': pivot_name,
                                'source_type': getattr(pivot_table, 'SourceType', 'unknown')
                            }
                            
                            # Try to get connection information
                            try:
                                pivot_cache = pivot_table.PivotCache()
                                if hasattr(pivot_cache, 'Connection'):
                                    source_info['connection_string'] = pivot_cache.Connection
                                if hasattr(pivot_cache, 'CommandText'):
                                    source_info['command_text'] = pivot_cache.CommandText
                            except Exception:
                                pass
                            
                            connection = PowerQueryConnection(
                                connection_id=f"pivot_{sheet.name}_{hash(pivot_name)}",
                                name=f"Pivot Table: {pivot_name}",
                                description=f"Pivot table in worksheet {sheet.name}",
                                connection_type=ConnectionType.TABLE.value,
                                source_info=source_info,
                                m_code_raw=""
                            )
                            
                            connections.append(connection)
                            
                        except Exception as e:
                            logger.warning("Failed to extract pivot table", index=i, error=str(e))
                    
                except Exception as e:
                    logger.debug("No pivot tables in worksheet", worksheet=sheet.name, error=str(e))
            
        except Exception as e:
            logger.warning("Failed to extract pivot connections", error=str(e))
        
        return connections
    
    async def _has_external_connections(self, book: Any) -> bool:
        """
        Check if the workbook has external connections.
        
        Args:
            book: XLWings book object
            
        Returns:
            True if external connections are found
        """
        try:
            # Check for workbook connections
            if hasattr(book.api, 'Connections') and book.api.Connections.Count > 0:
                return True
            
            # Check for Power Query connections
            if hasattr(book.api, 'Queries') and book.api.Queries.Count > 0:
                return True
            
            # Check for external links
            if hasattr(book.api, 'LinkSources'):
                try:
                    link_sources = book.api.LinkSources()
                    if link_sources and len(link_sources) > 0:
                        return True
                except Exception:
                    pass
            
        except Exception as e:
            logger.debug("Error checking external connections", error=str(e))
        
        return False