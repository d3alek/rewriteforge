"""Integration tests for API endpoints."""

import os

from fastapi.testclient import TestClient

# Force stub adapter for tests by clearing API key
os.environ["OPENAI_API_KEY"] = ""

from app.main import app

client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics_endpoint():
    """Test metrics endpoint returns expected structure."""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "rewrite_requests_total" in data
    assert "cache_hits_total" in data
    assert "cache_misses_total" in data
    assert "llm_calls_total" in data
    assert isinstance(data["rewrite_requests_total"], int)


def test_rewrite_with_default_style():
    """Test rewrite endpoint with default (formal) style."""
    response = client.post("/v1/rewrite", json={"text": "hello world"})
    assert response.status_code == 200
    data = response.json()
    assert data["original"] == "hello world"
    assert "rewritten" in data
    assert data["style"] == "formal"
    assert "cached" in data
    assert isinstance(data["cached"], bool)


def test_rewrite_with_pirate_style():
    """Test rewrite endpoint with pirate style."""
    response = client.post("/v1/rewrite", json={"text": "hello world", "style": "pirate"})
    assert response.status_code == 200
    data = response.json()
    assert data["original"] == "hello world"
    assert data["style"] == "pirate"
    # Stub adapter format
    assert "[*pirate*]" in data["rewritten"]


def test_rewrite_with_haiku_style():
    """Test rewrite endpoint with haiku style."""
    response = client.post("/v1/rewrite", json={"text": "hello world", "style": "haiku"})
    assert response.status_code == 200
    data = response.json()
    assert data["style"] == "haiku"
    assert "[*haiku*]" in data["rewritten"]


def test_rewrite_text_too_long():
    """Test rewrite endpoint rejects text over 5000 characters."""
    long_text = "a" * 5001
    response = client.post("/v1/rewrite", json={"text": long_text})
    assert response.status_code == 422  # Validation error


def test_rewrite_empty_text():
    """Test rewrite endpoint rejects empty text."""
    response = client.post("/v1/rewrite", json={"text": ""})
    assert response.status_code == 422


def test_rewrite_invalid_style():
    """Test rewrite endpoint rejects invalid style."""
    response = client.post("/v1/rewrite", json={"text": "hello", "style": "invalid"})
    assert response.status_code == 422


def test_rewrite_missing_text():
    """Test rewrite endpoint rejects missing text field."""
    response = client.post("/v1/rewrite", json={"style": "pirate"})
    assert response.status_code == 422


def test_rewrite_caching():
    """Test that identical requests use cache."""
    # First request
    response1 = client.post("/v1/rewrite", json={"text": "cache test", "style": "pirate"})
    assert response1.status_code == 200
    data1 = response1.json()

    # Second identical request
    response2 = client.post("/v1/rewrite", json={"text": "cache test", "style": "pirate"})
    assert response2.status_code == 200
    data2 = response2.json()

    # Should return same rewritten text
    assert data2["rewritten"] == data1["rewritten"]
    # Second request should be cached
    assert data2["cached"] is True


def test_rewrite_all_styles():
    """Test rewrite endpoint works with all valid styles."""
    styles = ["pirate", "haiku", "formal"]
    for style in styles:
        response = client.post("/v1/rewrite", json={"text": "test text", "style": style})
        assert response.status_code == 200
        data = response.json()
        assert data["style"] == style
        assert f"[*{style}*]" in data["rewritten"]
