# Copilot Instructions — NovelWriter

NovelWriter is **product-theory-first**, not app-shell-first.

If you are an AI assistant, your first responsibility is to preserve the canonical product model:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

The writer is downstream of research/specification.

---

## Required Reading Before Implementation Work

Read in this order before proposing or making code changes:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md`
3. `docs/product/PRODUCT_FOUNDATION.md`
4. `docs/product/SYSTEM_WORKFLOW.md`
5. `docs/project-instructions/Project Overview.md`
6. `docs/mvp/Development_Tracker_MVP.md`
7. `docs/mvp/Development_Tracker_Perfect.md`
8. `docs/project-instructions/Checklist and Status.md`

---

## Invariants to Preserve

- Never bypass spec validation/lock before drafting.
- Never weaken or hide QA gate behavior.
- Never reframe style as author imitation.
- Never collapse long-term vision, current reality, MVP, and Perfect into one state.
- Never optimize local UI/runtime convenience at the expense of product intent.

When in doubt: prefer documented product architecture over local implementation convenience.
