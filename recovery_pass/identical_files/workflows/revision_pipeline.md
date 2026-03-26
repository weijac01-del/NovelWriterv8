---
title: "Revision Pipeline"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision Pipeline

## Purpose
Define pass-based revisions from developmental to line editing with QA gates.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_revision` | yes | wf_revision | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Draft inputs |
| outputs | array | paths | yes | [] | Must resolve | Revised outputs |
| qa_suite | string | path | yes | /qa/revision_qa_suite.md | Must resolve | QA reference |

## Revision Passes
1. **Developmental Pass** — structure, arcs, pacing.
2. **Continuity Pass** — continuity ledger alignment.
3. **Line Pass** — prose clarity and style compliance.

## Revision Issue-Tracker Format
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| issue_id | string | `rev_issue_*` | yes | n/a | Must be unique | Issue identifier |
| target_ref | string | path/URI | yes | n/a | Must resolve | Artifact reference |
| severity | string | low/medium/high | yes | medium | Allowed set | Impact level |
| description | string | free text | yes | n/a | <= 400 chars | Issue summary |
| proposed_fix | string | free text | no | null | <= 400 chars | Suggested fix |
| status | string | open/in_progress/resolved | yes | open | Allowed set | Workflow state |
| created_at | datetime | ISO-8601 | yes | auto | Valid date | Created time |

## Entry/Exit Criteria
- Entry requires QA results and locked spec.
- Exit requires passing `/qa/revision_qa_suite.md`.

## Validation Rules
- Changes that alter spec variables require change-control approval.

## Invariants
- Locked spec remains authoritative for all revision passes.

## Common Failure Modes
- Revisions introduce continuity conflicts.

## Change Log
- 2026-01-28: Initial revision pipeline defined.
