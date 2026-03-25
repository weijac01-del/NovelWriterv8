"""Context engineering and narrative memory assembly."""

from __future__ import annotations

import secrets
from datetime import date, datetime, timezone
from itertools import groupby
from pathlib import Path
from typing import Optional

from novelwriter.artifacts import (
    ContextAssemblyReport,
    ContextBundle,
    ContextEntry,
    ContextSource,
    DriftRiskProfile,
    MemorySummary,
    NarrativeObligation,
    NarrativeObligationSet,
    RetrievalTrace,
)
from novelwriter.continuity_ledger import NarrativePresentGate
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)

_TASK_SOURCE_ORDER: dict[str, list[ContextSource]] = {
    "drafting": [
        ContextSource.canonical,
        ContextSource.scene_local,
        ContextSource.chapter_local,
        ContextSource.style,
        ContextSource.continuity,
        ContextSource.obligations,
        ContextSource.compressed_history,
    ],
    "planning": [
        ContextSource.canonical,
        ContextSource.continuity,
        ContextSource.obligations,
        ContextSource.editorial,
        ContextSource.compressed_history,
    ],
    "qa": [
        ContextSource.canonical,
        ContextSource.continuity,
        ContextSource.obligations,
        ContextSource.prior_failures,
        ContextSource.chapter_local,
    ],
    "repair": [
        ContextSource.canonical,
        ContextSource.prior_failures,
        ContextSource.continuity,
        ContextSource.obligations,
        ContextSource.editorial,
        ContextSource.compressed_history,
    ],
}

_SOURCE_PRIORITY: dict[ContextSource, int] = {
    ContextSource.canonical: 10,
    ContextSource.scene_local: 9,
    ContextSource.chapter_local: 8,
    ContextSource.style: 7,
    ContextSource.continuity: 7,
    ContextSource.obligations: 6,
    ContextSource.editorial: 6,
    ContextSource.prior_failures: 5,
    ContextSource.compressed_history: 4,
    ContextSource.retrieved: 3,
    ContextSource.dynamic: 2,
    ContextSource.corpus_window: 1,
}

_DEFAULT_TOKEN_ESTIMATES: dict[ContextSource, int] = {
    ContextSource.canonical: 500,
    ContextSource.scene_local: 300,
    ContextSource.chapter_local: 400,
    ContextSource.style: 200,
    ContextSource.continuity: 350,
    ContextSource.obligations: 250,
    ContextSource.editorial: 150,
    ContextSource.prior_failures: 200,
    ContextSource.compressed_history: 300,
    ContextSource.retrieved: 200,
    ContextSource.dynamic: 100,
    ContextSource.corpus_window: 600,
}


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _make_metadata(artifact_id: str, artifact_type: str, summary: str) -> BaseMetadata:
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


def _new_id(prefix: str) -> str:
    token = secrets.token_hex(3).upper()
    return f"{prefix}-{token}"


class ContextAssembler:
    """Assembles context bundles for different task types with budget management."""

    def __init__(self, project_dir: Path, budget: int = 8000):
        self.project_dir = project_dir
        self.budget = budget

    def assemble(
        self,
        task_type: str,
        artifact_ids: list[str],
        context_overrides: Optional[dict] = None,
        current_scene: Optional[str] = None,
        scene_order: Optional[list[str]] = None,
        artifact_scene_map: Optional[dict[str, str]] = None,
    ) -> ContextBundle:
        """Build a ContextBundle for a given task respecting token budget.

        When *current_scene* and *scene_order* are provided the assembler
        applies narrative-present gating so that only artifacts from scenes
        at or before *current_scene* are included.
        """
        overrides = context_overrides or {}
        source_order = _TASK_SOURCE_ORDER.get(task_type, list(_SOURCE_PRIORITY.keys()))

        if current_scene is not None and scene_order is not None:
            gate = NarrativePresentGate(scene_order)
            artifact_ids = gate.filter_artifacts(
                artifact_ids, artifact_scene_map or {}, current_scene
            )

        entries: list[ContextEntry] = []
        total_tokens = 0
        budget = overrides.get("budget", self.budget)

        for source in source_order:
            for artifact_id in artifact_ids:
                token_est = _DEFAULT_TOKEN_ESTIMATES.get(source, 200)
                if total_tokens + token_est > budget:
                    # Try compressed version at half cost
                    token_est = token_est // 2
                    if total_tokens + token_est > budget:
                        continue
                    compressed = True
                else:
                    compressed = False

                entry = ContextEntry(
                    source=source,
                    artifact_id=artifact_id,
                    content_key=f"{source.value}::{artifact_id}",
                    priority=_SOURCE_PRIORITY[source],
                    token_estimate=token_est,
                    compressed=compressed,
                    rationale=f"Required for {task_type} task from {source.value} source.",
                )
                entries.append(entry)
                total_tokens += token_est

        bundle_id = _new_id("CTX")
        return ContextBundle(
            metadata=_make_metadata(bundle_id, "context_bundle", f"Context bundle for {task_type}"),
            task_type=task_type,
            context_budget=budget,
            entries=entries,
            total_tokens_estimated=total_tokens,
            assembly_strategy=f"priority-ordered:{task_type}",
            assembled_at=_now_iso(),
        )

    def compress_history(self, artifact_ids: list[str]) -> MemorySummary:
        """Create a compressed memory summary from historical artifacts."""
        summary_id = _new_id("MEM")
        n = len(artifact_ids)
        return MemorySummary(
            metadata=_make_metadata(summary_id, "memory_summary", "Compressed narrative history"),
            source_artifact_ids=artifact_ids,
            compression_ratio=0.25,
            summary_text=(
                f"Compressed history of {n} artifact(s). "
                "Key facts preserved. Style constraints active. Unresolved threads tracked."
            ),
            preserved_commitments=[f"Commitment from {aid}" for aid in artifact_ids[:3]],
            preserved_constraints=["Style palette constraints preserved", "POV rules preserved"],
            unresolved_issues=[f"Thread from {artifact_ids[-1]}"] if artifact_ids else [],
        )

    def assess_drift_risk(
        self, target_id: str, reference_ids: list[str]
    ) -> DriftRiskProfile:
        """Evaluate drift risk dimensions for a target artifact."""
        profile_id = _new_id("DRIFT")
        n = len(reference_ids)
        # Heuristic: more references = lower drift risk (more anchors)
        base_risk = max(0.1, 0.8 - (n * 0.1))
        return DriftRiskProfile(
            metadata=_make_metadata(
                profile_id, "drift_risk_profile", f"Drift risk for {target_id}"
            ),
            target_artifact_id=target_id,
            risk_dimensions={
                "style_drift": round(base_risk * 0.9, 2),
                "character_drift": round(base_risk * 1.0, 2),
                "timeline_drift": round(base_risk * 0.8, 2),
                "pov_drift": round(base_risk * 0.7, 2),
                "tone_drift": round(base_risk * 0.85, 2),
            },
            overall_risk=round(base_risk, 2),
            mitigation_notes=[
                "Include canonical spec in context.",
                "Attach continuity ledger.",
                "Use style palette controls.",
            ],
        )

    def build_obligation_set(
        self, spec_id: str, obligations_raw: list[dict]
    ) -> NarrativeObligationSet:
        """Build a NarrativeObligationSet from raw obligation dicts."""
        set_id = _new_id("OBL")
        obligations = [
            NarrativeObligation(
                obligation_id=f"OBL-{i:03d}",
                type=o.get("type", "setup_payoff"),
                description=o.get("description", "Unnamed obligation"),
                introduced_in=o.get("introduced_in", spec_id),
                expected_resolution=o.get("expected_resolution", "Unknown"),
                resolved=o.get("resolved", False),
            )
            for i, o in enumerate(obligations_raw)
        ]
        resolved = sum(1 for o in obligations if o.resolved)
        rate = resolved / len(obligations) if obligations else 1.0
        return NarrativeObligationSet(
            metadata=_make_metadata(set_id, "narrative_obligation_set", "Narrative obligations"),
            obligations=obligations,
            fulfillment_rate=round(rate, 3),
        )

    def inspect_bundle(self, bundle: ContextBundle) -> ContextAssemblyReport:
        """Generate an assembly report for a context bundle."""
        report_id = _new_id("CAR")
        return ContextAssemblyReport(
            metadata=_make_metadata(
                report_id, "context_assembly_report", "Context assembly inspection"
            ),
            bundle_id=bundle.metadata.id,
            task_type=bundle.task_type,
            sources_considered=len(_SOURCE_PRIORITY),
            sources_included=len(bundle.entries),
            tokens_budget=bundle.context_budget,
            tokens_used=bundle.total_tokens_estimated,
            compression_applied=any(e.compressed for e in bundle.entries),
            retrieval_traces=[
                RetrievalTrace(
                    query=f"{bundle.task_type} context",
                    retrieved_ids=[e.artifact_id for e in bundle.entries[:5]],
                    scores=[e.priority / 10.0 for e in bundle.entries[:5]],
                    strategy="priority-ordered",
                )
            ],
        )

    # ------------------------------------------------------------------
    # Episode compression
    # ------------------------------------------------------------------

    def compress_episodes(self, scene_summaries: list[dict]) -> list[dict]:
        """Compress a list of scene summaries into episodes.

        Each scene_summary: {scene_id, chapter_id, summary_text, word_count}
        Groups consecutive scenes from the same chapter into episodes.
        Returns list of: {episode_id, chapter_id, scene_ids,
                          compressed_summary, total_words}
        """
        episodes: list[dict] = []
        for chapter_id, group in groupby(scene_summaries, key=lambda s: s["chapter_id"]):
            scenes = list(group)
            episode_id = _new_id("EP")
            compressed_summary = " ".join(s["summary_text"] for s in scenes)
            total_words = sum(s.get("word_count", 0) for s in scenes)
            episodes.append(
                {
                    "episode_id": episode_id,
                    "chapter_id": chapter_id,
                    "scene_ids": [s["scene_id"] for s in scenes],
                    "compressed_summary": compressed_summary,
                    "total_words": total_words,
                }
            )
        return episodes

    # ------------------------------------------------------------------
    # State-separation views
    # ------------------------------------------------------------------

    def build_canonical_view(
        self, spec_id: str, concept_id: str, style_id: str
    ) -> list[ContextEntry]:
        """Build canonical state entries (locked spec, concept, style controls)."""
        items = [
            (spec_id, ContextSource.canonical, "Locked narrative spec"),
            (concept_id, ContextSource.canonical, "Concept document"),
            (style_id, ContextSource.style, "Style palette controls"),
        ]
        return [
            ContextEntry(
                source=source,
                artifact_id=aid,
                content_key=f"{source.value}::{aid}",
                priority=_SOURCE_PRIORITY[source],
                token_estimate=_DEFAULT_TOKEN_ESTIMATES[source],
                compressed=False,
                rationale=rationale,
            )
            for aid, source, rationale in items
        ]

    def build_dynamic_view(
        self, ledger_entries: list[dict], obligation_ids: list[str]
    ) -> list[ContextEntry]:
        """Build dynamic state entries (continuity ledger, obligations, execution status)."""
        entries: list[ContextEntry] = []
        for le in ledger_entries:
            aid = le.get("id", _new_id("DYN"))
            entries.append(
                ContextEntry(
                    source=ContextSource.continuity,
                    artifact_id=aid,
                    content_key=f"continuity::{aid}",
                    priority=_SOURCE_PRIORITY[ContextSource.continuity],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.continuity],
                    compressed=False,
                    rationale="Continuity ledger entry for dynamic state.",
                )
            )
        for oid in obligation_ids:
            entries.append(
                ContextEntry(
                    source=ContextSource.obligations,
                    artifact_id=oid,
                    content_key=f"obligations::{oid}",
                    priority=_SOURCE_PRIORITY[ContextSource.obligations],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.obligations],
                    compressed=False,
                    rationale="Obligation tracker for dynamic state.",
                )
            )
        return entries

    def build_history_view(
        self, episode_summaries: list[dict], repair_history: list[str]
    ) -> list[ContextEntry]:
        """Build compressed history entries."""
        entries: list[ContextEntry] = []
        for ep in episode_summaries:
            eid = ep.get("episode_id", _new_id("HIST"))
            entries.append(
                ContextEntry(
                    source=ContextSource.compressed_history,
                    artifact_id=eid,
                    content_key=f"compressed_history::{eid}",
                    priority=_SOURCE_PRIORITY[ContextSource.compressed_history],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.compressed_history],
                    compressed=True,
                    rationale="Compressed episode summary.",
                )
            )
        for rid in repair_history:
            entries.append(
                ContextEntry(
                    source=ContextSource.prior_failures,
                    artifact_id=rid,
                    content_key=f"prior_failures::{rid}",
                    priority=_SOURCE_PRIORITY[ContextSource.prior_failures],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.prior_failures],
                    compressed=False,
                    rationale="Prior repair record.",
                )
            )
        return entries

    def build_task_local_view(
        self,
        task_type: str,
        scene_id: Optional[str] = None,
        chapter_id: Optional[str] = None,
        qa_findings: Optional[list[str]] = None,
        repair_instructions: Optional[list[str]] = None,
    ) -> list[ContextEntry]:
        """Build task-local context entries."""
        entries: list[ContextEntry] = []
        if scene_id is not None:
            entries.append(
                ContextEntry(
                    source=ContextSource.scene_local,
                    artifact_id=scene_id,
                    content_key=f"scene_local::{scene_id}",
                    priority=_SOURCE_PRIORITY[ContextSource.scene_local],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.scene_local],
                    compressed=False,
                    rationale=f"Scene-local context for {task_type} task.",
                )
            )
        if chapter_id is not None:
            entries.append(
                ContextEntry(
                    source=ContextSource.chapter_local,
                    artifact_id=chapter_id,
                    content_key=f"chapter_local::{chapter_id}",
                    priority=_SOURCE_PRIORITY[ContextSource.chapter_local],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.chapter_local],
                    compressed=False,
                    rationale=f"Chapter-local context for {task_type} task.",
                )
            )
        for qf in qa_findings or []:
            entries.append(
                ContextEntry(
                    source=ContextSource.editorial,
                    artifact_id=qf,
                    content_key=f"editorial::{qf}",
                    priority=_SOURCE_PRIORITY[ContextSource.editorial],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.editorial],
                    compressed=False,
                    rationale=f"QA finding for {task_type} task.",
                )
            )
        for ri in repair_instructions or []:
            entries.append(
                ContextEntry(
                    source=ContextSource.prior_failures,
                    artifact_id=ri,
                    content_key=f"prior_failures::{ri}",
                    priority=_SOURCE_PRIORITY[ContextSource.prior_failures],
                    token_estimate=_DEFAULT_TOKEN_ESTIMATES[ContextSource.prior_failures],
                    compressed=False,
                    rationale=f"Repair instruction for {task_type} task.",
                )
            )
        return entries

    # ------------------------------------------------------------------
    # Full state-separated assembly
    # ------------------------------------------------------------------

    def assemble_full(
        self,
        task_type: str,
        canonical_ids: list[str],
        dynamic_ids: list[str],
        history_ids: list[str],
        task_local_ids: list[str],
        budget: Optional[int] = None,
        current_scene: Optional[str] = None,
        scene_order: Optional[list[str]] = None,
    ) -> ContextBundle:
        """Assemble a context bundle with explicit state separation.

        Prioritises canonical > task_local > dynamic > history within budget.
        """
        effective_budget = budget if budget is not None else self.budget

        # Map each layer to (ids, source, priority-rank for ordering)
        layers: list[tuple[list[str], ContextSource]] = [
            (canonical_ids, ContextSource.canonical),
            (task_local_ids, ContextSource.scene_local),
            (dynamic_ids, ContextSource.dynamic),
            (history_ids, ContextSource.compressed_history),
        ]

        # Apply narrative-present gating across all id lists if requested.
        if current_scene is not None and scene_order is not None:
            gate = NarrativePresentGate(scene_order)
            # Gating uses a simple identity map (artifact_id == scene_id)
            # for callers that don't pass a separate artifact_scene_map.
            all_ids = canonical_ids + dynamic_ids + history_ids + task_local_ids
            id_scene_map = {aid: aid for aid in all_ids}
            layers = [
                (gate.filter_artifacts(ids, id_scene_map, current_scene), src)
                for ids, src in layers
            ]

        entries: list[ContextEntry] = []
        total_tokens = 0

        for ids, source in layers:
            priority = _SOURCE_PRIORITY.get(source, 1)
            token_est = _DEFAULT_TOKEN_ESTIMATES.get(source, 200)
            for aid in ids:
                if total_tokens + token_est > effective_budget:
                    half = token_est // 2
                    if total_tokens + half > effective_budget:
                        continue
                    token_est = half
                    compressed = True
                else:
                    compressed = False
                entries.append(
                    ContextEntry(
                        source=source,
                        artifact_id=aid,
                        content_key=f"{source.value}::{aid}",
                        priority=priority,
                        token_estimate=token_est,
                        compressed=compressed,
                        rationale=f"State-separated {source.value} entry for {task_type}.",
                    )
                )
                total_tokens += token_est

        bundle_id = _new_id("CTX")
        return ContextBundle(
            metadata=_make_metadata(
                bundle_id, "context_bundle", f"State-separated bundle for {task_type}"
            ),
            task_type=task_type,
            context_budget=effective_budget,
            entries=entries,
            total_tokens_estimated=total_tokens,
            assembly_strategy=f"state-separated:{task_type}",
            assembled_at=_now_iso(),
        )
