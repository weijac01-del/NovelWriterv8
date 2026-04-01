# Document and State Contracts

> **Terminology note:** This document describes internal model structure.
> Internal class names (`ArtifactStatus`, `BaseMetadata`, `NovelSpec`) and
> registry keys (`novel_spec`, `repair_plan`) are preserved as-is.
> In writer-facing contexts, these map to canonical terms per the
> terminology policy (`docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`):
> Document (not Artifact), Blueprint (not Spec), Version (not Revision for history),
> Version Tree (not Lineage), Editorial Review (not QA), Readiness Check (not Validation).

> Grounded in code at `src/novelwriter/models.py` (SCHEMA_MODEL_REGISTRY, BaseMetadata, ArtifactStatus) and `src/novelwriter/artifacts.py` (ARTIFACT_MODEL_REGISTRY, 30 extended types). Describes the actual implementation.

---

## 1. Document Type Registries

Two registries define all document types. Together they cover 39 types.

### Core Registry (`models.py:664` — `SCHEMA_MODEL_REGISTRY`)

| Key | Model Class | Description |
|---|---|---|
| `seed_packet` | `SeedPacket` | User-uploaded story seed |
| `concept_packet` | `ConceptPacket` | Generated novel concept |
| `research_packet` | `ResearchPacket` | Research sources and findings |
| `feedback_packet` | `FeedbackPacket` | Beta reader or editorial feedback |
| `novel_spec` | `NovelSpec` | Full Novel Blueprint (lockable) |
| `continuity_ledger` | `ContinuityLedger` | Entity/timeline/setup-payoff tracker |
| `style_palette` | `StylePalette` | Parameterized style controls |
| `qa_results` | `QaResults` | Editorial Review results |
| `revision_log` | `RevisionLog` | Multi-pass revision record |

### Extended Registry (`artifacts.py:662` — `ARTIFACT_MODEL_REGISTRY`)

| Key | Model Class | Program | Description |
|---|---|---|---|
| `context_bundle` | `ContextBundle` | A – Context | Assembled context for a task |
| `memory_summary` | `MemorySummary` | A – Context | Compressed context summary |
| `narrative_obligation_set` | `NarrativeObligationSet` | A – Context | Outstanding narrative commitments |
| `drift_risk_profile` | `DriftRiskProfile` | A – Context | Risk assessment for narrative drift |
| `context_assembly_report` | `ContextAssemblyReport` | A – Context | Report on context assembly decisions |
| `scene_packet` | `ScenePacket` | C – Scene/Arc | Scene-level generation instructions |
| `scene_draft` | `SceneDraft` | C – Scene/Arc | Generated scene prose |
| `arc_packet` | `ArcPacket` | C – Scene/Arc | Story arc definition |
| `assembly_report` | `AssemblyReport` | C – Scene/Arc | Chapter assembly quality report |
| `revelation_ledger` | `RevelationLedger` | C – Scene/Arc | Information reveal tracking |
| `beat_coverage_report` | `BeatCoverageReport` | C – Scene/Arc | Planned vs covered beat tracking |
| `beat_plan` | `BeatPlan` | C – Scene/Arc | Per-scene beat-level plan |
| `reveal_plan` | `RevealPlan` | C – Scene/Arc | Information reveal schedule |
| `setup_payoff_registry` | `SetupPayoffRegistry` | C – Scene/Arc | Setup/payoff pair tracker |
| `eval_result` | `EvalResult` | D – Evaluation | Single evaluator result |
| `eval_report` | `EvalReport` | D – Evaluation | Aggregate evaluation report |
| `benchmark_run` | `BenchmarkRun` | D – Evaluation | Benchmark evaluation results |
| `checkpoint_state` | `CheckpointState` | E – Checkpoint | Pipeline execution state |
| `run_trace` | `RunTrace` | E – Checkpoint | Full pipeline run record |
| `repair_plan` | `RepairPlan` | F – Repair | Structured revision plan |
| `repair_execution_report` | `RepairExecutionReport` | F – Repair | Repair execution outcome |
| `issue_report` | `IssueReport` | F – Repair | Issue summary for a target |
| `candidate_patch` | `CandidatePatch` | F – Repair | Proposed text replacement |
| `regression_check_report` | `RegressionCheckReport` | F – Repair | Post-repair regression results |
| `provider_scorecard` | `ProviderScorecard` | G – Benchmarking | Provider comparison results |
| `ledger_version` | `LedgerVersion` | 6 – Continuity | Versioned ledger snapshot |
| `ledger_update_candidate` | `LedgerUpdateCandidate` | 6 – Continuity | Proposed ledger mutation |
| `comparison_report` | `ComparisonReport` | 8 – Research | Cross-run comparison |
| `trope_mix_report` | `TropeMixReport` | J – Commercial | Trope usage analysis |
| `commercial_profile` | `CommercialProfile` | J – Commercial | Market positioning data |

---

## 2. State Transitions (ArtifactStatus Enum)

Defined in `models.py:33`:

```
draft → active → locked → superseded → archived
```

### States

| State | Description | Mutability |
|---|---|---|
| `draft` | Initial creation, work in progress | Fully mutable |
| `active` | Validated and in use | Mutable with revision tracking |
| `locked` | Frozen for downstream consumption | Immutable (save-as-revision only) |
| `superseded` | Replaced by a newer version | Read-only |
| `archived` | Retained for history, no longer in use | Read-only |

### Valid Transitions

| From | To | Trigger |
|---|---|---|
| `draft` | `active` | Validation passes |
| `draft` | `archived` | Abandoned |
| `active` | `locked` | Lock operation (explicit user or pipeline action) |
| `active` | `superseded` | New version created |
| `active` | `archived` | Manual archive |
| `locked` | `active` | Unlock operation |
| `locked` | `superseded` | New version created from locked artifact |
| `superseded` | `archived` | Cleanup |

---

## 3. Lock Semantics

### NovelSpec Lock — Blueprint Governing Baseline (`models.py:394`)

`NovelSpec` has an explicit `lock_status` field: `Literal["locked", "unlocked"]`. This is the critical gate in the Workflow:

- **Blueprint must be locked before drafting begins** — this is a product invariant
- Lock is set during the readiness check / lock workflow
- When locked, direct edits are blocked in the editor; only "Save as New Version" is available

### Document-Level Lock (`BaseMetadata.status`)

Any document can be locked by setting `status = ArtifactStatus.locked`. The frontend enforces:
- Locked documents show a lock badge
- Editor disables direct save; offers "Save as New Version" instead
- Unlock requires explicit user action with confirmation

### ContinuityLedgerV2 Lock (`continuity_ledger.py`)

The ledger uses a propose → validate → commit pipeline instead of a simple lock:
1. **Propose** — creates `LedgerUpdateCandidate` with proposed entries (not yet committed)
2. **Validate** — runs anti-poisoning rules (empty values, contradictions, duplicate IDs)
3. **Commit** — only if validated; increments version, marks entries as validated

A candidate cannot be committed without passing validation. A candidate cannot be committed twice.

---

## 4. BaseMetadata — Universal Document Envelope

Every document carries `BaseMetadata` (`models.py:48`):

| Field | Type | Description |
|---|---|---|
| `id` | `StableId` | Pattern: `^[A-Z0-9]+(?:-[A-Z0-9]+)*$` (e.g. `SPEC-000001`) |
| `type` | `str` | Document type key (matches registry key) |
| `status` | `ArtifactStatus` | Lifecycle state |
| `version` | `VersionString` | Pattern: `^v\d+\.\d+$` (e.g. `v1.0`) |
| `created` | `date` | Creation date |
| `updated` | `date` | Last modification date |
| `depends_on` | `list[StableId]` | Upstream document IDs |
| `tags` | `list[str]` | Searchable tags |
| `provenance` | `Provenance` | Source and rights metadata |
| `summary` | `str` | Human-readable description |

---

## 5. Dependency Relationships

Dependencies are tracked via `BaseMetadata.depends_on` — a list of upstream `StableId` values. The canonical dependency chain:

```
SeedPacket
  └── ConceptPacket (depends_on: [seed_packet_id])
        └── NovelSpec (depends_on: [concept_packet_id])
              ├── ContinuityLedger (depends_on: [spec_id])
              ├── StylePalette (depends_on: [spec_id])
              ├── DraftBundle / ChapterDraft (depends_on: [spec_id])
              │     └── QaResults (depends_on: [chapter_id or spec_id])
              │           └── RevisionLog (depends_on: [qa_id])
              ├── ScenePacket (depends_on: [spec_id, arc_id])
              ├── ArcPacket (depends_on: [spec_id])
              └── RepairPlan (depends_on: [eval_report_id])
```

### Context Artifacts

Context artifacts reference their sources:
- `ContextBundle.entries[].artifact_id` — references any artifact contributing context
- `MemorySummary.source_artifact_ids` — artifacts that were compressed
- `ContextAssemblyReport.bundle_id` — links to the assembled bundle

### Evaluation Artifacts

- `EvalResult.target_id` — artifact being evaluated
- `EvalReport.target_id` — aggregate target
- `RepairPlan.eval_report_id` — links repair to evaluation
- `RegressionCheckReport.repair_plan_id` — links regression check to repair

### Version Tree Visibility

The frontend exposes the version tree in `ArtifactDetailPage.tsx`:
- **Parents** — documents in `depends_on`
- **Children** — documents whose `depends_on` includes this document
- **Chain** — full dependency chain navigation

---

## 6. Versioning Rules

### Document Versioning

- Version strings follow `^v\d+\.\d+$` pattern (e.g. `v1.0`, `v2.3`)
- Initial creation: `v1.0`
- Each new version creates a new document instance with incremented version
- The `superseded` status marks the previous version
- Frontend tracks `parent_revision` when saving as new version

### ContinuityLedger Versioning (`continuity_ledger.py`)

The ledger uses integer versioning internally:
- `ContinuityLedgerV2._version` starts at 0
- Each committed update increments version by 1
- Each `LedgerEntry` stamps with the version it was committed at
- `LedgerEntry.supersedes` optionally references the entry it replaces
- `_latest_by_entity_key()` returns highest-version validated entry per (entity_id, key)
- `LedgerVersion` snapshots capture full state at a point in time

### Provenance Tracking

Every document records its origin and rights:

| ProvenanceSource | Meaning |
|---|---|
| `user` | Created by human user |
| `generated` | Created by AI pipeline |
| `imported` | Imported from external source |
| `web` | Sourced from web research |
| `vendor` | From third-party vendor |
| `other` | Uncategorized |

| ProvenanceRights | Meaning |
|---|---|
| `public_domain` | No restrictions |
| `owned` | Full ownership |
| `licensed` | Third-party license applies |
| `unknown` | Rights not determined |
| `do_not_use_for_generation` | Excluded from AI generation input |

---

## 7. Key Document ID Prefixes (by Convention)

| Prefix | Document Type |
|---|---|
| `PKT-` | Seed packet, research packet |
| `CPT-` | Concept packet |
| `SPEC-` | Novel Blueprint |
| `STYLE-` | Style palette |
| `CHAR-` | Character profile |
| `LEDGER-` | Continuity ledger |
| `QA-` | Editorial Review results |
| `REV-` | Revision log |
| `DRAFT-` | Draft bundle |
| `CH-` | Chapter |
| `EVT-` | Timeline event |
| `ERPT-` | Eval report |
| `BENCH-` | Benchmark run |
| `RPLAN-` | Revision plan |
| `CAND-` | Ledger update candidate |
| `EXP-` | Export manifest |
| `RUN-` | Workflow run |

---

## 8. Export Contracts

The `ExportEngine` (`export_engine.py:1062`) exports documents in 4 formats:

| Format | Exporter Class | Output |
|---|---|---|
| `json` | `JsonExporter` | One JSON file per document |
| `markdown` | `MarkdownExporter` | One MD file per document, with type-specific rendering |
| `html` | `HtmlReportExporter` | Single HTML report with all documents |
| `epub` | `EpubExporter` | EPUB 3.0 package |

Each export produces an `ExportManifest` with: `export_id`, `project_id`, `format`, `documents_exported`, `exported_at`, `output_dir`, `files_created`.

`export_all_formats()` generates all 4 formats in a single call.
