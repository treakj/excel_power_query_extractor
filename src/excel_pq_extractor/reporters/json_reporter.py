"""
JSON report generator for Excel Power Query Extractor.

This module provides JSON format report generation with structured
data output suitable for API consumption and further processing.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class JSONReporter:
    """
    JSON format report generator.
    
    Generates structured JSON reports with comprehensive data
    suitable for programmatic consumption and API integration.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize JSON reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # JSON configuration
        self.indent = config_manager.get("reporting.json.indent", 2)
        self.ensure_ascii = config_manager.get("reporting.json.ensure_ascii", False)
        self.sort_keys = config_manager.get("reporting.json.sort_keys", True)
        self.include_raw_data = config_manager.get("reporting.json.include_raw_data", True)
        self.include_statistics = config_manager.get("reporting.json.include_statistics", True)
        self.include_metadata = config_manager.get("reporting.json.include_metadata", True)
        self.max_code_length = config_manager.get("reporting.json.max_code_length", None)
    
    async def initialize(self) -> None:
        """Initialize the JSON reporter."""
        if self._initialized:
            return
        
        logger.info("Initializing JSON reporter")
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up JSON reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate JSON format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating JSON report", output_path=str(output_path))
        
        try:
            report_dict = self._serialize_report_data(data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(
                    report_dict,
                    f,
                    indent=self.indent,
                    ensure_ascii=self.ensure_ascii,
                    sort_keys=self.sort_keys,
                    default=self._json_serializer
                )
            
            logger.debug("JSON report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("JSON report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"JSON report generation failed: {e}")
    
    def _serialize_report_data(self, data: ConsolidatedReport) -> Dict[str, Any]:
        """
        Serialize consolidated report data to dictionary.
        
        Args:
            data: Consolidated report data
            
        Returns:
            Dictionary representation of the report
        """
        report_dict = {
            "report_version": "1.0",
            "schema_version": "2024.1",
            "generation_timestamp": data.generation_timestamp.isoformat(),
        }
        
        # Add metadata if enabled
        if self.include_metadata:
            report_dict["metadata"] = self._serialize_metadata(data.metadata)
        
        # Add queries
        report_dict["queries"] = self._serialize_queries(data.queries)
        
        # Add parsed code analysis
        if data.parsed_code:
            report_dict["code_analysis"] = self._serialize_code_analysis(data.parsed_code)
        
        # Add dependencies
        if data.dependencies:
            report_dict["dependencies"] = self._serialize_dependencies(data.dependencies)
        
        # Add security analysis
        if data.security:
            report_dict["security"] = self._serialize_security(data.security)
        
        # Add statistics if enabled
        if self.include_statistics and data.statistics:
            report_dict["statistics"] = data.statistics
        
        # Add processing options
        if data.processing_options:
            report_dict["processing_options"] = self._serialize_processing_options(data.processing_options)
        
        # Add computed metrics
        report_dict["computed_metrics"] = self._compute_metrics(data)
        
        return report_dict
    
    def _serialize_metadata(self, metadata) -> Dict[str, Any]:
        """Serialize metadata section."""
        return {
            "file_info": {
                "path": str(metadata.file_info.file_path),
                "size_bytes": metadata.file_info.file_size,
                "size_mb": round(metadata.file_info.file_size / (1024 * 1024), 2),
                "file_type": metadata.file_info.file_type,
                "checksum": metadata.file_info.checksum,
                "timestamp": metadata.file_info.timestamp.isoformat(),
            },
            "workbook_properties": metadata.workbook_properties,
            "worksheet_count": metadata.worksheet_count,
            "worksheet_names": metadata.worksheet_names,
            "has_macros": metadata.has_macros,
            "has_external_connections": metadata.has_external_connections,
            "creation_date": metadata.creation_date.isoformat() if metadata.creation_date else None,
            "last_modified": metadata.last_modified.isoformat() if metadata.last_modified else None,
            "author": metadata.author,
            "application": metadata.application,
        }
    
    def _serialize_queries(self, queries) -> List[Dict[str, Any]]:
        """Serialize queries section."""
        serialized_queries = []
        
        for query in queries:
            query_dict = {
                "connection_id": query.connection_id,
                "name": query.name,
                "description": query.description,
                "connection_type": query.connection_type,
                "source_info": query.source_info,
                "last_refresh": query.last_refresh.isoformat() if query.last_refresh else None,
                "refresh_status": query.refresh_status,
                "m_code_length": len(query.m_code_raw),
            }
            
            # Include raw M code if enabled and within limits
            if self.include_raw_data:
                m_code = query.m_code_raw
                if self.max_code_length and len(m_code) > self.max_code_length:
                    m_code = m_code[:self.max_code_length] + "\n\n// ... (truncated)"
                query_dict["m_code_raw"] = m_code
            
            serialized_queries.append(query_dict)
        
        return serialized_queries
    
    def _serialize_code_analysis(self, parsed_code) -> List[Dict[str, Any]]:
        """Serialize code analysis section."""
        return [
            {
                "connection_id": ast.connection_id,
                "raw_code_length": len(ast.raw_code),
                "variables": {
                    "count": len(ast.variables),
                    "list": ast.variables,
                },
                "functions_used": {
                    "count": len(ast.functions_used),
                    "list": ast.functions_used,
                    "categories": self._categorize_functions(ast.functions_used),
                },
                "data_sources": {
                    "count": len(ast.data_sources),
                    "list": ast.data_sources,
                    "types": self._categorize_data_sources(ast.data_sources),
                },
                "parameters": {
                    "count": len(ast.parameters),
                    "list": ast.parameters,
                },
                "steps": {
                    "count": len(ast.steps),
                    "details": ast.steps if self.include_raw_data else None,
                },
                "parsed_tree": ast.parsed_tree if self.include_raw_data else None,
            }
            for ast in parsed_code
        ]
    
    def _serialize_dependencies(self, dependencies) -> Dict[str, Any]:
        """Serialize dependencies section."""
        return {
            "summary": {
                "total_nodes": len(dependencies.nodes),
                "total_edges": len(dependencies.edges),
                "circular_dependencies": len(dependencies.cycles),
                "root_queries": len(dependencies.root_queries),
                "leaf_queries": len(dependencies.leaf_queries),
                "max_depth": max(dependencies.depth_levels.values()) if dependencies.depth_levels else 0,
            },
            "nodes": dependencies.nodes,
            "edges": [
                {
                    "source_query": edge.source_query,
                    "target_query": edge.target_query,
                    "dependency_type": edge.dependency_type,
                    "strength": round(edge.strength, 3),
                }
                for edge in dependencies.edges
            ],
            "cycles": dependencies.cycles,
            "root_queries": dependencies.root_queries,
            "leaf_queries": dependencies.leaf_queries,
            "depth_levels": dependencies.depth_levels,
        }
    
    def _serialize_security(self, security) -> Dict[str, Any]:
        """Serialize security section."""
        findings_by_severity = {}
        for finding in security.findings:
            severity = finding.severity
            findings_by_severity[severity] = findings_by_severity.get(severity, 0) + 1
        
        return {
            "summary": {
                "risk_score": round(security.risk_score, 2),
                "total_findings": len(security.findings),
                "findings_by_severity": findings_by_severity,
                "scan_timestamp": security.scan_timestamp.isoformat(),
            },
            "findings": [
                {
                    "finding_id": finding.finding_id,
                    "severity": finding.severity,
                    "category": finding.category,
                    "description": finding.description,
                    "location": finding.location,
                    "recommendation": finding.recommendation,
                    "pattern_matched": finding.pattern_matched,
                    "confidence": round(finding.confidence, 3),
                }
                for finding in security.findings
            ],
            "patterns_used": security.patterns_used,
        }
    
    def _serialize_processing_options(self, options) -> Dict[str, Any]:
        """Serialize processing options."""
        return {
            "include_security_scan": options.include_security_scan,
            "include_dependency_analysis": options.include_dependency_analysis,
            "include_performance_analysis": options.include_performance_analysis,
            "output_formats": options.output_formats,
            "max_file_size_mb": options.max_file_size_mb,
            "timeout_seconds": options.timeout_seconds,
            "enable_caching": options.enable_caching,
        }
    
    def _compute_metrics(self, data: ConsolidatedReport) -> Dict[str, Any]:
        """Compute additional metrics for the report."""
        metrics = {
            "total_queries": len(data.queries),
            "security_risk_score": round(data.get_security_risk_score(), 2),
            "has_circular_dependencies": data.has_circular_dependencies(),
        }
        
        if data.queries:
            code_lengths = [len(q.m_code_raw) for q in data.queries]
            metrics.update({
                "code_statistics": {
                    "total_lines": sum(q.m_code_raw.count('\n') + 1 for q in data.queries),
                    "total_characters": sum(len(q.m_code_raw) for q in data.queries),
                    "average_length": round(sum(code_lengths) / len(code_lengths), 1),
                    "max_length": max(code_lengths),
                    "min_length": min(code_lengths),
                }
            })
            
            # Query type distribution
            query_types = {}
            for query in data.queries:
                query_type = query.connection_type
                query_types[query_type] = query_types.get(query_type, 0) + 1
            metrics["query_type_distribution"] = query_types
        
        if data.parsed_code:
            all_functions = []
            all_data_sources = []
            for ast in data.parsed_code:
                all_functions.extend(ast.functions_used)
                all_data_sources.extend(ast.data_sources)
            
            metrics.update({
                "function_statistics": {
                    "unique_functions": len(set(all_functions)),
                    "total_function_calls": len(all_functions),
                    "unique_data_sources": len(set(all_data_sources)),
                }
            })
        
        return metrics
    
    def _categorize_functions(self, functions: List[str]) -> Dict[str, List[str]]:
        """Categorize M functions by type."""
        categories = {
            "table_operations": [],
            "list_operations": [],
            "text_operations": [],
            "number_operations": [],
            "date_operations": [],
            "data_connectors": [],
            "file_connectors": [],
            "database_connectors": [],
            "microsoft_services": [],
            "core_operations": [],
            "custom_functions": [],
        }
        
        for func in functions:
            if func.startswith('Table.'):
                categories["table_operations"].append(func)
            elif func.startswith('List.'):
                categories["list_operations"].append(func)
            elif func.startswith('Text.'):
                categories["text_operations"].append(func)
            elif func.startswith('Number.'):
                categories["number_operations"].append(func)
            elif func.startswith(('Date.', 'DateTime.', 'Duration.')):
                categories["date_operations"].append(func)
            elif func.startswith(('Web.', 'OData.', 'Odbc.', 'OleDb.')):
                categories["data_connectors"].append(func)
            elif func.startswith(('Excel.', 'Access.', 'Csv.', 'Json.', 'Xml.')):
                categories["file_connectors"].append(func)
            elif func.startswith(('Sql.', 'Oracle.', 'MySql.', 'PostgreSql.')):
                categories["database_connectors"].append(func)
            elif func.startswith(('SharePoint.', 'Exchange.', 'ActiveDirectory.')):
                categories["microsoft_services"].append(func)
            elif func.startswith(('Value.', 'Type.', 'Binary.', 'Record.')):
                categories["core_operations"].append(func)
            else:
                categories["custom_functions"].append(func)
        
        # Remove empty categories
        return {k: v for k, v in categories.items() if v}
    
    def _categorize_data_sources(self, sources: List[str]) -> Dict[str, List[str]]:
        """Categorize data sources by type."""
        categories = {
            "databases": [],
            "files": [],
            "web_services": [],
            "cloud_services": [],
            "folders": [],
            "other": [],
        }
        
        for source in sources:
            source_lower = source.lower()
            
            if any(db in source_lower for db in ['sql', 'database', 'server', 'oracle', 'mysql', 'postgresql']):
                categories["databases"].append(source)
            elif any(ext in source_lower for ext in ['.xlsx', '.csv', '.txt', '.json', '.xml']):
                categories["files"].append(source)
            elif any(web in source_lower for web in ['http', 'web', 'api', 'odata', 'rest']):
                categories["web_services"].append(source)
            elif any(cloud in source_lower for cloud in ['sharepoint', 'onedrive', 'azure', 'aws', 's3']):
                categories["cloud_services"].append(source)
            elif 'folder' in source_lower or 'directory' in source_lower:
                categories["folders"].append(source)
            else:
                categories["other"].append(source)
        
        # Remove empty categories
        return {k: v for k, v in categories.items() if v}
    
    def _json_serializer(self, obj: Any) -> Union[str, Dict[str, Any], List[Any]]:
        """Custom JSON serializer for complex objects."""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Path):
            return str(obj)
        elif hasattr(obj, '__dict__'):
            return obj.__dict__
        elif hasattr(obj, '_asdict'):  # namedtuple
            return obj._asdict()
        else:
            return str(obj)