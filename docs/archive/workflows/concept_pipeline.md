---
title: "Concept Pipeline"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Concept Pipeline

## Purpose
Define how Topic Signals and Seed Packets become Concept Packets.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_concept` | yes | wf_concept | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Source inputs |
| outputs | array | paths | yes | [] | Must resolve | Concept packets |
| qa_checklist | string | path | yes | /qa/spec_pipeline_qa_checklist.md | Must resolve | QA reference |

## Workflow Steps
1. **Input Selection** — choose Topic Signal or Seed Packet.
2. **Concept Drafting** — populate Concept Packet fields.
3. **Risk Review** — apply originality and compliance checks.
4. **Approval** — mark Concept Packet as active.

## Validation Rules
- Concept Packet must include provenance and rights flags.
- If derived from Topic Signals, include `vcp_score` reference.

## Invariants
- No spec locking occurs in this pipeline.

## Common Failure Modes
- Missing topic signal references.

## Change Log
- 2026-01-28: Initial concept pipeline defined.
