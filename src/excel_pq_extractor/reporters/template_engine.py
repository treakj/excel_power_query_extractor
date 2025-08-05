"""
Template engine for Excel Power Query Extractor reports.

This module provides a flexible template system using Jinja2 for generating
reports in various formats with customizable layouts, styling, and content.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog
from jinja2 import Environment, FileSystemLoader, Template, select_autoescape

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class TemplateEngine:
    """
    Jinja2-based template engine for report generation.
    
    Provides flexible template rendering with support for multiple languages,
    custom filters, and dynamic content generation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize template engine.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self.env: Optional[Environment] = None
        
        # Template configuration
        self.template_dir = Path(config_manager.get("reporting.template_dir", "templates/reports"))
        self.default_language = config_manager.get("reporting.default_language", "en")
        self.auto_reload = config_manager.get("reporting.template_auto_reload", True)
        self.cache_size = config_manager.get("reporting.template_cache_size", 50)
        
        # Supported languages
        self.supported_languages = config_manager.get(
            "reporting.supported_languages", ["en", "pt-br"]
        )
    
    async def initialize(self) -> None:
        """Initialize the template engine."""
        if self._initialized:
            return
        
        logger.info("Initializing template engine")
        
        try:
            # Ensure template directory exists
            self.template_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize Jinja2 environment
            self.env = Environment(
                loader=FileSystemLoader(str(self.template_dir)),
                autoescape=select_autoescape(['html', 'xml']),
                auto_reload=self.auto_reload,
                cache_size=self.cache_size,
                trim_blocks=True,
                lstrip_blocks=True
            )
            
            # Add custom filters
            self._register_custom_filters()
            
            # Add custom globals
            self._register_custom_globals()
            
            # Create default templates if they don't exist
            await self._create_default_templates()
            
            self._initialized = True
            logger.info("Template engine initialized successfully")
            
        except Exception as e:
            logger.error("Template engine initialization failed", error=str(e))
            raise ReportGenerationError(f"Template engine initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up template engine resources."""
        logger.info("Cleaning up template engine")
        self._initialized = False
        self.env = None
    
    async def render_template(
        self,
        template_name: str,
        data: ConsolidatedReport,
        language: Optional[str] = None,
        custom_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Render a template with the provided data.
        
        Args:
            template_name: Name of the template file
            data: Consolidated report data
            language: Language code for localization
            custom_context: Additional context variables
            
        Returns:
            Rendered template content
            
        Raises:
            ReportGenerationError: If template rendering fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Rendering template", template=template_name, language=language)
        
        try:
            # Determine language
            lang = language or self.default_language
            if lang not in self.supported_languages:
                logger.warning("Unsupported language, using default", 
                             requested=lang, default=self.default_language)
                lang = self.default_language
            
            # Load template
            template_path = self._get_template_path(template_name, lang)
            template = self.env.get_template(str(template_path))
            
            # Prepare context
            context = self._prepare_context(data, lang, custom_context)
            
            # Render template
            rendered_content = template.render(**context)
            
            logger.debug("Template rendered successfully", template=template_name)
            return rendered_content
            
        except Exception as e:
            logger.error("Template rendering failed", template=template_name, error=str(e))
            raise ReportGenerationError(f"Template rendering failed: {e}")
    
    def _register_custom_filters(self) -> None:
        """Register custom Jinja2 filters."""
        if not self.env:
            return
        
        # Format file size
        def format_file_size(size_bytes: int) -> str:
            """Format file size in human-readable format."""
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size_bytes < 1024.0:
                    return f"{size_bytes:.1f} {unit}"
                size_bytes /= 1024.0
            return f"{size_bytes:.1f} TB"
        
        # Format percentage
        def format_percentage(value: float, total: float) -> str:
            """Format value as percentage of total."""
            if total == 0:
                return "0.0%"
            return f"{(value / total * 100):.1f}%"
        
        # Format risk level
        def format_risk_level(score: float) -> str:
            """Format risk score as level."""
            if score < 3:
                return "Low"
            elif score < 7:
                return "Medium"
            else:
                return "High"
        
        # Format risk emoji
        def format_risk_emoji(score: float) -> str:
            """Format risk score as emoji."""
            if score < 3:
                return "🟢"
            elif score < 7:
                return "🟡"
            else:
                return "🔴"
        
        # Truncate text
        def truncate_text(text: str, length: int = 50, suffix: str = "...") -> str:
            """Truncate text to specified length."""
            if len(text) <= length:
                return text
            return text[:length - len(suffix)] + suffix
        
        # Format datetime
        def format_datetime(dt, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
            """Format datetime object."""
            if dt is None:
                return "N/A"
            return dt.strftime(format_str)
        
        # JSON pretty print
        def json_pretty(obj: Any, indent: int = 2) -> str:
            """Format object as pretty JSON."""
            return json.dumps(obj, indent=indent, default=str, ensure_ascii=False)
        
        # Register filters
        self.env.filters['file_size'] = format_file_size
        self.env.filters['percentage'] = format_percentage
        self.env.filters['risk_level'] = format_risk_level
        self.env.filters['risk_emoji'] = format_risk_emoji
        self.env.filters['truncate'] = truncate_text
        self.env.filters['datetime'] = format_datetime
        self.env.filters['json_pretty'] = json_pretty
    
    def _register_custom_globals(self) -> None:
        """Register custom Jinja2 global variables."""
        if not self.env:
            return
        
        # Utility functions
        def get_severity_color(severity: str) -> str:
            """Get color for security severity."""
            colors = {
                'critical': '#d32f2f',
                'high': '#f57c00',
                'medium': '#fbc02d',
                'low': '#388e3c'
            }
            return colors.get(severity.lower(), '#757575')
        
        def get_query_type_icon(query_type: str) -> str:
            """Get icon for query type."""
            icons = {
                'table': '📊',
                'function': '⚙️',
                'parameter': '🔧',
                'query': '🔍',
                'other': '📄'
            }
            return icons.get(query_type.lower(), '📄')
        
        # Register globals
        self.env.globals['severity_color'] = get_severity_color
        self.env.globals['query_type_icon'] = get_query_type_icon
        self.env.globals['len'] = len
        self.env.globals['enumerate'] = enumerate
        self.env.globals['zip'] = zip
    
    def _prepare_context(
        self,
        data: ConsolidatedReport,
        language: str,
        custom_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Prepare template context with data and localization."""
        # Base context
        context = {
            'report': data,
            'language': language,
            'translations': self._get_translations(language),
            'config': {
                'include_charts': self.config.get("reporting.html.include_charts", True),
                'include_code_blocks': self.config.get("reporting.html.include_code_blocks", True),
                'max_code_length': self.config.get("reporting.html.max_code_length", 1000),
                'company_name': self.config.get("reporting.company_name", ""),
                'company_logo': self.config.get("reporting.company_logo", ""),
            }
        }
        
        # Add computed values
        context.update({
            'total_queries': len(data.queries),
            'risk_score': data.get_security_risk_score(),
            'has_circular_deps': data.has_circular_dependencies(),
            'security_findings_count': len(data.security.findings) if data.security else 0,
            'dependencies_count': len(data.dependencies.edges) if data.dependencies else 0,
        })
        
        # Add query statistics
        if data.queries:
            query_types = {}
            code_lengths = []
            
            for query in data.queries:
                query_type = query.connection_type
                query_types[query_type] = query_types.get(query_type, 0) + 1
                code_lengths.append(len(query.m_code_raw))
            
            context.update({
                'query_types': query_types,
                'avg_code_length': sum(code_lengths) / len(code_lengths) if code_lengths else 0,
                'max_code_length': max(code_lengths) if code_lengths else 0,
                'min_code_length': min(code_lengths) if code_lengths else 0,
            })
        
        # Add function statistics
        if data.parsed_code:
            all_functions = []
            all_data_sources = []
            
            for ast in data.parsed_code:
                all_functions.extend(ast.functions_used)
                all_data_sources.extend(ast.data_sources)
            
            function_counts = {}
            for func in all_functions:
                function_counts[func] = function_counts.get(func, 0) + 1
            
            context.update({
                'unique_functions': len(set(all_functions)),
                'unique_data_sources': len(set(all_data_sources)),
                'most_used_functions': sorted(function_counts.items(), key=lambda x: x[1], reverse=True)[:10],
            })
        
        # Add custom context
        if custom_context:
            context.update(custom_context)
        
        return context
    
    def _get_translations(self, language: str) -> Dict[str, str]:
        """Get translations for the specified language."""
        translations = {
            'en': {
                'title': 'Excel Power Query Analysis Report',
                'executive_summary': 'Executive Summary',
                'file_information': 'File Information',
                'query_inventory': 'Power Query Inventory',
                'security_analysis': 'Security Analysis',
                'dependency_analysis': 'Dependency Analysis',
                'performance_analysis': 'Performance Analysis',
                'detailed_analysis': 'Detailed Analysis',
                'file_path': 'File Path',
                'file_size': 'File Size',
                'generated': 'Generated',
                'total_queries': 'Total Queries',
                'security_risk': 'Security Risk Score',
                'worksheets': 'Worksheets',
                'has_macros': 'Has Macros',
                'external_connections': 'External Connections',
                'circular_dependencies': 'Circular Dependencies',
                'security_findings': 'Security Findings',
                'dependencies': 'Dependencies',
                'query_name': 'Query Name',
                'query_type': 'Query Type',
                'description': 'Description',
                'last_refresh': 'Last Refresh',
                'code_length': 'M Code Length',
                'severity': 'Severity',
                'category': 'Category',
                'location': 'Location',
                'recommendation': 'Recommendation',
                'source_query': 'Source Query',
                'target_query': 'Target Query',
                'dependency_type': 'Dependency Type',
                'strength': 'Strength',
                'functions_used': 'Functions Used',
                'data_sources': 'Data Sources',
                'variables': 'Variables',
                'parameters': 'Parameters',
                'yes': 'Yes',
                'no': 'No',
                'high': 'High',
                'medium': 'Medium',
                'low': 'Low',
                'critical': 'Critical',
            },
            'pt-br': {
                'title': 'Relatório de Análise do Power Query do Excel',
                'executive_summary': 'Resumo Executivo',
                'file_information': 'Informações do Arquivo',
                'query_inventory': 'Inventário de Consultas Power Query',
                'security_analysis': 'Análise de Segurança',
                'dependency_analysis': 'Análise de Dependências',
                'performance_analysis': 'Análise de Performance',
                'detailed_analysis': 'Análise Detalhada',
                'file_path': 'Caminho do Arquivo',
                'file_size': 'Tamanho do Arquivo',
                'generated': 'Gerado em',
                'total_queries': 'Total de Consultas',
                'security_risk': 'Pontuação de Risco de Segurança',
                'worksheets': 'Planilhas',
                'has_macros': 'Possui Macros',
                'external_connections': 'Conexões Externas',
                'circular_dependencies': 'Dependências Circulares',
                'security_findings': 'Descobertas de Segurança',
                'dependencies': 'Dependências',
                'query_name': 'Nome da Consulta',
                'query_type': 'Tipo de Consulta',
                'description': 'Descrição',
                'last_refresh': 'Última Atualização',
                'code_length': 'Tamanho do Código M',
                'severity': 'Severidade',
                'category': 'Categoria',
                'location': 'Localização',
                'recommendation': 'Recomendação',
                'source_query': 'Consulta de Origem',
                'target_query': 'Consulta de Destino',
                'dependency_type': 'Tipo de Dependência',
                'strength': 'Força',
                'functions_used': 'Funções Utilizadas',
                'data_sources': 'Fontes de Dados',
                'variables': 'Variáveis',
                'parameters': 'Parâmetros',
                'yes': 'Sim',
                'no': 'Não',
                'high': 'Alto',
                'medium': 'Médio',
                'low': 'Baixo',
                'critical': 'Crítico',
            }
        }
        
        return translations.get(language, translations['en'])
    
    def _get_template_path(self, template_name: str, language: str) -> Path:
        """Get the path to a template file, considering language."""
        # Try language-specific template first
        lang_template = self.template_dir / language / template_name
        if lang_template.exists():
            return Path(language) / template_name
        
        # Fall back to default template
        default_template = self.template_dir / template_name
        if default_template.exists():
            return Path(template_name)
        
        # If neither exists, return the language-specific path for error handling
        return Path(language) / template_name
    
    async def _create_default_templates(self) -> None:
        """Create default templates if they don't exist."""
        templates = {
            'html_report.html': self._get_default_html_template(),
            'email_summary.html': self._get_default_email_template(),
            'text_summary.txt': self._get_default_text_template(),
        }
        
        for template_name, content in templates.items():
            template_path = self.template_dir / template_name
            if not template_path.exists():
                logger.debug("Creating default template", template=template_name)
                template_path.parent.mkdir(parents=True, exist_ok=True)
                template_path.write_text(content, encoding='utf-8')
        
        # Create language-specific directories
        for lang in self.supported_languages:
            lang_dir = self.template_dir / lang
            lang_dir.mkdir(exist_ok=True)
    
    def _get_default_html_template(self) -> str:
        """Get default HTML template content."""
        return '''<!DOCTYPE html>
<html lang="{{ language }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ translations.title }}</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 3px solid #4A90A4;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #2E4057;
            margin: 0;
            font-size: 2.5em;
        }
        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        .card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #4A90A4;
        }
        .card h3 {
            margin: 0 0 10px 0;
            color: #2E4057;
        }
        .card .value {
            font-size: 2em;
            font-weight: bold;
            color: #4A90A4;
        }
        .risk-high { border-left-color: #d32f2f; }
        .risk-medium { border-left-color: #f57c00; }
        .risk-low { border-left-color: #388e3c; }
        .section {
            margin: 40px 0;
        }
        .section h2 {
            color: #2E4057;
            border-bottom: 2px solid #4A90A4;
            padding-bottom: 10px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #4A90A4;
            color: white;
            font-weight: bold;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .severity-critical { background-color: #ffebee; color: #d32f2f; }
        .severity-high { background-color: #fff3e0; color: #f57c00; }
        .severity-medium { background-color: #fffde7; color: #fbc02d; }
        .severity-low { background-color: #e8f5e8; color: #388e3c; }
        .code-block {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 4px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            overflow-x: auto;
            margin: 10px 0;
        }
        .footer {
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            {% if config.company_logo %}
            <img src="{{ config.company_logo }}" alt="Company Logo" style="max-height: 60px; margin-bottom: 20px;">
            {% endif %}
            <h1>{{ translations.title }}</h1>
            <p><strong>{{ translations.file_path }}:</strong> {{ report.metadata.file_info.file_path }}</p>
            <p><strong>{{ translations.generated }}:</strong> {{ report.generation_timestamp | datetime }}</p>
        </div>

        <div class="summary-cards">
            <div class="card">
                <h3>{{ translations.total_queries }}</h3>
                <div class="value">{{ total_queries }}</div>
            </div>
            <div class="card risk-{{ risk_score | risk_level | lower }}">
                <h3>{{ translations.security_risk }}</h3>
                <div class="value">{{ risk_score | round(1) }}/10</div>
            </div>
            <div class="card">
                <h3>{{ translations.worksheets }}</h3>
                <div class="value">{{ report.metadata.worksheet_count }}</div>
            </div>
            <div class="card">
                <h3>{{ translations.security_findings }}</h3>
                <div class="value">{{ security_findings_count }}</div>
            </div>
        </div>

        <div class="section">
            <h2>{{ translations.executive_summary }}</h2>
            <p>This report analyzes {{ total_queries }} Power Query connections with a security risk score of {{ risk_score | round(1) }}/10.0 ({{ risk_score | risk_level }}).</p>
            
            {% if has_circular_deps %}
            <div class="alert alert-warning">
                <strong>⚠️ Warning:</strong> Circular dependencies detected that may cause refresh failures.
            </div>
            {% endif %}
        </div>

        {% if report.queries %}
        <div class="section">
            <h2>{{ translations.query_inventory }}</h2>
            <table>
                <thead>
                    <tr>
                        <th>{{ translations.query_name }}</th>
                        <th>{{ translations.query_type }}</th>
                        <th>{{ translations.description }}</th>
                        <th>{{ translations.code_length }}</th>
                        <th>{{ translations.last_refresh }}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for query in report.queries %}
                    <tr>
                        <td>{{ query.name }}</td>
                        <td>{{ query_type_icon(query.connection_type) }} {{ query.connection_type }}</td>
                        <td>{{ query.description | truncate(50) if query.description else 'N/A' }}</td>
                        <td>{{ query.m_code_raw | length }}</td>
                        <td>{{ query.last_refresh | datetime if query.last_refresh else 'N/A' }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}

        {% if report.security and report.security.findings %}
        <div class="section">
            <h2>{{ translations.security_analysis }}</h2>
            <table>
                <thead>
                    <tr>
                        <th>{{ translations.severity }}</th>
                        <th>{{ translations.category }}</th>
                        <th>{{ translations.description }}</th>
                        <th>{{ translations.location }}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for finding in report.security.findings %}
                    <tr>
                        <td class="severity-{{ finding.severity }}">{{ finding.severity.upper() }}</td>
                        <td>{{ finding.category }}</td>
                        <td>{{ finding.description | truncate(80) }}</td>
                        <td>{{ finding.location | truncate(40) }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}

        {% if report.dependencies and report.dependencies.edges %}
        <div class="section">
            <h2>{{ translations.dependency_analysis }}</h2>
            
            {% if report.dependencies.cycles %}
            <div class="alert alert-danger">
                <strong>🔄 Circular Dependencies:</strong>
                <ul>
                    {% for cycle in report.dependencies.cycles %}
                    <li>{{ cycle | join(' → ') }} → {{ cycle[0] }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            <table>
                <thead>
                    <tr>
                        <th>{{ translations.source_query }}</th>
                        <th>{{ translations.target_query }}</th>
                        <th>{{ translations.dependency_type }}</th>
                        <th>{{ translations.strength }}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for edge in report.dependencies.edges %}
                    <tr>
                        <td>{{ edge.source_query | truncate(30) }}</td>
                        <td>{{ edge.target_query | truncate(30) }}</td>
                        <td>{{ edge.dependency_type }}</td>
                        <td>{{ edge.strength | round(2) }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}

        <div class="footer">
            <p>Report generated by Excel Power Query Extractor</p>
            {% if config.company_name %}
            <p>{{ config.company_name }}</p>
            {% endif %}
        </div>
    </div>
</body>
</html>'''
    
    def _get_default_email_template(self) -> str:
        """Get default email template content."""
        return '''<div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
    <h2 style="color: #2E4057;">{{ translations.title }}</h2>
    
    <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
        <h3>{{ translations.executive_summary }}</h3>
        <ul>
            <li><strong>{{ translations.file_path }}:</strong> {{ report.metadata.file_info.file_path }}</li>
            <li><strong>{{ translations.total_queries }}:</strong> {{ total_queries }}</li>
            <li><strong>{{ translations.security_risk }}:</strong> {{ risk_score | round(1) }}/10.0 ({{ risk_score | risk_level }})</li>
            <li><strong>{{ translations.security_findings }}:</strong> {{ security_findings_count }}</li>
        </ul>
    </div>
    
    {% if has_circular_deps %}
    <div style="background: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 4px; margin: 20px 0;">
        <strong>⚠️ Warning:</strong> Circular dependencies detected that may cause refresh failures.
    </div>
    {% endif %}
    
    {% if report.security and report.security.findings %}
    <div style="margin: 20px 0;">
        <h3>{{ translations.security_findings }}</h3>
        {% for finding in report.security.findings[:5] %}
        <div style="border-left: 4px solid {{ severity_color(finding.severity) }}; padding: 10px; margin: 10px 0; background: #f8f9fa;">
            <strong>{{ finding.severity.upper() }}</strong> - {{ finding.category }}<br>
            {{ finding.description | truncate(100) }}
        </div>
        {% endfor %}
        {% if report.security.findings | length > 5 %}
        <p><em>... and {{ report.security.findings | length - 5 }} more findings</em></p>
        {% endif %}
    </div>
    {% endif %}
    
    <p style="color: #666; font-size: 0.9em; margin-top: 30px;">
        Report generated on {{ report.generation_timestamp | datetime }}
    </p>
</div>'''
    
    def _get_default_text_template(self) -> str:
        """Get default text template content."""
        return '''{{ translations.title }}
{{ "=" * (translations.title | length) }}

{{ translations.file_information }}:
- {{ translations.file_path }}: {{ report.metadata.file_info.file_path }}
- {{ translations.file_size }}: {{ report.metadata.file_info.file_size | file_size }}
- {{ translations.generated }}: {{ report.generation_timestamp | datetime }}

{{ translations.executive_summary }}:
- {{ translations.total_queries }}: {{ total_queries }}
- {{ translations.security_risk }}: {{ risk_score | round(1) }}/10.0 ({{ risk_score | risk_level }})
- {{ translations.worksheets }}: {{ report.metadata.worksheet_count }}
- {{ translations.security_findings }}: {{ security_findings_count }}

{% if has_circular_deps %}
⚠️  WARNING: Circular dependencies detected that may cause refresh failures.
{% endif %}

{% if report.queries %}
{{ translations.query_inventory }}:
{% for query in report.queries %}
- {{ query.name }} ({{ query.connection_type }}) - {{ query.m_code_raw | length }} characters
{% endfor %}
{% endif %}

{% if report.security and report.security.findings %}
{{ translations.security_findings }}:
{% for finding in report.security.findings %}
- {{ finding.severity.upper() }}: {{ finding.category }} - {{ finding.description | truncate(80) }}
{% endfor %}
{% endif %}

{% if report.dependencies and report.dependencies.edges %}
{{ translations.dependencies }}:
{% for edge in report.dependencies.edges %}
- {{ edge.source_query }} -> {{ edge.target_query }} ({{ edge.dependency_type }})
{% endfor %}
{% endif %}

---
Report generated by Excel Power Query Extractor on {{ report.generation_timestamp | datetime }}'''