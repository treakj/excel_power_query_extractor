"""
HTML report generator for Excel Power Query Extractor.

This module provides HTML format report generation with interactive
visualizations and user-friendly presentation.
"""

from pathlib import Path

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class HTMLReporter:
    """
    HTML format report generator.
    
    Generates interactive HTML reports with visualizations,
    dependency graphs, and user-friendly presentation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize HTML reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self.template_dir = Path(config_manager.get("reporting.template_dir", "templates/reports"))
    
    async def initialize(self) -> None:
        """Initialize the HTML reporter and load templates."""
        if self._initialized:
            return
        
        logger.info("Initializing HTML reporter")
        
        try:
            # TODO: Initialize Jinja2 template engine
            # This would load HTML templates for different report sections
            
            self._initialized = True
            logger.info("HTML reporter initialized successfully")
            
        except Exception as e:
            logger.error("HTML reporter initialization failed", error=str(e))
            raise ReportGenerationError(f"HTML reporter initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up HTML reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate HTML format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating HTML report", output_path=str(output_path))
        
        try:
            # TODO: Implement comprehensive HTML report generation
            # This would use Jinja2 templates and include:
            # - Interactive dependency graphs with Plotly
            # - Security findings visualization
            # - Query details with syntax highlighting
            # - Statistics and charts
            
            html_content = self._generate_html_content(data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.debug("HTML report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("HTML report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"HTML report generation failed: {e}")
    
    def _generate_html_content(self, data: ConsolidatedReport) -> str:
        """
        Generate HTML content for the report.
        
        Args:
            data: Consolidated report data
            
        Returns:
            HTML content string
        """
        # TODO: Use Jinja2 templates for proper HTML generation
        # This is a placeholder implementation
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Excel Power Query Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; }}
                .query-item {{ border: 1px solid #ddd; padding: 10px; margin: 10px 0; }}
                .security-finding {{ padding: 10px; margin: 5px 0; border-radius: 3px; }}
                .severity-high {{ background-color: #ffebee; border-left: 4px solid #f44336; }}
                .severity-medium {{ background-color: #fff3e0; border-left: 4px solid #ff9800; }}
                .severity-low {{ background-color: #f3e5f5; border-left: 4px solid #9c27b0; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Excel Power Query Analysis Report</h1>
                <p><strong>File:</strong> {data.metadata.file_info.file_path}</p>
                <p><strong>File Size:</strong> {data.metadata.file_info.file_size / (1024*1024):.2f} MB</p>
                <p><strong>Generated:</strong> {data.generation_timestamp}</p>
            </div>
            
            <div class="section">
                <h2>Summary</h2>
                <table>
                    <tr><th>Metric</th><th>Value</th></tr>
                    <tr><td>Total Queries</td><td>{len(data.queries)}</td></tr>
                    <tr><td>Worksheets</td><td>{data.metadata.worksheet_count}</td></tr>
                    <tr><td>Has Macros</td><td>{'Yes' if data.metadata.has_macros else 'No'}</td></tr>
                    <tr><td>Security Risk Score</td><td>{data.get_security_risk_score():.2f}/10.0</td></tr>
                </table>
            </div>
            
            <div class="section">
                <h2>Power Query Connections</h2>
                {self._generate_queries_section(data.queries)}
            </div>
            
            {self._generate_security_section(data) if data.security else ''}
            
            {self._generate_dependencies_section(data) if data.dependencies else ''}
            
            <div class="section">
                <h2>Statistics</h2>
                <pre>{self._format_statistics(data.statistics)}</pre>
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    def _generate_queries_section(self, queries) -> str:
        """Generate HTML section for queries."""
        if not queries:
            return "<p>No Power Query connections found.</p>"
        
        html = ""
        for query in queries:
            html += f"""
            <div class="query-item">
                <h3>{query.name}</h3>
                <p><strong>ID:</strong> {query.connection_id}</p>
                <p><strong>Type:</strong> {query.connection_type}</p>
                <p><strong>Description:</strong> {query.description or 'N/A'}</p>
                <p><strong>M Code Length:</strong> {len(query.m_code_raw)} characters</p>
            </div>
            """
        
        return html
    
    def _generate_security_section(self, data: ConsolidatedReport) -> str:
        """Generate HTML section for security findings."""
        if not data.security or not data.security.findings:
            return """
            <div class="section">
                <h2>Security Analysis</h2>
                <p>No security issues found.</p>
            </div>
            """
        
        html = f"""
        <div class="section">
            <h2>Security Analysis</h2>
            <p><strong>Risk Score:</strong> {data.security.risk_score:.2f}/10.0</p>
            <h3>Findings</h3>
        """
        
        for finding in data.security.findings:
            severity_class = f"severity-{finding.severity}"
            html += f"""
            <div class="security-finding {severity_class}">
                <h4>{finding.category.title()} - {finding.severity.upper()}</h4>
                <p>{finding.description}</p>
                <p><strong>Location:</strong> {finding.location}</p>
                <p><strong>Recommendation:</strong> {finding.recommendation}</p>
            </div>
            """
        
        html += "</div>"
        return html
    
    def _generate_dependencies_section(self, data: ConsolidatedReport) -> str:
        """Generate HTML section for dependencies."""
        if not data.dependencies:
            return ""
        
        html = f"""
        <div class="section">
            <h2>Dependency Analysis</h2>
            <p><strong>Total Queries:</strong> {len(data.dependencies.nodes)}</p>
            <p><strong>Dependencies:</strong> {len(data.dependencies.edges)}</p>
            <p><strong>Circular Dependencies:</strong> {len(data.dependencies.cycles)}</p>
            
            {f'<h3>Circular Dependencies Detected</h3><ul>' + ''.join(f'<li>{" -> ".join(cycle)}</li>' for cycle in data.dependencies.cycles) + '</ul>' if data.dependencies.cycles else ''}
        </div>
        """
        
        return html
    
    def _format_statistics(self, statistics: dict) -> str:
        """Format statistics as readable text."""
        import json
        return json.dumps(statistics, indent=2)