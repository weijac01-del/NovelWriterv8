## Pack 8: Workflow Mode Bundles

**Purpose:** Modes are configuration layers, not documents. They determine which documents appear, which fields are pre-populated, what governance posture applies, and what reentry behavior the writer experiences. No mode creates entirely different document types.

**Pack type:** Configuration. Not a document family.

---

### 8.1 Mode Configuration Record

**Writer-facing label:** (Not directly exposed as a document; surfaced as project settings)
**Internal repo mapping:** `ModeMetadata` in `models.py`. Fields: `workflow_mode`, `default_mode`, `stronger_lock_posture`, `mode_note`.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| workflow_mode | enum | hybrid / quick_draft / heavy_outliner / discovery / series. Exists. |
| default_mode | boolean | Exists. |
| stronger_lock_posture | boolean | Exists. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| mode_note | string | Exists. Human-readable explanation of why this mode was chosen. |
| active_document_stack | array[string] | Which document types are active in this mode. New field. |
| hidden_document_types | array[string] | Which document types are suppressed in this mode. New field. |
| required_before_drafting | array[string] | Which documents must exist before drafting can begin. New field. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| governance_posture_overrides | object | Mode-specific overrides to default lock/review behavior. |
| reentry_surface_preference | enum | workflow / writing_studio / planning_board. Where the writer returns on reopen. |
| mode_transition_history | array[object] | Log of mode changes with timestamps and impact notes. |

#### Excluded

- Framework-specific modes (Save the Cat Mode, Snowflake Mode). These are overlays, not modes.
- Genre-specific modes (Fantasy Mode, Romance Mode). Genre affects field values, not mode architecture.
- More than five modes at launch.

---

### 8.2 Per-Mode Document Stack Definitions

These are not documents themselves. They define which documents from other packs are active, required, optional, or hidden per mode.

**Hybrid (default):** Premise, market positioning, beat sheet, character documents (core cast), continuity ledger, chapter drafts, editorial assessment, revision plan. Optional: chapter outline, scene cards, expanded world notes, theme statement.

**Discovery:** Premise (optional, brief), chapter drafts, continuity catch log, reverse outline (post-draft). Optional: character emergence notes, scene note scratchpad. No enforced outline adherence.

**Heavy Outliner:** Premise, market positioning, theme statement, beat sheet, chapter outline, scene cards, character documents, world/setting notes, continuity ledger, chapter drafts, editorial assessment, revision plan.

**Quick Draft:** Concept greenlight, compiled governing Blueprint snapshot, minimal planning, chapter briefs, chapter drafts, continuity ledger, editorial assessment, lean revision plan, export package. Strongest lock posture.

**Series:** Adds series bible, persistent world bible, persistent character bible, series arc outline, cross-book continuity ledger to whichever base mode is active.

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)