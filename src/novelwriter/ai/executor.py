"""AI executor — orchestrates providers, prompts, and record-keeping.

The ``AIExecutor`` is the single entry-point for all AI inference in the
pipeline.  It resolves the provider for each call, renders prompts from
the registry, captures structured ``InferenceRecord`` artifacts, and
persists them when configured to do so.
"""

from __future__ import annotations

import json
import logging
import uuid
from pathlib import Path
from typing import Any

from novelwriter.ai.models import (
    AILayerConfig,
    AIMode,
    InferenceRecord,
    InferenceStatus,
    RunUsageSummary,
    StageConfig,
)
from novelwriter.ai.prompts import PromptRegistry
from novelwriter.ai.providers import (
    AIProviderRegistry,
    GitHubModelsProvider,
    MockAIProvider,
)

logger = logging.getLogger(__name__)


class AIExecutor:
    """Orchestrates AI inference calls across the pipeline.

    Typical usage::

        config = AILayerConfig(mode=AIMode.mock)
        executor = AIExecutor(config)
        record = executor.run_stage(
            stage_config=StageConfig(
                stage_name="drafting",
                model_id="gpt-4o-mini",
                prompt_id="drafting",
            ),
            variables={"chapter_outline": "...", "context": "..."},
            run_id="run-001",
        )
        print(record.output_payload)

    Parameters
    ----------
    config:
        Top-level AI layer configuration.
    provider_registry:
        Optional pre-built provider registry (auto-configured if omitted).
    prompt_registry:
        Optional pre-built prompt registry (loads defaults if omitted).
    """

    def __init__(
        self,
        config: AILayerConfig | None = None,
        *,
        provider_registry: AIProviderRegistry | None = None,
        prompt_registry: PromptRegistry | None = None,
    ) -> None:
        self._config = config or AILayerConfig()
        self._records: list[InferenceRecord] = []
        if provider_registry is not None:
            self._providers = provider_registry
        else:
            self._providers = self._build_providers()
        if prompt_registry is not None:
            self._prompts = prompt_registry
        else:
            self._prompts = PromptRegistry.load_defaults()

    # ------------------------------------------------------------------
    # Provider auto-configuration
    # ------------------------------------------------------------------

    def _build_providers(self) -> AIProviderRegistry:
        """Configure providers based on the current mode."""
        registry = AIProviderRegistry()

        if self._config.mode == AIMode.mock:
            registry.register(MockAIProvider(), default=True)

        elif self._config.mode == AIMode.real:
            # Real mode must remain real-only unless a caller explicitly
            # provides a custom registry that includes additional providers.
            gh = GitHubModelsProvider(
                token_env=self._config.github_token_env,
                api_base_url=self._config.api_base_url,
                default_model=self._config.default_model,
                timeout_seconds=self._config.timeout_seconds,
                max_retries=self._config.max_retries,
            )
            registry.register(gh, default=True)

        elif self._config.mode == AIMode.offline:
            registry.register(MockAIProvider(), default=True)

        return registry

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def config(self) -> AILayerConfig:
        """Return the current configuration."""
        return self._config

    @property
    def records(self) -> list[InferenceRecord]:
        """Return all inference records captured in this executor."""
        return list(self._records)

    @property
    def providers(self) -> AIProviderRegistry:
        """Return the provider registry."""
        return self._providers

    @property
    def prompts(self) -> PromptRegistry:
        """Return the prompt registry."""
        return self._prompts

    def run_stage(
        self,
        stage_config: StageConfig,
        variables: dict[str, str],
        *,
        run_id: str = "",
    ) -> InferenceRecord:
        """Execute an AI inference call for a pipeline stage.

        Parameters
        ----------
        stage_config:
            Configuration for this specific stage call.
        variables:
            Template variables for prompt rendering.
        run_id:
            Optional parent run identifier for traceability.

        Returns
        -------
        InferenceRecord with the full context and result of the call.
        """
        record_id = f"inf-{uuid.uuid4().hex[:12]}"

        # Resolve prompt — use registry if available, else build inline
        try:
            system_msg, user_msg = self._resolve_prompt(
                stage_config.prompt_id, stage_config.stage_name, variables
            )
        except RuntimeError as exc:
            record = InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_config.stage_name,
                provider_id="none",
                model_name=stage_config.model_id,
                prompt_id=stage_config.prompt_id,
                input_payload="",
                status=InferenceStatus.inference_failure,
                error_message=str(exc),
            )
            self._records.append(record)
            self._maybe_persist(record)
            return record

        # Try primary provider
        provider = self._providers.get_available()
        if provider is None:
            record = InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_config.stage_name,
                provider_id="none",
                model_name=stage_config.model_id,
                prompt_id=stage_config.prompt_id,
                input_payload=user_msg,
                status=InferenceStatus.no_provider,
                error_message="No providers available.",
            )
            self._records.append(record)
            self._maybe_persist(record)
            return record

        record = self._call_provider(
            provider=provider,
            stage_config=stage_config,
            system_msg=system_msg,
            user_msg=user_msg,
            record_id=record_id,
            run_id=run_id,
        )

        # Fallback to mock if primary failed and config allows
        if (
            record.status != InferenceStatus.success
            and stage_config.fallback_to_mock
            and provider.provider_id != "mock-ai"
        ):
            if self._config.mode == AIMode.real:
                logger.warning(
                    "Stage '%s' requested mock fallback in real mode; refusing downgrade.",
                    stage_config.stage_name,
                )
            else:
                logger.warning(
                    "Stage '%s' failed with %s on %s — falling back to mock.",
                    stage_config.stage_name,
                    record.status.value,
                    provider.provider_id,
                )
                mock_ids = self._providers.list_ids()
                mock = self._providers.get("mock-ai") if "mock-ai" in mock_ids else None
                if mock is not None:
                    fallback_record = self._call_provider(
                        provider=mock,
                        stage_config=stage_config,
                        system_msg=system_msg,
                        user_msg=user_msg,
                        record_id=f"inf-{uuid.uuid4().hex[:12]}",
                        run_id=run_id,
                    )
                    if fallback_record.status == InferenceStatus.success:
                        fallback_record.status = InferenceStatus.fallback_used
                    self._records.append(record)  # keep the failed attempt
                    self._maybe_persist(record)
                    record = fallback_record

        self._records.append(record)
        self._maybe_persist(record)
        return record

    def run_inference(
        self,
        *,
        stage_name: str,
        system_message: str,
        user_message: str,
        model_id: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        run_id: str = "",
        stage_hint: str = "",
    ) -> InferenceRecord:
        """Low-level inference call with explicit messages (no prompt lookup).

        This is useful when the caller has already rendered the prompt or
        wants direct control over system/user messages.
        """
        stage_config = StageConfig(
            stage_name=stage_name,
            model_id=model_id or self._config.default_model,
            prompt_id="inline",
            temperature=temperature,
            max_tokens=max_tokens,
        )
        record_id = f"inf-{uuid.uuid4().hex[:12]}"

        provider = self._providers.get_available()
        if provider is None:
            record = InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_name,
                provider_id="none",
                model_name=stage_config.model_id,
                prompt_id="inline",
                input_payload=user_message,
                status=InferenceStatus.no_provider,
                error_message="No providers available.",
            )
            self._records.append(record)
            return record

        record = self._call_provider(
            provider=provider,
            stage_config=stage_config,
            system_msg=system_message,
            user_msg=user_message,
            record_id=record_id,
            run_id=run_id,
            stage_hint=stage_hint or stage_name,
        )
        self._records.append(record)
        self._maybe_persist(record)
        return record

    def get_usage_summary(self, run_id: str = "") -> RunUsageSummary:
        """Compute aggregate usage statistics for records in this executor.

        Parameters
        ----------
        run_id:
            If provided, filters to only records matching this run.
        """
        relevant = [r for r in self._records if not run_id or r.run_id == run_id]

        summary = RunUsageSummary(
            run_id=run_id or "all",
            total_calls=len(relevant),
        )
        stage_breakdown: dict[str, dict[str, Any]] = {}

        for r in relevant:
            if r.status in (InferenceStatus.success, InferenceStatus.fallback_used):
                summary.successful_calls += 1
            else:
                summary.failed_calls += 1

            summary.total_input_tokens += r.input_tokens
            summary.total_output_tokens += r.output_tokens
            summary.total_tokens += r.total_tokens
            summary.total_latency_ms += r.latency_ms
            summary.total_cost_usd += r.cost_estimate_usd

            if r.stage_name not in stage_breakdown:
                stage_breakdown[r.stage_name] = {
                    "calls": 0,
                    "tokens": 0,
                    "latency_ms": 0,
                    "cost_usd": 0.0,
                }
            sb = stage_breakdown[r.stage_name]
            sb["calls"] += 1
            sb["tokens"] += r.total_tokens
            sb["latency_ms"] += r.latency_ms
            sb["cost_usd"] += r.cost_estimate_usd

        summary.stage_breakdown = stage_breakdown
        return summary

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _resolve_prompt(
        self, prompt_id: str, stage_name: str, variables: dict[str, str]
    ) -> tuple[str, str]:
        """Resolve and render a prompt from the registry.

        Raises RuntimeError if the prompt is not registered, regardless of mode.
        The executor must not fabricate prompts, as this creates split-brain
        behavior where mock/offline modes silently produce different prompts
        than real mode would use.
        """
        try:
            return self._prompts.render(prompt_id, variables)
        except KeyError as exc:
            raise RuntimeError(
                f"Prompt '{prompt_id}' is not registered for stage '{stage_name}'."
            ) from exc

    def _call_provider(
        self,
        *,
        provider: Any,
        stage_config: StageConfig,
        system_msg: str,
        user_msg: str,
        record_id: str,
        run_id: str,
        stage_hint: str = "",
    ) -> InferenceRecord:
        """Execute a single provider call and wrap result in an InferenceRecord."""
        try:
            result = provider.complete(
                system_message=system_msg,
                user_message=user_msg,
                model=stage_config.model_id or None,
                temperature=stage_config.temperature,
                max_tokens=stage_config.max_tokens,
                top_p=stage_config.top_p,
                stage_hint=stage_hint or stage_config.stage_name,
            )

            text = result.get("text", "")
            input_tokens = result.get("input_tokens", 0)
            output_tokens = result.get("output_tokens", 0)
            total_tokens = input_tokens + output_tokens
            latency_ms = result.get("latency_ms", 0)

            # Try to parse JSON if the output_parser suggests structured output
            parsed = None
            if stage_config.output_parser not in ("text", "inline"):
                try:
                    parsed = json.loads(text)
                except (json.JSONDecodeError, TypeError):
                    parsed = None

            return InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_config.stage_name,
                provider_id=provider.provider_id,
                model_name=result.get("model", stage_config.model_id),
                prompt_id=stage_config.prompt_id,
                input_payload=user_msg,
                output_payload=text,
                parsed_result=parsed,
                status=InferenceStatus.success,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost_estimate_usd=self._estimate_cost(input_tokens, output_tokens),
            )

        except RuntimeError as exc:
            error_msg = str(exc)
            if "auth" in error_msg.lower() or "401" in error_msg:
                status = InferenceStatus.provider_auth_failure
            elif "timeout" in error_msg.lower():
                status = InferenceStatus.timeout
            else:
                status = InferenceStatus.inference_failure

            return InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_config.stage_name,
                provider_id=provider.provider_id,
                model_name=stage_config.model_id,
                prompt_id=stage_config.prompt_id,
                input_payload=user_msg,
                status=status,
                error_message=error_msg,
            )

        except Exception as exc:
            return InferenceRecord(
                record_id=record_id,
                run_id=run_id,
                stage_name=stage_config.stage_name,
                provider_id=provider.provider_id,
                model_name=stage_config.model_id,
                prompt_id=stage_config.prompt_id,
                input_payload=user_msg,
                status=InferenceStatus.inference_failure,
                error_message=f"Unexpected error: {exc}",
            )

    @staticmethod
    def _estimate_cost(input_tokens: int, output_tokens: int) -> float:
        """Estimate USD cost using approximate GPT-4o-mini pricing.

        Pricing (approximate):
        - Input:  $0.15 per 1M tokens
        - Output: $0.60 per 1M tokens
        """
        input_cost = (input_tokens / 1_000_000) * 0.15
        output_cost = (output_tokens / 1_000_000) * 0.60
        return round(input_cost + output_cost, 8)

    def _maybe_persist(self, record: InferenceRecord) -> None:
        """Write a record to disk if persistence is enabled.

        Raises RuntimeError when persistence is enabled but the write fails,
        ensuring callers are not misled into thinking the record was persisted.
        Audit flags are set before raising so the failure is captured in the
        record itself for forensic analysis.
        """
        if not self._config.persist_records:
            return
        try:
            records_dir = Path(self._config.records_dir)
            records_dir.mkdir(parents=True, exist_ok=True)
            path = records_dir / f"{record.record_id}.json"
            path.write_text(
                record.model_dump_json(indent=2),
                encoding="utf-8",
            )
        except Exception as exc:
            record.audit_persisted = False
            record.audit_persistence_error = str(exc)
            logger.error("Failed to persist record %s: %s", record.record_id, exc)
            raise RuntimeError(
                f"Inference record persistence failed for {record.record_id}: {exc}"
            ) from exc
