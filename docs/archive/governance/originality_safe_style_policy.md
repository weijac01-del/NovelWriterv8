---
title: "Originality-Safe Style Policy"
version: "1.0.0"
source: "M3 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Originality-Safe Style Policy

## Purpose
Ensure style variables remain parameterized and non-imitative.

## Guardrails
- Prohibit living-author imitation requests.
- Prohibit direct phrasing reuse from any corpus.
- Require risk review for any palette derived from external sources.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| imitation_risk | string | low/medium/high | yes | medium | Must be set | Risk rating |
| prohibited_phrases | array | free text | no | [] | Must be empty for use | Block list |
| review_status | string | pending/approved/rejected | yes | pending | Must be set | Governance status |

## Validation Rules
- `review_status=approved` required before drafting.

## Invariants
- Style outputs must be described as variables, not imitation.

## Common Failure Modes
- Including author names in palette descriptions.

## Change Log
- 2026-01-28: Initial originality-safe style policy defined.
