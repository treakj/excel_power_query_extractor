"""
PDF report generator for Excel Power Query Extractor.

This module provides PDF format report generation with executive summaries,
professional formatting, and comprehensive documentation suitable for
management and audit purposes.
"""

import io
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        PageBreak, Image, KeepTogether
    )
    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics.charts.piecharts import Pie
    from reportlab.graphics.charts.barcharts import VerticalBarChart
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    # Define dummy values to avoid errors
    colors = None
    letter = None
    A4 = None
    Drawing = None
    SimpleDocTemplate = None
    Paragraph = None
    Spacer = None
    Table = None
    TableStyle = None
    PageBreak = None
    Image = None
    KeepTogether = None
    getSampleStyleSheet = None
    ParagraphStyle = None
    inch = None
    Pie = None
    VerticalBarChart = None

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport, SecurityFinding
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class PDFReporter:
    """
    PDF format report generator.
    
    Generates professional PDF reports with executive summaries,
    charts, and comprehensive analysis suitable for business use.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize PDF reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self.styles = None
        self.page_size = A4
        
        # Report configuration
        self.include_executive_summary = config_manager.get(
            "reporting.pdf.include_executive_summary", True
        )
        self.include_charts = config_manager.get(
            "reporting.pdf.include_charts", True
        )
        self.include_detailed_analysis = config_manager.get(
            "reporting.pdf.include_detailed_analysis", True
        )
        self.company_logo = config_manager.get(
            "reporting.pdf.company_logo", None
        )
    
    async def initialize(self) -> None:
        """Initialize the PDF reporter and styles."""
        if self._initialized:
            return
        
        logger.info("Initializing PDF reporter")
        
        try:
            # Initialize ReportLab styles
            self.styles = getSampleStyleSheet()
            self._create_custom_styles()
            
            self._initialized = True
            logger.info("PDF reporter initialized successfully")
            
        except Exception as e:
            logger.error("PDF reporter initialization failed", error=str(e))
            raise ReportGenerationError(f"PDF reporter initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up PDF reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate PDF format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()

        if not REPORTLAB_AVAILABLE:
            raise ReportGenerationError(
                "PDF reporting requires reportlab package. "
                "Install it with: pip install reportlab"
            )

        logger.debug("Generating PDF report", output_path=str(output_path))

        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=self.page_size,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build story (content)
            story = []
            
            # Title page
            story.extend(self._create_title_page(data))
            story.append(PageBreak())
            
            # Executive summary
            if self.include_executive_summary:
                story.extend(self._create_executive_summary(data))
                story.append(PageBreak())
            
            # File analysis overview
            story.extend(self._create_file_analysis_overview(data))
            story.append(PageBreak())
            
            # Power Query inventory
            story.extend(self._create_query_inventory(data))
            story.append(PageBreak())
            
            # Security analysis
            if data.security and data.security.findings:
                story.extend(self._create_security_analysis(data))
                story.append(PageBreak())
            
            # Dependency analysis
            if data.dependencies:
                story.extend(self._create_dependency_analysis(data))
                story.append(PageBreak())
            
            # Detailed analysis
            if self.include_detailed_analysis:
                story.extend(self._create_detailed_analysis(data))
            
            # Build PDF
            doc.build(story)
            
            logger.debug("PDF report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("PDF report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"PDF report generation failed: {e}")
    
    def _create_custom_styles(self) -> None:
        """Create custom paragraph styles for the PDF."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.HexColor('#2E4057')
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.HexColor('#4A90A4')
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#2E4057'),
            borderWidth=1,
            borderColor=colors.HexColor('#4A90A4'),
            borderPadding=5
        ))
        
        # Executive summary style
        self.styles.add(ParagraphStyle(
            name='ExecutiveSummary',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=14,
            spaceAfter=10,
            leftIndent=20,
            rightIndent=20
        ))
        
        # Risk high style
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.red,
            backColor=colors.HexColor('#FFEBEE')
        ))
        
        # Risk medium style
        self.styles.add(ParagraphStyle(
            name='RiskMedium',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.orange,
            backColor=colors.HexColor('#FFF3E0')
        ))
        
        # Risk low style
        self.styles.add(ParagraphStyle(
            name='RiskLow',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.purple,
            backColor=colors.HexColor('#F3E5F5')
        ))
    
    def _create_title_page(self, data: ConsolidatedReport) -> List[Any]:
        """Create title page content."""
        story = []
        
        # Company logo if available
        if self.company_logo and Path(self.company_logo).exists():
            try:
                logo = Image(self.company_logo, width=2*inch, height=1*inch)
                logo.hAlign = 'CENTER'
                story.append(logo)
                story.append(Spacer(1, 0.5*inch))
            except Exception:
                logger.warning("Failed to load company logo", logo_path=self.company_logo)
        
        # Title
        story.append(Paragraph(
            "Excel Power Query Analysis Report",
            self.styles['CustomTitle']
        ))
        story.append(Spacer(1, 0.5*inch))
        
        # File information
        file_info = f"""
        <b>File:</b> {data.metadata.file_info.file_path}<br/>
        <b>File Size:</b> {data.metadata.file_info.file_size / (1024*1024):.2f} MB<br/>
        <b>Generated:</b> {data.generation_timestamp.strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>Total Queries:</b> {len(data.queries)}<br/>
        <b>Security Risk Score:</b> {data.get_security_risk_score():.1f}/10.0
        """
        
        story.append(Paragraph(file_info, self.styles['Normal']))
        story.append(Spacer(1, 1*inch))
        
        # Summary metrics table
        summary_data = [
            ['Metric', 'Value'],
            ['Total Queries', str(len(data.queries))],
            ['Worksheets', str(data.metadata.worksheet_count)],
            ['Has Macros', 'Yes' if data.metadata.has_macros else 'No'],
            ['External Connections', 'Yes' if data.metadata.has_external_connections else 'No'],
            ['Security Findings', str(len(data.security.findings)) if data.security else '0'],
            ['Circular Dependencies', str(len(data.dependencies.cycles)) if data.dependencies else '0']
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90A4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        
        return story
    
    def _create_executive_summary(self, data: ConsolidatedReport) -> List[Any]:
        """Create executive summary section."""
        story = []
        
        story.append(Paragraph("Executive Summary", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # Key findings
        risk_score = data.get_security_risk_score()
        risk_level = "Low" if risk_score < 3 else "Medium" if risk_score < 7 else "High"
        
        summary_text = f"""
        This report provides a comprehensive analysis of the Excel workbook containing 
        {len(data.queries)} Power Query connections. The analysis reveals a 
        <b>{risk_level.lower()} security risk level</b> with a score of {risk_score:.1f}/10.0.
        """
        
        if data.dependencies and data.dependencies.cycles:
            summary_text += f"""
            <br/><br/>
            <b>Critical Finding:</b> {len(data.dependencies.cycles)} circular dependencies 
            were detected, which may cause performance issues and refresh failures.
            """
        
        if data.security and data.security.findings:
            high_risk_findings = [f for f in data.security.findings if f.severity == 'high']
            if high_risk_findings:
                summary_text += f"""
                <br/><br/>
                <b>Security Alert:</b> {len(high_risk_findings)} high-severity security 
                findings require immediate attention.
                """
        
        story.append(Paragraph(summary_text, self.styles['ExecutiveSummary']))
        story.append(Spacer(1, 0.3*inch))
        
        # Recommendations
        story.append(Paragraph("Key Recommendations", self.styles['SectionHeader']))
        
        recommendations = []
        
        if data.dependencies and data.dependencies.cycles:
            recommendations.append("• Resolve circular dependencies to improve performance and reliability")
        
        if data.security and data.security.findings:
            high_findings = [f for f in data.security.findings if f.severity in ['high', 'critical']]
            if high_findings:
                recommendations.append("• Address high-priority security vulnerabilities immediately")
        
        if len(data.queries) > 50:
            recommendations.append("• Consider consolidating queries to reduce complexity")
        
        recommendations.append("• Implement regular security scans and dependency analysis")
        recommendations.append("• Document query purposes and data lineage for better governance")
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.styles['Normal']))
        
        return story
    
    def _create_file_analysis_overview(self, data: ConsolidatedReport) -> List[Any]:
        """Create file analysis overview section."""
        story = []
        
        story.append(Paragraph("File Analysis Overview", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # File metadata table
        metadata_data = [
            ['Property', 'Value'],
            ['File Path', str(data.metadata.file_info.file_path)],
            ['File Size', f"{data.metadata.file_info.file_size / (1024*1024):.2f} MB"],
            ['File Type', data.metadata.file_info.file_type],
            ['Checksum', data.metadata.file_info.checksum[:16] + '...'],
            ['Worksheet Count', str(data.metadata.worksheet_count)],
            ['Has Macros', 'Yes' if data.metadata.has_macros else 'No'],
            ['External Connections', 'Yes' if data.metadata.has_external_connections else 'No'],
            ['Creation Date', str(data.metadata.creation_date) if data.metadata.creation_date else 'Unknown'],
            ['Last Modified', str(data.metadata.last_modified) if data.metadata.last_modified else 'Unknown'],
            ['Author', data.metadata.author or 'Unknown'],
            ['Application', data.metadata.application or 'Unknown']
        ]
        
        metadata_table = Table(metadata_data, colWidths=[2.5*inch, 3.5*inch])
        metadata_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90A4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        story.append(metadata_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Worksheet information
        if data.metadata.worksheet_names:
            story.append(Paragraph("Worksheets", self.styles['SectionHeader']))
            
            worksheet_text = ", ".join(data.metadata.worksheet_names[:10])
            if len(data.metadata.worksheet_names) > 10:
                worksheet_text += f" ... and {len(data.metadata.worksheet_names) - 10} more"
            
            story.append(Paragraph(worksheet_text, self.styles['Normal']))
        
        return story
    
    def _create_query_inventory(self, data: ConsolidatedReport) -> List[Any]:
        """Create Power Query inventory section."""
        story = []
        
        story.append(Paragraph("Power Query Inventory", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        if not data.queries:
            story.append(Paragraph("No Power Query connections found.", self.styles['Normal']))
            return story
        
        # Query summary by type
        query_types = {}
        for query in data.queries:
            query_type = query.connection_type
            query_types[query_type] = query_types.get(query_type, 0) + 1
        
        # Create pie chart if charts are enabled
        if self.include_charts and len(query_types) > 1:
            chart = self._create_query_type_pie_chart(query_types)
            if chart:
                story.append(chart)
                story.append(Spacer(1, 0.2*inch))
        
        # Query details table
        query_data = [['Name', 'Type', 'Description', 'M Code Length', 'Last Refresh']]
        
        for query in data.queries[:20]:  # Limit to first 20 queries
            query_data.append([
                query.name[:30] + '...' if len(query.name) > 30 else query.name,
                query.connection_type,
                (query.description[:40] + '...') if query.description and len(query.description) > 40 else (query.description or 'N/A'),
                str(len(query.m_code_raw)),
                str(query.last_refresh.date()) if query.last_refresh else 'N/A'
            ])
        
        if len(data.queries) > 20:
            query_data.append(['...', '...', f'And {len(data.queries) - 20} more queries', '...', '...'])
        
        query_table = Table(query_data, colWidths=[1.5*inch, 1*inch, 2*inch, 0.8*inch, 1*inch])
        query_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90A4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        story.append(query_table)
        
        return story
    
    def _create_security_analysis(self, data: ConsolidatedReport) -> List[Any]:
        """Create security analysis section."""
        story = []
        
        story.append(Paragraph("Security Analysis", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        if not data.security or not data.security.findings:
            story.append(Paragraph("No security issues found.", self.styles['Normal']))
            return story
        
        # Security summary
        findings_by_severity = {}
        for finding in data.security.findings:
            severity = finding.severity
            findings_by_severity[severity] = findings_by_severity.get(severity, 0) + 1
        
        summary_text = f"""
        Security scan completed with risk score: <b>{data.security.risk_score:.1f}/10.0</b><br/>
        Total findings: {len(data.security.findings)}<br/>
        """
        
        for severity in ['critical', 'high', 'medium', 'low']:
            count = findings_by_severity.get(severity, 0)
            if count > 0:
                summary_text += f"{severity.title()}: {count} findings<br/>"
        
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Security findings table
        findings_data = [['Severity', 'Category', 'Description', 'Location']]
        
        for finding in data.security.findings[:15]:  # Limit to first 15 findings
            style_name = f'Risk{finding.severity.title()}'
            findings_data.append([
                finding.severity.upper(),
                finding.category,
                finding.description[:60] + '...' if len(finding.description) > 60 else finding.description,
                finding.location[:40] + '...' if len(finding.location) > 40 else finding.location
            ])
        
        if len(data.security.findings) > 15:
            findings_data.append(['...', '...', f'And {len(data.security.findings) - 15} more findings', '...'])
        
        findings_table = Table(findings_data, colWidths=[0.8*inch, 1.2*inch, 2.5*inch, 1.8*inch])
        findings_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90A4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        story.append(findings_table)
        
        return story
    
    def _create_dependency_analysis(self, data: ConsolidatedReport) -> List[Any]:
        """Create dependency analysis section."""
        story = []
        
        story.append(Paragraph("Dependency Analysis", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        if not data.dependencies:
            story.append(Paragraph("No dependency analysis available.", self.styles['Normal']))
            return story
        
        # Dependency summary
        summary_text = f"""
        Total queries analyzed: {len(data.dependencies.nodes)}<br/>
        Dependencies found: {len(data.dependencies.edges)}<br/>
        Circular dependencies: {len(data.dependencies.cycles)}<br/>
        Root queries: {len(data.dependencies.root_queries)}<br/>
        Leaf queries: {len(data.dependencies.leaf_queries)}
        """
        
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Circular dependencies warning
        if data.dependencies.cycles:
            story.append(Paragraph("⚠️ Circular Dependencies Detected", self.styles['RiskHigh']))
            
            for i, cycle in enumerate(data.dependencies.cycles[:5]):  # Show first 5 cycles
                cycle_text = f"Cycle {i+1}: {' → '.join(cycle)} → {cycle[0]}"
                story.append(Paragraph(cycle_text, self.styles['Normal']))
            
            if len(data.dependencies.cycles) > 5:
                story.append(Paragraph(f"... and {len(data.dependencies.cycles) - 5} more cycles", self.styles['Normal']))
            
            story.append(Spacer(1, 0.2*inch))
        
        # Dependencies table
        if data.dependencies.edges:
            deps_data = [['Source Query', 'Target Query', 'Type', 'Strength']]
            
            for edge in data.dependencies.edges[:15]:  # Limit to first 15 dependencies
                deps_data.append([
                    edge.source_query[:25] + '...' if len(edge.source_query) > 25 else edge.source_query,
                    edge.target_query[:25] + '...' if len(edge.target_query) > 25 else edge.target_query,
                    edge.dependency_type,
                    f"{edge.strength:.2f}"
                ])
            
            if len(data.dependencies.edges) > 15:
                deps_data.append(['...', '...', f'And {len(data.dependencies.edges) - 15} more', '...'])
            
            deps_table = Table(deps_data, colWidths=[1.8*inch, 1.8*inch, 1*inch, 0.8*inch])
            deps_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90A4')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(deps_table)
        
        return story
    
    def _create_detailed_analysis(self, data: ConsolidatedReport) -> List[Any]:
        """Create detailed analysis section."""
        story = []
        
        story.append(Paragraph("Detailed Analysis", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # M Code analysis
        if data.parsed_code:
            story.append(Paragraph("M Code Analysis", self.styles['SectionHeader']))
            
            total_functions = set()
            total_variables = set()
            total_data_sources = set()
            
            for ast in data.parsed_code:
                total_functions.update(ast.functions_used)
                total_variables.update(ast.variables)
                total_data_sources.update(ast.data_sources)
            
            analysis_text = f"""
            Total unique functions used: {len(total_functions)}<br/>
            Total unique variables: {len(total_variables)}<br/>
            Total unique data sources: {len(total_data_sources)}<br/>
            """
            
            story.append(Paragraph(analysis_text, self.styles['Normal']))
            
            # Most common functions
            if total_functions:
                common_functions = list(total_functions)[:10]
                story.append(Paragraph("Common Functions Used:", self.styles['Normal']))
                story.append(Paragraph(", ".join(common_functions), self.styles['Normal']))
            
            story.append(Spacer(1, 0.2*inch))
        
        # Statistics
        if data.statistics:
            story.append(Paragraph("Processing Statistics", self.styles['SectionHeader']))
            
            stats_text = ""
            for key, value in data.statistics.items():
                if isinstance(value, (int, float)):
                    if isinstance(value, float):
                        stats_text += f"{key.replace('_', ' ').title()}: {value:.2f}<br/>"
                    else:
                        stats_text += f"{key.replace('_', ' ').title()}: {value}<br/>"
                else:
                    stats_text += f"{key.replace('_', ' ').title()}: {str(value)}<br/>"
            
            story.append(Paragraph(stats_text, self.styles['Normal']))
        
        return story
    
    def _create_query_type_pie_chart(self, query_types: Dict[str, int]) -> Optional[Drawing]:
        """Create a pie chart for query types distribution."""
        try:
            drawing = Drawing(400, 200)
            pie = Pie()
            pie.x = 50
            pie.y = 50
            pie.width = 100
            pie.height = 100
            
            pie.data = list(query_types.values())
            pie.labels = list(query_types.keys())
            pie.slices.strokeWidth = 0.5
            
            # Color scheme
            colors_list = [
                colors.HexColor('#4A90A4'),
                colors.HexColor('#83C5BE'),
                colors.HexColor('#FFDDD2'),
                colors.HexColor('#E29578'),
                colors.HexColor('#2E4057')
            ]
            
            for i, slice in enumerate(pie.slices):
                slice.fillColor = colors_list[i % len(colors_list)]
            
            drawing.add(pie)
            return drawing
            
        except Exception as e:
            logger.warning("Failed to create pie chart", error=str(e))
            return None