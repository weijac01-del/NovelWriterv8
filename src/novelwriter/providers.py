"""Provider abstraction layer for AI model interaction.

Defines a unified interface for interacting with multiple AI providers,
a registry for managing provider instances, and benchmarking utilities
for comparing provider performance across task types.
"""

from __future__ import annotations

import json
import secrets
import time
from abc import ABC, abstractmethod
from datetime import date
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.artifacts import (
    ProviderBenchmarkResult,
    ProviderConfig,
    ProviderScorecard,
    ProviderType,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)

_PREVIEW_MAX_LENGTH = 200

# Rough chars-per-token ratio for estimation (assumes ~4 chars per token).
_CHARS_PER_TOKEN = 4


def _estimate_tokens(text: str) -> int:
    """Estimate token count from character length (~4 chars per token)."""
    return max(1, len(text) // _CHARS_PER_TOKEN)


def _make_id(prefix: str) -> str:
    """Generate an artifact ID with the given prefix and a random hex suffix."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _make_metadata(artifact_id: str, artifact_type: str, summary: str) -> BaseMetadata:
    """Create a standard BaseMetadata instance for provider artifacts."""
    today = date.today()
    return BaseMetadata(
        id=artifact_id,
        type=artifact_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=[],
        tags=[artifact_type],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


# ---------------------------------------------------------------------------
# Response model
# ---------------------------------------------------------------------------


class ProviderResponse(BaseModel):
    """Structured response returned by any provider after generation."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(description="Generated text content.")
    tokens_used: int = Field(description="Total tokens consumed (input + output).")
    input_tokens: int = Field(description="Tokens in the prompt.")
    output_tokens: int = Field(description="Tokens in the generated response.")
    latency_ms: int = Field(description="Wall-clock latency in milliseconds.")
    provider_id: str = Field(description="Identifier of the provider that produced this response.")
    model_name: str = Field(description="Model used for generation.")
    cost_estimate: float = Field(description="Estimated cost in USD for this call.")
    structured_output: dict | None = Field(
        default=None,
        description="Parsed structured output when the provider supports it.",
    )
    raw_metadata: dict = Field(
        default_factory=dict,
        description="Opaque metadata returned by the underlying provider.",
    )


# ---------------------------------------------------------------------------
# Abstract interface
# ---------------------------------------------------------------------------


class ProviderInterface(ABC):
    """Abstract base class that every provider must implement."""

    @abstractmethod
    def generate(self, prompt: str, task_type: str, **kwargs: object) -> ProviderResponse:
        """Generate a response for the given prompt and task type.

        Args:
            prompt: The text prompt to send to the model.
            task_type: A string identifying the kind of task (e.g. ``scene_drafting``).
            **kwargs: Additional provider-specific parameters.

        Returns:
            A ``ProviderResponse`` containing the generated text and metrics.
        """

    @abstractmethod
    def supports_structured_output(self) -> bool:
        """Return whether this provider can produce structured (JSON) output."""

    @abstractmethod
    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate the cost in USD for a given token usage.

        Args:
            input_tokens: Number of input tokens.
            output_tokens: Number of output tokens.

        Returns:
            Estimated cost in USD.
        """

    @abstractmethod
    def get_config(self) -> ProviderConfig:
        """Return the configuration object describing this provider."""


# ---------------------------------------------------------------------------
# Mock provider
# ---------------------------------------------------------------------------


class MockProvider(ProviderInterface):
    """Deterministic mock provider for offline testing and development.

    Returns canned responses keyed by ``task_type``, with simulated token
    counts, latency, and cost metrics.  Custom responses can be supplied
    via the *responses* constructor parameter.
    """

    # Execution mode identifier reported to callers so they can surface it
    # transparently rather than hardcoding a string literal at each call site.
    EXECUTION_MODE: str = "mock_deterministic"

    _default_responses: dict[str, str] = {
        "concept_generation": (
            "A reclusive cartographer discovers that the maps she draws predict "
            "future disasters, forcing her to choose between isolation and saving "
            "strangers who will never know her name."
        ),
        "spec_drafting": (
            "## Novel Specification\n\n"
            "**Genre:** Literary Thriller\n"
            "**Target audience:** Adult readers who enjoy atmospheric suspense\n"
            "**Act structure:** Three-act with a false-victory midpoint\n"
            "**Theme:** The cost of foresight when no one believes the prophet."
        ),
        "scene_drafting": (
            "Rain hammered the skylight as Maren spread the half-finished chart "
            "across the table. The coastline she had inked last night—a coastline "
            "that should not exist for another decade—was already smudging under "
            "her trembling fingers."
        ),
        "continuity_summary": (
            "Chapter 3 establishes that Maren moved to the lighthouse in April. "
            "Her estranged brother Kael is mentioned for the first time. The "
            "pocket watch (setup in Ch1) reappears but remains closed."
        ),
        "contradiction_detection": (
            "CONTRADICTION FOUND: In Chapter 2, Maren states she has never left "
            "the island. In Chapter 5, she recalls a childhood trip to the "
            "mainland with her mother. Severity: HIGH."
        ),
        "repair_planning": (
            "Repair strategy: Revise Chapter 2 dialogue to say Maren has not "
            "left the island *since childhood*, which reconciles the mainland "
            "memory. Blast radius: Chapter 2 only. Estimated token cost: 1200."
        ),
        "style_criticism": (
            "Voice analysis: The prose maintains a consistent melancholy tone "
            "through Chapters 1-4. Diction is appropriately mid-register. "
            "One instance of anachronistic phrasing detected in Ch3 paragraph 7."
        ),
        "evaluation_judging": (
            "Overall score: 0.82. Narrative consistency: PASS (0.90). "
            "Pacing: PASS (0.78). Voice drift: PASS (0.85). "
            "Continuity: FAIL (0.62) — unresolved setup/payoff for the compass."
        ),
    }

    def __init__(
        self,
        provider_id: str = "MOCK-001",
        model_name: str = "mock-deterministic-v1",
        responses: dict[str, str] | None = None,
        latency_ms: int = 50,
    ) -> None:
        """Initialise the mock provider.

        Args:
            provider_id: Unique identifier for this provider instance.
            model_name: Descriptive model name.
            responses: Optional mapping of task_type to response text.
                       Falls back to ``_default_responses`` for missing keys.
            latency_ms: Simulated latency to report in responses.
        """
        self._provider_id = provider_id
        self._model_name = model_name
        self._custom_responses: dict[str, str] = responses or {}
        self._latency_ms = latency_ms
        self._config = ProviderConfig(
            provider_id=provider_id,
            provider_type=ProviderType.mock,
            model_name=model_name,
            max_tokens=4096,
            temperature=0.0,
            supports_structured_output=True,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
        )

    def generate(self, prompt: str, task_type: str, **kwargs: object) -> ProviderResponse:
        """Return a deterministic response based on *task_type*.

        The response text is looked up first in any custom *responses* dict,
        then in ``_default_responses``.  If the task type is unknown a
        generic fallback is returned.
        """
        text = self._custom_responses.get(
            task_type,
            self._default_responses.get(
                task_type,
                f"[MockProvider] No canned response for task_type='{task_type}'. "
                f"Prompt length: {len(prompt)} chars.",
            ),
        )

        input_tokens = _estimate_tokens(prompt)
        output_tokens = _estimate_tokens(text)
        tokens_used = input_tokens + output_tokens
        cost = self.estimate_cost(input_tokens, output_tokens)

        return ProviderResponse(
            text=text,
            tokens_used=tokens_used,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=self._latency_ms,
            provider_id=self._provider_id,
            model_name=self._model_name,
            cost_estimate=cost,
            structured_output=None,
            raw_metadata={"task_type": task_type, "deterministic": True},
        )

    def supports_structured_output(self) -> bool:
        """Mock provider supports structured output."""
        return True

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Mock provider has zero cost."""
        return (input_tokens / 1000.0) * self._config.cost_per_1k_input + (
            output_tokens / 1000.0
        ) * self._config.cost_per_1k_output

    def get_config(self) -> ProviderConfig:
        """Return the mock provider configuration."""
        return self._config


# ---------------------------------------------------------------------------
# Offline provider
# ---------------------------------------------------------------------------


class OfflineProvider(ProviderInterface):
    """Provider that loads pre-recorded responses from JSON files on disk.

    This enables fully reproducible pipeline runs without any network access.
    Each task type maps to a JSON file in *responses_dir* named
    ``{task_type}.json``.  The JSON file must contain at minimum a ``text``
    key with the response string; optional keys ``structured_output`` and
    ``raw_metadata`` are forwarded if present.
    """

    def __init__(
        self,
        responses_dir: Path,
        provider_id: str = "OFFLINE-001",
        model_name: str = "offline-replay-v1",
    ) -> None:
        """Initialise the offline provider.

        Args:
            responses_dir: Directory containing ``{task_type}.json`` files.
            provider_id: Unique identifier for this provider instance.
            model_name: Descriptive model name.
        """
        self._responses_dir = Path(responses_dir)
        self._provider_id = provider_id
        self._model_name = model_name
        self._cache: dict[str, dict] = {}
        self._config = ProviderConfig(
            provider_id=provider_id,
            provider_type=ProviderType.offline,
            model_name=model_name,
            max_tokens=4096,
            temperature=0.0,
            supports_structured_output=True,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
        )

    def _load_response(self, task_type: str) -> dict:
        """Load and cache the response file for *task_type*."""
        if task_type not in self._cache:
            path = self._responses_dir / f"{task_type}.json"
            if not path.exists():
                raise FileNotFoundError(
                    f"No offline response file for task_type='{task_type}' " f"at {path}"
                )
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            if "text" not in data:
                raise ValueError(f"Offline response file {path} must contain a 'text' key.")
            self._cache[task_type] = data
        return self._cache[task_type]

    def generate(self, prompt: str, task_type: str, **kwargs: object) -> ProviderResponse:
        """Load a pre-recorded response from disk for the given *task_type*.

        Args:
            prompt: The original prompt (used only for token estimation).
            task_type: Determines which JSON file to load.
            **kwargs: Ignored; present for interface compliance.

        Returns:
            A ``ProviderResponse`` built from the on-disk JSON data.

        Raises:
            FileNotFoundError: If no response file exists for the task type.
            ValueError: If the response file is missing the ``text`` key.
        """
        start = time.monotonic_ns()
        data = self._load_response(task_type)
        elapsed_ms = max(1, (time.monotonic_ns() - start) // 1_000_000)

        text = data["text"]
        input_tokens = data.get("input_tokens", _estimate_tokens(prompt))
        output_tokens = data.get("output_tokens", _estimate_tokens(text))
        tokens_used = input_tokens + output_tokens
        cost = self.estimate_cost(input_tokens, output_tokens)

        return ProviderResponse(
            text=text,
            tokens_used=tokens_used,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=int(elapsed_ms),
            provider_id=self._provider_id,
            model_name=self._model_name,
            cost_estimate=cost,
            structured_output=data.get("structured_output"),
            raw_metadata=data.get("raw_metadata", {"task_type": task_type, "source": "offline"}),
        )

    def supports_structured_output(self) -> bool:
        """Offline provider supports structured output if the files contain it."""
        return True

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Offline provider has zero cost."""
        return (input_tokens / 1000.0) * self._config.cost_per_1k_input + (
            output_tokens / 1000.0
        ) * self._config.cost_per_1k_output

    def get_config(self) -> ProviderConfig:
        """Return the offline provider configuration."""
        return self._config


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------


class ProviderRegistry:
    """Central registry that manages provider instances and task routing.

    Providers are registered by a unique ``provider_id``.  Task routing maps
    a ``task_type`` string to a ``provider_id``, allowing the registry to
    return the best provider for a given task.
    """

    def __init__(self) -> None:
        self._providers: dict[str, ProviderInterface] = {}
        self._task_routing: dict[str, str] = {}

    def register(self, provider_id: str, provider: ProviderInterface) -> None:
        """Register a provider instance under *provider_id*.

        Args:
            provider_id: Unique string key for the provider.
            provider: An object implementing ``ProviderInterface``.

        Raises:
            ValueError: If a provider with the same ID is already registered.
        """
        if provider_id in self._providers:
            raise ValueError(f"Provider '{provider_id}' is already registered.")
        self._providers[provider_id] = provider

    def get(self, provider_id: str) -> ProviderInterface:
        """Retrieve a registered provider by its ID.

        Args:
            provider_id: The key used during registration.

        Returns:
            The ``ProviderInterface`` instance.

        Raises:
            KeyError: If no provider is registered under *provider_id*.
        """
        if provider_id not in self._providers:
            raise KeyError(f"No provider registered with id '{provider_id}'.")
        return self._providers[provider_id]

    def list_providers(self) -> list[str]:
        """Return a sorted list of all registered provider IDs."""
        return sorted(self._providers.keys())

    def set_task_routing(self, routing: dict[str, str]) -> None:
        """Define or update the task-type-to-provider mapping.

        Args:
            routing: A dict mapping task_type strings to provider_id strings.

        Raises:
            KeyError: If any provider_id in *routing* is not registered.
        """
        for task_type, provider_id in routing.items():
            if provider_id not in self._providers:
                raise KeyError(
                    f"Cannot route task '{task_type}' to unregistered " f"provider '{provider_id}'."
                )
        self._task_routing.update(routing)

    def get_best_for_task(self, task_type: str) -> ProviderInterface:
        """Return the provider designated for *task_type* via task routing.

        If no explicit route exists, falls back to the first registered
        provider (alphabetically by ID).

        Args:
            task_type: The task type to look up.

        Returns:
            The ``ProviderInterface`` best suited for the task.

        Raises:
            RuntimeError: If no providers are registered at all.
        """
        if not self._providers:
            raise RuntimeError("No providers are registered in the registry.")
        provider_id = self._task_routing.get(task_type)
        if provider_id and provider_id in self._providers:
            return self._providers[provider_id]
        return self._providers[sorted(self._providers.keys())[0]]


# ---------------------------------------------------------------------------
# Benchmarker
# ---------------------------------------------------------------------------


class ProviderBenchmarker:
    """Runs benchmark comparisons across providers for given scenarios.

    Uses a ``ProviderRegistry`` to resolve provider instances and generates
    ``ProviderBenchmarkResult`` and ``ProviderScorecard`` artifacts.
    """

    def __init__(self, registry: ProviderRegistry) -> None:
        """Initialise the benchmarker with a provider registry.

        Args:
            registry: The registry containing all providers to benchmark.
        """
        self._registry = registry

    def run_scenario(
        self,
        scenario_id: str,
        prompt: str,
        task_type: str,
        providers: list[str],
    ) -> list[ProviderBenchmarkResult]:
        """Run a single benchmark scenario against multiple providers.

        Each provider generates a response for the same prompt and task type.
        Results include latency, token usage, and cost.

        Args:
            scenario_id: An identifier for this benchmark scenario.
            prompt: The prompt text to send to each provider.
            task_type: The task type label for the prompt.
            providers: List of provider IDs to benchmark.

        Returns:
            A list of ``ProviderBenchmarkResult`` objects, one per provider.
        """
        results: list[ProviderBenchmarkResult] = []
        for provider_id in providers:
            provider = self._registry.get(provider_id)
            response = provider.generate(prompt, task_type)

            score = self._score_response(response, task_type)
            preview = response.text[:_PREVIEW_MAX_LENGTH]

            results.append(
                ProviderBenchmarkResult(
                    scenario_id=scenario_id,
                    provider_id=provider_id,
                    prompt_variant_id=f"{task_type}-default",
                    score=score,
                    latency_ms=response.latency_ms,
                    tokens_used=response.tokens_used,
                    cost=response.cost_estimate,
                    output_preview=preview,
                )
            )
        return results

    def build_scorecard(
        self,
        provider_id: str,
        results: list[ProviderBenchmarkResult],
    ) -> ProviderScorecard:
        """Aggregate benchmark results into a scorecard for a provider.

        Args:
            provider_id: The provider to score.
            results: Benchmark results (may include results from other
                     providers; only matching entries are used).

        Returns:
            A ``ProviderScorecard`` with aggregate metrics.
        """
        own_results = [r for r in results if r.provider_id == provider_id]
        if not own_results:
            raise ValueError(f"No benchmark results found for provider '{provider_id}'.")

        aggregate_score = sum(r.score for r in own_results) / len(own_results)
        avg_latency = sum(r.latency_ms for r in own_results) / len(own_results)
        total_cost = sum(r.cost for r in own_results)

        recommendation = self._build_recommendation(aggregate_score, avg_latency, total_cost)

        scorecard_id = _make_id("SCORE")
        metadata = _make_metadata(
            scorecard_id,
            "provider_scorecard",
            f"Benchmark scorecard for provider {provider_id}",
        )

        return ProviderScorecard(
            metadata=metadata,
            provider_id=provider_id,
            task_results=own_results,
            aggregate_score=round(aggregate_score, 4),
            avg_latency_ms=round(avg_latency, 2),
            total_cost=round(total_cost, 6),
            recommendation=recommendation,
        )

    @staticmethod
    def _score_response(response: ProviderResponse, task_type: str) -> float:
        """Compute a heuristic quality score for a provider response.

        Scoring uses response length, latency, and task-specific weighting
        to produce a normalised 0–1 score.
        """
        length_score = min(1.0, len(response.text) / 500.0)

        latency_score = max(0.0, 1.0 - (response.latency_ms / 5000.0))

        has_content = 1.0 if len(response.text.strip()) > 10 else 0.0

        task_weights: dict[str, dict[str, float]] = {
            "scene_drafting": {"length": 0.5, "latency": 0.2, "content": 0.3},
            "contradiction_detection": {"length": 0.3, "latency": 0.3, "content": 0.4},
            "evaluation_judging": {"length": 0.3, "latency": 0.2, "content": 0.5},
        }
        weights = task_weights.get(task_type, {"length": 0.4, "latency": 0.3, "content": 0.3})

        score = (
            weights["length"] * length_score
            + weights["latency"] * latency_score
            + weights["content"] * has_content
        )
        return round(min(1.0, max(0.0, score)), 4)

    @staticmethod
    def _build_recommendation(score: float, avg_latency: float, total_cost: float) -> str:
        """Generate a human-readable recommendation from aggregate metrics."""
        parts: list[str] = []

        if score >= 0.8:
            parts.append("High quality output across benchmarked scenarios.")
        elif score >= 0.5:
            parts.append("Acceptable quality; may need prompt tuning for edge cases.")
        else:
            parts.append("Below-threshold quality; not recommended for production use.")

        if avg_latency <= 200:
            parts.append("Latency is excellent.")
        elif avg_latency <= 1000:
            parts.append("Latency is within acceptable bounds.")
        else:
            parts.append("Latency is high; consider for non-interactive workloads only.")

        if total_cost <= 0.01:
            parts.append("Cost is negligible.")
        elif total_cost <= 0.50:
            parts.append("Cost is moderate.")
        else:
            parts.append("Cost is significant; budget accordingly.")

        return " ".join(parts)
