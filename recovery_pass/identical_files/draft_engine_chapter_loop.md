---
title: "Draft Engine Chapter Loop"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Draft Engine Chapter Loop

## Purpose
Define the chapter generation loop that adheres to the locked Novel Spec and updates continuity.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_draft_loop` | yes | wf_draft_loop | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Chapter inputs |
| outputs | array | paths | yes | [] | Must resolve | Chapter outputs |
| qa_suite | string | path | yes | /qa/draft_engine_qa_suite.md | Must resolve | QA reference |

## Loop Steps
1. Load locked Novel Spec and approved Style Palette.
2. Create Chapter Packet for the next chapter.
3. Generate draft chapter content.
4. Run QA Gatekeeper checks.
5. Update Continuity Ledger.
6. Log traceability and store outputs.

## Validation Rules
- Drafting blocked unless `lock_status=locked`.
- QA failures trigger bounded regeneration only.

## Invariants
- Spec fields are immutable during drafting.

## Common Failure Modes
- Regeneration attempts changing locked variables.

## Change Log
- 2026-01-28: Initial chapter loop defined.
