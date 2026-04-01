---
title: "Style Wizard Flow"
version: "1.0.0"
source: "M3 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Style Wizard Flow

## Purpose
Provide a user-facing flow to select style variables without author imitation.

## Flow Steps
1. **Goal Setting** — tone, pace, audience expectations.
2. **Slider Selection** — sentence length, dialogue ratio, description density.
3. **Constraint Bundles** — POV stability, profanity level, metaphor density.
4. **Preview Summary** — generated description of selected variables (no text samples).
5. **Lock Style Palette** — confirm and assign palette ID.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| wizard_session_id | string | `wizard_*` | yes | n/a | Must be unique | Session ID |
| user_inputs | object | structured | yes | n/a | Must include sliders | Input data |
| defaults_applied | boolean | true/false | yes | true | Must be set | Defaults used |
| palette_id | string | `style_*` | yes | n/a | Must resolve | Result palette |

## Validation Rules
- Preview must not contain example sentences from corpora.

## Common Failure Modes
- Users requesting author imitation language.

## Change Log
- 2026-01-28: Initial style wizard flow defined.
