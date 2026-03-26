# Copilot Custom Instructions — NovelWriter Repository

## Required Context

This repository is **NovelWriter**, a variable-first, artifact-first novel generation pipeline. It is not a generic web application. The product architecture is defined in documentation, and the documentation is the source of truth.

## Before Any Code Changes

Before proposing or making code changes, you must understand the product architecture:

1. Read `README.md` for project overview and navigation.
2. Read `AI_AGENT_START_HERE.md` for mandatory AI agent rules.
3. Read `PRODUCT_FOUNDATION.md` for the original product thesis, system architecture, and non-negotiable principles.
4. Read `SYSTEM_WORKFLOW.md` for the canonical pipeline lifecycle (13 stages from market research to export).
5. Read `Development_Tracker_MVP.md` for the current MVP execution status.
6. Read `Development_Tracker_Perfect.md` for the north-star vision.

## Core Architectural Invariants

These must be preserved in all code changes:

- **The Novel Spec is the control surface.** It is a locked variable set that governs all downstream generation. Do not bypass spec locking.
- **Research and specification precede drafting.** The pipeline is: research → concept → spec → lock → draft → QA → revise. Do not change this order.
- **Style is parameterized, not imitated.** Style is defined by sliders (tone, diction, rhythm, POV distance) and constraints, never by author names.
- **QA gates are first-class.** Every pipeline transition has objective pass/fail checks. Do not remove or weaken QA gates.
- **Continuity is first-class.** The Continuity Ledger is a canonical fact store with propose → validate → commit semantics.
- **Traceability is required.** Every artifact must carry provenance, rights, version, and dependency metadata.
- **Immutable outputs.** Drafts, specs, and exports are write-once. Revisions create new versions.

## Vision vs. Reality

The repository documents both what exists now and what the system aspires to become. Do not:
- Claim unbuilt features are working.
- Delete vision documents because features aren't implemented yet.
- Conflate MVP goals with the full system design.

Both `Development_Tracker_MVP.md` (near-term bar) and `Development_Tracker_Perfect.md` (north-star destination) must be preserved.

## Key Reference Documents

| Document | Role |
|----------|------|
| `PRODUCT_FOUNDATION.md` | Canonical product thesis and architecture |
| `SYSTEM_WORKFLOW.md` | Pipeline lifecycle with all 13 stages |
| `Project Instructions/Project Overview.md` | Original complete product vision |
| `M0_SCHEMA_BLUEPRINT.md` | Data model specifications |
| `SAFETY_ORIGINALITY.md` | Originality and safety guardrails |
| `workflows/` directory | Stage-level workflow definitions |
| `governance/` directory | Governance policies |
| `qa/` directory | QA suites and test cases |
