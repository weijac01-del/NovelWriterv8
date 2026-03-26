"""Provider registry — manages AI provider instances and selection."""

from __future__ import annotations

from novelwriter.ai.providers.base import AIProvider


class AIProviderRegistry:
    """Central registry for AI provider instances.

    Supports registering multiple providers and selecting the best
    available one, with fallback logic.
    """

    def __init__(self) -> None:
        self._providers: dict[str, AIProvider] = {}
        self._default_id: str | None = None

    def register(self, provider: AIProvider, *, default: bool = False) -> None:
        """Register a provider instance.

        Parameters
        ----------
        provider:
            The provider to register.
        default:
            If True, set this as the default provider.
        """
        pid = provider.provider_id
        if pid in self._providers:
            raise ValueError(f"Provider '{pid}' is already registered.")
        self._providers[pid] = provider
        if default or self._default_id is None:
            self._default_id = pid

    def get(self, provider_id: str) -> AIProvider:
        """Retrieve a provider by ID."""
        if provider_id not in self._providers:
            raise KeyError(f"Provider '{provider_id}' not found. Registered: {self.list_ids()}")
        return self._providers[provider_id]

    def get_default(self) -> AIProvider:
        """Return the default provider."""
        if self._default_id is None:
            raise RuntimeError("No providers registered.")
        return self._providers[self._default_id]

    def get_available(self) -> AIProvider | None:
        """Return the first available provider, preferring the default."""
        if self._default_id and self._providers[self._default_id].is_available():
            return self._providers[self._default_id]
        for provider in self._providers.values():
            if provider.is_available():
                return provider
        return None

    def list_ids(self) -> list[str]:
        """Return sorted list of registered provider IDs."""
        return sorted(self._providers.keys())

    def __len__(self) -> int:
        return len(self._providers)
