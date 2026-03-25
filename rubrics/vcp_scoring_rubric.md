---
title: "Viral/Commercial Potential (VCP) Scoring Rubric"
version: "1.0.0"
source: "M2 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Viral/Commercial Potential (VCP) Scoring Rubric

## Purpose
Define a weighted scoring system for ranking Topic Signals for US fiction markets.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| rubric_id | string | `vcp_rubric_*` | yes | n/a | Must be unique | Rubric identifier |
| component | string | controlled | yes | n/a | Must be listed | Component name |
| weight | number | 0-1 | yes | n/a | Weights sum to 1.0 | Weight value |
| score | number | 0-100 | yes | n/a | 0-100 | Component score |
| evidence_refs | array | structured | yes | [] | Must resolve | Evidence links |

## Rubric Components
| Component | Weight | Description | Why It Matters |
| --- | --- | --- | --- |
| Demand Signal Strength | 0.25 | Evidence volume and recency | Indicates market appetite |
| Differentiation Potential | 0.20 | Ability to stand out without imitation | Supports originality and positioning |
| Audience Fit | 0.20 | Alignment with target readers | Reduces mismatch risk |
| Monetization Path | 0.15 | Clear sales/channel fit | Improves conversion likelihood |
| Risk Profile | 0.10 | Compliance and originality risk | Prevents platform issues |
| Longevity | 0.10 | Shelf-life beyond trend spike | Sustains revenue |

## Scoring Guidelines
- Each component scored 0-100.
- Weighted average produces total VCP.
- Confidence level (low/medium/high) required.

## Validation Rules
- Must include evidence references for each component.
- Total weights must sum to 1.0.

## Common Failure Modes
- Weight drift across components.
- Lack of evidence for differentiation claims.

## Change Log
- 2026-01-28: Initial VCP rubric defined.
