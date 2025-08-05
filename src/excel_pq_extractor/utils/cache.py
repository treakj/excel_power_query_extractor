"""
Multi-level caching system for Excel Power Query Extractor.

This module provides a sophisticated caching system with memory and disk tiers,
automatic cleanup, and performance optimization for repeated file processing.
"""

import asyncio
import pickle
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional, Union

import diskcache
import structlog

from ..core.exceptions import CacheError
from .config import ConfigurationManager


logger = structlog.get_logger(__name__)


class CacheEntry:
    """Represents a cache entry with metadata."""
    
    def __init__(self, value: Any, ttl: Optional[timedelta] = None):
        """
        Initialize cache entry.
        
        Args:
            value: Cached value
            ttl: Time to live for the entry
        """
        self.value = value
        self.created_at = datetime.now()
        self.expires_at = self.created_at + ttl if ttl else None
        self.access_count = 0
        self.last_accessed = self.created_at
    
    def is_expired(self) -> bool:
        """Check if cache entry has expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def access(self) -> Any:
        """Access the cached value and update statistics."""
        self.access_count += 1
        self.last_accessed = datetime.now()
        return self.value


class MemoryCache:
    """In-memory cache with LRU eviction."""
    
    def __init__(self, max_size_mb: int = 100):
        """
        Initialize memory cache.
        
        Args:
            max_size_mb: Maximum cache size in megabytes
        """
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.cache: Dict[str, CacheEntry] = {}
        self.access_order: Dict[str, float] = {}
        self._lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        async with self._lock:
            if key not in self.cache:
                return None
            
            entry = self.cache[key]
            
            if entry.is_expired():
                del self.cache[key]
                self.access_order.pop(key, None)
                return None
            
            # Update access order
            self.access_order[key] = time.time()
            
            return entry.access()
    
    async def set(self, key: str, value: Any, ttl: Optional[timedelta] = None) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live
        """
        async with self._lock:
            # Create cache entry
            entry = CacheEntry(value, ttl)
            
            # Check if we need to evict entries
            await self._ensure_space(key, entry)
            
            # Store entry
            self.cache[key] = entry
            self.access_order[key] = time.time()
    
    async def delete(self, key: str) -> bool:
        """
        Delete entry from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if entry was deleted
        """
        async with self._lock:
            if key in self.cache:
                del self.cache[key]
                self.access_order.pop(key, None)
                return True
            return False
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        async with self._lock:
            self.cache.clear()
            self.access_order.clear()
    
    async def _ensure_space(self, new_key: str, new_entry: CacheEntry) -> None:
        """Ensure there's space for a new entry by evicting if necessary."""
        # Estimate size of new entry
        try:
            new_size = len(pickle.dumps(new_entry.value))
        except Exception:
            # If we can't pickle it, assume it's large
            new_size = self.max_size_bytes // 10
        
        # Calculate current cache size
        current_size = 0
        for entry in self.cache.values():
            try:
                current_size += len(pickle.dumps(entry.value))
            except Exception:
                current_size += 1024  # Assume 1KB for unpickleable objects
        
        # Evict entries if necessary
        while current_size + new_size > self.max_size_bytes and self.cache:
            # Find least recently used entry
            lru_key = min(self.access_order.keys(), key=lambda k: self.access_order[k])
            
            # Remove LRU entry
            if lru_key in self.cache:
                try:
                    removed_size = len(pickle.dumps(self.cache[lru_key].value))
                    current_size -= removed_size
                except Exception:
                    current_size -= 1024
                
                del self.cache[lru_key]
                del self.access_order[lru_key]
                
                logger.debug("Evicted cache entry", key=lru_key)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_entries = len(self.cache)
        expired_entries = sum(1 for entry in self.cache.values() if entry.is_expired())
        
        return {
            "total_entries": total_entries,
            "expired_entries": expired_entries,
            "active_entries": total_entries - expired_entries,
            "hit_rate": self._calculate_hit_rate(),
        }
    
    def _calculate_hit_rate(self) -> float:
        """Calculate cache hit rate."""
        if not self.cache:
            return 0.0
        
        total_accesses = sum(entry.access_count for entry in self.cache.values())
        if total_accesses == 0:
            return 0.0
        
        # This is a simplified hit rate calculation
        # In a real implementation, you'd track hits and misses separately
        return min(1.0, total_accesses / len(self.cache))


class DiskCache:
    """Persistent disk cache using diskcache."""
    
    def __init__(self, cache_dir: Path, max_size_mb: int = 500):
        """
        Initialize disk cache.
        
        Args:
            cache_dir: Directory for cache files
            max_size_mb: Maximum cache size in megabytes
        """
        self.cache_dir = cache_dir
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.cache: Optional[diskcache.Cache] = None
    
    async def initialize(self) -> None:
        """Initialize disk cache."""
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            self.cache = diskcache.Cache(
                directory=str(self.cache_dir),
                size_limit=self.max_size_bytes,
                eviction_policy='least-recently-used'
            )
            logger.debug("Disk cache initialized", cache_dir=str(self.cache_dir))
        except Exception as e:
            raise CacheError(f"Failed to initialize disk cache: {e}")
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from disk cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        if not self.cache:
            return None
        
        try:
            return self.cache.get(key)
        except Exception as e:
            logger.warning("Disk cache get failed", key=key, error=str(e))
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[timedelta] = None) -> None:
        """
        Set value in disk cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live
        """
        if not self.cache:
            return
        
        try:
            expire_time = None
            if ttl:
                expire_time = time.time() + ttl.total_seconds()
            
            self.cache.set(key, value, expire=expire_time)
        except Exception as e:
            logger.warning("Disk cache set failed", key=key, error=str(e))
    
    async def delete(self, key: str) -> bool:
        """
        Delete entry from disk cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if entry was deleted
        """
        if not self.cache:
            return False
        
        try:
            return self.cache.delete(key)
        except Exception as e:
            logger.warning("Disk cache delete failed", key=key, error=str(e))
            return False
    
    async def clear(self) -> None:
        """Clear all disk cache entries."""
        if not self.cache:
            return
        
        try:
            self.cache.clear()
        except Exception as e:
            logger.warning("Disk cache clear failed", error=str(e))
    
    async def cleanup(self) -> None:
        """Clean up disk cache resources."""
        if self.cache:
            try:
                self.cache.close()
            except Exception as e:
                logger.warning("Disk cache cleanup failed", error=str(e))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get disk cache statistics."""
        if not self.cache:
            return {}
        
        try:
            return {
                "size_bytes": self.cache.volume(),
                "entry_count": len(self.cache),
                "hit_count": getattr(self.cache, 'hit_count', 0),
                "miss_count": getattr(self.cache, 'miss_count', 0),
            }
        except Exception:
            return {}


class CacheManager:
    """
    Multi-level cache manager with memory and disk tiers.
    
    Provides a unified interface for caching with automatic tier management,
    where frequently accessed items are kept in memory and less frequent
    items are stored on disk.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize cache manager.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        
        # Cache configuration
        cache_config = config_manager.get("caching", {})
        self.enabled = cache_config.get("enabled", True)
        self.cache_dir = Path(cache_config.get("cache_dir", ".cache"))
        self.default_ttl = timedelta(hours=cache_config.get("ttl_hours", 24))
        
        # Initialize cache tiers
        l1_size_mb = cache_config.get("l1_max_size_mb", 100)
        l2_size_mb = cache_config.get("l2_max_size_mb", 500)
        
        self.memory_cache = MemoryCache(l1_size_mb)
        self.disk_cache = DiskCache(self.cache_dir / "l2", l2_size_mb)
        
        # Cleanup task
        self._cleanup_task: Optional[asyncio.Task] = None
        self.cleanup_interval = timedelta(
            hours=cache_config.get("cleanup_interval_hours", 6)
        )
    
    async def initialize(self) -> None:
        """Initialize cache manager and start background tasks."""
        if not self.enabled:
            logger.info("Caching disabled")
            return
        
        logger.info("Initializing cache manager")
        
        try:
            # Initialize disk cache
            await self.disk_cache.initialize()
            
            # Start cleanup task
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
            
            logger.info("Cache manager initialized successfully")
            
        except Exception as e:
            logger.error("Cache manager initialization failed", error=str(e))
            raise CacheError(f"Cache initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up cache manager resources."""
        logger.info("Cleaning up cache manager")
        
        # Cancel cleanup task
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # Clean up cache tiers
        await self.memory_cache.clear()
        await self.disk_cache.cleanup()
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache (checks memory first, then disk).
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        if not self.enabled:
            return None
        
        # Try memory cache first
        value = await self.memory_cache.get(key)
        if value is not None:
            return value
        
        # Try disk cache
        value = await self.disk_cache.get(key)
        if value is not None:
            # Promote to memory cache
            await self.memory_cache.set(key, value, self.default_ttl)
            return value
        
        return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[timedelta] = None
    ) -> None:
        """
        Set value in cache (stores in both memory and disk).
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live (uses default if None)
        """
        if not self.enabled:
            return
        
        if ttl is None:
            ttl = self.default_ttl
        
        # Store in both tiers
        await self.memory_cache.set(key, value, ttl)
        await self.disk_cache.set(key, value, ttl)
    
    async def delete(self, key: str) -> bool:
        """
        Delete entry from all cache tiers.
        
        Args:
            key: Cache key
            
        Returns:
            True if entry was deleted from any tier
        """
        if not self.enabled:
            return False
        
        memory_deleted = await self.memory_cache.delete(key)
        disk_deleted = await self.disk_cache.delete(key)
        
        return memory_deleted or disk_deleted
    
    async def clear(self) -> None:
        """Clear all cache entries from all tiers."""
        if not self.enabled:
            return
        
        await self.memory_cache.clear()
        await self.disk_cache.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics."""
        if not self.enabled:
            return {"enabled": False}
        
        return {
            "enabled": True,
            "memory_cache": self.memory_cache.get_stats(),
            "disk_cache": self.disk_cache.get_stats(),
        }
    
    async def _cleanup_loop(self) -> None:
        """Background task for periodic cache cleanup."""
        while True:
            try:
                await asyncio.sleep(self.cleanup_interval.total_seconds())
                await self._perform_cleanup()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Cache cleanup failed", error=str(e))
    
    async def _perform_cleanup(self) -> None:
        """Perform cache cleanup operations."""
        logger.debug("Performing cache cleanup")
        
        # Memory cache cleanup is handled automatically by LRU eviction
        # Disk cache cleanup is handled by diskcache library
        
        # Log statistics
        stats = self.get_stats()
        logger.debug("Cache statistics", **stats)