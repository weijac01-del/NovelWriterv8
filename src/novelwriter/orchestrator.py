"""Graph-structured orchestration engine for the narrative pipeline.

Defines agent roles, step/graph definitions, an execution engine that
respects dependency ordering and checkpointing, and factory functions
for common pipeline configurations.
"""

from __future__ import annotations

import json
import secrets
import time
from datetime import date, datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.artifacts import CheckpointState, RunTrace, StepRecord, StepStatus
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)
from novelwriter.providers import ProviderRegistry, ProviderResponse


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_CHARS_PER_TOKEN = 4


def _make_id(prefix: str) -> str:
    """Generate an artifact ID with the given prefix and a random hex suffix."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(tz=timezone.utc).isoformat()


def _make_metadata(artifact_id: str, artifact_type: str, summary: str) -> BaseMetadata:
    """Create a standard BaseMetadata instance for orchestrator artifacts."""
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


def _estimate_tokens(text: str) -> int:
    """Estimate token count from character length (~4 chars per token)."""
    return max(1, len(text) // _CHARS_PER_TOKEN)


# ---------------------------------------------------------------------------
# Agent roles
# ---------------------------------------------------------------------------


class AgentRole(str, Enum):
    concept_strategist = "concept_strategist"
    market_analyst = "market_analyst"
    narrative_architect = "narrative_architect"
    chapter_planner = "chapter_planner"
    scene_planner = "scene_planner"
    drafter = "drafter"
    continuity_analyst = "continuity_analyst"
    qa_critic = "qa_critic"
    contradiction_detector = "contradiction_detector"
    style_critic = "style_critic"
    repair_planner = "repair_planner"
    editorial_summarizer = "editorial_summarizer"
    export_packager = "export_packager"


# ---------------------------------------------------------------------------
# Step / graph definitions
# ---------------------------------------------------------------------------


class StepDefinition(BaseModel):
    """Declares a single step in the pipeline graph."""

    model_config = ConfigDict(extra="forbid")

    step_id: str
    step_type: str
    agent_role: AgentRole
    dependencies: list[str] = Field(default_factory=list)
    provider_preference: Optional[str] = None
    task_type: str
    prompt_template: str
    retry_limit: int = 2
    timeout_seconds: int = 300


class GraphDefinition(BaseModel):
    """Directed acyclic graph of pipeline steps."""

    model_config = ConfigDict(extra="forbid")

    graph_id: str
    name: str
    steps: list[StepDefinition]
    entry_steps: list[str]
    terminal_steps: list[str]


# ---------------------------------------------------------------------------
# Execution engine
# ---------------------------------------------------------------------------


class ExecutionEngine:
    """Executes a pipeline graph with dependency ordering and checkpointing.

    Each step is dispatched to the appropriate provider, timed, and recorded.
    Checkpoint files are written after every step so that a run can be resumed
    from an arbitrary point.
    """

    def __init__(
        self,
        provider_registry: ProviderRegistry,
        checkpoint_dir: Path,
        *,
        deterministic: bool = False,
    ) -> None:
        self._registry = provider_registry
        self._checkpoint_dir = checkpoint_dir
        self._deterministic = deterministic
        self._fixed_counter = 0
        self._checkpoint_dir.mkdir(parents=True, exist_ok=True)

    # -- public API ---------------------------------------------------------

    def execute(
        self,
        graph: GraphDefinition,
        project_id: str,
        initial_context: dict,
        resume_from: Optional[str] = None,
    ) -> RunTrace:
        """Execute *graph* end-to-end, returning a complete ``RunTrace``."""
        run_id = self._next_id("RUN")
        started_at = self._timestamp()
        context: dict = dict(initial_context)
        step_index = {s.step_id: s for s in graph.steps}

        completed_ids: set[str] = set()
        step_records: list[StepRecord] = []

        if resume_from is not None:
            checkpoint = self._load_checkpoint(resume_from)
            if checkpoint is not None:
                run_id = checkpoint.run_id
                started_at = checkpoint.step_records[0].started_at if checkpoint.step_records else started_at
                context.update(checkpoint.graph_state)
                for rec in checkpoint.step_records:
                    if rec.status == StepStatus.completed:
                        completed_ids.add(rec.step_id)
                        step_records.append(rec)

        order = self._topological_sort(graph)
        total_tokens = 0
        total_cost = 0.0
        failure_step: Optional[str] = None

        for step_id in order:
            if step_id in completed_ids:
                continue

            step_def = step_index[step_id]

            deps_met = all(d in completed_ids for d in step_def.dependencies)
            if not deps_met:
                rec = StepRecord(
                    step_id=step_id,
                    step_type=step_def.step_type,
                    status=StepStatus.skipped,
                    error_message="Dependencies not met (upstream failure).",
                )
                step_records.append(rec)
                continue

            record = self._execute_step(step_def, context)
            step_records.append(record)

            if record.status == StepStatus.completed:
                completed_ids.add(step_id)
                total_tokens += record.token_count or 0
                total_cost += record.cost_estimate or 0.0
                context[step_id] = {
                    "output_artifact_ids": record.output_artifact_ids,
                    "provider_used": record.provider_used,
                }
            else:
                failure_step = step_id

            self._save_checkpoint(
                CheckpointState(
                    checkpoint_id=self._next_id("CHKPT"),
                    run_id=run_id,
                    project_id=project_id,
                    created_at=self._timestamp(),
                    step_records=list(step_records),
                    current_step=step_id,
                    graph_state=self._serialisable_context(context),
                    resume_from=step_id if record.status != StepStatus.completed else None,
                ),
            )

            if failure_step is not None:
                break

        if failure_step is None:
            remaining = [s for s in order if s not in completed_ids and s not in {r.step_id for r in step_records}]
            for sid in remaining:
                step_records.append(
                    StepRecord(
                        step_id=sid,
                        step_type=step_index[sid].step_type,
                        status=StepStatus.skipped,
                        error_message="Skipped (already past in ordering).",
                    ),
                )

        success = failure_step is None
        trace_id = self._next_id("TRACE")
        completed_at = self._timestamp()

        return RunTrace(
            metadata=_make_metadata(trace_id, "run_trace", f"Trace for run {run_id}"),
            run_id=run_id,
            project_id=project_id,
            pipeline_version="v1.0",
            provider_id="multi",
            started_at=started_at,
            completed_at=completed_at,
            steps=step_records,
            total_tokens=total_tokens,
            total_cost_estimate=total_cost,
            success=success,
            failure_step=failure_step,
        )

    # -- step execution -----------------------------------------------------

    def _execute_step(self, step_def: StepDefinition, context: dict) -> StepRecord:
        """Run a single step with retries, returning a ``StepRecord``."""
        attempts = 0
        last_error: Optional[str] = None
        step_started = self._timestamp()

        while attempts <= step_def.retry_limit:
            attempts += 1
            t0 = time.monotonic()
            try:
                provider = self._resolve_provider(step_def)
                prompt = self._render_prompt(step_def.prompt_template, context)
                response: ProviderResponse = provider.generate(prompt, step_def.task_type)
                elapsed = time.monotonic() - t0

                output_id = self._next_id("OUT")
                return StepRecord(
                    step_id=step_def.step_id,
                    step_type=step_def.step_type,
                    status=StepStatus.completed,
                    started_at=step_started,
                    completed_at=self._timestamp(),
                    duration_seconds=round(elapsed, 4),
                    input_artifact_ids=[],
                    output_artifact_ids=[output_id],
                    provider_used=response.provider_id,
                    token_count=response.tokens_used,
                    cost_estimate=response.cost_estimate,
                )
            except Exception as exc:  # noqa: BLE001
                last_error = f"Attempt {attempts}: {exc}"

        return StepRecord(
            step_id=step_def.step_id,
            step_type=step_def.step_type,
            status=StepStatus.failed,
            started_at=step_started,
            completed_at=self._timestamp(),
            duration_seconds=None,
            error_message=last_error,
        )

    # -- provider resolution ------------------------------------------------

    def _resolve_provider(self, step_def: StepDefinition):
        """Return the provider for *step_def*, honouring preferences.

        Falls back to task-based routing when the preferred provider is
        not registered.
        """
        if step_def.provider_preference:
            try:
                return self._registry.get(step_def.provider_preference)
            except KeyError:
                pass
        return self._registry.get_best_for_task(step_def.task_type)

    # -- prompt rendering ---------------------------------------------------

    @staticmethod
    def _render_prompt(template: str, context: dict) -> str:
        """Render *template* by substituting ``{key}`` placeholders from *context*.

        Unknown placeholders are left untouched so templates can reference
        keys that will only be available in later stages.
        """
        rendered = template
        for key, value in context.items():
            placeholder = "{" + key + "}"
            if placeholder in rendered:
                rendered = rendered.replace(placeholder, str(value))
        return rendered

    # -- graph helpers ------------------------------------------------------

    @staticmethod
    def _topological_sort(graph: GraphDefinition) -> list[str]:
        """Return step IDs in a valid execution order (Kahn's algorithm)."""
        in_degree: dict[str, int] = {s.step_id: 0 for s in graph.steps}
        adjacency: dict[str, list[str]] = {s.step_id: [] for s in graph.steps}
        step_ids = {s.step_id for s in graph.steps}

        for step in graph.steps:
            for dep in step.dependencies:
                if dep in step_ids:
                    adjacency[dep].append(step.step_id)
                    in_degree[step.step_id] += 1

        queue = sorted(sid for sid, deg in in_degree.items() if deg == 0)
        order: list[str] = []

        while queue:
            current = queue.pop(0)
            order.append(current)
            for neighbour in sorted(adjacency[current]):
                in_degree[neighbour] -= 1
                if in_degree[neighbour] == 0:
                    queue.append(neighbour)
            queue.sort()

        return order

    # -- checkpointing ------------------------------------------------------

    def _save_checkpoint(self, state: CheckpointState) -> Path:
        """Persist *state* as a JSON file in the checkpoint directory."""
        path = self._checkpoint_dir / f"{state.checkpoint_id}.json"
        path.write_text(json.dumps(state.model_dump(), indent=2), encoding="utf-8")
        return path

    def _load_checkpoint(self, checkpoint_id: str) -> Optional[CheckpointState]:
        """Load a ``CheckpointState`` from disk, or ``None`` if missing."""
        path = self._checkpoint_dir / f"{checkpoint_id}.json"
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return CheckpointState.model_validate(data)

    # -- deterministic / ID helpers -----------------------------------------

    def _next_id(self, prefix: str) -> str:
        if self._deterministic:
            self._fixed_counter += 1
            return f"{prefix}-{self._fixed_counter:06X}"
        return _make_id(prefix)

    def _timestamp(self) -> str:
        if self._deterministic:
            return "2025-01-01T00:00:00+00:00"
        return _now_iso()

    # -- serialisation helpers ----------------------------------------------

    @staticmethod
    def _serialisable_context(context: dict) -> dict:
        """Return a JSON-safe copy of *context*."""
        safe: dict = {}
        for key, value in context.items():
            try:
                json.dumps(value)
                safe[key] = value
            except (TypeError, ValueError):
                safe[key] = str(value)
        return safe


# ---------------------------------------------------------------------------
# Pipeline factory
# ---------------------------------------------------------------------------


class PipelineFactory:
    """Creates pre-defined ``GraphDefinition`` instances for common workflows."""

    @staticmethod
    def full_novel_pipeline() -> GraphDefinition:
        """Return the complete pipeline from concept generation to export."""
        steps = [
            StepDefinition(
                step_id="concept",
                step_type="generate_concept",
                agent_role=AgentRole.concept_strategist,
                dependencies=[],
                task_type="concept_generation",
                prompt_template="Generate a novel concept based on: {seed}",
            ),
            StepDefinition(
                step_id="market",
                step_type="market_analysis",
                agent_role=AgentRole.market_analyst,
                dependencies=["concept"],
                task_type="concept_generation",
                prompt_template="Analyse market viability for concept: {concept}",
            ),
            StepDefinition(
                step_id="spec",
                step_type="draft_spec",
                agent_role=AgentRole.narrative_architect,
                dependencies=["concept", "market"],
                task_type="spec_drafting",
                prompt_template="Draft a novel specification from concept: {concept} and market analysis: {market}",
            ),
            StepDefinition(
                step_id="chapter_plan",
                step_type="plan_chapters",
                agent_role=AgentRole.chapter_planner,
                dependencies=["spec"],
                task_type="spec_drafting",
                prompt_template="Plan chapter outlines for spec: {spec}",
            ),
            StepDefinition(
                step_id="scene_plan",
                step_type="plan_scenes",
                agent_role=AgentRole.scene_planner,
                dependencies=["chapter_plan"],
                task_type="spec_drafting",
                prompt_template="Plan scene breakdowns for chapters: {chapter_plan}",
            ),
            StepDefinition(
                step_id="draft",
                step_type="draft_scene",
                agent_role=AgentRole.drafter,
                dependencies=["scene_plan"],
                task_type="scene_drafting",
                prompt_template="Draft scenes based on scene plan: {scene_plan}",
            ),
            StepDefinition(
                step_id="continuity",
                step_type="check_continuity",
                agent_role=AgentRole.continuity_analyst,
                dependencies=["draft"],
                task_type="continuity_summary",
                prompt_template="Summarise continuity status for draft: {draft}",
            ),
            StepDefinition(
                step_id="qa",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=["draft", "continuity"],
                task_type="evaluation_judging",
                prompt_template="Evaluate quality of draft: {draft} with continuity: {continuity}",
            ),
            StepDefinition(
                step_id="contradiction",
                step_type="detect_contradictions",
                agent_role=AgentRole.contradiction_detector,
                dependencies=["draft"],
                task_type="contradiction_detection",
                prompt_template="Detect contradictions in draft: {draft}",
            ),
            StepDefinition(
                step_id="style",
                step_type="style_review",
                agent_role=AgentRole.style_critic,
                dependencies=["draft"],
                task_type="style_criticism",
                prompt_template="Critique style of draft: {draft}",
            ),
            StepDefinition(
                step_id="repair",
                step_type="plan_repairs",
                agent_role=AgentRole.repair_planner,
                dependencies=["qa", "contradiction", "style"],
                task_type="repair_planning",
                prompt_template=(
                    "Plan repairs using QA: {qa}, contradictions: {contradiction}, style: {style}"
                ),
            ),
            StepDefinition(
                step_id="editorial",
                step_type="editorial_summary",
                agent_role=AgentRole.editorial_summarizer,
                dependencies=["repair"],
                task_type="continuity_summary",
                prompt_template="Produce editorial summary after repairs: {repair}",
            ),
            StepDefinition(
                step_id="export",
                step_type="package_export",
                agent_role=AgentRole.export_packager,
                dependencies=["editorial"],
                task_type="spec_drafting",
                prompt_template="Package final export for editorial: {editorial}",
            ),
        ]
        return GraphDefinition(
            graph_id=_make_id("GRAPH"),
            name="full_novel_pipeline",
            steps=steps,
            entry_steps=["concept"],
            terminal_steps=["export"],
        )

    @staticmethod
    def chapter_pipeline(chapter_id: str) -> GraphDefinition:
        """Return a single-chapter workflow: plan → draft → QA."""
        steps = [
            StepDefinition(
                step_id=f"plan_{chapter_id}",
                step_type="plan_scenes",
                agent_role=AgentRole.scene_planner,
                dependencies=[],
                task_type="spec_drafting",
                prompt_template=f"Plan scenes for chapter {chapter_id}: {{spec}}",
            ),
            StepDefinition(
                step_id=f"draft_{chapter_id}",
                step_type="draft_scene",
                agent_role=AgentRole.drafter,
                dependencies=[f"plan_{chapter_id}"],
                task_type="scene_drafting",
                prompt_template=f"Draft chapter {chapter_id} from plan: {{plan_{chapter_id}}}",
            ),
            StepDefinition(
                step_id=f"qa_{chapter_id}",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=[f"draft_{chapter_id}"],
                task_type="evaluation_judging",
                prompt_template=f"Evaluate draft of chapter {chapter_id}: {{draft_{chapter_id}}}",
            ),
        ]
        return GraphDefinition(
            graph_id=_make_id("GRAPH"),
            name=f"chapter_pipeline_{chapter_id}",
            steps=steps,
            entry_steps=[f"plan_{chapter_id}"],
            terminal_steps=[f"qa_{chapter_id}"],
        )

    @staticmethod
    def repair_pipeline() -> GraphDefinition:
        """Return a QA → repair → revalidation workflow."""
        steps = [
            StepDefinition(
                step_id="qa_initial",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=[],
                task_type="evaluation_judging",
                prompt_template="Evaluate current draft quality: {draft}",
            ),
            StepDefinition(
                step_id="contradiction_scan",
                step_type="detect_contradictions",
                agent_role=AgentRole.contradiction_detector,
                dependencies=[],
                task_type="contradiction_detection",
                prompt_template="Scan for contradictions in: {draft}",
            ),
            StepDefinition(
                step_id="repair_plan",
                step_type="plan_repairs",
                agent_role=AgentRole.repair_planner,
                dependencies=["qa_initial", "contradiction_scan"],
                task_type="repair_planning",
                prompt_template="Plan repairs from QA: {qa_initial} and contradictions: {contradiction_scan}",
            ),
            StepDefinition(
                step_id="apply_repairs",
                step_type="draft_scene",
                agent_role=AgentRole.drafter,
                dependencies=["repair_plan"],
                task_type="scene_drafting",
                prompt_template="Apply repair plan: {repair_plan}",
            ),
            StepDefinition(
                step_id="qa_revalidation",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=["apply_repairs"],
                task_type="evaluation_judging",
                prompt_template="Re-evaluate draft after repairs: {apply_repairs}",
            ),
        ]
        return GraphDefinition(
            graph_id=_make_id("GRAPH"),
            name="repair_pipeline",
            steps=steps,
            entry_steps=["qa_initial", "contradiction_scan"],
            terminal_steps=["qa_revalidation"],
        )

    @staticmethod
    def benchmark_pipeline() -> GraphDefinition:
        """Return a provider comparison pipeline that drafts the same scene
        twice with different provider preferences.
        """
        steps = [
            StepDefinition(
                step_id="bench_concept",
                step_type="generate_concept",
                agent_role=AgentRole.concept_strategist,
                dependencies=[],
                task_type="concept_generation",
                prompt_template="Generate a benchmark concept: {seed}",
            ),
            StepDefinition(
                step_id="bench_draft_a",
                step_type="draft_scene",
                agent_role=AgentRole.drafter,
                dependencies=["bench_concept"],
                provider_preference="provider_a",
                task_type="scene_drafting",
                prompt_template="Draft a scene from concept: {bench_concept}",
            ),
            StepDefinition(
                step_id="bench_draft_b",
                step_type="draft_scene",
                agent_role=AgentRole.drafter,
                dependencies=["bench_concept"],
                provider_preference="provider_b",
                task_type="scene_drafting",
                prompt_template="Draft a scene from concept: {bench_concept}",
            ),
            StepDefinition(
                step_id="bench_eval_a",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=["bench_draft_a"],
                task_type="evaluation_judging",
                prompt_template="Evaluate benchmark draft A: {bench_draft_a}",
            ),
            StepDefinition(
                step_id="bench_eval_b",
                step_type="qa_review",
                agent_role=AgentRole.qa_critic,
                dependencies=["bench_draft_b"],
                task_type="evaluation_judging",
                prompt_template="Evaluate benchmark draft B: {bench_draft_b}",
            ),
        ]
        return GraphDefinition(
            graph_id=_make_id("GRAPH"),
            name="benchmark_pipeline",
            steps=steps,
            entry_steps=["bench_concept"],
            terminal_steps=["bench_eval_a", "bench_eval_b"],
        )
