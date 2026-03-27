---
title: "Master Index"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Master Index

## Purpose
Stitch together all system indexes for end-to-end navigation.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_master` | yes | index_master | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must resolve | Index links |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Indexes
- `/indexes/SCHEMAS_INDEX.md`
- `/indexes/VAULT_INDEX.md`
- `/indexes/TRENDS_INDEX.md`
- `/indexes/STYLE_SYSTEM_INDEX.md`
- `/indexes/SPEC_SYSTEM_INDEX.md`
- `/indexes/DRAFT_ENGINE_INDEX.md`
- `/indexes/START_HERE.md`

## Change Log
- 2026-01-28: Initial master index created.
