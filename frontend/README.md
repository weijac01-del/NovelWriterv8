# NovelWriter Frontend

This frontend is the **user control surface** for the NovelWriter pipeline.

It is not the product definition layer by itself.

---

## What This Frontend Is For

The frontend exists to help users:
- view and manage pipeline artifacts,
- review/edit/approve Novel Spec variables,
- inspect continuity and QA outputs,
- operate drafting/revision workflows through a usable interface.

---

## What This Frontend Does Not Own

The frontend does **not** own:
- product architecture,
- pipeline stage definitions,
- governance policies,
- QA rules,
- schema truth.

Those are defined in root docs and workflow/governance/qa artifacts.

---

## Relationship to Backend / Runtime

- Backend/runtime enforce orchestration, data contracts, locking, and QA logic.
- Frontend presents and captures user decisions against those constraints.
- If frontend UX and canonical workflow conflict, canonical workflow wins.

---

## Where This Fits in Product Workflow

The frontend supports the pipeline:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

Most critical frontend responsibility: make spec review/edit/lock and QA visibility clear and hard to bypass.

---

## Required Context Before Frontend Changes

Read first:
1. `../README.md`
2. `../PRODUCT_FOUNDATION.md`
3. `../SYSTEM_WORKFLOW.md`
4. `../Development_Tracker_MVP.md`
