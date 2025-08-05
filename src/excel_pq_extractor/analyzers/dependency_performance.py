"""
Performance optimization module for dependency analysis.

This module provides performance enhancements and caching strategies
for the comprehensive dependency analyzer to handle large-scale
Power Query workbooks efficiently.
"""

import asyncio
import time
import hashlib
from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import pickle
import json

import structlog

from ..core.exceptions import DependencyAnalysisError
from ..core.models import PowerQueryConnection, DependencyGraph
from ..utils.config import ConfigurationManager
from ..utils.cache import CacheManager
from ..utils.logging import get_logger
from .dependency_analyzer import EnhancedDependencyNode, DependencyEdge


logger = get_logger(__name__)


@dataclass
class PerformanceMetrics:
    """Performance metrics for dependency analysis operations."""
    operation_name: str
    start_time: float
    end_time: Optional[float] = None
    duration: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    cache_hits: int = 0
    cache_misses: int = 0
    items_processed: int = 0
    
    def finish(self) -> None:
        """Mark operation as finished and calculate duration."""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time


@dataclass
class CacheEntry:
    """Cache entry for dependency analysis results."""
    key: str
    data: Any
    timestamp: float
    access_count: int = 0
    size_bytes: int = 0
    
    def __post_init__(self):
        """Calculate entry size after initialization."""
        try:
            self.size_bytes = len(pickle.dumps(self.data))
        except:
            self.size_bytes = 0


class DependencyAnalysisCache:
    """Specialized cache for dependency analysis operations."""
    
    def __init__(self, max_size_mb: int = 100, ttl_seconds: int = 3600):
        """
        Initialize dependency analysis cache.
        
        Args:
            max_size_mb: Maximum cache size in megabytes
            ttl_seconds: Time to live for cache entries in seconds
        """
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, CacheEntry] = {}
        self._access_order: List[str] = []
        self._current_size_bytes = 0
    
    def _generate_key(self, prefix: str, data: Any) -> str:
        """Generate cache key from data."""
        try:
            if isinstance(data, str):
                content = data
            elif isinstance(data, (list, dict)):
                content = json.dumps(data, sort_keys=True)
            else:
                content = str(data)
            
            hash_obj = hashlib.sha256(content.encode())
            return f"{prefix}:{hash_obj.hexdigest()[:16]}"
        except Exception:
            return f"{prefix}:{hash(str(data))}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache."""
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        
        # Check TTL
        if time.time() - entry.timestamp > self.ttl_seconds:
            self._remove_entry(key)
            return None
        
        # Update access
        entry.access_count += 1
        self._update_access_order(key)
        
        return entry.data
    
    def put(self, key: str, data: Any) -> None:
        """Put item in cache."""
        # Remove existing entry if present
        if key in self._cache:
            self._remove_entry(key)
        
        # Create new entry
        entry = CacheEntry(
            key=key,
            data=data,
            timestamp=time.time()
        )
        
        # Check if we need to make space
        while (self._current_size_bytes + entry.size_bytes > self.max_size_bytes 
               and self._cache):
            self._evict_lru()
        
        # Add entry
        self._cache[key] = entry
        self._access_order.append(key)
        self._current_size_bytes += entry.size_bytes
    
    def _remove_entry(self, key: str) -> None:
        """Remove entry from cache."""
        if key in self._cache:
            entry = self._cache[key]
            self._current_size_bytes -= entry.size_bytes
            del self._cache[key]
            
            if key in self._access_order:
                self._access_order.remove(key)
    
    def _evict_lru(self) -> None:
        """Evict least recently used entry."""
        if self._access_order:
            lru_key = self._access_order[0]
            self._remove_entry(lru_key)
    
    def _update_access_order(self, key: str) -> None:
        """Update access order for LRU tracking."""
        if key in self._access_order:
            self._access_order.remove(key)
        self._access_order.append(key)
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
        self._access_order.clear()
        self._current_size_bytes = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            'entries': len(self._cache),
            'size_mb': self._current_size_bytes / (1024 * 1024),
            'max_size_mb': self.max_size_bytes / (1024 * 1024),
            'utilization': self._current_size_bytes / self.max_size_bytes if self.max_size_bytes > 0 else 0
        }


class PerformanceOptimizer:
    """Performance optimizer for dependency analysis."""
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize performance optimizer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.cache = DependencyAnalysisCache()
        self.metrics: List[PerformanceMetrics] = []
        self._batch_size = 50
        self._parallel_threshold = 100
    
    def start_operation(self, operation_name: str) -> PerformanceMetrics:
        """Start tracking a performance operation."""
        metrics = PerformanceMetrics(
            operation_name=operation_name,
            start_time=time.time()
        )
        self.metrics.append(metrics)
        return metrics
    
    def cache_dependency_analysis(
        self, 
        connection: PowerQueryConnection,
        dependencies: List[DependencyEdge]
    ) -> None:
        """Cache dependency analysis results."""
        key = self.cache._generate_key("deps", connection.m_code_raw)
        self.cache.put(key, dependencies)
    
    def get_cached_dependencies(
        self, 
        connection: PowerQueryConnection
    ) -> Optional[List[DependencyEdge]]:
        """Get cached dependency analysis results."""
        key = self.cache._generate_key("deps", connection.m_code_raw)
        return self.cache.get(key)
    
    def cache_node_metrics(
        self, 
        connection: PowerQueryConnection,
        node: EnhancedDependencyNode
    ) -> None:
        """Cache node metrics calculation results."""
        key = self.cache._generate_key("metrics", connection.m_code_raw)
        metrics_data = {
            'complexity_score': node.complexity_score,
            'performance_impact': node.performance_impact,
            'health_score': node.health_score,
            'data_sources': list(node.data_sources),
            'functions_used': list(node.functions_used),
            'parameters': list(node.parameters)
        }
        self.cache.put(key, metrics_data)
    
    def get_cached_node_metrics(
        self, 
        connection: PowerQueryConnection
    ) -> Optional[Dict[str, Any]]:
        """Get cached node metrics."""
        key = self.cache._generate_key("metrics", connection.m_code_raw)
        return self.cache.get(key)
    
    def should_use_parallel_processing(self, item_count: int) -> bool:
        """Determine if parallel processing should be used."""
        return item_count >= self._parallel_threshold
    
    def get_optimal_batch_size(self, total_items: int) -> int:
        """Get optimal batch size for processing."""
        if total_items <= self._batch_size:
            return total_items
        
        # Calculate optimal batch size based on total items
        optimal_batches = max(1, total_items // (self._batch_size * 2))
        return max(self._batch_size, total_items // optimal_batches)
    
    async def process_in_batches(
        self, 
        items: List[Any], 
        processor_func: callable,
        batch_size: Optional[int] = None
    ) -> List[Any]:
        """Process items in optimized batches."""
        if not items:
            return []
        
        if batch_size is None:
            batch_size = self.get_optimal_batch_size(len(items))
        
        results = []
        
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            
            if asyncio.iscoroutinefunction(processor_func):
                batch_results = await processor_func(batch)
            else:
                batch_results = processor_func(batch)
            
            if isinstance(batch_results, list):
                results.extend(batch_results)
            else:
                results.append(batch_results)
            
            # Allow other tasks to run
            await asyncio.sleep(0)
        
        return results
    
    def optimize_graph_analysis(self, graph: DependencyGraph) -> Dict[str, Any]:
        """Optimize graph analysis based on structure."""
        node_count = len(graph.nodes)
        edge_count = len(graph.edges)
        
        # Calculate graph density
        max_edges = node_count * (node_count - 1)
        density = edge_count / max_edges if max_edges > 0 else 0
        
        # Determine optimization strategy
        strategy = {
            'use_parallel': node_count > self._parallel_threshold,
            'batch_size': self.get_optimal_batch_size(node_count),
            'cache_intermediate': density > 0.1,  # Cache for dense graphs
            'use_approximation': node_count > 1000,  # Use approximation for very large graphs
            'memory_optimization': node_count > 500
        }
        
        return strategy
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance analysis summary."""
        if not self.metrics:
            return {}
        
        completed_metrics = [m for m in self.metrics if m.duration is not None]
        
        if not completed_metrics:
            return {}
        
        total_time = sum(m.duration for m in completed_metrics)
        avg_time = total_time / len(completed_metrics)
        
        operation_stats = defaultdict(list)
        for metric in completed_metrics:
            operation_stats[metric.operation_name].append(metric.duration)
        
        operation_summary = {}
        for op_name, durations in operation_stats.items():
            operation_summary[op_name] = {
                'count': len(durations),
                'total_time': sum(durations),
                'avg_time': sum(durations) / len(durations),
                'min_time': min(durations),
                'max_time': max(durations)
            }
        
        return {
            'total_operations': len(completed_metrics),
            'total_time': total_time,
            'average_time': avg_time,
            'cache_stats': self.cache.get_stats(),
            'operation_breakdown': operation_summary
        }
    
    def clear_metrics(self) -> None:
        """Clear performance metrics."""
        self.metrics.clear()
    
    def clear_cache(self) -> None:
        """Clear performance cache."""
        self.cache.clear()


class IncrementalAnalyzer:
    """Incremental dependency analyzer for handling updates efficiently."""
    
    def __init__(self, performance_optimizer: PerformanceOptimizer):
        """
        Initialize incremental analyzer.
        
        Args:
            performance_optimizer: Performance optimizer instance
        """
        self.optimizer = performance_optimizer
        self._previous_graph: Optional[DependencyGraph] = None
        self._previous_nodes: Optional[Dict[str, EnhancedDependencyNode]] = None
        self._connection_hashes: Dict[str, str] = {}
    
    def _calculate_connection_hash(self, connection: PowerQueryConnection) -> str:
        """Calculate hash for a connection to detect changes."""
        content = f"{connection.name}:{connection.m_code_raw}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def detect_changes(
        self, 
        connections: List[PowerQueryConnection]
    ) -> Tuple[List[PowerQueryConnection], List[str], List[str]]:
        """
        Detect changes in connections since last analysis.
        
        Returns:
            Tuple of (changed_connections, added_connections, removed_connections)
        """
        current_hashes = {
            conn.name: self._calculate_connection_hash(conn) 
            for conn in connections
        }
        
        current_names = set(current_hashes.keys())
        previous_names = set(self._connection_hashes.keys())
        
        # Find added and removed connections
        added = list(current_names - previous_names)
        removed = list(previous_names - current_names)
        
        # Find changed connections
        changed_connections = []
        for conn in connections:
            if (conn.name in self._connection_hashes and 
                current_hashes[conn.name] != self._connection_hashes[conn.name]):
                changed_connections.append(conn)
        
        return changed_connections, added, removed
    
    async def incremental_update(
        self,
        connections: List[PowerQueryConnection],
        analyzer: 'ComprehensiveDependencyAnalyzer'
    ) -> Tuple[DependencyGraph, Dict[str, EnhancedDependencyNode]]:
        """
        Perform incremental update of dependency analysis.
        
        Args:
            connections: Current list of connections
            analyzer: Dependency analyzer instance
            
        Returns:
            Updated graph and nodes
        """
        if self._previous_graph is None or self._previous_nodes is None:
            # First run - do full analysis
            graph, nodes = await analyzer.analyze_comprehensive_dependencies(connections)
            self._previous_graph = graph
            self._previous_nodes = nodes
            self._update_connection_hashes(connections)
            return graph, nodes
        
        # Detect changes
        changed_connections, added_names, removed_names = self.detect_changes(connections)
        
        if not changed_connections and not added_names and not removed_names:
            # No changes - return cached results
            logger.info("No changes detected, returning cached dependency analysis")
            return self._previous_graph, self._previous_nodes
        
        logger.info(
            "Incremental dependency update",
            changed=len(changed_connections),
            added=len(added_names),
            removed=len(removed_names)
        )
        
        # Start with previous results
        graph = self._previous_graph
        nodes = dict(self._previous_nodes)
        
        # Remove deleted connections
        for removed_name in removed_names:
            if removed_name in nodes:
                del nodes[removed_name]
            
            # Remove from graph
            graph.nodes = [n for n in graph.nodes if n != removed_name]
            graph.edges = [e for e in graph.edges 
                          if e.source_query != removed_name and e.target_query != removed_name]
        
        # Process changed and added connections
        connections_to_process = changed_connections + [
            conn for conn in connections if conn.name in added_names
        ]
        
        if connections_to_process:
            # Re-analyze affected connections
            await self._update_affected_connections(
                connections_to_process, connections, graph, nodes, analyzer
            )
        
        # Update caches
        self._previous_graph = graph
        self._previous_nodes = nodes
        self._update_connection_hashes(connections)
        
        return graph, nodes
    
    async def _update_affected_connections(
        self,
        affected_connections: List[PowerQueryConnection],
        all_connections: List[PowerQueryConnection],
        graph: DependencyGraph,
        nodes: Dict[str, EnhancedDependencyNode],
        analyzer: 'ComprehensiveDependencyAnalyzer'
    ) -> None:
        """Update analysis for affected connections."""
        # Remove existing edges for affected connections
        affected_names = {conn.name for conn in affected_connections}
        graph.edges = [e for e in graph.edges if e.source_query not in affected_names]
        
        # Re-analyze affected connections
        for connection in affected_connections:
            # Update or create node
            if connection.name in nodes:
                node = nodes[connection.name]
            else:
                node = EnhancedDependencyNode(
                    query_id=connection.connection_id,
                    query_name=connection.name,
                    query_type=connection.connection_type
                )
                nodes[connection.name] = node
                graph.add_node(connection.name)
            
            # Update node metadata
            node.data_sources = analyzer._extract_data_sources(connection.m_code_raw)
            node.parameters = set(analyzer._extract_parameters(connection.m_code_raw))
            node.functions_used = analyzer._extract_functions_used(connection.m_code_raw)
            node.complexity_score = analyzer._calculate_complexity_score(connection.m_code_raw)
            
            # Re-extract dependencies
            dependencies = analyzer._analyze_single_connection_dependencies(
                connection, {conn.name for conn in all_connections}
            )
            
            # Update dependencies
            node.dependencies.clear()
            for dep_type, edges in dependencies.items():
                for edge in edges:
                    node.dependencies.add(edge.target_query)
                    graph.add_edge(edge.source_query, edge.target_query, edge.dependency_type.value)
        
        # Update reverse dependencies
        for node in nodes.values():
            node.dependents.clear()
        
        for edge in graph.edges:
            if edge.target_query in nodes:
                nodes[edge.target_query].dependents.add(edge.source_query)
    
    def _update_connection_hashes(self, connections: List[PowerQueryConnection]) -> None:
        """Update stored connection hashes."""
        self._connection_hashes = {
            conn.name: self._calculate_connection_hash(conn)
            for conn in connections
        }
    
    def clear_cache(self) -> None:
        """Clear incremental analysis cache."""
        self._previous_graph = None
        self._previous_nodes = None
        self._connection_hashes.clear()