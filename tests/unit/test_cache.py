"""Unit tests for cache functionality."""

from app.services.cache import RewriteCache


def test_cache_miss():
    """Test cache returns None for missing entries."""
    cache = RewriteCache(max_size=10)
    result = cache.get("hello", "pirate")
    assert result is None


def test_cache_hit():
    """Test cache returns stored value."""
    cache = RewriteCache(max_size=10)
    cache.set("hello", "pirate", "Ahoy there!")
    result = cache.get("hello", "pirate")
    assert result == "Ahoy there!"


def test_cache_different_styles():
    """Test cache treats same text with different styles as separate entries."""
    cache = RewriteCache(max_size=10)
    cache.set("hello", "pirate", "Ahoy!")
    cache.set("hello", "formal", "Greetings.")

    assert cache.get("hello", "pirate") == "Ahoy!"
    assert cache.get("hello", "formal") == "Greetings."


def test_cache_lru_eviction():
    """Test cache evicts oldest entry when max size reached."""
    cache = RewriteCache(max_size=3)

    # Fill cache
    cache.set("text1", "pirate", "result1")
    cache.set("text2", "pirate", "result2")
    cache.set("text3", "pirate", "result3")

    # Verify all are in cache
    assert cache.get("text1", "pirate") == "result1"
    assert cache.get("text2", "pirate") == "result2"
    assert cache.get("text3", "pirate") == "result3"

    # Add one more, should evict text1 (oldest)
    cache.set("text4", "pirate", "result4")

    assert cache.get("text1", "pirate") is None
    assert cache.get("text2", "pirate") == "result2"
    assert cache.get("text3", "pirate") == "result3"
    assert cache.get("text4", "pirate") == "result4"


def test_cache_lru_access_updates_order():
    """Test that accessing an entry moves it to most recently used."""
    cache = RewriteCache(max_size=3)

    cache.set("text1", "pirate", "result1")
    cache.set("text2", "pirate", "result2")
    cache.set("text3", "pirate", "result3")

    # Access text1 to make it most recently used
    cache.get("text1", "pirate")

    # Add new entry, should evict text2 (now oldest)
    cache.set("text4", "pirate", "result4")

    assert cache.get("text1", "pirate") == "result1"  # Still there
    assert cache.get("text2", "pirate") is None  # Evicted
    assert cache.get("text3", "pirate") == "result3"
    assert cache.get("text4", "pirate") == "result4"


def test_cache_clear():
    """Test cache clear removes all entries."""
    cache = RewriteCache(max_size=10)
    cache.set("text1", "pirate", "result1")
    cache.set("text2", "formal", "result2")

    assert cache.size() == 2

    cache.clear()

    assert cache.size() == 0
    assert cache.get("text1", "pirate") is None
    assert cache.get("text2", "formal") is None


def test_cache_update_existing():
    """Test updating an existing cache entry."""
    cache = RewriteCache(max_size=10)
    cache.set("hello", "pirate", "Ahoy!")
    cache.set("hello", "pirate", "Arrr!")

    assert cache.get("hello", "pirate") == "Arrr!"
    assert cache.size() == 1  # Should not duplicate
