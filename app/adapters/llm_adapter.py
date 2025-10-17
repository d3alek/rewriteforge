"""Abstract LLM adapter interface."""

from abc import ABC, abstractmethod


class LLMAdapter(ABC):
    """Abstract base class for LLM adapters."""

    @abstractmethod
    async def rewrite(self, text: str, system_prompt: str) -> str:
        """
        Rewrite text using the provided system prompt.

        Args:
            text: The text to rewrite
            system_prompt: The system prompt with style instructions

        Returns:
            The rewritten text
        """
        pass
