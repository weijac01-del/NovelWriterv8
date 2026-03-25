---
title: "Normalization Rules"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Normalization Rules

## Purpose
Provide consistent normalization guidelines for ingestion across formats.

## Normalization Steps
- Convert to UTF-8 text.
- Preserve headings and section breaks.
- Strip watermarks and non-content boilerplate.
- Standardize whitespace and line breaks.

## Supported Formats
- PDF → text + metadata
- DOCX → text + metadata
- MD/TXT → text
- HTML → text (content only) + metadata

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| source_type | string | pdf/docx/md/txt/html | yes | n/a | Must match input | Format label |
| normalized_text | string | free text | yes | n/a | Non-empty | Normalized content |
| section_map | array | structured | no | [] | Must include headings | Section indices |
| normalization_notes | string | free text | no | null | <= 300 chars | Warnings/notes |

## Validation Rules
- Normalized text must preserve section ordering.
- Any removed content must be logged in `normalization_notes`.

## Invariants
- Original files remain unchanged; normalization creates derived artifacts.

## Common Failure Modes
- Missing section breaks for PDF inputs.
- Encoding issues leading to lost characters.

## Change Log
- 2026-01-28: Initial normalization rules defined.
