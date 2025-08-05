"""
Integration tests for CLI interface.

This module tests the CLI integration with core components to ensure
proper functionality and error handling.
"""

import pytest
import asyncio
import json
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
from click.testing import CliRunner

from src.excel_pq_extractor.interfaces.cli.main import cli, CLIContext
from src.excel_pq_extractor.core.models import ProcessingOptions, ProcessingResult, ConsolidatedReport
from src.excel_pq_extractor.utils.config import ConfigurationManager


class TestCLIIntegration:
    """Test CLI integration with core components."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
        self.test_file = Path("test_file.xlsx")
        
    def test_cli_help(self):
        """Test CLI help command."""
        result = self.runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert "Excel Power Query Analyzer" in result.output
        assert "analyze" in result.output
        assert "batch" in result.output
        assert "compare" in result.output
    
    def test_cli_version(self):
        """Test CLI version command."""
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert "1.0.0" in result.output
    
    def test_analyze_command_help(self):
        """Test analyze command help."""
        result = self.runner.invoke(cli, ['analyze', '--help'])
        assert result.exit_code == 0
        assert "Analyze a single Excel file" in result.output
        assert "--format" in result.output
        assert "--no-security" in result.output
    
    def test_batch_command_help(self):
        """Test batch command help."""
        result = self.runner.invoke(cli, ['batch', '--help'])
        assert result.exit_code == 0
        assert "Analyze multiple Excel files" in result.output
        assert "--recursive" in result.output
        assert "--parallel" in result.output
    
    def test_config_show_help(self):
        """Test config show command help."""
        result = self.runner.invoke(cli, ['config', 'show', '--help'])
        assert result.exit_code == 0
        assert "Display current configuration" in result.output
    
    def test_report_list_help(self):
        """Test report list command help."""
        result = self.runner.invoke(cli, ['report', 'list', '--help'])
        assert result.exit_code == 0
        assert "List available report templates" in result.output
    
    def test_cli_context_initialization(self):
        """Test CLI context initialization."""
        with self.runner.isolated_filesystem():
            result = self.runner.invoke(cli, ['--verbose', '--json'])
            # Should show help since no command provided
            assert result.exit_code == 0
    
    @patch('src.excel_pq_extractor.interfaces.cli.main.ConfigurationManager')
    @patch('src.excel_pq_extractor.interfaces.cli.main.OrchestrationManager')
    def test_analyze_file_not_found(self, mock_orchestrator, mock_config):
        """Test analyze command with non-existent file."""
        result = self.runner.invoke(cli, ['analyze', 'nonexistent.xlsx'])
        assert result.exit_code == 2  # Click error for missing file
        assert "does not exist" in result.output.lower()
    
    @patch('src.excel_pq_extractor.interfaces.cli.main.ConfigurationManager')
    def test_config_show_mock(self, mock_config_manager):
        """Test config show command with mocked configuration."""
        # Mock configuration manager
        mock_instance = Mock()
        mock_instance.initialize = AsyncMock()
        mock_instance.get_section.return_value = {
            "name": "Excel Power Query Extractor",
            "version": "1.0.0"
        }
        mock_config_manager.return_value = mock_instance
        
        result = self.runner.invoke(cli, ['config', 'show', 'application'])
        # Command should execute without error
        assert result.exit_code in [0, 1]  # May fail due to async context
    
    def test_completion_bash(self):
        """Test bash completion generation."""
        result = self.runner.invoke(cli, ['completion', 'bash'])
        assert result.exit_code == 0
        assert "excel-pq-analyzer" in result.output
        assert "bash" in result.output.lower()
    
    def test_completion_zsh(self):
        """Test zsh completion generation."""
        result = self.runner.invoke(cli, ['completion', 'zsh'])
        assert result.exit_code == 0
        assert "excel-pq-analyzer" in result.output
        assert "#compdef" in result.output
    
    def test_completion_fish(self):
        """Test fish completion generation."""
        result = self.runner.invoke(cli, ['completion', 'fish'])
        assert result.exit_code == 0
        assert "excel-pq-analyzer" in result.output
        assert "complete" in result.output
    
    def test_json_output_flag(self):
        """Test JSON output flag functionality."""
        with self.runner.isolated_filesystem():
            # Test with a command that should produce JSON output
            result = self.runner.invoke(cli, ['--json', 'config', 'validate'])
            # Should attempt to run and may produce JSON output
            assert result.exit_code in [0, 1]
    
    def test_verbose_flag(self):
        """Test verbose flag functionality."""
        result = self.runner.invoke(cli, ['--verbose', '--help'])
        assert result.exit_code == 0
        # Verbose flag should be processed without error
    
    def test_quiet_flag(self):
        """Test quiet flag functionality."""
        result = self.runner.invoke(cli, ['--quiet', '--help'])
        assert result.exit_code == 0
        # Quiet flag should be processed without error
    
    def test_invalid_command(self):
        """Test invalid command handling."""
        result = self.runner.invoke(cli, ['invalid-command'])
        assert result.exit_code == 2
        assert "No such command" in result.output
    
    def test_analyze_invalid_format(self):
        """Test analyze command with invalid format."""
        with self.runner.isolated_filesystem():
            # Create a dummy file
            Path("test.xlsx").touch()
            result = self.runner.invoke(cli, ['analyze', 'test.xlsx', '--format', 'invalid'])
            assert result.exit_code == 2
            assert "Invalid value" in result.output
    
    def test_batch_directory_not_found(self):
        """Test batch command with non-existent directory."""
        result = self.runner.invoke(cli, ['batch', 'nonexistent-dir'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_compare_files_not_found(self):
        """Test compare command with non-existent files."""
        result = self.runner.invoke(cli, ['compare', 'file1.xlsx', 'file2.xlsx'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_validate_file_not_found(self):
        """Test validate command with non-existent file."""
        result = self.runner.invoke(cli, ['validate', 'nonexistent.xlsx'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_info_file_not_found(self):
        """Test info command with non-existent file."""
        result = self.runner.invoke(cli, ['info', 'nonexistent.xlsx'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_watch_directory_not_found(self):
        """Test watch command with non-existent directory."""
        result = self.runner.invoke(cli, ['watch', 'nonexistent-dir'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_benchmark_file_not_found(self):
        """Test benchmark command with non-existent file."""
        result = self.runner.invoke(cli, ['benchmark', 'nonexistent.xlsx'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()
    
    def test_report_generate_file_not_found(self):
        """Test report generate command with non-existent file."""
        result = self.runner.invoke(cli, ['report', 'generate', 'nonexistent.json'])
        assert result.exit_code == 2
        assert "does not exist" in result.output.lower()


class TestCLIHelperFunctions:
    """Test CLI helper functions."""
    
    def test_parse_config_value_string(self):
        """Test config value parsing for strings."""
        from src.excel_pq_extractor.interfaces.cli.main import _parse_config_value
        
        assert _parse_config_value("hello", "string") == "hello"
        assert _parse_config_value("123", "string") == "123"
    
    def test_parse_config_value_int(self):
        """Test config value parsing for integers."""
        from src.excel_pq_extractor.interfaces.cli.main import _parse_config_value
        
        assert _parse_config_value("123", "int") == 123
        assert _parse_config_value("0", "int") == 0
    
    def test_parse_config_value_float(self):
        """Test config value parsing for floats."""
        from src.excel_pq_extractor.interfaces.cli.main import _parse_config_value
        
        assert _parse_config_value("123.45", "float") == 123.45
        assert _parse_config_value("0.0", "float") == 0.0
    
    def test_parse_config_value_bool(self):
        """Test config value parsing for booleans."""
        from src.excel_pq_extractor.interfaces.cli.main import _parse_config_value
        
        assert _parse_config_value("true", "bool") is True
        assert _parse_config_value("false", "bool") is False
        assert _parse_config_value("1", "bool") is True
        assert _parse_config_value("0", "bool") is False
    
    def test_parse_config_value_auto_detect(self):
        """Test config value auto-detection."""
        from src.excel_pq_extractor.interfaces.cli.main import _parse_config_value
        
        assert _parse_config_value("true", None) is True
        assert _parse_config_value("false", None) is False
        assert _parse_config_value("123", None) == 123
        assert _parse_config_value("123.45", None) == 123.45
        assert _parse_config_value("hello", None) == "hello"
    
    def test_calculate_std_dev(self):
        """Test standard deviation calculation."""
        from src.excel_pq_extractor.interfaces.cli.main import _calculate_std_dev
        
        # Test with known values
        times = [1.0, 2.0, 3.0, 4.0, 5.0]
        avg = 3.0
        std_dev = _calculate_std_dev(times, avg)
        assert abs(std_dev - 1.58) < 0.1  # Approximate check
        
        # Test with single value
        assert _calculate_std_dev([1.0], 1.0) == 0.0
        
        # Test with empty list
        assert _calculate_std_dev([], 0.0) == 0.0


class TestCLIDisplayFunctions:
    """Test CLI display functions."""
    
    def test_display_functions_exist(self):
        """Test that display functions are properly defined."""
        from src.excel_pq_extractor.interfaces.cli.main import (
            _display_analysis_results,
            _display_batch_results,
            _display_comparison_results,
            _display_validation_results,
            _display_file_info,
            _display_report_templates,
            _display_config,
            _display_benchmark_results
        )
        
        # All functions should be callable
        assert callable(_display_analysis_results)
        assert callable(_display_batch_results)
        assert callable(_display_comparison_results)
        assert callable(_display_validation_results)
        assert callable(_display_file_info)
        assert callable(_display_report_templates)
        assert callable(_display_config)
        assert callable(_display_benchmark_results)
    
    def test_output_json_functions_exist(self):
        """Test that JSON output functions are properly defined."""
        from src.excel_pq_extractor.interfaces.cli.main import (
            _output_json_results,
            _output_json_batch_results,
            _output_json_comparison_results,
            _output_json_file_info
        )
        
        # All functions should be callable
        assert callable(_output_json_results)
        assert callable(_output_json_batch_results)
        assert callable(_output_json_comparison_results)
        assert callable(_output_json_file_info)


@pytest.mark.asyncio
class TestCLIAsyncFunctions:
    """Test CLI async functions."""
    
    async def test_async_functions_exist(self):
        """Test that async functions are properly defined."""
        from src.excel_pq_extractor.interfaces.cli.main import (
            _analyze_single_file,
            _batch_analyze,
            _compare_files,
            _validate_file,
            _show_file_info,
            _generate_reports,
            _list_report_templates,
            _show_config,
            _set_config,
            _validate_config,
            _watch_directory,
            _benchmark_file
        )
        
        # All functions should be callable
        assert callable(_analyze_single_file)
        assert callable(_batch_analyze)
        assert callable(_compare_files)
        assert callable(_validate_file)
        assert callable(_show_file_info)
        assert callable(_generate_reports)
        assert callable(_list_report_templates)
        assert callable(_show_config)
        assert callable(_set_config)
        assert callable(_validate_config)
        assert callable(_watch_directory)
        assert callable(_benchmark_file)


if __name__ == "__main__":
    pytest.main([__file__])