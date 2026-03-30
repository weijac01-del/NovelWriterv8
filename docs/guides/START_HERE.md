---
id: DOC-START-HERE
type: policy
status: active
version: v1.2
created: 2025-01-28
updated: 2026-03-30
depends_on:
  - DOC-ARCH-CANON
  - DOC-MVP-TRACKER
  - DOC-MVP-GOLDEN-PATH
tags: [entrypoint, onboarding, router]
provenance:
  source: curated
  rights: owned
summary: Router page for human contributors; architecture canon remains controlling authority and MVP tracker remains operational truth hub.
---

# START HERE (Repository Router)

This page is a **routing/orientation surface**, not a competing status authority.

## Authority split (non-negotiable)

1. **Architecture canon controls model meaning and terminology:** `docs/architecture/*`.
2. **Operational implementation truth hub:** `docs/mvp/Development_Tracker_MVP.md`.
3. **MVP path + pass/fail + limitations:** `docs/mvp/MVP_GOLDEN_PATH.md`, `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`, `docs/mvp/MVP_KNOWN_LIMITATIONS.md`.
4. **Dated audits are evidence, not evergreen truth:** `docs/audits/*`.

If any lower-level doc conflicts with architecture canon, canon wins.

## Read order (human contributor)

1. `README.md` — top-level product orientation + routing.
2. `docs/architecture/README.md` — controlling architecture canon.
3. `docs/guides/AI_AGENT_START_HERE.md` (if using AI agents).
4. `docs/mvp/Development_Tracker_MVP.md` — current implementation status.
5. `docs/mvp/MVP_GOLDEN_PATH.md` + `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`.
6. `docs/guides/canonical_quickstart.md` — install/run/test commands.

## Role of nearby START_HERE/index docs

- `docs/project-instructions/START HERE README.md` = legacy bridge, now a thin routing page.
- `docs/indexes/START_HERE.md` = index entry alias.

## Where to go for specific questions

- **Accepted product model / governance / terminology:** `docs/architecture/`.
- **What is implemented right now:** `docs/mvp/Development_Tracker_MVP.md`.
- **What MVP requires to pass:** `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`.
- **Known current MVP caveats:** `docs/mvp/MVP_KNOWN_LIMITATIONS.md`.
- **Historical verification evidence:** `docs/audits/repo_truth_audit.md` and dated audits.
