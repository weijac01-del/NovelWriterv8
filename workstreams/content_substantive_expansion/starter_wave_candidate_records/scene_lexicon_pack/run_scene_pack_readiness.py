#!/usr/bin/env python3
"""Pack-local readiness rerun for scene_lexicon_pack.

This script performs pack-local checks only and refreshes pack evidence artifacts.
It intentionally does not touch shared integration/runtime surfaces.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
PACK_ROOT = ROOT / "workstreams/content_substantive_expansion/starter_wave_candidate_records/scene_lexicon_pack"
LIVE_ROOT = ROOT / "libraries/editorial_packs/scene_lexicon_pack"
STAGED_ROOT = PACK_ROOT / "prepared_source_tree/libraries/editorial_packs/scene_lexicon_pack"

HIGH_RISK_FIELDS = [
    "definition",
    "narrative_function",
    "action_affordances",
    "interaction_affordances",
    "continuity_risks",
    "cliche_or_taboo_signals",
    "repair_implication",
    "downstream_uses",
    "provenance.notes",
]

SCAFFOLD_FIELDS = [
    "repair_implication.downstream_use",
    "repair_implication.failure_if_ignored",
    "repair_implication.repair_guidance",
    "provenance.notes",
]

SEQ_THRESHOLD = 0.88
JACCARD_THRESHOLD = 0.82

# If the top repeated stem count in these fields exceeds threshold,
# pack-local readiness must fail open pending targeted de-templating.
SCAFFOLD_BLOCKER_THRESHOLDS = {
    "repair_implication.downstream_use": 12,
    "repair_implication.failure_if_ignored": 12,
    "repair_implication.repair_guidance": 12,
    "provenance.notes": 6,
}


@dataclass
class PairScore:
    left: str
    right: str
    seq_ratio: float
    jaccard: float
    flagged: bool


def _load_records(root: Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    for file in sorted(root.glob("*/*.json")):
        payload = json.loads(file.read_text())
        records[payload["record_id"]] = payload
    return records


def _canon(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(obj: Any) -> str:
    return hashlib.sha256(_canon(obj).encode("utf-8")).hexdigest()


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _jaccard(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta and not tb:
        return 1.0
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _seq_ratio(a: str, b: str) -> float:
    from difflib import SequenceMatcher

    return SequenceMatcher(None, a, b).ratio()


def _grab(obj: dict[str, Any], dotted: str) -> Any:
    cur: Any = obj
    for key in dotted.split("."):
        if isinstance(cur, dict):
            cur = cur.get(key)
        else:
            return None
    return cur


def _to_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(_to_text(v) for v in value)
    if isinstance(value, dict):
        return "\n".join(f"{k}:{_to_text(v)}" for k, v in sorted(value.items()))
    return str(value)


def _pair_score(a: dict[str, Any], b: dict[str, Any], fields: list[str]) -> PairScore:
    t1 = "\n".join(_to_text(_grab(a, f)) for f in fields)
    t2 = "\n".join(_to_text(_grab(b, f)) for f in fields)
    seq_ratio = _seq_ratio(t1, t2)
    jaccard = _jaccard(t1, t2)
    flagged = seq_ratio >= SEQ_THRESHOLD or jaccard >= JACCARD_THRESHOLD
    return PairScore(
        left=a["record_id"],
        right=b["record_id"],
        seq_ratio=round(seq_ratio, 4),
        jaccard=round(jaccard, 4),
        flagged=flagged,
    )


def _scaffold_repetition(records: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    repeats: list[dict[str, Any]] = []
    for field in SCAFFOLD_FIELDS:
        stems: dict[str, int] = {}
        for rec in records.values():
            text = _to_text(_grab(rec, field)).strip()
            if not text:
                continue
            stem = " ".join(re.findall(r"[a-z0-9]+", text.lower())[:8])
            stems[stem] = stems.get(stem, 0) + 1
        top = sorted(stems.items(), key=lambda it: it[1], reverse=True)[:3]
        top_stems = [{"stem": stem, "count": count} for stem, count in top if stem and count > 1]
        threshold = SCAFFOLD_BLOCKER_THRESHOLDS[field]
        max_repeat = max((item["count"] for item in top_stems), default=0)
        repeats.append(
            {
                "field": field,
                "threshold": threshold,
                "max_repeat": max_repeat,
                "blocker": max_repeat > threshold,
                "top_stems": top_stems,
            }
        )
    return repeats


def _scaffold_blockers(scaffold_summary: list[dict[str, Any]]) -> list[str]:
    blockers: list[str] = []
    for item in scaffold_summary:
        if item["blocker"]:
            blockers.append(
                "Scaffold/provenance repetition exceeds threshold in "
                f"{item['field']} (max_repeat={item['max_repeat']}, threshold={item['threshold']})"
            )
    return blockers


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def main() -> None:
    run_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    live_records = _load_records(LIVE_ROOT)
    staged_records = _load_records(STAGED_ROOT)

    if set(live_records) != set(staged_records):
        missing_live = sorted(set(staged_records) - set(live_records))
        missing_staged = sorted(set(live_records) - set(staged_records))
        raise SystemExit(
            "Record-id mismatch between live and staged trees: "
            f"missing_live={missing_live} missing_staged={missing_staged}"
        )

    materially_different = 0
    for rid in sorted(live_records):
        if _sha(live_records[rid]) != _sha(staged_records[rid]):
            materially_different += 1

    regression = json.loads((PACK_ROOT / "test_regression_cases.json").read_text())
    case_results = []
    for case in regression["cases"]:
        left, right = case["record_pair"]
        score = _pair_score(staged_records[left], staged_records[right], case["tracked_fields"])
        case_results.append(
            {
                "id": case["id"],
                "failure_family": case["failure_family"],
                "record_pair": case["record_pair"],
                "tracked_fields": case["tracked_fields"],
                "seq_ratio": score.seq_ratio,
                "jaccard": score.jaccard,
                "flagged_collision": score.flagged,
            }
        )

    same_family_scores: list[PairScore] = []
    same_subtype_scores: list[PairScore] = []
    records = list(staged_records.values())
    for a, b in itertools.combinations(records, 2):
        if a["scene_family"] == b["scene_family"] and a["subtype"] != b["subtype"]:
            same_family_scores.append(_pair_score(a, b, HIGH_RISK_FIELDS))
        if a["subtype"] == b["subtype"] and a["scene_family"] != b["scene_family"]:
            same_subtype_scores.append(_pair_score(a, b, HIGH_RISK_FIELDS))

    same_family_scores.sort(key=lambda s: (s.seq_ratio, s.jaccard), reverse=True)
    same_subtype_scores.sort(key=lambda s: (s.seq_ratio, s.jaccard), reverse=True)

    flagged_same_family = [s for s in same_family_scores if s.flagged]
    flagged_same_subtype = [s for s in same_subtype_scores if s.flagged]
    flagged_regression = [c for c in case_results if c["flagged_collision"]]

    scaffold_summary = _scaffold_repetition(staged_records)
    scaffold_repeat_blockers = _scaffold_blockers(scaffold_summary)

    blockers = []
    if flagged_regression or flagged_same_family or flagged_same_subtype:
        blockers.append("Pack-local shell-reuse collisions still present in staged records")
    blockers.extend(scaffold_repeat_blockers)
    blockers.append("Manual editorial distinctiveness audit still required")
    blockers.append("Shared integration wiring/promoted-runtime refresh deferred to later central pass")

    readiness_state = "pack_local_ready_for_lock_pass" if len(blockers) == 2 else "not_pack_locally_ready"

    summary = {
        "run_at_utc": run_at,
        "pack": "scene_lexicon_pack",
        "record_count": len(staged_records),
        "parity": {
            "staged_records_audited": len(staged_records),
            "materially_different_count": materially_different,
            "all_materially_different": materially_different == len(staged_records),
        },
        "regression_cases": {
            "total": len(case_results),
            "flagged": len(flagged_regression),
            "results": case_results,
        },
        "collision_checks": {
            "same_family_cross_subtype": {
                "pairs_scanned": len(same_family_scores),
                "flagged": len(flagged_same_family),
            },
            "same_subtype_cross_family": {
                "pairs_scanned": len(same_subtype_scores),
                "flagged": len(flagged_same_subtype),
            },
        },
        "scaffold_repetition": scaffold_summary,
        "scaffold_repetition_blockers": scaffold_repeat_blockers,
        "readiness_state": readiness_state,
        "blockers": blockers,
    }

    _write_json(PACK_ROOT / "validator_run_summary.json", summary)

    live_audit = {
        "audit_version": "10.7-scene-lexicon-readiness-rerun",
        "scope": "scene_lexicon_pack_staged_local_readiness_rerun",
        "run_at_utc": run_at,
        "record_count": len(staged_records),
        "method": "pack-local parity + regression + collision checks using staged source tree against live library",
        "parity_summary": summary["parity"],
        "regression_case_summary": {
            "total_cases": len(case_results),
            "flagged_cases": len(flagged_regression),
            "case_results": case_results,
        },
        "collision_summary": {
            "same_family_cross_subtype": {
                "pairs_scanned": len(same_family_scores),
                "flagged_pairs": len(flagged_same_family),
                "top_pairs": [s.__dict__ for s in same_family_scores[:10]],
            },
            "same_subtype_cross_family": {
                "pairs_scanned": len(same_subtype_scores),
                "flagged_pairs": len(flagged_same_subtype),
                "top_pairs": [s.__dict__ for s in same_subtype_scores[:10]],
            },
        },
        "scaffold_repetition_summary": scaffold_summary,
        "scaffold_repetition_blockers": scaffold_repeat_blockers,
        "readiness": {
            "pack_local_readiness": readiness_state == "pack_local_ready_for_lock_pass",
            "integration_readiness": False,
            "promotion_readiness": False,
            "remaining_blockers": blockers,
        },
    }
    _write_json(PACK_ROOT / "live_pack_audit.json", live_audit)

    def _pair_line(s: PairScore) -> str:
        return (
            f"- `{s.left}` ↔ `{s.right}` — seq={s.seq_ratio:.4f}, "
            f"jaccard={s.jaccard:.4f}, flagged={str(s.flagged).lower()}"
        )

    scaffold_blocker_note = (
        "Scaffold/provenance blocker(s) are active in validator_run_summary/live_pack_audit."
        if scaffold_repeat_blockers
        else "No scaffold/provenance repetition blocker crossed configured thresholds."
    )

    (PACK_ROOT / "family_collision_map.md").write_text(
        "\n".join(
            [
                "# Family Collision Map — Scene Readiness Rerun",
                "",
                f"Run timestamp (UTC): `{run_at}`.",
                "",
                "This map reports **same-family cross-subtype** shell-reuse risk from staged source records.",
                "",
                f"- Pairs scanned: **{len(same_family_scores)}**",
                f"- Flagged pairs: **{len(flagged_same_family)}** (threshold: seq >= {SEQ_THRESHOLD} or jaccard >= {JACCARD_THRESHOLD})",
                "",
                "## Top collision-risk pairs (by sequence ratio/jaccard)",
                *[_pair_line(s) for s in same_family_scores[:12]],
                "",
                "## Readiness implication",
                (
                    "No same-family cross-subtype pairs crossed the pack-local shell-reuse threshold in this rerun."
                    if not flagged_same_family
                    else "Flagged same-family pairs remain and block pack-local readiness."
                ),
                scaffold_blocker_note,
            ]
        )
        + "\n"
    )

    (PACK_ROOT / "subtype_collision_map.md").write_text(
        "\n".join(
            [
                "# Subtype Collision Map — Scene Readiness Rerun",
                "",
                f"Run timestamp (UTC): `{run_at}`.",
                "",
                "This map reports **same-subtype cross-family** shell-reuse risk from staged source records.",
                "",
                f"- Pairs scanned: **{len(same_subtype_scores)}**",
                f"- Flagged pairs: **{len(flagged_same_subtype)}** (threshold: seq >= {SEQ_THRESHOLD} or jaccard >= {JACCARD_THRESHOLD})",
                "",
                "## Top collision-risk pairs (by sequence ratio/jaccard)",
                *[_pair_line(s) for s in same_subtype_scores[:12]],
                "",
                "## Regression hotspot results",
                *[
                    f"- `{c['id']}` `{c['record_pair'][0]}` ↔ `{c['record_pair'][1]}` — seq={c['seq_ratio']:.4f}, jaccard={c['jaccard']:.4f}, flagged={str(c['flagged_collision']).lower()}"
                    for c in case_results
                ],
                "",
                "## Readiness implication",
                (
                    "No same-subtype cross-family pairs crossed the pack-local shell-reuse threshold in this rerun."
                    if not flagged_same_subtype
                    else "Flagged same-subtype pairs remain and block pack-local readiness."
                ),
                scaffold_blocker_note,
            ]
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
