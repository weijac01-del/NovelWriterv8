# Per-Mode Document Stack

## Definition summary

The Per-Mode Document Stack definitions specify which document families from other packs are active, required, optional, or hidden for each workflow mode. These are not documents themselves — they are **Library Asset** (Configuration Asset) definitions that control the Surface Layer's document visibility and the Engine Layer's governance enforcement per mode.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Workflow Mode Bundles |
| **Item** | Per-Mode Document Stack Definitions |
| **Primary Classification** | Library Asset |
| **Writer-Facing Status** | No |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Define which document families appear by mode and how they are emphasized.

## Definition boundaries

**What belongs in this item:**
- Per-mode lists of active, required, optional, and hidden document types
- Mode-specific emphasis or de-emphasis of document families
- Cross-reference to document types defined in Packs 1–7 and 10

**What does not belong in this item:**
- Document field definitions (those belong in the pack-specific definition files)
- Framework overlay details (those belong in Pack 9)
- Mode governance settings (those belong in the Mode Configuration Record)
- Writer-facing document content

**How it differs from nearby item types:**
- **Per-Mode Document Stack vs Mode Configuration Record:** The Mode Configuration Record holds the mode's own identity and settings; the Per-Mode Document Stack specifies which documents from other packs are visible per mode
- **Per-Mode Document Stack vs Framework Overlay Configuration:** The document stack controls which documents appear; overlays add framework-specific vocabulary to existing documents

## Canonical mode stacks

### Hybrid (default)

- **Active:** Premise, Market Positioning Note, Macro Beat Sheet, Character Documents (core cast), Continuity Ledger, Chapter Drafts, Editorial Assessment, Revision Plan
- **Optional:** Chapter Outline, Scene Cards, expanded World & Setting notes, Theme Statement

### Discovery

- **Active:** Premise (optional, brief), Chapter Drafts, Continuity catch log, Reverse Outline (post-draft)
- **Optional:** Character emergence notes, scene note scratchpad
- **Note:** No enforced outline adherence

### Heavy Outliner

- **Active:** Premise, Market Positioning Note, Theme Statement, Macro Beat Sheet, Chapter Outline, Scene Cards, Character Documents, World & Setting notes, Continuity Ledger, Chapter Drafts, Editorial Assessment, Revision Plan

### Quick Draft

- **Active:** Concept greenlight, compiled governing Blueprint snapshot, minimal planning, Chapter Briefs, Chapter Drafts, Continuity Ledger, Editorial Assessment, lean Revision Plan, Export Package
- **Note:** Strongest lock posture

### Series

- **Adds to base mode:** Series Bible, persistent World Bible, persistent Character Bible, Series Arc Outline, cross-book Continuity Ledger

## Field structure

This item does not have a traditional per-field structure like writer-facing documents. Instead, it is organized as mode-keyed configuration data.

### Required (per mode entry)

| Field | Meaning | Usage note |
|---|---|---|
| mode_id | Which mode this stack applies to | hybrid / quick_draft / heavy_outliner / discovery / series |
| active_documents | Document types active in this mode | |
| optional_documents | Document types available but not required | |

### Recommended (per mode entry)

| Field | Meaning | Usage note |
|---|---|---|
| hidden_documents | Document types suppressed in this mode | |
| required_before_drafting | Documents that must exist before drafting begins | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Framework-specific document additions (those belong in Pack 9)
- Genre-specific document additions (genre affects field values, not document stack)

## Relationships and dependencies

- **Depends on:** Mode Configuration Record, all document definitions in Packs 1–7 and 10
- **Informs:** Surface Layer document visibility, Engine Layer governance enforcement
- **Feeds downstream:** Writer's active document set per mode

## Template eligibility

**Not intended as a writer-facing template**

Per-Mode Document Stack definitions are Configuration Assets that control the system's behavior. Writers do not fill them out.

## Runtime-promotion note

**Possible runtime candidate**

Partial implementation exists through mode-aware document routing. Full structured configuration is not yet clearly first-class.

## Internal mapping note

- Current related repo file(s): Mode-aware document routing in existing implementation
- Embedded or standalone status: Partial
- Known internal naming: Related to `ModeMetadata` and mode-aware routing logic

## Notes

The Per-Mode Document Stack is the primary mechanism for workflow mode differentiation. Discovery mode intentionally suppresses structure-planning documents; Heavy Outliner mode makes them all active; Quick Draft mode enforces the strongest lock posture with minimal planning. Series mode is additive — it adds series-specific documents on top of whichever base mode is active.
