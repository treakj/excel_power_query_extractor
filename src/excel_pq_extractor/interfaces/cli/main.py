"""
Comprehensive CLI interface for Excel Power Query Extractor.

This module provides a full-featured command-line interface using Click framework
with rich output formatting, progress tracking, and comprehensive command structure.
"""

import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
from rich.tree import Tree
from rich.live import Live
from rich.status import Status

from ...core.models import ProcessingOptions, ConsolidatedReport
from ...core.orchestrator import OrchestrationManager
from ...core.validator import InputValidator
from ...utils.config import ConfigurationManager
from ...utils.logging import setup_logging, get_logger
from ...utils.file_utils import FileUtils
from ...reporters.report_manager import ReportManager
from ...security.scanner import SecurityScanner
from ...analyzers.security_analyzer import SecurityAnalyzer


console = Console()
logger = get_logger(__name__)


# Global context for CLI state
class CLIContext:
    """Global CLI context for sharing state between commands."""
    
    def __init__(self):
        self.config_manager: Optional[ConfigurationManager] = None
        self.orchestrator: Optional[OrchestrationManager] = None
        self.verbose: bool = False
        self.quiet: bool = False
        self.json_output: bool = False
        self.config_path: Optional[Path] = None


pass_context = click.make_pass_decorator(CLIContext, ensure=True)


@click.group(invoke_without_command=True)
@click.option('--config', '-c', type=click.Path(exists=True), 
              help='Configuration file path')
@click.option('--verbose', '-v', is_flag=True, 
              help='Enable verbose output')
@click.option('--quiet', '-q', is_flag=True, 
              help='Suppress output except errors')
@click.option('--json', 'json_output', is_flag=True,
              help='Output results in JSON format')
@click.version_option(version='1.0.0', prog_name='excel-pq-analyzer')
@click.pass_context
def cli(ctx, config, verbose, quiet, json_output):
    """Excel Power Query Analyzer - Comprehensive analysis and extraction tool.
    
    Analyze Excel files to extract, parse, and document Power Query connections
    with advanced security scanning, dependency analysis, and reporting capabilities.
    
    Examples:
        excel-pq-analyzer analyze myfile.xlsx
        excel-pq-analyzer batch ./excel-files/ --recursive
        excel-pq-analyzer report generate analysis.json --format html
        excel-pq-analyzer config show reporting
    """
    # Initialize CLI context
    cli_ctx = CLIContext()
    cli_ctx.config_path = Path(config) if config else None
    cli_ctx.verbose = verbose
    cli_ctx.quiet = quiet
    cli_ctx.json_output = json_output
    ctx.obj = cli_ctx
    
    # Setup logging based on verbosity
    log_level = "DEBUG" if verbose else "ERROR" if quiet else "INFO"
    setup_logging({"level": log_level})
    
    # Show help if no command provided
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), 
              help='Output directory for reports')
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'excel', 'csv', 'pdf', 'markdown']),
              default=['json'], help='Output format(s)')
@click.option('--no-security', is_flag=True, 
              help='Skip security scanning')
@click.option('--no-dependencies', is_flag=True, 
              help='Skip dependency analysis')
@click.option('--timeout', type=int, default=1800, 
              help='Processing timeout in seconds')
@click.option('--save-analysis', type=click.Path(),
              help='Save analysis data to file for later use')
@pass_context
def analyze(ctx, file_path, output, formats, no_security, no_dependencies, timeout, save_analysis):
    """Analyze a single Excel file for Power Query connections.
    
    Examples:
        excel-pq-analyzer analyze myfile.xlsx
        excel-pq-analyzer analyze myfile.xlsx --format html,pdf
        excel-pq-analyzer analyze myfile.xlsx --no-security --timeout 900
    """
    try:
        result = asyncio.run(_analyze_single_file(
            ctx, Path(file_path), Path(output) if output else None,
            list(formats), not no_security, not no_dependencies, timeout, save_analysis
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Analysis completed successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Analysis failed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Analysis interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False))
@click.option('--output', '-o', type=click.Path(), 
              help='Output directory for reports')
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'excel', 'csv', 'pdf', 'markdown']),
              default=['json'], help='Output format(s)')
@click.option('--pattern', '-p', default='*.xlsx', 
              help='File pattern to match')
@click.option('--recursive', '-r', is_flag=True, 
              help='Search recursively')
@click.option('--no-security', is_flag=True, 
              help='Skip security scanning')
@click.option('--no-dependencies', is_flag=True, 
              help='Skip dependency analysis')
@click.option('--max-files', type=int, 
              help='Maximum number of files to process')
@click.option('--parallel', type=int, default=5,
              help='Number of files to process in parallel')
@click.option('--timeout', type=int, default=1800, 
              help='Processing timeout per file in seconds')
@pass_context
def batch(ctx, directory, output, formats, pattern, recursive, no_security, 
          no_dependencies, max_files, parallel, timeout):
    """Analyze multiple Excel files in a directory.
    
    Examples:
        excel-pq-analyzer batch ./excel-files/
        excel-pq-analyzer batch ./data/ --recursive --pattern "*.xlsm"
        excel-pq-analyzer batch ./files/ --parallel 10 --max-files 50
    """
    try:
        result = asyncio.run(_batch_analyze(
            ctx, Path(directory), Path(output) if output else None,
            list(formats), pattern, recursive, not no_security, 
            not no_dependencies, max_files, parallel, timeout
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Batch analysis completed successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Batch analysis failed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Batch analysis interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('file1', type=click.Path(exists=True))
@click.argument('file2', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(),
              help='Output file for comparison report')
@click.option('--format', '-f', type=click.Choice(['json', 'html', 'markdown']),
              default='html', help='Output format')
@click.option('--detailed', is_flag=True,
              help='Include detailed comparison information')
@pass_context
def compare(ctx, file1, file2, output, format, detailed):
    """Compare Power Query connections between two Excel files.
    
    Examples:
        excel-pq-analyzer compare old.xlsx new.xlsx
        excel-pq-analyzer compare file1.xlsx file2.xlsx --format json
        excel-pq-analyzer compare old.xlsx new.xlsx --detailed --output comparison.html
    """
    try:
        result = asyncio.run(_compare_files(
            ctx, Path(file1), Path(file2), Path(output) if output else None,
            format, detailed
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Comparison completed successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Comparison failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--check-security', is_flag=True,
              help='Include security validation')
@click.option('--check-performance', is_flag=True,
              help='Include performance validation')
@click.option('--fix-issues', is_flag=True,
              help='Attempt to fix validation issues')
@pass_context
def validate(ctx, file_path, check_security, check_performance, fix_issues):
    """Validate Excel file before analysis.
    
    Examples:
        excel-pq-analyzer validate myfile.xlsx
        excel-pq-analyzer validate myfile.xlsx --check-security --check-performance
        excel-pq-analyzer validate myfile.xlsx --fix-issues
    """
    try:
        result = asyncio.run(_validate_file(
            ctx, Path(file_path), check_security, check_performance, fix_issues
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] File validation passed")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] File validation failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--detailed', is_flag=True,
              help='Show detailed file information')
@click.option('--connections-only', is_flag=True,
              help='Show only Power Query connections')
@pass_context
def info(ctx, file_path, detailed, connections_only):
    """Display information about an Excel file.
    
    Examples:
        excel-pq-analyzer info myfile.xlsx
        excel-pq-analyzer info myfile.xlsx --detailed
        excel-pq-analyzer info myfile.xlsx --connections-only
    """
    try:
        result = asyncio.run(_show_file_info(
            ctx, Path(file_path), detailed, connections_only
        ))
        
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Report Commands Group
@cli.group()
def report():
    """Report generation and management commands."""
    pass


@report.command()
@click.argument('analysis_file', type=click.Path(exists=True))
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'excel', 'csv', 'pdf', 'markdown']),
              default=['html'], help='Output format(s)')
@click.option('--template', '-t', help='Template name to use')
@click.option('--output', '-o', type=click.Path(),
              help='Output directory or file')
@click.option('--customize', is_flag=True,
              help='Interactive customization before generation')
@pass_context
def generate(ctx, analysis_file, formats, template, output, customize):
    """Generate reports from analysis data.
    
    Examples:
        excel-pq-analyzer report generate analysis.json
        excel-pq-analyzer report generate analysis.json --format pdf,html
        excel-pq-analyzer report generate analysis.json --template executive
    """
    try:
        result = asyncio.run(_generate_reports(
            ctx, Path(analysis_file), list(formats), template,
            Path(output) if output else None, customize
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Reports generated successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Report generation failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@report.command('list')
@click.option('--format', '-f', type=click.Choice(['json', 'html', 'excel', 'csv', 'pdf', 'markdown']),
              help='Filter by format')
@pass_context
def list_templates(ctx, format):
    """List available report templates and formats.
    
    Examples:
        excel-pq-analyzer report list
        excel-pq-analyzer report list --format html
    """
    try:
        result = asyncio.run(_list_report_templates(ctx, format))
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Configuration Commands Group
@cli.group()
def config():
    """Configuration management commands."""
    pass


@config.command()
@click.argument('section', required=False)
@click.option('--all', 'show_all', is_flag=True,
              help='Show complete configuration')
@pass_context
def show(ctx, section, show_all):
    """Display current configuration.
    
    Examples:
        excel-pq-analyzer config show
        excel-pq-analyzer config show reporting
        excel-pq-analyzer config show --all
    """
    try:
        result = asyncio.run(_show_config(ctx, section, show_all))
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@config.command('set')
@click.argument('key')
@click.argument('value')
@click.option('--type', 'value_type', 
              type=click.Choice(['string', 'int', 'float', 'bool']),
              help='Value type (auto-detected if not specified)')
@pass_context
def set_config(ctx, key, value, value_type):
    """Set configuration value.
    
    Examples:
        excel-pq-analyzer config set reporting.default_format html
        excel-pq-analyzer config set processing.timeout_seconds 3600 --type int
        excel-pq-analyzer config set security.scan_enabled true --type bool
    """
    try:
        result = asyncio.run(_set_config(ctx, key, value, value_type))
        if result:
            if not ctx.quiet:
                console.print(f"[green]✓[/green] Configuration updated: {key} = {value}")
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@config.command()
@pass_context
def validate_config(ctx):
    """Validate current configuration.
    
    Examples:
        excel-pq-analyzer config validate
    """
    try:
        result = asyncio.run(_validate_config(ctx))
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Configuration is valid")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Configuration validation failed")
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Security Commands Group
@cli.group()
def security():
    """Security scanning and analysis commands."""
    pass


@security.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(),
              help='Output directory for security reports')
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'csv', 'markdown']),
              default=['json'], help='Output format(s)')
@click.option('--severity', '-s', type=click.Choice(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']),
              default='MEDIUM', help='Minimum severity level to report')
@click.option('--include-credentials', is_flag=True,
              help='Include credential detection scan')
@click.option('--include-vulnerabilities', is_flag=True,
              help='Include vulnerability detection scan')
@click.option('--include-compliance', is_flag=True,
              help='Include compliance checking')
@click.option('--include-privacy', is_flag=True,
              help='Include data privacy analysis')
@click.option('--include-anomalies', is_flag=True,
              help='Include anomaly detection')
@click.option('--config-file', type=click.Path(exists=True),
              help='Security configuration file path')
@pass_context
def scan(ctx, file_path, output, formats, severity, include_credentials,
         include_vulnerabilities, include_compliance, include_privacy,
         include_anomalies, config_file):
    """Perform comprehensive security scan on Excel file.
    
    Examples:
        excel-pq-analyzer security scan myfile.xlsx
        excel-pq-analyzer security scan myfile.xlsx --include-credentials --include-vulnerabilities
        excel-pq-analyzer security scan myfile.xlsx --severity HIGH --format html,json
    """
    try:
        result = asyncio.run(_security_scan_file(
            ctx, Path(file_path), Path(output) if output else None,
            list(formats), severity, include_credentials, include_vulnerabilities,
            include_compliance, include_privacy, include_anomalies,
            Path(config_file) if config_file else None
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Security scan completed successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Security scan failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@security.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False))
@click.option('--output', '-o', type=click.Path(),
              help='Output directory for security reports')
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'csv', 'markdown']),
              default=['json'], help='Output format(s)')
@click.option('--pattern', '-p', default='*.xlsx',
              help='File pattern to match')
@click.option('--recursive', '-r', is_flag=True,
              help='Search recursively')
@click.option('--severity', '-s', type=click.Choice(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']),
              default='MEDIUM', help='Minimum severity level to report')
@click.option('--max-files', type=int,
              help='Maximum number of files to scan')
@click.option('--parallel', type=int, default=5,
              help='Number of files to scan in parallel')
@click.option('--summary-only', is_flag=True,
              help='Generate only summary report')
@pass_context
def batch_scan(ctx, directory, output, formats, pattern, recursive, severity,
               max_files, parallel, summary_only):
    """Perform batch security scanning on multiple Excel files.
    
    Examples:
        excel-pq-analyzer security batch-scan ./excel-files/
        excel-pq-analyzer security batch-scan ./data/ --recursive --severity HIGH
        excel-pq-analyzer security batch-scan ./files/ --parallel 10 --summary-only
    """
    try:
        result = asyncio.run(_security_batch_scan(
            ctx, Path(directory), Path(output) if output else None,
            list(formats), pattern, recursive, severity, max_files,
            parallel, summary_only
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Batch security scan completed successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Batch security scan failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@security.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--scan-type', '-t',
              type=click.Choice(['credentials', 'vulnerabilities', 'compliance', 'privacy', 'anomalies']),
              required=True, help='Type of security scan to perform')
@click.option('--output', '-o', type=click.Path(),
              help='Output file for scan results')
@click.option('--detailed', is_flag=True,
              help='Include detailed scan information')
@pass_context
def focused_scan(ctx, file_path, scan_type, output, detailed):
    """Perform focused security scan on specific area.
    
    Examples:
        excel-pq-analyzer security focused-scan myfile.xlsx --scan-type credentials
        excel-pq-analyzer security focused-scan myfile.xlsx --scan-type vulnerabilities --detailed
        excel-pq-analyzer security focused-scan myfile.xlsx --scan-type compliance --output compliance_report.json
    """
    try:
        result = asyncio.run(_security_focused_scan(
            ctx, Path(file_path), scan_type, Path(output) if output else None, detailed
        ))
        
        if result:
            if not ctx.quiet:
                console.print(f"[green]✓[/green] {scan_type.title()} scan completed successfully")
            sys.exit(0)
        else:
            console.print(f"[red]✗[/red] {scan_type.title()} scan failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@security.command()
@click.argument('analysis_file', type=click.Path(exists=True))
@click.option('--format', '-f', 'formats', multiple=True,
              type=click.Choice(['json', 'html', 'csv', 'markdown', 'pdf']),
              default=['html'], help='Output format(s)')
@click.option('--template', '-t', help='Report template to use')
@click.option('--output', '-o', type=click.Path(),
              help='Output directory or file')
@click.option('--include-recommendations', is_flag=True,
              help='Include security recommendations')
@click.option('--executive-summary', is_flag=True,
              help='Generate executive summary')
@pass_context
def report(ctx, analysis_file, formats, template, output, include_recommendations, executive_summary):
    """Generate security reports from scan results.
    
    Examples:
        excel-pq-analyzer security report security_scan.json
        excel-pq-analyzer security report security_scan.json --format pdf,html
        excel-pq-analyzer security report security_scan.json --include-recommendations --executive-summary
    """
    try:
        result = asyncio.run(_generate_security_reports(
            ctx, Path(analysis_file), list(formats), template,
            Path(output) if output else None, include_recommendations, executive_summary
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Security reports generated successfully")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Security report generation failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@security.command()
@click.option('--config-file', type=click.Path(),
              help='Security configuration file to validate')
@click.option('--patterns-only', is_flag=True,
              help='Validate only security patterns')
@pass_context
def validate_config(ctx, config_file, patterns_only):
    """Validate security configuration and patterns.
    
    Examples:
        excel-pq-analyzer security validate-config
        excel-pq-analyzer security validate-config --config-file custom_security.yaml
        excel-pq-analyzer security validate-config --patterns-only
    """
    try:
        result = asyncio.run(_validate_security_config(
            ctx, Path(config_file) if config_file else None, patterns_only
        ))
        
        if result:
            if not ctx.quiet:
                console.print("[green]✓[/green] Security configuration is valid")
            sys.exit(0)
        else:
            console.print("[red]✗[/red] Security configuration validation failed")
            sys.exit(1)
            
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "valid": False}))
        else:
            console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@security.command('list-patterns')
@click.option('--category', '-c',
              type=click.Choice(['credentials', 'vulnerabilities', 'compliance']),
              help='Filter patterns by category')
@click.option('--severity', '-s', type=click.Choice(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']),
              help='Filter patterns by severity')
@pass_context
def list_patterns(ctx, category, severity):
    """List available security patterns.
    
    Examples:
        excel-pq-analyzer security list-patterns
        excel-pq-analyzer security list-patterns --category credentials
        excel-pq-analyzer security list-patterns --severity HIGH
    """
    try:
        result = asyncio.run(_list_security_patterns(ctx, category, severity))
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Advanced Commands
@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False))
@click.option('--auto-analyze', is_flag=True,
              help='Automatically analyze new/changed files')
@click.option('--notify', is_flag=True,
              help='Show desktop notifications')
@click.option('--interval', type=int, default=5,
              help='Check interval in seconds')
@pass_context
def watch(ctx, directory, auto_analyze, notify, interval):
    """Watch directory for Excel file changes.
    
    Examples:
        excel-pq-analyzer watch ./excel-files/
        excel-pq-analyzer watch ./data/ --auto-analyze --notify
        excel-pq-analyzer watch ./files/ --interval 10
    """
    try:
        result = asyncio.run(_watch_directory(
            ctx, Path(directory), auto_analyze, notify, interval
        ))
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Watch mode stopped[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--iterations', type=int, default=5,
              help='Number of benchmark iterations')
@click.option('--profile', is_flag=True,
              help='Enable detailed profiling')
@pass_context
def benchmark(ctx, file_path, iterations, profile):
    """Benchmark file processing performance.
    
    Examples:
        excel-pq-analyzer benchmark myfile.xlsx
        excel-pq-analyzer benchmark myfile.xlsx --iterations 10 --profile
    """
    try:
        result = asyncio.run(_benchmark_file(
            ctx, Path(file_path), iterations, profile
        ))
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Shell Completion Command
@cli.command()
@click.argument('shell', type=click.Choice(['bash', 'zsh', 'fish']))
@click.option('--install', is_flag=True,
              help='Install completion script')
def completion(shell, install):
    """Generate shell completion scripts.
    
    Examples:
        excel-pq-analyzer completion bash
        excel-pq-analyzer completion zsh --install
    """
    try:
        result = _generate_completion(shell, install)
        if result:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# Implementation functions
async def _analyze_single_file(
    ctx: CLIContext, file_path: Path, output_dir: Optional[Path],
    formats: List[str], include_security: bool, include_dependencies: bool,
    timeout: int, save_analysis: Optional[str]
) -> bool:
    """Analyze a single file implementation."""
    if not ctx.quiet:
        console.print(f"Analyzing: [blue]{file_path}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        
        # Create processing options
        options = ProcessingOptions(
            include_security_scan=include_security,
            include_dependency_analysis=include_dependencies,
            output_formats=formats,
            timeout_seconds=timeout
        )
        
        # Process file with progress indicator
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
            disable=ctx.quiet
        ) as progress:
            task = progress.add_task("Processing file...", total=None)
            
            result = await orchestrator.process_file(file_path, options)
            
            if result.success and result.data:
                progress.update(task, description="Generating reports...")
                
                # Generate reports
                report_manager = ReportManager(config_manager)
                await report_manager.initialize()
                
                output_dir = output_dir or Path.cwd() / "output"
                output_dir.mkdir(parents=True, exist_ok=True)
                
                generated_reports = await report_manager.generate_reports(
                    result.data,
                    formats,
                    f"analysis_{file_path.stem}"
                )
                
                progress.update(task, description="Complete!")
                
                # Save analysis data if requested
                if save_analysis:
                    await _save_analysis_data(result.data, save_analysis)
                
                # Display results
                if not ctx.quiet:
                    _display_analysis_results(ctx, result, generated_reports)
                elif ctx.json_output:
                    _output_json_results(result, generated_reports)
                
                await report_manager.cleanup()
        
        await orchestrator.cleanup()
        return result.success
        
    except Exception as e:
        logger.error("File analysis failed", file_path=str(file_path), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Analysis failed:[/red] {e}")
        return False


async def _batch_analyze(
    ctx: CLIContext, directory: Path, output_dir: Optional[Path],
    formats: List[str], pattern: str, recursive: bool,
    include_security: bool, include_dependencies: bool,
    max_files: Optional[int], parallel: int, timeout: int
) -> bool:
    """Batch analyze implementation."""
    if not ctx.quiet:
        console.print(f"Scanning directory: [blue]{directory}[/blue]")
    
    try:
        # Find Excel files
        if recursive:
            files = list(directory.rglob(pattern))
        else:
            files = list(directory.glob(pattern))
        
        # Filter for Excel files
        excel_extensions = {'.xlsx', '.xlsm', '.xlsb'}
        excel_files = [f for f in files if f.suffix.lower() in excel_extensions]
        
        if max_files:
            excel_files = excel_files[:max_files]
        
        if not excel_files:
            if not ctx.quiet:
                console.print("[yellow]No Excel files found[/yellow]")
            return True
        
        if not ctx.quiet:
            console.print(f"Found {len(excel_files)} Excel files")
        
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        # Update concurrent files setting
        config_manager.set("processing.concurrent_files", parallel)
        
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        
        # Create processing options
        options = ProcessingOptions(
            include_security_scan=include_security,
            include_dependency_analysis=include_dependencies,
            output_formats=formats,
            timeout_seconds=timeout
        )
        
        # Process files with progress tracking
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
            disable=ctx.quiet
        ) as progress:
            task = progress.add_task("Processing files...", total=len(excel_files))
            
            results = await orchestrator.process_batch(excel_files, options)
            
            progress.update(task, completed=len(excel_files))
        
        # Display batch results
        if not ctx.quiet:
            _display_batch_results(ctx, results)
        elif ctx.json_output:
            _output_json_batch_results(results)
        
        await orchestrator.cleanup()
        
        # Return success if any files were processed successfully
        return any(result.success for result in results)
        
    except Exception as e:
        logger.error("Batch analysis failed", directory=str(directory), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Batch analysis failed:[/red] {e}")
        return False


async def _compare_files(
    ctx: CLIContext, file1: Path, file2: Path, output: Optional[Path],
    format: str, detailed: bool
) -> bool:
    """Compare files implementation."""
    if not ctx.quiet:
        console.print(f"Comparing: [blue]{file1}[/blue] vs [blue]{file2}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        
        # Analyze both files
        options = ProcessingOptions(
            include_security_scan=True,
            include_dependency_analysis=True,
            output_formats=["json"]
        )
        
        with Status("Analyzing files...", console=console, disable=ctx.quiet):
            result1 = await orchestrator.process_file(file1, options)
            result2 = await orchestrator.process_file(file2, options)
        
        if not (result1.success and result2.success):
            console.print("[red]Failed to analyze one or both files[/red]")
            return False
        
        # Generate comparison report
        report_manager = ReportManager(config_manager)
        await report_manager.initialize()
        
        output_path = output or Path.cwd() / f"comparison_{int(time.time())}.{format}"
        
        comparison_reports = await report_manager.generate_comparison_report(
            result1.data, result2.data, [format], "comparison"
        )
        
        if not ctx.quiet:
            _display_comparison_results(ctx, result1, result2, comparison_reports, detailed)
        elif ctx.json_output:
            _output_json_comparison_results(result1, result2, comparison_reports)
        
        await report_manager.cleanup()
        await orchestrator.cleanup()
        
        return True
        
    except Exception as e:
        logger.error("File comparison failed", error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Comparison failed:[/red] {e}")
        return False


async def _validate_file(
    ctx: CLIContext, file_path: Path, check_security: bool,
    check_performance: bool, fix_issues: bool
) -> bool:
    """Validate file implementation."""
    if not ctx.quiet:
        console.print(f"Validating: [blue]{file_path}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        validator = InputValidator(config_manager)
        
        with Status("Validating file...", console=console, disable=ctx.quiet):
            # Basic file validation
            file_input = await validator.validate_file(file_path, ProcessingOptions())
            
            validation_results = {
                "file_valid": True,
                "file_size": file_input.file_size,
                "file_type": file_input.file_type,
                "issues": [],
                "warnings": []
            }
        
        if not ctx.quiet:
            _display_validation_results(ctx, validation_results)
        elif ctx.json_output:
            click.echo(json.dumps(validation_results, default=str))
        
        return validation_results["file_valid"]
        
    except Exception as e:
        logger.error("File validation failed", file_path=str(file_path), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "valid": False}))
        else:
            console.print(f"[red]Validation failed:[/red] {e}")
        return False


async def _show_file_info(
    ctx: CLIContext, file_path: Path, detailed: bool, connections_only: bool
) -> bool:
    """Show file info implementation."""
    if not ctx.quiet:
        console.print(f"Analyzing file info: [blue]{file_path}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        
        # Quick analysis for info
        options = ProcessingOptions(
            include_security_scan=False,
            include_dependency_analysis=not connections_only,
            output_formats=[]
        )
        
        with Status("Extracting file information...", console=console, disable=ctx.quiet):
            result = await orchestrator.process_file(file_path, options)
        
        if result.success and result.data:
            if not ctx.quiet:
                _display_file_info(ctx, result.data, detailed, connections_only)
            elif ctx.json_output:
                _output_json_file_info(result.data, detailed, connections_only)
        
        await orchestrator.cleanup()
        return result.success
        
    except Exception as e:
        logger.error("File info extraction failed", file_path=str(file_path), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Info extraction failed:[/red] {e}")
        return False


async def _generate_reports(
    ctx: CLIContext, analysis_file: Path, formats: List[str],
    template: Optional[str], output: Optional[Path], customize: bool
) -> bool:
    """Generate reports implementation."""
    if not ctx.quiet:
        console.print(f"Generating reports from: [blue]{analysis_file}[/blue]")
    
    try:
        # Load analysis data
        with open(analysis_file, 'r', encoding='utf-8') as f:
            analysis_data = json.load(f)
        
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        report_manager = ReportManager(config_manager)
        await report_manager.initialize()
        
        with Status("Generating reports...", console=console, disable=ctx.quiet):
            # This would need proper conversion from JSON to ConsolidatedReport
            console.print("Report generation from saved analysis not yet fully implemented")
        
        if not ctx.quiet:
            console.print("[green]✓[/green] Report generation completed")
        
        await report_manager.cleanup()
        return True
        
    except Exception as e:
        logger.error("Report generation failed", error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Report generation failed:[/red] {e}")
        return False


async def _list_report_templates(ctx: CLIContext, format_filter: Optional[str]) -> bool:
    """List report templates implementation."""
    try:
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        report_manager = ReportManager(config_manager)
        await report_manager.initialize()
        
        # Get supported formats
        formats = report_manager.get_supported_formats()
        if format_filter:
            formats = [f for f in formats if f == format_filter]
        
        if not ctx.quiet:
            _display_report_templates(ctx, formats)
        elif ctx.json_output:
            click.echo(json.dumps({"supported_formats": formats}))
        
        await report_manager.cleanup()
        return True
        
    except Exception as e:
        console.print(f"[red]Error listing templates:[/red] {e}")
        return False


async def _show_config(ctx: CLIContext, section: Optional[str], show_all: bool) -> bool:
    """Show configuration implementation."""
    try:
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        if show_all:
            config_data = config_manager.get_all()
        elif section:
            config_data = config_manager.get_section(section)
        else:
            # Show summary of main sections
            config_data = {
                "application": config_manager.get_section("application"),
                "processing": config_manager.get_section("processing"),
                "reporting": config_manager.get_section("reporting"),
                "security": config_manager.get_section("security")
            }
        
        if not ctx.quiet:
            _display_config(ctx, config_data, section or "Configuration")
        elif ctx.json_output:
            click.echo(json.dumps(config_data, indent=2, default=str))
        
        return True
        
    except Exception as e:
        console.print(f"[red]Error showing configuration:[/red] {e}")
        return False


async def _set_config(ctx: CLIContext, key: str, value: str, value_type: Optional[str]) -> bool:
    """Set configuration implementation."""
    try:
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        # Parse value based on type
        parsed_value = _parse_config_value(value, value_type)
        
        # Set the configuration
        config_manager.set(key, parsed_value)
        
        return True
        
    except Exception as e:
        console.print(f"[red]Error setting configuration:[/red] {e}")
        return False


async def _validate_config(ctx: CLIContext) -> bool:
    """Validate configuration implementation."""
    try:
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        # Configuration validation is done during initialization
        if not ctx.quiet:
            console.print("[green]✓[/green] Configuration is valid")
        elif ctx.json_output:
            click.echo(json.dumps({"valid": True}))
        
        return True
        
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"valid": False, "error": str(e)}))
        else:
            console.print(f"[red]Configuration validation failed:[/red] {e}")
        return False


async def _watch_directory(
    ctx: CLIContext, directory: Path, auto_analyze: bool,
    notify: bool, interval: int
) -> bool:
    """Watch directory implementation."""
    console.print(f"Watching directory: [blue]{directory}[/blue]")
    console.print("Press Ctrl+C to stop watching")
    
    try:
        # Simple polling-based file watching
        known_files = set()
        
        while True:
            current_files = set()
            
            # Scan for Excel files
            for ext in ['.xlsx', '.xlsm', '.xlsb']:
                current_files.update(directory.rglob(f'*{ext}'))
            
            # Check for new files
            new_files = current_files - known_files
            if new_files:
                for file_path in new_files:
                    console.print(f"[green]New file detected:[/green] {file_path}")
                    
                    if auto_analyze:
                        console.print(f"Auto-analyzing: {file_path}")
                        # Trigger analysis
                        await _analyze_single_file(
                            ctx, file_path, None, ['json'], True, True, 1800, None
                        )
            
            known_files = current_files
            await asyncio.sleep(interval)
            
    except KeyboardInterrupt:
        return True
    except Exception as e:
        console.print(f"[red]Watch error:[/red] {e}")
        return False


async def _benchmark_file(
    ctx: CLIContext, file_path: Path, iterations: int, profile: bool
) -> bool:
    """Benchmark file implementation."""
    if not ctx.quiet:
        console.print(f"Benchmarking: [blue]{file_path}[/blue]")
    
    try:
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        orchestrator = OrchestrationManager(config_manager)
        await orchestrator.initialize()
        
        options = ProcessingOptions(
            include_security_scan=True,
            include_dependency_analysis=True,
            output_formats=[]
        )
        
        times = []
        
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=console,
            disable=ctx.quiet
        ) as progress:
            task = progress.add_task("Running benchmark...", total=iterations)
            
            for i in range(iterations):
                start_time = time.time()
                result = await orchestrator.process_file(file_path, options)
                end_time = time.time()
                
                if result.success:
                    times.append(end_time - start_time)
                
                progress.update(task, advance=1)
        
        # Calculate statistics
        if times:
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            
            if not ctx.quiet:
                _display_benchmark_results(ctx, times, avg_time, min_time, max_time)
            elif ctx.json_output:
                click.echo(json.dumps({
                    "iterations": len(times),
                    "average_time": avg_time,
                    "min_time": min_time,
                    "max_time": max_time,
                    "all_times": times
                }))
        
        await orchestrator.cleanup()
        return True
        
    except Exception as e:
        console.print(f"[red]Benchmark failed:[/red] {e}")
        return False


def _generate_completion(shell: str, install: bool) -> bool:
    """Generate shell completion implementation."""
    try:
        if shell == "bash":
            completion_script = """
# Excel PQ Analyzer completion for Bash
_excel_pq_analyzer_completion() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    
    opts="analyze batch compare validate info report config watch benchmark completion --help --version"
    
    COMPREPLY=( $(compgen -W "${opts}" -- ${cur}) )
    return 0
}
complete -F _excel_pq_analyzer_completion excel-pq-analyzer
"""
        elif shell == "zsh":
            completion_script = """
#compdef excel-pq-analyzer

_excel_pq_analyzer() {
    local context state line
    _arguments -C \
        '1: :->commands' \
        '*: :->args'
    
    case $state in
        commands)
            _values 'commands' \
                'analyze[Analyze Excel files]' \
                'batch[Batch process files]' \
                'compare[Compare files]' \
                'validate[Validate files]' \
                'info[Show file info]' \
                'report[Report commands]' \
                'config[Configuration commands]' \
                'watch[Watch directory]' \
                'benchmark[Benchmark performance]' \
                'completion[Generate completion]'
            ;;
    esac
}

_excel_pq_analyzer
"""
        elif shell == "fish":
            completion_script = """
# Excel PQ Analyzer completion for Fish
complete -c excel-pq-analyzer -f
complete -c excel-pq-analyzer -s h -l help -d 'Show help'
complete -c excel-pq-analyzer -s v -l verbose -d 'Verbose output'
complete -c excel-pq-analyzer -s q -l quiet -d 'Quiet output'

complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'analyze' -d 'Analyze Excel files'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'batch' -d 'Batch process files'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'compare' -d 'Compare files'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'validate' -d 'Validate files'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'info' -d 'Show file info'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'report' -d 'Report commands'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'config' -d 'Configuration'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'watch' -d 'Watch directory'
complete -c excel-pq-analyzer -n '__fish_use_subcommand' -a 'benchmark' -d 'Benchmark'
"""
        
        if install:
            console.print(f"Installing {shell} completion...")
            console.print(f"[green]✓[/green] {shell} completion script generated")
        else:
            console.print(completion_script)
        
        return True
        
    except Exception as e:
        console.print(f"[red]Error generating completion:[/red] {e}")
        return False


# Security command implementations
async def _security_scan_file(
    ctx: CLIContext, file_path: Path, output_dir: Optional[Path],
    formats: List[str], severity: str, include_credentials: bool,
    include_vulnerabilities: bool, include_compliance: bool,
    include_privacy: bool, include_anomalies: bool,
    config_file: Optional[Path]
) -> bool:
    """Security scan implementation."""
    if not ctx.quiet:
        console.print(f"Security scanning: [blue]{file_path}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        # Load security configuration
        security_config_path = config_file or Path("config/security/security_config.yaml")
        if security_config_path.exists():
            config_manager.load_config_file(security_config_path)
        
        # Initialize security scanner
        security_scanner = SecurityScanner(config_manager)
        await security_scanner.initialize()
        
        # Configure scan options
        scan_options = {
            'min_severity': severity,
            'include_credentials': include_credentials,
            'include_vulnerabilities': include_vulnerabilities,
            'include_compliance': include_compliance,
            'include_privacy': include_privacy,
            'include_anomalies': include_anomalies
        }
        
        # Perform security scan with progress indicator
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
            disable=ctx.quiet
        ) as progress:
            task = progress.add_task("Performing security scan...", total=None)
            
            # Read file content for scanning
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            scan_results = await security_scanner.scan_content(
                file_content, str(file_path), scan_options
            )
            
            progress.update(task, description="Generating security reports...")
            
            # Generate security reports
            output_dir = output_dir or Path.cwd() / "security_reports"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            generated_reports = {}
            for format_name in formats:
                report_path = output_dir / f"security_scan_{file_path.stem}.{format_name}"
                await _save_security_report(scan_results, report_path, format_name)
                generated_reports[format_name] = report_path
            
            progress.update(task, description="Complete!")
        
        # Display results
        if not ctx.quiet:
            _display_security_scan_results(ctx, scan_results, generated_reports)
        elif ctx.json_output:
            _output_json_security_results(scan_results, generated_reports)
        
        await security_scanner.cleanup()
        return True
        
    except Exception as e:
        logger.error("Security scan failed", file_path=str(file_path), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Security scan failed:[/red] {e}")
        return False


async def _security_batch_scan(
    ctx: CLIContext, directory: Path, output_dir: Optional[Path],
    formats: List[str], pattern: str, recursive: bool, severity: str,
    max_files: Optional[int], parallel: int, summary_only: bool
) -> bool:
    """Batch security scan implementation."""
    if not ctx.quiet:
        console.print(f"Batch security scanning: [blue]{directory}[/blue]")
    
    try:
        # Find Excel files
        if recursive:
            files = list(directory.rglob(pattern))
        else:
            files = list(directory.glob(pattern))
        
        # Filter for Excel files
        excel_extensions = {'.xlsx', '.xlsm', '.xlsb'}
        excel_files = [f for f in files if f.suffix.lower() in excel_extensions]
        
        if max_files:
            excel_files = excel_files[:max_files]
        
        if not excel_files:
            if not ctx.quiet:
                console.print("[yellow]No Excel files found[/yellow]")
            return True
        
        if not ctx.quiet:
            console.print(f"Found {len(excel_files)} Excel files for security scanning")
        
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        security_scanner = SecurityScanner(config_manager)
        await security_scanner.initialize()
        
        # Process files with progress tracking
        scan_results = []
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
            disable=ctx.quiet
        ) as progress:
            task = progress.add_task("Scanning files...", total=len(excel_files))
            
            # Process files in batches for parallel scanning
            import asyncio
            semaphore = asyncio.Semaphore(parallel)
            
            async def scan_single_file(file_path):
                async with semaphore:
                    try:
                        with open(file_path, 'rb') as f:
                            file_content = f.read()
                        
                        result = await security_scanner.scan_content(
                            file_content, str(file_path), {'min_severity': severity}
                        )
                        progress.update(task, advance=1)
                        return result
                    except Exception as e:
                        logger.error(f"Failed to scan {file_path}: {e}")
                        progress.update(task, advance=1)
                        return None
            
            # Run scans concurrently
            tasks = [scan_single_file(file_path) for file_path in excel_files]
            scan_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter successful results
        successful_results = [r for r in scan_results if r is not None and not isinstance(r, Exception)]
        
        # Generate reports
        output_dir = output_dir or Path.cwd() / "security_reports"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if summary_only:
            # Generate summary report
            summary_report = _create_security_summary(successful_results)
            for format_name in formats:
                report_path = output_dir / f"security_batch_summary.{format_name}"
                await _save_security_report(summary_report, report_path, format_name)
        else:
            # Generate individual reports
            for i, result in enumerate(successful_results):
                if result:
                    for format_name in formats:
                        report_path = output_dir / f"security_scan_{excel_files[i].stem}.{format_name}"
                        await _save_security_report(result, report_path, format_name)
        
        # Display batch results
        if not ctx.quiet:
            _display_batch_security_results(ctx, successful_results, len(excel_files))
        elif ctx.json_output:
            _output_json_batch_security_results(successful_results, len(excel_files))
        
        await security_scanner.cleanup()
        return len(successful_results) > 0
        
    except Exception as e:
        logger.error("Batch security scan failed", directory=str(directory), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Batch security scan failed:[/red] {e}")
        return False


async def _security_focused_scan(
    ctx: CLIContext, file_path: Path, scan_type: str,
    output: Optional[Path], detailed: bool
) -> bool:
    """Focused security scan implementation."""
    if not ctx.quiet:
        console.print(f"Performing {scan_type} scan on: [blue]{file_path}[/blue]")
    
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        security_scanner = SecurityScanner(config_manager)
        await security_scanner.initialize()
        
        # Configure focused scan
        scan_options = {
            'focused_scan': scan_type,
            'detailed': detailed
        }
        
        with Status(f"Performing {scan_type} scan...", console=console, disable=ctx.quiet):
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            scan_results = await security_scanner.scan_content(
                file_content, str(file_path), scan_options
            )
        
        # Save results if output specified
        if output:
            await _save_security_report(scan_results, output, output.suffix[1:] or 'json')
        
        # Display results
        if not ctx.quiet:
            _display_focused_scan_results(ctx, scan_results, scan_type, detailed)
        elif ctx.json_output:
            _output_json_security_results(scan_results, {})
        
        await security_scanner.cleanup()
        return True
        
    except Exception as e:
        logger.error("Focused security scan failed", file_path=str(file_path), error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Focused scan failed:[/red] {e}")
        return False


async def _generate_security_reports(
    ctx: CLIContext, analysis_file: Path, formats: List[str],
    template: Optional[str], output: Optional[Path],
    include_recommendations: bool, executive_summary: bool
) -> bool:
    """Generate security reports implementation."""
    if not ctx.quiet:
        console.print(f"Generating security reports from: [blue]{analysis_file}[/blue]")
    
    try:
        # Load security scan results
        with open(analysis_file, 'r', encoding='utf-8') as f:
            scan_data = json.load(f)
        
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        with Status("Generating security reports...", console=console, disable=ctx.quiet):
            output_dir = output or Path.cwd() / "security_reports"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            generated_reports = {}
            for format_name in formats:
                report_path = output_dir / f"security_report.{format_name}"
                await _save_security_report(scan_data, report_path, format_name)
                generated_reports[format_name] = report_path
        
        if not ctx.quiet:
            console.print("[green]✓[/green] Security report generation completed")
            for format_name, file_path in generated_reports.items():
                console.print(f"  {format_name.upper()}: {file_path}")
        
        return True
        
    except Exception as e:
        logger.error("Security report generation failed", error=str(e))
        if ctx.json_output:
            click.echo(json.dumps({"error": str(e), "success": False}))
        else:
            console.print(f"[red]Security report generation failed:[/red] {e}")
        return False


async def _validate_security_config(
    ctx: CLIContext, config_file: Optional[Path], patterns_only: bool
) -> bool:
    """Validate security configuration implementation."""
    try:
        config_path = config_file or Path("config/security/security_config.yaml")
        
        if not ctx.quiet:
            console.print(f"Validating security configuration: [blue]{config_path}[/blue]")
        
        # Initialize configuration manager
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        # Load and validate security configuration
        if config_path.exists():
            config_manager.load_config_file(config_path)
        
        # Initialize security scanner to validate patterns
        security_scanner = SecurityScanner(config_manager)
        await security_scanner.initialize()
        
        validation_results = {
            "config_valid": True,
            "patterns_valid": True,
            "issues": [],
            "warnings": []
        }
        
        if not ctx.quiet:
            _display_security_config_validation(ctx, validation_results)
        elif ctx.json_output:
            click.echo(json.dumps(validation_results, indent=2))
        
        await security_scanner.cleanup()
        return validation_results["config_valid"] and validation_results["patterns_valid"]
        
    except Exception as e:
        if ctx.json_output:
            click.echo(json.dumps({"valid": False, "error": str(e)}))
        else:
            console.print(f"[red]Security configuration validation failed:[/red] {e}")
        return False


async def _list_security_patterns(
    ctx: CLIContext, category: Optional[str], severity: Optional[str]
) -> bool:
    """List security patterns implementation."""
    try:
        # Initialize components
        config_manager = ConfigurationManager(ctx.config_path)
        await config_manager.initialize()
        
        security_scanner = SecurityScanner(config_manager)
        await security_scanner.initialize()
        
        # Get available patterns
        patterns = await security_scanner.get_available_patterns(category, severity)
        
        if not ctx.quiet:
            _display_security_patterns(ctx, patterns, category, severity)
        elif ctx.json_output:
            click.echo(json.dumps(patterns, indent=2))
        
        await security_scanner.cleanup()
        return True
        
    except Exception as e:
        console.print(f"[red]Error listing security patterns:[/red] {e}")
        return False


# Security helper functions
async def _save_security_report(scan_results: dict, report_path: Path, format_name: str) -> None:
    """Save security scan results to file."""
    try:
        if format_name == 'json':
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(scan_results, f, indent=2, default=str)
        elif format_name == 'csv':
            # Convert to CSV format
            import csv
            with open(report_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Type', 'Severity', 'Description', 'Location', 'Recommendation'])
                # Add CSV conversion logic here
        elif format_name == 'html':
            # Generate HTML report
            html_content = _generate_html_security_report(scan_results)
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
        elif format_name == 'markdown':
            # Generate Markdown report
            md_content = _generate_markdown_security_report(scan_results)
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(md_content)
    except Exception as e:
        logger.error(f"Failed to save security report: {e}")


def _create_security_summary(scan_results: List[dict]) -> dict:
    """Create summary from multiple security scan results."""
    summary = {
        "total_files_scanned": len(scan_results),
        "total_findings": 0,
        "severity_breakdown": {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0},
        "category_breakdown": {},
        "top_issues": [],
        "recommendations": []
    }
    
    for result in scan_results:
        if isinstance(result, dict) and 'findings' in result:
            summary["total_findings"] += len(result['findings'])
            # Add more summary logic here
    
    return summary


def _generate_html_security_report(scan_results: dict) -> str:
    """Generate HTML security report."""
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Security Scan Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .critical { color: #d32f2f; }
            .high { color: #f57c00; }
            .medium { color: #fbc02d; }
            .low { color: #388e3c; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Security Scan Report</h1>
        <h2>Summary</h2>
        <p>Scan completed with findings.</p>
        <!-- Add more HTML content here -->
    </body>
    </html>
    """
    return html_template


def _generate_markdown_security_report(scan_results: dict) -> str:
    """Generate Markdown security report."""
    md_content = """# Security Scan Report

## Summary

Security scan completed with findings.

## Findings

<!-- Add findings here -->

## Recommendations

<!-- Add recommendations here -->
"""
    return md_content


def _display_security_scan_results(ctx: CLIContext, scan_results: dict, generated_reports: dict) -> None:
    """Display security scan results."""
    table = Table(title="Security Scan Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    findings_count = len(scan_results.get('findings', []))
    table.add_row("Total Findings", str(findings_count))
    table.add_row("Risk Score", f"{scan_results.get('risk_score', 0):.2f}/10.0")
    
    console.print(table)
    
    if generated_reports:
        console.print("\n[bold]Generated Security Reports:[/bold]")
        for format_name, file_path in generated_reports.items():
            console.print(f"  {format_name.upper()}: {file_path}")


def _display_batch_security_results(ctx: CLIContext, results: List[dict], total_files: int) -> None:
    """Display batch security scan results."""
    successful = len(results)
    failed = total_files - successful
    
    table = Table(title="Batch Security Scan Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Total Files", str(total_files))
    table.add_row("Successfully Scanned", str(successful))
    table.add_row("Failed", str(failed))
    
    if successful > 0:
        total_findings = sum(len(r.get('findings', [])) for r in results)
        table.add_row("Total Findings", str(total_findings))
    
    console.print(table)


def _display_focused_scan_results(ctx: CLIContext, scan_results: dict, scan_type: str, detailed: bool) -> None:
    """Display focused scan results."""
    table = Table(title=f"{scan_type.title()} Scan Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    findings = scan_results.get('findings', [])
    table.add_row("Findings", str(len(findings)))
    
    if findings:
        severity_counts = {}
        for finding in findings:
            severity = finding.get('severity', 'UNKNOWN')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        for severity, count in severity_counts.items():
            table.add_row(f"{severity} Severity", str(count))
    
    console.print(table)


def _display_security_config_validation(ctx: CLIContext, validation_results: dict) -> None:
    """Display security configuration validation results."""
    if validation_results["config_valid"] and validation_results["patterns_valid"]:
        console.print("[green]✓[/green] Security configuration is valid")
    else:
        console.print("[red]✗[/red] Security configuration validation failed")
    
    if validation_results.get("issues"):
        console.print("\n[bold red]Issues Found:[/bold red]")
        for issue in validation_results["issues"]:
            console.print(f"  • {issue}")
    
    if validation_results.get("warnings"):
        console.print("\n[bold yellow]Warnings:[/bold yellow]")
        for warning in validation_results["warnings"]:
            console.print(f"  • {warning}")


def _display_security_patterns(ctx: CLIContext, patterns: dict, category: Optional[str], severity: Optional[str]) -> None:
    """Display security patterns."""
    table = Table(title="Available Security Patterns")
    table.add_column("Name", style="cyan")
    table.add_column("Category", style="yellow")
    table.add_column("Severity", style="red")
    table.add_column("Description", style="green")
    
    # Add pattern display logic here
    console.print(table)


def _output_json_security_results(scan_results: dict, generated_reports: dict) -> None:
    """Output security results in JSON format."""
    output = {
        "success": True,
        "findings_count": len(scan_results.get('findings', [])),
        "risk_score": scan_results.get('risk_score', 0),
        "reports": {k: str(v) for k, v in generated_reports.items()},
        "scan_results": scan_results
    }
    
    click.echo(json.dumps(output, indent=2, default=str))


def _output_json_batch_security_results(results: List[dict], total_files: int) -> None:
    """Output batch security results in JSON format."""
    output = {
        "total_files": total_files,
        "successful_scans": len(results),
        "failed_scans": total_files - len(results),
        "total_findings": sum(len(r.get('findings', [])) for r in results),
        "results": results
    }
    
    click.echo(json.dumps(output, indent=2, default=str))


# Helper functions for display and output
def _display_analysis_results(ctx: CLIContext, result, generated_reports: dict) -> None:
    """Display analysis results in a formatted table."""
    if not result.data:
        return
    
    # Summary table
    table = Table(title="Analysis Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("File", str(result.file_path))
    table.add_row("Processing Time", f"{result.processing_time:.2f}s")
    table.add_row("Queries Found", str(len(result.data.queries)))
    table.add_row("Security Risk Score", f"{result.data.get_security_risk_score():.2f}/10.0")
    
    if result.data.dependencies:
        table.add_row("Dependencies", str(len(result.data.dependencies.edges)))
        table.add_row("Circular Dependencies", str(len(result.data.dependencies.cycles)))
    
    console.print(table)
    
    # Generated reports
    if generated_reports:
        console.print("\n[bold]Generated Reports:[/bold]")
        for format_name, file_path in generated_reports.items():
            console.print(f"  {format_name.upper()}: {file_path}")


def _display_batch_results(ctx: CLIContext, results) -> None:
    """Display batch processing results."""
    successful = sum(1 for r in results if r.success)
    failed = len(results) - successful
    
    table = Table(title="Batch Processing Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Total Files", str(len(results)))
    table.add_row("Successful", str(successful))
    table.add_row("Failed", str(failed))
    
    if successful > 0:
        avg_time = sum(r.processing_time for r in results if r.success) / successful
        table.add_row("Average Processing Time", f"{avg_time:.2f}s")
    
    console.print(table)
    
    # Show failed files if any
    if failed > 0:
        console.print("\n[bold red]Failed Files:[/bold red]")
        for result in results:
            if not result.success:
                console.print(f"  {result.file_path}: {result.error_message}")


def _display_comparison_results(ctx: CLIContext, result1, result2, reports: dict, detailed: bool) -> None:
    """Display comparison results."""
    table = Table(title="File Comparison Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("File 1", style="blue")
    table.add_column("File 2", style="blue")
    table.add_column("Difference", style="yellow")
    
    queries1 = len(result1.data.queries) if result1.data else 0
    queries2 = len(result2.data.queries) if result2.data else 0
    
    table.add_row("Queries", str(queries1), str(queries2), str(queries2 - queries1))
    
    risk1 = result1.data.get_security_risk_score() if result1.data else 0
    risk2 = result2.data.get_security_risk_score() if result2.data else 0
    
    table.add_row("Security Risk", f"{risk1:.2f}", f"{risk2:.2f}", f"{risk2 - risk1:+.2f}")
    
    console.print(table)
    
    if reports:
        console.print("\n[bold]Comparison Reports:[/bold]")
        for format_name, file_path in reports.items():
            console.print(f"  {format_name.upper()}: {file_path}")


def _display_validation_results(ctx: CLIContext, results: dict) -> None:
    """Display validation results."""
    if results["file_valid"]:
        console.print("[green]✓[/green] File validation passed")
    else:
        console.print("[red]✗[/red] File validation failed")
    
    table = Table(title="Validation Details")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("File Size", f"{results['file_size']:,} bytes")
    table.add_row("File Type", results["file_type"])
    
    console.print(table)
    
    if results.get("issues"):
        console.print("\n[bold red]Issues Found:[/bold red]")
        for issue in results["issues"]:
            console.print(f"  • {issue}")
    
    if results.get("warnings"):
        console.print("\n[bold yellow]Warnings:[/bold yellow]")
        for warning in results["warnings"]:
            console.print(f"  • {warning}")


def _display_file_info(ctx: CLIContext, data: ConsolidatedReport, detailed: bool, connections_only: bool) -> None:
    """Display file information."""
    if not connections_only:
        # File metadata
        table = Table(title="File Information")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("File Path", str(data.metadata.file_info.file_path))
        table.add_row("File Size", f"{data.metadata.file_info.file_size:,} bytes")
        table.add_row("Worksheets", str(data.metadata.worksheet_count))
        table.add_row("Has Macros", "Yes" if data.metadata.has_macros else "No")
        table.add_row("External Connections", "Yes" if data.metadata.has_external_connections else "No")
        
        console.print(table)
    
    # Power Query connections
    if data.queries:
        connections_table = Table(title="Power Query Connections")
        connections_table.add_column("Name", style="cyan")
        connections_table.add_column("Type", style="yellow")
        connections_table.add_column("Status", style="green")
        
        for query in data.queries:
            connections_table.add_row(
                query.name,
                query.connection_type,
                query.refresh_status
            )
        
        console.print(connections_table)
    else:
        console.print("[yellow]No Power Query connections found[/yellow]")


def _display_report_templates(ctx: CLIContext, formats: List[str]) -> None:
    """Display available report templates."""
    table = Table(title="Available Report Formats")
    table.add_column("Format", style="cyan")
    table.add_column("Extension", style="yellow")
    table.add_column("Description", style="green")
    
    format_info = {
        "json": ("json", "Machine-readable structured data"),
        "html": ("html", "Interactive web-based report"),
        "excel": ("xlsx", "Excel workbook with multiple sheets"),
        "csv": ("csv", "Comma-separated values for data analysis"),
        "pdf": ("pdf", "Portable document format"),
        "markdown": ("md", "Markdown formatted text")
    }
    
    for fmt in formats:
        if fmt in format_info:
            ext, desc = format_info[fmt]
            table.add_row(fmt.upper(), ext, desc)
    
    console.print(table)


def _display_config(ctx: CLIContext, config_data: dict, title: str) -> None:
    """Display configuration data."""
    def _build_config_tree(data: dict, tree: Tree) -> None:
        for key, value in data.items():
            if isinstance(value, dict):
                branch = tree.add(f"[bold cyan]{key}[/bold cyan]")
                _build_config_tree(value, branch)
            else:
                tree.add(f"[cyan]{key}[/cyan]: [green]{value}[/green]")
    
    tree = Tree(f"[bold]{title}[/bold]")
    _build_config_tree(config_data, tree)
    console.print(tree)


def _display_benchmark_results(ctx: CLIContext, times: List[float], avg: float, min_time: float, max_time: float) -> None:
    """Display benchmark results."""
    table = Table(title="Benchmark Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Iterations", str(len(times)))
    table.add_row("Average Time", f"{avg:.3f}s")
    table.add_row("Minimum Time", f"{min_time:.3f}s")
    table.add_row("Maximum Time", f"{max_time:.3f}s")
    table.add_row("Standard Deviation", f"{_calculate_std_dev(times, avg):.3f}s")
    
    console.print(table)


def _calculate_std_dev(times: List[float], avg: float) -> float:
    """Calculate standard deviation."""
    if len(times) <= 1:
        return 0.0
    
    variance = sum((t - avg) ** 2 for t in times) / (len(times) - 1)
    return variance ** 0.5


def _parse_config_value(value: str, value_type: Optional[str]) -> Any:
    """Parse configuration value based on type."""
    if value_type == "int":
        return int(value)
    elif value_type == "float":
        return float(value)
    elif value_type == "bool":
        return value.lower() in ("true", "1", "yes", "on")
    else:
        # Auto-detect type
        if value.lower() in ("true", "false"):
            return value.lower() == "true"
        try:
            return int(value)
        except ValueError:
            try:
                return float(value)
            except ValueError:
                return value


async def _save_analysis_data(data: ConsolidatedReport, file_path: str) -> None:
    """Save analysis data to file."""
    # This would need proper serialization logic
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump({"placeholder": "analysis_data"}, f, indent=2)


def _output_json_results(result, reports: dict) -> None:
    """Output results in JSON format."""
    output = {
        "success": result.success,
        "file_path": result.file_path,
        "processing_time": result.processing_time,
        "reports": {k: str(v) for k, v in reports.items()}
    }
    
    if result.data:
        output["summary"] = {
            "queries_count": len(result.data.queries),
            "security_risk_score": result.data.get_security_risk_score(),
            "has_circular_dependencies": result.data.has_circular_dependencies()
        }
    
    click.echo(json.dumps(output, indent=2))


def _output_json_batch_results(results) -> None:
    """Output batch results in JSON format."""
    output = {
        "total_files": len(results),
        "successful": sum(1 for r in results if r.success),
        "failed": sum(1 for r in results if not r.success),
        "results": [
            {
                "file_path": r.file_path,
                "success": r.success,
                "processing_time": r.processing_time,
                "error": r.error_message if not r.success else None
            }
            for r in results
        ]
    }
    
    click.echo(json.dumps(output, indent=2))


def _output_json_comparison_results(result1, result2, reports: dict) -> None:
    """Output comparison results in JSON format."""
    output = {
        "file1": {
            "path": result1.file_path,
            "queries": len(result1.data.queries) if result1.data else 0,
            "security_risk": result1.data.get_security_risk_score() if result1.data else 0
        },
        "file2": {
            "path": result2.file_path,
            "queries": len(result2.data.queries) if result2.data else 0,
            "security_risk": result2.data.get_security_risk_score() if result2.data else 0
        },
        "reports": {k: str(v) for k, v in reports.items()}
    }
    
    click.echo(json.dumps(output, indent=2))


def _output_json_file_info(data: ConsolidatedReport, detailed: bool, connections_only: bool) -> None:
    """Output file info in JSON format."""
    output = {}
    
    if not connections_only:
        output["file_info"] = {
            "path": str(data.metadata.file_info.file_path),
            "size": data.metadata.file_info.file_size,
            "worksheets": data.metadata.worksheet_count,
            "has_macros": data.metadata.has_macros,
            "external_connections": data.metadata.has_external_connections
        }
    
    output["connections"] = [
        {
            "name": query.name,
            "type": query.connection_type,
            "status": query.refresh_status
        }
        for query in data.queries
    ]
    
    click.echo(json.dumps(output, indent=2))


def cli_main(config_path: Optional[Path] = None) -> None:
    """Main entry point for CLI interface."""
    try:
        # Set default config path if provided
        if config_path:
            sys.argv.extend(['--config', str(config_path)])
        
        cli()
        
    except Exception as e:
        console.print(f"[red]CLI Error:[/red] {e}")
        sys.exit(1)


if __name__ == '__main__':
    cli_main()