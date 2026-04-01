---
title: "Publish Package Manifest Template"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Publish Package Manifest Template

## Purpose
Provide a standardized manifest for export packages.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| package_id | string | `package_*` | yes | n/a | Must be unique | Package identifier |
| release_version | string | SemVer | yes | n/a | Must match export naming | Release version |
| spec_id | string | `spec_*` | yes | n/a | Must resolve | Spec reference |
| spec_revision | string | `r<NN>` | yes | n/a | Must match | Spec revision |
| manuscript_files | array | paths | yes | [] | Non-empty | Export files |
| metadata_files | array | paths | yes | [] | Non-empty | Metadata assets |
| qa_reports | array | paths | yes | [] | Non-empty | QA artifacts |
| rights_manifest | string | path | yes | n/a | Must resolve | Rights/provenance |
| created_at | datetime | ISO-8601 | yes | auto | Valid date | Package time |

## Validation Rules
- All referenced files must exist and be immutable.

## Common Failure Modes
- Missing QA reports.

## Change Log
- 2026-01-28: Initial publish package manifest template defined.
