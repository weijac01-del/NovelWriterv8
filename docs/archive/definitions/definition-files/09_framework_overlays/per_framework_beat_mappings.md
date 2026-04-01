# Per-Framework Beat Mappings

## Definition summary

The Per-Framework Beat Mappings hold the reusable beat-vocabulary mappings for specific planning frameworks. These are **Library Asset** (Overlay Asset) definitions — not separate documents. They are preset configurations that populate the universal Macro Beat Sheet with framework-specific beat labels, functions, and position guidance.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Framework Overlays |
| **Item** | Per-Framework Beat Mappings |
| **Primary Classification** | Library Asset |
| **Writer-Facing Status** | No |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Hold the reusable beat-vocabulary mappings for specific planning frameworks.

## Definition boundaries

**What belongs in this item:**
- Beat name, function, and position guidance per framework
- Framework-specific structural vocabulary
- Framework-specific diagnostic and generation additions

**What does not belong in this item:**
- Universal beat structure (that belongs in the Macro Beat Sheet definition)
- Writer-facing document content
- Mode configuration (that belongs in Pack 8)

**How it differs from nearby item types:**
- **Per-Framework Beat Mappings vs Framework Overlay Configuration:** The configuration is the structural definition of the overlay mechanism; the beat mappings are the preset data libraries for specific frameworks
- **Per-Framework Beat Mappings vs Macro Beat Sheet:** The Macro Beat Sheet is the universal document; beat mappings are the reusable overlay data applied on top of it

## Canonical framework presets

### Three-Act (default preset)

Opening, catalyst/inciting incident, first plot point, midpoint, second plot point, climax, resolution.

### Save the Cat

Opening Image, Theme Stated, Setup, Catalyst, Debate, Break into Two, B Story, Fun and Games, Midpoint, Bad Guys Close In, All Is Lost, Dark Night of the Soul, Break into Three, Finale, Final Image.

### Hero's Journey

Ordinary World, Call to Adventure, Refusal of the Call, Meeting the Mentor, Crossing the Threshold, Tests/Allies/Enemies, Approach to Inmost Cave, Ordeal, Reward, The Road Back, Resurrection, Return with the Elixir.

### Story Grid

Adds Foolscap Global Story Grid fields, controlling idea, genre classification, value shifts per scene, and five commandments of storytelling per unit.

### Snowflake

Not a beat map but a multi-step generation sequence. Functions more like a planning mode overlay: one-sentence summary, one-paragraph summary, per-character synopsis, one-page plot summary, per-character page, four-page synopsis, per-scene expansion.

## Field structure

This item does not have a traditional per-field structure. Instead, it is organized as framework-keyed preset data.

### Required (per framework entry)

| Field | Meaning | Usage note |
|---|---|---|
| framework_id | Which framework this mapping serves | |
| beat_entries | Ordered beat vocabulary | Each: beat_name, beat_function, position_guidance |

### Recommended (per framework entry)

| Field | Meaning | Usage note |
|---|---|---|
| framework_specific_fields | Additional fields this framework adds to scene cards or beat sheets | |
| generation_sequence | If the framework operates as a multi-step generation sequence (e.g., Snowflake) | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Universal beat structure fields (those belong in the Macro Beat Sheet)
- Framework-specific modes (frameworks are overlays, not modes)

## Relationships and dependencies

- **Depends on:** Framework Overlay Configuration
- **Informs:** Macro Beat Sheet (via beat vocabulary population), Scene Card (via diagnostic fields)
- **Feeds downstream:** Structure planning workflow

## Template eligibility

**Not intended as a writer-facing template**

Per-Framework Beat Mappings are Overlay Assets — preset data libraries, not fillable forms. Writers select a framework; the system applies the mapping.

## Runtime-promotion note

**Possible runtime candidate**

Framework beat data exists in partial form through `framework_id` routing. Full structured preset libraries are not yet clearly first-class.

## Internal mapping note

- Current related repo file(s): Related to `StoryArchitecture.framework_id` routing
- Embedded or standalone status: Partial
- Known internal naming: `framework_id`, related framework routing logic

## Notes

The Snowflake method is notably different from the other frameworks — it operates as a multi-step generation sequence rather than a beat map. This means the Snowflake overlay functions more like a planning-mode overlay than a simple beat-label mapping. The definition accommodates this difference through the `generation_sequence` field.
