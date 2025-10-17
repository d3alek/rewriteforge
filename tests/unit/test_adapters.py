"""Unit tests for LLM adapters."""

import pytest

from app.adapters.stub_adapter import StubAdapter


@pytest.mark.asyncio
async def test_stub_adapter_pirate():
    """Test stub adapter with pirate style."""
    adapter = StubAdapter()
    result = await adapter.rewrite("Hello world", "Rewrite in pirate speak")
    assert result == "[*pirate*] Hello world"


@pytest.mark.asyncio
async def test_stub_adapter_haiku():
    """Test stub adapter with haiku style."""
    adapter = StubAdapter()
    result = await adapter.rewrite("Hello world", "Transform into a haiku")
    assert result == "[*haiku*] Hello world"


@pytest.mark.asyncio
async def test_stub_adapter_formal():
    """Test stub adapter with formal style."""
    adapter = StubAdapter()
    result = await adapter.rewrite("Hello world", "Rewrite in formal language")
    assert result == "[*formal*] Hello world"


@pytest.mark.asyncio
async def test_stub_adapter_default():
    """Test stub adapter with unknown style."""
    adapter = StubAdapter()
    result = await adapter.rewrite("Hello world", "Some other prompt")
    assert result == "[*stub*] Hello world"


@pytest.mark.asyncio
async def test_stub_adapter_preserves_text():
    """Test stub adapter preserves original text."""
    adapter = StubAdapter()
    long_text = "This is a longer piece of text to ensure it's preserved correctly."
    result = await adapter.rewrite(long_text, "Rewrite in pirate speak")
    assert long_text in result
    assert result.startswith("[*pirate*]")
