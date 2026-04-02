"""
Simple in-memory caching for API responses
"""

import hashlib
import json
import time
from typing import Optional, Dict, Any
from datetime import datetime, timedelta


class SimpleCache:
    """Simple in-memory cache with TTL support"""
    
    def __init__(self, default_ttl: int = 60):
        """
        Initialize cache
        
        Args:
            default_ttl: Default time-to-live in seconds
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0
        }
    
    def _generate_key(self, data: Dict) -> str:
        """Generate cache key from data using SHA-256"""
        # Sort keys for consistent hashing
        sorted_data = json.dumps(data, sort_keys=True)
        return hashlib.sha256(sorted_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self.cache:
            self.stats['misses'] += 1
            return None
        
        entry = self.cache[key]
        
        # Check if expired
        if time.time() > entry['expires_at']:
            del self.cache[key]
            self.stats['misses'] += 1
            return None
        
        self.stats['hits'] += 1
        return entry['value']
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache"""
        if ttl is None:
            ttl = self.default_ttl
        
        self.cache[key] = {
            'value': value,
            'expires_at': time.time() + ttl,
            'created_at': time.time()
        }
        self.stats['sets'] += 1
    
    def get_or_compute(self, data: Dict, compute_func, ttl: Optional[int] = None) -> tuple[Any, bool]:
        """
        Get from cache or compute and cache
        
        Returns:
            (value, cached) tuple where cached is True if from cache
        """
        key = self._generate_key(data)
        cached_value = self.get(key)
        
        if cached_value is not None:
            return cached_value, True
        
        # Compute new value
        computed_value = compute_func()
        self.set(key, computed_value, ttl)
        
        return computed_value, False
    
    def clear(self) -> None:
        """Clear all cache entries"""
        self.cache.clear()
        self.stats = {'hits': 0, 'misses': 0, 'sets': 0}
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'sets': self.stats['sets'],
            'hit_rate': round(hit_rate, 2),
            'total_entries': len(self.cache)
        }
    
    def cleanup_expired(self) -> int:
        """Remove expired entries, return count removed"""
        current_time = time.time()
        expired_keys = [
            k for k, v in self.cache.items()
            if current_time > v['expires_at']
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        return len(expired_keys)


# Global cache instances
price_cache = SimpleCache(default_ttl=60)  # 60 second TTL for price calculations
analytics_cache = SimpleCache(default_ttl=300)  # 5 minute TTL for analytics
