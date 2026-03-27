---
title: "Style QA Suite"
version: "1.0.0"
source: "M3 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Style QA Suite

## Purpose
Define measurable checks for style compliance and originality-safe constraints.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| suite_id | string | `suite_style_*` | yes | n/a | Must be unique | Suite identifier |
| palette_id | string | `style_*` | yes | n/a | Must resolve | Style palette |
| checks | array | structured | yes | [] | Non-empty | Check list |
| tolerance | string | strict/standard/lenient | yes | standard | Allowed set | Thresholds |

## QA Checks
- Sentence length distribution within specified bands.
- Dialogue ratio within palette range.
- POV stability within allowed drift.
- Metaphor density within range.
- Profanity level matches rating.

## Validation Rules
- Any deviation beyond tolerance flags a warning or fail.
- Style QA results must be stored as `/schemas/qa_results.md`.

## Common Failure Modes
- Excessive POV shifts.
- Dialogue ratio outside target range.

## Change Log
- 2026-01-28: Initial style QA suite defined.
