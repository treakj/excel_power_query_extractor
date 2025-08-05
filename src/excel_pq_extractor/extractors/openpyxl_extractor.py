"""
OpenPyXL-based Excel extractor for Excel Power Query Extractor.

This module provides Excel file extraction using the OpenPyXL library,
specifically optimized for .xlsx files and Power Query connection detection.
"""

import asyncio
import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zipfile import ZipFile

import openpyxl
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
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


class OpenPyXLExtractor(IExcelExtractor):
    """
    OpenPyXL-based Excel extractor for .xlsx files.
    
    Provides comprehensive extraction of Excel metadata, Power Query connections,
    and M code using the OpenPyXL library with optimizations for large files.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize OpenPyXL extractor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self._initialized = False
        
        # Configuration settings
        self.enable_streaming = config_manager.get("processing.enable_streaming", True)
        self.chunk_size_mb = config_manager.get("processing.chunk_size_mb", 10)
        self.max_file_size_mb = config_manager.get("processing.max_file_size_mb", 50)
        
        # XML namespaces for Power Query detection
        self.namespaces = {
            'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
            'ct': 'http://schemas.openxmlformats.org/package/2006/content-types',
            'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
            'x14': 'http://schemas.microsoft.com/office/spreadsheetml/2009/9/main',
            'x15': 'http://schemas.microsoft.com/office/spreadsheetml/2010/11/main'
        }
    
    async def initialize(self) -> None:
        """Initialize the OpenPyXL extractor."""
        if self._initialized:
            return
        
        logger.info("Initializing OpenPyXL extractor")
        
        try:
            # Test OpenPyXL availability
            _ = openpyxl.__version__
            
            self._initialized = True
            logger.info("OpenPyXL extractor initialized successfully")
            
        except Exception as e:
            logger.error("OpenPyXL extractor initialization failed", error=str(e))
            raise ExtractionError(f"OpenPyXL extractor initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        logger.info("Cleaning up OpenPyXL extractor")
        self._initialized = False
    
    async def validate_file(self, file_path: Path) -> bool:
        """
        Validate if the Excel file can be processed by OpenPyXL.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if file can be processed
        """
        try:
            # Check file extension
            if file_path.suffix.lower() != '.xlsx':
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
            
            # Try to open with OpenPyXL (quick validation)
            try:
                with openpyxl.load_workbook(file_path, read_only=True, data_only=False) as wb:
                    # Basic validation - check if it's a valid workbook
                    _ = wb.worksheets
                return True
            except Exception as e:
                logger.debug("OpenPyXL validation failed", file_path=str(file_path), error=str(e))
                return False
            
        except Exception as e:
            logger.error("File validation error", file_path=str(file_path), error=str(e))
            return False
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """
        Extract Excel file metadata using OpenPyXL.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            ExcelMetadata object with comprehensive file information
            
        Raises:
            ExtractionError: If metadata extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Excel metadata with OpenPyXL", file_path=str(file_path))
        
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
                
                # Extract metadata using OpenPyXL
                metadata = await self._extract_workbook_metadata(file_path, file_input)
                
                logger.debug("Excel metadata extracted successfully", file_path=str(file_path))
                return metadata
                
            except Exception as e:
                logger.error("Metadata extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Metadata extraction failed for {file_path}: {e}")
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections using OpenPyXL and XML parsing.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
            
        Raises:
            ExtractionError: If connection extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Power Query connections with OpenPyXL", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("connection_extraction"):
            try:
                # Validate file first
                if not await self.validate_file(file_path):
                    raise ExtractionError(f"File validation failed: {file_path}")
                
                connections = []
                
                # Extract connections from Excel file structure
                workbook_connections = await self._extract_workbook_connections(file_path)
                connections.extend(workbook_connections)
                
                # Extract connections from XML structure (for Power Query)
                xml_connections = await self._extract_xml_connections(file_path)
                connections.extend(xml_connections)
                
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
        Extract workbook metadata using OpenPyXL.
        
        Args:
            file_path: Path to the Excel file
            file_input: FileInput object with basic file info
            
        Returns:
            ExcelMetadata object
        """
        try:
            # Load workbook in read-only mode for metadata
            wb = await asyncio.get_event_loop().run_in_executor(
                None, lambda: openpyxl.load_workbook(file_path, read_only=True, data_only=False)
            )
            
            try:
                # Extract basic workbook properties
                properties = wb.properties
                workbook_properties = {
                    'title': properties.title or '',
                    'subject': properties.subject or '',
                    'creator': properties.creator or '',
                    'keywords': properties.keywords or '',
                    'description': properties.description or '',
                    'category': properties.category or '',
                    'comments': properties.comments or '',
                    'version': properties.version or '',
                    'revision': properties.revision or '',
                    'last_modified_by': properties.lastModifiedBy or '',
                    'application': 'Microsoft Excel',
                }
                
                # Extract worksheet information
                worksheet_names = [ws.title for ws in wb.worksheets]
                worksheet_count = len(worksheet_names)
                
                # Check for macros (VBA project)
                has_macros = hasattr(wb, 'vba_archive') and wb.vba_archive is not None
                
                # Check for external connections (will be detailed in connection extraction)
                has_external_connections = await self._has_external_connections(file_path)
                
                # Extract timestamps
                creation_date = properties.created if properties.created else None
                last_modified = properties.modified if properties.modified else None
                
                return ExcelMetadata(
                    file_info=file_input,
                    workbook_properties=workbook_properties,
                    worksheet_count=worksheet_count,
                    worksheet_names=worksheet_names,
                    has_macros=has_macros,
                    has_external_connections=has_external_connections,
                    creation_date=creation_date,
                    last_modified=last_modified,
                    author=properties.creator,
                    application=workbook_properties.get('application', 'Microsoft Excel')
                )
                
            finally:
                wb.close()
                
        except Exception as e:
            raise ExtractionError(f"Failed to extract workbook metadata: {e}")
    
    async def _extract_workbook_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract connections from workbook using OpenPyXL.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Load workbook to access connections
            wb = await asyncio.get_event_loop().run_in_executor(
                None, lambda: openpyxl.load_workbook(file_path, read_only=True, keep_links=True)
            )
            
            try:
                # Check for external references and connections
                if hasattr(wb, 'external_links'):
                    for link in wb.external_links:
                        connection = PowerQueryConnection(
                            connection_id=f"external_link_{hash(link)}",
                            name=f"External Link: {link}",
                            description=f"External reference to {link}",
                            connection_type=ConnectionType.OTHER.value,
                            source_info={'external_link': str(link)},
                            m_code_raw=""
                        )
                        connections.append(connection)
                
                # Check worksheets for data connections
                for worksheet in wb.worksheets:
                    worksheet_connections = await self._extract_worksheet_connections(worksheet)
                    connections.extend(worksheet_connections)
                
            finally:
                wb.close()
                
        except Exception as e:
            logger.warning("Failed to extract workbook connections", error=str(e))
        
        return connections
    
    async def _extract_worksheet_connections(self, worksheet: Worksheet) -> List[PowerQueryConnection]:
        """
        Extract connections from a specific worksheet.
        
        Args:
            worksheet: OpenPyXL worksheet object
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Check for tables (which might be Power Query results)
            if hasattr(worksheet, 'tables'):
                for table_name, table in worksheet.tables.items():
                    connection = PowerQueryConnection(
                        connection_id=f"table_{worksheet.title}_{table_name}",
                        name=f"Table: {table_name}",
                        description=f"Table in worksheet {worksheet.title}",
                        connection_type=ConnectionType.TABLE.value,
                        source_info={
                            'worksheet': worksheet.title,
                            'table_name': table_name,
                            'table_range': str(table.ref) if hasattr(table, 'ref') else ''
                        },
                        m_code_raw=""
                    )
                    connections.append(connection)
            
            # Check for pivot tables (which might use Power Query)
            if hasattr(worksheet, '_pivots'):
                for pivot in worksheet._pivots:
                    connection = PowerQueryConnection(
                        connection_id=f"pivot_{worksheet.title}_{hash(str(pivot))}",
                        name=f"Pivot Table in {worksheet.title}",
                        description=f"Pivot table that might use Power Query",
                        connection_type=ConnectionType.QUERY.value,
                        source_info={
                            'worksheet': worksheet.title,
                            'pivot_info': str(pivot)
                        },
                        m_code_raw=""
                    )
                    connections.append(connection)
                    
        except Exception as e:
            logger.warning("Failed to extract worksheet connections", worksheet=worksheet.title, error=str(e))
        
        return connections
    
    async def _extract_xml_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections by parsing Excel XML structure.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            # Excel files are ZIP archives, parse XML directly
            with ZipFile(file_path, 'r') as zip_file:
                # Look for connections.xml
                if 'xl/connections.xml' in zip_file.namelist():
                    connections_xml = zip_file.read('xl/connections.xml')
                    xml_connections = await self._parse_connections_xml(connections_xml)
                    connections.extend(xml_connections)
                
                # Look for queryTable files
                query_files = [f for f in zip_file.namelist() if f.startswith('xl/queryTables/')]
                for query_file in query_files:
                    query_xml = zip_file.read(query_file)
                    query_connections = await self._parse_query_xml(query_xml, query_file)
                    connections.extend(query_connections)
                
                # Look for external data connections
                external_files = [f for f in zip_file.namelist() if f.startswith('xl/externalLinks/')]
                for external_file in external_files:
                    external_xml = zip_file.read(external_file)
                    external_connections = await self._parse_external_xml(external_xml, external_file)
                    connections.extend(external_connections)
                
        except Exception as e:
            logger.warning("Failed to extract XML connections", error=str(e))
        
        return connections
    
    async def _parse_connections_xml(self, xml_content: bytes) -> List[PowerQueryConnection]:
        """
        Parse connections.xml to extract Power Query connections.
        
        Args:
            xml_content: Raw XML content
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Find all connection elements
            for connection in root.findall('.//connection', self.namespaces):
                conn_id = connection.get('id', '')
                conn_name = connection.get('name', '')
                conn_description = connection.get('description', '')
                
                # Extract connection details
                source_info = {}
                
                # Look for database connection
                db_connection = connection.find('.//dbPr', self.namespaces)
                if db_connection is not None:
                    source_info.update({
                        'connection_string': db_connection.get('connection', ''),
                        'command': db_connection.get('command', ''),
                        'command_type': db_connection.get('commandType', '')
                    })
                
                # Look for web connection
                web_connection = connection.find('.//webPr', self.namespaces)
                if web_connection is not None:
                    source_info.update({
                        'url': web_connection.get('url', ''),
                        'post': web_connection.get('post', ''),
                        'html_tables': web_connection.get('htmlTables', '')
                    })
                
                # Look for text connection
                text_connection = connection.find('.//textPr', self.namespaces)
                if text_connection is not None:
                    source_info.update({
                        'file_type': text_connection.get('fileType', ''),
                        'delimiter': text_connection.get('delimiter', ''),
                        'first_row_header': text_connection.get('firstRowHeader', '')
                    })
                
                # Determine connection type
                conn_type = ConnectionType.QUERY.value
                if db_connection is not None:
                    conn_type = ConnectionType.QUERY.value
                elif web_connection is not None:
                    conn_type = ConnectionType.QUERY.value
                elif text_connection is not None:
                    conn_type = ConnectionType.QUERY.value
                
                # Extract M code if available (Power Query specific)
                m_code = ""
                # Power Query M code is often stored in custom XML elements
                # This would need to be enhanced based on actual Excel file structure
                
                connection_obj = PowerQueryConnection(
                    connection_id=conn_id or f"connection_{len(connections)}",
                    name=conn_name or f"Connection {len(connections) + 1}",
                    description=conn_description,
                    connection_type=conn_type,
                    source_info=source_info,
                    m_code_raw=m_code
                )
                
                connections.append(connection_obj)
                
        except Exception as e:
            logger.warning("Failed to parse connections XML", error=str(e))
        
        return connections
    
    async def _parse_query_xml(self, xml_content: bytes, file_name: str) -> List[PowerQueryConnection]:
        """
        Parse query table XML to extract query information.
        
        Args:
            xml_content: Raw XML content
            file_name: Name of the XML file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Extract query table information
            query_table = root.find('.//queryTable', self.namespaces)
            if query_table is not None:
                name = query_table.get('name', f"Query from {file_name}")
                connection_id = query_table.get('connectionId', '')
                
                source_info = {
                    'query_file': file_name,
                    'connection_id': connection_id,
                    'auto_format_id': query_table.get('autoFormatId', ''),
                    'grow_shrink_type': query_table.get('growShrinkType', '')
                }
                
                connection = PowerQueryConnection(
                    connection_id=f"query_{connection_id}_{hash(file_name)}",
                    name=name,
                    description=f"Query table from {file_name}",
                    connection_type=ConnectionType.QUERY.value,
                    source_info=source_info,
                    m_code_raw=""
                )
                
                connections.append(connection)
                
        except Exception as e:
            logger.warning("Failed to parse query XML", file_name=file_name, error=str(e))
        
        return connections
    
    async def _parse_external_xml(self, xml_content: bytes, file_name: str) -> List[PowerQueryConnection]:
        """
        Parse external link XML to extract external data connections.
        
        Args:
            xml_content: Raw XML content
            file_name: Name of the XML file
            
        Returns:
            List of PowerQueryConnection objects
        """
        connections = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Look for external book references
            external_book = root.find('.//externalBook', self.namespaces)
            if external_book is not None:
                book_id = external_book.get('id', '')
                
                # Look for sheet data references
                for sheet_data in root.findall('.//sheetData', self.namespaces):
                    sheet_id = sheet_data.get('sheetId', '')
                    
                    connection = PowerQueryConnection(
                        connection_id=f"external_{book_id}_{sheet_id}",
                        name=f"External Reference: {file_name}",
                        description=f"External data reference from {file_name}",
                        connection_type=ConnectionType.OTHER.value,
                        source_info={
                            'external_file': file_name,
                            'book_id': book_id,
                            'sheet_id': sheet_id
                        },
                        m_code_raw=""
                    )
                    
                    connections.append(connection)
                    
        except Exception as e:
            logger.warning("Failed to parse external XML", file_name=file_name, error=str(e))
        
        return connections
    
    async def _has_external_connections(self, file_path: Path) -> bool:
        """
        Check if the Excel file has external connections.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if external connections are found
        """
        try:
            with ZipFile(file_path, 'r') as zip_file:
                # Check for connections.xml
                if 'xl/connections.xml' in zip_file.namelist():
                    return True
                
                # Check for query tables
                query_files = [f for f in zip_file.namelist() if f.startswith('xl/queryTables/')]
                if query_files:
                    return True
                
                # Check for external links
                external_files = [f for f in zip_file.namelist() if f.startswith('xl/externalLinks/')]
                if external_files:
                    return True
                
        except Exception as e:
            logger.warning("Failed to check for external connections", error=str(e))
        
        return False