# Mode Configuration Record

## Definition summary

The Mode Configuration Record holds mode-level document-stack and governance configuration for a workflow mode. It is a **Library Asset** (specifically a Configuration Asset) — not an ordinary writer-facing document. Modes are configuration layers that determine which documents appear, which fields are pre-populated, what governance posture applies, and what reentry behavior the writer experiences. No mode creates entirely different document types.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Workflow Mode Bundles |
| **Item** | Mode Configuration Record |
| **Primary Classification** | Library Asset |
| **Writer-Facing Status** | No |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold mode-level document-stack and governance configuration.

## Definition boundaries

**What belongs in this item:**
- Workflow mode identifier (hybrid / quick_draft / heavy_outliner / discovery / series)
- Default mode flag and lock posture
- Mode note (human-readable)
- Active document stack, hidden document types
- Required-before-drafting document list
- Governance posture overrides
- Reentry surface preference
- Mode transition history

**What does not belong in this item:**
- Framework-specific modes (Save the Cat Mode, Snowflake Mode) — these are overlays, not modes
- Genre-specific modes (Fantasy Mode, Romance Mode) — genre affects field values, not mode architecture
- More than five modes at launch
- Writer-facing document content

**How it differs from nearby item types:**
- **Mode Configuration Record vs Framework Overlay Configuration:** Modes control which documents appear and what governance applies; overlays add framework-specific vocabulary on top of existing documents
- **Mode Configuration Record vs Per-Mode Document Stack:** The Mode Configuration Record holds the mode's own identity and governance settings; the Per-Mode Document Stack defines which document families appear per mode

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| workflow_mode | Mode identifier | hybrid / quick_draft / heavy_outliner / discovery / series. Exists in current model |
| default_mode | Whether this is the default mode | Exists in current model |
| stronger_lock_posture | Whether this mode enforces stronger governance locks | Exists in current model |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| mode_note | Human-readable explanation of why this mode was chosen | Exists in current model |
| active_document_stack | Which document types are active in this mode | |
| hidden_document_types | Which document types are suppressed in this mode | |
| required_before_drafting | Which documents must exist before drafting can begin | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| governance_posture_overrides | Mode-specific overrides to default lock/review behavior | |
| reentry_surface_preference | Where the writer returns on reopen | workflow / writing_studio / planning_board |
| mode_transition_history | Log of mode changes with timestamps and impact notes | |

### Advanced

None defined.

### Excluded

- Framework-specific modes (Save the Cat Mode, Snowflake Mode) — these are overlays, not modes
- Genre-specific modes (Fantasy Mode, Romance Mode) — genre affects field values, not mode architecture
- More than five modes at launch

## Relationships and dependencies

- **Depends on:** Architecture canon (workflow modes spec)
- **Informs:** All document types (via active/hidden stack), governance behavior
- **References:** Per-Mode Document Stack definitions
- **Feeds downstream:** Surface Layer mode selection, Engine Layer governance

## Template eligibility

**Not intended as a writer-facing template**

The Mode Configuration Record is a support-layer Configuration Asset, not a writer-facing document. Writers interact with modes through the Surface Layer, not by filling a template.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `ModeMetadata` in `models.py`. Fields: `workflow_mode`, `default_mode`, `stronger_lock_posture`, `mode_note`.

## Internal mapping note

- Current related repo file(s): `ModeMetadata` in `models.py`
- Embedded or standalone status: Exists embedded
- Known internal naming: `ModeMetadata`, `workflow_mode`

## Notes

The canonical workflow modes are: Hybrid (default), Quick Draft, Heavy Outliner, Discovery, and Series. Modes are configuration layers — they control which documents from other packs are visible and what governance posture applies. They do not create new document types.
