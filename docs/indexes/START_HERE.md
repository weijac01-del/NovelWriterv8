---
title: "START HERE"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# START HERE

## Purpose
Provide a top-level entry point to the AI Story Generator documentation and indexes.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_start_here` | yes | index_start_here | Must be constant | Index ID |
| read_order | array | paths | yes | [] | Non-empty | Ordered index list |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Read Order
1. `/indexes/MASTER_INDEX.md`
2. `/indexes/SCHEMAS_INDEX.md`
3. `/indexes/VAULT_INDEX.md`
4. `/indexes/TRENDS_INDEX.md`
5. `/indexes/STYLE_SYSTEM_INDEX.md`
6. `/indexes/SPEC_SYSTEM_INDEX.md`
7. `/indexes/DRAFT_ENGINE_INDEX.md`

## Change Log
- 2026-01-28: Initial START HERE index created.
