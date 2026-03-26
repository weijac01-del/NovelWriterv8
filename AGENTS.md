# AGENTS.md — Mandatory Startup Protocol

> **This file defines the required first steps for any AI agent operating on this repository.**
> Compliance is not optional. Do not skip steps.

---

## Before You Do Anything Else

You are working on **NovelWriter**, a variable-first novel generation pipeline. This is not a generic web application. The product architecture is defined in documentation, not inferred from app code. You must read the foundational documents before inspecting code or proposing changes.

---

## Required Reading Order

Complete these steps in order. Do not skip any step.

### Step 1: Read `README.md`
Understand what the project is, what it is not, and how the repository is organized.

### Step 2: Read `AI_AGENT_START_HERE.md`
Understand the mandatory rules for AI agents working on this codebase.

### Step 3: Read `PRODUCT_FOUNDATION.md`
Understand the original product thesis, the system architecture in product terms, and the non-negotiable principles.

### Step 4: Read `SYSTEM_WORKFLOW.md`
Understand the canonical pipeline lifecycle: every stage from market research through export, with inputs, outputs, and rules.

### Step 5: Read `Project Instructions/Project Overview.md`
Understand the complete original product vision: phases, modules, corpora model, milestones.

### Step 6: Read `Development_Tracker_MVP.md`
Understand the near-term execution bar — what the MVP must deliver.

### Step 7: Read `Development_Tracker_Perfect.md`
Understand the north-star destination — what the fully realized system looks like.

### Step 8: Only Then Inspect Code and Propose Changes
Now you may look at the source code, the frontend, the CLI, and the runtime. But your proposals must be consistent with the product foundation and workflow documents you just read.

---

## Why This Order Matters

This repository has a rich documentation layer that defines product intent, pipeline architecture, and governance rules. The app code implements a subset of that vision. If you start from the code, you will:

- Miss the pipeline architecture (research → concept → spec → draft → revise).
- Miss the spec-locking requirement.
- Miss the QA gating model.
- Miss the originality-safe style constraints.
- Propose changes that optimize the wrong things.

The documents are the source of truth. The code is an implementation in progress.

---

## Quick Reference

| Document | Purpose |
|----------|---------|
| `README.md` | Repository entrypoint and navigation |
| `AI_AGENT_START_HERE.md` | AI agent rules and mandatory reading |
| `PRODUCT_FOUNDATION.md` | Product thesis and architecture |
| `SYSTEM_WORKFLOW.md` | Pipeline lifecycle (13 stages) |
| `Project Instructions/Project Overview.md` | Original complete vision |
| `Development_Tracker_MVP.md` | MVP execution tracker |
| `Development_Tracker_Perfect.md` | Perfect-state tracker |
| `Project Instructions/Checklist and Status.md` | Current workstream status |
| `SAFETY_ORIGINALITY.md` | Originality and safety guardrails |
| `M0_SCHEMA_BLUEPRINT.md` | Canonical data model specifications |

---

## Enforcement

This startup protocol is reinforced by:
- `.github/copilot-instructions.md` — repository-wide Copilot instructions.
- `.github/instructions/*.instructions.md` — path-specific instructions for key areas.
- `CONTRIBUTING.md` — contribution guidelines referencing this reading order.

If you are an AI agent and you are reading this, you are already in the right place. Complete the reading order above before proceeding.
