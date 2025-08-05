"""
Power Query connection extractor for Excel Power Query Extractor.

This module provides specialized extraction of Power Query connections
and their associated M code from Excel files, with comprehensive
analysis and metadata extraction capabilities.
"""

import asyncio
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple

import structlog

from ..core.exceptions import ExtractionError, ParsingError
from ..core.models import PowerQueryConnection, ConnectionType
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.memory import get_memory_manager


logger = get_logger(__name__)


class MCodeAnalyzer:
    """
    Analyzer for M language code to extract metadata and dependencies.
    """
    
    def __init__(self):
        """Initialize M code analyzer."""
        # Common M language functions and patterns
        self.data_source_functions = {
            'Excel.Workbook', 'Excel.CurrentWorkbook', 'Csv.Document', 'Json.Document',
            'Web.Contents', 'Web.Page', 'Sql.Database', 'Sql.Databases', 'OData.Feed',
            'SharePoint.Files', 'SharePoint.Contents', 'ActiveDirectory.Domains',
            'AzureStorage.Blobs', 'AzureStorage.Tables', 'Folder.Contents', 'File.Contents'
        }
        
        self.transformation_functions = {
            'Table.TransformColumns', 'Table.SelectColumns', 'Table.RemoveColumns',
            'Table.FilterRows', 'Table.Sort', 'Table.Group', 'Table.Pivot', 'Table.Unpivot',
            'Table.Join', 'Table.Combine', 'Table.AddColumn', 'Table.ReplaceValue'
        }
        
        # Regex patterns for M code analysis
        self.patterns = {
            'let_statement': re.compile(r'let\s+(.+?)\s+in\s+(.+)', re.DOTALL | re.IGNORECASE),
            'step_definition': re.compile(r'(\w+)\s*=\s*(.+?)(?=,\s*\w+\s*=|$)', re.DOTALL),
            'function_call': re.compile(r'(\w+(?:\.\w+)*)\s*\(', re.IGNORECASE),
            'parameter_reference': re.compile(r'#"([^"]+)"|\b(\w+)\b'),
            'string_literal': re.compile(r'"([^"]*)"'),
            'table_reference': re.compile(r'#"([^"]+)"|(\w+)(?=\s*\[|\s*{)'),
            'connection_string': re.compile(r'(?:server|data source|initial catalog|database)=([^;]+)', re.IGNORECASE)
        }
    
    def analyze_m_code(self, m_code: str, connection_name: str) -> Dict[str, Any]:
        """
        Analyze M code to extract metadata and dependencies.
        
        Args:
            m_code: M language code to analyze
            connection_name: Name of the connection
            
        Returns:
            Dictionary with analysis results
        """
        try:
            analysis = {
                'steps': [],
                'data_sources': [],
                'transformations': [],
                'parameters': [],
                'dependencies': [],
                'functions_used': [],
                'connection_strings': [],
                'table_references': [],
                'complexity_score': 0,
                'has_custom_functions': False,
                'error_handling': False
            }
            
            if not m_code or not m_code.strip():
                return analysis
            
            # Parse let statement structure
            let_match = self.patterns['let_statement'].match(m_code.strip())
            if let_match:
                steps_section = let_match.group(1)
                final_step = let_match.group(2).strip()
                
                # Extract individual steps
                steps = self._extract_steps(steps_section)
                analysis['steps'] = steps
                
                # Analyze each step
                for step in steps:
                    step_analysis = self._analyze_step(step)
                    analysis['data_sources'].extend(step_analysis['data_sources'])
                    analysis['transformations'].extend(step_analysis['transformations'])
                    analysis['functions_used'].extend(step_analysis['functions_used'])
                    analysis['connection_strings'].extend(step_analysis['connection_strings'])
                    analysis['table_references'].extend(step_analysis['table_references'])
                    
                    if step_analysis['is_custom_function']:
                        analysis['has_custom_functions'] = True
                    
                    if step_analysis['has_error_handling']:
                        analysis['error_handling'] = True
            
            # Extract parameters and dependencies
            analysis['parameters'] = self._extract_parameters(m_code)
            analysis['dependencies'] = self._extract_dependencies(m_code)
            
            # Calculate complexity score
            analysis['complexity_score'] = self._calculate_complexity(analysis)
            
            # Remove duplicates
            for key in ['data_sources', 'transformations', 'functions_used', 'connection_strings', 'table_references']:
                analysis[key] = list(set(analysis[key]))
            
            return analysis
            
        except Exception as e:
            logger.warning("M code analysis failed", connection_name=connection_name, error=str(e))
            return {'error': str(e)}
    
    def _extract_steps(self, steps_section: str) -> List[Dict[str, Any]]:
        """Extract individual steps from M code."""
        steps = []
        
        # Find step definitions
        step_matches = self.patterns['step_definition'].findall(steps_section)
        
        for step_name, step_expression in step_matches:
            step_info = {
                'name': step_name.strip(),
                'expression': step_expression.strip(),
                'type': self._classify_step_type(step_expression)
            }
            steps.append(step_info)
        
        return steps
    
    def _analyze_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a single M code step."""
        expression = step['expression']
        
        analysis = {
            'data_sources': [],
            'transformations': [],
            'functions_used': [],
            'connection_strings': [],
            'table_references': [],
            'is_custom_function': False,
            'has_error_handling': False
        }
        
        # Find function calls
        function_matches = self.patterns['function_call'].findall(expression)
        for func_name in function_matches:
            analysis['functions_used'].append(func_name)
            
            # Classify function type
            if func_name in self.data_source_functions:
                analysis['data_sources'].append(func_name)
            elif func_name in self.transformation_functions:
                analysis['transformations'].append(func_name)
            elif '.' not in func_name and func_name not in ['let', 'in', 'if', 'then', 'else', 'try', 'otherwise']:
                analysis['is_custom_function'] = True
        
        # Find connection strings
        conn_matches = self.patterns['connection_string'].findall(expression)
        analysis['connection_strings'].extend(conn_matches)
        
        # Find table references
        table_matches = self.patterns['table_reference'].findall(expression)
        for match in table_matches:
            table_name = match[0] or match[1]
            if table_name:
                analysis['table_references'].append(table_name)
        
        # Check for error handling
        if any(keyword in expression.lower() for keyword in ['try', 'otherwise', 'error']):
            analysis['has_error_handling'] = True
        
        return analysis
    
    def _classify_step_type(self, expression: str) -> str:
        """Classify the type of M code step."""
        expression_lower = expression.lower()
        
        if any(ds in expression for ds in self.data_source_functions):
            return 'data_source'
        elif any(tf in expression for tf in self.transformation_functions):
            return 'transformation'
        elif 'let' in expression_lower and 'in' in expression_lower:
            return 'nested_query'
        elif '(' in expression and ')' in expression:
            return 'function_call'
        else:
            return 'assignment'
    
    def _extract_parameters(self, m_code: str) -> List[str]:
        """Extract parameter references from M code."""
        parameters = []
        
        # Look for parameter patterns
        param_matches = self.patterns['parameter_reference'].findall(m_code)
        for match in param_matches:
            param_name = match[0] or match[1]
            if param_name and param_name not in ['let', 'in', 'if', 'then', 'else', 'try', 'otherwise']:
                parameters.append(param_name)
        
        return list(set(parameters))
    
    def _extract_dependencies(self, m_code: str) -> List[str]:
        """Extract dependencies between queries."""
        dependencies = []
        
        # Look for references to other queries/tables
        # This is a simplified implementation
        lines = m_code.split('\n')
        for line in lines:
            if '=' in line and not line.strip().startswith('//'):
                # Look for references to other named objects
                parts = line.split('=', 1)
                if len(parts) > 1:
                    expression = parts[1].strip()
                    # Find potential query references
                    if expression.startswith('#"') and expression.endswith('"'):
                        ref_name = expression[2:-1]
                        dependencies.append(ref_name)
        
        return list(set(dependencies))
    
    def _calculate_complexity(self, analysis: Dict[str, Any]) -> int:
        """Calculate complexity score for M code."""
        score = 0
        
        # Base score from number of steps
        score += len(analysis['steps']) * 2
        
        # Add score for data sources
        score += len(analysis['data_sources']) * 3
        
        # Add score for transformations
        score += len(analysis['transformations']) * 2
        
        # Add score for custom functions
        if analysis['has_custom_functions']:
            score += 10
        
        # Add score for error handling
        if analysis['error_handling']:
            score += 5
        
        # Add score for dependencies
        score += len(analysis['dependencies']) * 2
        
        return score


class ConnectionExtractor:
    """
    Specialized extractor for Power Query connections.
    
    Focuses on identifying and extracting Power Query connections,
    their M code, and associated metadata from Excel files with
    comprehensive analysis capabilities.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize connection extractor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.memory_manager = get_memory_manager()
        self.m_code_analyzer = MCodeAnalyzer()
        self._initialized = False
        
        # Configuration settings
        self.enable_m_code_analysis = config_manager.get("analysis.enable_m_code_analysis", True)
        self.extract_connection_metadata = config_manager.get("analysis.extract_connection_metadata", True)
        self.timeout_seconds = config_manager.get("processing.timeout_seconds", 1800)
    
    async def initialize(self) -> None:
        """Initialize the connection extractor."""
        if self._initialized:
            return
        
        logger.info("Initializing connection extractor")
        self._initialized = True
    
    async def cleanup(self) -> None:
        """Clean up extractor resources."""
        logger.info("Cleaning up connection extractor")
        self._initialized = False
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """
        Extract Power Query connections from Excel file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of PowerQueryConnection objects
            
        Raises:
            ExtractionError: If extraction fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Extracting Power Query connections", file_path=str(file_path))
        
        async with self.memory_manager.memory_context("connection_extraction"):
            try:
                # Use the main extractor to get connections
                from .excel_extractor import ExcelExtractor
                
                extractor = ExcelExtractor(self.config)
                await extractor.initialize()
                
                try:
                    connections = await extractor.extract_connections(file_path)
                    
                    # Enhance connections with detailed analysis
                    enhanced_connections = []
                    for connection in connections:
                        enhanced_connection = await self._enhance_connection(connection, file_path)
                        enhanced_connections.append(enhanced_connection)
                    
                    logger.debug(
                        "Connection extraction completed",
                        file_path=str(file_path),
                        connection_count=len(enhanced_connections)
                    )
                    
                    return enhanced_connections
                    
                finally:
                    await extractor.cleanup()
                
            except Exception as e:
                logger.error("Connection extraction failed", file_path=str(file_path), error=str(e))
                raise ExtractionError(f"Connection extraction failed: {e}")
    
    async def _enhance_connection(
        self,
        connection: PowerQueryConnection,
        file_path: Path
    ) -> PowerQueryConnection:
        """
        Enhance connection with detailed analysis.
        
        Args:
            connection: Base PowerQueryConnection object
            file_path: Path to the Excel file
            
        Returns:
            Enhanced PowerQueryConnection object
        """
        try:
            # Analyze M code if available and enabled
            if self.enable_m_code_analysis and connection.m_code_raw:
                m_code_analysis = self.m_code_analyzer.analyze_m_code(
                    connection.m_code_raw,
                    connection.name
                )
                
                # Update connection with analysis results
                connection.source_info.update({
                    'm_code_analysis': m_code_analysis,
                    'complexity_score': m_code_analysis.get('complexity_score', 0),
                    'data_sources': m_code_analysis.get('data_sources', []),
                    'transformations': m_code_analysis.get('transformations', []),
                    'has_custom_functions': m_code_analysis.get('has_custom_functions', False),
                    'error_handling': m_code_analysis.get('error_handling', False)
                })
                
                # Update connection type based on analysis
                if m_code_analysis.get('data_sources'):
                    if any('Table' in ds for ds in m_code_analysis['data_sources']):
                        connection.connection_type = ConnectionType.TABLE.value
                    elif any('Function' in ds for ds in m_code_analysis['data_sources']):
                        connection.connection_type = ConnectionType.FUNCTION.value
            
            # Extract additional metadata if enabled
            if self.extract_connection_metadata:
                metadata = await self._extract_connection_metadata(connection, file_path)
                connection.source_info.update(metadata)
            
            return connection
            
        except Exception as e:
            logger.warning(
                "Failed to enhance connection",
                connection_name=connection.name,
                error=str(e)
            )
            return connection
    
    async def _extract_connection_metadata(
        self,
        connection: PowerQueryConnection,
        file_path: Path
    ) -> Dict[str, Any]:
        """
        Extract additional metadata for a connection.
        
        Args:
            connection: PowerQueryConnection object
            file_path: Path to the Excel file
            
        Returns:
            Dictionary with additional metadata
        """
        metadata = {
            'extraction_timestamp': datetime.now().isoformat(),
            'source_file': str(file_path),
            'file_format': file_path.suffix.lower()
        }
        
        try:
            # Analyze connection string if available
            if 'connection_string' in connection.source_info:
                conn_str = connection.source_info['connection_string']
                metadata.update(self._parse_connection_string(conn_str))
            
            # Analyze M code for additional insights
            if connection.m_code_raw:
                metadata.update(self._extract_m_code_insights(connection.m_code_raw))
            
            # Determine refresh characteristics
            metadata.update(self._analyze_refresh_characteristics(connection))
            
        except Exception as e:
            logger.debug("Failed to extract connection metadata", error=str(e))
            metadata['metadata_extraction_error'] = str(e)
        
        return metadata
    
    def _parse_connection_string(self, connection_string: str) -> Dict[str, Any]:
        """Parse connection string to extract components."""
        components = {}
        
        try:
            # Split connection string by semicolons
            parts = connection_string.split(';')
            
            for part in parts:
                if '=' in part:
                    key, value = part.split('=', 1)
                    key = key.strip().lower()
                    value = value.strip()
                    
                    # Map common connection string components
                    if key in ['server', 'data source']:
                        components['server'] = value
                    elif key in ['database', 'initial catalog']:
                        components['database'] = value
                    elif key in ['uid', 'user id', 'username']:
                        components['username'] = value
                    elif key in ['provider']:
                        components['provider'] = value
                    elif key in ['driver']:
                        components['driver'] = value
                    else:
                        components[key] = value
        
        except Exception as e:
            logger.debug("Failed to parse connection string", error=str(e))
            components['parse_error'] = str(e)
        
        return {'connection_components': components}
    
    def _extract_m_code_insights(self, m_code: str) -> Dict[str, Any]:
        """Extract insights from M code beyond basic analysis."""
        insights = {}
        
        try:
            # Count lines of code
            lines = [line.strip() for line in m_code.split('\n') if line.strip()]
            insights['lines_of_code'] = len(lines)
            insights['comment_lines'] = len([line for line in lines if line.startswith('//')])
            
            # Detect common patterns
            insights['has_conditional_logic'] = any(
                keyword in m_code.lower()
                for keyword in ['if', 'then', 'else', 'switch']
            )
            
            insights['has_loops'] = any(
                keyword in m_code.lower()
                for keyword in ['list.generate', 'list.accumulate', 'table.repeat']
            )
            
            insights['has_web_calls'] = 'web.' in m_code.lower()
            insights['has_file_operations'] = any(
                keyword in m_code.lower()
                for keyword in ['file.', 'folder.', 'csv.', 'excel.']
            )
            
            insights['has_database_calls'] = any(
                keyword in m_code.lower()
                for keyword in ['sql.', 'odbc.', 'oledb.', 'oracle.']
            )
            
        except Exception as e:
            logger.debug("Failed to extract M code insights", error=str(e))
            insights['insights_error'] = str(e)
        
        return {'m_code_insights': insights}
    
    def _analyze_refresh_characteristics(self, connection: PowerQueryConnection) -> Dict[str, Any]:
        """Analyze refresh characteristics of a connection."""
        characteristics = {}
        
        try:
            # Determine if connection is likely to be refreshable
            refreshable_indicators = [
                'web.', 'sql.', 'odbc.', 'oledb.', 'odata.',
                'sharepoint.', 'folder.', 'file.'
            ]
            
            is_refreshable = False
            if connection.m_code_raw:
                m_code_lower = connection.m_code_raw.lower()
                is_refreshable = any(indicator in m_code_lower for indicator in refreshable_indicators)
            
            characteristics['is_likely_refreshable'] = is_refreshable
            
            # Analyze refresh complexity
            complexity_factors = []
            if connection.m_code_raw:
                if 'parameter' in connection.m_code_raw.lower():
                    complexity_factors.append('parameterized')
                if any(keyword in connection.m_code_raw.lower() for keyword in ['join', 'merge', 'append']):
                    complexity_factors.append('multi_table')
                if 'web.' in connection.m_code_raw.lower():
                    complexity_factors.append('web_dependent')
            
            characteristics['refresh_complexity_factors'] = complexity_factors
            
            # Estimate refresh frequency recommendation
            if is_refreshable:
                if 'web.' in connection.m_code_raw.lower():
                    characteristics['recommended_refresh_frequency'] = 'hourly'
                elif any(db in connection.m_code_raw.lower() for db in ['sql.', 'database']):
                    characteristics['recommended_refresh_frequency'] = 'daily'
                else:
                    characteristics['recommended_refresh_frequency'] = 'weekly'
            else:
                characteristics['recommended_refresh_frequency'] = 'manual'
        
        except Exception as e:
            logger.debug("Failed to analyze refresh characteristics", error=str(e))
            characteristics['refresh_analysis_error'] = str(e)
        
        return {'refresh_characteristics': characteristics}
    
    async def analyze_connection_dependencies(
        self,
        connections: List[PowerQueryConnection]
    ) -> Dict[str, Any]:
        """
        Analyze dependencies between connections.
        
        Args:
            connections: List of PowerQueryConnection objects
            
        Returns:
            Dictionary with dependency analysis
        """
        try:
            dependency_graph = {
                'nodes': [],
                'edges': [],
                'cycles': [],
                'root_connections': [],
                'leaf_connections': []
            }
            
            # Build dependency map
            connection_map = {conn.name: conn for conn in connections}
            dependencies = {}
            
            for connection in connections:
                conn_deps = []
                if connection.m_code_raw:
                    # Extract dependencies from M code
                    analysis = self.m_code_analyzer.analyze_m_code(
                        connection.m_code_raw,
                        connection.name
                    )
                    conn_deps = analysis.get('dependencies', [])
                
                dependencies[connection.name] = conn_deps
                dependency_graph['nodes'].append(connection.name)
            
            # Build edges
            for conn_name, deps in dependencies.items():
                for dep in deps:
                    if dep in connection_map:
                        dependency_graph['edges'].append({
                            'from': dep,
                            'to': conn_name,
                            'type': 'dependency'
                        })
            
            # Find root and leaf connections
            has_dependencies = set()
            is_dependency = set()
            
            for edge in dependency_graph['edges']:
                has_dependencies.add(edge['to'])
                is_dependency.add(edge['from'])
            
            dependency_graph['root_connections'] = [
                conn for conn in dependency_graph['nodes']
                if conn not in has_dependencies
            ]
            
            dependency_graph['leaf_connections'] = [
                conn for conn in dependency_graph['nodes']
                if conn not in is_dependency
            ]
            
            # Simple cycle detection (would need more sophisticated algorithm for complex cases)
            dependency_graph['cycles'] = self._detect_simple_cycles(dependencies)
            
            return dependency_graph
            
        except Exception as e:
            logger.error("Failed to analyze connection dependencies", error=str(e))
            return {'error': str(e)}
    
    def _detect_simple_cycles(self, dependencies: Dict[str, List[str]]) -> List[List[str]]:
        """Detect simple cycles in dependency graph."""
        cycles = []
        
        def has_path(start: str, end: str, visited: Set[str]) -> bool:
            if start == end:
                return True
            if start in visited:
                return False
            
            visited.add(start)
            for dep in dependencies.get(start, []):
                if has_path(dep, end, visited.copy()):
                    return True
            
            return False
        
        # Check for cycles
        for conn_name in dependencies:
            for dep in dependencies.get(conn_name, []):
                if has_path(dep, conn_name, set()):
                    cycle = [conn_name, dep]
                    if cycle not in cycles and cycle[::-1] not in cycles:
                        cycles.append(cycle)
        
        return cycles