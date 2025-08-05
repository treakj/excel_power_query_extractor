"""
Comprehensive unit tests for Excel extractors.

This module tests all Excel extraction components including different
extractor implementations, error handling, and performance characteristics.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from pathlib import Path
from typing import List, Dict, Any
import tempfile
import zipfile
import io
from datetime import datetime

from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor
from excel_pq_extractor.extractors.openpyxl_extractor import OpenpyxlExtractor
from excel_pq_extractor.extractors.calamine_extractor import CalamineExtractor
from excel_pq_extractor.extractors.metadata_extractor import MetadataExtractor
from excel_pq_extractor.extractors.connection_extractor import ConnectionExtractor
from excel_pq_extractor.extractors.extractor_factory import ExtractorFactory
from excel_pq_extractor.core.models import (
    FileInput, ExcelMetadata, PowerQueryConnection, FileType
)
from excel_pq_extractor.core.exceptions import (
    ExtractionError, UnsupportedFileTypeError, FileCorruptionError
)
from excel_pq_extractor.utils.config import ConfigurationManager


class TestExcelExtractorBase:
    """Test base Excel extractor functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 50,
            "timeout_seconds": 300,
            "enable_parallel_processing": True
        }
        return config
    
    @pytest.fixture
    def base_extractor(self, mock_config):
        """Create base extractor instance."""
        return ExcelExtractor(mock_config)
    
    @pytest.mark.asyncio
    async def test_extractor_initialization(self, base_extractor):
        """Test extractor initialization."""
        await base_extractor.initialize()
        assert base_extractor._initialized is True
        
        await base_extractor.cleanup()
        assert base_extractor._initialized is False
    
    @pytest.mark.asyncio
    async def test_extract_not_implemented(self, base_extractor):
        """Test that base extract method raises NotImplementedError."""
        test_file = Path("test.xlsx")
        
        with pytest.raises(NotImplementedError):
            await base_extractor.extract(test_file)
    
    def test_supported_formats(self, base_extractor):
        """Test supported file formats."""
        formats = base_extractor.get_supported_formats()
        assert isinstance(formats, list)
        assert ".xlsx" in formats
        assert ".xlsm" in formats
        assert ".xlsb" in formats
    
    def test_validate_file_size(self, base_extractor, temp_dir):
        """Test file size validation."""
        # Create a small test file
        small_file = temp_dir / "small.xlsx"
        small_file.write_bytes(b"PK\x03\x04" + b"x" * 1000)  # 1KB file
        
        # Should not raise exception
        base_extractor._validate_file_size(small_file)
        
        # Mock large file
        with patch.object(Path, 'stat') as mock_stat:
            mock_stat.return_value.st_size = 100 * 1024 * 1024  # 100MB
            
            with pytest.raises(ExtractionError, match="File size exceeds maximum"):
                base_extractor._validate_file_size(small_file)
    
    def test_validate_file_format(self, base_extractor, temp_dir):
        """Test file format validation."""
        # Valid formats
        xlsx_file = temp_dir / "test.xlsx"
        xlsx_file.write_bytes(b"test")
        base_extractor._validate_file_format(xlsx_file)
        
        xlsm_file = temp_dir / "test.xlsm"
        xlsm_file.write_bytes(b"test")
        base_extractor._validate_file_format(xlsm_file)
        
        # Invalid format
        txt_file = temp_dir / "test.txt"
        txt_file.write_bytes(b"test")
        
        with pytest.raises(UnsupportedFileTypeError):
            base_extractor._validate_file_format(txt_file)


class TestOpenpyxlExtractor:
    """Test Openpyxl-based extractor."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 50,
            "timeout_seconds": 300,
            "read_only": True,
            "data_only": False
        }
        return config
    
    @pytest.fixture
    def openpyxl_extractor(self, mock_config):
        """Create Openpyxl extractor instance."""
        return OpenpyxlExtractor(mock_config)
    
    @pytest.mark.asyncio
    async def test_extract_valid_file(self, openpyxl_extractor, sample_excel_files):
        """Test extraction from valid Excel file."""
        await openpyxl_extractor.initialize()
        
        # Use the simple Excel file from fixtures
        excel_file = sample_excel_files["simple"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            # Mock workbook structure
            mock_workbook = Mock()
            mock_workbook.sheetnames = ["Sheet1", "Data"]
            mock_workbook.properties.title = "Test Workbook"
            mock_workbook.properties.creator = "Test User"
            mock_workbook.properties.created = datetime.now()
            mock_workbook.properties.modified = datetime.now()
            
            # Mock worksheet
            mock_worksheet = Mock()
            mock_worksheet.title = "Sheet1"
            mock_workbook["Sheet1"] = mock_worksheet
            mock_workbook.worksheets = [mock_worksheet]
            
            mock_load.return_value = mock_workbook
            
            result = await openpyxl_extractor.extract(excel_file)
            
            assert isinstance(result, ExcelMetadata)
            assert result.worksheet_count == 1
            assert "Sheet1" in result.worksheet_names
            assert result.workbook_properties["title"] == "Test Workbook"
            
            mock_load.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_extract_corrupted_file(self, openpyxl_extractor, sample_excel_files):
        """Test extraction from corrupted Excel file."""
        await openpyxl_extractor.initialize()
        
        corrupted_file = sample_excel_files["corrupted"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_load.side_effect = Exception("File is corrupted")
            
            with pytest.raises(FileCorruptionError):
                await openpyxl_extractor.extract(corrupted_file)
    
    @pytest.mark.asyncio
    async def test_extract_with_macros(self, openpyxl_extractor, sample_excel_files):
        """Test extraction from Excel file with macros."""
        await openpyxl_extractor.initialize()
        
        macro_file = sample_excel_files["complex"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_workbook = Mock()
            mock_workbook.sheetnames = ["Sheet1"]
            mock_workbook.properties.title = "Macro Workbook"
            
            # Mock VBA project presence
            mock_workbook.vba_archive = Mock()
            
            mock_load.return_value = mock_workbook
            
            result = await openpyxl_extractor.extract(macro_file)
            
            assert result.has_macros is True
    
    @pytest.mark.asyncio
    async def test_extract_performance_large_file(self, openpyxl_extractor, sample_excel_files):
        """Test extraction performance with large file."""
        await openpyxl_extractor.initialize()
        
        large_file = sample_excel_files["performance_test"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_workbook = Mock()
            mock_workbook.sheetnames = ["Sheet1"] * 10  # Many sheets
            mock_workbook.properties.title = "Large Workbook"
            
            mock_load.return_value = mock_workbook
            
            import time
            start_time = time.time()
            
            result = await openpyxl_extractor.extract(large_file)
            
            end_time = time.time()
            extraction_time = end_time - start_time
            
            # Should complete within reasonable time
            assert extraction_time < 10.0  # 10 seconds max
            assert isinstance(result, ExcelMetadata)


class TestCalamineExtractor:
    """Test Calamine-based extractor."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 50,
            "timeout_seconds": 300,
            "use_calamine": True
        }
        return config
    
    @pytest.fixture
    def calamine_extractor(self, mock_config):
        """Create Calamine extractor instance."""
        return CalamineExtractor(mock_config)
    
    @pytest.mark.asyncio
    async def test_extract_xlsx_file(self, calamine_extractor, sample_excel_files):
        """Test extraction from XLSX file using Calamine."""
        await calamine_extractor.initialize()
        
        xlsx_file = sample_excel_files["simple"]
        
        with patch('calamine.open_workbook') as mock_open:
            mock_workbook = Mock()
            mock_workbook.sheet_names = ["Sheet1", "Data"]
            
            # Mock worksheet data
            mock_worksheet = Mock()
            mock_worksheet.name = "Sheet1"
            mock_workbook.worksheet_by_name.return_value = mock_worksheet
            
            mock_open.return_value = mock_workbook
            
            result = await calamine_extractor.extract(xlsx_file)
            
            assert isinstance(result, ExcelMetadata)
            assert len(result.worksheet_names) == 2
            assert "Sheet1" in result.worksheet_names
            assert "Data" in result.worksheet_names
    
    @pytest.mark.asyncio
    async def test_extract_xlsb_file(self, calamine_extractor, sample_excel_files):
        """Test extraction from XLSB file using Calamine."""
        await calamine_extractor.initialize()
        
        xlsb_file = sample_excel_files["large"]  # This is .xlsb format
        
        with patch('calamine.open_workbook') as mock_open:
            mock_workbook = Mock()
            mock_workbook.sheet_names = ["BinarySheet"]
            
            mock_open.return_value = mock_workbook
            
            result = await calamine_extractor.extract(xlsb_file)
            
            assert isinstance(result, ExcelMetadata)
            assert "BinarySheet" in result.worksheet_names
    
    @pytest.mark.asyncio
    async def test_calamine_error_handling(self, calamine_extractor, sample_excel_files):
        """Test Calamine error handling."""
        await calamine_extractor.initialize()
        
        test_file = sample_excel_files["corrupted"]
        
        with patch('calamine.open_workbook') as mock_open:
            mock_open.side_effect = Exception("Calamine parsing error")
            
            with pytest.raises(ExtractionError):
                await calamine_extractor.extract(test_file)


class TestMetadataExtractor:
    """Test metadata extraction functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "extract_properties": True,
            "extract_statistics": True,
            "calculate_checksums": True
        }
        return config
    
    @pytest.fixture
    def metadata_extractor(self, mock_config):
        """Create metadata extractor instance."""
        return MetadataExtractor(mock_config)
    
    @pytest.mark.asyncio
    async def test_extract_file_metadata(self, metadata_extractor, sample_excel_files):
        """Test file metadata extraction."""
        await metadata_extractor.initialize()
        
        test_file = sample_excel_files["simple"]
        
        file_input = await metadata_extractor.extract_file_info(test_file)
        
        assert isinstance(file_input, FileInput)
        assert file_input.file_path == test_file
        assert file_input.file_size > 0
        assert file_input.file_type == ".xlsx"
        assert len(file_input.checksum) > 0
        assert isinstance(file_input.timestamp, datetime)
    
    @pytest.mark.asyncio
    async def test_extract_workbook_properties(self, metadata_extractor, sample_excel_files):
        """Test workbook properties extraction."""
        await metadata_extractor.initialize()
        
        test_file = sample_excel_files["with_queries"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_workbook = Mock()
            mock_workbook.properties.title = "Test Workbook"
            mock_workbook.properties.subject = "Testing"
            mock_workbook.properties.creator = "Test User"
            mock_workbook.properties.company = "Test Company"
            mock_workbook.properties.created = datetime(2023, 1, 1)
            mock_workbook.properties.modified = datetime(2023, 12, 1)
            
            mock_load.return_value = mock_workbook
            
            properties = await metadata_extractor.extract_workbook_properties(test_file)
            
            assert properties["title"] == "Test Workbook"
            assert properties["subject"] == "Testing"
            assert properties["creator"] == "Test User"
            assert properties["company"] == "Test Company"
    
    @pytest.mark.asyncio
    async def test_calculate_file_checksum(self, metadata_extractor, temp_dir):
        """Test file checksum calculation."""
        await metadata_extractor.initialize()
        
        # Create test file with known content
        test_file = temp_dir / "checksum_test.xlsx"
        test_content = b"test content for checksum"
        test_file.write_bytes(test_content)
        
        checksum = await metadata_extractor.calculate_checksum(test_file)
        
        assert isinstance(checksum, str)
        assert len(checksum) > 0
        
        # Same content should produce same checksum
        checksum2 = await metadata_extractor.calculate_checksum(test_file)
        assert checksum == checksum2
        
        # Different content should produce different checksum
        test_file2 = temp_dir / "checksum_test2.xlsx"
        test_file2.write_bytes(b"different content")
        
        checksum3 = await metadata_extractor.calculate_checksum(test_file2)
        assert checksum != checksum3


class TestConnectionExtractor:
    """Test Power Query connection extraction."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "extract_connections": True,
            "extract_m_code": True,
            "validate_connections": True
        }
        return config
    
    @pytest.fixture
    def connection_extractor(self, mock_config):
        """Create connection extractor instance."""
        return ConnectionExtractor(mock_config)
    
    @pytest.mark.asyncio
    async def test_extract_power_query_connections(self, connection_extractor, sample_excel_files):
        """Test Power Query connection extraction."""
        await connection_extractor.initialize()
        
        test_file = sample_excel_files["with_queries"]
        
        # Mock the Excel file structure with Power Query connections
        with patch('zipfile.ZipFile') as mock_zip:
            mock_zip_instance = Mock()
            
            # Mock connections.xml content
            connections_xml = '''<?xml version="1.0" encoding="UTF-8"?>
            <connections>
                <connection id="1" name="Query1" type="5">
                    <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=Query1"/>
                </connection>
                <connection id="2" name="Query2" type="5">
                    <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=Query2"/>
                </connection>
            </connections>'''
            
            # Mock M code content
            m_code_content = '''
            section Section1;
            
            shared Query1 = let
                Source = Excel.CurrentWorkbook(){[Name="Table1"]}[Content]
            in
                Source;
            
            shared Query2 = let
                Source = Web.Contents("https://api.example.com/data")
            in
                Source;
            '''
            
            mock_zip_instance.namelist.return_value = [
                'xl/connections.xml',
                'customizations/customizations.xml',
                'customizations/item1.m'
            ]
            
            def mock_read(filename):
                if filename == 'xl/connections.xml':
                    return connections_xml.encode('utf-8')
                elif filename == 'customizations/item1.m':
                    return m_code_content.encode('utf-8')
                return b''
            
            mock_zip_instance.read.side_effect = mock_read
            mock_zip.return_value.__enter__.return_value = mock_zip_instance
            
            connections = await connection_extractor.extract_connections(test_file)
            
            assert isinstance(connections, list)
            assert len(connections) >= 1  # Should find at least one connection
            
            if connections:
                connection = connections[0]
                assert isinstance(connection, PowerQueryConnection)
                assert connection.connection_id is not None
                assert connection.name is not None
    
    @pytest.mark.asyncio
    async def test_extract_m_code(self, connection_extractor, sample_excel_files):
        """Test M code extraction from Excel file."""
        await connection_extractor.initialize()
        
        test_file = sample_excel_files["with_queries"]
        
        with patch('zipfile.ZipFile') as mock_zip:
            mock_zip_instance = Mock()
            
            m_code_content = '''
            let
                Source = Excel.CurrentWorkbook(){[Name="Sales"]}[Content],
                #"Changed Type" = Table.TransformColumnTypes(Source,{{"Amount", type number}})
            in
                #"Changed Type"
            '''
            
            mock_zip_instance.namelist.return_value = ['customizations/item1.m']
            mock_zip_instance.read.return_value = m_code_content.encode('utf-8')
            mock_zip.return_value.__enter__.return_value = mock_zip_instance
            
            m_code_files = await connection_extractor.extract_m_code_files(test_file)
            
            assert isinstance(m_code_files, dict)
            assert len(m_code_files) > 0
            
            # Check that M code was extracted
            for filename, content in m_code_files.items():
                assert isinstance(content, str)
                assert len(content) > 0
    
    @pytest.mark.asyncio
    async def test_parse_connections_xml(self, connection_extractor):
        """Test parsing of connections.xml content."""
        await connection_extractor.initialize()
        
        connections_xml = '''<?xml version="1.0" encoding="UTF-8"?>
        <connections xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
            <connection id="1" name="TestQuery" type="5" refreshedVersion="3" background="1">
                <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=TestQuery"/>
            </connection>
        </connections>'''
        
        connections = connection_extractor.parse_connections_xml(connections_xml)
        
        assert isinstance(connections, list)
        assert len(connections) == 1
        
        connection = connections[0]
        assert connection["id"] == "1"
        assert connection["name"] == "TestQuery"
        assert connection["type"] == "5"
    
    @pytest.mark.asyncio
    async def test_connection_extraction_no_queries(self, connection_extractor, sample_excel_files):
        """Test connection extraction from file without Power Query."""
        await connection_extractor.initialize()
        
        test_file = sample_excel_files["simple"]  # File without queries
        
        with patch('zipfile.ZipFile') as mock_zip:
            mock_zip_instance = Mock()
            mock_zip_instance.namelist.return_value = ['xl/workbook.xml', 'xl/worksheets/sheet1.xml']
            mock_zip.return_value.__enter__.return_value = mock_zip_instance
            
            connections = await connection_extractor.extract_connections(test_file)
            
            assert isinstance(connections, list)
            assert len(connections) == 0  # No connections expected


class TestExtractorFactory:
    """Test extractor factory functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "preferred_extractor": "openpyxl",
            "fallback_extractors": ["calamine"],
            "enable_parallel_extraction": True
        }
        return config
    
    def test_create_extractor_openpyxl(self, mock_config):
        """Test creating Openpyxl extractor."""
        extractor = ExtractorFactory.create_extractor("openpyxl", mock_config)
        assert isinstance(extractor, OpenpyxlExtractor)
    
    def test_create_extractor_calamine(self, mock_config):
        """Test creating Calamine extractor."""
        extractor = ExtractorFactory.create_extractor("calamine", mock_config)
        assert isinstance(extractor, CalamineExtractor)
    
    def test_create_extractor_invalid_type(self, mock_config):
        """Test creating extractor with invalid type."""
        with pytest.raises(ValueError, match="Unknown extractor type"):
            ExtractorFactory.create_extractor("invalid", mock_config)
    
    def test_get_best_extractor_for_file(self, mock_config, temp_dir):
        """Test getting best extractor for specific file."""
        # Test XLSX file
        xlsx_file = temp_dir / "test.xlsx"
        xlsx_file.write_bytes(b"PK\x03\x04")
        
        extractor = ExtractorFactory.get_best_extractor_for_file(xlsx_file, mock_config)
        assert isinstance(extractor, (OpenpyxlExtractor, CalamineExtractor))
        
        # Test XLSB file (should prefer Calamine)
        xlsb_file = temp_dir / "test.xlsb"
        xlsb_file.write_bytes(b"test content")
        
        with patch.object(ExtractorFactory, '_is_binary_format', return_value=True):
            extractor = ExtractorFactory.get_best_extractor_for_file(xlsb_file, mock_config)
            # Should prefer Calamine for binary formats
            assert isinstance(extractor, CalamineExtractor)
    
    def test_get_available_extractors(self):
        """Test getting list of available extractors."""
        extractors = ExtractorFactory.get_available_extractors()
        
        assert isinstance(extractors, list)
        assert "openpyxl" in extractors
        assert "calamine" in extractors
        assert len(extractors) >= 2


class TestExtractorPerformance:
    """Test extractor performance characteristics."""
    
    @pytest.fixture
    def performance_config(self):
        """Create configuration for performance testing."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 100,
            "timeout_seconds": 60,
            "enable_parallel_processing": True,
            "memory_limit_mb": 512
        }
        return config
    
    @pytest.mark.performance
    @pytest.mark.asyncio
    async def test_extraction_performance_benchmark(self, performance_config, sample_excel_files):
        """Test extraction performance with different file sizes."""
        extractor = OpenpyxlExtractor(performance_config)
        await extractor.initialize()
        
        # Test with different file sizes
        test_files = [
            ("small", sample_excel_files["simple"]),
            ("medium", sample_excel_files["complex"]),
            ("large", sample_excel_files["performance_test"])
        ]
        
        performance_results = {}
        
        for size_category, test_file in test_files:
            with patch('openpyxl.load_workbook') as mock_load:
                # Mock workbook with varying complexity
                mock_workbook = Mock()
                sheet_count = {"small": 1, "medium": 5, "large": 20}[size_category]
                mock_workbook.sheetnames = [f"Sheet{i}" for i in range(1, sheet_count + 1)]
                mock_workbook.properties.title = f"{size_category.title()} Workbook"
                mock_load.return_value = mock_workbook
                
                import time
                start_time = time.time()
                
                result = await extractor.extract(test_file)
                
                end_time = time.time()
                extraction_time = end_time - start_time
                
                performance_results[size_category] = {
                    "time": extraction_time,
                    "sheets": sheet_count,
                    "success": isinstance(result, ExcelMetadata)
                }
        
        # Verify performance characteristics
        assert performance_results["small"]["time"] < 1.0  # Small files should be fast
        assert performance_results["medium"]["time"] < 5.0  # Medium files reasonable
        assert performance_results["large"]["time"] < 30.0  # Large files within timeout
        
        # All extractions should succeed
        assert all(result["success"] for result in performance_results.values())
    
    @pytest.mark.performance
    @pytest.mark.asyncio
    async def test_memory_usage_monitoring(self, performance_config, sample_excel_files):
        """Test memory usage during extraction."""
        extractor = OpenpyxlExtractor(performance_config)
        await extractor.initialize()
        
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        test_file = sample_excel_files["performance_test"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_workbook = Mock()
            mock_workbook.sheetnames = ["Sheet1"] * 50  # Many sheets
            mock_workbook.properties.title = "Memory Test"
            mock_load.return_value = mock_workbook
            
            result = await extractor.extract(test_file)
            
            peak_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_used = peak_memory - initial_memory
            
            # Memory usage should be reasonable
            assert memory_used < 200  # Less than 200MB additional
            assert isinstance(result, ExcelMetadata)
    
    @pytest.mark.performance
    @pytest.mark.asyncio
    async def test_concurrent_extraction(self, performance_config, sample_excel_files):
        """Test concurrent extraction of multiple files."""
        extractor = OpenpyxlExtractor(performance_config)
        await extractor.initialize()
        
        # Prepare multiple files for concurrent extraction
        test_files = [
            sample_excel_files["simple"],
            sample_excel_files["complex"],
            sample_excel_files["with_queries"]
        ]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_workbook = Mock()
            mock_workbook.sheetnames = ["Sheet1"]
            mock_workbook.properties.title = "Concurrent Test"
            mock_load.return_value = mock_workbook
            
            import time
            start_time = time.time()
            
            # Extract files concurrently
            tasks = [extractor.extract(file) for file in test_files]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # All extractions should succeed
            assert len(results) == len(test_files)
            assert all(isinstance(result, ExcelMetadata) for result in results)
            
            # Concurrent extraction should be faster than sequential
            # (This is a rough estimate - actual speedup depends on system)
            assert total_time < len(test_files) * 2.0  # Should be faster than 2s per file


class TestExtractorErrorHandling:
    """Test extractor error handling and edge cases."""
    
    @pytest.fixture
    def error_config(self):
        """Create configuration for error testing."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 1,  # Very small limit for testing
            "timeout_seconds": 1,   # Short timeout for testing
            "strict_validation": True
        }
        return config
    
    @pytest.mark.asyncio
    async def test_file_not_found_error(self, error_config):
        """Test handling of non-existent files."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        nonexistent_file = Path("nonexistent.xlsx")
        
        with pytest.raises(FileNotFoundError):
            await extractor.extract(nonexistent_file)
    
    @pytest.mark.asyncio
    async def test_permission_error_handling(self, error_config, temp_dir):
        """Test handling of permission errors."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        test_file = temp_dir / "permission_test.xlsx"
        test_file.write_bytes(b"PK\x03\x04")
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_load.side_effect = PermissionError("Access denied")
            
            with pytest.raises(ExtractionError):
                await extractor.extract(test_file)
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self, error_config, sample_excel_files):
        """Test extraction timeout handling."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        test_file
class TestExtractorErrorHandling:
    """Test extractor error handling and edge cases."""
    
    @pytest.fixture
    def error_config(self):
        """Create configuration for error testing."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "max_file_size_mb": 1,  # Very small limit for testing
            "timeout_seconds": 1,   # Short timeout for testing
            "strict_validation": True
        }
        return config
    
    @pytest.mark.asyncio
    async def test_file_not_found_error(self, error_config):
        """Test handling of non-existent files."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        nonexistent_file = Path("nonexistent.xlsx")
        
        with pytest.raises(FileNotFoundError):
            await extractor.extract(nonexistent_file)
    
    @pytest.mark.asyncio
    async def test_permission_error_handling(self, error_config, temp_dir):
        """Test handling of permission errors."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        test_file = temp_dir / "permission_test.xlsx"
        test_file.write_bytes(b"PK\x03\x04")
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_load.side_effect = PermissionError("Access denied")
            
            with pytest.raises(ExtractionError):
                await extractor.extract(test_file)
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self, error_config, sample_excel_files):
        """Test extraction timeout handling."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        test_file = sample_excel_files["simple"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            # Simulate slow loading
            async def slow_load(*args, **kwargs):
                await asyncio.sleep(2)  # Longer than timeout
                return Mock()
            
            mock_load.side_effect = slow_load
            
            with pytest.raises(ExtractionError, match="timeout"):
                await extractor.extract(test_file)
    
    @pytest.mark.asyncio
    async def test_memory_limit_exceeded(self, error_config, sample_excel_files):
        """Test handling when memory limit is exceeded."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        test_file = sample_excel_files["performance_test"]
        
        with patch('openpyxl.load_workbook') as mock_load:
            mock_load.side_effect = MemoryError("Not enough memory")
            
            with pytest.raises(ExtractionError, match="memory"):
                await extractor.extract(test_file)
    
    @pytest.mark.asyncio
    async def test_invalid_zip_structure(self, error_config, temp_dir):
        """Test handling of files with invalid ZIP structure."""
        extractor = OpenpyxlExtractor(error_config)
        await extractor.initialize()
        
        # Create file with invalid ZIP structure
        invalid_file = temp_dir / "invalid.xlsx"
        invalid_file.write_bytes(b"not a valid zip file")
        
        with pytest.raises(FileCorruptionError):
            await extractor.extract(invalid_file)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])