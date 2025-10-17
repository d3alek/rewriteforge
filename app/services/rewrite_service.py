"""Business logic for text rewriting with prompt management."""

from app.adapters.llm_adapter import LLMAdapter
from app.models import RewriteStyle
from app.observability.metrics import metrics
from app.services.cache import RewriteCache


class RewriteService:
    """Service for rewriting text with caching and metrics."""

    # System prompts for each style (centralized prompt engineering)
    SYSTEM_PROMPTS = {
        RewriteStyle.PIRATE: (
            "You are a pirate translator. Rewrite the following text in pirate speak. "
            "Use nautical terms, say 'arr' and 'matey', and make it sound like a seafaring pirate. "
            "Keep the core meaning but make it colorful and pirate-like. "
            "Do not add any explanation, just return the rewritten text."
        ),
        RewriteStyle.HAIKU: (
            "You are a haiku poet. Transform the following text into a haiku poem. "
            "A haiku has exactly 3 lines with 5-7-5 syllable structure. "
            "Capture the essence of the original text in this traditional Japanese form. "
            "Do not add any explanation, just return the haiku."
        ),
        RewriteStyle.FORMAL: (
            "You are a professional business writer. Rewrite the following text in formal, "
            "professional language suitable for business communication. "
            "Use proper grammar, avoid slang, and maintain a respectful tone. "
            "Keep the meaning clear and precise. "
            "Do not add any explanation, just return the rewritten text."
        ),
    }

    def __init__(self, llm_adapter: LLMAdapter, cache: RewriteCache):
        """
        Initialize rewrite service.

        Args:
            llm_adapter: LLM adapter for text generation
            cache: Cache for storing results
        """
        self.llm_adapter = llm_adapter
        self.cache = cache

    async def rewrite(self, text: str, style: RewriteStyle) -> tuple[str, bool]:
        """
        Rewrite text in the specified style.

        Args:
            text: Text to rewrite
            style: Target style

        Returns:
            Tuple of (rewritten_text, was_cached)
        """
        metrics.increment_requests()

        # Check cache first
        cached_result = self.cache.get(text, style.value)
        if cached_result is not None:
            metrics.increment_cache_hits()
            return cached_result, True

        # Cache miss - call LLM
        metrics.increment_cache_misses()
        metrics.increment_llm_calls()

        # Get appropriate system prompt for style
        system_prompt = self.SYSTEM_PROMPTS[style]

        # Call LLM adapter with prompt
        rewritten = await self.llm_adapter.rewrite(text, system_prompt)

        # Store in cache
        self.cache.set(text, style.value, rewritten)

        return rewritten, False
