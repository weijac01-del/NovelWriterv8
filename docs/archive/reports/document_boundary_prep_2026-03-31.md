# Document Boundary Preparation Report — 2026-03-31

> Parallel-safe preparation artifact for future document-boundary migration work.
>
> **Scope of this report:** inventory, mapping, fixtures, and adapter planning only.
> It does **not** change live document authority, runtime write ownership, or user-facing workflow semantics.

---

## 1. Authority reminder

- **Authoritative executable schema/model layer:** `src/novelwriter/models.py`
- **Boundary policy:** `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
- **Current aggregate shell:** `NovelSpec` / visible **Novel Blueprint**

This report is intentionally migration-safe. It documents where the repo stands now and what a future cutover will need, without performing that cutover here.

---

## 2. Schema inventory

### 2.1 Aggregate shell + project identity

| Model / artifact | Current role | Current boundary posture | Source |
|---|---|---|---|
| `ProjectRecord` | persistent project identity and current project metadata | already first-class | `src/novelwriter/models.py` |
| `NovelSpec` | aggregate-shell governing document behind the visible Blueprint | still over-bundled; current authority remains inline | `src/novelwriter/models.py` |
| `LinkedDocumentRef` | child-document references carried by the shell | already present as migration seam | `src/novelwriter/models.py` |
| `DocumentDependency` | typed dependency edge with freshness/reconcile scaffolding | already present as migration seam | `src/novelwriter/models.py` |
| `GoverningBaseline` | approved governing baseline record | already first-class support model | `src/novelwriter/models.py` |
| `CompiledGoverningSnapshot` | locked downstream snapshot for current engines | already first-class support model | `src/novelwriter/models.py` |

### 2.2 Child-document candidates already modeled elsewhere

| Model / artifact | Current role | Boundary posture | Source |
|---|---|---|---|
| `PlanningArtifact` | chapter-outline / planning document derived from Blueprint | already first-class, but still fed by bundled Blueprint content | `src/novelwriter/models.py` |
| `ChapterBriefDocument` | governed chapter execution/planning document | already first-class model, not yet universal authority cutover | `src/novelwriter/models.py` |
| `ChapterDraftDocument` | prose manuscript document paired with a chapter brief | already first-class model, partial runtime adoption | `src/novelwriter/models.py` |
| `RevisionTaskArtifact` | structured revision task from QA or continuity failures | already first-class | `src/novelwriter/models.py` |
| `ContinuityLedger` | persistent continuity document | already first-class | `src/novelwriter/models.py` |
| `QaResults` | QA / Editorial Review result document | already first-class | `src/novelwriter/models.py` |
| `RevisionLog` | multi-pass revision record | already first-class | `src/novelwriter/models.py` |
| `ExportBundle` | export package document | already first-class | `src/novelwriter/models.py` |

### 2.3 Inline Blueprint sections still living inside the aggregate shell

These `NovelSpec` sections remain live inline authority today:

- `commercial_positioning`
- `story_architecture`
- `characters`
- `relationships`
- `setting_plan`
- `world_rules`
- `chapter_plan`
- `style_controls`
- `runtime_controls`
- `continuity_plan`
- `qa_expectations`
- `revision_posture`
- `export_posture`

The code comments on `NovelSpec` already describe this as transitional aggregate-shell behavior.

---

## 3. Candidate child-document map

| Inline section in `NovelSpec` | Candidate child document | Why it should split later | Current caution |
|---|---|---|---|
| `commercial_positioning` | Market Positioning document | stable upstream planning domain with clear downstream influence | current engines still read inline values |
| `story_architecture` | Story Structure / Beat Sheet document | already behaves like a distinct governed planning layer | framework selection currently rewrites downstream planning/runtime copy |
| `characters` | Character documents | per-character governance and scoped updates are a natural fit | runtime still consumes bundled character data from the shell |
| `relationships` | Relationship map document | separate planning/governance lane with localized updates | currently bundled with character and planning derivation |
| `setting_plan` + `world_rules` | World & Setting Notes | coherent world-governance domain with separate freshness behavior | downstream chapter-factory consumers still expect shell-backed world inputs |
| `chapter_plan` | Chapter Outline document | project planning can evolve independently from Blueprint identity | current planning sync logic still uses shell-backed source data |
| `style_controls` | Style / palette reference document | cleaner separation between governed style posture and shell metadata | current UI edits still update the shell directly |
| `runtime_controls` | Story Controls document | control selections already read like a distinct managed document | current runtime-control routes write back into the shell |
| `continuity_plan` | Continuity seed / baseline document | cleaner transition into ongoing continuity ledger updates | current seed values still live inline |
| `qa_expectations` | Editorial Review expectations document | distinct review-gate input surface | review expectations still bundle with Blueprint |
| `revision_posture` | Revision Plan document | already maps cleanly to a first-class revision layer | current shell still carries the top-level posture |
| `export_posture` | Export posture / release package policy document | export readiness is a separate downstream concern | current export assembly still references shell-backed posture |

---

## 4. Dependency and read/write map

### 4.1 Runtime surfaces

| Surface | Primary reads today | Primary writes today | Notes |
|---|---|---|---|
| Workflow / Golden Path | project record, Golden Path session, `NovelSpec`, planning summary, export state | project record, session state, Blueprint artifacts, planning/drafting/review/export outputs | keep compatibility path stable during migration |
| Writing Studio | project record, project graph, `NovelSpec`, planning artifact, chapter packets, continuity / QA / revision / export artifacts | workstation state, binder titles/order, Blueprint edits, chapter-packet actions, runtime-control edits | deepest current read/write surface |
| Planning Board | project record, planning-board index, planning artifact / scene-plan rows | planning row updates and canonical order changes | already structurally distinct, but still tied to shell-fed planning data |
| Documents browser / detail / editor | artifact refs, artifact payloads, version history, diff data | artifact saves, validation/lock actions | document-level surface already exists independent of stage framing |
| Progress & Quality | analytics, QA trends, export-center data | no major authority writes | mostly read-only diagnostics surface |

### 4.2 Known runtime helper seams already present

These helpers make good future migration anchors because they already centralize identity and lookup behavior:

- project record loading: `src/novelwriter/web/app.py`
- project runtime artifact ID registry helpers
- project planning artifact helpers
- chapter-packet bootstrap/list/detail helpers
- artifact reference gathering for project-scoped filtering

### 4.3 Current write hotspots that should stay untouched until cutover work

- runtime-control update endpoints writing back into the project spec shell
- planning sync helpers that derive chapter packets from shell-backed planning state
- project-spec helper functions that synthesize project-scoped payloads
- workstation graph assembly that mixes shell documents and downstream derived artifacts

Those areas are exactly where future cutover work will need dedicated migration choreography, but they are intentionally out of scope for this prep pass.

---

## 5. Adapter plan for future cutover

### Adapter A — Blueprint shell reader
- **Purpose:** expose a stable read API that can prefer linked child documents when present and fall back to inline shell fields otherwise.
- **Why needed:** current runtime is still shell-first; future migration needs additive compatibility.

### Adapter B — child-document projection writer
- **Purpose:** turn shell-backed sections into extracted child-document payloads with provenance, linkage, and extraction logs.
- **Why needed:** ADR 0002 requires additive extraction and traceability before hard cutover.

### Adapter C — dependency edge mapper
- **Purpose:** translate shell references plus current runtime derivation rules into explicit `DocumentDependency` edges.
- **Why needed:** freshness / reconcile behavior should stay explicit as documents separate.

### Adapter D — chapter brief / chapter draft bridge
- **Purpose:** map current chapter-packet data into `ChapterBriefDocument` + `ChapterDraftDocument` representations while preserving current packet readers.
- **Why needed:** chapter packet remains the current production artifact, but the first-class brief/draft split is already modeled.

### Adapter E — project artifact registry bridge
- **Purpose:** centralize project-level artifact discovery so project surfaces can read either shell-backed sections or promoted child documents without route changes.
- **Why needed:** keeps project-scoped UI and backend endpoints stable during boundary migration.

---

## 6. Migration fixtures produced in this prep pass

| Artifact | Purpose |
|---|---|
| `fixtures/document_boundary/project_blueprint_boundary_fixture.json` | synthetic project snapshot showing a Blueprint shell, candidate extracted child documents, dependency edges, runtime consumers, and adapter expectations |

This fixture is intentionally descriptive rather than authoritative runtime input. It is meant for future migration planning, adapter tests, and review discussions.

---

## 7. Risk list for future migration

1. **Shell-backed runtime-control writes** are currently tightly coupled to `NovelSpec`.
2. **Planning sync and chapter-packet generation** still assume shell-fed planning data.
3. **Workstation graph assembly** mixes multiple document classes in one project graph response.
4. **Project-scoped filtering** depends on artifact-reference assembly that will need to understand both old shell-backed and new child-document layouts.
5. **Demo project compatibility** must stay explicit; the demo path cannot silently become the default for normal projects.

---

## 8. Bottom line

The repo is already partway to a document-boundary-aware model:

- the authoritative model layer contains dependency and linked-document seams,
- multiple downstream document types are already first-class,
- and project-scoped surfaces are already explicit.

What still remains for a future migration stream is the controlled authority cutover from inline Blueprint sections to linked child documents. This prep pass leaves behind the inventory, candidate map, dependency/read-write map, adapter plan, and migration fixture needed for that later work.
