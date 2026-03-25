"""Context engineering and narrative memory assembly."""

from __future__ import annotations

import secrets
from datetime import date, datetime, timezone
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
    ) -> ContextBundle:
        """Build a ContextBundle for a given task respecting token budget."""
        overrides = context_overrides or {}
        source_order = _TASK_SOURCE_ORDER.get(task_type, list(_SOURCE_PRIORITY.keys()))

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
