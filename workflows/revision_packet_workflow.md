---
title: "Revision Packet Assembly Workflow"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision Packet Assembly Workflow

## Purpose
Define how revision passes produce Revision Packets with traceable issues, edits, and QA references.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_revision_packet` | yes | wf_revision_packet | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Draft inputs |
| outputs | array | paths | yes | [] | Must resolve | Revision Packets |
| qa_checklist | string | path | yes | /qa/revision_pass_qa_checklist.md | Must resolve | QA reference |

## Workflow Stages
1. **Collect Inputs** — gather target drafts, locked spec, and QA results.
2. **Issue Capture** — log revision issues with severity and proposed fixes.
3. **Apply Edits** — perform revision pass aligned to the selected scope.
4. **Assemble Packet** — populate Revision Packet fields and attach change log.
5. **QA Gate** — run `/qa/revision_pass_qa_checklist.md` and record results.

## Inputs
- Locked Novel Spec (`/schemas/novel_spec.md`)
- QA Results (`/schemas/qa_results.md`)
- Draft targets (`/06_EXPORTS/drafts/`)

## Outputs
- Revision Packets (`/schemas/revision_packet.md`)
- Change logs (`/templates/logging/change_log_template.md`)

## Validation Rules
- Revision Pass must match the QA checklist coverage.
- Change log references are required for high-severity issues.

## Invariants
- Revision Packets do not alter locked spec data.

## Common Failure Modes
- Missing change logs for resolved issues.
- QA checklist not completed before archival.

## Change Log
- 2026-01-28: Initial revision packet workflow defined.
