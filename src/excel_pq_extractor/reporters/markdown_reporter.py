"""
Markdown report generator for Excel Power Query Extractor.

This module provides Markdown format report generation with structured
documentation suitable for version control, wikis, and technical documentation.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class MarkdownReporter:
    """
    Markdown format report generator.
    
    Generates structured Markdown reports with comprehensive documentation,
    suitable for version control, wikis, and technical documentation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize Markdown reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Markdown configuration
        self.include_toc = config_manager.get("reporting.markdown.include_toc", True)
        self.include_code_blocks = config_manager.get("reporting.markdown.include_code_blocks", True)
        self.include_mermaid_diagrams = config_manager.get("reporting.markdown.include_mermaid_diagrams", True)
        self.max_code_length = config_manager.get("reporting.markdown.max_code_length", 1000)
        self.github_flavored = config_manager.get("reporting.markdown.github_flavored", True)
    
    async def initialize(self) -> None:
        """Initialize the Markdown reporter."""
        if self._initialized:
            return
        
        logger.info("Initializing Markdown reporter")
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up Markdown reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate Markdown format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating Markdown report", output_path=str(output_path))
        
        try:
            content = self._generate_markdown_content(data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.debug("Markdown report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("Markdown report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"Markdown report generation failed: {e}")
    
    def _generate_markdown_content(self, data: ConsolidatedReport) -> str:
        """Generate complete Markdown content."""
        sections = []
        
        # Title and metadata
        sections.append(self._generate_title_section(data))
        
        # Table of contents
        if self.include_toc:
            sections.append(self._generate_toc())
        
        # Executive summary
        sections.append(self._generate_executive_summary(data))
        
        # File analysis overview
        sections.append(self._generate_file_overview(data))
        
        # Power Query inventory
        sections.append(self._generate_query_inventory(data))
        
        # M Code analysis
        if data.parsed_code:
            sections.append(self._generate_mcode_analysis(data))
        
        # Dependency analysis
        if data.dependencies:
            sections.append(self._generate_dependency_analysis(data))
        
        # Security analysis
        if data.security and data.security.findings:
            sections.append(self._generate_security_analysis(data))
        
        # Performance analysis
        sections.append(self._generate_performance_analysis(data))
        
        # Quality assessment
        sections.append(self._generate_quality_assessment(data))
        
        # Detailed query documentation
        if self.include_code_blocks:
            sections.append(self._generate_detailed_queries(data))
        
        # Appendices
        sections.append(self._generate_appendices(data))
        
        return '\n\n'.join(sections)
    
    def _generate_title_section(self, data: ConsolidatedReport) -> str:
        """Generate title and metadata section."""
        content = []
        
        content.append("# Excel Power Query Analysis Report")
        content.append("")
        
        # Metadata table
        content.append("## File Information")
        content.append("")
        content.append("| Property | Value |")
        content.append("|----------|-------|")
        content.append(f"| **File Path** | `{data.metadata.file_info.file_path}` |")
        content.append(f"| **File Size** | {data.metadata.file_info.file_size / (1024*1024):.2f} MB |")
        content.append(f"| **File Type** | {data.metadata.file_info.file_type} |")
        content.append(f"| **Generated** | {data.generation_timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')} |")
        content.append(f"| **Total Queries** | {len(data.queries)} |")
        content.append(f"| **Security Risk Score** | {data.get_security_risk_score():.1f}/10.0 |")
        content.append("")
        
        # Status badges (GitHub flavored)
        if self.github_flavored:
            risk_score = data.get_security_risk_score()
            risk_color = "red" if risk_score >= 7 else "yellow" if risk_score >= 3 else "green"
            risk_level = "High" if risk_score >= 7 else "Medium" if risk_score >= 3 else "Low"
            
            content.append("## Status")
            content.append("")
            content.append(f"![Security Risk](https://img.shields.io/badge/Security%20Risk-{risk_level}-{risk_color})")
            content.append(f"![Queries](https://img.shields.io/badge/Queries-{len(data.queries)}-blue)")
            
            if data.dependencies and data.dependencies.cycles:
                content.append(f"![Circular Dependencies](https://img.shields.io/badge/Circular%20Dependencies-{len(data.dependencies.cycles)}-red)")
            else:
                content.append("![Circular Dependencies](https://img.shields.io/badge/Circular%20Dependencies-0-green)")
            
            content.append("")
        
        return '\n'.join(content)
    
    def _generate_toc(self) -> str:
        """Generate table of contents."""
        content = []
        
        content.append("## Table of Contents")
        content.append("")
        content.append("- [Executive Summary](#executive-summary)")
        content.append("- [File Analysis Overview](#file-analysis-overview)")
        content.append("- [Power Query Inventory](#power-query-inventory)")
        content.append("- [M Code Analysis](#m-code-analysis)")
        content.append("- [Dependency Analysis](#dependency-analysis)")
        content.append("- [Security Analysis](#security-analysis)")
        content.append("- [Performance Analysis](#performance-analysis)")
        content.append("- [Quality Assessment](#quality-assessment)")
        content.append("- [Detailed Query Documentation](#detailed-query-documentation)")
        content.append("- [Appendices](#appendices)")
        content.append("")
        
        return '\n'.join(content)
    
    def _generate_executive_summary(self, data: ConsolidatedReport) -> str:
        """Generate executive summary section."""
        content = []
        
        content.append("## Executive Summary")
        content.append("")
        
        # Key metrics
        risk_score = data.get_security_risk_score()
        risk_level = "Low" if risk_score < 3 else "Medium" if risk_score < 7 else "High"
        
        content.append("### Key Findings")
        content.append("")
        content.append(f"- **Total Power Query Connections**: {len(data.queries)}")
        content.append(f"- **Security Risk Level**: {risk_level} ({risk_score:.1f}/10.0)")
        content.append(f"- **Worksheets**: {data.metadata.worksheet_count}")
        content.append(f"- **Contains Macros**: {'Yes' if data.metadata.has_macros else 'No'}")
        content.append(f"- **External Connections**: {'Yes' if data.metadata.has_external_connections else 'No'}")
        
        if data.dependencies:
            content.append(f"- **Dependencies**: {len(data.dependencies.edges)}")
            content.append(f"- **Circular Dependencies**: {len(data.dependencies.cycles)}")
        
        if data.security:
            content.append(f"- **Security Findings**: {len(data.security.findings)}")
        
        content.append("")
        
        # Critical issues
        critical_issues = []
        
        if data.dependencies and data.dependencies.cycles:
            critical_issues.append(f"🔄 **{len(data.dependencies.cycles)} circular dependencies** detected that may cause refresh failures")
        
        if data.security and data.security.findings:
            high_risk = [f for f in data.security.findings if f.severity in ['high', 'critical']]
            if high_risk:
                critical_issues.append(f"🚨 **{len(high_risk)} high-severity security findings** require immediate attention")
        
        if len(data.queries) > 100:
            critical_issues.append(f"📊 **Large number of queries** ({len(data.queries)}) may impact performance")
        
        if critical_issues:
            content.append("### Critical Issues")
            content.append("")
            for issue in critical_issues:
                content.append(f"- {issue}")
            content.append("")
        
        # Recommendations
        content.append("### Recommendations")
        content.append("")
        
        recommendations = []
        
        if data.dependencies and data.dependencies.cycles:
            recommendations.append("1. **Resolve circular dependencies** to improve reliability and performance")
        
        if data.security and data.security.findings:
            recommendations.append("2. **Address security vulnerabilities** starting with high-severity findings")
        
        if len(data.queries) > 50:
            recommendations.append("3. **Consider query consolidation** to reduce complexity and improve maintainability")
        
        recommendations.extend([
            f"{len(recommendations) + 1}. **Implement regular monitoring** with automated security scans",
            f"{len(recommendations) + 2}. **Document data lineage** and query purposes for better governance",
            f"{len(recommendations) + 3}. **Establish refresh schedules** and error handling procedures"
        ])
        
        for rec in recommendations:
            content.append(f"- {rec}")
        
        content.append("")
        
        return '\n'.join(content)
    
    def _generate_file_overview(self, data: ConsolidatedReport) -> str:
        """Generate file analysis overview section."""
        content = []
        
        content.append("## File Analysis Overview")
        content.append("")
        
        # Workbook properties
        content.append("### Workbook Properties")
        content.append("")
        content.append("| Property | Value |")
        content.append("|----------|-------|")
        content.append(f"| File Size | {data.metadata.file_info.file_size / (1024*1024):.2f} MB |")
        content.append(f"| File Type | {data.metadata.file_info.file_type} |")
        content.append(f"| Checksum | `{data.metadata.file_info.checksum}` |")
        content.append(f"| Worksheets | {data.metadata.worksheet_count} |")
        content.append(f"| Has Macros | {'✅ Yes' if data.metadata.has_macros else '❌ No'} |")
        content.append(f"| External Connections | {'✅ Yes' if data.metadata.has_external_connections else '❌ No'} |")
        
        if data.metadata.creation_date:
            content.append(f"| Created | {data.metadata.creation_date} |")
        if data.metadata.last_modified:
            content.append(f"| Last Modified | {data.metadata.last_modified} |")
        if data.metadata.author:
            content.append(f"| Author | {data.metadata.author} |")
        if data.metadata.application:
            content.append(f"| Application | {data.metadata.application} |")
        
        content.append("")
        
        # Worksheets
        if data.metadata.worksheet_names:
            content.append("### Worksheets")
            content.append("")
            for i, worksheet in enumerate(data.metadata.worksheet_names, 1):
                content.append(f"{i}. `{worksheet}`")
            content.append("")
        
        return '\n'.join(content)
    
    def _generate_query_inventory(self, data: ConsolidatedReport) -> str:
        """Generate Power Query inventory section."""
        content = []
        
        content.append("## Power Query Inventory")
        content.append("")
        
        if not data.queries:
            content.append("No Power Query connections found.")
            content.append("")
            return '\n'.join(content)
        
        # Query type distribution
        query_types = {}
        for query in data.queries:
            query_type = query.connection_type
            query_types[query_type] = query_types.get(query_type, 0) + 1
        
        content.append("### Query Distribution by Type")
        content.append("")
        content.append("| Type | Count | Percentage |")
        content.append("|------|-------|------------|")
        
        total_queries = len(data.queries)
        for query_type, count in sorted(query_types.items()):
            percentage = (count / total_queries) * 100
            content.append(f"| {query_type} | {count} | {percentage:.1f}% |")
        
        content.append("")
        
        # Query summary table
        content.append("### Query Summary")
        content.append("")
        content.append("| Name | Type | Description | M Code Length | Last Refresh |")
        content.append("|------|------|-------------|---------------|--------------|")
        
        for query in data.queries:
            name = query.name.replace('|', '\\|')  # Escape pipe characters
            description = (query.description or 'N/A').replace('|', '\\|')[:50]
            if len(query.description or '') > 50:
                description += '...'
            
            last_refresh = query.last_refresh.strftime('%Y-%m-%d') if query.last_refresh else 'N/A'
            
            content.append(f"| `{name}` | {query.connection_type} | {description} | {len(query.m_code_raw)} | {last_refresh} |")
        
        content.append("")
        
        return '\n'.join(content)
    
    def _generate_mcode_analysis(self, data: ConsolidatedReport) -> str:
        """Generate M Code analysis section."""
        content = []
        
        content.append("## M Code Analysis")
        content.append("")
        
        if not data.parsed_code:
            content.append("No M code analysis available.")
            content.append("")
            return '\n'.join(content)
        
        # Aggregate statistics
        total_functions = set()
        total_variables = set()
        total_data_sources = set()
        total_parameters = set()
        
        for ast in data.parsed_code:
            total_functions.update(ast.functions_used)
            total_variables.update(ast.variables)
            total_data_sources.update(ast.data_sources)
            total_parameters.update(ast.parameters)
        
        content.append("### Code Statistics")
        content.append("")
        content.append("| Metric | Count |")
        content.append("|--------|-------|")
        content.append(f"| Unique Functions | {len(total_functions)} |")
        content.append(f"| Unique Variables | {len(total_variables)} |")
        content.append(f"| Unique Data Sources | {len(total_data_sources)} |")
        content.append(f"| Unique Parameters | {len(total_parameters)} |")
        content.append("")
        
        # Most used functions
        if total_functions:
            function_usage = {}
            for ast in data.parsed_code:
                for func in ast.functions_used:
                    function_usage[func] = function_usage.get(func, 0) + 1
            
            sorted_functions = sorted(function_usage.items(), key=lambda x: x[1], reverse=True)
            
            content.append("### Most Used Functions")
            content.append("")
            content.append("| Function | Usage Count |")
            content.append("|----------|-------------|")
            
            for func, count in sorted_functions[:10]:
                content.append(f"| `{func}` | {count} |")
            
            content.append("")
        
        # Data sources
        if total_data_sources:
            content.append("### Data Sources")
            content.append("")
            for i, source in enumerate(sorted(total_data_sources), 1):
                content.append(f"{i}. `{source}`")
            content.append("")
        
        return '\n'.join(content)
    
    def _generate_dependency_analysis(self, data: ConsolidatedReport) -> str:
        """Generate dependency analysis section."""
        content = []
        
        content.append("## Dependency Analysis")
        content.append("")
        
        if not data.dependencies:
            content.append("No dependency analysis available.")
            content.append("")
            return '\n'.join(content)
        
        # Summary
        content.append("### Summary")
        content.append("")
        content.append("| Metric | Count |")
        content.append("|--------|-------|")
        content.append(f"| Total Queries | {len(data.dependencies.nodes)} |")
        content.append(f"| Dependencies | {len(data.dependencies.edges)} |")
        content.append(f"| Circular Dependencies | {len(data.dependencies.cycles)} |")
        content.append(f"| Root Queries | {len(data.dependencies.root_queries)} |")
        content.append(f"| Leaf Queries | {len(data.dependencies.leaf_queries)} |")
        content.append("")
        
        # Circular dependencies
        if data.dependencies.cycles:
            content.append("### ⚠️ Circular Dependencies")
            content.append("")
            content.append("> **Warning**: Circular dependencies can cause refresh failures and performance issues.")
            content.append("")
            
            for i, cycle in enumerate(data.dependencies.cycles, 1):
                cycle_path = ' → '.join([f"`{q}`" for q in cycle]) + f" → `{cycle[0]}`"
                content.append(f"{i}. {cycle_path}")
            
            content.append("")
        
        # Mermaid diagram
        if self.include_mermaid_diagrams and len(data.dependencies.nodes) <= 20:
            content.append("### Dependency Graph")
            content.append("")
            content.append("```mermaid")
            content.append("graph TD")
            
            # Add nodes
            for node in data.dependencies.nodes:
                safe_node = node.replace(' ', '_').replace('-', '_')
                content.append(f"    {safe_node}[\"{node}\"]")
            
            # Add edges
            for edge in data.dependencies.edges:
                safe_source = edge.source_query.replace(' ', '_').replace('-', '_')
                safe_target = edge.target_query.replace(' ', '_').replace('-', '_')
                content.append(f"    {safe_source} --> {safe_target}")
            
            content.append("```")
            content.append("")
        
        # Dependencies table
        if data.dependencies.edges:
            content.append("### Dependencies")
            content.append("")
            content.append("| Source Query | Target Query | Type | Strength |")
            content.append("|--------------|--------------|------|----------|")
            
            for edge in data.dependencies.edges:
                source = edge.source_query.replace('|', '\\|')
                target = edge.target_query.replace('|', '\\|')
                content.append(f"| `{source}` | `{target}` | {edge.dependency_type} | {edge.strength:.2f} |")
            
            content.append("")
        
        return '\n'.join(content)
    
    def _generate_security_analysis(self, data: ConsolidatedReport) -> str:
        """Generate security analysis section."""
        content = []
        
        content.append("## Security Analysis")
        content.append("")
        
        if not data.security or not data.security.findings:
            content.append("✅ No security issues found.")
            content.append("")
            return '\n'.join(content)
        
        # Summary
        risk_score = data.security.risk_score
        risk_level = "Low" if risk_score < 3 else "Medium" if risk_score < 7 else "High"
        risk_emoji = "🟢" if risk_score < 3 else "🟡" if risk_score < 7 else "🔴"
        
        content.append("### Security Summary")
        content.append("")
        content.append(f"**Risk Score**: {risk_emoji} {risk_score:.1f}/10.0 ({risk_level})")
        content.append("")
        
        # Findings by severity
        findings_by_severity = {}
        for finding in data.security.findings:
            severity = finding.severity
            findings_by_severity[severity] = findings_by_severity.get(severity, 0) + 1
        
        content.append("| Severity | Count |")
        content.append("|----------|-------|")
        
        severity_emojis = {
            'critical': '🚨',
            'high': '🔴',
            'medium': '🟡',
            'low': '🟢'
        }
        
        for severity in ['critical', 'high', 'medium', 'low']:
            count = findings_by_severity.get(severity, 0)
            emoji = severity_emojis.get(severity, '⚪')
            content.append(f"| {emoji} {severity.title()} | {count} |")
        
        content.append("")
        
        # Detailed findings
        content.append("### Security Findings")
        content.append("")
        
        # Group findings by severity
        for severity in ['critical', 'high', 'medium', 'low']:
            severity_findings = [f for f in data.security.findings if f.severity == severity]
            if not severity_findings:
                continue
            
            emoji = severity_emojis.get(severity, '⚪')
            content.append(f"#### {emoji} {severity.title()} Severity")
            content.append("")
            
            for finding in severity_findings:
                content.append(f"**{finding.category}** - `{finding.location}`")
                content.append("")
                content.append(f"- **Description**: {finding.description}")
                content.append(f"- **Recommendation**: {finding.recommendation}")
                content.append(f"- **Confidence**: {finding.confidence:.1%}")
                content.append("")
        
        return '\n'.join(content)
    
    def _generate_performance_analysis(self, data: ConsolidatedReport) -> str:
        """Generate performance analysis section."""
        content = []
        
        content.append("## Performance Analysis")
        content.append("")
        
        # Query complexity analysis
        if data.queries:
            content.append("### Query Complexity")
            content.append("")
            
            # Analyze M code length distribution
            code_lengths = [len(q.m_code_raw) for q in data.queries]
            avg_length = sum(code_lengths) / len(code_lengths)
            max_length = max(code_lengths)
            min_length = min(code_lengths)
            
            content.append("| Metric | Value |")
            content.append("|--------|-------|")
            content.append(f"| Average M Code Length | {avg_length:.0f} characters |")
            content.append(f"| Longest Query | {max_length} characters |")
            content.append(f"| Shortest Query | {min_length} characters |")
            content.append("")
            
            # Identify complex queries
            complex_queries = [q for q in data.queries if len(q.m_code_raw) > avg_length * 2]
            if complex_queries:
                content.append("### Complex Queries")
                content.append("")
                content.append("> These queries have significantly more M code than average and may impact performance.")
                content.append("")
                
                for query in complex_queries[:10]:  # Show top 10
                    content.append(f"- `{query.name}` ({len(query.m_code_raw)} characters)")
                
                content.append("")
        
        # Dependency depth analysis
        if data.dependencies and data.dependencies.depth_levels:
            max_depth = max(data.dependencies.depth_levels.values())
            content.append("### Dependency Depth")
            content.append("")
            content.append(f"**Maximum Dependency Depth**: {max_depth}")
            content.append("")
            
            if max_depth > 5:
                content.append("> ⚠️ **Warning**: Deep dependency chains may impact refresh performance.")
                content.append("")
        
        return '\n'.join(content)
    
    def _generate_quality_assessment(self, data: ConsolidatedReport) -> str:
        """Generate quality assessment section."""
        content = []
        
        content.append("## Quality Assessment")
        content.append("")
        
        # Calculate quality metrics
        total_queries = len(data.queries)
        documented_queries = len([q for q in data.queries if q.description])
        recent_refreshes = len([q for q in data.queries if q.last_refresh])
        
        documentation_score = (documented_queries / total_queries * 100) if total_queries > 0 else 0
        refresh_score = (recent_refreshes / total_queries * 100) if total_queries > 0 else 0
        
        content.append("### Quality Metrics")
        content.append("")
        content.append("| Metric | Score | Status |")
        content.append("|--------|-------|--------|")
        content.append(f"| Documentation Coverage | {documentation_score:.1f}% | {'✅ Good' if documentation_score >= 80 else '⚠️ Needs Improvement' if documentation_score >= 50 else '❌ Poor'} |")
        content.append(f"| Refresh Status Coverage | {refresh_score:.1f}% | {'✅ Good' if refresh_score >= 80 else '⚠️ Needs Improvement' if refresh_score >= 50 else '❌ Poor'} |")
        
        # Security quality
        security_score = 100 - (data.get_security_risk_score() * 10)
        content.append(f"| Security Quality | {security_score:.1f}% | {'✅ Good' if security_score >= 80 else '⚠️ Needs Improvement' if security_score >= 50 else '❌ Poor'} |")
        
        # Dependency quality
        if data.dependencies:
            dependency_score = 100 if not data.dependencies.cycles else max(0, 100 - len(data.dependencies.cycles) * 20)
            content.append(f"| Dependency Quality | {dependency_score:.1f}% | {'✅ Good' if dependency_score >= 80 else '⚠️ Needs Improvement' if dependency_score >= 50 else '❌ Poor'} |")
        
        content.append("")
        
        # Improvement suggestions
        content.append("### Improvement Suggestions")
        content.append("")
        
        suggestions = []
        
        if documentation_score < 80:
            suggestions.append("📝 **Add descriptions** to queries without documentation")
        
        if data.dependencies and data.dependencies.cycles:
            suggestions.append("🔄 **Resolve circular dependencies** to improve reliability")
        
        if data.security and len(data.security.findings) > 0:
            suggestions.append("🔒 **Address security findings** to improve security posture")
        
        if len(data.queries) > 50:
            suggestions.append("📊 **Consider query consolidation** to reduce complexity")
        
        suggestions.extend([
            "📋 **Implement naming conventions** for better organization",
            "🔍 **Regular code reviews** to maintain quality",
            "📈 **Monitor refresh performance** and optimize slow queries"
        ])
        
        for suggestion in suggestions:
            content.append(f"- {suggestion}")
        
        content.append("")
        
        return '\n'.join(content)
    
    def _generate_detailed_queries(self, data: ConsolidatedReport) -> str:
        """Generate detailed query documentation."""
        content = []
        
        content.append("## Detailed Query Documentation")
        content.append("")
        
        if not data.queries:
            content.append("No queries to document.")
            content.append("")
            return '\n'.join(content)
        
        for query in data.queries:
            content.append(f"### {query.name}")
            content.append("")
            
            # Query metadata
            content.append("| Property | Value |")
            content.append("|----------|-------|")
            content.append(f"| **Connection ID** | `{query.connection_id}` |")
            content.append(f"| **Type** | {query.connection_type} |")
            content.append(f"| **Description** | {query.description or 'N/A'} |")
            content.append(f"| **Last Refresh** | {query.last_refresh or 'N/A'} |")
            content.append(f"| **Refresh Status** | {query.refresh_status} |")
            content.append(f"| **M Code Length** | {len(query.m_code_raw)} characters |")
            content.append("")
            
            # M Code
            if self.include_code_blocks and query.m_code_raw:
                code_to_show = query.m_code_raw
                if len(code_to_show) > self.max_code_length:
                    code_to_show = code_to_show[:self.max_code_length] + "\n\n// ... (truncated)"
                
                content.append("#### M Code")
                content.append("")
                content.append("```m")
                content.append(code_to_show)
                content.append("```")
                content.append("")
            
            # Analysis details
            parsed_ast = None
            for ast in data.parsed_code:
                if ast.connection_id == query.connection_id:
                    parsed_ast = ast
                    break
            
            if parsed_ast:
                content.append("#### Analysis Details")
                content.append("")
                
                if parsed_ast.functions_used:
                    content.append("**Functions Used:**")
                    for func in sorted(parsed_ast.functions_used):
                        content.append(f"- `{func}`")
                    content.append("")
                
                if parsed_ast.data_sources:
                    content.append("**Data Sources:**")
                    for source in sorted(parsed_ast.data_sources):
                        content.append(f"- `{source}`")
                    content.append("")
                
                if parsed_ast.variables:
                    content.append("**Variables:**")
                    for var in sorted(parsed_ast.variables):
                        content.append(f"- `{var}`")
                    content.append("")
                
                if parsed_ast.parameters:
                    content.append("**Parameters:**")
                    for param in sorted(parsed_ast.parameters):
                        content.append(f"- `{param}`")
                    content.append("")
            
            content.append("---")
            content.append("")
        
        return '\n'.join(content)
    
    def _generate_appendices(self, data: ConsolidatedReport) -> str:
        """Generate appendices section."""
        content = []
        
        content.append("## Appendices")
        content.append("")
        
        # Appendix A: Processing Statistics
        if data.statistics:
            content.append("### Appendix A: Processing Statistics")
            content.append("")
            content.append("| Metric | Value |")
            content.append("|--------|-------|")
            
            for key, value in data.statistics.items():
                formatted_key = key.replace('_', ' ').title()
                if isinstance(value, float):
                    formatted_value = f"{value:.2f}"
                else:
                    formatted_value = str(value)
                content.append(f"| {formatted_key} | {formatted_value} |")
            
            content.append("")
        
        # Appendix B: Configuration
        if data.processing_options:
            content.append("### Appendix B: Processing Configuration")
            content.append("")
            content.append("| Setting | Value |")
            content.append("|---------|-------|")
            content.append(f"| Security Scan | {'✅ Enabled' if data.processing_options.include_security_scan else '❌ Disabled'} |")
            content.append(f"| Dependency Analysis | {'✅ Enabled' if data.processing_options.include_dependency_analysis else '❌ Disabled'} |")
            content.append(f"| Performance Analysis | {'✅ Enabled' if data.processing_options.include_performance_analysis else '❌ Disabled'} |")
            content.append(f"| Output Formats | {', '.join(data.processing_options.output_formats)} |")
            content.append(f"| Max File Size | {data.processing_options.max_file_size_mb} MB |")
            content.append(f"| Timeout | {data.processing_options.timeout_seconds} seconds |")
            content.append("")
        
        # Appendix C: Glossary
        content.append("### Appendix C: Glossary")
        content.append("")
        content.append("| Term | Definition |")
        content.append("|------|------------|")
        content.append("| **M Language** | The formula language used in Power Query for data transformation |")
        content.append("| **Power Query** | Microsoft's data connectivity and preparation technology |")
        content.append("| **Circular Dependency** | When queries reference each other in a loop, causing refresh failures |")
        content.append("| **Data Source** | The origin of data being queried (database, file, web service, etc.) |")
        content.append("| **Query Folding** | Optimization where transformations are pushed to the data source |")
        content.append("| **Refresh** | The process of updating query results with current data |")
        content.append("| **Connection** | A configured link to a data source with authentication and parameters |")
        content.append("| **AST** | Abstract Syntax Tree - a structured representation of parsed code |")
        content.append("")
        
        # Footer
        content.append("---")
        content.append("")
        content.append("*Report generated by Excel Power Query Extractor*")
        content.append("")
        content.append(f"*Generated on: {data.generation_timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}*")
        content.append("")
        
        return '\n'.join(content)