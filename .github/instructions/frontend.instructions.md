# Instructions for Frontend Code

When working on files in `frontend/` or `src/novelwriter/web/`:

## Context
The frontend is a delivery surface for the NovelWriter pipeline. The product value is in the research → concept → spec → draft → revise pipeline, not in the UI itself.

## Rules
- Do not optimize the UI at the expense of pipeline architecture integrity.
- The spec review/edit/lock workflow is the most important UI feature — it is the user's primary control surface.
- Style selection must use parameterized sliders and constraints, never author names or imitation language.
- Any UI that displays pipeline status must reflect the real pipeline stages defined in `SYSTEM_WORKFLOW.md`.
- Artifact editing must enforce immutable-output rules: edits create new versions, not in-place modifications.
- QA results must be surfaced prominently — they are first-class system outputs, not hidden diagnostics.

## Required Reading
Before making frontend changes, read:
1. `PRODUCT_FOUNDATION.md` (product architecture)
2. `SYSTEM_WORKFLOW.md` (pipeline stages)
3. `Development_Tracker_MVP.md` (what MVP requires from the UI)
