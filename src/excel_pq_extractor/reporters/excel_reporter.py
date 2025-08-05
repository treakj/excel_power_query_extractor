"""
Excel report generator for Excel Power Query Extractor.

This module provides Excel format report generation with formatted
worksheets, charts, and structured data presentation.
"""

from pathlib import Path

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class ExcelReporter:
    """
    Excel format report generator.
    
    Generates formatted Excel reports with multiple worksheets,
    charts, and professional presentation suitable for business use.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize Excel reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize the Excel reporter."""
        if self._initialized:
            return
        
        logger.info("Initializing Excel reporter")
        
        try:
            # TODO: Initialize XlsxWriter with custom formats and styles
            
            self._initialized = True
            logger.info("Excel reporter initialized successfully")
            
        except Exception as e:
            logger.error("Excel reporter initialization failed", error=str(e))
            raise ReportGenerationError(f"Excel reporter initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up Excel reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate Excel format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating Excel report", output_path=str(output_path))
        
        try:
            # TODO: Implement comprehensive Excel report generation
            # This would create multiple worksheets with:
            # - Summary dashboard
            # - Query details
            # - Security findings
            # - Dependency analysis
            # - Charts and visualizations
            
            import xlsxwriter
            
            workbook = xlsxwriter.Workbook(str(output_path))
            
            # Create worksheets
            await self._create_summary_worksheet(workbook, data)
            await self._create_queries_worksheet(workbook, data)
            
            if data.security and data.security.findings:
                await self._create_security_worksheet(workbook, data)
            
            if data.dependencies:
                await self._create_dependencies_worksheet(workbook, data)
            
            workbook.close()
            
            logger.debug("Excel report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("Excel report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"Excel report generation failed: {e}")
    
    async def _create_summary_worksheet(self, workbook, data: ConsolidatedReport) -> None:
        """Create summary worksheet with key metrics."""
        worksheet = workbook.add_worksheet('Summary')
        
        # Define formats
        title_format = workbook.add_format({
            'bold': True,
            'font_size': 16,
            'bg_color': '#4472C4',
            'font_color': 'white'
        })
        
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D9E2F3'
        })
        
        # Title
        worksheet.write('A1', 'Excel Power Query Analysis Report', title_format)
        worksheet.merge_range('A1:B1', 'Excel Power Query Analysis Report', title_format)
        
        # File information
        row = 3
        worksheet.write(f'A{row}', 'File Information', header_format)
        worksheet.write(f'A{row+1}', 'File Path:')
        worksheet.write(f'B{row+1}', str(data.metadata.file_info.file_path))
        worksheet.write(f'A{row+2}', 'File Size (MB):')
        worksheet.write(f'B{row+2}', data.metadata.file_info.file_size / (1024*1024))
        worksheet.write(f'A{row+3}', 'File Type:')
        worksheet.write(f'B{row+3}', data.metadata.file_info.file_type)
        
        # Summary metrics
        row = 8
        worksheet.write(f'A{row}', 'Summary Metrics', header_format)
        worksheet.write(f'A{row+1}', 'Total Queries:')
        worksheet.write(f'B{row+1}', len(data.queries))
        worksheet.write(f'A{row+2}', 'Worksheets:')
        worksheet.write(f'B{row+2}', data.metadata.worksheet_count)
        worksheet.write(f'A{row+3}', 'Has Macros:')
        worksheet.write(f'B{row+3}', 'Yes' if data.metadata.has_macros else 'No')
        worksheet.write(f'A{row+4}', 'Security Risk Score:')
        worksheet.write(f'B{row+4}', data.get_security_risk_score())
        
        # Auto-fit columns
        worksheet.set_column('A:A', 20)
        worksheet.set_column('B:B', 30)
    
    async def _create_queries_worksheet(self, workbook, data: ConsolidatedReport) -> None:
        """Create worksheet with query details."""
        worksheet = workbook.add_worksheet('Queries')
        
        # Define formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D9E2F3',
            'border': 1
        })
        
        cell_format = workbook.add_format({'border': 1})
        
        # Headers
        headers = ['Connection ID', 'Name', 'Type', 'Description', 'M Code Length', 'Last Refresh']
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
        
        # Data rows
        for row, query in enumerate(data.queries, 1):
            worksheet.write(row, 0, query.connection_id, cell_format)
            worksheet.write(row, 1, query.name, cell_format)
            worksheet.write(row, 2, query.connection_type, cell_format)
            worksheet.write(row, 3, query.description or 'N/A', cell_format)
            worksheet.write(row, 4, len(query.m_code_raw), cell_format)
            worksheet.write(row, 5, str(query.last_refresh) if query.last_refresh else 'N/A', cell_format)
        
        # Auto-fit columns
        for col in range(len(headers)):
            worksheet.set_column(col, col, 15)
    
    async def _create_security_worksheet(self, workbook, data: ConsolidatedReport) -> None:
        """Create worksheet with security findings."""
        worksheet = workbook.add_worksheet('Security')
        
        # Define formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D9E2F3',
            'border': 1
        })
        
        high_format = workbook.add_format({'bg_color': '#FFEBEE', 'border': 1})
        medium_format = workbook.add_format({'bg_color': '#FFF3E0', 'border': 1})
        low_format = workbook.add_format({'bg_color': '#F3E5F5', 'border': 1})
        cell_format = workbook.add_format({'border': 1})
        
        # Headers
        headers = ['Finding ID', 'Severity', 'Category', 'Description', 'Location', 'Recommendation']
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
        
        # Data rows
        for row, finding in enumerate(data.security.findings, 1):
            # Choose format based on severity
            if finding.severity == 'high':
                row_format = high_format
            elif finding.severity == 'medium':
                row_format = medium_format
            elif finding.severity == 'low':
                row_format = low_format
            else:
                row_format = cell_format
            
            worksheet.write(row, 0, finding.finding_id, row_format)
            worksheet.write(row, 1, finding.severity.upper(), row_format)
            worksheet.write(row, 2, finding.category, row_format)
            worksheet.write(row, 3, finding.description, row_format)
            worksheet.write(row, 4, finding.location, row_format)
            worksheet.write(row, 5, finding.recommendation, row_format)
        
        # Auto-fit columns
        for col in range(len(headers)):
            worksheet.set_column(col, col, 20)
    
    async def _create_dependencies_worksheet(self, workbook, data: ConsolidatedReport) -> None:
        """Create worksheet with dependency analysis."""
        worksheet = workbook.add_worksheet('Dependencies')
        
        # Define formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#D9E2F3',
            'border': 1
        })
        
        cell_format = workbook.add_format({'border': 1})
        
        # Summary information
        worksheet.write('A1', 'Dependency Analysis Summary', header_format)
        worksheet.write('A3', 'Total Queries:')
        worksheet.write('B3', len(data.dependencies.nodes))
        worksheet.write('A4', 'Dependencies:')
        worksheet.write('B4', len(data.dependencies.edges))
        worksheet.write('A5', 'Circular Dependencies:')
        worksheet.write('B5', len(data.dependencies.cycles))
        
        # Dependencies table
        if data.dependencies.edges:
            row = 7
            worksheet.write(f'A{row}', 'Dependencies', header_format)
            
            headers = ['Source Query', 'Target Query', 'Dependency Type', 'Strength']
            for col, header in enumerate(headers):
                worksheet.write(row + 1, col, header, header_format)
            
            for i, edge in enumerate(data.dependencies.edges):
                data_row = row + 2 + i
                worksheet.write(data_row, 0, edge.source_query, cell_format)
                worksheet.write(data_row, 1, edge.target_query, cell_format)
                worksheet.write(data_row, 2, edge.dependency_type, cell_format)
                worksheet.write(data_row, 3, edge.strength, cell_format)
        
        # Auto-fit columns
        worksheet.set_column('A:D', 20)