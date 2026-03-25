"""Editorial Control Plane – inspect and debug the narrative runtime.

Provides tools for inspecting graph runs, QA findings, context bundles,
and generating self-contained HTML reports.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Optional

from novelwriter.artifacts import (
    CheckpointState,
    ContextBundle,
    EvalIssue,
    EvalReport,
    LedgerVersion,
    StepRecord,
)


# ---------------------------------------------------------------------------
# RunInspector
# ---------------------------------------------------------------------------

class RunInspector:
    """Inspects graph runs, checkpoints, and execution traces."""

    def __init__(self, checkpoint_dir: Path) -> None:
        self.checkpoint_dir = checkpoint_dir

    def list_checkpoints(self) -> list[dict]:
        """List all checkpoints in the directory.

        Returns list of dicts with keys:
        ``checkpoint_id``, ``run_id``, ``project_id``, ``created_at``,
        ``step_count``.
        """
        results: list[dict] = []
        if not self.checkpoint_dir.exists():
            return results
        for path in sorted(self.checkpoint_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                cp = CheckpointState.model_validate(data)
                results.append(
                    {
                        "checkpoint_id": cp.checkpoint_id,
                        "run_id": cp.run_id,
                        "project_id": cp.project_id,
                        "created_at": cp.created_at,
                        "step_count": len(cp.step_records),
                    }
                )
            except Exception:  # noqa: BLE001 – best-effort listing
                continue
        return results

    def load_checkpoint(self, checkpoint_id: str) -> Optional[CheckpointState]:
        """Load a specific checkpoint by ID."""
        if not self.checkpoint_dir.exists():
            return None
        for path in self.checkpoint_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                cp = CheckpointState.model_validate(data)
                if cp.checkpoint_id == checkpoint_id:
                    return cp
            except Exception:  # noqa: BLE001
                continue
        return None

    def inspect_step(
        self, checkpoint: CheckpointState, step_id: str
    ) -> Optional[StepRecord]:
        """Get details of a specific step from a checkpoint."""
        for step in checkpoint.step_records:
            if step.step_id == step_id:
                return step
        return None

    def get_step_timeline(self, checkpoint: CheckpointState) -> list[dict]:
        """Get a timeline of all steps with status, duration, and tokens.

        Returns list of dicts with keys:
        ``step_id``, ``status``, ``started_at``, ``completed_at``,
        ``duration``, ``tokens``, ``cost``.
        """
        timeline: list[dict] = []
        for step in checkpoint.step_records:
            timeline.append(
                {
                    "step_id": step.step_id,
                    "status": step.status.value,
                    "started_at": step.started_at,
                    "completed_at": step.completed_at,
                    "duration": step.duration_seconds,
                    "tokens": step.token_count,
                    "cost": step.cost_estimate,
                }
            )
        return timeline

    def compare_branches(
        self,
        checkpoint_a: CheckpointState,
        checkpoint_b: CheckpointState,
    ) -> dict:
        """Compare two checkpoints/branches.

        Returns dict with keys:
        ``common_steps``, ``divergent_steps``, ``a_only_steps``,
        ``b_only_steps``, ``metric_comparison``.
        """
        a_steps = {s.step_id: s for s in checkpoint_a.step_records}
        b_steps = {s.step_id: s for s in checkpoint_b.step_records}

        a_ids = set(a_steps)
        b_ids = set(b_steps)

        common_ids = a_ids & b_ids
        common_steps: list[str] = []
        divergent_steps: list[str] = []
        for sid in sorted(common_ids):
            if a_steps[sid].status == b_steps[sid].status:
                common_steps.append(sid)
            else:
                divergent_steps.append(sid)

        a_tokens = sum(s.token_count or 0 for s in checkpoint_a.step_records)
        b_tokens = sum(s.token_count or 0 for s in checkpoint_b.step_records)
        a_cost = sum(s.cost_estimate or 0.0 for s in checkpoint_a.step_records)
        b_cost = sum(s.cost_estimate or 0.0 for s in checkpoint_b.step_records)

        return {
            "common_steps": common_steps,
            "divergent_steps": divergent_steps,
            "a_only_steps": sorted(a_ids - b_ids),
            "b_only_steps": sorted(b_ids - a_ids),
            "metric_comparison": {
                "a_total_tokens": a_tokens,
                "b_total_tokens": b_tokens,
                "a_total_cost": a_cost,
                "b_total_cost": b_cost,
            },
        }


# ---------------------------------------------------------------------------
# QAInspector
# ---------------------------------------------------------------------------

class QAInspector:
    """Inspects QA findings with evidence."""

    def summarize_eval_report(self, report: EvalReport) -> dict:
        """Summarize an eval report for display.

        Returns dict with keys:
        ``target_id``, ``overall_score``, ``passed``, ``total_issues``,
        ``issues_by_severity``, ``issues_by_family``, ``top_issues``.
        """
        all_issues: list[EvalIssue] = []
        for result in report.evaluator_results:
            all_issues.extend(result.issues)

        severity_counts: dict[str, int] = {}
        family_counts: dict[str, int] = {}
        for issue in all_issues:
            sev = issue.severity.value
            fam = issue.family.value
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
            family_counts[fam] = family_counts.get(fam, 0) + 1

        severity_order = ["critical", "high", "medium", "low", "info"]
        sorted_issues = sorted(
            all_issues,
            key=lambda i: severity_order.index(i.severity.value)
            if i.severity.value in severity_order
            else len(severity_order),
        )
        top_issues = [
            {
                "issue_id": i.issue_id,
                "severity": i.severity.value,
                "family": i.family.value,
                "description": i.description,
            }
            for i in sorted_issues[:10]
        ]

        return {
            "target_id": report.target_id,
            "overall_score": report.overall_score,
            "passed": report.overall_passed,
            "total_issues": len(all_issues),
            "issues_by_severity": severity_counts,
            "issues_by_family": family_counts,
            "top_issues": top_issues,
        }

    def format_issue_evidence(self, issue: EvalIssue) -> str:
        """Format an issue with its evidence for display."""
        lines = [
            f"[{issue.severity.value.upper()}] {issue.family.value}",
            f"  Description: {issue.description}",
            f"  Evidence:    {issue.evidence}",
            f"  Location:    {issue.location_ref}",
            f"  Hint:        {issue.repair_hint}",
        ]
        return "\n".join(lines)

    def build_findings_table(self, report: EvalReport) -> list[list[str]]:
        """Build a table of findings.

        Each row: ``[severity, family, description, evidence, location]``.
        """
        rows: list[list[str]] = []
        for result in report.evaluator_results:
            for issue in result.issues:
                rows.append(
                    [
                        issue.severity.value,
                        issue.family.value,
                        issue.description,
                        issue.evidence,
                        issue.location_ref,
                    ]
                )
        return rows


# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

_CSS = """\
body{font-family:system-ui,-apple-system,sans-serif;margin:2rem;color:#1a1a1a;background:#fafafa;line-height:1.6}
h1,h2,h3{margin-top:1.5rem}
table{border-collapse:collapse;width:100%;margin:1rem 0}
th,td{border:1px solid #d0d0d0;padding:.5rem .75rem;text-align:left}
th{background:#e8e8e8}
tr:nth-child(even){background:#f5f5f5}
.badge{display:inline-block;padding:.15rem .5rem;border-radius:.25rem;font-size:.85rem;font-weight:600;color:#fff}
.badge-critical{background:#b91c1c}.badge-high{background:#dc2626}.badge-medium{background:#d97706}
.badge-low{background:#2563eb}.badge-info{background:#6b7280}
.metric{font-size:1.4rem;font-weight:700}
.card{background:#fff;border:1px solid #e0e0e0;border-radius:.5rem;padding:1rem 1.25rem;margin:.75rem 0}
footer{margin-top:2rem;color:#888;font-size:.85rem}
"""


def _severity_badge(severity: str) -> str:
    cls = f"badge badge-{severity}"
    return f'<span class="{cls}">{escape(severity.upper())}</span>'


def _html_skeleton(title: str, body: str) -> str:
    now = datetime.now(tz=timezone.utc).isoformat(timespec="seconds")
    return (
        "<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'>"
        f"<title>{escape(title)}</title>"
        f"<style>{_CSS}</style></head><body>"
        f"<h1>{escape(title)}</h1>{body}"
        f"<footer>Generated {now}</footer></body></html>"
    )


# ---------------------------------------------------------------------------
# HTMLReportGenerator
# ---------------------------------------------------------------------------

class HTMLReportGenerator:
    """Generates self-contained HTML inspection reports."""

    def generate_run_report(
        self, checkpoint: CheckpointState, output_path: Path
    ) -> Path:
        """Generate an HTML report for a pipeline run."""
        inspector = RunInspector(Path("."))
        timeline = inspector.get_step_timeline(checkpoint)

        rows = ""
        for entry in timeline:
            rows += (
                "<tr>"
                f"<td>{escape(entry['step_id'])}</td>"
                f"<td>{escape(entry['status'])}</td>"
                f"<td>{escape(str(entry['started_at'] or ''))}</td>"
                f"<td>{escape(str(entry['completed_at'] or ''))}</td>"
                f"<td>{entry['duration'] if entry['duration'] is not None else ''}</td>"
                f"<td>{entry['tokens'] if entry['tokens'] is not None else ''}</td>"
                f"<td>{entry['cost'] if entry['cost'] is not None else ''}</td>"
                "</tr>"
            )

        body = (
            f"<div class='card'>"
            f"<p><b>Run ID:</b> {escape(checkpoint.run_id)}</p>"
            f"<p><b>Project:</b> {escape(checkpoint.project_id)}</p>"
            f"<p><b>Created:</b> {escape(checkpoint.created_at)}</p>"
            f"<p><b>Steps:</b> <span class='metric'>{len(checkpoint.step_records)}</span></p>"
            f"</div>"
            f"<h2>Step Timeline</h2>"
            f"<table><thead><tr>"
            f"<th>Step</th><th>Status</th><th>Started</th><th>Completed</th>"
            f"<th>Duration (s)</th><th>Tokens</th><th>Cost</th>"
            f"</tr></thead><tbody>{rows}</tbody></table>"
        )

        state_section = ""
        if checkpoint.graph_state:
            state_section = (
                "<h2>Graph State</h2>"
                f"<pre>{escape(json.dumps(checkpoint.graph_state, indent=2))}</pre>"
            )
        body += state_section

        html = _html_skeleton(
            f"Run Report – {checkpoint.checkpoint_id}", body
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def generate_qa_report(
        self, eval_report: EvalReport, output_path: Path
    ) -> Path:
        """Generate an HTML report for QA findings."""
        qa = QAInspector()
        summary = qa.summarize_eval_report(eval_report)
        findings = qa.build_findings_table(eval_report)

        score_color = "#16a34a" if summary["passed"] else "#dc2626"
        body = (
            f"<div class='card'>"
            f"<p><b>Target:</b> {escape(summary['target_id'])}</p>"
            f"<p><b>Score:</b> <span class='metric' style='color:{score_color}'>"
            f"{summary['overall_score']:.2f}</span></p>"
            f"<p><b>Passed:</b> {'Yes' if summary['passed'] else 'No'}</p>"
            f"<p><b>Total Issues:</b> {summary['total_issues']}</p>"
            f"</div>"
        )

        if summary["issues_by_severity"]:
            body += "<h2>Issues by Severity</h2><p>"
            for sev, count in summary["issues_by_severity"].items():
                body += f"{_severity_badge(sev)} {count} &nbsp; "
            body += "</p>"

        rows = ""
        for row in findings:
            sev, fam, desc, evidence, loc = row
            rows += (
                f"<tr><td>{_severity_badge(sev)}</td>"
                f"<td>{escape(fam)}</td>"
                f"<td>{escape(desc)}</td>"
                f"<td>{escape(evidence)}</td>"
                f"<td>{escape(loc)}</td></tr>"
            )
        body += (
            "<h2>Findings</h2>"
            "<table><thead><tr>"
            "<th>Severity</th><th>Family</th><th>Description</th>"
            "<th>Evidence</th><th>Location</th>"
            "</tr></thead><tbody>" + rows + "</tbody></table>"
        )

        html = _html_skeleton(
            f"QA Report – {eval_report.target_id}", body
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def generate_ledger_report(
        self, ledger_version: LedgerVersion, output_path: Path
    ) -> Path:
        """Generate an HTML report for continuity ledger state."""
        rows = ""
        for entry in ledger_version.entries:
            rows += (
                f"<tr>"
                f"<td>{escape(entry.entry_id)}</td>"
                f"<td>{escape(entry.entry_type)}</td>"
                f"<td>{escape(entry.entity_id)}</td>"
                f"<td>{escape(entry.key)}</td>"
                f"<td>{escape(entry.value)}</td>"
                f"<td>{escape(entry.scene_ref)}</td>"
                f"<td>{escape(entry.chapter_ref)}</td>"
                f"<td>{'✓' if entry.validated else '✗'}</td>"
                f"</tr>"
            )

        body = (
            f"<div class='card'>"
            f"<p><b>Ledger ID:</b> {escape(ledger_version.ledger_id)}</p>"
            f"<p><b>Version:</b> {ledger_version.version}</p>"
            f"<p><b>Entries:</b> <span class='metric'>{ledger_version.entry_count}</span></p>"
            f"<p><b>Last Scene:</b> {escape(ledger_version.last_scene_processed)}</p>"
            f"<p><b>Last Chapter:</b> {escape(ledger_version.last_chapter_processed)}</p>"
            f"</div>"
            f"<h2>Ledger Entries</h2>"
            f"<table><thead><tr>"
            f"<th>ID</th><th>Type</th><th>Entity</th><th>Key</th>"
            f"<th>Value</th><th>Scene</th><th>Chapter</th><th>Valid</th>"
            f"</tr></thead><tbody>{rows}</tbody></table>"
        )

        html = _html_skeleton(
            f"Ledger Report – {ledger_version.ledger_id} v{ledger_version.version}",
            body,
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def generate_comparison_report(
        self, comparison: dict, output_path: Path
    ) -> Path:
        """Generate an HTML report comparing two branches."""
        metrics = comparison.get("metric_comparison", {})

        body = (
            "<div class='card'>"
            f"<p><b>Common steps:</b> {len(comparison.get('common_steps', []))}</p>"
            f"<p><b>Divergent steps:</b> {len(comparison.get('divergent_steps', []))}</p>"
            f"<p><b>A-only steps:</b> {len(comparison.get('a_only_steps', []))}</p>"
            f"<p><b>B-only steps:</b> {len(comparison.get('b_only_steps', []))}</p>"
            "</div>"
        )

        body += (
            "<h2>Metric Comparison</h2>"
            "<table><thead><tr><th>Metric</th><th>Branch A</th><th>Branch B</th></tr></thead><tbody>"
            f"<tr><td>Total Tokens</td><td>{metrics.get('a_total_tokens', 0)}</td>"
            f"<td>{metrics.get('b_total_tokens', 0)}</td></tr>"
            f"<tr><td>Total Cost</td><td>{metrics.get('a_total_cost', 0)}</td>"
            f"<td>{metrics.get('b_total_cost', 0)}</td></tr>"
            "</tbody></table>"
        )

        def _step_list(title: str, steps: list[str]) -> str:
            if not steps:
                return ""
            items = "".join(f"<li>{escape(s)}</li>" for s in steps)
            return f"<h2>{escape(title)}</h2><ul>{items}</ul>"

        body += _step_list("Common Steps", comparison.get("common_steps", []))
        body += _step_list("Divergent Steps", comparison.get("divergent_steps", []))
        body += _step_list("A-Only Steps", comparison.get("a_only_steps", []))
        body += _step_list("B-Only Steps", comparison.get("b_only_steps", []))

        html = _html_skeleton("Branch Comparison Report", body)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        return output_path


# ---------------------------------------------------------------------------
# ContextBundleInspector
# ---------------------------------------------------------------------------

class ContextBundleInspector:
    """Inspects context bundles for debugging."""

    def summarize_bundle(self, bundle: ContextBundle) -> dict:
        """Summarize a context bundle.

        Returns dict with keys:
        ``task_type``, ``total_tokens``, ``budget``, ``utilization``,
        ``sources``, ``entry_count``.
        """
        sources: set[str] = set()
        for entry in bundle.entries:
            sources.add(entry.source.value if hasattr(entry.source, "value") else str(entry.source))

        budget = bundle.context_budget
        used = bundle.total_tokens_estimated
        utilization = (used / budget) if budget > 0 else 0.0

        return {
            "task_type": bundle.task_type,
            "total_tokens": used,
            "budget": budget,
            "utilization": round(utilization, 4),
            "sources": sorted(sources),
            "entry_count": len(bundle.entries),
        }

    def check_budget_utilization(self, bundle: ContextBundle) -> dict:
        """Check how well the budget is utilized.

        Returns dict with keys:
        ``budget``, ``used``, ``utilization_pct``, ``wasted``,
        ``over_budget``.
        """
        budget = bundle.context_budget
        used = bundle.total_tokens_estimated
        utilization_pct = round((used / budget) * 100, 2) if budget > 0 else 0.0
        wasted = max(budget - used, 0)
        over_budget = used > budget

        return {
            "budget": budget,
            "used": used,
            "utilization_pct": utilization_pct,
            "wasted": wasted,
            "over_budget": over_budget,
        }
