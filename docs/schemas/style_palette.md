---
title: "Style Palette Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Style Palette Canonical Schema

## Purpose
Define a parameterized, originality-safe set of style variables used by the draft engine.

## Scope
Style Palettes are derived from safe sources or user preferences and must avoid living-author imitation.

## Stable ID Rules
- **id format:** `style_<slug>_<YYYYMMDD>_<seq>`

## Versioning Rules
Semantic versioning; updates require change log entries and re-validation.

## Traceability Requirements
- Record `source_refs` for any corpus used in palette extraction.
- Include `risk_review` status for originality checks.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `style_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| palette_name | string | free text | yes | n/a | <= 80 chars | Human label |
| voice_profile | object | structured | yes | n/a | Must include tone | Voice settings |
| sentence_profile | object | structured | yes | n/a | Must include length bands | Syntax controls |
| dialogue_ratio | number | 0-100 | yes | n/a | 0-100 | Dialogue share |
| description_density | string | low/medium/high | yes | medium | Allowed set | Description level |
| metaphor_density | string | low/medium/high | yes | low | Allowed set | Figurative language |
| pov_stability | string | strict/relaxed | yes | strict | Allowed set | POV guardrail |
| profanity_level | string | none/low/medium/high | yes | low | Allowed set | Language control |
| risk_review | string | pending/approved/rejected | yes | pending | Must be set | Originality review |

## Validation Rules
- `risk_review` must be `approved` before use in drafting.
- `dialogue_ratio` must align with `sentence_profile` thresholds.

## Invariants
- No palette may contain author names or mimicry instructions.

## Common Failure Modes
- Using unapproved corpora for palette extraction.
- Missing risk review status.
