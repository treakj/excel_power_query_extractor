"""
Mock data generators for comprehensive testing.

This module provides utilities to generate realistic mock data for testing
all components of the Excel Power Query Extractor.
"""

import random
import string
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from excel_pq_extractor.core.models import (
    PowerQueryConnection, SecurityFinding, MCodeAST, DependencyGraph,
    ExcelMetadata, FileInput, ConsolidatedReport, ProcessingOptions,
    SecurityReport, QueryDependency
)


@dataclass
class MockDataConfig:
    """Configuration for mock data generation."""
    seed: int = 42
    num_connections: int = 5
    num_security_findings: int = 3
    complexity_level: str = "medium"  # low, medium, high
    include_circular_deps: bool = False
    include_vulnerabilities: bool = True


class MockDataGenerator:
    """Comprehensive mock data generator for testing."""
    
    def __init__(self, config: Optional[MockDataConfig] = None):
        self.config = config or MockDataConfig()
        random.seed(self.config.seed)
    
    def generate_power_query_connections(self, count: Optional[int] = None) -> List[PowerQueryConnection]:
        """Generate realistic Power Query connections."""
        count = count or self.config.num_connections
        connections = []
        
        connection_templates = [
            {
                "name_pattern": "Sales_Data_{i}",
                "type": "table",
                "m_code_template": self._get_table_m_code_template(),
                "source_info": {"table_name": "Sales", "worksheet": "Data"}
            },
            {
                "name_pattern": "Web_API_{i}",
                "type": "web",
                "m_code_template": self._get_web_m_code_template(),
                "source_info": {"url": "https://api.example.com/data"}
            },
            {
                "name_pattern": "Database_Query_{i}",
                "type": "database",
                "m_code_template": self._get_database_m_code_template(),
                "source_info": {"server": "localhost", "database": "TestDB"}
            },
            {
                "name_pattern": "File_Source_{i}",
                "type": "file",
                "m_code_template": self._get_file_m_code_template(),
                "source_info": {"file_path": "C:\\Data\\source.csv"}
            }
        ]
        
        for i in range(count):
            template = random.choice(connection_templates)
            
            connection = PowerQueryConnection(
                connection_id=f"conn_{i+1:03d}",
                name=template["name_pattern"].format(i=i+1),
                description=f"Mock connection {i+1} for testing",
                connection_type=template["type"],
                source_info=template["source_info"].copy(),
                last_refresh=self._random_datetime(),
                refresh_status=random.choice(["success", "warning", "error"]),
                m_code_raw=template["m_code_template"].format(i=i+1)
            )
            
            connections.append(connection)
        
        # Add dependencies between connections if requested
        if self.config.complexity_level in ["medium", "high"]:
            connections = self._add_connection_dependencies(connections)
        
        return connections
    
    def generate_security_findings(self, count: Optional[int] = None) -> List[SecurityFinding]:
        """Generate realistic security findings."""
        count = count or self.config.num_security_findings
        findings = []
        
        finding_templates = [
            {
                "severity": "critical",
                "category": "credentials",
                "description": "Hardcoded password detected in connection string",
                "pattern": "Password=.*"
            },
            {
                "severity": "high",
                "category": "api_keys",
                "description": "API key exposed in query code",
                "pattern": "sk-[a-zA-Z0-9]+"
            },
            {
                "severity": "medium",
                "category": "hardcoded_paths",
                "description": "Hardcoded file path detected",
                "pattern": "C:\\\\.*"
            },
            {
                "severity": "medium",
                "category": "sql_injection",
                "description": "Potential SQL injection vulnerability",
                "pattern": "SELECT.*WHERE.*="
            },
            {
                "severity": "low",
                "category": "information_disclosure",
                "description": "Sensitive information in comments",
                "pattern": "//.*password.*"
            }
        ]
        
        for i in range(count):
            template = random.choice(finding_templates)
            
            finding = SecurityFinding(
                finding_id=f"SEC{i+1:03d}",
                severity=template["severity"],
                category=template["category"],
                description=template["description"],
                location=f"Query: {random.choice(['Sales_Data', 'Web_API', 'Database_Query'])}_{random.randint(1, 10)}",
                recommendation=self._get_security_recommendation(template["category"]),
                pattern_matched=template["pattern"],
                confidence=random.uniform(0.7, 0.99)
            )
            
            findings.append(finding)
        
        return findings
    
    def generate_m_code_ast(self, connection_id: str, complexity: str = "medium") -> MCodeAST:
        """Generate realistic M code AST."""
        complexity_configs = {
            "low": {"vars": 3, "functions": 5, "sources": 1, "steps": 2},
            "medium": {"vars": 8, "functions": 15, "sources": 2, "steps": 5},
            "high": {"vars": 20, "functions": 40, "sources": 4, "steps": 12}
        }
        
        config = complexity_configs.get(complexity, complexity_configs["medium"])
        
        # Generate realistic M code
        m_code = self._generate_realistic_m_code(config)
        
        return MCodeAST(
            connection_id=connection_id,
            raw_code=m_code,
            parsed_tree={"mock_tree": True, "complexity": complexity},
            variables=self._generate_variable_names(config["vars"]),
            functions_used=self._generate_function_names(config["functions"]),
            data_sources=self._generate_data_sources(config["sources"]),
            parameters=self._generate_parameters(),
            steps=self._generate_steps(config["steps"])
        )
    
    def generate_dependency_graph(self, connections: List[PowerQueryConnection]) -> DependencyGraph:
        """Generate realistic dependency graph."""
        graph = DependencyGraph()
        
        # Add all connections as nodes
        for conn in connections:
            graph.add_node(conn.name)
        
        # Generate realistic dependencies
        connection_names = [conn.name for conn in connections]
        
        # Create a hierarchical structure
        if len(connection_names) >= 3:
            # Root queries (no dependencies)
            root_count = max(1, len(connection_names) // 3)
            roots = connection_names[:root_count]
            graph.root_queries = roots
            
            # Intermediate queries
            intermediates = connection_names[root_count:-1]
            
            # Leaf queries
            leaves = connection_names[-1:]
            graph.leaf_queries = leaves
            
            # Add dependencies
            for i, intermediate in enumerate(intermediates):
                # Depend on a root or previous intermediate
                target = random.choice(roots + intermediates[:i]) if intermediates[:i] else random.choice(roots)
                graph.add_edge(intermediate, target, "reference")
            
            # Leaves depend on intermediates or roots
            for leaf in leaves:
                targets = random.sample(
                    roots + intermediates, 
                    min(3, len(roots + intermediates))
                )
                for target in targets:
                    graph.add_edge(leaf, target, "reference")
            
            # Add circular dependencies if requested
            if self.config.include_circular_deps and len(connection_names) >= 2:
                # Create a simple cycle
                cycle_nodes = random.sample(connection_names, 2)
                graph.add_edge(cycle_nodes[0], cycle_nodes[1], "reference")
                graph.add_edge(cycle_nodes[1], cycle_nodes[0], "reference")
                graph.cycles = [cycle_nodes]
        
        # Calculate depth levels
        self._calculate_depth_levels(graph)
        
        return graph
    
    def generate_excel_metadata(self, temp_dir: Path) -> ExcelMetadata:
        """Generate realistic Excel metadata."""
        test_file = temp_dir / f"test_{random.randint(1000, 9999)}.xlsx"
        test_file.write_bytes(b"PK\x03\x04")  # Minimal ZIP header
        
        file_input = FileInput(
            file_path=test_file,
            file_size=random.randint(1024, 50 * 1024 * 1024),  # 1KB to 50MB
            file_type=random.choice([".xlsx", ".xlsm", ".xlsb"]),
            checksum=self._generate_checksum(),
            timestamp=self._random_datetime()
        )
        
        return ExcelMetadata(
            file_info=file_input,
            workbook_properties={
                "title": f"Test Workbook {random.randint(1, 100)}",
                "subject": "Testing",
                "company": "Test Company",
                "category": "Data Analysis"
            },
            worksheet_count=random.randint(1, 10),
            worksheet_names=self._generate_worksheet_names(),
            has_macros=random.choice([True, False]),
            has_external_connections=True,
            creation_date=self._random_datetime(days_ago=365),
            last_modified=self._random_datetime(days_ago=30),
            author=random.choice(["John Doe", "Jane Smith", "Test User", "Data Analyst"]),
            application="Microsoft Excel"
        )
    
    def generate_consolidated_report(self, temp_dir: Path) -> ConsolidatedReport:
        """Generate a complete consolidated report."""
        connections = self.generate_power_query_connections()
        security_findings = self.generate_security_findings()
        metadata = self.generate_excel_metadata(temp_dir)
        dependency_graph = self.generate_dependency_graph(connections)
        
        # Generate ASTs for all connections
        parsed_code = [
            self.generate_m_code_ast(conn.connection_id, self.config.complexity_level)
            for conn in connections
        ]
        
        # Create security report
        security_report = SecurityReport(
            findings=security_findings,
            risk_score=self._calculate_risk_score(security_findings),
            scan_timestamp=datetime.now(),
            patterns_used=["credentials", "api_keys", "hardcoded_paths", "sql_injection"]
        )
        
        # Generate statistics
        statistics = {
            "total_connections": len(connections),
            "successful_analyses": len([c for c in connections if c.refresh_status == "success"]),
            "failed_analyses": len([c for c in connections if c.refresh_status == "error"]),
            "security_findings_count": len(security_findings),
            "high_severity_findings": len([f for f in security_findings if f.severity in ["high", "critical"]]),
            "has_circular_dependencies": bool(dependency_graph.cycles),
            "max_dependency_depth": max(dependency_graph.depth_levels.values()) if dependency_graph.depth_levels else 0,
            "unique_data_sources": len(set(source for ast in parsed_code for source in ast.data_sources)),
            "total_functions_used": len(set(func for ast in parsed_code for func in ast.functions_used)),
            "average_complexity": sum(len(ast.variables) + len(ast.functions_used) for ast in parsed_code) / len(parsed_code) if parsed_code else 0
        }
        
        return ConsolidatedReport(
            metadata=metadata,
            queries=connections,
            parsed_code=parsed_code,
            dependencies=dependency_graph,
            security=security_report,
            statistics=statistics,
            generation_timestamp=datetime.now(),
            processing_options=ProcessingOptions(
                include_security_scan=True,
                include_dependency_analysis=True,
                include_performance_analysis=True,
                output_formats=["json", "html"],
                max_file_size_mb=50,
                timeout_seconds=300,
                enable_caching=False
            )
        )
    
    # Private helper methods
    
    def _random_datetime(self, days_ago: int = 30) -> datetime:
        """Generate a random datetime within the specified range."""
        start_date = datetime.now() - timedelta(days=days_ago)
        random_days = random.randint(0, days_ago)
        return start_date + timedelta(days=random_days)
    
    def _generate_checksum(self) -> str:
        """Generate a realistic checksum."""
        return ''.join(random.choices(string.hexdigits.lower(), k=32))
    
    def _generate_worksheet_names(self) -> List[str]:
        """Generate realistic worksheet names."""
        base_names = ["Sheet1", "Data", "Summary", "Analysis", "Raw Data", "Processed", "Dashboard", "Charts"]
        count = random.randint(1, 6)
        return random.sample(base_names, min(count, len(base_names)))
    
    def _generate_variable_names(self, count: int) -> List[str]:
        """Generate realistic M code variable names."""
        base_names = [
            "Source", "Table1", "FilteredRows", "AddedColumn", "ChangedType",
            "PromotedHeaders", "GroupedRows", "SortedRows", "MergedQueries",
            "ExpandedTable", "RemovedColumns", "ReplacedValues", "Result"
        ]
        return random.sample(base_names, min(count, len(base_names)))
    
    def _generate_function_names(self, count: int) -> List[str]:
        """Generate realistic M function names."""
        functions = [
            "Table.SelectRows", "Table.AddColumn", "Table.TransformColumnTypes",
            "Table.PromoteHeaders", "Table.Group", "Table.Sort", "Table.Join",
            "Table.ExpandTableColumn", "Table.RemoveColumns", "Table.ReplaceValue",
            "Excel.Workbook", "Excel.CurrentWorkbook", "Web.Contents", "Json.Document",
            "Csv.Document", "File.Contents", "Sql.Database", "List.Sum", "List.Average",
            "Text.Trim", "Text.Replace", "Date.From", "DateTime.From", "Number.From"
        ]
        return random.sample(functions, min(count, len(functions)))
    
    def _generate_data_sources(self, count: int) -> List[str]:
        """Generate realistic data source names."""
        sources = ["Excel", "Web", "SQL Server", "CSV", "JSON", "XML", "OData", "SharePoint"]
        return random.sample(sources, min(count, len(sources)))
    
    def _generate_parameters(self) -> List[str]:
        """Generate realistic parameter names."""
        params = ["StartDate", "EndDate", "FilterValue", "TableName", "ConnectionString"]
        return random.sample(params, random.randint(0, 3))
    
    def _generate_steps(self, count: int) -> List[Dict[str, Any]]:
        """Generate realistic M code steps."""
        step_types = ["source", "filter", "transform", "group", "sort", "join"]
        steps = []
        
        for i in range(count):
            steps.append({
                "step_name": f"Step{i+1}",
                "step_type": random.choice(step_types),
                "expression": f"MockExpression{i+1}",
                "depends_on": [f"Step{j}" for j in range(max(0, i-2), i)]
            })
        
        return steps
    
    def _get_table_m_code_template(self) -> str:
        """Get M code template for table connections."""
        return '''
        let
            Source = Excel.CurrentWorkbook(){{[Name="Table{i}"]}}[Content],
            #"Changed Type" = Table.TransformColumnTypes(Source,{{"Column1", type text}}),
            #"Filtered Rows" = Table.SelectRows(#"Changed Type", each [Value] > 0)
        in
            #"Filtered Rows"
        '''
    
    def _get_web_m_code_template(self) -> str:
        """Get M code template for web connections."""
        return '''
        let
            Source = Web.Contents("https://api.example.com/data/{i}"),
            #"Imported JSON" = Json.Document(Source),
            #"Converted to Table" = Table.FromRecords({{#"Imported JSON"}})
        in
            #"Converted to Table"
        '''
    
    def _get_database_m_code_template(self) -> str:
        """Get M code template for database connections."""
        return '''
        let
            Source = Sql.Database("localhost", "TestDB{i}"),
            dbo_Table = Source{{[Schema="dbo",Item="Table{i}"]}}[Data],
            #"Filtered Rows" = Table.SelectRows(dbo_Table, each [ID] > 0)
        in
            #"Filtered Rows"
        '''
    
    def _get_file_m_code_template(self) -> str:
        """Get M code template for file connections."""
        return '''
        let
            Source = Csv.Document(File.Contents("C:\\Data\\file{i}.csv"),[Delimiter=",", Columns=3]),
            #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
            #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"Column1", type text}})
        in
            #"Changed Type"
        '''
    
    def _generate_realistic_m_code(self, config: Dict[str, int]) -> str:
        """Generate realistic M code based on configuration."""
        variables = self._generate_variable_names(config["vars"])
        functions = self._generate_function_names(config["functions"])
        
        # Build M code structure
        lines = ["let"]
        
        # Add variable assignments
        for i, var in enumerate(variables):
            if i == 0:
                lines.append(f'    {var} = Excel.CurrentWorkbook(){{[Name="Table1"]}}[Content],')
            else:
                func = random.choice(functions)
                prev_var = variables[i-1]
                lines.append(f'    {var} = {func}({prev_var}, [Parameters]),')
        
        # Remove trailing comma from last line
        if lines[-1].endswith(','):
            lines[-1] = lines[-1][:-1]
        
        lines.append("in")
        lines.append(f"    {variables[-1] if variables else 'Source'}")
        
        return '\n'.join(lines)
    
    def _add_connection_dependencies(self, connections: List[PowerQueryConnection]) -> List[PowerQueryConnection]:
        """Add dependencies between connections by modifying M code."""
        if len(connections) < 2:
            return connections
        
        # Modify some connections to reference others
        for i in range(1, len(connections)):
            if random.random() < 0.3:  # 30% chance of dependency
                target_conn = random.choice(connections[:i])
                # Modify M code to reference the target connection
                connections[i].m_code_raw = connections[i].m_code_raw.replace(
                    "Excel.CurrentWorkbook()",
                    target_conn.name
                )
        
        return connections
    
    def _get_security_recommendation(self, category: str) -> str:
        """Get security recommendation based on category."""
        recommendations = {
            "credentials": "Use secure credential storage instead of hardcoded passwords",
            "api_keys": "Store API keys in secure configuration or environment variables",
            "hardcoded_paths": "Use relative paths or configuration-based paths",
            "sql_injection": "Use parameterized queries to prevent SQL injection",
            "information_disclosure": "Remove sensitive information from comments and code"
        }
        return recommendations.get(category, "Review and remediate security issue")
    
    def _calculate_risk_score(self, findings: List[SecurityFinding]) -> float:
        """Calculate overall risk score from findings."""
        if not findings:
            return 0.0
        
        severity_weights = {"low": 1, "medium": 3, "high": 7, "critical": 10}
        total_score = sum(severity_weights.get(f.severity, 0) * f.confidence for f in findings)
        max_possible = len(findings) * 10
        
        return min(10.0, (total_score / max_possible) * 10) if max_possible > 0 else 0.0
    
    def _calculate_depth_levels(self, graph: DependencyGraph) -> None:
        """Calculate depth levels for dependency graph nodes."""
        # Simple depth calculation - in a real implementation this would be more sophisticated
        depth_levels = {}
        
        # Start with root queries at depth 0
        for root in graph.root_queries:
            depth_levels[root] = 0
        
        # Calculate depths for other nodes
        remaining_nodes = [node for node in graph.nodes if node not in graph.root_queries]
        max_iterations = len(graph.nodes)
        iteration = 0
        
        while remaining_nodes and iteration < max_iterations:
            iteration += 1
            nodes_to_remove = []
            
            for node in remaining_nodes:
                # Find dependencies of this node
                dependencies = [edge.target_query for edge in graph.edges if edge.source_query == node]
                
                # If all dependencies have depths assigned, assign depth to this node
                if all(dep in depth_levels for dep in dependencies):
                    if dependencies:
                        depth_levels[node] = max(depth_levels[dep] for dep in dependencies) + 1
                    else:
                        depth_levels[node] = 0
                    nodes_to_remove.append(node)
            
            for node in nodes_to_remove:
                remaining_nodes.remove(node)
        
        # Assign remaining nodes (likely in cycles) a default depth
        for node in remaining_nodes:
            depth_levels[node] = 999  # Indicates circular dependency
        
        graph.depth_levels = depth_levels