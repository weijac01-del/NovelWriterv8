"""Execution engine — drives stage-based, artifact-aware execution.

The ``ExecutionEngine`` is the controlled execution backbone:
it takes structured upstream artifacts, drives stage-specific
generation, and produces explicit outputs with inspectable lineage.

Key properties:
- Variable-first: every prompt is built from explicit artifacts.
- Stage-based: runs proceed through an ordered chain of stages.
- Checkpointable: runs can pause and resume at stage boundaries.
- Non-destructive: regeneration preserves originals by default.
- Traceable: every run emits durable metadata for audit.
"""

from __future__ import annotations

import json
import logging
import secrets
import time
from pathlib import Path
from typing import Any

from novelwriter.execution.checkpoint import CheckpointManager
from novelwriter.execution.models import (
    ArtifactRef,
    CheckpointState,
    ExecutionRun,
    RegenerationRequest,
    RunStatus,
    StageOutcome,
    _now_iso,
)
from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
from novelwriter.stages.contracts import StageContract
from novelwriter.stages.prompts import PromptAssembler
from novelwriter.stages.registry import StageRegistry

logger = logging.getLogger(__name__)


def _make_artifact_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


class _StageExecutionResult:
    """Internal container for the outcome of a single stage execution."""

    __slots__ = ("outcome", "artifact")

    def __init__(
        self, outcome: StageOutcome, artifact: ArtifactRef | None = None
    ) -> None:
        self.outcome = outcome
        self.artifact = artifact


class ExecutionEngine:
    """Controlled execution backbone for the NovelWriter pipeline.

    The engine takes structured upstream artifacts, applies stage
    contracts, assembles prompts from explicit variables, calls
    the provider adapter, and emits traceable outputs at every step.

    Usage::

        registry = StageRegistry.with_defaults()
        adapter = ExecutionProviderAdapter()
        engine = ExecutionEngine(registry=registry, provider=adapter)

        run = engine.execute_chain(
            stage_ids=["concept_refinement", "novel_spec_synthesis"],
            initial_artifacts={"SEED-001": ArtifactRef(...)},
        )
    """

    def __init__(
        self,
        *,
        registry: StageRegistry,
        provider: ExecutionProviderAdapter,
        checkpoint_manager: CheckpointManager | None = None,
        evidence_dir: Path | None = None,
    ) -> None:
        self._registry = registry
        self._provider = provider
        self._checkpointer = checkpoint_manager or CheckpointManager()
        self._prompt_assembler = PromptAssembler()
        self._evidence_dir = evidence_dir

    @property
    def registry(self) -> StageRegistry:
        return self._registry

    @property
    def provider(self) -> ExecutionProviderAdapter:
        return self._provider

    # ------------------------------------------------------------------
    # Full chain execution
    # ------------------------------------------------------------------

    def execute_chain(
        self,
        *,
        stage_ids: list[str],
        initial_artifacts: dict[str, ArtifactRef],
        run_id: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> ExecutionRun:
        """Execute an ordered chain of stages, returning a full ExecutionRun.

        Parameters
        ----------
        stage_ids:
            Ordered list of stage IDs to execute.
        initial_artifacts:
            Input artifacts keyed by artifact ID.
        run_id:
            Optional run ID (auto-generated if empty).
        metadata:
            Additional metadata to attach to the run.
        """
        missing = self._registry.validate_chain(stage_ids)
        if missing:
            raise ValueError(f"Unknown stage IDs: {missing}")

        run = ExecutionRun(
            run_id=run_id or f"EXEC-{secrets.token_hex(4).upper()}",
            stage_chain=list(stage_ids),
            source_artifacts=dict(initial_artifacts),
            metadata=metadata or {},
        )
        run.status = RunStatus.running
        current_artifacts: dict[str, ArtifactRef] = dict(initial_artifacts)

        for stage_id in stage_ids:
            result = self._execute_stage(
                stage_id=stage_id,
                artifacts=current_artifacts,
                run_id=run.run_id,
            )
            run.stage_outcomes.append(result.outcome)

            if result.outcome.status == RunStatus.failed:
                run.status = RunStatus.failed
                run.completed_at = _now_iso()
                self._save_checkpoint(run, current_artifacts)
                self._persist_evidence(run)
                return run

            # Track produced artifact explicitly
            if result.artifact is not None:
                run.produced_artifacts[result.artifact.artifact_id] = result.artifact
                current_artifacts[result.artifact.artifact_id] = result.artifact

            # Save checkpoint at stage boundary
            self._save_checkpoint(run, current_artifacts)

        run.status = RunStatus.completed
        run.completed_at = _now_iso()
        self._persist_evidence(run)
        return run

    # ------------------------------------------------------------------
    # Resume from checkpoint
    # ------------------------------------------------------------------

    def resume_from_checkpoint(
        self,
        run_id: str,
        *,
        remaining_stages: list[str] | None = None,
    ) -> ExecutionRun | None:
        """Resume an execution run from a persisted checkpoint.

        Parameters
        ----------
        run_id:
            The run to resume.
        remaining_stages:
            If provided, use these as the remaining chain.
            Otherwise, derive from the checkpoint state.
        """
        checkpoint = self._checkpointer.load(run_id)
        if checkpoint is None:
            logger.warning("No checkpoint found for run %s", run_id)
            return None

        if remaining_stages is None:
            remaining_stages = []
            if checkpoint.next_stage_id:
                all_ids = self._registry.list_ids()
                try:
                    idx = all_ids.index(checkpoint.next_stage_id)
                    remaining_stages = all_ids[idx:]
                except ValueError:
                    remaining_stages = [checkpoint.next_stage_id]

        if not remaining_stages:
            logger.info("Checkpoint %s is already complete", run_id)
            return None

        return self.execute_chain(
            stage_ids=remaining_stages,
            initial_artifacts=dict(checkpoint.artifacts),
            run_id=run_id,
            metadata={"resumed_from_checkpoint": True},
        )

    # ------------------------------------------------------------------
    # Bounded regeneration
    # ------------------------------------------------------------------

    def regenerate(
        self,
        request: RegenerationRequest,
        *,
        artifacts: dict[str, ArtifactRef],
        run_id: str = "",
    ) -> tuple[ExecutionRun, ArtifactRef | None]:
        """Regenerate a bounded artifact for a specific stage.

        The original artifact is preserved (non-destructive default).
        A new versioned artifact is produced with lineage back to the
        original.

        Returns
        -------
        tuple of (ExecutionRun, new_artifact or None if failed)
        """
        self._registry.get(request.target_stage_id)  # validate exists

        original = artifacts.get(request.target_artifact_id)

        run = ExecutionRun(
            run_id=run_id or f"REGEN-{secrets.token_hex(4).upper()}",
            stage_chain=[request.target_stage_id],
            source_artifacts=dict(artifacts),
            metadata={
                "regeneration": True,
                "target_artifact_id": request.target_artifact_id,
                "reason": request.reason,
                "preserve_original": request.preserve_original,
            },
        )
        run.status = RunStatus.running

        result = self._execute_stage(
            stage_id=request.target_stage_id,
            artifacts=artifacts,
            run_id=run.run_id,
        )
        run.stage_outcomes.append(result.outcome)

        if result.outcome.status == RunStatus.failed:
            run.status = RunStatus.failed
            run.completed_at = _now_iso()
            self._persist_evidence(run)
            return run, None

        run.status = RunStatus.completed
        run.completed_at = _now_iso()

        new_artifact: ArtifactRef | None = None
        if result.artifact is not None:
            new_artifact = result.artifact
            new_artifact.parent_artifact_id = request.target_artifact_id
            if original:
                new_artifact.version = original.version + 1
            run.produced_artifacts[new_artifact.artifact_id] = new_artifact

        self._persist_evidence(run)
        return run, new_artifact

    # ------------------------------------------------------------------
    # Single-stage execution (internal)
    # ------------------------------------------------------------------

    def _execute_stage(
        self,
        *,
        stage_id: str,
        artifacts: dict[str, ArtifactRef],
        run_id: str,
    ) -> _StageExecutionResult:
        """Execute a single stage and return the outcome with any produced artifact."""
        contract = self._registry.get(stage_id)
        started = _now_iso()
        start_time = time.monotonic()

        # Validate input contract
        artifact_contents = self._collect_artifact_contents(artifacts, contract)
        errors = self._validate_input(contract, artifact_contents)
        if errors:
            logger.warning(
                "Input validation failed for stage %s: %s", stage_id, errors
            )

        # Assemble prompt
        prompt = self._prompt_assembler.assemble(
            contract=contract,
            artifacts=artifact_contents,
        )

        # Call provider
        provider_result = self._provider.execute(
            system_message=prompt.system_message,
            user_message=prompt.user_message,
            stage_name=stage_id,
            run_id=run_id,
        )

        elapsed = int((time.monotonic() - start_time) * 1000)

        if not provider_result.success:
            outcome = StageOutcome(
                stage_id=stage_id,
                status=RunStatus.failed,
                started_at=started,
                completed_at=_now_iso(),
                duration_ms=elapsed,
                input_artifact_ids=list(artifacts.keys()),
                provider_id=provider_result.provider_id,
                model_name=provider_result.model_name,
                inference_record_id=provider_result.inference_record_id,
                error_message=provider_result.error_message,
            )
            return _StageExecutionResult(outcome)

        # Create output artifact
        output_artifact = self._create_output_artifact(
            contract=contract,
            text=provider_result.text,
            run_id=run_id,
            stage_id=stage_id,
        )

        outcome = StageOutcome(
            stage_id=stage_id,
            status=RunStatus.completed,
            started_at=started,
            completed_at=_now_iso(),
            duration_ms=elapsed,
            input_artifact_ids=list(artifacts.keys()),
            output_artifact_ids=[output_artifact.artifact_id],
            provider_id=provider_result.provider_id,
            model_name=provider_result.model_name,
            inference_record_id=provider_result.inference_record_id,
        )
        return _StageExecutionResult(outcome, output_artifact)

    # ------------------------------------------------------------------
    # Artifact helpers
    # ------------------------------------------------------------------

    def _collect_artifact_contents(
        self,
        artifacts: dict[str, ArtifactRef],
        contract: StageContract,
    ) -> dict[str, dict[str, Any]]:
        """Collect artifact contents, prioritising matching types."""
        result: dict[str, dict[str, Any]] = {}
        for aid, ref in artifacts.items():
            if ref.content:
                result[aid] = ref.content
        return result

    def _validate_input(
        self,
        contract: StageContract,
        artifact_contents: dict[str, dict[str, Any]],
    ) -> list[str]:
        """Validate input artifacts against the stage contract."""
        all_keys: set[str] = set()
        for content in artifact_contents.values():
            all_keys.update(content.keys())
        return [
            f for f in contract.input_contract.required_fields
            if f not in all_keys
        ]

    def _create_output_artifact(
        self,
        *,
        contract: StageContract,
        text: str,
        run_id: str,
        stage_id: str,
    ) -> ArtifactRef:
        """Create an ArtifactRef from stage output text."""
        artifact_id = _make_artifact_id(
            contract.output_contract.artifact_type.upper().replace("_", "-")
        )

        # Try to parse as JSON for structured content
        content: dict[str, Any]
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                content = parsed
            else:
                content = {"text": text, "parsed": parsed}
        except (json.JSONDecodeError, TypeError):
            content = {"text": text, "word_count": len(text.split())}

        return ArtifactRef(
            artifact_id=artifact_id,
            artifact_type=contract.output_contract.artifact_type,
            stage_id=stage_id,
            run_id=run_id,
            content=content,
        )

    # ------------------------------------------------------------------
    # Checkpoint and evidence
    # ------------------------------------------------------------------

    def _save_checkpoint(
        self,
        run: ExecutionRun,
        current_artifacts: dict[str, ArtifactRef],
    ) -> None:
        """Save a checkpoint at the current stage boundary."""
        completed = [
            o.stage_id for o in run.stage_outcomes
            if o.status == RunStatus.completed
        ]
        # Determine next stage
        next_stage = ""
        if completed:
            last_completed = completed[-1]
            try:
                idx = run.stage_chain.index(last_completed)
                if idx + 1 < len(run.stage_chain):
                    next_stage = run.stage_chain[idx + 1]
            except ValueError:
                pass

        run.checkpoint = CheckpointState(
            run_id=run.run_id,
            completed_stages=completed,
            next_stage_id=next_stage,
            artifacts=dict(current_artifacts),
        )
        self._checkpointer.save(run.checkpoint)

    def _persist_evidence(self, run: ExecutionRun) -> None:
        """Write execution evidence to disk for later audit."""
        if self._evidence_dir is None:
            return
        try:
            self._evidence_dir.mkdir(parents=True, exist_ok=True)
            path = self._evidence_dir / f"{run.run_id}.evidence.json"
            path.write_text(
                json.dumps(run.to_evidence(), indent=2, default=str),
                encoding="utf-8",
            )
        except Exception:
            logger.debug(
                "Failed to persist evidence for %s", run.run_id, exc_info=True
            )
