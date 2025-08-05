"""
Integration test for Excel Power Query Extractor components.

This module provides comprehensive integration testing to verify that all
extractor components work together correctly with the core models and exceptions.
"""

import asyncio
import tempfile
from pathlib import Path
from typing import Dict, Any, List
import zipfile
import xml.etree.ElementTree as ET

import structlog

from ..core.exceptions import ExtractionError, FileValidationError
from ..core.models import PowerQueryConnection, ExcelMetadata, ConnectionType
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .excel_extractor import ExcelExtractor
from .validation import FileValidator, validate_excel_file
from .performance import PerformanceMonitor, get_performance_monitor
from .extractor_factory import get_extractor_factory

logger = get_logger(__name__)


class IntegrationTester:
    """
    Integration tester for Excel Power Query Extractor.
    
    Provides comprehensive testing of all extractor components
    to ensure proper integration and functionality.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize integration tester.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.test_results: Dict[str, Any] = {}
    
    async def run_integration_tests(self) -> Dict[str, Any]:
        """
        Run comprehensive integration tests.
        
        Returns:
            Dictionary with test results
        """
        logger.info("Starting integration tests")
        
        self.test_results = {
            'overall_status': 'running',
            'tests_run': 0,
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': {},
            'errors': []
        }
        
        # Test categories
        test_categories = [
            ('core_models', self._test_core_models),
            ('extractor_factory', self._test_extractor_factory),
            ('file_validation', self._test_file_validation),
            ('excel_extraction', self._test_excel_extraction),
            ('performance_monitoring', self._test_performance_monitoring),
            ('error_handling', self._test_error_handling),
            ('memory_management', self._test_memory_management)
        ]
        
        # Run tests
        for test_name, test_func in test_categories:
            try:
                logger.info(f"Running test: {test_name}")
                test_result = await test_func()
                
                self.test_results['test_details'][test_name] = test_result
                self.test_results['tests_run'] += 1
                
                if test_result['status'] == 'passed':
                    self.test_results['tests_passed'] += 1
                else:
                    self.test_results['tests_failed'] += 1
                    
            except Exception as e:
                logger.error(f"Test {test_name} failed with exception", error=str(e))
                self.test_results['test_details'][test_name] = {
                    'status': 'failed',
                    'error': str(e)
                }
                self.test_results['tests_run'] += 1
                self.test_results['tests_failed'] += 1
                self.test_results['errors'].append(f"{test_name}: {e}")
        
        # Determine overall status
        if self.test_results['tests_failed'] == 0:
            self.test_results['overall_status'] = 'passed'
        else:
            self.test_results['overall_status'] = 'failed'
        
        logger.info(
            "Integration tests completed",
            overall_status=self.test_results['overall_status'],
            tests_passed=self.test_results['tests_passed'],
            tests_failed=self.test_results['tests_failed']
        )
        
        return self.test_results
    
    async def _test_core_models(self) -> Dict[str, Any]:
        """Test core model functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            # Test PowerQueryConnection model
            connection = PowerQueryConnection(
                connection_id="test_conn_1",
                name="Test Connection",
                description="Test connection for integration testing",
                connection_type=ConnectionType.QUERY.value,
                source_info={'test': 'data'},
                m_code_raw='let Source = "test" in Source'
            )
            
            test_result['subtests']['power_query_connection'] = {
                'status': 'passed',
                'connection_id': connection.connection_id,
                'name': connection.name,
                'type': connection.connection_type
            }
            
            # Test ExcelMetadata model (requires FileInput)
            from ..core.models import FileInput
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
                tmp_path = Path(tmp_file.name)
                tmp_file.write(b'test data')
            
            try:
                file_input = FileInput(
                    file_path=tmp_path,
                    file_size=tmp_path.stat().st_size,
                    file_type='.xlsx',
                    checksum='test_checksum',
                    timestamp=tmp_path.stat().st_mtime
                )
                
                metadata = ExcelMetadata(
                    file_info=file_input,
                    workbook_properties={'test': 'property'},
                    worksheet_count=1,
                    worksheet_names=['Sheet1'],
                    has_macros=False,
                    has_external_connections=True
                )
                
                test_result['subtests']['excel_metadata'] = {
                    'status': 'passed',
                    'worksheet_count': metadata.worksheet_count,
                    'has_external_connections': metadata.has_external_connections
                }
                
            finally:
                os.unlink(tmp_path)
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_extractor_factory(self) -> Dict[str, Any]:
        """Test extractor factory functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            # Test factory initialization
            factory = await get_extractor_factory(self.config)
            
            test_result['subtests']['factory_initialization'] = {
                'status': 'passed',
                'available_extractors': len(factory.get_available_extractors())
            }
            
            # Test extractor selection for different formats
            test_files = [
                ('test.xlsx', '.xlsx'),
                ('test.xlsm', '.xlsm'),
                ('test.xlsb', '.xlsb')
            ]
            
            for filename, extension in test_files:
                test_path = Path(filename)
                
                try:
                    # Test if factory can determine support
                    capabilities = factory.get_extraction_capabilities(test_path)
                    
                    test_result['subtests'][f'capabilities_{extension}'] = {
                        'status': 'passed',
                        'extractor': capabilities.get('extractor'),
                        'capabilities': capabilities.get('capabilities', {})
                    }
                    
                except Exception as e:
                    test_result['subtests'][f'capabilities_{extension}'] = {
                        'status': 'failed',
                        'error': str(e)
                    }
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_file_validation(self) -> Dict[str, Any]:
        """Test file validation functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            validator = FileValidator(self.config)
            
            # Test with a mock Excel file
            mock_excel_file = await self._create_mock_excel_file()
            
            try:
                # Test validation
                validation_result = await validator.validate_file(mock_excel_file)
                
                test_result['subtests']['file_validation'] = {
                    'status': 'passed' if validation_result['is_valid'] else 'warning',
                    'is_valid': validation_result['is_valid'],
                    'errors': validation_result['validation_errors'],
                    'warnings': validation_result['validation_warnings']
                }
                
                # Test convenience function
                try:
                    convenience_result = await validate_excel_file(mock_excel_file, self.config)
                    test_result['subtests']['convenience_validation'] = {
                        'status': 'passed',
                        'result_keys': list(convenience_result.keys())
                    }
                except Exception as e:
                    test_result['subtests']['convenience_validation'] = {
                        'status': 'failed',
                        'error': str(e)
                    }
                
            finally:
                mock_excel_file.unlink(missing_ok=True)
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_excel_extraction(self) -> Dict[str, Any]:
        """Test Excel extraction functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            extractor = ExcelExtractor(self.config)
            await extractor.initialize()
            
            try:
                # Create a mock Excel file with Power Query content
                mock_file = await self._create_mock_excel_with_power_query()
                
                try:
                    # Test file validation
                    is_valid = await extractor.validate_file(mock_file)
                    test_result['subtests']['file_validation'] = {
                        'status': 'passed',
                        'is_valid': is_valid
                    }
                    
                    if is_valid:
                        # Test metadata extraction
                        try:
                            metadata = await extractor.extract_metadata(mock_file)
                            test_result['subtests']['metadata_extraction'] = {
                                'status': 'passed',
                                'worksheet_count': metadata.worksheet_count,
                                'file_type': metadata.file_info.file_type
                            }
                        except Exception as e:
                            test_result['subtests']['metadata_extraction'] = {
                                'status': 'failed',
                                'error': str(e)
                            }
                        
                        # Test connection extraction
                        try:
                            connections = await extractor.extract_connections(mock_file)
                            test_result['subtests']['connection_extraction'] = {
                                'status': 'passed',
                                'connection_count': len(connections)
                            }
                        except Exception as e:
                            test_result['subtests']['connection_extraction'] = {
                                'status': 'failed',
                                'error': str(e)
                            }
                        
                        # Test complete extraction
                        try:
                            complete_result = await extractor.extract_all(mock_file)
                            test_result['subtests']['complete_extraction'] = {
                                'status': 'passed',
                                'has_metadata': 'metadata' in complete_result,
                                'has_connections': 'connections' in complete_result,
                                'has_summary': 'extraction_summary' in complete_result
                            }
                        except Exception as e:
                            test_result['subtests']['complete_extraction'] = {
                                'status': 'failed',
                                'error': str(e)
                            }
                    
                finally:
                    mock_file.unlink(missing_ok=True)
                
            finally:
                await extractor.cleanup()
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_performance_monitoring(self) -> Dict[str, Any]:
        """Test performance monitoring functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            # Test performance monitor
            perf_monitor = await get_performance_monitor(self.config)
            
            # Test monitoring context
            async with perf_monitor.monitor_operation("test_operation") as metrics:
                # Simulate some work
                await asyncio.sleep(0.1)
                metrics.items_processed = 5
            
            test_result['subtests']['performance_monitoring'] = {
                'status': 'passed',
                'metrics_recorded': metrics.duration is not None
            }
            
            # Test performance summary
            summary = perf_monitor.get_performance_summary()
            test_result['subtests']['performance_summary'] = {
                'status': 'passed',
                'has_summary': bool(summary),
                'monitoring_active': summary.get('monitoring_active', False)
            }
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_error_handling(self) -> Dict[str, Any]:
        """Test error handling functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            extractor = ExcelExtractor(self.config)
            await extractor.initialize()
            
            try:
                # Test with non-existent file
                non_existent_file = Path("non_existent_file.xlsx")
                
                try:
                    await extractor.extract_metadata(non_existent_file)
                    test_result['subtests']['non_existent_file'] = {
                        'status': 'failed',
                        'error': 'Should have raised an exception'
                    }
                except ExtractionError:
                    test_result['subtests']['non_existent_file'] = {
                        'status': 'passed',
                        'error_type': 'ExtractionError'
                    }
                except Exception as e:
                    test_result['subtests']['non_existent_file'] = {
                        'status': 'warning',
                        'error_type': type(e).__name__,
                        'error': str(e)
                    }
                
                # Test with invalid file
                invalid_file = Path(tempfile.mktemp(suffix='.xlsx'))
                invalid_file.write_text("This is not an Excel file")
                
                try:
                    try:
                        await extractor.extract_metadata(invalid_file)
                        test_result['subtests']['invalid_file'] = {
                            'status': 'failed',
                            'error': 'Should have raised an exception'
                        }
                    except (ExtractionError, FileValidationError):
                        test_result['subtests']['invalid_file'] = {
                            'status': 'passed',
                            'error_type': 'Expected exception'
                        }
                    except Exception as e:
                        test_result['subtests']['invalid_file'] = {
                            'status': 'warning',
                            'error_type': type(e).__name__,
                            'error': str(e)
                        }
                finally:
                    invalid_file.unlink(missing_ok=True)
                
            finally:
                await extractor.cleanup()
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _test_memory_management(self) -> Dict[str, Any]:
        """Test memory management functionality."""
        test_result = {
            'status': 'passed',
            'subtests': {},
            'errors': []
        }
        
        try:
            from ..utils.memory import get_memory_manager
            
            memory_manager = get_memory_manager()
            
            # Test memory stats
            stats = memory_manager.get_memory_stats()
            test_result['subtests']['memory_stats'] = {
                'status': 'passed',
                'process_memory_mb': stats.process_memory_mb,
                'system_memory_mb': stats.system_memory_mb
            }
            
            # Test memory context
            async with memory_manager.memory_context("test_operation"):
                # Simulate some memory usage
                test_data = [i for i in range(1000)]
                test_result['subtests']['memory_context'] = {
                    'status': 'passed',
                    'data_length': len(test_data)
                }
            
            # Test performance summary
            perf_summary = memory_manager.get_performance_summary()
            test_result['subtests']['memory_performance'] = {
                'status': 'passed',
                'has_summary': bool(perf_summary)
            }
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['errors'].append(str(e))
        
        return test_result
    
    async def _create_mock_excel_file(self) -> Path:
        """Create a mock Excel file for testing."""
        mock_file = Path(tempfile.mktemp(suffix='.xlsx'))
        
        # Create a minimal valid Excel file structure
        with zipfile.ZipFile(mock_file, 'w') as zip_file:
            # Add required files for a valid Excel structure
            zip_file.writestr('[Content_Types].xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>
    <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
</Types>''')
            
            zip_file.writestr('_rels/.rels', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>''')
            
            zip_file.writestr('xl/workbook.xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <sheets>
        <sheet name="Sheet1" sheetId="1" r:id="rId1"/>
    </sheets>
</workbook>''')
        
        return mock_file
    
    async def _create_mock_excel_with_power_query(self) -> Path:
        """Create a mock Excel file with Power Query content."""
        mock_file = await self._create_mock_excel_file()
        
        # Add Power Query connections to the mock file
        with zipfile.ZipFile(mock_file, 'a') as zip_file:
            zip_file.writestr('xl/connections.xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<connections xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
    <connection id="1" name="TestQuery" description="Test Power Query connection">
        <dbPr connection="Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=TestQuery"/>
    </connection>
</connections>''')
        
        return mock_file


async def run_integration_tests(config_manager: ConfigurationManager) -> Dict[str, Any]:
    """
    Run integration tests for the Excel Power Query Extractor.
    
    Args:
        config_manager: Configuration manager instance
        
    Returns:
        Dictionary with test results
    """
    tester = IntegrationTester(config_manager)
    return await tester.run_integration_tests()


if __name__ == "__main__":
    # Run integration tests if executed directly
    async def main():
        from ..utils.config import ConfigurationManager
        
        config = ConfigurationManager()
        await config.initialize()
        
        results = await run_integration_tests(config)
        
        print("\n" + "="*50)
        print("INTEGRATION TEST RESULTS")
        print("="*50)
        print(f"Overall Status: {results['overall_status'].upper()}")
        print(f"Tests Run: {results['tests_run']}")
        print(f"Tests Passed: {results['tests_passed']}")
        print(f"Tests Failed: {results['tests_failed']}")
        
        if results['errors']:
            print("\nErrors:")
            for error in results['errors']:
                print(f"  - {error}")
        
        print("\nDetailed Results:")
        for test_name, test_result in results['test_details'].items():
            print(f"  {test_name}: {test_result['status']}")
            if 'subtests' in test_result:
                for subtest_name, subtest_result in test_result['subtests'].items():
                    print(f"    {subtest_name}: {subtest_result['status']}")
    
    asyncio.run(main())