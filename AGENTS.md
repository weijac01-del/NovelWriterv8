# AGENTS.md — Mandatory Startup Protocol

> Required for any AI agent operating in this repository.

NovelWriter is **product-theory-first**. Do not treat this repo as app-shell-first.

The core architecture is:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

The AI writer is downstream of research/specification. Preserve that ordering.

---

## Required Reading Order (Strict)

Complete in order before inspecting or changing runtime/app code:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md`
3. `docs/product/PRODUCT_FOUNDATION.md`
4. `docs/product/SYSTEM_WORKFLOW.md`
5. `docs/project-instructions/Project Overview.md`
6. `docs/mvp/Development_Tracker_MVP.md`
7. `docs/mvp/Development_Tracker_Perfect.md`
8. `docs/project-instructions/Checklist and Status.md`

---

## Non-Negotiable Agent Rules

- Do not bypass spec lock requirements.
- Do not weaken QA/continuity/revision stages.
- Do not collapse **vision vs current reality vs MVP vs Perfect**.
- Do not optimize local UI/runtime concerns while degrading product intent.
- Do not claim unbuilt features are implemented.

If docs and local convenience conflict, follow docs.

---

## Why This Exists

Historically, contributors over-focused on app/runtime surfaces and underweighted the foundational product model. This protocol prevents that regression.
