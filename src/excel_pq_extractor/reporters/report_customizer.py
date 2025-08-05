"""
Report customization system for Excel Power Query Extractor.

This module provides comprehensive report customization capabilities including
filtering, branding, styling, and content selection for all report formats.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Union

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport, SecurityFinding, PowerQueryConnection
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


@dataclass
class ReportFilter:
    """Configuration for filtering report content."""
    
    # Query filters
    query_types: Optional[Set[str]] = None
    query_names: Optional[Set[str]] = None
    query_name_patterns: Optional[List[str]] = None
    min_code_length: Optional[int] = None
    max_code_length: Optional[int] = None
    
    # Security filters
    security_severities: Optional[Set[str]] = None
    security_categories: Optional[Set[str]] = None
    min_confidence: Optional[float] = None
    
    # Dependency filters
    include_circular_deps_only: bool = False
    min_dependency_strength: Optional[float] = None
    
    # Date filters
    last_refresh_after: Optional[str] = None
    last_refresh_before: Optional[str] = None
    
    # Content filters
    exclude_empty_descriptions: bool = False
    exclude_unused_queries: bool = False


@dataclass
class BrandingConfig:
    """Configuration for report branding and styling."""
    
    # Company information
    company_name: Optional[str] = None
    company_logo: Optional[str] = None
    company_website: Optional[str] = None
    company_address: Optional[str] = None
    
    # Colors (hex codes)
    primary_color: str = "#4A90A4"
    secondary_color: str = "#2E4057"
    accent_color: str = "#83C5BE"
    warning_color: str = "#E29578"
    error_color: str = "#d32f2f"
    success_color: str = "#388e3c"
    
    # Typography
    font_family: str = "Arial, sans-serif"
    header_font_size: str = "24px"
    body_font_size: str = "12px"
    
    # Layout
    page_margins: str = "20px"
    section_spacing: str = "30px"
    
    # Custom CSS/styling
    custom_css: Optional[str] = None
    custom_styles: Dict[str, str] = field(default_factory=dict)


@dataclass
class ContentConfig:
    """Configuration for report content selection."""
    
    # Sections to include
    include_executive_summary: bool = True
    include_file_overview: bool = True
    include_query_inventory: bool = True
    include_code_analysis: bool = True
    include_dependency_analysis: bool = True
    include_security_analysis: bool = True
    include_performance_analysis: bool = True
    include_quality_assessment: bool = True
    include_detailed_queries: bool = True
    include_appendices: bool = True
    
    # Detail levels
    summary_level: str = "detailed"  # "brief", "standard", "detailed"
    max_queries_in_summary: int = 20
    max_findings_in_summary: int = 15
    max_dependencies_in_summary: int = 20
    
    # Code inclusion
    include_m_code: bool = True
    max_code_display_length: int = 1000
    syntax_highlighting: bool = True
    
    # Charts and visualizations
    include_charts: bool = True
    include_dependency_graphs: bool = True
    chart_style: str = "professional"  # "simple", "professional", "colorful"


@dataclass
class ReportCustomization:
    """Complete report customization configuration."""
    
    filters: ReportFilter = field(default_factory=ReportFilter)
    branding: BrandingConfig = field(default_factory=BrandingConfig)
    content: ContentConfig = field(default_factory=ContentConfig)
    
    # Output customization
    output_filename_template: str = "excel_pq_report_{timestamp}"
    include_timestamp_in_filename: bool = True
    
    # Language and localization
    language: str = "en"
    timezone: str = "UTC"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    
    # Custom templates
    custom_templates: Dict[str, str] = field(default_factory=dict)


class ReportCustomizer:
    """
    Report customization system.
    
    Provides comprehensive customization capabilities for reports including
    filtering, branding, content selection, and styling.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize report customizer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Load default customization from config
        self.default_customization = self._load_default_customization()
    
    async def initialize(self) -> None:
        """Initialize the report customizer."""
        if self._initialized:
            return
        
        logger.info("Initializing report customizer")
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up customizer resources."""
        logger.info("Cleaning up report customizer")
        self._initialized = False
    
    def apply_customization(
        self,
        data: ConsolidatedReport,
        customization: Optional[ReportCustomization] = None
    ) -> ConsolidatedReport:
        """
        Apply customization to report data.
        
        Args:
            data: Original consolidated report data
            customization: Customization configuration
            
        Returns:
            Customized consolidated report data
            
        Raises:
            ReportGenerationError: If customization fails
        """
        if not self._initialized:
            raise ReportGenerationError("Report customizer not initialized")
        
        logger.debug("Applying report customization")
        
        try:
            # Use default customization if none provided
            custom_config = customization or self.default_customization
            
            # Create a copy of the data to avoid modifying the original
            customized_data = self._deep_copy_report(data)
            
            # Apply filters
            customized_data = self._apply_filters(customized_data, custom_config.filters)
            
            # Apply content configuration
            customized_data = self._apply_content_config(customized_data, custom_config.content)
            
            logger.debug("Report customization applied successfully")
            return customized_data
            
        except Exception as e:
            logger.error("Report customization failed", error=str(e))
            raise ReportGenerationError(f"Report customization failed: {e}")
    
    def get_branding_context(
        self,
        customization: Optional[ReportCustomization] = None
    ) -> Dict[str, Any]:
        """
        Get branding context for template rendering.
        
        Args:
            customization: Customization configuration
            
        Returns:
            Branding context dictionary
        """
        custom_config = customization or self.default_customization
        branding = custom_config.branding
        
        return {
            "company_name": branding.company_name,
            "company_logo": branding.company_logo,
            "company_website": branding.company_website,
            "company_address": branding.company_address,
            "colors": {
                "primary": branding.primary_color,
                "secondary": branding.secondary_color,
                "accent": branding.accent_color,
                "warning": branding.warning_color,
                "error": branding.error_color,
                "success": branding.success_color,
            },
            "typography": {
                "font_family": branding.font_family,
                "header_font_size": branding.header_font_size,
                "body_font_size": branding.body_font_size,
            },
            "layout": {
                "page_margins": branding.page_margins,
                "section_spacing": branding.section_spacing,
            },
            "custom_css": branding.custom_css,
            "custom_styles": branding.custom_styles,
        }
    
    def get_content_context(
        self,
        customization: Optional[ReportCustomization] = None
    ) -> Dict[str, Any]:
        """
        Get content configuration context.
        
        Args:
            customization: Customization configuration
            
        Returns:
            Content context dictionary
        """
        custom_config = customization or self.default_customization
        content = custom_config.content
        
        return {
            "sections": {
                "executive_summary": content.include_executive_summary,
                "file_overview": content.include_file_overview,
                "query_inventory": content.include_query_inventory,
                "code_analysis": content.include_code_analysis,
                "dependency_analysis": content.include_dependency_analysis,
                "security_analysis": content.include_security_analysis,
                "performance_analysis": content.include_performance_analysis,
                "quality_assessment": content.include_quality_assessment,
                "detailed_queries": content.include_detailed_queries,
                "appendices": content.include_appendices,
            },
            "detail_level": content.summary_level,
            "limits": {
                "max_queries_in_summary": content.max_queries_in_summary,
                "max_findings_in_summary": content.max_findings_in_summary,
                "max_dependencies_in_summary": content.max_dependencies_in_summary,
                "max_code_display_length": content.max_code_display_length,
            },
            "features": {
                "include_m_code": content.include_m_code,
                "syntax_highlighting": content.syntax_highlighting,
                "include_charts": content.include_charts,
                "include_dependency_graphs": content.include_dependency_graphs,
                "chart_style": content.chart_style,
            },
        }
    
    def create_custom_filter(
        self,
        filter_func: Callable[[ConsolidatedReport], ConsolidatedReport],
        name: str,
        description: str = ""
    ) -> None:
        """
        Register a custom filter function.
        
        Args:
            filter_func: Function that takes and returns ConsolidatedReport
            name: Name of the filter
            description: Description of what the filter does
        """
        if not hasattr(self, '_custom_filters'):
            self._custom_filters = {}
        
        self._custom_filters[name] = {
            'function': filter_func,
            'description': description
        }
        
        logger.debug("Custom filter registered", name=name, description=description)
    
    def _load_default_customization(self) -> ReportCustomization:
        """Load default customization from configuration."""
        # Load branding configuration
        branding = BrandingConfig(
            company_name=self.config.get("reporting.branding.company_name"),
            company_logo=self.config.get("reporting.branding.company_logo"),
            company_website=self.config.get("reporting.branding.company_website"),
            company_address=self.config.get("reporting.branding.company_address"),
            primary_color=self.config.get("reporting.branding.primary_color", "#4A90A4"),
            secondary_color=self.config.get("reporting.branding.secondary_color", "#2E4057"),
            accent_color=self.config.get("reporting.branding.accent_color", "#83C5BE"),
            font_family=self.config.get("reporting.branding.font_family", "Arial, sans-serif"),
            custom_css=self.config.get("reporting.branding.custom_css"),
        )
        
        # Load content configuration
        content = ContentConfig(
            include_executive_summary=self.config.get("reporting.content.include_executive_summary", True),
            include_file_overview=self.config.get("reporting.content.include_file_overview", True),
            include_query_inventory=self.config.get("reporting.content.include_query_inventory", True),
            include_code_analysis=self.config.get("reporting.content.include_code_analysis", True),
            include_dependency_analysis=self.config.get("reporting.content.include_dependency_analysis", True),
            include_security_analysis=self.config.get("reporting.content.include_security_analysis", True),
            summary_level=self.config.get("reporting.content.summary_level", "detailed"),
            include_m_code=self.config.get("reporting.content.include_m_code", True),
            include_charts=self.config.get("reporting.content.include_charts", True),
        )
        
        # Load filter configuration
        filters = ReportFilter(
            min_confidence=self.config.get("reporting.filters.min_confidence"),
            exclude_empty_descriptions=self.config.get("reporting.filters.exclude_empty_descriptions", False),
        )
        
        return ReportCustomization(
            filters=filters,
            branding=branding,
            content=content,
            language=self.config.get("reporting.language", "en"),
            timezone=self.config.get("reporting.timezone", "UTC"),
        )
    
    def _deep_copy_report(self, data: ConsolidatedReport) -> ConsolidatedReport:
        """Create a deep copy of the report data."""
        # For now, return the original data
        # In a production system, you'd implement proper deep copying
        return data
    
    def _apply_filters(self, data: ConsolidatedReport, filters: ReportFilter) -> ConsolidatedReport:
        """Apply filters to the report data."""
        # Filter queries
        if any([
            filters.query_types,
            filters.query_names,
            filters.query_name_patterns,
            filters.min_code_length,
            filters.max_code_length,
            filters.exclude_empty_descriptions,
            filters.last_refresh_after,
            filters.last_refresh_before,
        ]):
            data.queries = self._filter_queries(data.queries, filters)
        
        # Filter security findings
        if data.security and any([
            filters.security_severities,
            filters.security_categories,
            filters.min_confidence,
        ]):
            data.security.findings = self._filter_security_findings(data.security.findings, filters)
        
        # Filter dependencies
        if data.dependencies and any([
            filters.include_circular_deps_only,
            filters.min_dependency_strength,
        ]):
            data.dependencies = self._filter_dependencies(data.dependencies, filters)
        
        return data
    
    def _filter_queries(self, queries: List[PowerQueryConnection], filters: ReportFilter) -> List[PowerQueryConnection]:
        """Filter queries based on criteria."""
        filtered_queries = []
        
        for query in queries:
            # Filter by query type
            if filters.query_types and query.connection_type not in filters.query_types:
                continue
            
            # Filter by query name
            if filters.query_names and query.name not in filters.query_names:
                continue
            
            # Filter by name patterns
            if filters.query_name_patterns:
                import re
                if not any(re.search(pattern, query.name, re.IGNORECASE) for pattern in filters.query_name_patterns):
                    continue
            
            # Filter by code length
            code_length = len(query.m_code_raw)
            if filters.min_code_length and code_length < filters.min_code_length:
                continue
            if filters.max_code_length and code_length > filters.max_code_length:
                continue
            
            # Filter by description
            if filters.exclude_empty_descriptions and not query.description:
                continue
            
            # Filter by last refresh date
            if filters.last_refresh_after or filters.last_refresh_before:
                if not query.last_refresh:
                    continue
                
                from datetime import datetime
                refresh_date = query.last_refresh
                
                if filters.last_refresh_after:
                    after_date = datetime.fromisoformat(filters.last_refresh_after)
                    if refresh_date < after_date:
                        continue
                
                if filters.last_refresh_before:
                    before_date = datetime.fromisoformat(filters.last_refresh_before)
                    if refresh_date > before_date:
                        continue
            
            filtered_queries.append(query)
        
        return filtered_queries
    
    def _filter_security_findings(self, findings: List[SecurityFinding], filters: ReportFilter) -> List[SecurityFinding]:
        """Filter security findings based on criteria."""
        filtered_findings = []
        
        for finding in findings:
            # Filter by severity
            if filters.security_severities and finding.severity not in filters.security_severities:
                continue
            
            # Filter by category
            if filters.security_categories and finding.category not in filters.security_categories:
                continue
            
            # Filter by confidence
            if filters.min_confidence and finding.confidence < filters.min_confidence:
                continue
            
            filtered_findings.append(finding)
        
        return filtered_findings
    
    def _filter_dependencies(self, dependencies, filters: ReportFilter):
        """Filter dependencies based on criteria."""
        # Filter circular dependencies only
        if filters.include_circular_deps_only and dependencies.cycles:
            # Get nodes involved in cycles
            cycle_nodes = set()
            for cycle in dependencies.cycles:
                cycle_nodes.update(cycle)
            
            # Filter edges to only include those involving cycle nodes
            dependencies.edges = [
                edge for edge in dependencies.edges
                if edge.source_query in cycle_nodes or edge.target_query in cycle_nodes
            ]
            
            # Update nodes list
            dependencies.nodes = list(cycle_nodes)
        
        # Filter by dependency strength
        if filters.min_dependency_strength:
            dependencies.edges = [
                edge for edge in dependencies.edges
                if edge.strength >= filters.min_dependency_strength
            ]
        
        return dependencies
    
    def _apply_content_config(self, data: ConsolidatedReport, content: ContentConfig) -> ConsolidatedReport:
        """Apply content configuration to limit data based on settings."""
        # Limit queries in summary
        if len(data.queries) > content.max_queries_in_summary:
            # Sort by importance (code length, last refresh, etc.)
            sorted_queries = sorted(
                data.queries,
                key=lambda q: (len(q.m_code_raw), q.last_refresh or datetime.min),
                reverse=True
            )
            data.queries = sorted_queries[:content.max_queries_in_summary]
        
        # Limit security findings
        if data.security and len(data.security.findings) > content.max_findings_in_summary:
            # Sort by severity and confidence
            severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
            sorted_findings = sorted(
                data.security.findings,
                key=lambda f: (severity_order.get(f.severity, 0), f.confidence),
                reverse=True
            )
            data.security.findings = sorted_findings[:content.max_findings_in_summary]
        
        # Limit dependencies
        if data.dependencies and len(data.dependencies.edges) > content.max_dependencies_in_summary:
            # Sort by strength
            sorted_edges = sorted(
                data.dependencies.edges,
                key=lambda e: e.strength,
                reverse=True
            )
            data.dependencies.edges = sorted_edges[:content.max_dependencies_in_summary]
        
        return data


# Predefined filter presets
class FilterPresets:
    """Predefined filter configurations for common use cases."""
    
    @staticmethod
    def high_risk_only() -> ReportFilter:
        """Filter to show only high-risk items."""
        return ReportFilter(
            security_severities={'high', 'critical'},
            min_confidence=0.8,
            include_circular_deps_only=True,
        )
    
    @staticmethod
    def large_queries_only() -> ReportFilter:
        """Filter to show only large/complex queries."""
        return ReportFilter(
            min_code_length=500,
            exclude_empty_descriptions=True,
        )
    
    @staticmethod
    def recent_activity() -> ReportFilter:
        """Filter to show only recently refreshed queries."""
        from datetime import datetime, timedelta
        thirty_days_ago = (datetime.now() - timedelta(days=30)).isoformat()
        
        return ReportFilter(
            last_refresh_after=thirty_days_ago,
        )
    
    @staticmethod
    def executive_summary() -> ReportFilter:
        """Filter for executive summary reports."""
        return ReportFilter(
            security_severities={'high', 'critical'},
            min_confidence=0.9,
            include_circular_deps_only=True,
            exclude_empty_descriptions=True,
        )


# Predefined branding themes
class BrandingThemes:
    """Predefined branding themes for different use cases."""
    
    @staticmethod
    def corporate_blue() -> BrandingConfig:
        """Corporate blue theme."""
        return BrandingConfig(
            primary_color="#1f4e79",
            secondary_color="#2e5984",
            accent_color="#5b9bd5",
            font_family="Calibri, Arial, sans-serif",
        )
    
    @staticmethod
    def modern_green() -> BrandingConfig:
        """Modern green theme."""
        return BrandingConfig(
            primary_color="#2e7d32",
            secondary_color="#1b5e20",
            accent_color="#4caf50",
            font_family="Roboto, Arial, sans-serif",
        )
    
    @staticmethod
    def professional_gray() -> BrandingConfig:
        """Professional gray theme."""
        return BrandingConfig(
            primary_color="#424242",
            secondary_color="#212121",
            accent_color="#757575",
            font_family="'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
        )