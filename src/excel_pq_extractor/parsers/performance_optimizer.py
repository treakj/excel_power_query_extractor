"""
Performance optimizer for M language parsing and analysis.

This module provides performance optimizations for M language parsing,
including caching, parallel processing, memory management, and
incremental parsing capabilities.
"""

import asyncio
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from functools import lru_cache, wraps
from typing import Dict, List, Optional, Any, Callable, Union
import weakref
import gc
import psutil

import structlog

from ..core.exceptions import ParsingError, MemoryError, TimeoutError
from ..core.models import MCodeAST, PowerQueryConnection
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.cache import CacheManager
from ..utils.memory import MemoryManager


logger = get_logger(__name__)


class PerformanceMetrics:
    """Performance metrics tracking."""
    
    def __init__(self):
        self.parse_times: List[float] = []
        self.memory_usage: List[float] = []
        self.cache_hits = 0
        self.cache_misses = 0
        self.total_operations = 0
        self.failed_operations = 0
        self.start_time = time.time()
    
    def record_parse_time(self, duration: float) -> None:
        """Record parsing time."""
        self.parse_times.append(duration)
        self.total_operations += 1
    
    def record_memory_usage(self, usage_mb: float) -> None:
        """Record memory usage."""
        self.memory_usage.append(usage_mb)
    
    def record_cache_hit(self) -> None:
        """Record cache hit."""
        self.cache_hits += 1
    
    def record_cache_miss(self) -> None:
        """Record cache miss."""
        self.cache_misses += 1
    
    def record_failure(self) -> None:
        """Record operation failure."""
        self.failed_operations += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get performance statistics."""
        total_time = time.time() - self.start_time
        
        return {
            'total_operations': self.total_operations,
            'failed_operations': self.failed_operations,
            'success_rate': (self.total_operations - self.failed_operations) / max(1, self.total_operations),
            'average_parse_time': sum(self.parse_times) / max(1, len(self.parse_times)),
            'max_parse_time': max(self.parse_times) if self.parse_times else 0,
            'min_parse_time': min(self.parse_times) if self.parse_times else 0,
            'average_memory_usage': sum(self.memory_usage) / max(1, len(self.memory_usage)),
            'max_memory_usage': max(self.memory_usage) if self.memory_usage else 0,
            'cache_hit_rate': self.cache_hits / max(1, self.cache_hits + self.cache_misses),
            'total_cache_operations': self.cache_hits + self.cache_misses,
            'total_runtime': total_time,
            'operations_per_second': self.total_operations / max(1, total_time)
        }


def performance_monitor(func: Callable) -> Callable:
    """Decorator to monitor function performance."""
    @wraps(func)
    async def async_wrapper(self, *args, **kwargs):
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        try:
            result = await func(self, *args, **kwargs)
            
            # Record successful operation
            duration = time.time() - start_time
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            if hasattr(self, '_performance_metrics'):
                self._performance_metrics.record_parse_time(duration)
                self._performance_metrics.record_memory_usage(end_memory)
            
            logger.debug(
                "Performance metrics",
                function=func.__name__,
                duration=duration,
                memory_delta=end_memory - start_memory,
                memory_current=end_memory
            )
            
            return result
            
        except Exception as e:
            if hasattr(self, '_performance_metrics'):
                self._performance_metrics.record_failure()
            raise
    
    @wraps(func)
    def sync_wrapper(self, *args, **kwargs):
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        try:
            result = func(self, *args, **kwargs)
            
            # Record successful operation
            duration = time.time() - start_time
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            if hasattr(self, '_performance_metrics'):
                self._performance_metrics.record_parse_time(duration)
                self._performance_metrics.record_memory_usage(end_memory)
            
            return result
            
        except Exception as e:
            if hasattr(self, '_performance_metrics'):
                self._performance_metrics.record_failure()
            raise
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper


class ParseCache:
    """Intelligent caching system for parsed M code."""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 3600):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._access_times: Dict[str, float] = {}
        self._weak_refs: weakref.WeakValueDictionary = weakref.WeakValueDictionary()
    
    def _generate_key(self, m_code: str, connection_id: str) -> str:
        """Generate cache key from M code and connection ID."""
        content = f"{connection_id}:{m_code}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def get(self, m_code: str, connection_id: str) -> Optional[MCodeAST]:
        """Get cached AST if available and valid."""
        key = self._generate_key(m_code, connection_id)
        
        if key not in self._cache:
            return None
        
        # Check TTL
        current_time = time.time()
        if current_time - self._cache[key]['timestamp'] > self.ttl_seconds:
            self._evict(key)
            return None
        
        # Update access time
        self._access_times[key] = current_time
        
        return self._cache[key]['ast']
    
    def put(self, m_code: str, connection_id: str, ast: MCodeAST) -> None:
        """Cache parsed AST."""
        key = self._generate_key(m_code, connection_id)
        current_time = time.time()
        
        # Evict if cache is full
        if len(self._cache) >= self.max_size:
            self._evict_lru()
        
        self._cache[key] = {
            'ast': ast,
            'timestamp': current_time,
            'size': len(m_code)
        }
        self._access_times[key] = current_time
    
    def _evict(self, key: str) -> None:
        """Evict specific cache entry."""
        if key in self._cache:
            del self._cache[key]
        if key in self._access_times:
            del self._access_times[key]
    
    def _evict_lru(self) -> None:
        """Evict least recently used entry."""
        if not self._access_times:
            return
        
        lru_key = min(self._access_times.keys(), key=lambda k: self._access_times[k])
        self._evict(lru_key)
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
        self._access_times.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_size = sum(entry['size'] for entry in self._cache.values())
        
        return {
            'entries': len(self._cache),
            'max_size': self.max_size,
            'total_code_size': total_size,
            'average_entry_size': total_size / max(1, len(self._cache)),
            'ttl_seconds': self.ttl_seconds
        }


class ChunkedParser:
    """Parser that handles large M code files by chunking."""
    
    def __init__(self, chunk_size: int = 50000):  # 50KB chunks
        self.chunk_size = chunk_size
    
    def should_chunk(self, m_code: str) -> bool:
        """Determine if code should be chunked."""
        return len(m_code) > self.chunk_size
    
    def create_chunks(self, m_code: str) -> List[str]:
        """Create logical chunks from M code."""
        if not self.should_chunk(m_code):
            return [m_code]
        
        chunks = []
        lines = m_code.split('\n')
        current_chunk = []
        current_size = 0
        
        for line in lines:
            line_size = len(line) + 1  # +1 for newline
            
            # If adding this line would exceed chunk size, start new chunk
            if current_size + line_size > self.chunk_size and current_chunk:
                chunks.append('\n'.join(current_chunk))
                current_chunk = [line]
                current_size = line_size
            else:
                current_chunk.append(line)
                current_size += line_size
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('\n'.join(current_chunk))
        
        return chunks
    
    async def parse_chunks(
        self, 
        chunks: List[str], 
        parser_func: Callable,
        connection_id: str
    ) -> List[MCodeAST]:
        """Parse chunks in parallel."""
        tasks = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{connection_id}_chunk_{i}"
            task = asyncio.create_task(parser_func(chunk, chunk_id))
            tasks.append(task)
        
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    def merge_asts(self, chunk_asts: List[MCodeAST], original_connection_id: str) -> MCodeAST:
        """Merge multiple ASTs from chunks into a single AST."""
        if not chunk_asts:
            return MCodeAST(
                connection_id=original_connection_id,
                raw_code="",
                parsed_tree={},
                variables=[],
                functions_used=[],
                data_sources=[],
                parameters=[],
                steps=[]
            )
        
        # Filter out exceptions
        valid_asts = [ast for ast in chunk_asts if isinstance(ast, MCodeAST)]
        
        if not valid_asts:
            raise ParsingError("All chunks failed to parse")
        
        # Merge all components
        merged_ast = MCodeAST(
            connection_id=original_connection_id,
            raw_code='\n'.join(ast.raw_code for ast in valid_asts),
            parsed_tree={'chunks': [ast.parsed_tree for ast in valid_asts]},
            variables=list(set().union(*(ast.variables for ast in valid_asts))),
            functions_used=list(set().union(*(ast.functions_used for ast in valid_asts))),
            data_sources=list(set().union(*(ast.data_sources for ast in valid_asts))),
            parameters=list(set().union(*(ast.parameters for ast in valid_asts))),
            steps=[]
        )
        
        # Merge steps while preserving order
        for ast in valid_asts:
            merged_ast.steps.extend(ast.steps)
        
        return merged_ast


class PerformanceOptimizer:
    """Main performance optimizer for M language parsing."""
    
    def __init__(self, config_manager: ConfigurationManager):
        self.config = config_manager
        self._performance_metrics = PerformanceMetrics()
        self._parse_cache = ParseCache()
        self._chunked_parser = ChunkedParser()
        self._memory_manager = MemoryManager()
        self._thread_pool = ThreadPoolExecutor(max_workers=4)
        self._process_pool = ProcessPoolExecutor(max_workers=2)
        
        # Performance settings
        self.max_memory_mb = getattr(config_manager, 'max_memory_mb', 1024)
        self.max_parse_time_seconds = getattr(config_manager, 'max_parse_time_seconds', 30)
        self.enable_parallel_processing = getattr(config_manager, 'enable_parallel_processing', True)
        self.enable_caching = getattr(config_manager, 'enable_caching', True)
        self.enable_chunking = getattr(config_manager, 'enable_chunking', True)
    
    @performance_monitor
    async def optimized_parse(
        self, 
        m_code: str, 
        connection_id: str,
        parser_func: Callable
    ) -> MCodeAST:
        """
        Parse M code with performance optimizations.
        
        Args:
            m_code: M language code to parse
            connection_id: Connection identifier
            parser_func: Original parser function
            
        Returns:
            Parsed MCodeAST
            
        Raises:
            ParsingError: If parsing fails
            MemoryError: If memory limits exceeded
            TimeoutError: If parsing takes too long
        """
        # Check memory before starting
        await self._check_memory_limits()
        
        # Try cache first
        if self.enable_caching:
            cached_ast = self._parse_cache.get(m_code, connection_id)
            if cached_ast:
                self._performance_metrics.record_cache_hit()
                logger.debug("Cache hit for M code parsing", connection_id=connection_id)
                return cached_ast
            else:
                self._performance_metrics.record_cache_miss()
        
        # Set up timeout
        start_time = time.time()
        
        try:
            # Determine parsing strategy
            if self.enable_chunking and self._chunked_parser.should_chunk(m_code):
                ast = await self._parse_with_chunking(m_code, connection_id, parser_func)
            else:
                ast = await self._parse_with_timeout(m_code, connection_id, parser_func)
            
            # Cache result
            if self.enable_caching:
                self._parse_cache.put(m_code, connection_id, ast)
            
            # Check parsing time
            parse_time = time.time() - start_time
            if parse_time > self.max_parse_time_seconds:
                logger.warning(
                    "Parsing exceeded time limit",
                    connection_id=connection_id,
                    parse_time=parse_time,
                    limit=self.max_parse_time_seconds
                )
            
            return ast
            
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Parsing timed out after {self.max_parse_time_seconds} seconds",
                operation="parse_m_code",
                timeout_seconds=self.max_parse_time_seconds
            )
        except MemoryError as e:
            raise e
        except Exception as e:
            logger.error("Optimized parsing failed", connection_id=connection_id, error=str(e))
            raise ParsingError(f"Optimized parsing failed: {e}")
    
    async def _parse_with_chunking(
        self,
        m_code: str,
        connection_id: str,
        parser_func: Callable
    ) -> MCodeAST:
        """Parse large M code using chunking strategy."""
        logger.debug("Using chunking strategy for large M code", connection_id=connection_id)
        
        chunks = self._chunked_parser.create_chunks(m_code)
        chunk_asts = await self._chunked_parser.parse_chunks(chunks, parser_func, connection_id)
        
        return self._chunked_parser.merge_asts(chunk_asts, connection_id)
    
    async def _parse_with_timeout(
        self,
        m_code: str,
        connection_id: str,
        parser_func: Callable
    ) -> MCodeAST:
        """Parse M code with timeout protection."""
        try:
            return await asyncio.wait_for(
                parser_func(m_code, connection_id),
                timeout=self.max_parse_time_seconds
            )
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Parsing timed out after {self.max_parse_time_seconds} seconds",
                operation="parse_m_code",
                timeout_seconds=self.max_parse_time_seconds
            )
    
    async def _check_memory_limits(self) -> None:
        """Check if memory usage is within limits."""
        current_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        if current_memory > self.max_memory_mb:
            # Try garbage collection
            gc.collect()
            
            # Check again
            current_memory = psutil.Process().memory_info().rss / 1024 / 1024
            
            if current_memory > self.max_memory_mb:
                raise MemoryError(
                    f"Memory usage ({current_memory:.1f} MB) exceeds limit ({self.max_memory_mb} MB)",
                    memory_used_mb=current_memory,
                    memory_limit_mb=self.max_memory_mb
                )
    
    async def batch_parse(
        self,
        connections: List[PowerQueryConnection],
        parser_func: Callable,
        batch_size: int = 10
    ) -> List[MCodeAST]:
        """
        Parse multiple connections in batches for optimal performance.
        
        Args:
            connections: List of connections to parse
            parser_func: Parser function to use
            batch_size: Number of connections to process in parallel
            
        Returns:
            List of parsed ASTs
        """
        results = []
        
        for i in range(0, len(connections), batch_size):
            batch = connections[i:i + batch_size]
            
            # Check memory before each batch
            await self._check_memory_limits()
            
            # Process batch
            batch_tasks = [
                self.optimized_parse(conn.m_code_raw, conn.connection_id, parser_func)
                for conn in batch
            ]
            
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            # Handle results and exceptions
            for j, result in enumerate(batch_results):
                if isinstance(result, Exception):
                    logger.error(
                        "Batch parsing failed for connection",
                        connection_id=batch[j].connection_id,
                        error=str(result)
                    )
                    # Create empty AST for failed parsing
                    failed_ast = MCodeAST(
                        connection_id=batch[j].connection_id,
                        raw_code=batch[j].m_code_raw,
                        parsed_tree={},
                        variables=[],
                        functions_used=[],
                        data_sources=[],
                        parameters=[],
                        steps=[]
                    )
                    results.append(failed_ast)
                else:
                    results.append(result)
            
            # Optional: Force garbage collection between batches
            if i + batch_size < len(connections):
                gc.collect()
        
        return results
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report."""
        stats = self._performance_metrics.get_statistics()
        cache_stats = self._parse_cache.get_stats()
        
        # System metrics
        process = psutil.Process()
        system_stats = {
            'cpu_percent': process.cpu_percent(),
            'memory_mb': process.memory_info().rss / 1024 / 1024,
            'memory_percent': process.memory_percent(),
            'threads': process.num_threads()
        }
        
        return {
            'performance_metrics': stats,
            'cache_statistics': cache_stats,
            'system_metrics': system_stats,
            'configuration': {
                'max_memory_mb': self.max_memory_mb,
                'max_parse_time_seconds': self.max_parse_time_seconds,
                'enable_parallel_processing': self.enable_parallel_processing,
                'enable_caching': self.enable_caching,
                'enable_chunking': self.enable_chunking
            }
        }
    
    def optimize_for_large_files(self) -> None:
        """Optimize settings for large file processing."""
        self.enable_chunking = True
        self.enable_caching = True
        self._chunked_parser.chunk_size = 100000  # 100KB chunks
        self._parse_cache.max_size = 500  # Reduce cache size
        
        logger.info("Optimized settings for large file processing")
    
    def optimize_for_memory_constrained(self) -> None:
        """Optimize settings for memory-constrained environments."""
        self.enable_caching = False  # Disable caching to save memory
        self.enable_chunking = True
        self._chunked_parser.chunk_size = 25000  # Smaller chunks
        self.max_memory_mb = min(self.max_memory_mb, 512)  # Reduce memory limit
        
        # Force garbage collection more frequently
        gc.set_threshold(100, 10, 10)
        
        logger.info("Optimized settings for memory-constrained environment")
    
    def optimize_for_speed(self) -> None:
        """Optimize settings for maximum parsing speed."""
        self.enable_parallel_processing = True
        self.enable_caching = True
        self._parse_cache.max_size = 2000  # Larger cache
        self._parse_cache.ttl_seconds = 7200  # Longer TTL
        
        # Increase thread pool size
        self._thread_pool._max_workers = min(8, psutil.cpu_count())
        
        logger.info("Optimized settings for maximum speed")
    
    async def cleanup(self) -> None:
        """Clean up resources."""
        logger.info("Cleaning up performance optimizer")
        
        self._parse_cache.clear()
        self._thread_pool.shutdown(wait=True)
        self._process_pool.shutdown(wait=True)
        
        # Final garbage collection
        gc.collect()


class ErrorRecoveryParser:
    """Parser with advanced error recovery capabilities."""
    
    def __init__(self, base_parser: Callable):
        self.base_parser = base_parser
        self.recovery_strategies = [
            self._try_remove_comments,
            self._try_fix_common_syntax_errors,
            self._try_partial_parsing,
            self._try_line_by_line_parsing
        ]
    
    async def parse_with_recovery(self, m_code: str, connection_id: str) -> MCodeAST:
        """
        Parse M code with error recovery strategies.
        
        Args:
            m_code: M language code to parse
            connection_id: Connection identifier
            
        Returns:
            Parsed MCodeAST (possibly partial)
            
        Raises:
            ParsingError: If all recovery strategies fail
        """
        # Try normal parsing first
        try:
            return await self.base_parser(m_code, connection_id)
        except Exception as original_error:
            logger.warning(
                "Initial parsing failed, attempting recovery",
                connection_id=connection_id,
                error=str(original_error)
            )
        
        # Try recovery strategies
        for i, strategy in enumerate(self.recovery_strategies):
            try:
                logger.debug(f"Trying recovery strategy {i + 1}", connection_id=connection_id)
                recovered_code = strategy(m_code)
                
                if recovered_code != m_code:  # Only try if code was modified
                    ast = await self.base_parser(recovered_code, connection_id)
                    
                    # Mark as recovered
                    ast.raw_code = m_code  # Keep original code
                    logger.info(
                        f"Successfully recovered using strategy {i + 1}",
                        connection_id=connection_id
                    )
                    return ast
                    
            except Exception as recovery_error:
                logger.debug(
                    f"Recovery strategy {i + 1} failed",
                    connection_id=connection_id,
                    error=str(recovery_error)
                )
                continue
        
        # All recovery strategies failed
        logger.error("All recovery strategies failed", connection_id=connection_id)
        raise ParsingError(f"Parsing failed and recovery unsuccessful: {original_error}")
    
    def _try_remove_comments(self, m_code: str) -> str:
        """Remove comments that might be causing parsing issues."""
        # Remove single-line comments
        code = re.sub(r'//.*$', '', m_code, flags=re.MULTILINE)
        
        # Remove multi-line comments
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        
        return code
    
    def _try_fix_common_syntax_errors(self, m_code: str) -> str:
        """Fix common M language syntax errors."""
        code = m_code
        
        # Fix common quote issues
        code = re.sub(r'"([^"]*)"', r'"\1"', code)  # Normalize quotes
        
        # Fix common bracket issues
        code = re.sub(r'\s*\[\s*([^]]+)\s*\]\s*', r'[\1]', code)  # Normalize brackets
        
        # Fix common comma issues
        code = re.sub(r',\s*,', ',', code)  # Remove double commas
        code = re.sub(r',\s*\)', ')', code)  # Remove trailing commas
        
        return code
    
    def _try_partial_parsing(self, m_code: str) -> str:
        """Try to parse only the main parts of the code."""
        lines = m_code.split('\n')
        
        # Find the main let expression
        let_start = -1
        for i, line in enumerate(lines):
            if line.strip().lower().startswith('let'):
                let_start = i
                break
        
        if let_start >= 0:
            # Try to parse from the let expression onwards
            return '\n'.join(lines[let_start:])
        
        return m_code
    
    def _try_line_by_line_parsing(self, m_code: str) -> str:
        """Try to identify and remove problematic lines."""
        lines = m_code.split('\n')
        good_lines = []
        
        for line in lines:
            # Skip obviously problematic lines
            if (line.strip().startswith('//') or
                line.strip() == '' or
                len(line.strip()) < 3):
                continue
            
            good_lines.append(line)
        
        return '\n'.join(good_lines)