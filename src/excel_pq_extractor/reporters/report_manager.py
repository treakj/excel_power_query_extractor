"""
Report manager for Excel Power Query Extractor.

This module provides centralized report generation management,
coordinating between different report formats, templates, customization,
and performance optimization.
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger

# Import all reporters
from .json_reporter import JSONReporter
from .html_reporter import HTMLReporter
from .excel_reporter import ExcelReporter
from .csv_reporter import CSVReporter
from .pdf_reporter import PDFReporter
from .markdown_reporter import MarkdownReporter

# Import supporting components
from .template_engine import TemplateEngine
from .report_customizer import ReportCustomizer, ReportCustomization
from .performance_optimizer import PerformanceOptimizer, ProgressInfo


logger = get_logger(__name__)


class ReportManager:
    """
    Central manager for comprehensive report generation.
    
    Coordinates report generation across multiple formats with support for:
    - Multiple output formats (JSON, HTML, Excel, PDF, CSV, Markdown)
    - Template-based customization
    - Performance optimization and streaming
    - Progress tracking and monitoring
    - Branding and styling customization
    - Content filtering and selection
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize report manager.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self._reporters: Dict[str, object] = {}
        
        # Report configuration
        self.supported_formats = config_manager.get(
            "reporting.supported_formats",
            ["json", "html", "excel", "csv", "pdf", "markdown"]
        )
        self.default_format = config_manager.get("reporting.default_format", "json")
        self.template_dir = Path(config_manager.get("reporting.template_dir", "templates/reports"))
        self.output_dir = Path(config_manager.get("reporting.output_dir", "output"))
        
        # Initialize supporting components
        self.template_engine = TemplateEngine(config_manager)
        self.customizer = ReportCustomizer(config_manager)
        self.performance_optimizer = PerformanceOptimizer(config_manager)
    
    async def initialize(self) -> None:
        """Initialize the report manager and all reporters."""
        if self._initialized:
            return
        
        logger.info("Initializing comprehensive report manager")
        
        try:
            # Initialize supporting components
            await self.template_engine.initialize()
            await self.customizer.initialize()
            await self.performance_optimizer.initialize()
            
            # Initialize reporters based on supported formats
            for format_name in self.supported_formats:
                reporter = self._create_reporter(format_name)
                if reporter:
                    await reporter.initialize()
                    self._reporters[format_name] = reporter
            
            # Ensure output directory exists
            self.output_dir.mkdir(parents=True, exist_ok=True)
            
            self._initialized = True
            logger.info("Report manager initialized successfully", 
                       supported_formats=self.supported_formats)
            
        except Exception as e:
            logger.error("Report manager initialization failed", error=str(e))
            raise ReportGenerationError(f"Report manager initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up report manager resources."""
        logger.info("Cleaning up comprehensive report manager")
        
        # Cleanup individual reporters
        for format_name, reporter in self._reporters.items():
            try:
                if hasattr(reporter, 'cleanup'):
                    await reporter.cleanup()
            except Exception as e:
                logger.warning("Reporter cleanup failed", format=format_name, error=str(e))
        
        # Cleanup supporting components
        try:
            await self.template_engine.cleanup()
            await self.customizer.cleanup()
            await self.performance_optimizer.cleanup()
        except Exception as e:
            logger.warning("Component cleanup failed", error=str(e))
        
        self._reporters.clear()
        self._initialized = False
    
    async def generate_reports(
        self,
        data: ConsolidatedReport,
        formats: List[str],
        output_prefix: str = "excel_pq_report",
        customization: Optional[ReportCustomization] = None,
        progress_callback: Optional[Callable[[ProgressInfo], None]] = None
    ) -> Dict[str, Path]:
        """
        Generate comprehensive reports in multiple formats.
        
        Args:
            data: Consolidated report data
            formats: List of output formats to generate
            output_prefix: Prefix for output filenames
            customization: Optional report customization configuration
            progress_callback: Optional progress tracking callback
            
        Returns:
            Dictionary mapping format names to output file paths
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating comprehensive reports", 
                    formats=formats, output_prefix=output_prefix)
        
        try:
            # Apply customization to data
            customized_data = self.customizer.apply_customization(data, customization)
            
            # Use performance optimizer for multiple formats
            if len(formats) > 1:
                results = await self.performance_optimizer.optimize_report_generation(
                    customized_data, formats, self.output_dir, progress_callback
                )
            else:
                # Single format generation
                format_name = formats[0]
                output_path = await self._generate_single_report(
                    customized_data, format_name, output_prefix, customization
                )
                results = {format_name: output_path}
            
            logger.debug("Comprehensive report generation completed", 
                        generated_count=len(results),
                        formats=list(results.keys()))
            
            return results
            
        except Exception as e:
            logger.error("Comprehensive report generation failed", error=str(e))
            raise ReportGenerationError(f"Report generation failed: {e}")
    
    async def generate_single_report(
        self,
        data: ConsolidatedReport,
        format_name: str,
        output_path: Optional[Path] = None,
        customization: Optional[ReportCustomization] = None,
        template_name: Optional[str] = None
    ) -> Path:
        """
        Generate a single report with full customization support.
        
        Args:
            data: Consolidated report data
            format_name: Output format name
            output_path: Optional specific output path
            customization: Optional report customization
            template_name: Optional custom template name
            
        Returns:
            Path to the generated report file
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating single comprehensive report", format=format_name)
        
        try:
            # Apply customization
            customized_data = self.customizer.apply_customization(data, customization)
            
            # Determine output path
            if not output_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"excel_pq_report_{timestamp}.{self._get_file_extension(format_name)}"
                output_path = self.output_dir / filename
            
            # Get reporter
            reporter = self._reporters.get(format_name)
            if not reporter:
                raise ReportGenerationError(f"No reporter available for format: {format_name}")
            
            # Generate report using appropriate method
            if format_name in ["html", "markdown"] and template_name:
                # Use template engine for template-based formats
                await self._generate_templated_report(
                    customized_data, format_name, output_path, template_name, customization
                )
            else:
                # Use dedicated reporter
                await reporter.generate_report(customized_data, output_path)
            
            logger.debug("Single comprehensive report generated", 
                        format=format_name, output_path=str(output_path))
            return output_path
            
        except Exception as e:
            logger.error("Single comprehensive report generation failed", 
                        format=format_name, error=str(e))
            raise ReportGenerationError(f"Failed to generate {format_name} report: {e}")
    
    async def generate_comparison_report(
        self,
        data_before: ConsolidatedReport,
        data_after: ConsolidatedReport,
        formats: List[str],
        output_prefix: str = "excel_pq_comparison"
    ) -> Dict[str, Path]:
        """
        Generate comparison reports between two datasets.
        
        Args:
            data_before: Original consolidated report data
            data_after: Updated consolidated report data
            formats: List of output formats to generate
            output_prefix: Prefix for output filenames
            
        Returns:
            Dictionary mapping format names to output file paths
        """
        logger.debug("Generating comparison reports", formats=formats)
        
        try:
            # Create comparison data structure
            comparison_data = self._create_comparison_data(data_before, data_after)
            
            # Generate reports using comparison data
            results = {}
            for format_name in formats:
                if format_name not in self.supported_formats:
                    logger.warning("Unsupported comparison format", format=format_name)
                    continue
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{output_prefix}_{timestamp}.{self._get_file_extension(format_name)}"
                output_path = self.output_dir / filename
                
                # Generate comparison report
                await self._generate_comparison_report_format(
                    comparison_data, format_name, output_path
                )
                results[format_name] = output_path
            
            logger.debug("Comparison reports generated", count=len(results))
            return results
            
        except Exception as e:
            logger.error("Comparison report generation failed", error=str(e))
            raise ReportGenerationError(f"Comparison report generation failed: {e}")
    
    def _create_reporter(self, format_name: str) -> Optional[object]:
        """Create a reporter instance for the specified format."""
        reporter_classes = {
            "json": JSONReporter,
            "html": HTMLReporter,
            "excel": ExcelReporter,
            "csv": CSVReporter,
            "pdf": PDFReporter,
            "markdown": MarkdownReporter,
        }
        
        reporter_class = reporter_classes.get(format_name)
        if reporter_class:
            return reporter_class(self.config)
        
        logger.warning("No reporter class found for format", format=format_name)
        return None
    
    async def _generate_single_report(
        self,
        data: ConsolidatedReport,
        format_name: str,
        output_prefix: str,
        customization: Optional[ReportCustomization] = None
    ) -> Path:
        """Generate a single report in the specified format."""
        # Determine output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = self._get_file_extension(format_name)
        output_filename = f"{output_prefix}_{timestamp}.{file_extension}"
        output_path = self.output_dir / output_filename
        
        # Get reporter
        reporter = self._reporters.get(format_name)
        if not reporter:
            raise ReportGenerationError(f"No reporter available for format: {format_name}")
        
        # Generate report
        await reporter.generate_report(data, output_path)
        
        return output_path
    
    async def _generate_templated_report(
        self,
        data: ConsolidatedReport,
        format_name: str,
        output_path: Path,
        template_name: str,
        customization: Optional[ReportCustomization] = None
    ) -> None:
        """Generate a report using the template engine."""
        # Get branding and content context
        branding_context = self.customizer.get_branding_context(customization)
        content_context = self.customizer.get_content_context(customization)
        
        # Combine contexts
        template_context = {
            **branding_context,
            **content_context,
        }
        
        # Render template
        language = customization.language if customization else "en"
        rendered_content = await self.template_engine.render_template(
            template_name, data, language, template_context
        )
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(rendered_content)
    
    def _create_comparison_data(
        self,
        data_before: ConsolidatedReport,
        data_after: ConsolidatedReport
    ) -> Dict[str, Any]:
        """Create comparison data structure."""
        return {
            "before": data_before,
            "after": data_after,
            "comparison": {
                "queries_added": self._find_added_queries(data_before, data_after),
                "queries_removed": self._find_removed_queries(data_before, data_after),
                "queries_modified": self._find_modified_queries(data_before, data_after),
                "security_changes": self._compare_security_findings(data_before, data_after),
                "dependency_changes": self._compare_dependencies(data_before, data_after),
            },
            "generation_timestamp": datetime.now(),
        }
    
    def _find_added_queries(self, before: ConsolidatedReport, after: ConsolidatedReport) -> List[str]:
        """Find queries that were added."""
        before_ids = {q.connection_id for q in before.queries}
        after_ids = {q.connection_id for q in after.queries}
        return list(after_ids - before_ids)
    
    def _find_removed_queries(self, before: ConsolidatedReport, after: ConsolidatedReport) -> List[str]:
        """Find queries that were removed."""
        before_ids = {q.connection_id for q in before.queries}
        after_ids = {q.connection_id for q in after.queries}
        return list(before_ids - after_ids)
    
    def _find_modified_queries(self, before: ConsolidatedReport, after: ConsolidatedReport) -> List[Dict[str, Any]]:
        """Find queries that were modified."""
        before_queries = {q.connection_id: q for q in before.queries}
        after_queries = {q.connection_id: q for q in after.queries}
        
        modified = []
        for query_id in before_queries:
            if query_id in after_queries:
                before_query = before_queries[query_id]
                after_query = after_queries[query_id]
                
                if before_query.m_code_raw != after_query.m_code_raw:
                    modified.append({
                        "connection_id": query_id,
                        "name": after_query.name,
                        "changes": {
                            "m_code_changed": True,
                            "before_length": len(before_query.m_code_raw),
                            "after_length": len(after_query.m_code_raw),
                        }
                    })
        
        return modified
    
    def _compare_security_findings(self, before: ConsolidatedReport, after: ConsolidatedReport) -> Dict[str, Any]:
        """Compare security findings between reports."""
        before_findings = before.security.findings if before.security else []
        after_findings = after.security.findings if after.security else []
        
        before_risk = before.get_security_risk_score()
        after_risk = after.get_security_risk_score()
        
        return {
            "risk_score_change": after_risk - before_risk,
            "findings_before": len(before_findings),
            "findings_after": len(after_findings),
            "findings_change": len(after_findings) - len(before_findings),
        }
    
    def _compare_dependencies(self, before: ConsolidatedReport, after: ConsolidatedReport) -> Dict[str, Any]:
        """Compare dependencies between reports."""
        before_deps = before.dependencies if before.dependencies else None
        after_deps = after.dependencies if after.dependencies else None
        
        before_cycles = len(before_deps.cycles) if before_deps else 0
        after_cycles = len(after_deps.cycles) if after_deps else 0
        
        return {
            "circular_dependencies_before": before_cycles,
            "circular_dependencies_after": after_cycles,
            "circular_dependencies_change": after_cycles - before_cycles,
        }
    
    async def _generate_comparison_report_format(
        self,
        comparison_data: Dict[str, Any],
        format_name: str,
        output_path: Path
    ) -> None:
        """Generate comparison report in specific format."""
        if format_name == "json":
            import json
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(comparison_data, f, indent=2, default=str, ensure_ascii=False)
        
        elif format_name == "html":
            # Generate HTML comparison report
            html_content = self._generate_comparison_html(comparison_data)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
        
        elif format_name == "markdown":
            # Generate Markdown comparison report
            md_content = self._generate_comparison_markdown(comparison_data)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(md_content)
        
        else:
            # Use regular reporter for other formats
            reporter = self._reporters.get(format_name)
            if reporter:
                # Create a mock consolidated report for comparison
                mock_report = comparison_data["after"]  # Use "after" data as base
                await reporter.generate_report(mock_report, output_path)
    
    def _generate_comparison_html(self, comparison_data: Dict[str, Any]) -> str:
        """Generate HTML content for comparison report."""
        comparison = comparison_data["comparison"]
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Excel Power Query Comparison Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .added {{ color: green; }}
                .removed {{ color: red; }}
                .modified {{ color: orange; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>Excel Power Query Comparison Report</h1>
            <p>Generated: {comparison_data["generation_timestamp"]}</p>
            
            <h2>Summary of Changes</h2>
            <ul>
                <li class="added">Queries Added: {len(comparison["queries_added"])}</li>
                <li class="removed">Queries Removed: {len(comparison["queries_removed"])}</li>
                <li class="modified">Queries Modified: {len(comparison["queries_modified"])}</li>
            </ul>
            
            <h2>Security Changes</h2>
            <p>Risk Score Change: {comparison["security_changes"]["risk_score_change"]:.2f}</p>
            
            <h2>Dependency Changes</h2>
            <p>Circular Dependencies Change: {comparison["dependency_changes"]["circular_dependencies_change"]}</p>
        </body>
        </html>
        """
    
    def _generate_comparison_markdown(self, comparison_data: Dict[str, Any]) -> str:
        """Generate Markdown content for comparison report."""
        comparison = comparison_data["comparison"]
        
        return f"""# Excel Power Query Comparison Report

Generated: {comparison_data["generation_timestamp"]}

## Summary of Changes

- **Queries Added**: {len(comparison["queries_added"])}
- **Queries Removed**: {len(comparison["queries_removed"])}
- **Queries Modified**: {len(comparison["queries_modified"])}

## Security Changes

- **Risk Score Change**: {comparison["security_changes"]["risk_score_change"]:.2f}

## Dependency Changes

- **Circular Dependencies Change**: {comparison["dependency_changes"]["circular_dependencies_change"]}

## Detailed Changes

### Added Queries
{chr(10).join(f"- {query_id}" for query_id in comparison["queries_added"])}

### Removed Queries
{chr(10).join(f"- {query_id}" for query_id in comparison["queries_removed"])}

### Modified Queries
{chr(10).join(f"- {mod['name']} ({mod['connection_id']})" for mod in comparison["queries_modified"])}
"""
    
    def _get_file_extension(self, format_name: str) -> str:
        """Get file extension for a report format."""
        extensions = {
            "json": "json",
            "html": "html",
            "excel": "xlsx",
            "csv": "csv",
            "pdf": "pdf",
            "markdown": "md"
        }
        return extensions.get(format_name, "txt")
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported report formats."""
        return self.supported_formats.copy()
    
    def get_reporter_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about available reporters."""
        info = {}
        for format_name, reporter in self._reporters.items():
            info[format_name] = {
                "class": reporter.__class__.__name__,
                "initialized": hasattr(reporter, '_initialized') and reporter._initialized,
                "capabilities": getattr(reporter, 'capabilities', []),
            }
        return info
    
    async def validate_configuration(self) -> Dict[str, Any]:
        """Validate the current configuration."""
        validation_results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "info": {
                "supported_formats": self.supported_formats,
                "template_dir": str(self.template_dir),
                "output_dir": str(self.output_dir),
                "initialized": self._initialized,
            }
        }
        
        # Check template directory
        if not self.template_dir.exists():
            validation_results["warnings"].append(f"Template directory does not exist: {self.template_dir}")
        
        # Check output directory permissions
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            test_file = self.output_dir / "test_write.tmp"
            test_file.write_text("test")
            test_file.unlink()
        except Exception as e:
            validation_results["errors"].append(f"Cannot write to output directory: {e}")
            validation_results["valid"] = False
        
        # Validate reporters
        for format_name in self.supported_formats:
            if format_name not in self._reporters:
                validation_results["warnings"].append(f"No reporter initialized for format: {format_name}")
        
        return validation_results