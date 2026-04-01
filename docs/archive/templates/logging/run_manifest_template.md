---
id: RUN-YYYYMMDD-HHMMZ
type: log
status: draft
version: v1.0
created: YYYY-MM-DD
updated: YYYY-MM-DD
run_id: RUN-YYYYMMDD-HHMMZ
depends_on:
  - <LIST OF INPUT IDs>
tags: [run, manifest, governance]
provenance:
  source: generated
  rights: owned
summary: Run manifest capturing inputs, outputs, QA, and decisions for a single pipeline run.
---

# Run Manifest Template

## Purpose
Capture a complete, auditable record of a pipeline run, including inputs, outputs, QA results, and key decisions.

## Definitions
Definitions for run IDs, provenance, and versioning are defined in the repository's file management and schema guidance.

## Control Rules
- Record all corpus inputs with provenance and rights classification before generation.
- Record the spec lock certificate ID before drafting.
- Record QA summaries for each major artifact produced.

## Run Metadata
- Run ID:
- Run name/slug:
- Run owner:
- Run goal:
- Start time (UTC):
- End time (UTC):

## Inputs
### Static corpora (versioned)
- Corpus IDs and versions:

### Run-specific packets
- Seed packets:
- Research packets:
- Feedback packets:

### External sources (if any)
- Source list + provenance/rights:

## Outputs
- Concept packets produced:
- Selected concept packet:
- Locked Novel Spec ID + version:
- Draft artifacts:
- Export artifacts:

## QA Results
- QA summary IDs:
- Overall QA status:
- High-severity issues and remediation links:

## Decisions & Approvals
- Decision log IDs:
- Approver(s):
- Approval timestamps:

## Escalation Rules
- Any missing provenance/rights metadata or failed QA blocks downstream use until resolved.

## Repo Basis
- Run and metadata requirements from `Project Instructions/File Management System (AI-Optimized).md`.
- Stable ID conventions from `M0_SCHEMA_BLUEPRINT.md`.

## Assumptions
None.
