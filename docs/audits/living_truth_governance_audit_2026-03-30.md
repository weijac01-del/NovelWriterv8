# Historical Living Truth / Status Documentation Audit (2026-03-30)

> **Status:** historical snapshot / evidence only.
> This file preserves a point-in-time audit view and may intentionally contain statements that were correct when written but are no longer current truth.
> For active truth, use `README.md`, `docs/architecture/README.md`, and `docs/mvp/Development_Tracker_MVP.md`.


## Scope and method
- Seed files + expanded filename/content pattern scan via `rg` and repo-wide reference extraction via Python.
- Candidate set intentionally over-inclusive for truth-governance risk.

## Master inventory

| File Path | Title | Category | Why ongoing updates | Authority | Drift risk | Overlap | Inbound refs | Outbound refs | Hardcoded path risk | Breakage risk | Required follow-on updates | Recommended action | Safe action |
|---|---|---|---|---|---|---|---:|---:|---|---|---|---|---|
| `README.md` | NovelWriter | 1,5 | Primary navigation and claims of current reality | Primary | High | docs/guides/START_HERE.md; docs/project-instructions/START HERE README.md | 54 | 15 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as top router; avoid implementation minutiae duplication | Rename only with global reference rewrite |
| `AGENTS.md` | AGENTS.md — Agent Operating Protocol | 5 | Agent startup/required reading order and behavioral dependencies | Primary | High | AI_AGENT_START_HERE.md; copilot-instructions | 3 | 16 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep path stable | Do not delete |
| `.github/copilot-instructions.md` | Copilot Instructions — NovelWriter | 5 | AI coding agent policy mirror used by Copilot workflow | Primary | High | AGENTS.md | 3 | 16 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep; align with AGENTS | Rename with workflow/config updates |
| `docs/guides/AI_AGENT_START_HERE.md` | AI Agent — Start Here | 5 | Operational onboarding for AI; routes into canonical docs | Primary | High | AGENTS.md | 13 | 2 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep and keep short | Rename with updates |
| `docs/guides/canonical_quickstart.md` | NovelWriter — Developer Quickstart | 5 | Install/run truth can drift with commands/dependencies | Secondary | Medium | README quickstart sections | 4 | 2 | Medium | Medium | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep, reduce duplicated status claims | Safe rename with link updates |
| `docs/guides/START_HERE.md` | START HERE (Repository Entry) | 1,5 | Repo-entry current reality summary and next steps | Secondary | High | README; project-instructions START HERE | 18 | 13 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Consolidate into one START_HERE surface | Rename risky due many refs |
| `docs/project-instructions/START HERE README.md` | START HERE — NovelWriter Project Orientation | 5 | Legacy-to-current bridge and reading order | Secondary | High | docs/guides/START_HERE.md | 3 | 10 | Medium | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Can merge into guides START_HERE after ref sweep | Unsafe delete before rerouting |
| `docs/project-instructions/Project Overview.md` | Project Overview: Variable-First Novel Generation System (Tech-Agnostic) | 5,7 | Large overview restating implementation and workflow logic | Ambiguous | High | README; PRODUCT_FOUNDATION | 203 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Trim to concept/vision and defer current-state to MVP docs | Very risky due huge inbound |
| `docs/project-instructions/Checklist and Status.md` | Checklist / Status — Current Reality | 1,3 | Explicit current reality checklist with audit date | Primary | High | Development_Tracker_MVP; repo_truth_audit | 7 | 10 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as concise status index | Rename with many updates |
| `docs/product/PRODUCT_FOUNDATION.md` | Product Foundation — NovelWriter | 7 | Canonical product theory + migration framing | Primary Canon | Medium | SYSTEM_WORKFLOW; README | 19 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep stable; avoid implementation percentages | High behavioral risk |
| `docs/product/SYSTEM_WORKFLOW.md` | System Workflow — Governed Lifecycle | 7 | Canonical lifecycle and MVP alignment pointers | Primary Canon | Medium | MVP_GOLDEN_PATH | 23 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep; ensure mode language current | High behavioral risk |
| `docs/mvp/MVP_GOLDEN_PATH.md` | MVP Golden Path — Canonical Product Path (Official) | 1,3 | Official current MVP sequence; evaluation anchor | Primary | High | MVP_ACCEPTANCE_CRITERIA; DEMO_SCRIPT; EXAMPLE_MVP_RUN | 13 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Must remain current with UI/API stage order | Do not rename casually |
| `docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md` | MVP Input/Output Contract | 1,2 | Defines required artifacts in/out for MVP truth | Primary | High | MVP_ACCEPTANCE_CRITERIA | 5 | 0 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep synchronized with stage outputs | Rename with reference updates |
| `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md` | MVP Acceptance Criteria (Pass/Fail) | 1,2 | Pass/fail gate; explicit success/failure | Primary | High | MVP_GOLDEN_PATH | 13 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as single pass/fail authority | High risk if moved |
| `docs/mvp/MVP_KNOWN_LIMITATIONS.md` | MVP Known Limitations (Honest State) | 2 | Overclaim guardrail; likely to stale as gaps close | Primary | High | MVP_AUDIT / trackers | 7 | 0 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Update each release; avoid duplicate gap lists | Safe keep; consolidate with tracker maybe |
| `docs/mvp/Development_Tracker_MVP.md` | Development Tracker — MVP | 3,1 | Current implementation tracker with caveats/remaining work | Primary | High | Checklist and Status; mvp_gap_analysis | 14 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as active tracker; timestamp changes | High risk if moved |
| `docs/mvp/Development_Tracker_Perfect.md` | Development Tracker — Perfect (North Star) | 3 | North-star tracker to separate vision from MVP | Secondary | Medium | PRODUCT_FOUNDATION | 6 | 0 | Medium | Medium | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep but clearly non-current | Safe rename with refs |
| `docs/mvp/MVP_DEMO_SCRIPT.md` | MVP Demo Script (Official) | 6 | Demo steps become stale when UI flow changes | Secondary | High | EXAMPLE_MVP_RUN | 4 | 0 | Medium | Medium | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep but tie to version/date | Safe with updates |
| `docs/mvp/EXAMPLE_MVP_RUN.md` | Example MVP Workflow (Golden Example) | 6 | Concrete run example can drift from actual outputs | Secondary | High | MVP_DEMO_SCRIPT | 7 | 0 | Medium | Medium | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as versioned sample | Safe with updates |
| `docs/audits/repo_truth_audit.md` | NovelWriter — Repository Truth Audit | 4,1 | Inspection-based truth classification baseline | Primary Audit | High | Checklist and Status; START HERE docs | 4 | 0 | Medium | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep, periodic refresh | High risk as cited authority |
| `docs/qa/MVP_AUDIT_2026-03-28.md` | NovelWriter — MVP Go / No-Go Audit | 4 | Point-in-time go/no-go audit with dated findings | Secondary Audit | High | repo_truth_audit; trackers | 0 | 1 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Archive as dated snapshot; do not present as evergreen | Low path risk currently |
| `docs/architecture/frontend_workstation_audit.md` | Frontend Writing Studio Audit | 4 | UI audit with recommendations; can stale quickly | Secondary Audit | High | frontend/README | 2 | 0 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Archive/date-stamp and link from tracker only | Low-to-medium path risk |
| `docs/mvp/mvp_gap_analysis.md` | NovelWriter v2 — MVP Gap Analysis | 3,2 | Gap backlog and priorities for MVP closure | Secondary | High | updated_mvp_execution_plan | 3 | 0 | Medium | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Archive if superseded by tracker | Medium risk |
| `docs/mvp/updated_mvp_execution_plan.md` | NovelWriter v2 — Updated MVP Execution Plan | 3 | Execution plan with metrics/state claims | Secondary | High | final_mvp_completion_report | 2 | 0 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Merge into tracker or archive | Low-medium risk |
| `docs/mvp/final_mvp_completion_report.md` | Final MVP Completion Report | 4,3 | Point-in-time completion claim; quickly stale | Secondary | High | none | 0 | 1 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Mark as historical snapshot | Low path risk |
| `CONTRIBUTING.md` | Contributing | 5 | Required reading list includes truth docs | Secondary | Medium | README; AI_AGENT_START_HERE | 3 | 5 | Medium | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep reading-order links valid | Medium risk |
| `frontend/README.md` | NovelWriter Frontend | 5 | Frontend capabilities/limitations and routes can drift | Secondary | Medium | frontend/ARCHITECTURE | 55 | 5 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Review when UI/routes change | Medium-high inbound |
| `docs/audits/post_merge_workstation_audit.md` | Post-merge audit: workstation/editor/progress stack | 4 | Dated post-merge verification log | Snapshot | Medium | none | 0 | 0 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as archive; avoid authoritative use | Low risk |
| `docs/audits/targeted_recovery_log.md` | Targeted Recovery Log | 4 | Recovery decisions and superseded artifact notes | Snapshot | Low | none | 1 | 1 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep archival | Low risk |
| `docs/product/NovelWriter_The_Goal_Revised.md` | NovelWriter — The Goal (Revised) | 7 | Aspirational direction; should not be treated as current-state | Low-maintenance | Low | Development_Tracker_Perfect | 0 | 0 | Low | Low | Update all inbound link/prose mentions + reading-order lists + startup docs | Keep as vision only | Low risk |
| `docs/indexes/START_HERE.md` | START HERE | 5 | Index entrypoint heavily referenced | Secondary | Medium | docs/guides/START_HERE.md | 19 | 0 | High | High | Update all inbound link/prose mentions + reading-order lists + startup docs | Either keep as alias or redirect stub | High path risk due many inbound |

## Priority shortlist

- `docs/mvp/MVP_GOLDEN_PATH.md` (inbound=13, outbound=0)
- `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md` (inbound=13, outbound=0)
- `docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md` (inbound=5, outbound=0)
- `docs/mvp/Development_Tracker_MVP.md` (inbound=14, outbound=0)
- `docs/project-instructions/Checklist and Status.md` (inbound=7, outbound=10)
- `docs/audits/repo_truth_audit.md` (inbound=4, outbound=0)
- `README.md` (inbound=54, outbound=15)
- `docs/guides/AI_AGENT_START_HERE.md` (inbound=13, outbound=2)
- `AGENTS.md` (inbound=3, outbound=16)
- `.github/copilot-instructions.md` (inbound=3, outbound=16)
- `docs/product/PRODUCT_FOUNDATION.md` (inbound=19, outbound=0)
- `docs/product/SYSTEM_WORKFLOW.md` (inbound=23, outbound=0)
- `docs/project-instructions/Project Overview.md` (inbound=203, outbound=0)

## Overlap map

- **Current implementation truth:** `docs/project-instructions/Checklist and Status.md`, `docs/mvp/Development_Tracker_MVP.md`, `docs/audits/repo_truth_audit.md`, `README.md`, `docs/guides/START_HERE.md`.
  - Suggested primary: `Development_Tracker_MVP.md` + `MVP_GOLDEN_PATH.md`; others should summarize and defer.
- **MVP pass/fail and operational gates:** `MVP_GOLDEN_PATH.md`, `MVP_INPUT_OUTPUT_CONTRACT.md`, `MVP_ACCEPTANCE_CRITERIA.md`, `MVP_KNOWN_LIMITATIONS.md`.
  - Suggested primary: `MVP_GOLDEN_PATH.md` + `MVP_ACCEPTANCE_CRITERIA.md`.
- **Roadmap/what remains:** `mvp_gap_analysis.md`, `updated_mvp_execution_plan.md`, `Development_Tracker_MVP.md`, `Development_Tracker_Perfect.md`, `final_mvp_completion_report.md`.
  - Suggested primary: `Development_Tracker_MVP.md` (current) and `Development_Tracker_Perfect.md` (vision); treat others as dated snapshots.
- **Onboarding/startup routing:** `README.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `AI_AGENT_START_HERE.md`, `docs/guides/START_HERE.md`, `docs/project-instructions/START HERE README.md`, `docs/indexes/START_HERE.md`, `CONTRIBUTING.md`.
  - Suggested primary: `README.md` (human) + `AGENTS.md`/`AI_AGENT_START_HERE.md` (agent), with other start-here docs redirecting.
- **Audit snapshots:** `repo_truth_audit.md`, `MVP_AUDIT_2026-03-28.md`, `frontend_workstation_audit.md`, `post_merge_workstation_audit.md`.
  - Suggested primary recurring audit: `repo_truth_audit.md`; others remain date-stamped evidence only.
- **Demo/examples:** `MVP_DEMO_SCRIPT.md`, `EXAMPLE_MVP_RUN.md`.
  - Suggested primary: `MVP_DEMO_SCRIPT.md` with explicit version/date.

## Full reference map (inbound/outbound)

### `README.md`
- **Inbound references (54):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/PULL_REQUEST_TEMPLATE.md`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `.github/instructions/frontend.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/architecture/README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/definitions/definition-files/README.md`
  - `docs/editorial/ASSET_INVENTORY.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/File Management System (AI-Optimized).md`
  - `docs/project-instructions/START HERE README.md`
  - `docs/source-mapping/00_MASTER_SOURCE_MAPPING_MATRIX.md`
  - `docs/source-mapping/01_PACK_BY_PACK_ADOPTION_SUMMARY.md`
  - `docs/source-mapping/02_PROMOTION_QUEUE.md`
  - `docs/source-mapping/03_DEAD_DUPLICATE_ARCHIVE_LIST.md`
  - `docs/templates/00_INDEX.md`
  - `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json`
  - `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md`
  - `pipeline/00_ADMIN/INDEX.md`
  - `pipeline/00_ADMIN/MANIFEST.json`
  - `pipeline/01_CORPUS_STATIC/INDEX.md`
  - `pipeline/01_CORPUS_STATIC/MANIFEST.json`
  - `pipeline/02_CORPUS_RUNS/INDEX.md`
  - `pipeline/02_CORPUS_RUNS/MANIFEST.json`
  - `pipeline/03_PIPELINE/INDEX.md`
  - `pipeline/03_PIPELINE/MANIFEST.json`
  - `pipeline/04_SPECS/INDEX.md`
  - `pipeline/04_SPECS/MANIFEST.json`
  - `pipeline/05_DRAFTS/INDEX.md`
  - `pipeline/05_DRAFTS/MANIFEST.json`
  - `pipeline/06_EXPORTS/INDEX.md`
  - `pipeline/06_EXPORTS/MANIFEST.json`
  - `pipeline/07_PROMPTS/INDEX.md`
  - `pipeline/07_PROMPTS/MANIFEST.json`
  - `pipeline/08_AUTOMATIONS/INDEX.md`
  - `pipeline/08_AUTOMATIONS/MANIFEST.json`
  - `pipeline/09_TESTS/INDEX.md`
  - `pipeline/09_TESTS/MANIFEST.json`
  - `pipeline/99_ARCHIVE/INDEX.md`
  - `pipeline/99_ARCHIVE/MANIFEST.json`
  - `src/novelwriter.egg-info/SOURCES.txt`
  - `workstreams/platform_reliability_governance/api_router.py`
  - `workstreams/platform_reliability_governance/cli.py`
  - `workstreams/platform_reliability_governance/production_manifest.json`
  - `workstreams/platform_reliability_governance/setup_validator.py`
  - `workstreams/platform_reliability_governance/tests/test_setup_validator.py`
- **Outbound references (15):**
  - `AGENTS.md`
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/architecture/README.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/mvp/EXAMPLE_MVP_RUN.md`
  - `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
  - `docs/mvp/MVP_DEMO_SCRIPT.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md`
  - `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
  - `docs/product/PRODUCT_FOUNDATION.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
### `AGENTS.md`
- **Inbound references (3):**
  - `README.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
- **Outbound references (16):**
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  - `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  - `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  - `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  - `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  - `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/architecture/README.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/product/PRODUCT_FOUNDATION.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/Project Overview.md`
### `.github/copilot-instructions.md`
- **Inbound references (3):**
  - `.github/workflows/copilot-setup-steps.yml`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
- **Outbound references (16):**
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  - `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  - `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  - `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  - `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  - `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/architecture/README.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/product/PRODUCT_FOUNDATION.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/Project Overview.md`
### `docs/guides/AI_AGENT_START_HERE.md`
- **Inbound references (13):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
  - `docs/project-instructions/START HERE README.md`
  - `frontend/README.md`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (2):**
  - `.github/copilot-instructions.md`
  - `docs/architecture/README.md`
### `docs/guides/canonical_quickstart.md`
- **Inbound references (4):**
  - `README.md`
  - `docs/README.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/final_mvp_completion_report.md`
- **Outbound references (2):**
  - `.github/copilot-instructions.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
### `docs/guides/START_HERE.md`
- **Inbound references (18):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/MASTER_MANIFEST.json`
  - `docs/README.md`
  - `docs/architecture/github-models-hotswap/13_SOURCES.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/canonical_quickstart.md`
  - `docs/indexes/MASTER_INDEX.md`
  - `docs/project-instructions/START HERE README.md`
  - `docs/proposals/agent_governance_notes.md`
  - `frontend/README.md`
  - `pyproject.toml`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (13):**
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/architecture/README.md`
  - `docs/architecture/frontend_workstation_audit.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/File Management System (AI-Optimized).md`
  - `docs/project-instructions/Project Overview.md`
  - `docs/project-instructions/START HERE README.md`
### `docs/project-instructions/START HERE README.md`
- **Inbound references (3):**
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md`
- **Outbound references (10):**
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
  - `docs/product/PRODUCT_FOUNDATION.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/File Management System (AI-Optimized).md`
  - `docs/project-instructions/Project Overview.md`
### `docs/project-instructions/Project Overview.md`
- **Inbound references (203):**
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `AGENTS.md`
  - `docs/governance/policy_matrix.md`
  - `docs/governance/risk_register.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `docs/project-instructions/START HERE README.md`
  - `docs/templates/logging/spec_lock_certificate_template.md`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_adventure_action_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_crime_police_procedural_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_dark_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_epic_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_fairytale_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_romantic_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_sword_sorcery_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_fantasy_urban_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_historical_saga_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_horror_gothic_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_horror_supernatural_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_literary_character_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_mystery_classical_whodunit_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_mystery_cozy_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_mystery_noir_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_romance_contemporary_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_romance_historical_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_romance_paranormal_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_romance_romcom_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_romance_suspense_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_dystopian_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_first_contact_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_hard_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_military_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_near_future_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_scifi_space_opera_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_thriller_domestic_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_thriller_espionage_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_thriller_psychological_v1.json`
  - `done/production_extraction_layer_v1/assets/genre_bundles/gb_ya_fantasy_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_adventurous_swift_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_bleak_stark_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_calm_assured_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_cinematic_fast_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_cozy_warm_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_dark_elegant_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_deep_pov_intimate_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_dialogue_forward_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_distant_observational_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_epic_lyrical_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_genteel_precise_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_heroic_classic_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_highstakes_pulsing_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_historical_formal_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_hopeful_inspiring_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_introspective_literary_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_lively_conversational_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_meditative_poetic_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_moody_gothic_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_mystic_shimmering_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_noir_gritty_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_occult_eerie_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_reportorial_clear_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_rich_barroque_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_romcom_bright_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_rugged_pragmatic_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_satirical_breezy_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_sparse_minimal_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_speculative_precise_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_sultry_intimate_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_suspense_clipped_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_tense_lean_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_whimsical_singsong_v1.json`
  - `done/production_extraction_layer_v1/assets/style_presets/sp_wonder_bright_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_adventure_action_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_crime_police_procedural_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_dark_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_epic_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_fairytale_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_romantic_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_sword_sorcery_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_urban_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_historical_saga_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_gothic_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_supernatural_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_literary_character_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_classical_whodunit_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_cozy_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_noir_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_contemporary_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_historical_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_paranormal_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_romcom_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_suspense_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_dystopian_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_first_contact_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_hard_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_military_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_near_future_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_space_opera_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_domestic_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_espionage_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_psychological_v1.json`
  - `done/production_extraction_layer_v2/assets/genre_bundles/gb_ya_fantasy_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_adventurous_swift_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_bleak_stark_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_calm_assured_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_cinematic_fast_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_cozy_warm_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_dark_elegant_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_deep_pov_intimate_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_dialogue_forward_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_distant_observational_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_epic_lyrical_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_genteel_precise_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_heroic_classic_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_highstakes_pulsing_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_historical_formal_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_hopeful_inspiring_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_introspective_literary_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_lively_conversational_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_meditative_poetic_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_moody_gothic_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_mystic_shimmering_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_noir_gritty_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_occult_eerie_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_reportorial_clear_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_rich_barroque_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_romcom_bright_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_rugged_pragmatic_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_satirical_breezy_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_sparse_minimal_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_speculative_precise_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_sultry_intimate_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_suspense_clipped_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_tense_lean_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_whimsical_singsong_v1.json`
  - `done/production_extraction_layer_v2/assets/style_presets/sp_wonder_bright_v1.json`
  - `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md`
  - `libraries/genre_bundles/gb_adventure_action_v1.md`
  - `libraries/genre_bundles/gb_crime_police_procedural_v1.md`
  - `libraries/genre_bundles/gb_fantasy_dark_v1.md`
  - `libraries/genre_bundles/gb_fantasy_epic_v1.md`
  - `libraries/genre_bundles/gb_fantasy_fairytale_v1.md`
  - `libraries/genre_bundles/gb_fantasy_romantic_v1.md`
  - `libraries/genre_bundles/gb_fantasy_sword_sorcery_v1.md`
  - `libraries/genre_bundles/gb_fantasy_urban_v1.md`
  - `libraries/genre_bundles/gb_historical_saga_v1.md`
  - `libraries/genre_bundles/gb_horror_gothic_v1.md`
  - `libraries/genre_bundles/gb_horror_supernatural_v1.md`
  - `libraries/genre_bundles/gb_literary_character_v1.md`
  - `libraries/genre_bundles/gb_mystery_classical_whodunit_v1.md`
  - `libraries/genre_bundles/gb_mystery_cozy_v1.md`
  - `libraries/genre_bundles/gb_mystery_noir_v1.md`
  - `libraries/genre_bundles/gb_romance_contemporary_v1.md`
  - `libraries/genre_bundles/gb_romance_historical_v1.md`
  - `libraries/genre_bundles/gb_romance_paranormal_v1.md`
  - `libraries/genre_bundles/gb_romance_romcom_v1.md`
  - `libraries/genre_bundles/gb_romance_suspense_v1.md`
  - `libraries/genre_bundles/gb_scifi_dystopian_v1.md`
  - `libraries/genre_bundles/gb_scifi_first_contact_v1.md`
  - `libraries/genre_bundles/gb_scifi_hard_v1.md`
  - `libraries/genre_bundles/gb_scifi_military_v1.md`
  - `libraries/genre_bundles/gb_scifi_near_future_v1.md`
  - `libraries/genre_bundles/gb_scifi_space_opera_v1.md`
  - `libraries/genre_bundles/gb_thriller_domestic_v1.md`
  - `libraries/genre_bundles/gb_thriller_espionage_v1.md`
  - `libraries/genre_bundles/gb_thriller_psychological_v1.md`
  - `libraries/genre_bundles/gb_ya_fantasy_v1.md`
  - `libraries/style_presets/sp_adventurous_swift_v1.md`
  - `libraries/style_presets/sp_bleak_stark_v1.md`
  - `libraries/style_presets/sp_calm_assured_v1.md`
  - `libraries/style_presets/sp_cinematic_fast_v1.md`
  - `libraries/style_presets/sp_cozy_warm_v1.md`
  - `libraries/style_presets/sp_dark_elegant_v1.md`
  - `libraries/style_presets/sp_deep_pov_intimate_v1.md`
  - `libraries/style_presets/sp_dialogue_forward_v1.md`
  - `libraries/style_presets/sp_distant_observational_v1.md`
  - `libraries/style_presets/sp_epic_lyrical_v1.md`
  - `libraries/style_presets/sp_genteel_precise_v1.md`
  - `libraries/style_presets/sp_heroic_classic_v1.md`
  - `libraries/style_presets/sp_highstakes_pulsing_v1.md`
  - `libraries/style_presets/sp_historical_formal_v1.md`
  - `libraries/style_presets/sp_hopeful_inspiring_v1.md`
  - `libraries/style_presets/sp_introspective_literary_v1.md`
  - `libraries/style_presets/sp_lively_conversational_v1.md`
  - `libraries/style_presets/sp_meditative_poetic_v1.md`
  - `libraries/style_presets/sp_moody_gothic_v1.md`
  - `libraries/style_presets/sp_mystic_shimmering_v1.md`
  - `libraries/style_presets/sp_noir_gritty_v1.md`
  - `libraries/style_presets/sp_occult_eerie_v1.md`
  - `libraries/style_presets/sp_reportorial_clear_v1.md`
  - `libraries/style_presets/sp_rich_barroque_v1.md`
  - `libraries/style_presets/sp_romcom_bright_v1.md`
  - `libraries/style_presets/sp_rugged_pragmatic_v1.md`
  - `libraries/style_presets/sp_satirical_breezy_v1.md`
  - `libraries/style_presets/sp_sparse_minimal_v1.md`
  - `libraries/style_presets/sp_speculative_precise_v1.md`
  - `libraries/style_presets/sp_sultry_intimate_v1.md`
  - `libraries/style_presets/sp_suspense_clipped_v1.md`
  - `libraries/style_presets/sp_tense_lean_v1.md`
  - `libraries/style_presets/sp_whimsical_singsong_v1.md`
  - `libraries/style_presets/sp_wonder_bright_v1.md`
  - `workstreams/source_intelligence_retrieval/reference/policy_matrix.md`
- **Outbound references (0):**
### `docs/project-instructions/Checklist and Status.md`
- **Inbound references (7):**
  - `.github/copilot-instructions.md`
  - `AGENTS.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/project-instructions/START HERE README.md`
  - `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md`
- **Outbound references (10):**
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/architecture/README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
  - `docs/product/PRODUCT_FOUNDATION.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/File Management System (AI-Optimized).md`
### `docs/product/PRODUCT_FOUNDATION.md`
- **Inbound references (19):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `.github/instructions/frontend.instructions.md`
  - `.github/instructions/research.instructions.md`
  - `.github/instructions/runtime.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/README.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
  - `frontend/README.md`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (0):**
### `docs/product/SYSTEM_WORKFLOW.md`
- **Inbound references (23):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/PULL_REQUEST_TEMPLATE.md`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `.github/instructions/frontend.instructions.md`
  - `.github/instructions/research.instructions.md`
  - `.github/instructions/runtime.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/README.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/mvp/MVP_GOLDEN_PATH.md`
  - `docs/mvp/final_mvp_completion_report.md`
  - `docs/mvp/mvp_gap_analysis.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
  - `frontend/README.md`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (0):**
### `docs/mvp/MVP_GOLDEN_PATH.md`
- **Inbound references (13):**
  - `README.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
  - `workstreams/platform_reliability_governance/README.md`
  - `workstreams/platform_reliability_governance/production_manifest.json`
  - `workstreams/platform_reliability_governance/runbooks/governance_audit.md`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (0):**
### `docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md`
- **Inbound references (5):**
  - `README.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
- **Outbound references (0):**
### `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
- **Inbound references (13):**
  - `README.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
  - `workstreams/platform_reliability_governance/README.md`
  - `workstreams/platform_reliability_governance/governance_enforcer.py`
  - `workstreams/platform_reliability_governance/production_manifest.json`
  - `workstreams/platform_reliability_governance/runbooks/governance_audit.md`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (0):**
### `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
- **Inbound references (7):**
  - `README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
- **Outbound references (0):**
### `docs/mvp/Development_Tracker_MVP.md`
- **Inbound references (14):**
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `.github/instructions/frontend.instructions.md`
  - `.github/instructions/runtime.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_Perfect.md`
  - `docs/mvp/mvp_gap_analysis.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/project-instructions/Checklist and Status.md`
- **Outbound references (0):**
### `docs/mvp/Development_Tracker_Perfect.md`
- **Inbound references (6):**
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `AGENTS.md`
  - `README.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
- **Outbound references (0):**
### `docs/mvp/MVP_DEMO_SCRIPT.md`
- **Inbound references (4):**
  - `README.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
- **Outbound references (0):**
### `docs/mvp/EXAMPLE_MVP_RUN.md`
- **Inbound references (7):**
  - `README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/mvp/mvp_gap_analysis.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/product/NovelWriter_The_Goal_Revised.md`
  - `docs/product/SYSTEM_WORKFLOW.md`
- **Outbound references (0):**
### `docs/audits/repo_truth_audit.md`
- **Inbound references (4):**
  - `docs/mvp/final_mvp_completion_report.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/START HERE README.md`
- **Outbound references (0):**
### `docs/qa/MVP_AUDIT_2026-03-28.md`
- **Inbound references (0):**
- **Outbound references (1):**
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
### `docs/architecture/frontend_workstation_audit.md`
- **Inbound references (2):**
  - `docs/guides/START_HERE.md`
  - `docs/mvp/final_mvp_completion_report.md`
- **Outbound references (0):**
### `docs/mvp/mvp_gap_analysis.md`
- **Inbound references (3):**
  - `docs/mvp/final_mvp_completion_report.md`
  - `docs/mvp/updated_mvp_execution_plan.md`
  - `docs/product/golden_path_spec.md`
- **Outbound references (0):**
### `docs/mvp/updated_mvp_execution_plan.md`
- **Inbound references (2):**
  - `docs/guides/START_HERE.md`
  - `docs/mvp/final_mvp_completion_report.md`
- **Outbound references (0):**
### `docs/mvp/final_mvp_completion_report.md`
- **Inbound references (0):**
- **Outbound references (1):**
  - `frontend_workstation_audit.md`
### `CONTRIBUTING.md`
- **Inbound references (3):**
  - `docs/MASTER_MANIFEST.json`
  - `docs/audits/targeted_recovery_log.md`
  - `docs/guides/INDEX.md`
- **Outbound references (5):**
  - `AI_AGENT_START_HERE.md`
  - `Development_Tracker_MVP.md`
  - `PRODUCT_FOUNDATION.md`
  - `README.md`
  - `SYSTEM_WORKFLOW.md`
### `frontend/README.md`
- **Inbound references (55):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/PULL_REQUEST_TEMPLATE.md`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `.github/instructions/frontend.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  - `docs/architecture/README.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/definitions/definition-files/README.md`
  - `docs/editorial/ASSET_INVENTORY.md`
  - `docs/guides/AI_AGENT_START_HERE.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `docs/mvp/Development_Tracker_MVP.md`
  - `docs/project-instructions/Checklist and Status.md`
  - `docs/project-instructions/File Management System (AI-Optimized).md`
  - `docs/project-instructions/START HERE README.md`
  - `docs/source-mapping/00_MASTER_SOURCE_MAPPING_MATRIX.md`
  - `docs/source-mapping/01_PACK_BY_PACK_ADOPTION_SUMMARY.md`
  - `docs/source-mapping/02_PROMOTION_QUEUE.md`
  - `docs/source-mapping/03_DEAD_DUPLICATE_ARCHIVE_LIST.md`
  - `docs/templates/00_INDEX.md`
  - `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json`
  - `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md`
  - `pipeline/00_ADMIN/INDEX.md`
  - `pipeline/00_ADMIN/MANIFEST.json`
  - `pipeline/01_CORPUS_STATIC/INDEX.md`
  - `pipeline/01_CORPUS_STATIC/MANIFEST.json`
  - `pipeline/02_CORPUS_RUNS/INDEX.md`
  - `pipeline/02_CORPUS_RUNS/MANIFEST.json`
  - `pipeline/03_PIPELINE/INDEX.md`
  - `pipeline/03_PIPELINE/MANIFEST.json`
  - `pipeline/04_SPECS/INDEX.md`
  - `pipeline/04_SPECS/MANIFEST.json`
  - `pipeline/05_DRAFTS/INDEX.md`
  - `pipeline/05_DRAFTS/MANIFEST.json`
  - `pipeline/06_EXPORTS/INDEX.md`
  - `pipeline/06_EXPORTS/MANIFEST.json`
  - `pipeline/07_PROMPTS/INDEX.md`
  - `pipeline/07_PROMPTS/MANIFEST.json`
  - `pipeline/08_AUTOMATIONS/INDEX.md`
  - `pipeline/08_AUTOMATIONS/MANIFEST.json`
  - `pipeline/09_TESTS/INDEX.md`
  - `pipeline/09_TESTS/MANIFEST.json`
  - `pipeline/99_ARCHIVE/INDEX.md`
  - `pipeline/99_ARCHIVE/MANIFEST.json`
  - `src/novelwriter.egg-info/SOURCES.txt`
  - `workstreams/platform_reliability_governance/api_router.py`
  - `workstreams/platform_reliability_governance/cli.py`
  - `workstreams/platform_reliability_governance/production_manifest.json`
  - `workstreams/platform_reliability_governance/setup_validator.py`
  - `workstreams/platform_reliability_governance/tests/test_setup_validator.py`
- **Outbound references (5):**
  - `../AI_AGENT_START_HERE.md`
  - `../PRODUCT_FOUNDATION.md`
  - `../SYSTEM_WORKFLOW.md`
  - `./ARCHITECTURE.md`
  - `frontend/ARCHITECTURE.md`
### `docs/audits/post_merge_workstation_audit.md`
- **Inbound references (0):**
- **Outbound references (0):**
### `docs/audits/targeted_recovery_log.md`
- **Inbound references (1):**
  - `docs/mvp/final_mvp_completion_report.md`
- **Outbound references (1):**
  - `CONTRIBUTING.md.md`
### `docs/product/NovelWriter_The_Goal_Revised.md`
- **Inbound references (0):**
- **Outbound references (0):**
### `docs/indexes/START_HERE.md`
- **Inbound references (19):**
  - `.github/ISSUE_TEMPLATE/product-alignment.yml`
  - `.github/copilot-instructions.md`
  - `.github/instructions/docs.instructions.md`
  - `AGENTS.md`
  - `CONTRIBUTING.md`
  - `README.md`
  - `docs/MASTER_MANIFEST.json`
  - `docs/README.md`
  - `docs/architecture/github-models-hotswap/13_SOURCES.md`
  - `docs/audits/repo_truth_audit.md`
  - `docs/guides/INDEX.md`
  - `docs/guides/START_HERE.md`
  - `docs/guides/canonical_quickstart.md`
  - `docs/indexes/MASTER_INDEX.md`
  - `docs/project-instructions/START HERE README.md`
  - `docs/proposals/agent_governance_notes.md`
  - `frontend/README.md`
  - `pyproject.toml`
  - `workstreams/platform_reliability_governance/setup_validator.py`
- **Outbound references (0):**

## Tiered “needs regular update” set

### Tier 1 (must stay current)
- README.md
- AGENTS.md
- .github/copilot-instructions.md
- docs/guides/AI_AGENT_START_HERE.md
- docs/project-instructions/Checklist and Status.md
- docs/mvp/MVP_GOLDEN_PATH.md
- docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md
- docs/mvp/MVP_ACCEPTANCE_CRITERIA.md
- docs/mvp/MVP_KNOWN_LIMITATIONS.md
- docs/mvp/Development_Tracker_MVP.md
- docs/audits/repo_truth_audit.md

### Tier 2 (review on repo behavior changes)
- docs/guides/START_HERE.md
- docs/project-instructions/START HERE README.md
- docs/project-instructions/Project Overview.md
- docs/product/SYSTEM_WORKFLOW.md
- docs/product/PRODUCT_FOUNDATION.md
- docs/mvp/MVP_DEMO_SCRIPT.md
- docs/mvp/EXAMPLE_MVP_RUN.md
- frontend/README.md
- CONTRIBUTING.md
- docs/indexes/START_HERE.md

### Tier 3 (review when subsystem / initiative changes)
- docs/mvp/Development_Tracker_Perfect.md
- docs/mvp/mvp_gap_analysis.md
- docs/mvp/updated_mvp_execution_plan.md
- docs/mvp/final_mvp_completion_report.md
- docs/qa/MVP_AUDIT_2026-03-28.md
- docs/architecture/frontend_workstation_audit.md
- docs/audits/post_merge_workstation_audit.md
- docs/audits/targeted_recovery_log.md
- docs/product/NovelWriter_The_Goal_Revised.md


## High-risk files for rename/delete
- `docs/project-instructions/Project Overview.md` (very high inbound mention density).
- `README.md` (root navigation hub).
- `docs/product/SYSTEM_WORKFLOW.md` and `docs/product/PRODUCT_FOUNDATION.md` (canon authority dependencies).
- `docs/mvp/MVP_GOLDEN_PATH.md`, `MVP_ACCEPTANCE_CRITERIA.md`, `MVP_INPUT_OUTPUT_CONTRACT.md` (MVP truth gates).
- `docs/guides/AI_AGENT_START_HERE.md`, `AGENTS.md`, `.github/copilot-instructions.md` (AI startup behavior).
- `docs/indexes/START_HERE.md` and `docs/guides/START_HERE.md` (entrypoint routing).


## Safe-to-consolidate candidates
- `docs/guides/START_HERE.md` + `docs/project-instructions/START HERE README.md` + `docs/indexes/START_HERE.md` (single router doc + stubs).
- `docs/mvp/mvp_gap_analysis.md` + `docs/mvp/updated_mvp_execution_plan.md` + `docs/mvp/final_mvp_completion_report.md` (archive into dated changelog section in `Development_Tracker_MVP.md`).
- `docs/qa/MVP_AUDIT_2026-03-28.md` + `docs/architecture/frontend_workstation_audit.md` + `docs/audits/post_merge_workstation_audit.md` (keep as evidence index under audits with strict dates).

For each consolidation: update inbound links, prose mentions, required reading lists, and any setup validators that hardcode paths.


## Rename/delete safety notes
- `README.md`: safe to rename only if every pipeline/docs/manifest and onboarding link is updated; otherwise unsafe.
- `AGENTS.md`: unsafe to delete; safe rename only with orchestration tooling/support updates.
- `.github/copilot-instructions.md`: safe rename only if workflow and AI instruction references are updated.
- `docs/project-instructions/Project Overview.md`: unsafe to delete until all reading-order mentions replaced.
- `docs/mvp/MVP_GOLDEN_PATH.md`: unsafe to delete; can rename with broad repo-wide updates.
- `docs/audits/repo_truth_audit.md`: safe to replace only if successor is explicitly linked from status docs and startup docs.


## Potential stale-doc warnings
- Likely stale or quickly stale: `docs/qa/MVP_AUDIT_2026-03-28.md`, `docs/architecture/frontend_workstation_audit.md`, `docs/mvp/final_mvp_completion_report.md`, `docs/mvp/updated_mvp_execution_plan.md`, `docs/mvp/mvp_gap_analysis.md`.
- Ambiguous authority risk: `docs/project-instructions/Project Overview.md`, `docs/guides/START_HERE.md`, `docs/project-instructions/START HERE README.md`, `README.md` all restate current reality.
- Contradiction risk cluster: any mismatch among `MVP_GOLDEN_PATH.md`, `MVP_ACCEPTANCE_CRITERIA.md`, `MVP_INPUT_OUTPUT_CONTRACT.md`, and `Development_Tracker_MVP.md`.


## Optional consolidation plan
1. Define one **Operational Truth Hub** (`docs/mvp/Development_Tracker_MVP.md` + linked MVP gate docs).
2. Convert auxiliary status docs to thin pointers with “Last audited” and no duplicated implementation claims.
3. Keep audits date-stamped and archived; never let dated audit files pose as evergreen truth.
4. Keep one START_HERE for humans and one for AI; other start docs become redirects.
