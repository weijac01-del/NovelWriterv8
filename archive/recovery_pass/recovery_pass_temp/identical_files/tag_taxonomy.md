---
title: "Tag Taxonomy"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Tag Taxonomy

## Purpose
Provide a controlled vocabulary for consistent tagging across artifacts.

## Taxonomy Groups
- **Genres:** romance, fantasy, sci-fi, thriller, mystery, horror, historical, literary
- **Craft Topics:** pacing, POV, dialogue, worldbuilding, character_arc, theme
- **Compliance Flags:** violence, sexual_content, hate_speech, self_harm, illegal_activity
- **Market Signals:** rising, evergreen, saturated, niche

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| tag | string | controlled | yes | n/a | Must match taxonomy | Tag value |
| category | string | controlled | yes | n/a | Must be listed | Taxonomy group |
| description | string | free text | no | null | <= 120 chars | Optional description |

## Validation Rules
- Tags outside the taxonomy require governance approval before use.

## Invariants
- All tags must be lower-case and hyphenated.

## Common Failure Modes
- Introducing ad-hoc tags that fragment search.

## Change Log
- 2026-01-28: Initial taxonomy defined.
