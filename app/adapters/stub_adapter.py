"""Stub LLM adapter for local development."""

from app.adapters.llm_adapter import LLMAdapter


class StubAdapter(LLMAdapter):
    """Stub adapter that wraps text without calling real LLM."""

    async def rewrite(self, text: str, system_prompt: str) -> str:
        """
        Return text wrapped in style marker.

        Args:
            text: The text to rewrite
            system_prompt: Not used by stub adapter

        Returns:
            Text wrapped with style marker
        """
        # Extract style from system_prompt or default to "stub"
        style = "stub"
        if "pirate" in system_prompt.lower():
            style = "pirate"
        elif "haiku" in system_prompt.lower():
            style = "haiku"
        elif "formal" in system_prompt.lower():
            style = "formal"

        return f"[*{style}*] {text}"
