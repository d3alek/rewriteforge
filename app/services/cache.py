"""In-memory cache with LRU eviction."""

import hashlib
import threading
from collections import OrderedDict


class RewriteCache:
    """Thread-safe in-memory LRU cache for rewrite results."""

    def __init__(self, max_size: int = 1000):
        """Initialize cache with maximum size."""
        self.max_size = max_size
        self._cache: OrderedDict[str, str] = OrderedDict()
        self._lock = threading.Lock()

    def _make_key(self, text: str, style: str) -> str:
        """Create cache key from text and style."""
        content = f"{text}:{style}"
        return hashlib.sha256(content.encode()).hexdigest()

    def get(self, text: str, style: str) -> str | None:
        """Get cached result if exists."""
        key = self._make_key(text, style)
        with self._lock:
            if key in self._cache:
                # Move to end (most recently used)
                self._cache.move_to_end(key)
                return self._cache[key]
        return None

    def set(self, text: str, style: str, result: str) -> None:
        """Store result in cache with LRU eviction."""
        key = self._make_key(text, style)
        with self._lock:
            if key in self._cache:
                # Update existing entry
                self._cache.move_to_end(key)
            else:
                # Add new entry
                if len(self._cache) >= self.max_size:
                    # Remove oldest entry
                    self._cache.popitem(last=False)
            self._cache[key] = result

    def clear(self) -> None:
        """Clear all cache entries."""
        with self._lock:
            self._cache.clear()

    def size(self) -> int:
        """Get current cache size."""
        with self._lock:
            return len(self._cache)
