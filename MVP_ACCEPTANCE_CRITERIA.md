# MVP Acceptance Criteria (Pass/Fail)

> Use this checklist to decide whether the MVP Golden Path is actually working.

## How to Use
- **PASS** = all required behavior + artifact + minimum result met.
- **FAIL** = any required item missing or invalid.

---

## Stage 1 — User Can Begin Run
- **Required behavior:** user can start a new run with minimum required inputs.
- **Required artifact:** run record + input packet bundle.
- **Minimum acceptable result:** run has unique ID and inputs are persisted.
- **Failure:** run cannot be created, or inputs are not recoverable.

## Stage 2 — System Normalizes Input
- **Required behavior:** raw inputs converted to structured normalized form.
- **Required artifact:** normalized packet + normalization log.
- **Minimum acceptable result:** key fields (premise, genre, audience, tone intent) are structured.
- **Failure:** downstream stages rely on raw/untyped text only.

## Stage 3 — Concepts Are Produced
- **Required behavior:** system generates multiple concept candidates.
- **Required artifact:** concept packet set.
- **Minimum acceptable result:** each concept has at least logline/promise/risk information.
- **Failure:** only one opaque concept or no concept artifacts.

## Stage 4 — Concept Evaluation Exists
- **Required behavior:** concepts are evaluated with explicit scoring/rationale.
- **Required artifact:** concept evaluation report + greenlight selection record.
- **Minimum acceptable result:** selected concept is traceably justified.
- **Failure:** concept selected without evaluation evidence.

## Stage 5 — Spec Is Produced
- **Required behavior:** selected concept is expanded into Novel Spec.
- **Required artifact:** draft Novel Spec.
- **Minimum acceptable result:** spec includes story, character, style, planning-relevant constraints.
- **Failure:** spec is missing or too shallow to govern drafting.

## Stage 6 — Spec Validates and Locks
- **Required behavior:** spec checks run and lock is explicitly recorded.
- **Required artifact:** validation report + locked spec snapshot + lock record.
- **Minimum acceptable result:** drafting is blocked until lock succeeds.
- **Failure:** drafting proceeds without lock or without validation output.

## Stage 7 — Planning Exists
- **Required behavior:** locked spec translated to executable chapter/scene plan.
- **Required artifact:** beat/chapter/scene planning docs.
- **Minimum acceptable result:** plan is actionable for drafting loop.
- **Failure:** drafting starts from locked spec without planning artifacts.

## Stage 8 — Drafting Happens
- **Required behavior:** prose is generated from locked spec + plan.
- **Required artifact:** chapter draft packet(s) + trace logs.
- **Minimum acceptable result:** at least one chapter packet produced under locked constraints.
- **Failure:** no draft output, or output not tied to locked spec context.

## Stage 9 — Continuity Updates
- **Required behavior:** continuity ledger updated based on draft output.
- **Required artifact:** ledger update + conflict flags/resolutions.
- **Minimum acceptable result:** new chapter facts are reflected in ledger state.
- **Failure:** no continuity update artifact after drafting.

## Stage 10 — QA/Evaluation Happens
- **Required behavior:** objective QA checks run against draft/spec/continuity.
- **Required artifact:** QA report with pass/fail and severities.
- **Minimum acceptable result:** at least one explicit QA result tied to chapter/manuscript scope.
- **Failure:** no QA record or only subjective comments.

## Stage 11 — Revision Happens
- **Required behavior:** revision uses QA/continuity findings.
- **Required artifact:** revised manuscript version + revision change log.
- **Minimum acceptable result:** at least one documented change tied to issue remediation.
- **Failure:** “revised” output has no change evidence.

## Stage 12 — Export Exists
- **Required behavior:** final package assembled from revised output + audit artifacts.
- **Required artifact:** export package + manifest.
- **Minimum acceptable result:** package includes manuscript, locked spec snapshot, QA + revision records.
- **Failure:** export missing or lacks auditability.

## Stage 13 — User Can Understand What Happened
- **Required behavior:** stage transitions and key decisions are inspectable.
- **Required artifact:** run-level status trail and artifact index/manifest.
- **Minimum acceptable result:** reviewer can reconstruct run decisions from artifacts.
- **Failure:** output exists but process is opaque/untraceable.

---

## MVP Pass Rule (Global)

**MVP Golden Path = PASS only if every stage above passes.**

Any failure in lock discipline, QA evidence, continuity evidence, or export traceability is an overall FAIL.
