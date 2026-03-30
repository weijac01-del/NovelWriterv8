# Framework Overlay Configuration

## Definition summary

The Framework Overlay Configuration holds framework-specific overlay configuration applied on top of universal planning documents. It is a **Library Asset** (specifically an Overlay Asset) — not an ordinary writer-facing document. Overlays add framework-specific field sets to universal planning documents (primarily the Macro Beat Sheet and Scene Cards) without replacing the base mode stack.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Framework Overlays |
| **Item** | Framework Overlay Configuration |
| **Primary Classification** | Library Asset |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Exists embedded |
| **Priority** | Next |

## Short purpose

Hold framework-specific overlay configuration applied on top of universal planning documents.

## Definition boundaries

**What belongs in this item:**
- Framework identifier and writer-facing label
- Beat vocabulary (framework-specific beat names, functions, position guidance)
- Framework notes
- Validation additions (framework-specific checks)
- Genre taxonomy and diagnostic fields

**What does not belong in this item:**
- Standalone framework-specific schemas that duplicate the universal beat sheet
- Framework-specific modes (each framework is an overlay, not its own mode)
- Requiring every project to fill every beat vocabulary from every framework
- Writer-facing document content

**How it differs from nearby item types:**
- **Framework Overlay Configuration vs Mode Configuration Record:** Modes control which documents appear and what governance applies; overlays add framework-specific vocabulary on top of existing documents
- **Framework Overlay Configuration vs Macro Beat Sheet:** The Macro Beat Sheet is the universal structural document; the overlay adds framework-specific beat labels and validation to it
- **Framework Overlay Configuration vs Per-Framework Beat Mappings:** The configuration is the structural definition; the beat mappings are the preset data that populates the overlay

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| framework_id | Framework identifier | save_the_cat / snowflake / story_grid / heros_journey / three_act / custom. Exists in `StoryArchitecture` |
| framework_label | Writer-facing name for the framework | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| beat_vocabulary | Framework-specific beat labels and functions | Each: beat_name, beat_function, position_guidance |
| framework_notes | How the framework is being applied | Exists in current model |
| validation_additions | Additional checks the framework requires | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| genre_taxonomy | Framework-specific genre classification | e.g., Save the Cat genre types |
| diagnostic_fields | Framework-specific diagnostic fields added to scene cards | e.g., Story Grid value shifts |

### Advanced

None defined.

### Excluded

- Standalone framework-specific schemas that duplicate the universal beat sheet
- Framework-specific modes (each framework is an overlay, not its own mode)
- Requiring every project to fill every beat vocabulary from every framework

## Relationships and dependencies

- **Depends on:** Architecture canon (framework overlay model)
- **Informs:** Macro Beat Sheet (via overlay vocabulary), Scene Card (via diagnostic fields)
- **References:** Per-Framework Beat Mappings (preset data)
- **Feeds downstream:** Structure planning workflow, Editorial Assessment (framework-aware validation)

## Template eligibility

**Not intended as a writer-facing template**

The Framework Overlay Configuration is a support-layer Overlay Asset. Writers select a framework through the Surface Layer; they do not fill out the overlay configuration directly.

## Runtime-promotion note

**Possible runtime candidate**

`StoryArchitecture.framework_id` and `framework_notes` exist in `NovelSpec`. `GoverningMatrix.framework_id` exists in chapter packets. Full overlay configuration is partially implemented.

## Internal mapping note

- Current related repo file(s): `StoryArchitecture.framework_id` and `framework_notes` in `NovelSpec`; `GoverningMatrix.framework_id` in chapter packets
- Embedded or standalone status: Exists embedded
- Known internal naming: `framework_id`, `framework_notes`

## Notes

Framework Overlays are configuration additions, not separate document types. They are applied on top of the universal Macro Beat Sheet and Scene Cards. A project can use at most one framework overlay at a time, or none (defaulting to the universal base structure).
