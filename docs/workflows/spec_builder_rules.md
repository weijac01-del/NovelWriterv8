---
title: "Spec Builder Rules"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Spec Builder Rules

## Purpose
Define mapping rules from Concept Packet + Style Palette + constraints into Novel Spec fields.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_spec_builder` | yes | wf_spec_builder | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Source inputs |
| outputs | array | paths | yes | [] | Must resolve | Spec drafts |
| qa_checklist | string | path | yes | /qa/spec_pipeline_qa_checklist.md | Must resolve | QA reference |

## Mapping Rules (Summary)
- `concept.logline` → `spec.plot_outline.logline`
- `concept.genre_primary` → `spec.genre_primary`
- `topic_signal.vcp_score` → `spec.market_positioning.vcp_score`
- `style_palette_id` → `spec.style_palette_id`
- User constraints override derived defaults with explicit provenance notes.

## Validation Rules
- All required Novel Spec fields must be populated.
- Conflicting inputs must be resolved with recorded rationale.

## Invariants
- Spec builder cannot lock the spec; it only produces a draft.

## Common Failure Modes
- Overwriting user constraints without rationale.

## Change Log
- 2026-01-28: Initial spec builder rules defined.
