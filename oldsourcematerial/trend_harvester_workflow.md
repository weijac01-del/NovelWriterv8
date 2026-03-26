---
title: "Trend Harvester Workflow"
version: "1.0.0"
source: "M2 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Trend Harvester Workflow

## Purpose
Define how topic signals are collected, scored, and converted into Concept Packets.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_trend` | yes | wf_trend | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Source inputs |
| outputs | array | paths | yes | [] | Must resolve | Output artifacts |
| qa_checklist | string | path | yes | /qa/trend_harvester_qa_checklist.md | Must resolve | QA reference |

## Workflow Stages
1. **Source Collection** — ingest approved sources only.
2. **Signal Extraction** — identify candidate topics and normalize metadata.
3. **Scoring** — apply VCP rubric with evidence links.
4. **Risk Review** — run compliance and originality checks.
5. **Shortlist** — output ranked topic signals for concept pipeline.

## Topic → Concept Shortlist Rules
- Select top-ranked signals by VCP with `confidence>=medium`.
- Enforce diversity across primary genres.
- Require risk flags to be resolved or explicitly accepted.

## Inputs
- Approved source corpus entries.
- Research Packets with `usage:analysis_only` or better.

## Outputs
- Topic Signals (`/schemas/topic_signal.md`)
- QA Results (`/schemas/qa_results.md`)
- Concept shortlist entries for `/workflows/concept_pipeline.md`

## Validation Rules
- Only US fiction topics are allowed.
- Risk flags must be resolved before shortlist approval.

## Invariants
- No external web browsing unless explicitly authorized.

## Common Failure Modes
- Using prohibited sources.
- Missing risk review prior to scoring.

## Change Log
- 2026-01-28: Initial trend harvester workflow defined.
