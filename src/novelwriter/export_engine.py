"""Export / packaging engine for NovelWriter artifacts."""

from __future__ import annotations

import json
import secrets
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict


def _generate_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


# ---------------------------------------------------------------------------
# Governance export gate (E2)
# ---------------------------------------------------------------------------


class GovernanceExportBlockedError(Exception):
    """Raised when the governance gate prevents export.

    Attributes:
        blocking_reasons: Human-readable list of reasons the export was blocked.
    """

    def __init__(self, blocking_reasons: list[str]) -> None:
        self.blocking_reasons = blocking_reasons
        super().__init__("Export blocked by governance: " + "; ".join(blocking_reasons))


class GovernanceExportGate:
    """Optional governance gate that can be injected into ExportEngine.

    When attached, :meth:`check` is called at the start of every export.
    Performs three distinct validations before any files are written:

    1. Governance readiness — no unresolved blocking reconcile records.
    2. Provenance/rights eligibility — no artifact carries
       ``do_not_use_for_generation`` or ``unknown`` rights.
    3. Release-readiness — no artifact is still in ``draft`` status
       (draft artifacts have not been approved for export).

    Raises :exc:`GovernanceExportBlockedError` if any check fails.
    """

    # Rights that must not appear in any artifact being exported.
    _BLOCKED_RIGHTS: frozenset[str] = frozenset(
        {
            "do_not_use_for_generation",
            "unknown",
        }
    )

    def __init__(self, project_id: str) -> None:
        self._project_id = project_id

    def check(self, artifacts: list[BaseModel] | None = None) -> None:
        """Raise GovernanceExportBlockedError if any gate fails.

        Parameters
        ----------
        artifacts:
            The list of Pydantic model instances about to be exported.
            When provided, provenance and release-readiness checks are run
            against these artifacts in addition to the governance check.
        """
        blocking: list[str] = []

        # 1. Governance readiness check.
        try:
            from novelwriter.governance.api import _get_or_create_engine

            engine = _get_or_create_engine(self._project_id)
            ready, reasons = engine.check_export_readiness(self._project_id)
            if not ready:
                blocking.extend(reasons)
        except GovernanceExportBlockedError:
            raise
        except Exception as exc:  # noqa: BLE001
            blocking.append(f"Governance readiness unavailable for '{self._project_id}': {exc}")

        # 2 + 3. Provenance and release-readiness checks on artifacts.
        if artifacts:
            for artifact in artifacts:
                metadata = getattr(artifact, "metadata", None)
                if metadata is None:
                    continue

                # 2. Provenance / rights check.
                provenance = getattr(metadata, "provenance", None)
                if provenance is not None:
                    rights = str(getattr(provenance, "rights", "") or "")
                    if rights in self._BLOCKED_RIGHTS:
                        artifact_id = getattr(metadata, "id", repr(artifact))
                        blocking.append(
                            f"Artifact '{artifact_id}' has export-ineligible provenance "
                            f"rights: '{rights}'"
                        )

                # 3. Release-readiness check — artifact must not be in draft status.
                status = getattr(metadata, "status", None)
                if status is not None and str(status) == "draft":
                    artifact_id = getattr(metadata, "id", repr(artifact))
                    blocking.append(
                        f"Artifact '{artifact_id}' is still in 'draft' status and "
                        f"has not been approved for export"
                    )

        if blocking:
            raise GovernanceExportBlockedError(blocking)


# ---------------------------------------------------------------------------
# Enums & manifest
# ---------------------------------------------------------------------------


class ExportFormat(StrEnum):
    json = "json"
    markdown = "markdown"
    html = "html"
    epub = "epub"


class ExportManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    export_id: str
    project_id: str
    format: ExportFormat
    artifacts_exported: list[str]
    exported_at: str
    output_dir: str
    files_created: list[str]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _artifact_id(artifact: BaseModel) -> str | None:
    """Extract the metadata.id from an artifact if present."""
    meta = getattr(artifact, "metadata", None)
    if meta is not None:
        return getattr(meta, "id", None)
    return None


def _artifact_type(artifact: BaseModel) -> str:
    """Best-effort human label for an artifact."""
    meta = getattr(artifact, "metadata", None)
    if meta is not None:
        t = getattr(meta, "type", None)
        if t:
            return str(t)
    return type(artifact).__name__


def _safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)


def _flat_dump(artifact: BaseModel) -> dict[str, Any]:
    return artifact.model_dump(mode="python")


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


# ---------------------------------------------------------------------------
# Markdown rendering helpers
# ---------------------------------------------------------------------------

_SEVERITY_EMOJI: dict[str, str] = {
    "critical": "🔴",
    "high": "🟠",
    "medium": "🟡",
    "low": "🔵",
    "info": "⚪",
}


def _md_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def _md_kv(data: dict[str, Any], depth: int = 0) -> str:
    """Render a dict as key-value markdown."""
    lines: list[str] = []
    indent = "  " * depth
    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"{indent}- **{key}**:")
            lines.append(_md_kv(value, depth + 1))
        elif isinstance(value, list):
            lines.append(f"{indent}- **{key}**:")
            for item in value:
                if isinstance(item, dict):
                    lines.append(_md_kv(item, depth + 1))
                else:
                    lines.append(f"{indent}  - {item}")
        else:
            lines.append(f"{indent}- **{key}**: {value}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Specialised markdown renderers
# ---------------------------------------------------------------------------


def _render_novel_spec_md(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"# Novel Spec — {meta.get('id', 'unknown')}")
    parts.append(f"*{meta.get('summary', '')}*\n")
    parts.append(f"**Status**: {data.get('lock_status', '')}  ")
    parts.append(f"**Version**: {meta.get('version', '')}  ")
    parts.append(f"**Created**: {meta.get('created', '')}  ")
    parts.append("")

    cp = data.get("commercial_positioning", {})
    parts.append("## Commercial Positioning")
    parts.append(f"- **Genre**: {cp.get('genre', '')} / {cp.get('subgenre', '')}")
    parts.append(f"- **Audience**: {cp.get('audience_segment', '')}")
    parts.append(f"- **Promise**: {cp.get('promise_statement', '')}")
    parts.append(f"- **Series strategy**: {cp.get('series_strategy', '')}")
    tb = cp.get("trope_bundle", {})
    if tb:
        parts.append(f"- **Must tropes**: {', '.join(tb.get('must', []))}")
        parts.append(f"- **Prefer tropes**: {', '.join(tb.get('prefer', []))}")
        parts.append(f"- **Avoid tropes**: {', '.join(tb.get('avoid', []))}")
    parts.append(f"- **Comps**: {', '.join(cp.get('comps_shape', []))}")
    parts.append("")

    sa = data.get("story_architecture", {})
    parts.append("## Story Architecture")
    parts.append(f"- **Beat model**: {sa.get('beat_model', '')}")
    parts.append(f"- **Theme**: {sa.get('theme_statement', '')}")
    parts.append(f"- **Midpoint turn**: {sa.get('midpoint_turn', '')}")
    parts.append(f"- **Climax**: {sa.get('climax_design', '')}")
    parts.append(f"- **Twist budget**: {sa.get('twist_budget', '')}")
    for i, act in enumerate(sa.get("act_summaries", []), 1):
        parts.append(f"  - Act {i}: {act}")
    parts.append("")

    chars = data.get("characters", [])
    if chars:
        parts.append("## Characters")
        headers = ["Name", "Role", "Wants", "Needs", "Wound", "Arc"]
        rows = [
            [
                c.get("name", ""),
                c.get("role", ""),
                c.get("wants", ""),
                c.get("needs", ""),
                c.get("wound", ""),
                c.get("arc", ""),
            ]
            for c in chars
        ]
        parts.append(_md_table(headers, rows))
        parts.append("")

    sp = data.get("setting_plan", {})
    parts.append("## Setting")
    parts.append(f"- **Overview**: {sp.get('setting_overview', '')}")
    for r in sp.get("rules", []):
        parts.append(f"  - {r}")
    parts.append(f"- **Locations**: {', '.join(sp.get('locations', []))}")
    parts.append("")

    chp = data.get("chapter_plan", {})
    parts.append("## Chapter Plan")
    parts.append(f"- **Chapters**: {chp.get('chapter_count', '')}")
    parts.append(f"- **Target word count**: {chp.get('target_word_count', '')}")
    parts.append(f"- **POV plan**: {chp.get('pov_plan', '')}")
    parts.append(f"- **Cliffhanger cadence**: {chp.get('cliffhanger_cadence', '')}")
    parts.append("")

    sc = data.get("style_controls", {})
    parts.append("## Style Controls")
    parts.append(f"- **Palette ID**: {sc.get('palette_id', '')}")
    for k in ("tone", "diction", "rhythm", "narration_distance", "content_intensity"):
        parts.append(f"- **{k.replace('_', ' ').title()}**: {sc.get(k, '')}")
    bm = sc.get("banned_moves", [])
    if bm:
        parts.append(f"- **Banned moves**: {', '.join(bm)}")
    parts.append("")

    cont = data.get("continuity_plan", {})
    parts.append("## Continuity Plan")
    for cf in cont.get("canonical_facts", []):
        parts.append(f"- {cf}")
    if cont.get("setup_payoff_pairs"):
        parts.append("\n**Setup / Payoff pairs**:")
        for sp_item in cont["setup_payoff_pairs"]:
            parts.append(f"- {sp_item}")
    if cont.get("unresolved_threads"):
        parts.append("\n**Unresolved threads**:")
        for ut in cont["unresolved_threads"]:
            parts.append(f"- {ut}")
    parts.append("")

    qa = data.get("qa_expectations", [])
    if qa:
        parts.append("## QA Expectations")
        for q in qa:
            parts.append(f"- {q}")
        parts.append("")

    return "\n".join(parts)


def _render_eval_report_md(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"# Evaluation Report — {meta.get('id', 'unknown')}")
    parts.append(f"**Target**: {data.get('target_id', '')}  ")
    parts.append(f"**Run**: {data.get('run_id', '')}  ")
    parts.append(f"**Overall score**: {data.get('overall_score', '')}  ")
    parts.append(f"**Passed**: {'✅' if data.get('overall_passed') else '❌'}  ")
    parts.append("")

    sev_counts = data.get("issue_count_by_severity", {})
    if sev_counts:
        parts.append("## Issue Summary")
        headers = ["Severity", "Count"]
        rows = [[f"{_SEVERITY_EMOJI.get(s, '')} {s}", str(c)] for s, c in sev_counts.items()]
        parts.append(_md_table(headers, rows))
        parts.append("")

    for er in data.get("evaluator_results", []):
        er_meta = er.get("metadata", {})
        parts.append(f"### {er.get('family', '')} — {er_meta.get('id', '')}")
        parts.append(
            f"Score: **{er.get('score', '')}** | "
            f"Threshold: {er.get('pass_threshold', '')} | "
            f"{'✅ Pass' if er.get('passed') else '❌ Fail'}"
        )
        parts.append("")
        issues = er.get("issues", [])
        if issues:
            headers = ["Severity", "Description", "Evidence", "Location", "Repair Hint"]
            rows = [
                [
                    f"{_SEVERITY_EMOJI.get(i.get('severity', ''), '')} {i.get('severity', '')}",
                    i.get("description", ""),
                    i.get("evidence", ""),
                    i.get("location_ref", ""),
                    i.get("repair_hint", ""),
                ]
                for i in issues
            ]
            parts.append(_md_table(headers, rows))
            parts.append("")

    recs = data.get("repair_recommendations", [])
    if recs:
        parts.append("## Repair Recommendations")
        for r in recs:
            parts.append(f"- {r}")
        parts.append("")

    return "\n".join(parts)


def _render_repair_plan_md(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"# Repair Plan — {meta.get('id', 'unknown')}")
    parts.append(f"**Eval report**: {data.get('eval_report_id', '')}  ")
    parts.append(f"**Approved**: {'✅' if data.get('approved') else '❌'}  ")
    if data.get("approved_by"):
        parts.append(f"**Approved by**: {data['approved_by']}  ")
    parts.append("")

    for cluster in data.get("issue_clusters", []):
        parts.append(f"## Cluster: {cluster.get('cluster_id', '')}")
        parts.append(f"**Root cause**: {cluster.get('root_cause', '')}")
        parts.append(f"**Affected artifacts**: {', '.join(cluster.get('affected_artifacts', []))}")
        parts.append("")
        issues = cluster.get("issues", [])
        if issues:
            headers = ["Severity", "Description", "Evidence"]
            rows = [
                [
                    f"{_SEVERITY_EMOJI.get(i.get('severity', ''), '')} {i.get('severity', '')}",
                    i.get("description", ""),
                    i.get("evidence", ""),
                ]
                for i in issues
            ]
            parts.append(_md_table(headers, rows))
            parts.append("")

    for fix in data.get("candidate_fixes", []):
        parts.append(f"### Fix for {fix.get('cluster_id', '')}")
        parts.append(f"- **Strategies**: {', '.join(fix.get('strategies', []))}")
        parts.append(f"- **Recommended**: {fix.get('recommended_strategy', '')}")
        parts.append(f"- **Rationale**: {fix.get('rationale', '')}")
        parts.append("")

    br = data.get("blast_radius", {})
    if br:
        parts.append("## Blast Radius")
        parts.append(f"- **Risk level**: {br.get('risk_level', '')}")
        parts.append(f"- **Affected scenes**: {', '.join(br.get('affected_scenes', []))}")
        parts.append(f"- **Affected chapters**: {', '.join(br.get('affected_chapters', []))}")
        parts.append(f"- **Downstream artifacts**: {', '.join(br.get('downstream_artifacts', []))}")
        parts.append(f"- **Estimated regen tokens**: {br.get('estimated_regen_tokens', '')}")
        parts.append("")

    return "\n".join(parts)


def _render_scene_packet_md(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"# Scene Packet — {meta.get('id', 'unknown')}")
    parts.append(
        f"**Arc**: {data.get('arc_id', '')} | "
        f"**Chapter**: {data.get('chapter_id', '')} | "
        f"**Scene #**: {data.get('scene_number', '')}"
    )
    parts.append(f"**POV**: {data.get('pov_character', '')}  ")
    parts.append(f"**Setting**: {data.get('setting_snapshot', '')}  ")
    parts.append(f"**Conflict**: {data.get('conflict_type', '')}  ")
    parts.append(f"**Word count target**: {data.get('word_count_target', '')}  ")
    parts.append("")

    parts.append("## Emotional Arc")
    parts.append(f"- **In**: {data.get('emotional_state_in', '')}")
    parts.append(f"- **Out**: {data.get('emotional_state_out', '')}")
    parts.append("")

    objs = data.get("scene_objectives", [])
    if objs:
        parts.append("## Objectives")
        headers = ["Type", "Description", "Achieved"]
        rows = [
            [o.get("type", ""), o.get("description", ""), "✅" if o.get("achieved") else "❌"]
            for o in objs
        ]
        parts.append(_md_table(headers, rows))
        parts.append("")

    revealed = data.get("information_revealed", [])
    if revealed:
        parts.append("## Information Revealed")
        for item in revealed:
            parts.append(f"- {item}")
        parts.append("")

    pn = data.get("pacing_notes", "")
    if pn:
        parts.append("## Pacing Notes")
        parts.append(pn)
        parts.append("")

    return "\n".join(parts)


def _render_provider_scorecard_md(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"# Provider Scorecard — {meta.get('id', 'unknown')}")
    parts.append(f"**Provider**: {data.get('provider_id', '')}  ")
    parts.append(f"**Aggregate score**: {data.get('aggregate_score', '')}  ")
    parts.append(f"**Avg latency**: {data.get('avg_latency_ms', '')} ms  ")
    parts.append(f"**Total cost**: ${data.get('total_cost', '')}  ")
    parts.append(f"**Recommendation**: {data.get('recommendation', '')}  ")
    parts.append("")

    results = data.get("task_results", [])
    if results:
        parts.append("## Results")
        headers = ["Scenario", "Provider", "Score", "Latency (ms)", "Tokens", "Cost"]
        rows = [
            [
                r.get("scenario_id", ""),
                r.get("provider_id", ""),
                str(r.get("score", "")),
                str(r.get("latency_ms", "")),
                str(r.get("tokens_used", "")),
                f"${r.get('cost', '')}",
            ]
            for r in results
        ]
        parts.append(_md_table(headers, rows))
        parts.append("")

    return "\n".join(parts)


_MD_RENDERERS: dict[str, Any] = {
    "NovelSpec": _render_novel_spec_md,
    "EvalReport": _render_eval_report_md,
    "RepairPlan": _render_repair_plan_md,
    "ScenePacket": _render_scene_packet_md,
    "ProviderScorecard": _render_provider_scorecard_md,
}


def _render_default_md(artifact: BaseModel) -> str:
    data = _flat_dump(artifact)
    type_label = _artifact_type(artifact)
    aid = _artifact_id(artifact) or type(artifact).__name__
    parts = [f"# {type_label} — {aid}", ""]
    parts.append(_md_kv(data))
    parts.append("")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

_CSS = """\
:root{--bg:#fafafa;--fg:#333;--accent:#4a6fa5;--border:#ddd;--card:#fff;
--crit:#d32f2f;--high:#e65100;--med:#f9a825;--low:#1976d2;--info:#757575;
--radius:6px;--shadow:0 1px 3px rgba(0,0,0,.1)}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
background:var(--bg);color:var(--fg);line-height:1.6;padding:2rem;max-width:1100px;margin:0 auto}
h1{color:var(--accent);border-bottom:2px solid var(--accent);
padding-bottom:.5rem;margin-bottom:1.5rem}
h2{color:var(--accent);margin:1.5rem 0 .75rem}
h3{margin:1rem 0 .5rem}
table{width:100%;border-collapse:collapse;margin:1rem 0}
th,td{text-align:left;padding:.5rem .75rem;border:1px solid var(--border)}
th{background:var(--accent);color:#fff;font-weight:600}
tr:nth-child(even){background:#f5f5f5}
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);
padding:1.25rem;margin:1rem 0;box-shadow:var(--shadow)}
.badge{display:inline-block;padding:2px 8px;border-radius:var(--radius);color:#fff;
font-size:.8rem;font-weight:600;margin-right:4px}
.badge-critical{background:var(--crit)}.badge-high{background:var(--high)}
.badge-medium{background:var(--med);color:#333}.badge-low{background:var(--low)}
.badge-info{background:var(--info)}
details{margin:.75rem 0}
summary{cursor:pointer;font-weight:600;padding:.5rem;background:#eee;
border-radius:var(--radius)}
summary:hover{background:#e0e0e0}
details[open] summary{margin-bottom:.5rem}
.kv{list-style:none;padding-left:0}
.kv li{padding:2px 0}
.kv strong{min-width:180px;display:inline-block}
hr{border:none;border-top:1px solid var(--border);margin:1.5rem 0}
.pass{color:#2e7d32;font-weight:700}.fail{color:var(--crit);font-weight:700}
"""

_SEVERITY_BADGE_CLS: dict[str, str] = {
    "critical": "badge-critical",
    "high": "badge-high",
    "medium": "badge-medium",
    "low": "badge-low",
    "info": "badge-info",
}


def _h(text: str) -> str:
    """Minimal HTML-entity escaping."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _html_badge(severity: str) -> str:
    cls = _SEVERITY_BADGE_CLS.get(severity, "badge-info")
    return f'<span class="badge {cls}">{_h(severity)}</span>'


def _html_table(headers: list[str], rows: list[list[str]]) -> str:
    parts = ["<table><thead><tr>"]
    for hdr in headers:
        parts.append(f"<th>{_h(hdr)}</th>")
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for cell in row:
            parts.append(f"<td>{cell}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def _html_kv(data: dict[str, Any]) -> str:
    items: list[str] = []
    for key, value in data.items():
        if isinstance(value, dict):
            inner = _html_kv(value)
            items.append(f"<li><strong>{_h(key)}:</strong>{inner}</li>")
        elif isinstance(value, list):
            sub = "".join(
                f"<li>{_html_kv(v) if isinstance(v, dict) else _h(str(v))}</li>" for v in value
            )
            items.append(f"<li><strong>{_h(key)}:</strong><ul>{sub}</ul></li>")
        else:
            items.append(f"<li><strong>{_h(key)}:</strong> {_h(str(value))}</li>")
    return f'<ul class="kv">{"".join(items)}</ul>'


def _html_section(title: str, body: str, collapsible: bool = True) -> str:
    if collapsible:
        return (
            f"<details open><summary>{_h(title)}</summary>"
            f'<div class="card">{body}</div></details>'
        )
    return f"<h2>{_h(title)}</h2><div class='card'>{body}</div>"


def _html_artifact_section(artifact: BaseModel) -> str:
    """Build an HTML section for a single artifact."""
    data = _flat_dump(artifact)
    cls_name = type(artifact).__name__
    aid = _artifact_id(artifact) or cls_name
    title = f"{cls_name} — {aid}"

    renderer = _HTML_RENDERERS.get(cls_name)
    if renderer:
        body = renderer(data)
    else:
        body = _html_kv(data)

    return _html_section(title, body)


# ---------------------------------------------------------------------------
# Specialised HTML renderers
# ---------------------------------------------------------------------------


def _html_novel_spec(data: dict[str, Any]) -> str:
    parts: list[str] = []
    meta = data.get("metadata", {})
    parts.append(f"<p><em>{_h(meta.get('summary', ''))}</em></p>")
    parts.append(
        f"<p><strong>Lock status:</strong> {_h(data.get('lock_status', ''))}"
        f" | <strong>Version:</strong> {_h(meta.get('version', ''))}</p>"
    )

    cp = data.get("commercial_positioning", {})
    parts.append("<h3>Commercial Positioning</h3>")
    parts.append(_html_kv(cp))

    sa = data.get("story_architecture", {})
    parts.append("<h3>Story Architecture</h3>")
    parts.append(_html_kv(sa))

    chars = data.get("characters", [])
    if chars:
        parts.append("<h3>Characters</h3>")
        headers = ["Name", "Role", "Wants", "Needs", "Wound", "Arc"]
        rows = [
            [
                _h(c.get("name", "")),
                _h(c.get("role", "")),
                _h(c.get("wants", "")),
                _h(c.get("needs", "")),
                _h(c.get("wound", "")),
                _h(c.get("arc", "")),
            ]
            for c in chars
        ]
        parts.append(_html_table(headers, rows))

    sp = data.get("setting_plan", {})
    parts.append("<h3>Setting</h3>")
    parts.append(_html_kv(sp))

    chp = data.get("chapter_plan", {})
    parts.append("<h3>Chapter Plan</h3>")
    parts.append(_html_kv(chp))

    sc = data.get("style_controls", {})
    parts.append("<h3>Style Controls</h3>")
    parts.append(_html_kv(sc))

    cont = data.get("continuity_plan", {})
    parts.append("<h3>Continuity Plan</h3>")
    parts.append(_html_kv(cont))

    qa = data.get("qa_expectations", [])
    if qa:
        parts.append("<h3>QA Expectations</h3><ul>")
        for q in qa:
            parts.append(f"<li>{_h(q)}</li>")
        parts.append("</ul>")

    return "".join(parts)


def _html_eval_report(data: dict[str, Any]) -> str:
    parts: list[str] = []
    passed = data.get("overall_passed", False)
    status = '<span class="pass">PASS</span>' if passed else '<span class="fail">FAIL</span>'
    parts.append(
        f"<p><strong>Target:</strong> {_h(data.get('target_id', ''))}"
        f" | <strong>Run:</strong> {_h(data.get('run_id', ''))}"
        f" | <strong>Score:</strong> {data.get('overall_score', '')}"
        f" | {status}</p>"
    )

    sev = data.get("issue_count_by_severity", {})
    if sev:
        parts.append("<h3>Issue Counts</h3>")
        headers = ["Severity", "Count"]
        rows = [[_html_badge(s), str(c)] for s, c in sev.items()]
        parts.append(_html_table(headers, rows))

    for er in data.get("evaluator_results", []):
        er_meta = er.get("metadata", {})
        p = er.get("passed", False)
        label = '<span class="pass">Pass</span>' if p else '<span class="fail">Fail</span>'
        parts.append(f"<h3>{_h(er.get('family', ''))} — {_h(er_meta.get('id', ''))}</h3>")
        parts.append(
            f"<p>Score: <strong>{er.get('score', '')}</strong>"
            f" | Threshold: {er.get('pass_threshold', '')} | {label}</p>"
        )
        issues = er.get("issues", [])
        if issues:
            headers = ["Severity", "Description", "Evidence", "Location", "Repair Hint"]
            rows = [
                [
                    _html_badge(i.get("severity", "")),
                    _h(i.get("description", "")),
                    _h(i.get("evidence", "")),
                    _h(i.get("location_ref", "")),
                    _h(i.get("repair_hint", "")),
                ]
                for i in issues
            ]
            parts.append(_html_table(headers, rows))

    recs = data.get("repair_recommendations", [])
    if recs:
        parts.append("<h3>Repair Recommendations</h3><ul>")
        for r in recs:
            parts.append(f"<li>{_h(r)}</li>")
        parts.append("</ul>")

    return "".join(parts)


def _html_repair_plan(data: dict[str, Any]) -> str:
    parts: list[str] = []
    approved = data.get("approved", False)
    label = (
        '<span class="pass">Approved</span>' if approved else '<span class="fail">Pending</span>'
    )
    parts.append(
        f"<p><strong>Eval report:</strong> {_h(data.get('eval_report_id', ''))}" f" | {label}</p>"
    )

    for cluster in data.get("issue_clusters", []):
        parts.append(f"<h3>Cluster: {_h(cluster.get('cluster_id', ''))}</h3>")
        parts.append(f"<p><strong>Root cause:</strong> {_h(cluster.get('root_cause', ''))}</p>")
        parts.append(
            "<p><strong>Affected:</strong> "
            f"{_h(', '.join(cluster.get('affected_artifacts', [])))}</p>"
        )
        issues = cluster.get("issues", [])
        if issues:
            headers = ["Severity", "Description", "Evidence"]
            rows = [
                [
                    _html_badge(i.get("severity", "")),
                    _h(i.get("description", "")),
                    _h(i.get("evidence", "")),
                ]
                for i in issues
            ]
            parts.append(_html_table(headers, rows))

    for fix in data.get("candidate_fixes", []):
        parts.append(f"<h3>Fix: {_h(fix.get('cluster_id', ''))}</h3>")
        parts.append(
            f"<p><strong>Recommended:</strong> {_h(fix.get('recommended_strategy', ''))}</p>"
        )
        parts.append(f"<p><strong>Rationale:</strong> {_h(fix.get('rationale', ''))}</p>")
        strats = fix.get("strategies", [])
        if strats:
            parts.append(
                "<p><strong>Strategies:</strong> " + ", ".join(_h(s) for s in strats) + "</p>"
            )

    br = data.get("blast_radius", {})
    if br:
        parts.append("<h3>Blast Radius</h3>")
        parts.append(_html_kv(br))

    return "".join(parts)


def _html_scene_packet(data: dict[str, Any]) -> str:
    parts: list[str] = []
    parts.append(
        f"<p><strong>Arc:</strong> {_h(data.get('arc_id', ''))}"
        f" | <strong>Chapter:</strong> {_h(data.get('chapter_id', ''))}"
        f" | <strong>Scene #:</strong> {data.get('scene_number', '')}</p>"
    )
    parts.append(
        f"<p><strong>POV:</strong> {_h(data.get('pov_character', ''))}"
        f" | <strong>Conflict:</strong> {_h(data.get('conflict_type', ''))}"
        f" | <strong>Word target:</strong> {data.get('word_count_target', '')}</p>"
    )
    parts.append(f"<p><strong>Setting:</strong> {_h(data.get('setting_snapshot', ''))}</p>")

    parts.append("<h3>Emotional Arc</h3>")
    parts.append(
        f"<p>{_h(data.get('emotional_state_in', ''))}"
        f" → {_h(data.get('emotional_state_out', ''))}</p>"
    )

    objs = data.get("scene_objectives", [])
    if objs:
        parts.append("<h3>Objectives</h3>")
        headers = ["Type", "Description", "Achieved"]
        rows = [
            [
                _h(o.get("type", "")),
                _h(o.get("description", "")),
                (
                    '<span class="pass">✅</span>'
                    if o.get("achieved")
                    else '<span class="fail">❌</span>'
                ),
            ]
            for o in objs
        ]
        parts.append(_html_table(headers, rows))

    revealed = data.get("information_revealed", [])
    if revealed:
        parts.append("<h3>Information Revealed</h3><ul>")
        for item in revealed:
            parts.append(f"<li>{_h(item)}</li>")
        parts.append("</ul>")

    pn = data.get("pacing_notes", "")
    if pn:
        parts.append(f"<h3>Pacing Notes</h3><p>{_h(pn)}</p>")

    return "".join(parts)


def _html_provider_scorecard(data: dict[str, Any]) -> str:
    parts: list[str] = []
    parts.append(
        f"<p><strong>Provider:</strong> {_h(data.get('provider_id', ''))}"
        f" | <strong>Score:</strong> {data.get('aggregate_score', '')}"
        f" | <strong>Avg latency:</strong> {data.get('avg_latency_ms', '')} ms"
        f" | <strong>Cost:</strong> ${data.get('total_cost', '')}</p>"
    )
    parts.append(f"<p><strong>Recommendation:</strong> {_h(data.get('recommendation', ''))}</p>")

    results = data.get("task_results", [])
    if results:
        parts.append("<h3>Results</h3>")
        headers = ["Scenario", "Provider", "Score", "Latency (ms)", "Tokens", "Cost"]
        rows = [
            [
                _h(r.get("scenario_id", "")),
                _h(r.get("provider_id", "")),
                str(r.get("score", "")),
                str(r.get("latency_ms", "")),
                str(r.get("tokens_used", "")),
                f"${r.get('cost', '')}",
            ]
            for r in results
        ]
        parts.append(_html_table(headers, rows))

    return "".join(parts)


_HTML_RENDERERS: dict[str, Any] = {
    "NovelSpec": _html_novel_spec,
    "EvalReport": _html_eval_report,
    "RepairPlan": _html_repair_plan,
    "ScenePacket": _html_scene_packet,
    "ProviderScorecard": _html_provider_scorecard,
}


# ---------------------------------------------------------------------------
# Exporters
# ---------------------------------------------------------------------------


class JsonExporter:
    """Exports artifacts as pretty-printed JSON files."""

    def export(self, artifacts: list[BaseModel], output_dir: Path) -> list[Path]:
        _ensure_dir(output_dir)
        paths: list[Path] = []
        for idx, artifact in enumerate(artifacts):
            aid = _artifact_id(artifact)
            name = _safe_filename(aid) if aid else f"artifact_{idx}"
            dest = output_dir / f"{name}.json"
            data = artifact.model_dump(mode="json")
            dest.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
            paths.append(dest)
        return paths


class MarkdownExporter:
    """Exports artifacts as GitHub-compatible Markdown files."""

    def export(self, artifacts: list[BaseModel], output_dir: Path) -> list[Path]:
        _ensure_dir(output_dir)
        paths: list[Path] = []
        for idx, artifact in enumerate(artifacts):
            aid = _artifact_id(artifact)
            name = _safe_filename(aid) if aid else f"artifact_{idx}"
            dest = output_dir / f"{name}.md"

            cls_name = type(artifact).__name__
            renderer = _MD_RENDERERS.get(cls_name)
            if renderer:
                content = renderer(_flat_dump(artifact))
            else:
                content = _render_default_md(artifact)

            dest.write_text(content, encoding="utf-8")
            paths.append(dest)
        return paths


class HtmlReportExporter:
    """Exports artifacts as a single styled HTML report."""

    def export(
        self,
        artifacts: list[BaseModel],
        output_dir: Path,
        title: str = "NovelWriter Report",
    ) -> Path:
        _ensure_dir(output_dir)

        sections: list[str] = []
        for artifact in artifacts:
            sections.append(_html_artifact_section(artifact))

        timestamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

        html = (
            '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
            '<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f"<title>{_h(title)}</title>\n"
            f"<style>\n{_CSS}</style>\n"
            "</head>\n<body>\n"
            f"<h1>{_h(title)}</h1>\n"
            f"<p><em>Generated {timestamp}</em></p>\n"
            f"<p><strong>Artifacts:</strong> {len(artifacts)}</p>\n"
            "<hr>\n" + "\n".join(sections) + "\n<hr>\n<p><em>End of report</em></p>\n"
            "</body>\n</html>"
        )

        dest = output_dir / "report.html"
        dest.write_text(html, encoding="utf-8")
        return dest


# ---------------------------------------------------------------------------
# EPUB 3.0 exporter
# ---------------------------------------------------------------------------


class EpubExporter:
    """Produces EPUB 3.0 packages from artifact sets.

    Creates valid EPUB files using only the standard library.
    Supports title, author metadata, multiple chapters, and
    a generated table of contents.
    """

    MIMETYPE = "application/epub+zip"
    CONTAINER_XML = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        "  <rootfiles>\n"
        '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
        "  </rootfiles>\n"
        "</container>"
    )
    _CSS = (
        "body { font-family: Georgia, serif; margin: 1em; line-height: 1.6; }\n"
        "h1 { text-align: center; margin-bottom: 1em; }\n"
        "h2 { margin-top: 2em; }\n"
        "p { text-indent: 1.5em; margin: 0.3em 0; }\n"
        ".title-page { text-align: center; margin-top: 30%; }\n"
        ".title-page h1 { font-size: 2em; }\n"
        ".title-page .author { font-size: 1.2em; margin-top: 1em; color: #666; }\n"
    )

    def export(
        self,
        artifacts: list[BaseModel],
        output_dir: Path,
        *,
        title: str = "Untitled",
        author: str = "NovelWriter",
    ) -> list[Path]:
        """Create an EPUB file from artifacts and return the list of created paths."""
        import uuid
        import zipfile

        chapters = self._extract_chapters(artifacts)
        book_id = f"urn:uuid:{uuid.uuid4()}"
        epub_path = output_dir / f"{_safe_filename(title)}.epub"

        with zipfile.ZipFile(epub_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # mimetype must be first and uncompressed
            zf.writestr("mimetype", self.MIMETYPE, compress_type=zipfile.ZIP_STORED)

            # META-INF/container.xml
            zf.writestr("META-INF/container.xml", self.CONTAINER_XML)

            # Stylesheet
            zf.writestr("OEBPS/style.css", self._CSS)

            # Title page
            title_xhtml = self._make_title_page(title, author)
            zf.writestr("OEBPS/title.xhtml", title_xhtml)

            # Chapter files
            chapter_ids: list[tuple[str, str, str]] = []  # (file, id, title)
            for i, (ch_title, ch_text) in enumerate(chapters, 1):
                ch_id = f"chapter{i:03d}"
                ch_file = f"{ch_id}.xhtml"
                xhtml = self._make_chapter_xhtml(ch_title, ch_text)
                zf.writestr(f"OEBPS/{ch_file}", xhtml)
                chapter_ids.append((ch_file, ch_id, ch_title))

            # content.opf (package document)
            opf = self._make_content_opf(book_id, title, author, chapter_ids)
            zf.writestr("OEBPS/content.opf", opf)

            # toc.xhtml (EPUB 3 navigation document)
            toc = self._make_toc_xhtml(title, chapter_ids)
            zf.writestr("OEBPS/toc.xhtml", toc)

        return [epub_path]

    @staticmethod
    def _extract_chapters(artifacts: list[BaseModel]) -> list[tuple[str, str]]:
        """Extract (title, text) pairs from artifacts."""
        chapters: list[tuple[str, str]] = []
        for art in artifacts:
            # Handle DraftBundle-like objects
            if hasattr(art, "chapters"):
                for ch in art.chapters:
                    ch_title = getattr(ch, "title", f"Chapter {getattr(ch, 'chapter_number', '?')}")
                    ch_text = getattr(ch, "draft_text", "")
                    chapters.append((str(ch_title), str(ch_text)))
            # Handle NovelSpec (add as front matter)
            elif hasattr(art, "story_architecture"):
                meta = getattr(art, "metadata", None)
                summary = getattr(meta, "summary", "") if meta else ""
                arch = art.story_architecture
                text = (
                    f"{summary}\n\nTheme: {arch.theme_statement}\n\nMidpoint: {arch.midpoint_turn}"
                )
                chapters.append(("Novel Specification", text))
            # Handle plain text content
            elif hasattr(art, "content") and isinstance(art.content, str):
                title = getattr(getattr(art, "metadata", None), "summary", "Content")
                chapters.append((str(title), str(art.content)))

        if not chapters:
            chapters.append(("(Empty)", "No chapter content found in artifacts."))
        return chapters

    @staticmethod
    def _escape_xml(text: str) -> str:
        """Escape text for XML content."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    def _text_to_xhtml_body(self, text: str) -> str:
        """Convert plain text to XHTML paragraphs."""
        paragraphs = text.split("\n\n")
        parts: list[str] = []
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if para.startswith("# "):
                parts.append(f"<h1>{self._escape_xml(para[2:])}</h1>")
            elif para.startswith("## "):
                parts.append(f"<h2>{self._escape_xml(para[3:])}</h2>")
            elif para.startswith("### "):
                parts.append(f"<h3>{self._escape_xml(para[4:])}</h3>")
            else:
                for line in para.split("\n"):
                    line = line.strip()
                    if line:
                        parts.append(f"<p>{self._escape_xml(line)}</p>")
        return "\n".join(parts)

    def _make_title_page(self, title: str, author: str) -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!DOCTYPE html>\n"
            '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">\n'
            "<head>\n"
            f"  <title>{self._escape_xml(title)}</title>\n"
            '  <link rel="stylesheet" type="text/css" href="style.css"/>\n'
            "</head>\n"
            "<body>\n"
            '  <div class="title-page">\n'
            f"    <h1>{self._escape_xml(title)}</h1>\n"
            f'    <p class="author">{self._escape_xml(author)}</p>\n'
            "  </div>\n"
            "</body>\n"
            "</html>"
        )

    def _make_chapter_xhtml(self, title: str, text: str) -> str:
        body = self._text_to_xhtml_body(text)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!DOCTYPE html>\n"
            '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">\n'
            "<head>\n"
            f"  <title>{self._escape_xml(title)}</title>\n"
            '  <link rel="stylesheet" type="text/css" href="style.css"/>\n'
            "</head>\n"
            "<body>\n"
            f"  <h2>{self._escape_xml(title)}</h2>\n"
            f"  {body}\n"
            "</body>\n"
            "</html>"
        )

    def _make_content_opf(
        self,
        book_id: str,
        title: str,
        author: str,
        chapter_ids: list[tuple[str, str, str]],
    ) -> str:
        items = [
            '    <item id="style" href="style.css" media-type="text/css"/>',
            '    <item id="titlepage" href="title.xhtml" media-type="application/xhtml+xml"/>',
            '    <item id="toc" href="toc.xhtml"'
            ' media-type="application/xhtml+xml" properties="nav"/>',
        ]
        spine_refs = ['    <itemref idref="titlepage"/>', '    <itemref idref="toc"/>']

        for ch_file, ch_id, _ in chapter_ids:
            items.append(
                f'    <item id="{ch_id}" href="{ch_file}" media-type="application/xhtml+xml"/>'
            )
            spine_refs.append(f'    <itemref idref="{ch_id}"/>')

        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf"'
            ' version="3.0" unique-identifier="BookId">\n'
            '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
            f'    <dc:identifier id="BookId">{self._escape_xml(book_id)}</dc:identifier>\n'
            f"    <dc:title>{self._escape_xml(title)}</dc:title>\n"
            f"    <dc:creator>{self._escape_xml(author)}</dc:creator>\n"
            "    <dc:language>en</dc:language>\n"
            f'    <meta property="dcterms:modified">'
            f"{datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')}</meta>\n"
            "  </metadata>\n"
            "  <manifest>\n" + "\n".join(items) + "\n  </manifest>\n"
            "  <spine>\n" + "\n".join(spine_refs) + "\n  </spine>\n"
            "</package>"
        )

    def _make_toc_xhtml(
        self,
        title: str,
        chapter_ids: list[tuple[str, str, str]],
    ) -> str:
        nav_items: list[str] = []
        for ch_file, _, ch_title in chapter_ids:
            nav_items.append(f'      <li><a href="{ch_file}">{self._escape_xml(ch_title)}</a></li>')
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!DOCTYPE html>\n"
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"'
            ' xml:lang="en" lang="en">\n'
            "<head>\n"
            f"  <title>{self._escape_xml(title)} — Table of Contents</title>\n"
            "</head>\n"
            "<body>\n"
            '  <nav epub:type="toc" id="toc">\n'
            "    <h1>Table of Contents</h1>\n"
            "    <ol>\n" + "\n".join(nav_items) + "\n    </ol>\n"
            "  </nav>\n"
            "</body>\n"
            "</html>"
        )


# ---------------------------------------------------------------------------
# Export Engine (orchestrator)
# ---------------------------------------------------------------------------


class ExportEngine:
    """Main export orchestrator that delegates to format-specific exporters."""

    def __init__(
        self,
        output_base: Path,
        governance_gate: GovernanceExportGate | None = None,
    ) -> None:
        self._output_base = output_base
        self._json_exporter = JsonExporter()
        self._md_exporter = MarkdownExporter()
        self._html_exporter = HtmlReportExporter()
        self._epub_exporter = EpubExporter()
        self._governance_gate = governance_gate

    def _make_output_dir(self, fmt: ExportFormat, project_id: str) -> Path:
        ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        dirname = f"{project_id}_{fmt.value}_{ts}"
        return _ensure_dir(self._output_base / dirname)

    def export(
        self,
        artifacts: list[BaseModel],
        format: ExportFormat,
        project_id: str = "default",
    ) -> ExportManifest:
        # Governance gate: mandatory fail-fast before any files are written.
        gate = self._governance_gate or GovernanceExportGate(project_id)
        gate.check(artifacts)

        out_dir = self._make_output_dir(format, project_id)

        if format == ExportFormat.json:
            created = self._json_exporter.export(artifacts, out_dir)
        elif format == ExportFormat.markdown:
            created = self._md_exporter.export(artifacts, out_dir)
        elif format == ExportFormat.html:
            html_path = self._html_exporter.export(artifacts, out_dir)
            created = [html_path]
        elif format == ExportFormat.epub:
            created = self._epub_exporter.export(artifacts, out_dir)
        else:
            created = []

        artifact_ids = [_artifact_id(a) or f"idx-{i}" for i, a in enumerate(artifacts)]

        manifest = ExportManifest(
            export_id=_generate_id("EXP"),
            project_id=project_id,
            format=format,
            artifacts_exported=artifact_ids,
            exported_at=datetime.now(UTC).isoformat(),
            output_dir=str(out_dir),
            files_created=[str(p) for p in created],
        )

        manifest_path = out_dir / "export_manifest.json"
        manifest_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")

        return manifest

    def export_all_formats(
        self,
        artifacts: list[BaseModel],
        project_id: str = "default",
    ) -> list[ExportManifest]:
        return [self.export(artifacts, fmt, project_id) for fmt in ExportFormat]
