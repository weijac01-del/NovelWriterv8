"""Program E – Bounded Repair Engine.

Diagnoses narrative issues from evaluation reports, clusters them,
estimates blast-radius, selects repair strategies, and executes
minimal-scope fixes via the provider layer.
"""

from __future__ import annotations

import secrets
from collections import defaultdict
from datetime import UTC, date, datetime

import re

from novelwriter.artifacts import (
    BlastRadiusEstimate,
    CandidateFixSet,
    CandidatePatch,
    EvalFamily,
    EvalIssue,
    EvalReport,
    EvalSeverity,
    IssueCluster,
    IssueReport,
    RegressionCheckReport,
    RepairExecutionReport,
    RepairPlan,
    RepairStrategy,
    StepRecord,
    StepStatus,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)
from novelwriter.providers import ProviderRegistry

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _make_id(prefix: str) -> str:
    """Generate a stable artifact ID with the given prefix."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _make_metadata(
    artifact_id: str,
    artifact_type: str,
    summary: str,
    depends_on: list[str] | None = None,
) -> BaseMetadata:
    """Create a standard BaseMetadata for repair artifacts."""
    today = date.today()
    return BaseMetadata(
        id=artifact_id,
        type=artifact_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=depends_on or [],
        tags=[artifact_type],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


def _utcnow_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(UTC).isoformat()


_SEVERITY_RANK: dict[EvalSeverity, int] = {
    EvalSeverity.info: 0,
    EvalSeverity.low: 1,
    EvalSeverity.medium: 2,
    EvalSeverity.high: 3,
    EvalSeverity.critical: 4,
}

_FAMILY_TO_STRATEGIES: dict[EvalFamily, list[RepairStrategy]] = {
    EvalFamily.narrative_consistency: [
        RepairStrategy.fix_contradiction,
        RepairStrategy.patch_continuity,
    ],
    EvalFamily.contradiction_detection: [
        RepairStrategy.fix_contradiction,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.continuity_integrity: [
        RepairStrategy.patch_continuity,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.obligation_fulfillment: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.rewrite_chapter_packet,
    ],
    EvalFamily.pacing: [
        RepairStrategy.rewrite_chapter_packet,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.voice_style_drift: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.rewrite_chapter_packet,
    ],
    EvalFamily.pov_consistency: [
        RepairStrategy.repair_pov,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.character_coherence: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.fix_contradiction,
    ],
    EvalFamily.chapter_effectiveness: [
        RepairStrategy.rewrite_chapter_packet,
        RepairStrategy.rewrite_ending,
    ],
    EvalFamily.arc_progression: [
        RepairStrategy.rewrite_chapter_packet,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.commercial_positioning: [
        RepairStrategy.escalate_human,
    ],
    EvalFamily.originality: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.escalate_human,
    ],
    EvalFamily.structure_quality: [
        RepairStrategy.rewrite_chapter_packet,
        RepairStrategy.regenerate_scene,
    ],
    EvalFamily.reveal_timing: [
        RepairStrategy.fix_reveal_timing,
        RepairStrategy.rewrite_ending,
    ],
    EvalFamily.prose_issues: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.patch_continuity,
    ],
    EvalFamily.repetition: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.patch_continuity,
    ],
    EvalFamily.novelty_cliche: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.escalate_human,
    ],
    EvalFamily.plan_following: [
        RepairStrategy.regenerate_scene,
        RepairStrategy.rewrite_chapter_packet,
    ],
}

_TOKENS_PER_ARTIFACT = 1500


# ---------------------------------------------------------------------------
# 1. Issue clustering
# ---------------------------------------------------------------------------


class IssueClustering:
    """Groups evaluation issues into actionable clusters."""

    def cluster(self, issues: list[EvalIssue]) -> list[IssueCluster]:
        """Cluster *issues* by ``(location_ref, family)`` combination.

        Each unique combination produces one :class:`IssueCluster`.
        """
        groups: dict[tuple[str, EvalFamily], list[EvalIssue]] = defaultdict(list)
        for issue in issues:
            groups[(issue.location_ref, issue.family)].append(issue)

        clusters: list[IssueCluster] = []
        for (_location_ref, family), group_issues in groups.items():
            cluster_id = _make_id("CLU")
            root_cause = self._infer_root_cause(family, group_issues)
            affected = self._collect_affected_artifacts(group_issues)
            clusters.append(
                IssueCluster(
                    cluster_id=cluster_id,
                    issues=group_issues,
                    root_cause=root_cause,
                    affected_artifacts=affected,
                )
            )
        return clusters

    @staticmethod
    def _infer_root_cause(family: EvalFamily, issues: list[EvalIssue]) -> str:
        """Derive a human-readable root-cause label from the dominant family."""
        family_labels: dict[EvalFamily, str] = {
            EvalFamily.narrative_consistency: "Narrative consistency failure",
            EvalFamily.contradiction_detection: "Contradiction in story facts",
            EvalFamily.continuity_integrity: "Continuity break across scenes",
            EvalFamily.obligation_fulfillment: "Unfulfilled narrative obligation",
            EvalFamily.pacing: "Pacing imbalance",
            EvalFamily.voice_style_drift: "Voice or style drift",
            EvalFamily.pov_consistency: "Point-of-view inconsistency",
            EvalFamily.character_coherence: "Character behaviour incoherence",
            EvalFamily.chapter_effectiveness: "Weak chapter structure",
            EvalFamily.arc_progression: "Arc progression stall",
            EvalFamily.commercial_positioning: "Commercial positioning concern",
            EvalFamily.originality: "Originality deficit",
            EvalFamily.structure_quality: "Structural quality issue",
            EvalFamily.reveal_timing: "Mis-timed reveal",
            EvalFamily.prose_issues: "Prose-level defect",
            EvalFamily.repetition: "Excessive repetition",
            EvalFamily.novelty_cliche: "Cliché or low novelty",
            EvalFamily.plan_following: "Deviation from plan",
        }
        base = family_labels.get(family, f"Issue in {family.value}")
        return f"{base} ({len(issues)} issue{'s' if len(issues) != 1 else ''})"

    @staticmethod
    def _collect_affected_artifacts(issues: list[EvalIssue]) -> list[str]:
        """Extract unique artifact identifiers from ``location_ref``."""
        seen: set[str] = set()
        result: list[str] = []
        for issue in issues:
            ref = issue.location_ref
            if ref and ref not in seen:
                seen.add(ref)
                result.append(ref)
        return result


# ---------------------------------------------------------------------------
# 2. Blast-radius analysis
# ---------------------------------------------------------------------------


class BlastRadiusAnalyzer:
    """Estimates the downstream impact of repairing a set of issue clusters."""

    def estimate(
        self,
        clusters: list[IssueCluster],
        artifact_graph: dict[str, list[str]],
    ) -> BlastRadiusEstimate:
        """Compute affected scenes/chapters, downstream artifacts, and risk."""
        scenes: list[str] = []
        chapters: list[str] = []
        seen_scenes: set[str] = set()
        seen_chapters: set[str] = set()

        for cluster in clusters:
            for ref in cluster.affected_artifacts:
                upper = ref.upper()
                if "SCENE" in upper and ref not in seen_scenes:
                    seen_scenes.add(ref)
                    scenes.append(ref)
                elif "CH" in upper and ref not in seen_chapters:
                    seen_chapters.add(ref)
                    chapters.append(ref)
                elif ref not in seen_scenes and ref not in seen_chapters:
                    seen_scenes.add(ref)
                    scenes.append(ref)

        downstream = self._resolve_downstream(
            scenes + chapters, artifact_graph
        )

        total_artifacts = len(scenes) + len(chapters) + len(downstream)
        estimated_tokens = total_artifacts * _TOKENS_PER_ARTIFACT
        risk_level = self._classify_risk(
            len(scenes), len(chapters), len(downstream)
        )

        return BlastRadiusEstimate(
            affected_scenes=scenes,
            affected_chapters=chapters,
            downstream_artifacts=downstream,
            estimated_regen_tokens=estimated_tokens,
            risk_level=risk_level,
        )

    @staticmethod
    def _resolve_downstream(
        roots: list[str],
        graph: dict[str, list[str]],
    ) -> list[str]:
        """Walk *graph* breadth-first from *roots* to collect downstream IDs."""
        visited: set[str] = set(roots)
        queue = list(roots)
        downstream: list[str] = []

        while queue:
            current = queue.pop(0)
            for child in graph.get(current, []):
                if child not in visited:
                    visited.add(child)
                    downstream.append(child)
                    queue.append(child)
        return downstream

    @staticmethod
    def _classify_risk(
        scene_count: int, chapter_count: int, downstream_count: int
    ) -> str:
        total = scene_count + chapter_count + downstream_count
        if total <= 2:
            return "low"
        if total <= 6 or (chapter_count <= 1 and downstream_count <= 3):
            return "medium"
        return "high"


# ---------------------------------------------------------------------------
# 3. Repair strategy selection
# ---------------------------------------------------------------------------


class RepairStrategySelector:
    """Chooses the best repair strategy for each issue cluster."""

    def select(self, cluster: IssueCluster) -> CandidateFixSet:
        """Return a :class:`CandidateFixSet` for the given cluster."""
        strategies = self._map_strategies(cluster)
        recommended = self._pick_recommended(strategies, cluster)
        rationale = self._build_rationale(cluster, recommended)

        return CandidateFixSet(
            cluster_id=cluster.cluster_id,
            strategies=strategies,
            recommended_strategy=recommended,
            rationale=rationale,
        )

    @staticmethod
    def _map_strategies(cluster: IssueCluster) -> list[RepairStrategy]:
        """Collect all applicable strategies for the issues in *cluster*."""
        seen: set[RepairStrategy] = set()
        result: list[RepairStrategy] = []
        for issue in cluster.issues:
            for strat in _FAMILY_TO_STRATEGIES.get(issue.family, []):
                if strat not in seen:
                    seen.add(strat)
                    result.append(strat)
        if not result:
            result.append(RepairStrategy.escalate_human)
        return result

    @staticmethod
    def _pick_recommended(
        strategies: list[RepairStrategy],
        cluster: IssueCluster,
    ) -> RepairStrategy:
        """Select the single best strategy from *strategies*."""
        max_severity = max(
            (_SEVERITY_RANK.get(i.severity, 0) for i in cluster.issues),
            default=0,
        )
        if max_severity >= _SEVERITY_RANK[EvalSeverity.critical]:
            if RepairStrategy.escalate_human in strategies:
                return RepairStrategy.escalate_human
        if len(cluster.issues) >= 4:
            for heavy in (
                RepairStrategy.rewrite_chapter_packet,
                RepairStrategy.regenerate_scene,
            ):
                if heavy in strategies:
                    return heavy
        return strategies[0]

    @staticmethod
    def _build_rationale(
        cluster: IssueCluster,
        recommended: RepairStrategy,
    ) -> str:
        severities = [i.severity.value for i in cluster.issues]
        return (
            f"Cluster {cluster.cluster_id} contains {len(cluster.issues)} "
            f"issue(s) (severities: {', '.join(severities)}). "
            f"Root cause: {cluster.root_cause}. "
            f"Recommended strategy: {recommended.value}."
        )


# ---------------------------------------------------------------------------
# 4. Repair planner
# ---------------------------------------------------------------------------


class RepairPlanner:
    """Orchestrates clustering, blast-radius analysis, and strategy selection
    to produce a complete :class:`RepairPlan`.
    """

    def __init__(self) -> None:
        self._clusterer = IssueClustering()
        self._analyzer = BlastRadiusAnalyzer()
        self._selector = RepairStrategySelector()

    def plan(
        self,
        eval_report: EvalReport,
        artifact_graph: dict[str, list[str]] | None = None,
    ) -> RepairPlan:
        """Build a :class:`RepairPlan` from *eval_report*."""
        all_issues = self._extract_issues(eval_report)

        if self._all_low_severity(all_issues):
            return self._empty_plan(eval_report)

        clusters = self._clusterer.cluster(all_issues)
        blast_radius = self._analyzer.estimate(
            clusters, artifact_graph or {}
        )
        candidate_fixes = [self._selector.select(c) for c in clusters]

        plan_id = _make_id("RPLAN")
        return RepairPlan(
            metadata=_make_metadata(
                plan_id,
                "repair_plan",
                f"Repair plan for eval {eval_report.metadata.id}",
                depends_on=[eval_report.metadata.id],
            ),
            eval_report_id=eval_report.metadata.id,
            issue_clusters=clusters,
            candidate_fixes=candidate_fixes,
            blast_radius=blast_radius,
            approved=False,
            approved_by=None,
        )

    @staticmethod
    def _extract_issues(report: EvalReport) -> list[EvalIssue]:
        """Collect all :class:`EvalIssue` instances across evaluator results."""
        issues: list[EvalIssue] = []
        for result in report.evaluator_results:
            issues.extend(result.issues)
        return issues

    @staticmethod
    def _all_low_severity(issues: list[EvalIssue]) -> bool:
        """Return ``True`` if every issue is *info* or *low* severity."""
        low_threshold = _SEVERITY_RANK[EvalSeverity.low]
        return all(
            _SEVERITY_RANK.get(i.severity, 0) <= low_threshold
            for i in issues
        )

    def estimate_escalation_level(self, clusters: list[IssueCluster]) -> str:
        """Determine the repair escalation level based on issue severity.

        Returns one of ``"span"``, ``"scene"``, ``"chapter"``, or ``"arc"``.
        """
        if not clusters:
            return "span"

        all_issues: list[EvalIssue] = []
        for c in clusters:
            all_issues.extend(c.issues)

        if not all_issues:
            return "span"

        max_sev = max(_SEVERITY_RANK.get(i.severity, 0) for i in all_issues)

        # Structural families that indicate arc-level problems
        structural_families = {
            EvalFamily.arc_progression,
            EvalFamily.structure_quality,
            EvalFamily.chapter_effectiveness,
        }
        has_structural = any(i.family in structural_families for i in all_issues)

        if max_sev >= _SEVERITY_RANK[EvalSeverity.critical] or has_structural:
            return "arc"

        # Multiple scenes affected → chapter-level
        affected_scenes: set[str] = set()
        for c in clusters:
            for ref in c.affected_artifacts:
                affected_scenes.add(ref)

        if max_sev >= _SEVERITY_RANK[EvalSeverity.high] or len(affected_scenes) > 2:
            return "chapter"

        # Clustered issues in a single scene → scene-level
        if len(clusters) > 1 or len(all_issues) > 3:
            return "scene"

        return "span"

    def prioritize_repairs(self, plan: RepairPlan) -> list[str]:
        """Return cluster_ids in optimal repair order.

        Priority:
        1. Structural/foundational issues (continuity, timeline)
        2. Characterisation issues
        3. Style/prose issues
        4. Within each category, highest severity first
        """
        structural_families = {
            EvalFamily.continuity_integrity,
            EvalFamily.contradiction_detection,
            EvalFamily.narrative_consistency,
            EvalFamily.reveal_timing,
            EvalFamily.plan_following,
        }
        character_families = {
            EvalFamily.character_coherence,
            EvalFamily.pov_consistency,
        }

        def _category(cluster: IssueCluster) -> int:
            families = {i.family for i in cluster.issues}
            if families & structural_families:
                return 0
            if families & character_families:
                return 1
            return 2

        def _max_severity(cluster: IssueCluster) -> int:
            return max(
                (_SEVERITY_RANK.get(i.severity, 0) for i in cluster.issues),
                default=0,
            )

        cluster_map = {c.cluster_id: c for c in plan.issue_clusters}
        sorted_ids = sorted(
            cluster_map,
            key=lambda cid: (_category(cluster_map[cid]), -_max_severity(cluster_map[cid])),
        )
        return sorted_ids

    def _empty_plan(self, eval_report: EvalReport) -> RepairPlan:
        """Return a no-op plan when repair is unnecessary."""
        plan_id = _make_id("RPLAN")
        return RepairPlan(
            metadata=_make_metadata(
                plan_id,
                "repair_plan",
                f"No repair needed for eval {eval_report.metadata.id}",
                depends_on=[eval_report.metadata.id],
            ),
            eval_report_id=eval_report.metadata.id,
            issue_clusters=[],
            candidate_fixes=[],
            blast_radius=BlastRadiusEstimate(
                affected_scenes=[],
                affected_chapters=[],
                downstream_artifacts=[],
                estimated_regen_tokens=0,
                risk_level="low",
            ),
            approved=False,
            approved_by=None,
        )


# ---------------------------------------------------------------------------
# 5. Repair executor
# ---------------------------------------------------------------------------


class RepairExecutor:
    """Walks a :class:`RepairPlan` and executes each candidate fix through the
    provider layer.
    """

    def __init__(self, provider_registry: ProviderRegistry) -> None:
        self._registry = provider_registry
        self._regenerator = BoundedRegenerator()

    def execute(self, plan: RepairPlan) -> RepairExecutionReport:
        """Execute all candidate fixes in *plan* and return a report."""
        steps: list[StepRecord] = []
        resolved: list[str] = []
        unresolved: list[str] = []
        new_artifacts: list[str] = []

        cluster_map: dict[str, IssueCluster] = {
            c.cluster_id: c for c in plan.issue_clusters
        }

        for fix in plan.candidate_fixes:
            cluster = cluster_map.get(fix.cluster_id)
            if cluster is None:
                continue
            step, step_resolved, step_new = self._execute_fix(
                fix, cluster
            )
            steps.append(step)
            resolved.extend(step_resolved)
            new_artifacts.extend(step_new)

        all_issue_ids = {
            issue.issue_id
            for cluster in plan.issue_clusters
            for issue in cluster.issues
        }
        unresolved = sorted(all_issue_ids - set(resolved))
        success = len(unresolved) == 0

        report_id = _make_id("REXEC")
        return RepairExecutionReport(
            metadata=_make_metadata(
                report_id,
                "repair_execution_report",
                f"Execution report for plan {plan.metadata.id}",
                depends_on=[plan.metadata.id],
            ),
            repair_plan_id=plan.metadata.id,
            steps_executed=steps,
            issues_resolved=sorted(resolved),
            issues_unresolved=unresolved,
            new_artifacts=new_artifacts,
            success=success,
        )

    def _execute_fix(
        self,
        fix: CandidateFixSet,
        cluster: IssueCluster,
    ) -> tuple[StepRecord, list[str], list[str]]:
        """Execute a single :class:`CandidateFixSet` and return
        ``(step_record, resolved_ids, new_artifact_ids)``.
        """
        step_id = _make_id("STEP")
        started = _utcnow_iso()
        input_ids = [i.issue_id for i in cluster.issues]

        strategy = fix.recommended_strategy
        try:
            result = self._dispatch_strategy(strategy, cluster)
            completed = _utcnow_iso()

            new_ids = result.get("new_artifact_ids", [])
            tokens = result.get("tokens_used", 0)
            cost = result.get("cost_estimate", 0.0)
            provider_used = result.get("provider_id", None)
            resolved_ids = [i.issue_id for i in cluster.issues]

            step = StepRecord(
                step_id=step_id,
                step_type=strategy.value,
                status=StepStatus.completed,
                started_at=started,
                completed_at=completed,
                duration_seconds=result.get("duration_seconds", 0.0),
                input_artifact_ids=input_ids,
                output_artifact_ids=new_ids,
                provider_used=provider_used,
                token_count=tokens,
                cost_estimate=cost,
                error_message=None,
            )
            return step, resolved_ids, new_ids

        except Exception as exc:  # noqa: BLE001
            completed = _utcnow_iso()
            step = StepRecord(
                step_id=step_id,
                step_type=strategy.value,
                status=StepStatus.failed,
                started_at=started,
                completed_at=completed,
                duration_seconds=0.0,
                input_artifact_ids=input_ids,
                output_artifact_ids=[],
                provider_used=None,
                token_count=0,
                cost_estimate=0.0,
                error_message=str(exc),
            )
            return step, [], []

    def _dispatch_strategy(
        self,
        strategy: RepairStrategy,
        cluster: IssueCluster,
    ) -> dict:
        """Route a strategy to the appropriate regenerator method."""
        primary_ref = (
            cluster.affected_artifacts[0]
            if cluster.affected_artifacts
            else "UNKNOWN"
        )

        if strategy == RepairStrategy.regenerate_scene:
            return self._regenerator.regenerate_scene(
                primary_ref, cluster.issues, self._registry
            )
        if strategy == RepairStrategy.patch_continuity:
            fixes = [i.repair_hint for i in cluster.issues if i.repair_hint]
            return self._regenerator.patch_continuity(primary_ref, fixes)
        if strategy == RepairStrategy.rewrite_ending:
            chapter_ref = next(
                (r for r in cluster.affected_artifacts if "CH" in r.upper()),
                primary_ref,
            )
            return self._regenerator.rewrite_ending(
                chapter_ref, cluster.issues, self._registry
            )
        if strategy == RepairStrategy.fix_contradiction:
            return self._regenerator.regenerate_scene(
                primary_ref, cluster.issues, self._registry
            )
        if strategy == RepairStrategy.repair_pov:
            return self._regenerator.regenerate_scene(
                primary_ref, cluster.issues, self._registry
            )
        if strategy == RepairStrategy.fix_reveal_timing:
            return self._regenerator.rewrite_ending(
                primary_ref, cluster.issues, self._registry
            )
        if strategy == RepairStrategy.rewrite_chapter_packet:
            chapter_ref = next(
                (r for r in cluster.affected_artifacts if "CH" in r.upper()),
                primary_ref,
            )
            return self._regenerator.rewrite_ending(
                chapter_ref, cluster.issues, self._registry
            )
        # escalate_human or unknown – no automated fix
        return {
            "new_artifact_ids": [],
            "tokens_used": 0,
            "cost_estimate": 0.0,
            "provider_id": None,
            "duration_seconds": 0.0,
            "content": "Escalated to human review.",
        }


# ---------------------------------------------------------------------------
# 6. Bounded regenerator
# ---------------------------------------------------------------------------


class BoundedRegenerator:
    """Provides minimal-blast-radius regeneration primitives."""

    def regenerate_scene(
        self,
        scene_id: str,
        issues: list[EvalIssue],
        provider_registry: ProviderRegistry,
    ) -> dict:
        """Regenerate a single scene addressing the listed issues."""
        provider = provider_registry.get_best_for_task("scene_regeneration")
        issue_descriptions = "\n".join(
            f"- [{i.severity.value}] {i.description} (hint: {i.repair_hint})"
            for i in issues
        )
        prompt = (
            f"Regenerate scene {scene_id} to fix the following issues while "
            f"preserving all existing continuity and character voice:\n"
            f"{issue_descriptions}\n"
            f"Return the corrected scene text."
        )
        response = provider.generate(prompt, task_type="scene_regeneration")
        new_id = _make_id("SCENE")
        return {
            "new_artifact_ids": [new_id],
            "content": response.text,
            "tokens_used": response.tokens_used,
            "cost_estimate": response.cost_estimate,
            "provider_id": response.provider_id,
            "duration_seconds": response.latency_ms / 1000.0,
            "original_scene_id": scene_id,
        }

    def patch_continuity(
        self,
        artifact_id: str,
        fixes: list[str],
    ) -> dict:
        """Apply targeted continuity patches without full regeneration."""
        new_id = _make_id("PATCH")
        patch_text = "\n".join(
            f"[PATCH {idx + 1}] {fix}" for idx, fix in enumerate(fixes)
        )
        return {
            "new_artifact_ids": [new_id],
            "content": patch_text,
            "tokens_used": 0,
            "cost_estimate": 0.0,
            "provider_id": None,
            "duration_seconds": 0.0,
            "original_artifact_id": artifact_id,
            "patches_applied": len(fixes),
        }

    def rewrite_ending(
        self,
        chapter_id: str,
        issues: list[EvalIssue],
        provider_registry: ProviderRegistry,
    ) -> dict:
        """Rewrite the ending section of a chapter to resolve issues."""
        provider = provider_registry.get_best_for_task("ending_rewrite")
        issue_descriptions = "\n".join(
            f"- [{i.severity.value}] {i.description} (hint: {i.repair_hint})"
            for i in issues
        )
        prompt = (
            f"Rewrite the ending of chapter {chapter_id} to resolve these "
            f"issues while maintaining narrative momentum:\n"
            f"{issue_descriptions}\n"
            f"Return only the revised ending passage."
        )
        response = provider.generate(prompt, task_type="ending_rewrite")
        new_id = _make_id("ENDING")
        return {
            "new_artifact_ids": [new_id],
            "content": response.text,
            "tokens_used": response.tokens_used,
            "cost_estimate": response.cost_estimate,
            "provider_id": response.provider_id,
            "duration_seconds": response.latency_ms / 1000.0,
            "original_chapter_id": chapter_id,
        }


# ---------------------------------------------------------------------------
# 7. Span-level repair
# ---------------------------------------------------------------------------


class SpanRepairEngine:
    """Handles span-level (sentence/paragraph) repairs rather than full scene
    regeneration."""

    def identify_repair_spans(
        self, content: str, issues: list[EvalIssue]
    ) -> list[dict]:
        """Identify specific text spans that need repair based on issue evidence.

        Uses case-insensitive search on ``issue.evidence`` to locate spans.
        Falls back to sentence-level extraction when evidence is not found
        verbatim.

        Returns a list of dicts with keys: ``span_start``, ``span_end``,
        ``original_text``, ``issue_id``, ``issue_description``.
        """
        spans: list[dict] = []
        for issue in issues:
            evidence = issue.evidence.strip()
            if not evidence:
                continue

            # Try case-insensitive literal match first
            idx = content.lower().find(evidence.lower())
            if idx != -1:
                spans.append(
                    {
                        "span_start": idx,
                        "span_end": idx + len(evidence),
                        "original_text": content[idx : idx + len(evidence)],
                        "issue_id": issue.issue_id,
                        "issue_description": issue.description,
                    }
                )
                continue

            # Fallback: find the sentence containing first few words of evidence
            first_words = " ".join(evidence.split()[:4])
            idx = content.lower().find(first_words.lower())
            if idx == -1:
                continue

            # Expand to sentence boundaries
            sent_start = content.rfind(".", 0, idx)
            sent_start = 0 if sent_start == -1 else sent_start + 1
            sent_end = content.find(".", idx)
            sent_end = len(content) if sent_end == -1 else sent_end + 1

            spans.append(
                {
                    "span_start": sent_start,
                    "span_end": sent_end,
                    "original_text": content[sent_start:sent_end],
                    "issue_id": issue.issue_id,
                    "issue_description": issue.description,
                }
            )
        return spans

    def generate_patch(
        self,
        content: str,
        span: dict,
        provider_registry: ProviderRegistry,
        context: dict,
    ) -> CandidatePatch:
        """Generate a candidate patch for a specific span using the provider."""
        provider = provider_registry.get_best_for_task("span_repair")
        prompt = (
            f"Repair the following text span to fix: {span['issue_description']}\n\n"
            f"Original span:\n{span['original_text']}\n\n"
            f"Surrounding context:\n{context.get('surrounding', '')}\n\n"
            f"Return ONLY the corrected replacement text."
        )
        response = provider.generate(prompt, task_type="span_repair")

        patch_id = _make_id("PATCH")
        return CandidatePatch(
            metadata=_make_metadata(
                patch_id,
                "candidate_patch",
                f"Span patch for issue {span['issue_id']}",
            ),
            issue_id=span["issue_id"],
            target_scene_id=context.get("scene_id", "UNKNOWN"),
            original_span=span["original_text"],
            replacement_span=response.text,
            patch_type="span",
            confidence=0.8,
            rationale=(
                f"Span repair for: {span['issue_description']}"
            ),
        )

    def apply_patches(self, content: str, patches: list[CandidatePatch]) -> str:
        """Apply patches to content in reverse offset order to preserve positions."""
        # Build (start, end, replacement) tuples by locating each original_span
        located: list[tuple[int, int, str]] = []
        for patch in patches:
            idx = content.find(patch.original_span)
            if idx == -1:
                idx = content.lower().find(patch.original_span.lower())
            if idx != -1:
                located.append((idx, idx + len(patch.original_span), patch.replacement_span))

        # Sort by start descending so earlier offsets stay valid
        located.sort(key=lambda t: t[0], reverse=True)
        for start, end, replacement in located:
            content = content[:start] + replacement + content[end:]
        return content


# ---------------------------------------------------------------------------
# 8. Regression checker
# ---------------------------------------------------------------------------


class RegressionChecker:
    """Checks that repairs don't introduce new issues."""

    def __init__(self, evaluator_registry=None):
        self._evaluator_registry = evaluator_registry

    def check_regression(
        self,
        original_content: str,
        repaired_content: str,
        original_issues: list[EvalIssue],
        repair_plan_id: str,
    ) -> RegressionCheckReport:
        """Compare original and repaired content to detect regressions."""
        checks_run = 0
        checks_passed = 0
        checks_failed = 0
        new_issues: list[str] = []

        # 1. Word count stability
        checks_run += 1
        orig_wc = len(original_content.split())
        new_wc = len(repaired_content.split())
        if orig_wc > 0:
            ratio = abs(new_wc - orig_wc) / orig_wc
            if ratio <= 0.3:
                checks_passed += 1
            else:
                checks_failed += 1
                new_issues.append(
                    f"Word count changed by {ratio:.0%} "
                    f"(original {orig_wc}, repaired {new_wc})"
                )
        else:
            checks_passed += 1

        # 2. Character consistency – names present in original should remain
        checks_run += 1
        # Extract capitalised names (simple heuristic: 2+ char capitalised words)
        orig_names = set(re.findall(r"\b[A-Z][a-z]{2,}\b", original_content))
        new_names = set(re.findall(r"\b[A-Z][a-z]{2,}\b", repaired_content))
        missing_names = orig_names - new_names
        if len(missing_names) <= 1:
            checks_passed += 1
        else:
            checks_failed += 1
            new_issues.append(
                f"Characters possibly dropped: {', '.join(sorted(missing_names))}"
            )

        # 3. Timeline integrity – temporal markers should not decrease
        checks_run += 1
        time_pattern = r"\b(morning|afternoon|evening|night|dawn|dusk|noon|midnight)\b"
        orig_markers = re.findall(time_pattern, original_content, re.IGNORECASE)
        new_markers = re.findall(time_pattern, repaired_content, re.IGNORECASE)
        if len(new_markers) >= len(orig_markers) * 0.5:
            checks_passed += 1
        else:
            checks_failed += 1
            new_issues.append("Temporal markers reduced significantly after repair")

        # 4. New contradictions – check original issue evidence doesn't reappear
        checks_run += 1
        reintroduced = []
        for issue in original_issues:
            if (
                issue.evidence
                and issue.evidence.lower() in repaired_content.lower()
            ):
                reintroduced.append(issue.issue_id)
        if not reintroduced:
            checks_passed += 1
        else:
            checks_failed += 1
            new_issues.append(
                f"Original issue evidence still present: {', '.join(reintroduced)}"
            )

        # 5. Style consistency – average sentence length should be similar
        checks_run += 1
        orig_sents = [s.strip() for s in original_content.split(".") if s.strip()]
        new_sents = [s.strip() for s in repaired_content.split(".") if s.strip()]
        orig_avg = (
            sum(len(s.split()) for s in orig_sents) / len(orig_sents)
            if orig_sents
            else 0
        )
        new_avg = (
            sum(len(s.split()) for s in new_sents) / len(new_sents)
            if new_sents
            else 0
        )
        if orig_avg == 0 or abs(new_avg - orig_avg) / max(orig_avg, 1) <= 0.5:
            checks_passed += 1
        else:
            checks_failed += 1
            new_issues.append(
                f"Average sentence length shifted from {orig_avg:.1f} to {new_avg:.1f} words"
            )

        report_id = _make_id("REGCK")
        return RegressionCheckReport(
            metadata=_make_metadata(
                report_id,
                "regression_check_report",
                f"Regression check for plan {repair_plan_id}",
                depends_on=[repair_plan_id],
            ),
            repair_plan_id=repair_plan_id,
            checks_run=checks_run,
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            new_issues=new_issues,
            regression_detected=checks_failed > 0,
            summary=(
                f"{checks_passed}/{checks_run} checks passed"
                + (f"; regressions: {'; '.join(new_issues)}" if new_issues else "")
            ),
        )


# ---------------------------------------------------------------------------
# 9. Issue report builder
# ---------------------------------------------------------------------------


class IssueReportBuilder:
    """Builds structured :class:`IssueReport` artifacts from eval results."""

    def build_from_eval(self, eval_report: EvalReport) -> IssueReport:
        """Build an :class:`IssueReport` from an :class:`EvalReport`.

        Aggregates all issues, counts by severity, and determines whether
        structural repair is needed.
        """
        all_issues: list[EvalIssue] = []
        for result in eval_report.evaluator_results:
            all_issues.extend(result.issues)

        critical_count = sum(
            1 for i in all_issues if i.severity == EvalSeverity.critical
        )

        structural_families = {
            EvalFamily.arc_progression,
            EvalFamily.structure_quality,
            EvalFamily.chapter_effectiveness,
        }
        requires_structural = critical_count > 0 or any(
            i.family in structural_families
            and _SEVERITY_RANK.get(i.severity, 0) >= _SEVERITY_RANK[EvalSeverity.high]
            for i in all_issues
        )

        report_id = _make_id("IRPT")
        return IssueReport(
            metadata=_make_metadata(
                report_id,
                "issue_report",
                f"Issue report from eval {eval_report.metadata.id}",
                depends_on=[eval_report.metadata.id],
            ),
            target_id=eval_report.target_id,
            issues=all_issues,
            total_issues=len(all_issues),
            critical_count=critical_count,
            requires_structural_repair=requires_structural,
            summary_text=(
                f"{len(all_issues)} issue(s) found, {critical_count} critical. "
                f"Structural repair {'required' if requires_structural else 'not required'}."
            ),
        )
