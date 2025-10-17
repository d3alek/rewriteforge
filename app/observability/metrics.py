"""Metrics tracking for observability."""

import threading


class Metrics:
    """Thread-safe metrics counter."""

    def __init__(self):
        """Initialize metrics counters."""
        self._lock = threading.Lock()
        self._rewrite_requests_total = 0
        self._cache_hits_total = 0
        self._cache_misses_total = 0
        self._llm_calls_total = 0

    def increment_requests(self) -> None:
        """Increment total request counter."""
        with self._lock:
            self._rewrite_requests_total += 1

    def increment_cache_hits(self) -> None:
        """Increment cache hit counter."""
        with self._lock:
            self._cache_hits_total += 1

    def increment_cache_misses(self) -> None:
        """Increment cache miss counter."""
        with self._lock:
            self._cache_misses_total += 1

    def increment_llm_calls(self) -> None:
        """Increment LLM call counter."""
        with self._lock:
            self._llm_calls_total += 1

    def get_all(self) -> dict[str, int]:
        """Get all metrics as dictionary."""
        with self._lock:
            return {
                "rewrite_requests_total": self._rewrite_requests_total,
                "cache_hits_total": self._cache_hits_total,
                "cache_misses_total": self._cache_misses_total,
                "llm_calls_total": self._llm_calls_total,
            }

    def reset(self) -> None:
        """Reset all metrics (useful for testing)."""
        with self._lock:
            self._rewrite_requests_total = 0
            self._cache_hits_total = 0
            self._cache_misses_total = 0
            self._llm_calls_total = 0


# Global metrics instance
metrics = Metrics()
