"""
Memory management utilities for Excel Power Query Extractor.

This module provides memory monitoring, management, and optimization features
to ensure the application stays within resource limits during processing.
"""

import asyncio
import gc
import psutil
import time
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional

import structlog

from ..core.exceptions import MemoryError


logger = structlog.get_logger(__name__)


class MemoryStats:
    """Memory usage statistics."""
    
    def __init__(
        self,
        process_memory_mb: float,
        system_memory_mb: float,
        system_available_mb: float,
        memory_percent: float
    ):
        """
        Initialize memory statistics.
        
        Args:
            process_memory_mb: Process memory usage in MB
            system_memory_mb: Total system memory in MB
            system_available_mb: Available system memory in MB
            memory_percent: Memory usage percentage
        """
        self.process_memory_mb = process_memory_mb
        self.system_memory_mb = system_memory_mb
        self.system_available_mb = system_available_mb
        self.memory_percent = memory_percent
        self.timestamp = time.time()


class MemoryManager:
    """
    Memory management and monitoring system.
    
    Provides memory usage monitoring, automatic cleanup, and resource
    management to prevent out-of-memory conditions during processing.
    """
    
    def __init__(self, max_memory_mb: int = 2048):
        """
        Initialize memory manager.
        
        Args:
            max_memory_mb: Maximum allowed memory usage in MB
        """
        self.max_memory_mb = max_memory_mb
        self.max_memory_bytes = max_memory_mb * 1024 * 1024
        
        # Warning and critical thresholds
        self.warning_threshold = 0.8  # 80% of max memory
        self.critical_threshold = 0.9  # 90% of max memory
        
        # Monitoring state
        self._monitoring = False
        self._monitor_task: Optional[asyncio.Task] = None
        self._monitor_interval = 30  # seconds
        
        # Memory pools for object reuse
        self.memory_pools: Dict[str, list] = {}
        
        # Statistics
        self._stats_history: list = []
        self._max_history_size = 100
        
        # Process handle
        self._process = psutil.Process()
    
    async def start_monitoring(self) -> None:
        """Start background memory monitoring."""
        if self._monitoring:
            return
        
        logger.info("Starting memory monitoring", max_memory_mb=self.max_memory_mb)
        
        self._monitoring = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())
    
    async def stop_monitoring(self) -> None:
        """Stop background memory monitoring."""
        if not self._monitoring:
            return
        
        logger.info("Stopping memory monitoring")
        
        self._monitoring = False
        
        if self._monitor_task and not self._monitor_task.done():
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
    
    def get_memory_stats(self) -> MemoryStats:
        """
        Get current memory usage statistics.
        
        Returns:
            MemoryStats object with current usage
        """
        try:
            # Process memory info
            process_info = self._process.memory_info()
            process_memory_bytes = process_info.rss
            process_memory_mb = process_memory_bytes / (1024 * 1024)
            
            # System memory info
            system_memory = psutil.virtual_memory()
            system_memory_mb = system_memory.total / (1024 * 1024)
            system_available_mb = system_memory.available / (1024 * 1024)
            memory_percent = (process_memory_bytes / system_memory.total) * 100
            
            return MemoryStats(
                process_memory_mb=process_memory_mb,
                system_memory_mb=system_memory_mb,
                system_available_mb=system_available_mb,
                memory_percent=memory_percent
            )
            
        except Exception as e:
            logger.error("Failed to get memory stats", error=str(e))
            # Return dummy stats
            return MemoryStats(0, 0, 0, 0)
    
    def check_memory_limits(self) -> None:
        """
        Check if memory usage exceeds limits and take action.
        
        Raises:
            MemoryError: If memory usage exceeds critical threshold
        """
        stats = self.get_memory_stats()
        
        if stats.process_memory_mb > self.max_memory_mb:
            raise MemoryError(
                f"Memory usage ({stats.process_memory_mb:.1f} MB) exceeds limit ({self.max_memory_mb} MB)",
                memory_used_mb=stats.process_memory_mb,
                memory_limit_mb=self.max_memory_mb
            )
        
        # Check warning threshold
        warning_limit = self.max_memory_mb * self.warning_threshold
        if stats.process_memory_mb > warning_limit:
            logger.warning(
                "Memory usage approaching limit",
                current_mb=stats.process_memory_mb,
                limit_mb=self.max_memory_mb,
                threshold="warning"
            )
            
            # Trigger garbage collection
            asyncio.create_task(self._aggressive_cleanup())
        
        # Check critical threshold
        critical_limit = self.max_memory_mb * self.critical_threshold
        if stats.process_memory_mb > critical_limit:
            logger.error(
                "Memory usage at critical level",
                current_mb=stats.process_memory_mb,
                limit_mb=self.max_memory_mb,
                threshold="critical"
            )
            
            # Aggressive cleanup
            asyncio.create_task(self._aggressive_cleanup())
            
            # Check again after cleanup
            new_stats = self.get_memory_stats()
            if new_stats.process_memory_mb > critical_limit:
                raise MemoryError(
                    f"Memory usage remains critical after cleanup ({new_stats.process_memory_mb:.1f} MB)",
                    memory_used_mb=new_stats.process_memory_mb,
                    memory_limit_mb=self.max_memory_mb
                )
    
    @asynccontextmanager
    async def memory_context(self, operation_name: str = "operation"):
        """
        Context manager for memory-monitored operations.
        
        Args:
            operation_name: Name of the operation for logging
        """
        start_stats = self.get_memory_stats()
        
        logger.debug(
            "Starting memory-monitored operation",
            operation=operation_name,
            initial_memory_mb=start_stats.process_memory_mb
        )
        
        try:
            yield
        finally:
            end_stats = self.get_memory_stats()
            memory_delta = end_stats.process_memory_mb - start_stats.process_memory_mb
            
            logger.debug(
                "Completed memory-monitored operation",
                operation=operation_name,
                initial_memory_mb=start_stats.process_memory_mb,
                final_memory_mb=end_stats.process_memory_mb,
                memory_delta_mb=memory_delta
            )
            
            # Check limits after operation
            self.check_memory_limits()
    
    async def _monitor_loop(self) -> None:
        """Background monitoring loop."""
        while self._monitoring:
            try:
                stats = self.get_memory_stats()
                
                # Store in history
                self._stats_history.append(stats)
                if len(self._stats_history) > self._max_history_size:
                    self._stats_history.pop(0)
                
                # Check limits
                try:
                    self.check_memory_limits()
                except MemoryError as e:
                    logger.error("Memory limit exceeded during monitoring", error=str(e))
                
                # Log periodic stats
                logger.debug(
                    "Memory monitoring update",
                    process_memory_mb=stats.process_memory_mb,
                    system_available_mb=stats.system_available_mb,
                    memory_percent=stats.memory_percent
                )
                
                await asyncio.sleep(self._monitor_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Memory monitoring error", error=str(e))
                await asyncio.sleep(self._monitor_interval)
    
    async def _aggressive_cleanup(self) -> None:
        """Perform aggressive memory cleanup."""
        logger.info("Performing aggressive memory cleanup")
        
        initial_stats = self.get_memory_stats()
        
        # Clear memory pools
        for pool_name, pool in self.memory_pools.items():
            pool.clear()
            logger.debug("Cleared memory pool", pool_name=pool_name)
        
        # Force garbage collection
        collected = gc.collect()
        logger.debug("Garbage collection completed", objects_collected=collected)
        
        # Additional cleanup for specific object types
        gc.collect(0)  # Collect generation 0
        gc.collect(1)  # Collect generation 1
        gc.collect(2)  # Collect generation 2
        
        final_stats = self.get_memory_stats()
        memory_freed = initial_stats.process_memory_mb - final_stats.process_memory_mb
        
        logger.info(
            "Memory cleanup completed",
            initial_memory_mb=initial_stats.process_memory_mb,
            final_memory_mb=final_stats.process_memory_mb,
            memory_freed_mb=memory_freed
        )
    
    def get_memory_pool(self, pool_name: str) -> list:
        """
        Get or create a memory pool for object reuse.
        
        Args:
            pool_name: Name of the memory pool
            
        Returns:
            List that can be used as an object pool
        """
        if pool_name not in self.memory_pools:
            self.memory_pools[pool_name] = []
        return self.memory_pools[pool_name]
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get memory performance summary.
        
        Returns:
            Dictionary with performance metrics
        """
        if not self._stats_history:
            return {}
        
        recent_stats = self._stats_history[-10:]  # Last 10 measurements
        
        avg_memory = sum(s.process_memory_mb for s in recent_stats) / len(recent_stats)
        max_memory = max(s.process_memory_mb for s in recent_stats)
        min_memory = min(s.process_memory_mb for s in recent_stats)
        
        current_stats = self.get_memory_stats()
        
        return {
            "current_memory_mb": current_stats.process_memory_mb,
            "max_memory_mb": self.max_memory_mb,
            "memory_utilization": current_stats.process_memory_mb / self.max_memory_mb,
            "avg_memory_mb": avg_memory,
            "max_memory_mb_observed": max_memory,
            "min_memory_mb_observed": min_memory,
            "system_available_mb": current_stats.system_available_mb,
            "monitoring_active": self._monitoring,
            "memory_pools": {name: len(pool) for name, pool in self.memory_pools.items()},
        }
    
    def optimize_for_large_files(self) -> None:
        """Optimize memory settings for large file processing."""
        logger.info("Optimizing memory settings for large files")
        
        # Reduce monitoring interval for more frequent checks
        self._monitor_interval = 10
        
        # Lower warning threshold
        self.warning_threshold = 0.7
        self.critical_threshold = 0.85
        
        # Force immediate cleanup
        asyncio.create_task(self._aggressive_cleanup())
    
    def optimize_for_batch_processing(self) -> None:
        """Optimize memory settings for batch processing."""
        logger.info("Optimizing memory settings for batch processing")
        
        # Increase monitoring interval to reduce overhead
        self._monitor_interval = 60
        
        # Standard thresholds
        self.warning_threshold = 0.8
        self.critical_threshold = 0.9
        
        # Pre-allocate memory pools
        self.get_memory_pool("excel_objects")
        self.get_memory_pool("ast_nodes")
        self.get_memory_pool("temp_data")


# Global memory manager instance
_global_memory_manager: Optional[MemoryManager] = None


def get_memory_manager() -> MemoryManager:
    """
    Get the global memory manager instance.
    
    Returns:
        Global MemoryManager instance
    """
    global _global_memory_manager
    if _global_memory_manager is None:
        _global_memory_manager = MemoryManager()
    return _global_memory_manager


async def cleanup_chunk_memory() -> None:
    """Utility function to clean up memory after processing a chunk."""
    memory_manager = get_memory_manager()
    
    # Clear temporary pools
    temp_pools = ["temp_data", "chunk_processing", "intermediate_results"]
    for pool_name in temp_pools:
        if pool_name in memory_manager.memory_pools:
            memory_manager.memory_pools[pool_name].clear()
    
    # Force garbage collection
    gc.collect()