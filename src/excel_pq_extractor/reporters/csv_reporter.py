"""
CSV report generator for Excel Power Query Extractor.

This module provides CSV format report generation with structured
data output suitable for data analysis and import into other tools.
"""

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

from ..core.exceptions import ReportGenerationError
from ..core.models import ConsolidatedReport
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class CSVReporter:
    """
    CSV format report generator.
    
    Generates structured CSV reports with multiple files for different
    data aspects, suitable for data analysis and import into other tools.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize CSV reporter.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # CSV configuration
        self.delimiter = config_manager.get("reporting.csv.delimiter", ",")
        self.quotechar = config_manager.get("reporting.csv.quotechar", '"')
        self.encoding = config_manager.get("reporting.csv.encoding", "utf-8")
        self.include_bom = config_manager.get("reporting.csv.include_bom", False)
        self.generate_multiple_files = config_manager.get(
            "reporting.csv.generate_multiple_files", True
        )
    
    async def initialize(self) -> None:
        """Initialize the CSV reporter."""
        if self._initialized:
            return
        
        logger.info("Initializing CSV reporter")
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up reporter resources."""
        logger.info("Cleaning up CSV reporter")
        self._initialized = False
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> None:
        """
        Generate CSV format report.
        
        Args:
            data: Consolidated report data
            output_path: Path for output file (or base path for multiple files)
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Generating CSV report", output_path=str(output_path))
        
        try:
            if self.generate_multiple_files:
                await self._generate_multiple_csv_files(data, output_path)
            else:
                await self._generate_single_csv_file(data, output_path)
            
            logger.debug("CSV report generated successfully", output_path=str(output_path))
            
        except Exception as e:
            logger.error("CSV report generation failed", output_path=str(output_path), error=str(e))
            raise ReportGenerationError(f"CSV report generation failed: {e}")
    
    async def _generate_multiple_csv_files(self, data: ConsolidatedReport, base_path: Path) -> None:
        """Generate multiple CSV files for different data aspects."""
        base_name = base_path.stem
        base_dir = base_path.parent
        
        # Generate summary CSV
        summary_path = base_dir / f"{base_name}_summary.csv"
        await self._generate_summary_csv(data, summary_path)
        
        # Generate queries CSV
        queries_path = base_dir / f"{base_name}_queries.csv"
        await self._generate_queries_csv(data, queries_path)
        
        # Generate M code analysis CSV
        if data.parsed_code:
            mcode_path = base_dir / f"{base_name}_mcode_analysis.csv"
            await self._generate_mcode_analysis_csv(data, mcode_path)
        
        # Generate dependencies CSV
        if data.dependencies and data.dependencies.edges:
            deps_path = base_dir / f"{base_name}_dependencies.csv"
            await self._generate_dependencies_csv(data, deps_path)
        
        # Generate security findings CSV
        if data.security and data.security.findings:
            security_path = base_dir / f"{base_name}_security.csv"
            await self._generate_security_csv(data, security_path)
        
        # Generate functions usage CSV
        if data.parsed_code:
            functions_path = base_dir / f"{base_name}_functions.csv"
            await self._generate_functions_csv(data, functions_path)
        
        # Generate data sources CSV
        if data.parsed_code:
            sources_path = base_dir / f"{base_name}_data_sources.csv"
            await self._generate_data_sources_csv(data, sources_path)
    
    async def _generate_single_csv_file(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate a single comprehensive CSV file."""
        await self._generate_queries_csv(data, output_path)
    
    async def _generate_summary_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate summary CSV with key metrics."""
        headers = [
            'file_path', 'file_size_mb', 'file_type', 'worksheet_count',
            'has_macros', 'has_external_connections', 'total_queries',
            'security_risk_score', 'security_findings_count',
            'dependencies_count', 'circular_dependencies_count',
            'generation_timestamp'
        ]
        
        row = [
            str(data.metadata.file_info.file_path),
            round(data.metadata.file_info.file_size / (1024 * 1024), 2),
            data.metadata.file_info.file_type,
            data.metadata.worksheet_count,
            data.metadata.has_macros,
            data.metadata.has_external_connections,
            len(data.queries),
            round(data.get_security_risk_score(), 2),
            len(data.security.findings) if data.security else 0,
            len(data.dependencies.edges) if data.dependencies else 0,
            len(data.dependencies.cycles) if data.dependencies else 0,
            data.generation_timestamp.isoformat()
        ]
        
        await self._write_csv_file(output_path, [headers, row])
    
    async def _generate_queries_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate queries CSV with detailed query information."""
        headers = [
            'connection_id', 'name', 'description', 'connection_type',
            'last_refresh', 'refresh_status', 'm_code_length',
            'has_parameters', 'data_source_count', 'function_count',
            'variable_count', 'step_count'
        ]
        
        rows = [headers]
        
        for query in data.queries:
            # Find corresponding parsed code
            parsed_ast = None
            for ast in data.parsed_code:
                if ast.connection_id == query.connection_id:
                    parsed_ast = ast
                    break
            
            row = [
                query.connection_id,
                query.name,
                query.description or '',
                query.connection_type,
                query.last_refresh.isoformat() if query.last_refresh else '',
                query.refresh_status,
                len(query.m_code_raw),
                bool(parsed_ast and parsed_ast.parameters) if parsed_ast else False,
                len(parsed_ast.data_sources) if parsed_ast else 0,
                len(parsed_ast.functions_used) if parsed_ast else 0,
                len(parsed_ast.variables) if parsed_ast else 0,
                len(parsed_ast.steps) if parsed_ast else 0
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    async def _generate_mcode_analysis_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate M code analysis CSV."""
        headers = [
            'connection_id', 'query_name', 'raw_code_length',
            'variables_count', 'functions_count', 'data_sources_count',
            'parameters_count', 'steps_count', 'variables_list',
            'functions_list', 'data_sources_list', 'parameters_list'
        ]
        
        rows = [headers]
        
        for ast in data.parsed_code:
            # Find corresponding query
            query_name = ''
            for query in data.queries:
                if query.connection_id == ast.connection_id:
                    query_name = query.name
                    break
            
            row = [
                ast.connection_id,
                query_name,
                len(ast.raw_code),
                len(ast.variables),
                len(ast.functions_used),
                len(ast.data_sources),
                len(ast.parameters),
                len(ast.steps),
                '; '.join(ast.variables),
                '; '.join(ast.functions_used),
                '; '.join(ast.data_sources),
                '; '.join(ast.parameters)
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    async def _generate_dependencies_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate dependencies CSV."""
        headers = [
            'source_query', 'target_query', 'dependency_type',
            'strength', 'is_circular'
        ]
        
        rows = [headers]
        
        # Get circular dependency info
        circular_queries = set()
        if data.dependencies.cycles:
            for cycle in data.dependencies.cycles:
                circular_queries.update(cycle)
        
        for edge in data.dependencies.edges:
            is_circular = (edge.source_query in circular_queries or 
                          edge.target_query in circular_queries)
            
            row = [
                edge.source_query,
                edge.target_query,
                edge.dependency_type,
                round(edge.strength, 3),
                is_circular
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    async def _generate_security_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate security findings CSV."""
        headers = [
            'finding_id', 'severity', 'category', 'description',
            'location', 'recommendation', 'confidence',
            'pattern_matched', 'query_name'
        ]
        
        rows = [headers]
        
        for finding in data.security.findings:
            # Try to extract query name from location
            query_name = ''
            location_parts = finding.location.split(':')
            if len(location_parts) > 1:
                query_name = location_parts[0]
            
            row = [
                finding.finding_id,
                finding.severity,
                finding.category,
                finding.description,
                finding.location,
                finding.recommendation,
                round(finding.confidence, 3),
                finding.pattern_matched or '',
                query_name
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    async def _generate_functions_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate functions usage CSV."""
        # Collect function usage statistics
        function_usage = {}
        
        for ast in data.parsed_code:
            query_name = ''
            for query in data.queries:
                if query.connection_id == ast.connection_id:
                    query_name = query.name
                    break
            
            for func in ast.functions_used:
                if func not in function_usage:
                    function_usage[func] = {
                        'function_name': func,
                        'usage_count': 0,
                        'queries_using': []
                    }
                function_usage[func]['usage_count'] += 1
                function_usage[func]['queries_using'].append(query_name)
        
        headers = [
            'function_name', 'usage_count', 'queries_using',
            'is_custom_function', 'category'
        ]
        
        rows = [headers]
        
        # Sort by usage count descending
        sorted_functions = sorted(
            function_usage.values(),
            key=lambda x: x['usage_count'],
            reverse=True
        )
        
        for func_info in sorted_functions:
            # Categorize function (basic categorization)
            func_name = func_info['function_name']
            category = self._categorize_function(func_name)
            is_custom = not func_name.startswith(('Table.', 'List.', 'Text.', 'Number.', 'Date.', 'DateTime.', 'Duration.', 'Record.', 'Value.', 'Type.', 'Binary.', 'Lines.', 'Csv.', 'Json.', 'Xml.', 'Web.', 'OData.', 'Odbc.', 'OleDb.', 'Excel.', 'Access.', 'Sql.', 'Oracle.', 'MySql.', 'PostgreSql.', 'SharePoint.', 'Exchange.', 'ActiveDirectory.'))
            
            row = [
                func_info['function_name'],
                func_info['usage_count'],
                '; '.join(func_info['queries_using']),
                is_custom,
                category
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    async def _generate_data_sources_csv(self, data: ConsolidatedReport, output_path: Path) -> None:
        """Generate data sources CSV."""
        # Collect data source usage statistics
        source_usage = {}
        
        for ast in data.parsed_code:
            query_name = ''
            for query in data.queries:
                if query.connection_id == ast.connection_id:
                    query_name = query.name
                    break
            
            for source in ast.data_sources:
                if source not in source_usage:
                    source_usage[source] = {
                        'data_source': source,
                        'usage_count': 0,
                        'queries_using': []
                    }
                source_usage[source]['usage_count'] += 1
                source_usage[source]['queries_using'].append(query_name)
        
        headers = [
            'data_source', 'usage_count', 'queries_using',
            'source_type', 'is_external'
        ]
        
        rows = [headers]
        
        # Sort by usage count descending
        sorted_sources = sorted(
            source_usage.values(),
            key=lambda x: x['usage_count'],
            reverse=True
        )
        
        for source_info in sorted_sources:
            source_name = source_info['data_source']
            source_type = self._categorize_data_source(source_name)
            is_external = self._is_external_source(source_name)
            
            row = [
                source_info['data_source'],
                source_info['usage_count'],
                '; '.join(source_info['queries_using']),
                source_type,
                is_external
            ]
            rows.append(row)
        
        await self._write_csv_file(output_path, rows)
    
    def _categorize_function(self, function_name: str) -> str:
        """Categorize M function by name."""
        if function_name.startswith('Table.'):
            return 'Table Operations'
        elif function_name.startswith('List.'):
            return 'List Operations'
        elif function_name.startswith('Text.'):
            return 'Text Operations'
        elif function_name.startswith('Number.'):
            return 'Number Operations'
        elif function_name.startswith(('Date.', 'DateTime.', 'Duration.')):
            return 'Date/Time Operations'
        elif function_name.startswith('Record.'):
            return 'Record Operations'
        elif function_name.startswith(('Web.', 'OData.', 'Odbc.', 'OleDb.')):
            return 'Data Connectors'
        elif function_name.startswith(('Excel.', 'Access.', 'Csv.', 'Json.', 'Xml.')):
            return 'File Connectors'
        elif function_name.startswith(('Sql.', 'Oracle.', 'MySql.', 'PostgreSql.')):
            return 'Database Connectors'
        elif function_name.startswith(('SharePoint.', 'Exchange.', 'ActiveDirectory.')):
            return 'Microsoft Services'
        elif function_name.startswith(('Value.', 'Type.', 'Binary.')):
            return 'Core Operations'
        else:
            return 'Custom/Other'
    
    def _categorize_data_source(self, source_name: str) -> str:
        """Categorize data source by name."""
        source_lower = source_name.lower()
        
        if any(db in source_lower for db in ['sql', 'database', 'server', 'oracle', 'mysql', 'postgresql']):
            return 'Database'
        elif any(file_ext in source_lower for file_ext in ['.xlsx', '.csv', '.txt', '.json', '.xml']):
            return 'File'
        elif any(web in source_lower for web in ['http', 'web', 'api', 'odata', 'rest']):
            return 'Web Service'
        elif any(cloud in source_lower for cloud in ['sharepoint', 'onedrive', 'azure', 'aws', 's3']):
            return 'Cloud Service'
        elif 'folder' in source_lower or 'directory' in source_lower:
            return 'Folder'
        else:
            return 'Other'
    
    def _is_external_source(self, source_name: str) -> bool:
        """Determine if data source is external."""
        source_lower = source_name.lower()
        
        # Consider external if it contains network indicators
        external_indicators = [
            'http', 'https', 'ftp', 'sftp', 'server', 'database',
            'sharepoint', 'onedrive', 'azure', 'aws', 'api',
            'odata', 'web', 'cloud', 'remote'
        ]
        
        return any(indicator in source_lower for indicator in external_indicators)
    
    async def _write_csv_file(self, output_path: Path, rows: List[List[Any]]) -> None:
        """Write data to CSV file."""
        encoding = self.encoding
        if self.include_bom and encoding.lower() == 'utf-8':
            encoding = 'utf-8-sig'
        
        with open(output_path, 'w', newline='', encoding=encoding) as csvfile:
            writer = csv.writer(
                csvfile,
                delimiter=self.delimiter,
                quotechar=self.quotechar,
                quoting=csv.QUOTE_MINIMAL
            )
            
            for row in rows:
                # Convert all values to strings and handle None values
                clean_row = []
                for value in row:
                    if value is None:
                        clean_row.append('')
                    elif isinstance(value, bool):
                        clean_row.append('True' if value else 'False')
                    else:
                        clean_row.append(str(value))
                
                writer.writerow(clean_row)