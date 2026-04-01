---
title: "Schemas Index"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Schemas Index

## Purpose
Provide a centralized index of canonical schemas and their roles in the AI Story Generator.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_schemas` | yes | index_schemas | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must be resolvable | Schema links |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/schemas/packet_seed.md` — Seed Packet schema for initial project inputs.
- `/schemas/packet_concept.md` — Concept Packet schema bridging ideation to spec.
- `/schemas/packet_research.md` — Research Packet schema for normalized sources.
- `/schemas/packet_feedback.md` — Feedback Packet schema for revision inputs.
- `/schemas/novel_spec.md` — Locked Novel Spec schema and variable taxonomy.
- `/schemas/continuity_ledger.md` — Continuity Ledger schema for story facts.
- `/schemas/style_palette.md` — Style Palette schema with originality-safe parameters.
- `/schemas/qa_results.md` — QA Results schema for all QA suites.
- `/schemas/topic_signal.md` — Trend Topic Signal schema for market intelligence.
- `/schemas/chapter_packet.md` — Chapter Packet schema for draft engine inputs.
- `/schemas/revision_packet.md` — Revision Packet schema for pass-based edits.

## Validation Rules
- Index must include all schema files with brief descriptions.
- Update index on any schema change or addition.

## Change Log
- 2026-01-28: Initial schema index created.
