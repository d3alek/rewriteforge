"""Factory for creating LLM adapters."""

from app.adapters.llm_adapter import LLMAdapter
from app.adapters.openai_adapter import OpenAIAdapter
from app.adapters.stub_adapter import StubAdapter
from app.config import settings


def create_llm_adapter() -> LLMAdapter:
    """
    Create appropriate LLM adapter based on configuration.

    Returns:
        LLMAdapter instance (OpenAI or Stub)
    """
    if settings.openai_api_key:
        return OpenAIAdapter(api_key=settings.openai_api_key)
    else:
        return StubAdapter()
