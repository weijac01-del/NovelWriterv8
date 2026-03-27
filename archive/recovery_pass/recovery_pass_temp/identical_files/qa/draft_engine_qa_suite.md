---
title: "Draft Engine QA Suite"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Draft Engine QA Suite

## Purpose
Define QA gate checks for chapter drafts, focusing on continuity, pacing, POV, and compliance.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| suite_id | string | `suite_draft_*` | yes | n/a | Must be unique | Suite identifier |
| chapter_ref | string | path/URI | yes | n/a | Must resolve | Chapter file |
| checks | array | structured | yes | [] | Non-empty | Check list |
| severity_threshold | string | low/medium/high | yes | medium | Allowed set | Pass threshold |

## QA Checks
- Continuity ledger consistency.
- POV stability and tense consistency.
- Pacing adherence to spec.
- Trope compliance and content rating.
- Plot logic sanity checks.

## Validation Rules
- Any critical failure requires regeneration within bounded retries.

## Common Failure Modes
- POV drift across scenes.
- Contradictions with continuity ledger.

## Change Log
- 2026-01-28: Initial draft engine QA suite defined.
