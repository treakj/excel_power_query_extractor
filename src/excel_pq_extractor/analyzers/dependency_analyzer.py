"""
Comprehensive dependency analyzer for M language code in Power Query.

This module provides advanced dependency analysis for M language code,
including query reference detection, circular dependency detection, dependency
graph construction, impact analysis, and optimization recommendations.
"""

import re
import time
import asyncio
from typing import Dict, List, Set, Tuple, Optional, Any, Union
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
import networkx as nx
from concurrent.futures import ThreadPoolExecutor, as_completed

import structlog

from ..core.exceptions import DependencyAnalysisError
from ..core.models import MCodeAST, DependencyGraph, QueryDependency, PowerQueryConnection
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.cache import CacheManager


logger = get_logger(__name__)


class DependencyType(str, Enum):
    """Types of dependencies between queries."""
    DIRECT_REFERENCE = "direct_reference"
    PARAMETER_DEPENDENCY = "parameter_dependency"
    DATA_SOURCE_SHARING = "data_source_sharing"
    FUNCTION_DEPENDENCY = "function_dependency"
    TRANSFORMATION_CHAIN = "transformation_chain"
    CONDITIONAL_DEPENDENCY = "conditional_dependency"
    DYNAMIC_DEPENDENCY = "dynamic_dependency"
    CROSS_WORKBOOK = "cross_workbook"


class DependencyStrength(str, Enum):
    """Strength levels for dependencies."""
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    CRITICAL = "critical"


@dataclass
class DependencyEdge:
    """Enhanced dependency edge with detailed information."""
    source_query: str
    target_query: str
    dependency_type: DependencyType
    strength: DependencyStrength
    weight: float = 1.0
    line_number: Optional[int] = None
    column_number: Optional[int] = None
    context: str = ""
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CircularDependencyInfo:
    """Detailed information about circular dependencies."""
    cycle_id: str
    cycle_path: List[str]
    cycle_length: int
    severity: str
    impact_score: float
    breaking_suggestions: List[Dict[str, Any]]
    affected_queries: Set[str]
    root_cause: Optional[str] = None


@dataclass
class DependencyImpactAnalysis:
    """Comprehensive impact analysis for dependency changes."""
    query_name: str
    direct_dependents: List[str]
    indirect_dependents: List[str]
    total_affected_queries: int
    upstream_dependencies: List[str]
    critical_path_length: int
    risk_level: str
    performance_impact: str
    breaking_change_risk: float
    optimization_opportunities: List[Dict[str, Any]]


@dataclass
class DependencyOptimization:
    """Dependency optimization recommendations."""
    optimization_type: str
    description: str
    affected_queries: List[str]
    estimated_benefit: str
    implementation_complexity: str
    risk_level: str
    detailed_steps: List[str]


@dataclass
class EnhancedDependencyNode:
    """Enhanced node in the dependency graph with comprehensive metadata."""
    query_id: str
    query_name: str
    query_type: str = "query"
    dependencies: Set[str] = field(default_factory=set)
    dependents: Set[str] = field(default_factory=set)
    depth_level: int = 0
    is_root: bool = False
    is_leaf: bool = False
    in_cycle: bool = False
    cycle_id: Optional[str] = None
    complexity_score: float = 0.0
    performance_impact: float = 0.0
    data_sources: Set[str] = field(default_factory=set)
    parameters: Set[str] = field(default_factory=set)
    functions_used: Set[str] = field(default_factory=set)
    last_modified: Optional[str] = None
    health_score: float = 1.0
    optimization_opportunities: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ComprehensiveDependencyAnalyzer:
    """
    Advanced dependency analyzer for M language code with comprehensive features.
    
    Provides sophisticated dependency analysis including:
    - Multi-type dependency detection (direct, parameter, data source, function)
    - Advanced circular dependency detection with detailed path analysis
    - Dependency impact analysis and change propagation
    - Performance optimization recommendations
    - Dependency health scoring and monitoring
    - Visualization data generation
    """
    
    def __init__(self, config_manager: ConfigurationManager, cache_manager: Optional[CacheManager] = None):
        """
        Initialize comprehensive dependency analyzer.
        
        Args:
            config_manager: Configuration manager instance
            cache_manager: Optional cache manager for performance optimization
        """
        self.config = config_manager
        self.cache = cache_manager
        self._initialized = False
        
        # Enhanced patterns for different dependency types
        self._dependency_patterns = {
            DependencyType.DIRECT_REFERENCE: [
                re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\b(?!\s*\()', re.MULTILINE),
                re.compile(r'#"([^"]+)"', re.MULTILINE),
                re.compile(r'Table\.NestedValue\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE),
                re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\[', re.MULTILINE),
            ],
            DependencyType.PARAMETER_DEPENDENCY: [
                re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\s+as\s+\w+', re.IGNORECASE),
                re.compile(r'optional\s+([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE),
                re.compile(r'Parameter\.([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE),
            ],
            DependencyType.FUNCTION_DEPENDENCY: [
                re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\(', re.MULTILINE),
                re.compile(r'let\s+.*?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\([^)]*\)\s*=>', re.IGNORECASE | re.DOTALL),
            ],
            DependencyType.DATA_SOURCE_SHARING: [
                re.compile(r'(Excel\.Workbook\s*\([^)]+\))', re.IGNORECASE),
                re.compile(r'(Csv\.Document\s*\([^)]+\))', re.IGNORECASE),
                re.compile(r'(Json\.Document\s*\([^)]+\))', re.IGNORECASE),
                re.compile(r'(Web\.Contents\s*\([^)]+\))', re.IGNORECASE),
                re.compile(r'(Sql\.Database\s*\([^,)]+)', re.IGNORECASE),
                re.compile(r'(OData\.Feed\s*\([^,)]+)', re.IGNORECASE),
            ],
        }
        
        # M language keywords to exclude from dependency detection
        self._m_keywords = {
            'let', 'in', 'if', 'then', 'else', 'try', 'otherwise', 'error',
            'and', 'or', 'not', 'as', 'is', 'meta', 'each', 'section',
            'shared', 'true', 'false', 'null', 'type', 'optional',
            'any', 'anynonnull', 'binary', 'date', 'datetime', 'datetimezone',
            'duration', 'function', 'list', 'logical', 'none', 'number',
            'record', 'table', 'text', 'time'
        }
        
        # Built-in M functions to exclude from custom function dependencies
        self._builtin_functions = {
            'Table.AddColumn', 'Table.RemoveColumns', 'Table.RenameColumns',
            'Table.TransformColumns', 'Table.SelectRows', 'Table.Sort',
            'Table.Group', 'Table.Join', 'Table.Combine', 'Table.Pivot',
            'List.Transform', 'List.Select', 'List.Generate', 'List.Accumulate',
            'Record.Field', 'Record.FieldNames', 'Record.RemoveFields',
            'Text.Replace', 'Text.Split', 'Text.Combine', 'Text.Length',
            'Date.AddDays', 'Date.Year', 'Date.Month', 'Date.Day',
            'Number.Round', 'Number.Abs', 'Number.Max', 'Number.Min'
        }


    async def initialize(self) -> None:
        """Initialize the comprehensive dependency analyzer."""
        if self._initialized:
            return
        
        logger.info("Initializing comprehensive dependency analyzer")
        
        try:
            # Initialize cache if available
            if self.cache:
                await self.cache.initialize()
            
            self._initialized = True
            logger.info("Comprehensive dependency analyzer initialized successfully")
            
        except Exception as e:
            logger.error("Comprehensive dependency analyzer initialization failed", error=str(e))
            raise DependencyAnalysisError(f"Comprehensive dependency analyzer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up analyzer resources."""
        logger.info("Cleaning up comprehensive dependency analyzer")
        self._initialized = False
        
        if self.cache:
            await self.cache.cleanup()
    
    async def analyze_comprehensive_dependencies(
        self,
        connections: List[PowerQueryConnection],
        include_ast: bool = True
    ) -> Tuple[DependencyGraph, Dict[str, EnhancedDependencyNode]]:
        """
        Perform comprehensive dependency analysis with enhanced features.
        
        Args:
            connections: List of Power Query connections to analyze
            include_ast: Whether to include AST-based analysis
            
        Returns:
            Tuple of (DependencyGraph, Enhanced nodes dictionary)
            
        Raises:
            DependencyAnalysisError: If analysis fails
        """
        if not self._initialized:
            await self.initialize()
        
        start_time = time.time()
        logger.info("Starting comprehensive dependency analysis", connection_count=len(connections))
        
        try:
            # Create enhanced dependency graph
            graph = DependencyGraph()
            nodes = {}
            
            # Phase 1: Create enhanced nodes with metadata
            await self._create_enhanced_nodes(connections, nodes, graph)
            
            # Phase 2: Extract multi-type dependencies
            await self._extract_comprehensive_dependencies(connections, nodes, graph)
            
            # Phase 3: Analyze graph structure and metrics
            await self._analyze_enhanced_graph_structure(graph, nodes)
            
            # Phase 4: Detect and analyze circular dependencies
            circular_deps = await self._detect_enhanced_circular_dependencies(graph, nodes)
            
            # Phase 5: Calculate performance and health metrics
            await self._calculate_performance_metrics(nodes, connections)
            
            # Phase 6: Generate optimization recommendations
            await self._generate_optimization_recommendations(nodes, graph)
            
            analysis_time = time.time() - start_time
            
            logger.info(
                "Comprehensive dependency analysis completed",
                total_queries=len(connections),
                total_dependencies=len(graph.edges),
                circular_dependencies=len(circular_deps),
                root_queries=len(graph.root_queries),
                leaf_queries=len(graph.leaf_queries),
                analysis_time=analysis_time
            )
            
            return graph, nodes
            
        except Exception as e:
            logger.error("Comprehensive dependency analysis failed", error=str(e))
            raise DependencyAnalysisError(f"Comprehensive dependency analysis failed: {e}")
    
    async def _create_enhanced_nodes(
        self,
        connections: List[PowerQueryConnection],
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph
    ) -> None:
        """Create enhanced dependency nodes with comprehensive metadata."""
        for connection in connections:
            node = EnhancedDependencyNode(
                query_id=connection.connection_id,
                query_name=connection.name,
                query_type=connection.connection_type,
                last_modified=connection.last_refresh.isoformat() if connection.last_refresh else None
            )
            
            # Extract basic metadata from M code
            node.data_sources = self._extract_data_sources(connection.m_code_raw)
            node.parameters = set(self._extract_parameters(connection.m_code_raw))
            node.functions_used = self._extract_functions_used(connection.m_code_raw)
            node.complexity_score = self._calculate_complexity_score(connection.m_code_raw)
            
            nodes[connection.name] = node
            graph.add_node(connection.name)
    
    async def _extract_comprehensive_dependencies(
        self,
        connections: List[PowerQueryConnection],
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph
    ) -> None:
        """Extract dependencies of multiple types with detailed analysis."""
        connection_names = {conn.name for conn in connections}
        
        # Use parallel processing for large datasets
        if len(connections) > 50:
            await self._extract_dependencies_parallel(connections, nodes, graph, connection_names)
        else:
            await self._extract_dependencies_sequential(connections, nodes, graph, connection_names)
    
    async def _extract_dependencies_parallel(
        self,
        connections: List[PowerQueryConnection],
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph,
        connection_names: Set[str]
    ) -> None:
        """Extract dependencies using parallel processing."""
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            
            for connection in connections:
                future = executor.submit(
                    self._analyze_single_connection_dependencies,
                    connection,
                    connection_names
                )
                futures.append((connection.name, future))
            
            for conn_name, future in futures:
                try:
                    dependencies = future.result(timeout=30)  # 30 second timeout per connection
                    await self._process_connection_dependencies(conn_name, dependencies, nodes, graph)
                except Exception as e:
                    logger.warning(f"Failed to analyze dependencies for {conn_name}", error=str(e))
    
    async def _extract_dependencies_sequential(
        self,
        connections: List[PowerQueryConnection],
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph,
        connection_names: Set[str]
    ) -> None:
        """Extract dependencies sequentially."""
        for connection in connections:
            try:
                dependencies = self._analyze_single_connection_dependencies(
                    connection, connection_names
                )
                await self._process_connection_dependencies(
                    connection.name, dependencies, nodes, graph
                )
            except Exception as e:
                logger.warning(f"Failed to analyze dependencies for {connection.name}", error=str(e))
    
    def _analyze_single_connection_dependencies(
        self,
        connection: PowerQueryConnection,
        connection_names: Set[str]
    ) -> Dict[DependencyType, List[DependencyEdge]]:
        """Analyze dependencies for a single connection."""
        dependencies = {dep_type: [] for dep_type in DependencyType}
        
        # Clean M code for analysis
        cleaned_code = self._clean_m_code(connection.m_code_raw)
        
        # Extract different types of dependencies
        for dep_type, patterns in self._dependency_patterns.items():
            for pattern in patterns:
                matches = pattern.finditer(cleaned_code)
                for match in matches:
                    dep_name = self._extract_dependency_name(match, dep_type)
                    if dep_name and self._is_valid_reference(dep_name, connection_names):
                        edge = DependencyEdge(
                            source_query=connection.name,
                            target_query=dep_name,
                            dependency_type=dep_type,
                            strength=self._calculate_dependency_strength(dep_type, match, cleaned_code),
                            line_number=self._get_line_number(connection.m_code_raw, match.start()),
                            context=self._extract_context(connection.m_code_raw, match.start(), match.end()),
                            confidence=self._calculate_confidence(dep_type, match)
                        )
                        dependencies[dep_type].append(edge)
        
        return dependencies
    
    async def _process_connection_dependencies(
        self,
        conn_name: str,
        dependencies: Dict[DependencyType, List[DependencyEdge]],
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph
    ) -> None:
        """Process and store dependencies for a connection."""
        if conn_name not in nodes:
            return
        
        node = nodes[conn_name]
        
        for dep_type, edges in dependencies.items():
            for edge in edges:
                # Add to node dependencies
                node.dependencies.add(edge.target_query)
                
                # Add to graph
                graph.add_edge(edge.source_query, edge.target_query, edge.dependency_type.value)
                
                # Update target node dependents
                if edge.target_query in nodes:
                    nodes[edge.target_query].dependents.add(conn_name)
    
    def _extract_dependency_name(self, match: re.Match, dep_type: DependencyType) -> Optional[str]:
        """Extract dependency name from regex match based on type."""
        if dep_type == DependencyType.DIRECT_REFERENCE:
            return match.group(1) if match.groups() else match.group(0)
        elif dep_type in [DependencyType.PARAMETER_DEPENDENCY, DependencyType.FUNCTION_DEPENDENCY]:
            return match.group(1) if match.groups() else None
        elif dep_type == DependencyType.DATA_SOURCE_SHARING:
            # For data source sharing, we need to extract the actual source identifier
            return self._extract_data_source_identifier(match.group(0))
        return None
    
    def _extract_data_source_identifier(self, source_call: str) -> Optional[str]:
        """Extract a normalized identifier from data source function calls."""
        # Normalize data source calls to create consistent identifiers
        source_call = source_call.strip()
        
        # Extract file paths or connection strings
        if 'Excel.Workbook' in source_call:
            path_match = re.search(r'"([^"]+)"', source_call)
            if path_match:
                return f"Excel:{path_match.group(1)}"
        elif 'Sql.Database' in source_call:
            server_match = re.search(r'"([^"]+)"', source_call)
            if server_match:
                return f"SQL:{server_match.group(1)}"
        
        # Return a hash of the full call as fallback
        return f"DataSource:{hash(source_call)}"
    
    def _calculate_dependency_strength(
        self,
        dep_type: DependencyType,
        match: re.Match,
        code: str
    ) -> DependencyStrength:
        """Calculate the strength of a dependency based on context."""
        if dep_type == DependencyType.DIRECT_REFERENCE:
            # Check if it's in a critical path (let expression result)
            if 'in ' in code[max(0, match.start() - 50):match.end() + 50]:
                return DependencyStrength.CRITICAL
            return DependencyStrength.STRONG
        elif dep_type == DependencyType.PARAMETER_DEPENDENCY:
            return DependencyStrength.MODERATE
        elif dep_type == DependencyType.FUNCTION_DEPENDENCY:
            return DependencyStrength.STRONG
        elif dep_type == DependencyType.DATA_SOURCE_SHARING:
            return DependencyStrength.WEAK
        else:
            return DependencyStrength.MODERATE
    
    def _get_line_number(self, code: str, position: int) -> int:
        """Get line number for a position in the code."""
        return code[:position].count('\n') + 1
    
    def _extract_context(self, code: str, start: int, end: int, context_size: int = 50) -> str:
        """Extract context around a dependency reference."""
        context_start = max(0, start - context_size)
        context_end = min(len(code), end + context_size)
        return code[context_start:context_end].strip()
    
    def _calculate_confidence(self, dep_type: DependencyType, match: re.Match) -> float:
        """Calculate confidence score for a dependency detection."""
        # Base confidence varies by dependency type
        base_confidence = {
            DependencyType.DIRECT_REFERENCE: 0.9,
            DependencyType.PARAMETER_DEPENDENCY: 0.8,
            DependencyType.FUNCTION_DEPENDENCY: 0.85,
            DependencyType.DATA_SOURCE_SHARING: 0.95,
            DependencyType.TRANSFORMATION_CHAIN: 0.7,
            DependencyType.CONDITIONAL_DEPENDENCY: 0.6,
            DependencyType.DYNAMIC_DEPENDENCY: 0.5,
            DependencyType.CROSS_WORKBOOK: 0.8
        }.get(dep_type, 0.7)
        
        # Adjust based on match quality
        match_text = match.group(0)
        if len(match_text) < 3:
            base_confidence *= 0.8
        elif any(char.isdigit() for char in match_text):
            base_confidence *= 0.9
        
        return min(1.0, base_confidence)


    async def _analyze_enhanced_graph_structure(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> None:
        """Analyze enhanced graph structure with comprehensive metrics."""
        # Convert to NetworkX for advanced analysis
        nx_graph = nx.DiGraph()
        
        for edge in graph.edges:
            nx_graph.add_edge(edge.source_query, edge.target_query,
                            weight=getattr(edge, 'weight', 1.0))
        
        if nx_graph.nodes():
            # Calculate centrality measures
            betweenness = nx.betweenness_centrality(nx_graph)
            closeness = nx.closeness_centrality(nx_graph)
            pagerank = nx.pagerank(nx_graph)
            
            # Update node metrics
            for node_name, node in nodes.items():
                if node_name in nx_graph:
                    node.metadata.update({
                        'betweenness_centrality': betweenness.get(node_name, 0.0),
                        'closeness_centrality': closeness.get(node_name, 0.0),
                        'pagerank': pagerank.get(node_name, 0.0),
                        'in_degree': nx_graph.in_degree(node_name),
                        'out_degree': nx_graph.out_degree(node_name)
                    })
            
            # Calculate depth levels with enhanced algorithm
            await self._calculate_enhanced_depth_levels(graph, nodes, nx_graph)
            
            # Identify critical paths
            await self._identify_critical_paths(graph, nodes, nx_graph)
    
    async def _detect_enhanced_circular_dependencies(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> List[CircularDependencyInfo]:
        """Detect circular dependencies with detailed analysis."""
        circular_deps = []
        
        # Use NetworkX for robust cycle detection
        nx_graph = nx.DiGraph()
        for edge in graph.edges:
            nx_graph.add_edge(edge.source_query, edge.target_query)
        
        try:
            # Find all strongly connected components
            sccs = list(nx.strongly_connected_components(nx_graph))
            
            for i, scc in enumerate(sccs):
                if len(scc) > 1:  # Actual cycle
                    cycle_id = f"cycle_{i}_{hash(frozenset(scc))}"
                    
                    # Find the actual cycle path
                    cycle_path = self._find_cycle_path(nx_graph, list(scc))
                    
                    # Calculate impact and severity
                    impact_score = self._calculate_cycle_impact(scc, nodes)
                    severity = self._determine_cycle_severity(impact_score, len(scc))
                    
                    # Generate breaking suggestions
                    breaking_suggestions = self._generate_cycle_breaking_suggestions(
                        cycle_path, nodes, nx_graph
                    )
                    
                    # Identify affected queries (downstream from cycle)
                    affected_queries = self._find_cycle_affected_queries(scc, nx_graph)
                    
                    circular_dep = CircularDependencyInfo(
                        cycle_id=cycle_id,
                        cycle_path=cycle_path,
                        cycle_length=len(cycle_path),
                        severity=severity,
                        impact_score=impact_score,
                        breaking_suggestions=breaking_suggestions,
                        affected_queries=affected_queries,
                        root_cause=self._identify_cycle_root_cause(cycle_path, nodes)
                    )
                    
                    circular_deps.append(circular_dep)
                    
                    # Mark nodes as being in cycle
                    for node_name in scc:
                        if node_name in nodes:
                            nodes[node_name].in_cycle = True
                            nodes[node_name].cycle_id = cycle_id
            
            graph.cycles = [cd.cycle_path for cd in circular_deps]
            
        except Exception as e:
            logger.error("Enhanced circular dependency detection failed", error=str(e))
        
        return circular_deps
    
    def _find_cycle_path(self, nx_graph: nx.DiGraph, cycle_nodes: List[str]) -> List[str]:
        """Find an actual path through the cycle."""
        if not cycle_nodes:
            return []
        
        # Start from the first node and try to find a path back to itself
        start_node = cycle_nodes[0]
        
        try:
            # Find shortest cycle path
            cycle_path = nx.shortest_path(nx_graph, start_node, start_node)
            return cycle_path
        except nx.NetworkXNoPath:
            # Fallback: return the nodes in dependency order
            return cycle_nodes
    
    def _calculate_cycle_impact(
        self,
        cycle_nodes: Set[str],
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> float:
        """Calculate the impact score of a circular dependency."""
        impact = 0.0
        
        for node_name in cycle_nodes:
            if node_name in nodes:
                node = nodes[node_name]
                # Factor in complexity, dependents, and centrality
                node_impact = (
                    node.complexity_score * 0.3 +
                    len(node.dependents) * 0.4 +
                    node.metadata.get('pagerank', 0.0) * 0.3
                )
                impact += node_impact
        
        return impact / len(cycle_nodes) if cycle_nodes else 0.0
    
    def _determine_cycle_severity(self, impact_score: float, cycle_length: int) -> str:
        """Determine severity level of a circular dependency."""
        if impact_score > 0.8 or cycle_length > 5:
            return "critical"
        elif impact_score > 0.5 or cycle_length > 3:
            return "high"
        elif impact_score > 0.3:
            return "medium"
        else:
            return "low"
    
    def _generate_cycle_breaking_suggestions(
        self,
        cycle_path: List[str],
        nodes: Dict[str, EnhancedDependencyNode],
        nx_graph: nx.DiGraph
    ) -> List[Dict[str, Any]]:
        """Generate suggestions for breaking circular dependencies."""
        suggestions = []
        
        if len(cycle_path) < 2:
            return suggestions
        
        # Analyze each edge in the cycle
        for i in range(len(cycle_path) - 1):
            source = cycle_path[i]
            target = cycle_path[i + 1]
            
            # Calculate edge removal impact
            temp_graph = nx_graph.copy()
            temp_graph.remove_edge(source, target)
            
            # Check if removing this edge breaks the cycle
            try:
                nx.shortest_path(temp_graph, cycle_path[0], cycle_path[0])
                cycle_broken = False
            except nx.NetworkXNoPath:
                cycle_broken = True
            
            if cycle_broken:
                suggestion = {
                    'type': 'remove_dependency',
                    'description': f'Remove dependency from {source} to {target}',
                    'source_query': source,
                    'target_query': target,
                    'impact': 'low' if len(nodes[source].dependents) > 1 else 'medium',
                    'alternative': f'Consider using parameters or intermediate queries'
                }
                suggestions.append(suggestion)
        
        # Suggest introducing intermediate queries
        if len(cycle_path) > 3:
            suggestions.append({
                'type': 'introduce_intermediate',
                'description': 'Introduce intermediate queries to break the cycle',
                'affected_queries': cycle_path,
                'impact': 'medium',
                'alternative': 'Create shared data transformation queries'
            })
        
        return suggestions
    
    def _find_cycle_affected_queries(
        self,
        cycle_nodes: Set[str],
        nx_graph: nx.DiGraph
    ) -> Set[str]:
        """Find all queries affected by a circular dependency."""
        affected = set()
        
        for cycle_node in cycle_nodes:
            # Find all nodes reachable from this cycle node
            try:
                reachable = nx.descendants(nx_graph, cycle_node)
                affected.update(reachable)
            except:
                pass
        
        return affected - cycle_nodes  # Exclude the cycle nodes themselves
    
    def _identify_cycle_root_cause(
        self,
        cycle_path: List[str],
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> Optional[str]:
        """Identify the likely root cause of a circular dependency."""
        if not cycle_path:
            return None
        
        # Look for the node with highest complexity or most dependencies
        max_complexity = 0.0
        root_cause_node = None
        
        for node_name in cycle_path:
            if node_name in nodes:
                node = nodes[node_name]
                complexity = node.complexity_score + len(node.dependencies) * 0.1
                if complexity > max_complexity:
                    max_complexity = complexity
                    root_cause_node = node_name
        
        return root_cause_node
    
    async def _calculate_performance_metrics(
        self,
        nodes: Dict[str, EnhancedDependencyNode],
        connections: List[PowerQueryConnection]
    ) -> None:
        """Calculate performance and health metrics for nodes."""
        for connection in connections:
            if connection.name in nodes:
                node = nodes[connection.name]
                
                # Calculate performance impact based on various factors
                node.performance_impact = self._calculate_performance_impact(
                    connection, node
                )
                
                # Calculate health score
                node.health_score = self._calculate_health_score(connection, node)
    
    def _calculate_performance_impact(
        self,
        connection: PowerQueryConnection,
        node: EnhancedDependencyNode
    ) -> float:
        """Calculate performance impact score for a query."""
        impact = 0.0
        
        # Factor in code complexity
        impact += node.complexity_score * 0.3
        
        # Factor in number of dependencies
        impact += len(node.dependencies) * 0.1
        
        # Factor in data source types (some are slower)
        for data_source in node.data_sources:
            if data_source in ['Web', 'SQL Server', 'Oracle']:
                impact += 0.2
            elif data_source in ['Excel', 'CSV']:
                impact += 0.1
        
        # Factor in number of dependents (more impact if many depend on it)
        impact += len(node.dependents) * 0.05
        
        return min(1.0, impact)
    
    def _calculate_health_score(
        self,
        connection: PowerQueryConnection,
        node: EnhancedDependencyNode
    ) -> float:
        """Calculate health score for a query."""
        health = 1.0
        
        # Reduce health for high complexity
        if node.complexity_score > 0.8:
            health -= 0.2
        
        # Reduce health for being in cycles
        if node.in_cycle:
            health -= 0.3
        
        # Reduce health for too many dependencies
        if len(node.dependencies) > 10:
            health -= 0.2
        
        # Reduce health for external data sources without error handling
        if node.data_sources and 'try' not in connection.m_code_raw.lower():
            health -= 0.1
        
        return max(0.0, health)
    
    async def _generate_optimization_recommendations(
        self,
        nodes: Dict[str, EnhancedDependencyNode],
        graph: DependencyGraph
    ) -> None:
        """Generate optimization recommendations for each node."""
        for node_name, node in nodes.items():
            recommendations = []
            
            # High complexity recommendations
            if node.complexity_score > 0.7:
                recommendations.append("Consider breaking down complex transformations into smaller steps")
            
            # Too many dependencies
            if len(node.dependencies) > 8:
                recommendations.append("Consider consolidating related dependencies")
            
            # Performance recommendations
            if node.performance_impact > 0.6:
                recommendations.append("Consider adding data filtering early in the transformation")
                recommendations.append("Review data source connection efficiency")
            
            # Circular dependency recommendations
            if node.in_cycle:
                recommendations.append("Resolve circular dependency to improve maintainability")
            
            # Health score recommendations
            if node.health_score < 0.7:
                recommendations.append("Add error handling for external data sources")
                recommendations.append("Review and simplify query logic")
            
            node.optimization_opportunities = recommendations
    
    async def _calculate_enhanced_depth_levels(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode],
        nx_graph: nx.DiGraph
    ) -> None:
        """Calculate enhanced depth levels considering cycles."""
        # Handle acyclic components
        try:
            if nx.is_directed_acyclic_graph(nx_graph):
                # Use topological sort for DAG
                topo_order = list(nx.topological_sort(nx_graph))
                for i, node_name in enumerate(topo_order):
                    if node_name in nodes:
                        nodes[node_name].depth_level = i
                        graph.depth_levels[node_name] = i
            else:
                # Handle cyclic graph with condensation
                condensed = nx.condensation(nx_graph)
                topo_order = list(nx.topological_sort(condensed))
                
                # Map original nodes to condensed nodes
                mapping = {}
                for i, component in enumerate(condensed.nodes()):
                    for node in condensed.nodes[component]['members']:
                        mapping[node] = i
                
                for node_name, depth in mapping.items():
                    if node_name in nodes:
                        nodes[node_name].depth_level = depth
                        graph.depth_levels[node_name] = depth
        except Exception as e:
            logger.warning("Enhanced depth calculation failed, using fallback", error=str(e))
            # Fallback to simple BFS
            await self._calculate_simple_depth_levels(graph, nodes)
    
    async def _calculate_simple_depth_levels(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> None:
        """Simple depth level calculation as fallback."""
        # Find root nodes (no dependencies)
        root_nodes = [name for name, node in nodes.items() if not node.dependencies]
        
        # BFS to calculate depth levels
        queue = deque([(name, 0) for name in root_nodes])
        visited = set()
        
        while queue:
            node_name, depth = queue.popleft()
            
            if node_name in visited:
                continue
            
            visited.add(node_name)
            
            if node_name in nodes:
                nodes[node_name].depth_level = depth
                graph.depth_levels[node_name] = depth
                
                # Add dependents to queue
                for dependent in nodes[node_name].dependents:
                    if dependent not in visited:
                        queue.append((dependent, depth + 1))
    
    async def _identify_critical_paths(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode],
        nx_graph: nx.DiGraph
    ) -> None:
        """Identify critical paths in the dependency graph."""
        # Find longest paths from root to leaf nodes
        root_nodes = [name for name, node in nodes.items() if node.is_root]
        leaf_nodes = [name for name, node in nodes.items() if node.is_leaf]
        
        critical_paths = []
        
        for root in root_nodes:
            for leaf in leaf_nodes:
                try:
                    if nx.has_path(nx_graph, root, leaf):
                        path = nx.shortest_path(nx_graph, root, leaf)
                        if len(path) > 3:  # Only consider longer paths as critical
                            critical_paths.append(path)
                except:
                    continue
        
        # Store critical paths in graph metadata
        graph.metadata = getattr(graph, 'metadata', {})
        graph.metadata['critical_paths'] = critical_paths
    
    # Helper methods for data extraction
    def _extract_data_sources(self, m_code: str) -> Set[str]:
        """Extract data sources from M code."""
        data_sources = set()
        
        source_patterns = {
            'Excel': re.compile(r'Excel\.Workbook', re.IGNORECASE),
            'CSV': re.compile(r'Csv\.Document', re.IGNORECASE),
            'JSON': re.compile(r'Json\.Document', re.IGNORECASE),
            'Web': re.compile(r'Web\.Contents', re.IGNORECASE),
            'SQL Server': re.compile(r'Sql\.Database', re.IGNORECASE),
            'OData': re.compile(r'OData\.Feed', re.IGNORECASE),
            'Oracle': re.compile(r'Oracle\.Database', re.IGNORECASE),
            'MySQL': re.compile(r'MySql\.Database', re.IGNORECASE),
            'PostgreSQL': re.compile(r'PostgreSQL\.Database', re.IGNORECASE),
            'Folder': re.compile(r'Folder\.Contents', re.IGNORECASE),
            'File': re.compile(r'File\.Contents', re.IGNORECASE),
        }
        
        for source_type, pattern in source_patterns.items():
            if pattern.search(m_code):
                data_sources.add(source_type)
        
        return data_sources
    
    def _extract_functions_used(self, m_code: str) -> Set[str]:
        """Extract functions used in M code."""
        functions = set()
        
        # Pattern to match function calls
        function_pattern = re.compile(r'([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*)\s*\(', re.MULTILINE)
        
        for match in function_pattern.finditer(m_code):
            func_name = match.group(1)
            if func_name not in self._m_keywords:
                functions.add(func_name)
        
        return functions
    
    def _calculate_complexity_score(self, m_code: str) -> float:
        """Calculate complexity score for M code."""
        if not m_code:
            return 0.0
        
        complexity = 0.0
        
        # Base complexity from code length
        complexity += min(len(m_code) / 1000, 0.3)
        
        # Complexity from control structures
        complexity += m_code.lower().count('if ') * 0.1
        complexity += m_code.lower().count('try ') * 0.1
        complexity += m_code.lower().count('let ') * 0.05
        
        # Complexity from function calls
        function_count = len(re.findall(r'\w+\s*\(', m_code))
        complexity += min(function_count / 20, 0.3)
        
        # Complexity from nesting
        max_nesting = 0
        current_nesting = 0
        for char in m_code:
            if char in '([{':
                current_nesting += 1
                max_nesting = max(max_nesting, current_nesting)
            elif char in ')]}':
                current_nesting = max(0, current_nesting - 1)
        
        complexity += min(max_nesting / 10, 0.2)
        
        return min(1.0, complexity)
    
    def _clean_m_code(self, m_code: str) -> str:
        """Clean M code for better pattern matching."""
        # Remove comments
        code = re.sub(r'//.*$', '', m_code, flags=re.MULTILINE)
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        
        # Remove string literals to avoid false matches
        code = re.sub(r'"[^"]*"', '""', code)
        
        # Normalize whitespace
        code = re.sub(r'\s+', ' ', code)
        
        return code
    
    def _is_valid_reference(self, name: str, connection_names: Set[str]) -> bool:
        """Check if a name is a valid query reference."""
        # Skip if it's a keyword
        if name.lower() in self._m_keywords:
            return False
        
        # Skip if it's a built-in function
        if name in self._builtin_functions:
            return False
        
        # Skip if it's too short or contains invalid characters
        if len(name) < 2 or not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
            return False
        
        # Must be in the list of known connections
        return name in connection_names
    
    def _extract_parameters(self, m_code: str) -> List[str]:
        """Extract parameter references from M code."""
        parameters = []
        
        parameter_patterns = [
            re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\s+as\s+\w+', re.IGNORECASE),
            re.compile(r'optional\s+([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE),
            re.compile(r'Parameter\.([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE),
        ]
        
        for pattern in parameter_patterns:
            matches = pattern.findall(m_code)
            parameters.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_params = []
        for param in parameters:
            if param not in seen:
                seen.add(param)
                unique_params.append(param)
        
        return unique_params


# Legacy compatibility class
class DependencyAnalyzer(ComprehensiveDependencyAnalyzer):
    """
    Analyzer for M language code dependencies.
    
    Provides comprehensive dependency analysis including:
    - Query reference detection
    - Cross-query dependency mapping
    - Circular dependency detection
    - Parameter dependency tracking
    - External data source dependencies
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize dependency analyzer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Patterns for detecting different types of references
        self._query_reference_patterns = [
            # Direct query references: QueryName
            re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\b(?!\s*\()', re.MULTILINE),
            
            # Table.NestedValue references: Table.NestedValue(Source, {"Query", "Table"})
            re.compile(r'Table\.NestedValue\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,', re.MULTILINE | re.IGNORECASE),
            
            # Navigation references: Source[QueryName]
            re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\[\s*"?([A-Za-z_][A-Za-z0-9_]*)"?\s*\]', re.MULTILINE),
            
            # Function references in let expressions
            re.compile(r'let\s+.*?([A-Za-z_][A-Za-z0-9_]*)\s*\(', re.MULTILINE | re.IGNORECASE | re.DOTALL),
        ]
        
        # Patterns for parameter references
        self._parameter_patterns = [
            re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*as\s+\w+', re.MULTILINE | re.IGNORECASE),
            re.compile(r'optional\s+([A-Za-z_][A-Za-z0-9_]*)', re.MULTILINE | re.IGNORECASE),
        ]
        
        # Patterns for external data source references
        self._external_source_patterns = [
            re.compile(r'Excel\.Workbook\s*\(\s*([^)]+)\)', re.MULTILINE | re.IGNORECASE),
            re.compile(r'Csv\.Document\s*\(\s*([^)]+)\)', re.MULTILINE | re.IGNORECASE),
            re.compile(r'Json\.Document\s*\(\s*([^)]+)\)', re.MULTILINE | re.IGNORECASE),
            re.compile(r'Web\.Contents\s*\(\s*([^)]+)\)', re.MULTILINE | re.IGNORECASE),
            re.compile(r'Sql\.Database\s*\(\s*([^,)]+)', re.MULTILINE | re.IGNORECASE),
            re.compile(r'OData\.Feed\s*\(\s*([^,)]+)', re.MULTILINE | re.IGNORECASE),
        ]
        
        # Keywords that should not be considered as query references
        self._m_keywords = {
            'let', 'in', 'if', 'then', 'else', 'try', 'otherwise', 'error',
            'and', 'or', 'not', 'as', 'is', 'meta', 'each', 'section',
            'shared', 'true', 'false', 'null', 'type', 'optional',
            'any', 'anynonnull', 'binary', 'date', 'datetime', 'datetimezone',
            'duration', 'function', 'list', 'logical', 'none', 'number',
            'record', 'table', 'text', 'time'
        }
    
    async def initialize(self) -> None:
        """Initialize the dependency analyzer."""
        if self._initialized:
            return
        
        logger.info("Initializing dependency analyzer")
        
        try:
            self._initialized = True
            logger.info("Dependency analyzer initialized successfully")
            
        except Exception as e:
            logger.error("Dependency analyzer initialization failed", error=str(e))
            raise DependencyAnalysisError(f"Dependency analyzer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up analyzer resources."""
        logger.info("Cleaning up dependency analyzer")
        self._initialized = False
    
    async def analyze_dependencies(
        self, 
        connections: List[PowerQueryConnection]
    ) -> DependencyGraph:
        """
        Analyze dependencies across multiple Power Query connections.
        
        Args:
            connections: List of Power Query connections to analyze
            
        Returns:
            DependencyGraph with complete dependency information
            
        Raises:
            DependencyAnalysisError: If analysis fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info("Starting dependency analysis", connection_count=len(connections))
        
        try:
            # Create dependency graph
            graph = DependencyGraph()
            nodes = {}
            
            # First pass: Create nodes and extract direct dependencies
            for connection in connections:
                node = EnhancedDependencyNode(
                    query_id=connection.connection_id,
                    query_name=connection.name,
                    query_type=connection.connection_type
                )
                nodes[connection.name] = node
                graph.add_node(connection.name)
                
                # Extract dependencies from M code
                dependencies = self._extract_dependencies(connection.m_code_raw, connections)
                node.dependencies = dependencies
                
                # Add edges to graph
                for dep in dependencies:
                    if dep in [c.name for c in connections]:  # Only internal dependencies
                        graph.add_edge(connection.name, dep, "reference")
            
            # Second pass: Build reverse dependencies
            for node in nodes.values():
                for dep in node.dependencies:
                    if dep in nodes:
                        nodes[dep].dependents.add(node.query_name)
            
            # Analyze graph structure
            self._analyze_graph_structure(graph, nodes)
            
            # Detect circular dependencies
            cycles = self._detect_circular_dependencies(graph, nodes)
            graph.cycles = cycles
            
            # Calculate depth levels
            self._calculate_depth_levels(graph, nodes)
            
            # Identify root and leaf queries
            self._identify_root_and_leaf_queries(graph, nodes)
            
            logger.info(
                "Dependency analysis completed",
                total_queries=len(connections),
                total_dependencies=len(graph.edges),
                circular_dependencies=len(cycles),
                root_queries=len(graph.root_queries),
                leaf_queries=len(graph.leaf_queries)
            )
            
            return graph
            
        except Exception as e:
            logger.error("Dependency analysis failed", error=str(e))
            raise DependencyAnalysisError(f"Dependency analysis failed: {e}")
    
    def _extract_dependencies(
        self, 
        m_code: str, 
        all_connections: List[PowerQueryConnection]
    ) -> Set[str]:
        """
        Extract dependencies from M code.
        
        Args:
            m_code: M language code to analyze
            all_connections: All available connections for reference validation
            
        Returns:
            Set of dependency names
        """
        dependencies = set()
        connection_names = {conn.name for conn in all_connections}
        
        # Clean the code for better pattern matching
        cleaned_code = self._clean_m_code(m_code)
        
        # Extract query references using various patterns
        for pattern in self._query_reference_patterns:
            matches = pattern.findall(cleaned_code)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle tuple matches from complex patterns
                    for item in match:
                        if item and self._is_valid_reference(item, connection_names):
                            dependencies.add(item)
                else:
                    if match and self._is_valid_reference(match, connection_names):
                        dependencies.add(match)
        
        # Extract specific function-based references
        dependencies.update(self._extract_table_nested_value_references(cleaned_code, connection_names))
        dependencies.update(self._extract_navigation_references(cleaned_code, connection_names))
        
        return dependencies
    
    def _clean_m_code(self, m_code: str) -> str:
        """
        Clean M code for better pattern matching.
        
        Args:
            m_code: Raw M code
            
        Returns:
            Cleaned M code
        """
        # Remove comments
        code = re.sub(r'//.*$', '', m_code, flags=re.MULTILINE)
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        
        # Remove string literals to avoid false matches
        code = re.sub(r'"[^"]*"', '""', code)
        
        # Normalize whitespace
        code = re.sub(r'\s+', ' ', code)
        
        return code
    
    def _is_valid_reference(self, name: str, connection_names: Set[str]) -> bool:
        """
        Check if a name is a valid query reference.
        
        Args:
            name: Potential reference name
            connection_names: Set of valid connection names
            
        Returns:
            True if valid reference
        """
        # Skip if it's a keyword
        if name.lower() in self._m_keywords:
            return False
        
        # Skip if it's too short or contains invalid characters
        if len(name) < 2 or not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
            return False
        
        # Must be in the list of known connections
        return name in connection_names
    
    def _extract_table_nested_value_references(self, m_code: str, connection_names: Set[str]) -> Set[str]:
        """Extract references from Table.NestedValue calls."""
        references = set()
        pattern = re.compile(r'Table\.NestedValue\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)', re.IGNORECASE)
        
        for match in pattern.finditer(m_code):
            ref = match.group(1)
            if self._is_valid_reference(ref, connection_names):
                references.add(ref)
        
        return references
    
    def _extract_navigation_references(self, m_code: str, connection_names: Set[str]) -> Set[str]:
        """Extract references from navigation syntax."""
        references = set()
        pattern = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\[', re.MULTILINE)
        
        for match in pattern.finditer(m_code):
            ref = match.group(1)
            if self._is_valid_reference(ref, connection_names):
                references.add(ref)
        
        return references
    
    def _analyze_graph_structure(self, graph: DependencyGraph, nodes: Dict[str, EnhancedDependencyNode]) -> None:
        """
        Analyze the structure of the dependency graph.
        
        Args:
            graph: Dependency graph to analyze
            nodes: Dictionary of dependency nodes
        """
        # Convert to NetworkX graph for advanced analysis
        nx_graph = nx.DiGraph()
        
        for edge in graph.edges:
            nx_graph.add_edge(edge.source_query, edge.target_query)
        
        # Calculate various graph metrics
        if nx_graph.nodes():
            # Strongly connected components (for cycle detection)
            sccs = list(nx.strongly_connected_components(nx_graph))
            
            # Mark nodes that are in cycles
            for scc in sccs:
                if len(scc) > 1:  # Cycle detected
                    cycle_id = f"cycle_{hash(frozenset(scc))}"
                    for node_name in scc:
                        if node_name in nodes:
                            nodes[node_name].in_cycle = True
                            nodes[node_name].cycle_id = cycle_id
    
    def _detect_circular_dependencies(
        self,
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode]
    ) -> List[List[str]]:
        """
        Detect circular dependencies in the graph.
        
        Args:
            graph: Dependency graph
            nodes: Dictionary of dependency nodes
            
        Returns:
            List of cycles, where each cycle is a list of query names
        """
        cycles = []
        visited = set()
        rec_stack = set()
        
        def dfs_cycle_detection(node_name: str, path: List[str]) -> None:
            if node_name in rec_stack:
                # Found a cycle
                cycle_start = path.index(node_name)
                cycle = path[cycle_start:] + [node_name]
                cycles.append(cycle)
                return
            
            if node_name in visited:
                return
            
            visited.add(node_name)
            rec_stack.add(node_name)
            path.append(node_name)
            
            # Visit all dependencies
            if node_name in nodes:
                for dep in nodes[node_name].dependencies:
                    if dep in nodes:
                        dfs_cycle_detection(dep, path.copy())
            
            rec_stack.remove(node_name)
        
        # Check each node for cycles
        for node_name in nodes:
            if node_name not in visited:
                dfs_cycle_detection(node_name, [])
        
        return cycles
    
    def _calculate_depth_levels(self, graph: DependencyGraph, nodes: Dict[str, EnhancedDependencyNode]) -> None:
        """
        Calculate depth levels for each node in the graph.
        
        Args:
            graph: Dependency graph
            nodes: Dictionary of dependency nodes
        """
        # Find nodes with no dependencies (root nodes)
        root_nodes = [name for name, node in nodes.items() if not node.dependencies]
        
        # BFS to calculate depth levels
        queue = deque([(name, 0) for name in root_nodes])
        visited = set()
        
        while queue:
            node_name, depth = queue.popleft()
            
            if node_name in visited:
                continue
            
            visited.add(node_name)
            
            if node_name in nodes:
                nodes[node_name].depth_level = depth
                graph.depth_levels[node_name] = depth
                
                # Add dependents to queue with increased depth
                for dependent in nodes[node_name].dependents:
                    if dependent not in visited:
                        queue.append((dependent, depth + 1))
    
    def _identify_root_and_leaf_queries(self, graph: DependencyGraph, nodes: Dict[str, EnhancedDependencyNode]) -> None:
        """
        Identify root and leaf queries in the graph.
        
        Args:
            graph: Dependency graph
            nodes: Dictionary of dependency nodes
        """
        for node_name, node in nodes.items():
            # Root queries have no dependencies
            if not node.dependencies:
                node.is_root = True
                graph.root_queries.append(node_name)
            
            # Leaf queries have no dependents
            if not node.dependents:
                node.is_leaf = True
                graph.leaf_queries.append(node_name)
    
    async def analyze_parameter_dependencies(
        self, 
        connections: List[PowerQueryConnection]
    ) -> Dict[str, List[str]]:
        """
        Analyze parameter dependencies across queries.
        
        Args:
            connections: List of Power Query connections
            
        Returns:
            Dictionary mapping query names to their parameter dependencies
        """
        try:
            parameter_deps = {}
            
            for connection in connections:
                params = self._extract_parameters(connection.m_code_raw)
                parameter_deps[connection.name] = params
            
            logger.debug(
                "Parameter dependency analysis completed",
                total_queries=len(connections),
                queries_with_params=len([q for q, p in parameter_deps.items() if p])
            )
            
            return parameter_deps
            
        except Exception as e:
            logger.error("Parameter dependency analysis failed", error=str(e))
            raise DependencyAnalysisError(f"Parameter dependency analysis failed: {e}")
    
    def _extract_parameters(self, m_code: str) -> List[str]:
        """
        Extract parameter references from M code.
        
        Args:
            m_code: M language code
            
        Returns:
            List of parameter names
        """
        parameters = []
        
        for pattern in self._parameter_patterns:
            matches = pattern.findall(m_code)
            parameters.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_params = []
        for param in parameters:
            if param not in seen:
                seen.add(param)
                unique_params.append(param)
        
        return unique_params
    
    async def analyze_external_dependencies(
        self, 
        connections: List[PowerQueryConnection]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Analyze external data source dependencies.
        
        Args:
            connections: List of Power Query connections
            
        Returns:
            Dictionary mapping query names to their external dependencies
        """
        try:
            external_deps = {}
            
            for connection in connections:
                deps = self._extract_external_dependencies(connection.m_code_raw)
                if deps:
                    external_deps[connection.name] = deps
            
            logger.debug(
                "External dependency analysis completed",
                total_queries=len(connections),
                queries_with_external_deps=len(external_deps)
            )
            
            return external_deps
            
        except Exception as e:
            logger.error("External dependency analysis failed", error=str(e))
            raise DependencyAnalysisError(f"External dependency analysis failed: {e}")
    
    def _extract_external_dependencies(self, m_code: str) -> List[Dict[str, Any]]:
        """
        Extract external data source dependencies from M code.
        
        Args:
            m_code: M language code
            
        Returns:
            List of external dependency information
        """
        dependencies = []
        
        # Map patterns to source types
        source_patterns = {
            'Excel': re.compile(r'Excel\.Workbook\s*\(\s*([^)]+)\)', re.IGNORECASE),
            'CSV': re.compile(r'Csv\.Document\s*\(\s*([^)]+)\)', re.IGNORECASE),
            'JSON': re.compile(r'Json\.Document\s*\(\s*([^)]+)\)', re.IGNORECASE),
            'Web': re.compile(r'Web\.Contents\s*\(\s*([^)]+)\)', re.IGNORECASE),
            'SQL Server': re.compile(r'Sql\.Database\s*\(\s*([^,)]+)', re.IGNORECASE),
            'OData': re.compile(r'OData\.Feed\s*\(\s*([^,)]+)', re.IGNORECASE),
            'Oracle': re.compile(r'Oracle\.Database\s*\(\s*([^,)]+)', re.IGNORECASE),
            'MySQL': re.compile(r'MySql\.Database\s*\(\s*([^,)]+)', re.IGNORECASE),
            'PostgreSQL': re.compile(r'PostgreSQL\.Database\s*\(\s*([^,)]+)', re.IGNORECASE),
            'Folder': re.compile(r'Folder\.Contents\s*\(\s*([^)]+)\)', re.IGNORECASE),
            'File': re.compile(r'File\.Contents\s*\(\s*([^)]+)\)', re.IGNORECASE),
        }
        
        for source_type, pattern in source_patterns.items():
            matches = pattern.findall(m_code)
            for match in matches:
                # Clean up the match (remove quotes, etc.)
                source_path = match.strip().strip('"\'')
                
                dependencies.append({
                    'type': source_type,
                    'source': source_path,
                    'security_risk': source_type in ['Web', 'SQL Server', 'Oracle', 'MySQL', 'PostgreSQL'],
                    'file_system_access': source_type in ['Excel', 'CSV', 'JSON', 'Folder', 'File']
                })
        
        return dependencies
    
    def get_dependency_impact_analysis(
        self, 
        graph: DependencyGraph, 
        query_name: str
    ) -> Dict[str, Any]:
        """
        Analyze the impact of changes to a specific query.
        
        Args:
            graph: Dependency graph
            query_name: Name of the query to analyze
            
        Returns:
            Dictionary with impact analysis results
        """
        try:
            # Find all queries that depend on this query (directly or indirectly)
            affected_queries = self._find_downstream_dependencies(graph, query_name)
            
            # Find all queries this query depends on (directly or indirectly)
            upstream_queries = self._find_upstream_dependencies(graph, query_name)
            
            # Calculate impact metrics
            impact_analysis = {
                'query_name': query_name,
                'direct_dependents': len([
                    edge for edge in graph.edges 
                    if edge.target_query == query_name
                ]),
                'total_affected_queries': len(affected_queries),
                'affected_queries': list(affected_queries),
                'upstream_dependencies': len(upstream_queries),
                'upstream_queries': list(upstream_queries),
                'is_critical': len(affected_queries) > 5,  # Arbitrary threshold
                'risk_level': self._calculate_risk_level(len(affected_queries), len(upstream_queries))
            }
            
            return impact_analysis
            
        except Exception as e:
            logger.error("Impact analysis failed", query_name=query_name, error=str(e))
            raise DependencyAnalysisError(f"Impact analysis failed for {query_name}: {e}")
    
    def _find_downstream_dependencies(self, graph: DependencyGraph, query_name: str) -> Set[str]:
        """Find all queries that depend on the given query."""
        downstream = set()
        queue = deque([query_name])
        visited = set()
        
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            
            visited.add(current)
            
            # Find all queries that depend on current
            for edge in graph.edges:
                if edge.target_query == current and edge.source_query not in visited:
                    downstream.add(edge.source_query)
                    queue.append(edge.source_query)
        
        return downstream
    
    def _find_upstream_dependencies(self, graph: DependencyGraph, query_name: str) -> Set[str]:
        """Find all queries that the given query depends on."""
        upstream = set()
        queue = deque([query_name])
        visited = set()
        
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            
            visited.add(current)
            
            # Find all queries that current depends on
            for edge in graph.edges:
                if edge.source_query == current and edge.target_query not in visited:
                    upstream.add(edge.target_query)
                    queue.append(edge.target_query)
        
        return upstream
    
    def _calculate_risk_level(self, affected_count: int, upstream_count: int) -> str:
        """Calculate risk level based on dependency counts."""
        total_impact = affected_count + upstream_count * 0.5
        
        if total_impact > 10:
            return "high"
        elif total_impact > 5:
            return "medium"
        else:
            return "low"