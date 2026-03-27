---
title: "Export Packaging Workflow"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Export Packaging Workflow

## Purpose
Define how to assemble publish-ready packages with traceability and QA artifacts.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_export` | yes | wf_export | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Manuscript inputs |
| outputs | array | paths | yes | [] | Must resolve | Export packages |
| qa_suite | string | path | yes | /qa/revision_qa_suite.md | Must resolve | QA reference |

## Package Contents
- Manuscript files (DOCX, EPUB, PDF)
- Metadata (blurb, keywords, categories)
- Locked Novel Spec snapshot
- QA reports and revision logs
- Rights and provenance manifest

## Naming Conventions
- `title_slug_release_v<MAJOR>.<MINOR>.<PATCH>`

## Validation Rules
- All QA suites must pass before packaging.
- Package must include spec snapshot and change log.

## Invariants
- Exported packages are immutable after release.

## Common Failure Modes
- Missing spec snapshot or QA reports.

## Change Log
- 2026-01-28: Initial export packaging workflow defined.
