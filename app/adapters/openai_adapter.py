"""OpenAI LLM adapter."""

from openai import AsyncOpenAI

from app.adapters.llm_adapter import LLMAdapter


class OpenAIAdapter(LLMAdapter):
    """Adapter for OpenAI GPT models."""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", temperature: float = 0.7):
        """
        Initialize OpenAI adapter.

        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-3.5-turbo)
            temperature: Sampling temperature
        """
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature

    async def rewrite(self, text: str, system_prompt: str) -> str:
        """
        Rewrite text using OpenAI API.

        Args:
            text: The text to rewrite
            system_prompt: The system prompt with style instructions

        Returns:
            The rewritten text

        Raises:
            Exception: If API call fails
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text},
                ],
                temperature=self.temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}") from e
