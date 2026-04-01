# MVP Acceptance Criteria (Pass/Fail)

> Use this checklist to decide whether the MVP Golden Path is actually working.

## How to Use
- **PASS** = all required behavior + document + minimum result met.
- **FAIL** = any required item missing or invalid.

---

## Stage 1 — User Can Begin Project
- **Required behavior:** user can start a new Project with minimum required inputs.
- **Required document:** Project record + input packet bundle.
- **Minimum acceptable result:** Project has unique ID and inputs are persisted.
- **Failure:** Project cannot be created, or inputs are not recoverable.

## Stage 2 — System Normalizes Input
- **Required behavior:** raw inputs converted to structured normalized form.
- **Required document:** normalized packet + normalization log.
- **Minimum acceptable result:** key fields (premise, genre, audience, tone intent) are structured.
- **Failure:** downstream stages rely on raw/untyped text only.

## Stage 3 — Concepts Are Produced
- **Required behavior:** system generates multiple concept candidates.
- **Required document:** concept packet set.
- **Minimum acceptable result:** each concept has at least logline/promise/risk information.
- **Failure:** only one opaque concept or no concept documents.

## Stage 4 — Concept Evaluation Exists
- **Required behavior:** concepts are evaluated with explicit scoring/rationale.
- **Required document:** concept evaluation report + greenlight selection record.
- **Minimum acceptable result:** selected concept is traceably justified.
- **Failure:** concept selected without evaluation evidence.

## Stage 5 — Novel Blueprint Is Produced
- **Required behavior:** selected concept is expanded into a Novel Blueprint.
- **Required document:** draft Novel Blueprint.
- **Minimum acceptable result:** Blueprint includes story, character, style, planning-relevant constraints.
- **Failure:** Blueprint is missing or too shallow to govern drafting.

## Stage 6 — Blueprint Readiness Check and Governing Lock
- **Required behavior:** Blueprint readiness checks run and governing lock is explicitly recorded.
- **Required document:** readiness report + locked Blueprint snapshot + lock record.
- **Minimum acceptable result:** drafting is blocked until governing lock succeeds.
- **Failure:** drafting proceeds without lock or without readiness check output.

## Stage 7 — Planning Exists
- **Required behavior:** locked Blueprint translated to executable chapter/scene plan.
- **Required document:** beat/chapter/scene planning docs.
- **Minimum acceptable result:** plan is actionable for drafting loop.
- **Failure:** drafting starts from locked spec without planning documents.

## Stage 8 — Drafting Happens
- **Required behavior:** prose is generated from locked Blueprint + plan.
- **Required document:** chapter draft packet(s) + trace logs.
- **Minimum acceptable result:** at least one chapter packet produced under locked constraints.
- **Failure:** no draft output, or output not tied to locked Blueprint context.

## Stage 9 — Continuity Updates
- **Required behavior:** continuity ledger updated based on draft output.
- **Required document:** ledger update + conflict flags/resolutions.
- **Minimum acceptable result:** new chapter facts are reflected in ledger state.
- **Failure:** no continuity update document after drafting.

## Stage 10 — Editorial Review Happens
- **Required behavior:** objective Editorial Review checks run against draft/Blueprint/continuity.
- **Required document:** Editorial Review report with pass/fail and severities.
- **Minimum acceptable result:** at least one explicit Editorial Review result tied to chapter/manuscript scope.
- **Failure:** no Editorial Review record or only subjective comments.

## Stage 11 — Revision Happens
- **Required behavior:** revision uses Editorial Review/continuity findings.
- **Required document:** revised manuscript version + revision change log.
- **Minimum acceptable result:** at least one documented change tied to issue remediation.
- **Failure:** “revised” output has no change evidence.

## Stage 12 — Export Exists
- **Required behavior:** final package assembled from revised output + audit documents.
- **Required document:** export package + manifest.
- **Minimum acceptable result:** package includes manuscript, locked Blueprint snapshot, Editorial Review + revision records.
- **Failure:** export missing or lacks auditability.

## Stage 13 — User Can Understand What Happened
- **Required behavior:** stage transitions and key decisions are inspectable.
- **Required document:** Project-level status trail and document index/manifest.
- **Minimum acceptable result:** reviewer can reconstruct Project decisions from documents.
- **Failure:** output exists but process is opaque/untraceable.

---

## MVP Pass Rule (Global)

**MVP Golden Path = PASS only if every stage above passes.**

Any failure in lock discipline, Editorial Review evidence, continuity evidence, or export traceability is an overall FAIL.
