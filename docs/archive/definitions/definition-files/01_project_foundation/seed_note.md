# Seed Note

## Definition summary

The Seed Note is the earliest project-level capture document in NovelWriter. It records the raw creative idea — the image, situation, or premise fragment — before any concepting, planning, or Blueprint work begins. It sits at the very start of the project foundation layer and feeds downstream into Premise, Concept Page, and eventually the governing Blueprint.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Seed Note |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Now |

## Short purpose

Capture the earliest project seed before later concepting and Blueprint work.

## Definition boundaries

**What belongs in this item:**
- The raw idea in plain language
- Source provenance (where the idea came from)
- Working title
- First-pass genre instinct, themes, characters, setting impressions
- Open questions the idea raises

**What does not belong in this item:**
- Full character sheets (those belong in Character Documents)
- Beat names, scene counts, chapter counts (those belong in Structure Planning)
- Moodboard galleries, soundtrack lists, or "vibes only" adjective clouds
- Market positioning detail (that belongs in Market Positioning Note)

**How it differs from nearby item types:**
- **Seed Note vs Premise:** The Seed Note is the raw idea capture; the Premise is the distilled story engine (protagonist + problem + stakes + objective)
- **Seed Note vs Concept Page:** The Seed Note is the earliest input; the Concept Page is the decision-ready project record used for greenlight
- **Seed Note vs One-Page Summary:** The Seed Note is pre-structure; the One-Page Summary requires arc awareness

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| seed_text | The raw idea in plain language | Maps to existing `SeedPacket.premise` + `content_summary` |
| source_provenance | Where the seed came from | Maps to existing `BaseMetadata.provenance` |
| title_working | Working project label | Maps to existing `SeedPacket.title` |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| core_image_or_hook | The image or situation that makes the idea sticky | |
| genre_hunch | First-pass genre/subgenre instinct | Maps loosely to existing genre routing |
| themes | Thematic threads the idea suggests | Exists in current `SeedPacket` |
| characters | Character impressions at seed stage | Exists in current `SeedPacket` |
| setting | Setting impression at seed stage | Exists in current `SeedPacket` |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| open_questions | Unknowns that research or concepting must answer | |
| source_notes | Additional notes about the seed's origin | Exists in current `SeedPacket` |
| extraction_notes | Notes from any extraction or research process | Exists in current `SeedPacket` |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| linked_research_ids | References to research packets that informed the seed | |
| seed_lineage | Derivation trail if based on another seed or topic signal | Maps to existing `parent_seed_id` concept |

### Excluded

- Moodboard galleries
- Soundtrack lists
- "Vibes only" adjective clouds
- Full character sheets at this stage
- Beat names, scene counts, chapter counts

## Relationships and dependencies

- **Depends on:** Nothing (this is the earliest project input)
- **Informs:** Premise Statement, Concept Page
- **May reference:** Research Packet (via linked_research_ids)
- **Feeds downstream:** Blueprint aggregate shell

## Template eligibility

**Template eligible now**

The Seed Note is a clear writer-facing document with a small, stable field set that would benefit from a fillable starter form.

## Runtime-promotion note

**Strong runtime candidate**

The Seed Note maps directly to the existing `SeedPacket` model and schema, which is already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `SeedPacket` in `models.py`; `seed_packet.schema.json`; existing fixtures and examples
- Embedded or standalone status: Exists standalone
- Known internal naming: `SeedPacket`, `seed_packet`

## Notes

The Seed Note is one of the most clearly implemented items in the current repo. Its definition-file role is primarily to formalize the field tiers and establish boundary clarity against nearby document types.
