---
title: "Style Capture Workflow"
version: "1.0.0"
source: "M3 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Style Capture Workflow

## Purpose
Define how to infer style variables from a corpus while enforcing originality-safe controls.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_style_capture` | yes | wf_style_capture | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Corpus sources |
| outputs | array | paths | yes | [] | Must resolve | Style palettes |
| qa_suite | string | path | yes | /qa/style_qa_suite.md | Must resolve | QA reference |

## Workflow Stages
1. **Corpus Intake** — validate rights and provenance.
2. **Feature Extraction** — compute sentence length bands, dialogue ratios, POV patterns.
3. **Parameter Mapping** — translate features into style palette variables.
4. **Originality Review** — check for imitation risk and remove unsafe cues.
5. **Approval** — mark `risk_review=approved` to enable drafting use.

## Validation Rules
- Only `usage:generative_allowed` sources can be used for palettes.
- Any palette with `risk_review!=approved` is blocked from draft use.

## Invariants
- No direct phrasing or sentence reuse from sources.

## Common Failure Modes
- Using corpora with unknown rights.
- Parameter mapping includes author-identifying cues.

## Change Log
- 2026-01-28: Initial style capture workflow defined.
