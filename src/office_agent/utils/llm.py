"""Claude API wrapper with prompt caching optimization."""

import os
from typing import Optional
from anthropic import Anthropic


class LLMClient:
    """Claude API client with prompt caching support."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "claude-sonnet-4-20250514",
    ):
        self.client = Anthropic(
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"),
            base_url=base_url or os.environ.get("ANTHROPIC_BASE_URL"),
        )
        self.model = os.environ.get("ANTHROPIC_MODEL", model)
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.cache_hits = 0
        self.cache_misses = 0

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 4096,
        temperature: float = 0.3,
        use_cache: bool = True,
    ) -> str:
        """Send a message to Claude and return the response.

        Args:
            system_prompt: System prompt (cached for repeated calls).
            user_message: User message content.
            max_tokens: Maximum response tokens.
            temperature: Sampling temperature.
            use_cache: Whether to use prompt caching on system prompt.

        Returns:
            Claude's response text.
        """
        messages = [{"role": "user", "content": user_message}]

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages,
        }

        if use_cache:
            kwargs["system"] = [
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ]
        else:
            kwargs["system"] = system_prompt

        response = self.client.messages.create(**kwargs)

        # Track token usage
        self.total_input_tokens += response.usage.input_tokens
        self.total_output_tokens += response.usage.output_tokens

        # Track cache stats
        cache_create = getattr(response.usage, "cache_creation_input_tokens", None) or 0
        cache_read = getattr(response.usage, "cache_read_input_tokens", None) or 0
        if cache_create > 0:
            self.cache_misses += 1
        elif cache_read > 0:
            self.cache_hits += 1

        return response.content[0].text

    def get_usage_stats(self) -> dict:
        """Return token usage statistics."""
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
        }
