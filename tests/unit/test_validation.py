"""Unit tests for request validation."""

import pytest
from pydantic import ValidationError

from app.models import RewriteRequest, RewriteStyle


def test_valid_request_with_style():
    """Test valid request with explicit style."""
    request = RewriteRequest(text="Hello world", style=RewriteStyle.PIRATE)
    assert request.text == "Hello world"
    assert request.style == RewriteStyle.PIRATE


def test_valid_request_default_style():
    """Test request defaults to formal style."""
    request = RewriteRequest(text="Hello world")
    assert request.style == RewriteStyle.FORMAL


def test_text_too_long():
    """Test validation rejects text over 5000 characters."""
    long_text = "a" * 5001
    with pytest.raises(ValidationError) as exc_info:
        RewriteRequest(text=long_text)
    assert "5000" in str(exc_info.value)


def test_text_exactly_5000_chars():
    """Test validation accepts text of exactly 5000 characters."""
    text = "a" * 5000
    request = RewriteRequest(text=text)
    assert len(request.text) == 5000


def test_empty_text():
    """Test validation rejects empty text."""
    with pytest.raises(ValidationError) as exc_info:
        RewriteRequest(text="")
    assert "at least 1 character" in str(exc_info.value).lower()


def test_whitespace_only_text():
    """Test validation rejects whitespace-only text."""
    with pytest.raises(ValidationError) as exc_info:
        RewriteRequest(text="   ")
    assert "empty" in str(exc_info.value).lower()


def test_invalid_style():
    """Test validation rejects invalid style."""
    with pytest.raises(ValidationError):
        RewriteRequest(text="Hello", style="invalid_style")


def test_all_valid_styles():
    """Test all valid styles are accepted."""
    for style in [RewriteStyle.PIRATE, RewriteStyle.HAIKU, RewriteStyle.FORMAL]:
        request = RewriteRequest(text="Hello", style=style)
        assert request.style == style
