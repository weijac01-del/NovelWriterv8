"""Abstract base for AI providers in the execution layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class AIProvider(ABC):
    """Base class for all AI providers.

    Every provider must implement ``complete()`` which takes a rendered
    prompt (system + user messages) and returns a result dict containing
    at minimum ``text``, token counts, and latency.

    The interface is deliberately simple so that new providers (OpenAI,
    Anthropic, local models) can be added with minimal ceremony.
    """

    @property
    @abstractmethod
    def provider_id(self) -> str:
        """Unique identifier for this provider instance."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Default model name this provider targets."""

    @abstractmethod
    def complete(
        self,
        *,
        system_message: str,
        user_message: str,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        top_p: float = 1.0,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Send a completion request and return structured results.

        Returns a dict with at minimum:
        - ``text``: the generated text
        - ``input_tokens``: prompt token count
        - ``output_tokens``: completion token count
        - ``latency_ms``: wall-clock latency in ms
        - ``model``: model actually used
        - ``raw_metadata``: any extra provider metadata
        """

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if the provider is configured and reachable."""

    def supports_structured_output(self) -> bool:
        """Whether this provider supports JSON-mode / structured output."""
        return False
