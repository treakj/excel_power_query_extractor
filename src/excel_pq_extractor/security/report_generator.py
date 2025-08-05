"""
Security Report Generator for Excel Power Query Extractor.

This module provides comprehensive security report generation capabilities
with support for multiple output formats and customizable templates.
"""

import json
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from jinja2 import Environment, FileSystemLoader, Template
import yaml

from ..core.models import SecurityFinding, SecurityReport
from ..utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ReportConfig:
    """Configuration for security report generation."""
    template_dir: Path
    output_dir: Path
    include_recommendations: bool = True
    include_executive_summary: bool = True
    include_technical_details: bool = True
    include_compliance_mapping: bool = True
    severity_threshold: str = "LOW"
    max_findings_per_category: int = 100


class SecurityReportGenerator:
    """
    Comprehensive security report generator with multiple format support.
    
    Supports generating security reports in various formats including HTML, PDF,
    JSON, CSV, and Markdown with customizable templates and styling.
    """
    
    def __init__(self, config: ReportConfig):
        """Initialize the security report generator."""
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        
        # Initialize Jinja2 environment for templating
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(config.template_dir)),
            autoescape=True
        )
        
        # Register custom filters
        self._register_template_filters()
    
    def _register_template_filters(self) -> None:
        """Register custom Jinja2 filters for report generation."""
        
        def severity_color(severity: str) -> str:
            """Get color code for severity level."""
            colors = {
                "CRITICAL": "#d32f2f",
                "HIGH": "#f57c00", 
                "MEDIUM": "#fbc02d",
                "LOW": "#388e3c"
            }
            return colors.get(severity.upper(), "#666666")
        
        def format_timestamp(timestamp: Union[str, datetime]) -> str:
            """Format timestamp for display."""
            if isinstance(timestamp, str):
                try:
                    timestamp = datetime.fromisoformat(timestamp)
                except ValueError:
                    return timestamp
            return timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        
        def truncate_text(text: str, length: int = 100) -> str:
            """Truncate text to specified length."""
            if len(text) <= length:
                return text
            return text[:length-3] + "..."
        
        def group_by_severity(findings: List[Dict]) -> Dict[str, List[Dict]]:
            """Group findings by severity level."""
            groups = {"CRITICAL": [], "HIGH": [], "MEDIUM": [], "LOW": []}
            for finding in findings:
                severity = finding.get("severity", "LOW").upper()
                if severity in groups:
                    groups[severity].append(finding)
            return groups
        
        def group_by_category(findings: List[Dict]) -> Dict[str, List[Dict]]:
            """Group findings by category."""
            groups = {}
            for finding in findings:
                category = finding.get("category", "Other")
                if category not in groups:
                    groups[category] = []
                groups[category].append(finding)
            return groups
        
        # Register filters
        self.jinja_env.filters['severity_color'] = severity_color
        self.jinja_env.filters['format_timestamp'] = format_timestamp
        self.jinja_env.filters['truncate_text'] = truncate_text
        self.jinja_env.filters['group_by_severity'] = group_by_severity
        self.jinja_env.filters['group_by_category'] = group_by_category
    
    async def generate_report(
        self,
        scan_results: Dict[str, Any],
        output_format: str,
        output_path: Optional[Path] = None,
        template_name: Optional[str] = None
    ) -> Path:
        """
        Generate security report in specified format.
        
        Args:
            scan_results: Security scan results dictionary
            output_format: Output format (html, pdf, json, csv, markdown)
            output_path: Optional output file path
            template_name: Optional custom template name
            
        Returns:
            Path to generated report file
        """
        try:
            # Prepare report data
            report_data = await self._prepare_report_data(scan_results)
            
            # Generate output path if not provided
            if not output_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"security_report_{timestamp}.{output_format}"
                output_path = self.config.output_dir / filename
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Generate report based on format
            if output_format.lower() == 'html':
                await self._generate_html_report(report_data, output_path, template_name)
            elif output_format.lower() == 'pdf':
                await self._generate_pdf_report(report_data, output_path, template_name)
            elif output_format.lower() == 'json':
                await self._generate_json_report(report_data, output_path)
            elif output_format.lower() == 'csv':
                await self._generate_csv_report(report_data, output_path)
            elif output_format.lower() == 'markdown':
                await self._generate_markdown_report(report_data, output_path, template_name)
            else:
                raise ValueError(f"Unsupported output format: {output_format}")
            
            self.logger.info(f"Security report generated: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to generate security report: {e}")
            raise
    
    async def _prepare_report_data(self, scan_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare and enrich scan results for report generation."""
        
        # Extract basic information
        findings = scan_results.get('findings', [])
        metadata = scan_results.get('metadata', {})
        
        # Calculate summary statistics
        summary_stats = self._calculate_summary_stats(findings)
        
        # Group findings by various criteria
        findings_by_severity = self._group_findings_by_severity(findings)
        findings_by_category = self._group_findings_by_category(findings)
        findings_by_file = self._group_findings_by_file(findings)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(findings)
        
        # Create executive summary
        executive_summary = await self._create_executive_summary(
            summary_stats, findings_by_severity
        )
        
        # Compliance mapping
        compliance_mapping = await self._map_compliance_frameworks(findings)
        
        # Prepare final report data
        report_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'generator_version': '1.0.0',
                'scan_metadata': metadata,
                'config': asdict(self.config)
            },
            'executive_summary': executive_summary,
            'summary_stats': summary_stats,
            'findings': {
                'all': findings,
                'by_severity': findings_by_severity,
                'by_category': findings_by_category,
                'by_file': findings_by_file
            },
            'recommendations': recommendations,
            'compliance_mapping': compliance_mapping,
            'charts_data': self._prepare_charts_data(findings)
        }
        
        return report_data
    
    def _calculate_summary_stats(self, findings: List[Dict]) -> Dict[str, Any]:
        """Calculate summary statistics from findings."""
        
        total_findings = len(findings)
        
        # Count by severity
        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for finding in findings:
            severity = finding.get('severity', 'LOW').upper()
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        # Count by category
        category_counts = {}
        for finding in findings:
            category = finding.get('category', 'Other')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(findings)
        
        # Count unique files affected
        unique_files = set()
        for finding in findings:
            file_path = finding.get('location', {}).get('file_path')
            if file_path:
                unique_files.add(file_path)
        
        return {
            'total_findings': total_findings,
            'severity_counts': severity_counts,
            'category_counts': category_counts,
            'risk_score': risk_score,
            'files_affected': len(unique_files),
            'unique_files': list(unique_files)
        }
    
    def _calculate_risk_score(self, findings: List[Dict]) -> float:
        """Calculate overall risk score based on findings."""
        if not findings:
            return 0.0
        
        severity_weights = {
            "CRITICAL": 10.0,
            "HIGH": 7.0,
            "MEDIUM": 4.0,
            "LOW": 1.0
        }
        
        total_weight = 0.0
        for finding in findings:
            severity = finding.get('severity', 'LOW').upper()
            confidence = finding.get('confidence', 0.5)
            weight = severity_weights.get(severity, 1.0) * confidence
            total_weight += weight
        
        # Normalize to 0-10 scale
        max_possible_score = len(findings) * 10.0
        if max_possible_score > 0:
            return min(10.0, (total_weight / max_possible_score) * 10.0)
        
        return 0.0
    
    def _group_findings_by_severity(self, findings: List[Dict]) -> Dict[str, List[Dict]]:
        """Group findings by severity level."""
        groups = {"CRITICAL": [], "HIGH": [], "MEDIUM": [], "LOW": []}
        
        for finding in findings:
            severity = finding.get('severity', 'LOW').upper()
            if severity in groups:
                groups[severity].append(finding)
        
        return groups
    
    def _group_findings_by_category(self, findings: List[Dict]) -> Dict[str, List[Dict]]:
        """Group findings by category."""
        groups = {}
        
        for finding in findings:
            category = finding.get('category', 'Other')
            if category not in groups:
                groups[category] = []
            groups[category].append(finding)
        
        return groups
    
    def _group_findings_by_file(self, findings: List[Dict]) -> Dict[str, List[Dict]]:
        """Group findings by file path."""
        groups = {}
        
        for finding in findings:
            file_path = finding.get('location', {}).get('file_path', 'Unknown')
            if file_path not in groups:
                groups[file_path] = []
            groups[file_path].append(finding)
        
        return groups
    
    async def _generate_recommendations(self, findings: List[Dict]) -> List[Dict[str, Any]]:
        """Generate security recommendations based on findings."""
        recommendations = []
        
        # Group findings by category for targeted recommendations
        category_groups = self._group_findings_by_category(findings)
        
        for category, category_findings in category_groups.items():
            if not category_findings:
                continue
            
            # Generate category-specific recommendations
            category_recommendations = self._get_category_recommendations(
                category, category_findings
            )
            recommendations.extend(category_recommendations)
        
        # Add general recommendations
        general_recommendations = self._get_general_recommendations(findings)
        recommendations.extend(general_recommendations)
        
        # Sort by priority
        recommendations.sort(key=lambda x: x.get('priority', 5))
        
        return recommendations
    
    def _get_category_recommendations(
        self, category: str, findings: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Get recommendations for specific category."""
        recommendations = []
        
        if category == 'credentials':
            recommendations.append({
                'title': 'Implement Secure Credential Management',
                'description': 'Use secure credential storage solutions like Azure Key Vault or AWS Secrets Manager',
                'priority': 1,
                'effort': 'Medium',
                'impact': 'High',
                'category': category,
                'affected_findings': len(findings)
            })
        
        elif category == 'vulnerabilities':
            recommendations.append({
                'title': 'Address Code Vulnerabilities',
                'description': 'Review and remediate identified code vulnerabilities',
                'priority': 2,
                'effort': 'High',
                'impact': 'High',
                'category': category,
                'affected_findings': len(findings)
            })
        
        elif category == 'compliance':
            recommendations.append({
                'title': 'Ensure Regulatory Compliance',
                'description': 'Implement controls to meet regulatory requirements',
                'priority': 3,
                'effort': 'Medium',
                'impact': 'Medium',
                'category': category,
                'affected_findings': len(findings)
            })
        
        return recommendations
    
    def _get_general_recommendations(self, findings: List[Dict]) -> List[Dict[str, Any]]:
        """Get general security recommendations."""
        recommendations = []
        
        if findings:
            recommendations.append({
                'title': 'Implement Regular Security Scanning',
                'description': 'Establish automated security scanning in CI/CD pipeline',
                'priority': 4,
                'effort': 'Low',
                'impact': 'High',
                'category': 'general',
                'affected_findings': len(findings)
            })
        
        return recommendations
    
    async def _create_executive_summary(
        self, summary_stats: Dict, findings_by_severity: Dict
    ) -> Dict[str, Any]:
        """Create executive summary for the report."""
        
        total_findings = summary_stats['total_findings']
        risk_score = summary_stats['risk_score']
        
        # Determine overall risk level
        if risk_score >= 8.0:
            risk_level = "CRITICAL"
            risk_description = "Immediate action required"
        elif risk_score >= 6.0:
            risk_level = "HIGH"
            risk_description = "Prompt attention needed"
        elif risk_score >= 4.0:
            risk_level = "MEDIUM"
            risk_description = "Should be addressed"
        else:
            risk_level = "LOW"
            risk_description = "Monitor and maintain"
        
        # Key findings
        key_findings = []
        if findings_by_severity['CRITICAL']:
            key_findings.append(f"{len(findings_by_severity['CRITICAL'])} critical security issues found")
        if findings_by_severity['HIGH']:
            key_findings.append(f"{len(findings_by_severity['HIGH'])} high-risk vulnerabilities identified")
        
        return {
            'total_findings': total_findings,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'risk_description': risk_description,
            'key_findings': key_findings,
            'files_affected': summary_stats['files_affected'],
            'recommendations_count': len(key_findings)
        }
    
    async def _map_compliance_frameworks(self, findings: List[Dict]) -> Dict[str, Any]:
        """Map findings to compliance frameworks."""
        
        framework_mapping = {
            'GDPR': [],
            'CCPA': [],
            'HIPAA': [],
            'PCI_DSS': [],
            'SOX': []
        }
        
        for finding in findings:
            compliance_tags = finding.get('compliance_frameworks', [])
            for framework in compliance_tags:
                if framework in framework_mapping:
                    framework_mapping[framework].append(finding)
        
        # Calculate compliance scores
        compliance_scores = {}
        for framework, framework_findings in framework_mapping.items():
            if framework_findings:
                # Simple scoring based on finding count and severity
                score = max(0, 100 - len(framework_findings) * 5)
                compliance_scores[framework] = score
            else:
                compliance_scores[framework] = 100
        
        return {
            'framework_findings': framework_mapping,
            'compliance_scores': compliance_scores
        }
    
    def _prepare_charts_data(self, findings: List[Dict]) -> Dict[str, Any]:
        """Prepare data for charts and visualizations."""
        
        # Severity distribution
        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for finding in findings:
            severity = finding.get('severity', 'LOW').upper()
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        # Category distribution
        category_counts = {}
        for finding in findings:
            category = finding.get('category', 'Other')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Timeline data (if timestamps available)
        timeline_data = {}
        for finding in findings:
            timestamp = finding.get('timestamp')
            if timestamp:
                date = timestamp.split('T')[0]  # Extract date part
                timeline_data[date] = timeline_data.get(date, 0) + 1
        
        return {
            'severity_distribution': severity_counts,
            'category_distribution': category_counts,
            'timeline_data': timeline_data
        }
    
    async def _generate_html_report(
        self, report_data: Dict, output_path: Path, template_name: Optional[str] = None
    ) -> None:
        """Generate HTML security report."""
        
        template_name = template_name or 'security_report.html'
        
        try:
            template = self.jinja_env.get_template(template_name)
        except Exception:
            # Use default template if custom template not found
            template = self._get_default_html_template()
        
        html_content = template.render(**report_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    async def _generate_pdf_report(
        self, report_data: Dict, output_path: Path, template_name: Optional[str] = None
    ) -> None:
        """Generate PDF security report."""
        
        # First generate HTML
        html_path = output_path.with_suffix('.html')
        await self._generate_html_report(report_data, html_path, template_name)
        
        try:
            # Convert HTML to PDF using weasyprint or similar
            import weasyprint
            weasyprint.HTML(filename=str(html_path)).write_pdf(str(output_path))
            
            # Clean up temporary HTML file
            html_path.unlink()
            
        except ImportError:
            self.logger.warning("weasyprint not available, generating HTML instead of PDF")
            # Rename HTML file to PDF extension for consistency
            html_path.rename(output_path.with_suffix('.html'))
    
    async def _generate_json_report(self, report_data: Dict, output_path: Path) -> None:
        """Generate JSON security report."""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, default=str)
    
    async def _generate_csv_report(self, report_data: Dict, output_path: Path) -> None:
        """Generate CSV security report."""
        
        findings = report_data['findings']['all']
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                'ID', 'Severity', 'Category', 'Title', 'Description',
                'File Path', 'Line Number', 'Confidence', 'Recommendation'
            ])
            
            # Write findings
            for finding in findings:
                location = finding.get('location', {})
                writer.writerow([
                    finding.get('id', ''),
                    finding.get('severity', ''),
                    finding.get('category', ''),
                    finding.get('title', ''),
                    finding.get('description', ''),
                    location.get('file_path', ''),
                    location.get('line_number', ''),
                    finding.get('confidence', ''),
                    finding.get('recommendation', '')
                ])
    
    async def _generate_markdown_report(
        self, report_data: Dict, output_path: Path, template_name: Optional[str] = None
    ) -> None:
        """Generate Markdown security report."""
        
        template_name = template_name or 'security_report.md'
        
        try:
            template = self.jinja_env.get_template(template_name)
        except Exception:
            # Use default template if custom template not found
            template = self._get_default_markdown_template()
        
        markdown_content = template.render(**report_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
    
    def _get_default_html_template(self) -> Template:
        """Get default HTML template."""
        
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Security Scan Report</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 2px solid #eee; }
        .header h1 { color: #333; margin: 0; font-size: 2.5em; }
        .header .subtitle { color: #666; margin-top: 10px; }
        .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .summary-card { background: #f8f9fa; padding: 20px; border-radius: 6px; text-align: center; border-left: 4px solid #007bff; }
        .summary-card h3 { margin: 0 0 10px 0; color: #333; }
        .summary-card .value { font-size: 2em; font-weight: bold; color: #007bff; }
        .risk-score { font-size: 3em !important; }
        .risk-critical { color: #dc3545 !important; border-left-color: #dc3545 !important; }
        .risk-high { color: #fd7e14 !important; border-left-color: #fd7e14 !important; }
        .risk-medium { color: #ffc107 !important; border-left-color: #ffc107 !important; }
        .risk-low { color: #28a745 !important; border-left-color: #28a745 !important; }
        .section { margin-bottom: 30px; }
        .section h2 { color: #333; border-bottom: 2px solid #eee; padding-bottom: 10px; }
        .findings-table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        .findings-table th, .findings-table td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        .findings-table th { background-color: #f8f9fa; font-weight: 600; }
        .severity-critical { background-color: #f8d7da; color: #721c24; }
        .severity-high { background-color: #ffeaa7; color: #856404; }
        .severity-medium { background-color: #fff3cd; color: #856404; }
        .severity-low { background-color: #d1ecf1; color: #0c5460; }
        .recommendations { background: #e7f3ff; padding: 20px; border-radius: 6px; border-left: 4px solid #007bff; }
        .recommendation-item { margin-bottom: 15px; padding: 15px; background: white; border-radius: 4px; }
        .recommendation-item h4 { margin: 0 0 10px 0; color: #007bff; }
        .footer { text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Security Scan Report</h1>
            <div class="subtitle">Generated on {{ metadata.generated_at | format_timestamp }}</div>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <h3>Total Findings</h3>
                <div class="value">{{ summary_stats.total_findings }}</div>
            </div>
            <div class="summary-card risk-{{ executive_summary.risk_level.lower() }}">
                <h3>Risk Score</h3>
                <div class="value risk-score">{{ "%.1f" | format(summary_stats.risk_score) }}</div>
            </div>
            <div class="summary-card">
                <h3>Files Affected</h3>
                <div class="value">{{ summary_stats.files_affected }}</div>
            </div>
            <div class="summary-card">
                <h3>Critical Issues</h3>
                <div class="value">{{ summary_stats.severity_counts.CRITICAL }}</div>
            </div>
        </div>
        
        {% if executive_summary %}
        <div class="section">
            <h2>Executive Summary</h2>
            <p><strong>Overall Risk Level:</strong> {{ executive_summary.risk_level }} - {{ executive_summary.risk_description }}</p>
            {% if executive_summary.key_findings %}
            <ul>
                {% for finding in executive_summary.key_findings %}
                <li>{{ finding }}</li>
                {% endfor %}
            </ul>
            {% endif %}
        </div>
        {% endif %}
        
        <div class="section">
            <h2>Findings by Severity</h2>
            {% for severity, findings in findings.by_severity.items() %}
            {% if findings %}
            <h3>{{ severity }} ({{ findings|length }})</h3>
            <table class="findings-table">
                <thead>
                    <tr>
                        <th>Title</th>
                        <th>Category</th>
                        <th>File</th>
                        <th>Description</th>
                    </tr>
                </thead>
                <tbody>
                    {% for finding in findings[:10] %}
                    <tr class="severity-{{ finding.severity.lower() }}">
                        <td>{{ finding.title }}</td>
                        <td>{{ finding.category }}</td>
                        <td>{{ finding.location.file_path | truncate_text(30) if finding.location else 'N/A' }}</td>
                        <td>{{ finding.description | truncate_text(100) }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% if findings|length > 10 %}
            <p><em>... and {{ findings|length - 10 }} more {{ severity.lower() }} findings</em></p>
            {% endif %}
            {% endif %}
            {% endfor %}
        </div>
        
        {% if recommendations %}
        <div class="section">
            <h2>Recommendations</h2>
            <div class="recommendations">
                {% for rec in recommendations[:5] %}
                <div class="recommendation-item">
                    <h4>{{ rec.title }}</h4>
                    <p>{{ rec.description }}</p>
                    <small><strong>Priority:</strong> {{ rec.priority }} | <strong>Effort:</strong> {{ rec.effort }} | <strong>Impact:</strong> {{ rec.impact }}</small>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        
        <div class="footer">
            <p>Report generated by Excel Power Query Security Scanner v{{ metadata.generator_version }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        return Template(html_template)
    
    def _get_default_markdown_template(self) -> Template:
        """Get default Markdown template."""
        
        markdown_template = """
# Security Scan Report

**Generated:** {{ metadata.generated_at | format_timestamp }}

## Executive Summary

- **Total Findings:** {{ summary_stats.total_findings }}
- **Risk Score:** {{ "%.1f" | format(summary_stats.risk_score) }}/10.0
- **Risk Level:** {{ executive_summary.risk_level }}
- **Files Affected:** {{ summary_stats.files_affected }}

{{ executive_summary.risk_description }}

{% if executive_summary.key_findings %}
### Key Findings

{% for finding in executive_summary.key_findings %}
- {{ finding }}
{% endfor %}
{% endif %}

## Findings Summary

| Severity | Count |
|----------|-------|
| Critical | {{ summary_stats.severity_counts.CRITICAL }} |
| High     | {{ summary_stats.severity_counts.HIGH }} |
| Medium   | {{ summary_stats.severity_counts.MEDIUM }} |
| Low      | {{ summary_stats.severity_counts.LOW }} |

## Detailed Findings

{% for severity, findings in findings.by_severity.items() %}
{% if findings %}
### {{ severity }} Severity ({{ findings|length }})

{% for finding in findings %}
#### {{ finding.title }}

- **Category:** {{ finding.category }}
- **File:** {{ finding.location.file_path if finding.location else 'N/A' }}
- **Description:** {{ finding.description }}
- **Recommendation:** {{ finding.recommendation }}

{% endfor %}
{% endif %}
{% endfor %}

## Recommendations

{% for rec in recommendations %}
### {{ rec.title }}

{{ rec.description }}

- **Priority:** {{ rec.priority }}
- **Effort:** {{ rec.effort }}
- **Impact:** {{ rec.impact }}

{% endfor %}

---

*Report generated by Excel Power Query Security Scanner v{{ metadata.generator_version }}*
        """
        
        return Template(markdown_template)


class SecurityReportManager:
    """
    Manager class for coordinating security report generation.
    
    Provides high-level interface for generating various types of security reports
    with different configurations and output formats.
    """
    
    def __init__(self, config_manager):
        """Initialize the security report manager."""
        self.config_manager = config_manager
        self.logger = get_logger(self.__class__.__name__)
        
        # Load report configuration
        self.report_config = self._load_report_config()
        
        # Initialize report generator
        self.generator = SecurityReportGenerator(self.report_config)
    
    def _load_report_config(self) -> ReportConfig:
        """Load report configuration from config manager."""
        
        # Get template and output directories
        template_dir = Path("templates/security")
        output_dir = Path("reports/security")
        
        # Create directories if they don't exist
        template_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load configuration from config manager
        config_data = self.config_manager.get_section("security.reporting", {})
        
        return ReportConfig(
            template_dir=template_dir,
            output_dir=output_dir,
            include_recommendations=config_data.get("include_recommendations", True),
            include_executive_summary=config_data.get("include_executive_summary", True),
            include_technical_details=config_data.get("include_technical_details", True),
            include_compliance_mapping=config_data.get("include_compliance_mapping", True),
            severity_threshold=config_data.get("severity_threshold", "LOW"),
            max_findings_per_category=config_data.get("max_findings_per_category", 100)
        )
    
    async def generate_comprehensive_report(
        self,
        scan_results: Dict[str, Any],
        formats: List[str] = None,
        output_dir: Optional[Path] = None
    ) -> Dict[str, Path]:
        """
        Generate comprehensive security reports in multiple formats.
        
        Args:
            scan_results: Security scan results
            formats: List of output formats (html, pdf, json, csv, markdown)
            output_dir: Optional output directory override
            
        Returns:
            Dictionary mapping format names to generated file paths
        """
        if formats is None:
            formats = ['html', 'json']
        
        generated_reports = {}
        
        for format_name in formats:
            try:
                report_path = await self.generator.generate_report(
                    scan_results, format_name, output_dir
                )
                generated_reports[format_name] = report_path
                
            except Exception as e:
                self.logger.error(f"Failed to generate {format_name} report: {e}")
        
        return generated_reports
    
    async def generate_executive_summary(
        self, scan_results: Dict[str, Any], output_path: Optional[Path] = None
    ) -> Path:
        """Generate executive summary report."""
        
        # Create executive-focused scan results
        executive_results = self._prepare_executive_data(scan_results)
        
        return await self.generator.generate_report(
            executive_results, 'html', output_path, 'executive_summary.html'
        )
    
    async def generate_technical_report(
        self, scan_results: Dict[str, Any], output_path: Optional[Path] = None
    ) -> Path:
        """Generate detailed technical report."""
        
        return await self.generator.generate_report(
            scan_results, 'html', output_path, 'technical_report.html'
        )
    
    async def generate_compliance_report(
        self, scan_results: Dict[str, Any], framework: str, output_path: Optional[Path] = None
    ) -> Path:
        """Generate compliance-specific report."""
        
        # Filter results for specific compliance framework
        compliance_results = self._filter_compliance_results(scan_results, framework)
        
        return await self.generator.generate_report(
            compliance_results, 'html', output_path, f'compliance_{framework.lower()}.html'
        )
    
    def _prepare_executive_data(self, scan_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for executive summary report."""
        
        # Filter to high-level summary information
        executive_data = scan_results.copy()
        
        # Keep only critical and high severity findings for executive view
        findings = scan_results.get('findings', [])
        executive_findings = [
            f for f in findings
            if f.get('severity', '').upper() in ['CRITICAL', 'HIGH']
        ]
        
        executive_data['findings'] = executive_findings
        
        return executive_data
    
    def _filter_compliance_results(
        self, scan_results: Dict[str, Any], framework: str
    ) -> Dict[str, Any]:
        """Filter results for specific compliance framework."""
        
        compliance_data = scan_results.copy()
        
        # Filter findings relevant to the specified framework
        findings = scan_results.get('findings', [])
        framework_findings = [
            f for f in findings
            if framework.upper() in f.get('compliance_frameworks', [])
        ]
        
        compliance_data['findings'] = framework_findings
        
        return compliance_data