"""Unit tests for rewrite service."""

import pytest

from app.adapters.llm_adapter import LLMAdapter
from app.models import RewriteStyle
from app.services.cache import RewriteCache
from app.services.rewrite_service import RewriteService


class MockAdapter(LLMAdapter):
    """Mock LLM adapter for testing."""

    def __init__(self, response: str = "mocked response"):
        self.response = response
        self.call_count = 0
        self.last_text = None
        self.last_prompt = None

    async def rewrite(self, text: str, system_prompt: str) -> str:
        self.call_count += 1
        self.last_text = text
        self.last_prompt = system_prompt
        return self.response


@pytest.mark.asyncio
async def test_rewrite_cache_miss():
    """Test rewrite service on cache miss calls LLM."""
    cache = RewriteCache(max_size=10)
    adapter = MockAdapter(response="Ahoy there!")
    service = RewriteService(llm_adapter=adapter, cache=cache)

    result, cached = await service.rewrite("Hello", RewriteStyle.PIRATE)

    assert result == "Ahoy there!"
    assert cached is False
    assert adapter.call_count == 1
    assert "pirate" in adapter.last_prompt.lower()


@pytest.mark.asyncio
async def test_rewrite_cache_hit():
    """Test rewrite service on cache hit does not call LLM."""
    cache = RewriteCache(max_size=10)
    adapter = MockAdapter(response="Ahoy there!")
    service = RewriteService(llm_adapter=adapter, cache=cache)

    # First call - cache miss
    result1, cached1 = await service.rewrite("Hello", RewriteStyle.PIRATE)
    assert cached1 is False
    assert adapter.call_count == 1

    # Second call - cache hit
    result2, cached2 = await service.rewrite("Hello", RewriteStyle.PIRATE)
    assert cached2 is True
    assert result2 == result1
    assert adapter.call_count == 1  # No additional calls


@pytest.mark.asyncio
async def test_rewrite_different_styles_separate_cache():
    """Test same text with different styles are cached separately."""
    cache = RewriteCache(max_size=10)
    adapter = MockAdapter()
    service = RewriteService(llm_adapter=adapter, cache=cache)

    # Pirate style
    adapter.response = "Ahoy!"
    await service.rewrite("Hello", RewriteStyle.PIRATE)

    # Formal style
    adapter.response = "Greetings."
    await service.rewrite("Hello", RewriteStyle.FORMAL)

    assert adapter.call_count == 2  # Both called LLM


@pytest.mark.asyncio
async def test_rewrite_uses_correct_prompts():
    """Test rewrite service uses correct prompts for each style."""
    cache = RewriteCache(max_size=10)
    adapter = MockAdapter()
    service = RewriteService(llm_adapter=adapter, cache=cache)

    # Test pirate
    await service.rewrite("Hello", RewriteStyle.PIRATE)
    assert "pirate" in adapter.last_prompt.lower()
    assert "arr" in adapter.last_prompt.lower()

    # Test haiku
    await service.rewrite("Hello", RewriteStyle.HAIKU)
    assert "haiku" in adapter.last_prompt.lower()
    assert "5-7-5" in adapter.last_prompt

    # Test formal
    await service.rewrite("Hello", RewriteStyle.FORMAL)
    assert "formal" in adapter.last_prompt.lower()
    assert "professional" in adapter.last_prompt.lower()


@pytest.mark.asyncio
async def test_rewrite_stores_result_in_cache():
    """Test rewrite service stores LLM result in cache."""
    cache = RewriteCache(max_size=10)
    adapter = MockAdapter(response="Cached result")
    service = RewriteService(llm_adapter=adapter, cache=cache)

    await service.rewrite("Hello", RewriteStyle.PIRATE)

    # Verify it's in cache
    cached_value = cache.get("Hello", "pirate")
    assert cached_value == "Cached result"
