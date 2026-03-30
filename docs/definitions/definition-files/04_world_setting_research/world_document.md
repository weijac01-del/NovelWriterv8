# World Document

## Definition summary

The World Document holds the durable world and setting reference for the project — the setting overview, world rules, locations, time period, social environment, and domain constraints. It is the primary world-building document and serves as the reference foundation for scene construction, continuity tracking, and revision.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | World / Setting / Research Pack |
| **Item** | World Document |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold the durable world and setting reference for the project.

## Definition boundaries

**What belongs in this item:**
- Setting overview, rules, locations
- Time period and duration
- Social environment, domain constraints
- Recurring locations with function and sensory anchors
- Key facts that need verification
- Genre-specific advanced fields (magic systems, cosmology, cultures, etc.)

**What does not belong in this item:**
- Lore-dump fields that encourage background accumulation without downstream story utility
- Atmospheric description that does not constrain scene construction
- Technology inventories with no narrative consequence
- Character profiles (those belong in Character Documents)
- Continuity tracking (that belongs in the Continuity Ledger)

**How it differs from nearby item types:**
- **World Document vs World Rule Profile:** The World Document is the broad setting reference; the World Rule Profile is a discrete per-rule record
- **World Document vs Location Sheet:** The World Document captures the overall world context; the Location Sheet is a per-location detailed reference
- **World Document vs Continuity Ledger:** The World Document describes how the world works; the Continuity Ledger tracks what the manuscript has made true
- **World Document vs Series Bible:** The World Document is single-book scope; the Series Bible preserves cross-book world canon

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| setting_overview | Broad description of the world and setting | Exists in current `SettingPlan` |
| rules | High-level world constraints | Exists in current `SettingPlan` |
| locations | Key locations in the story | Exists in current `SettingPlan` |
| time_period_and_duration | When the story takes place and how much time passes | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| social_environment | Class, power, cultural norms | |
| domain_constraints | Professional, institutional, or technological limitations | |
| recurring_locations | Detailed recurring location entries | Each: name, function, sensory anchor, access rules |
| key_facts_that_can_be_wrong | Facts that need verification or carry continuity risk | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| glossary_or_terminology | World-specific terms and definitions | Each: term, definition |
| atmosphere_notes | Overall atmospheric direction | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| magic_or_technology_rules | Costs, limits, exceptions for speculative genres | |
| cosmology | Cosmological framework for fantasy/sci-fi | |
| histories_or_eras | Historical periods for heavy-worldbuilding genres | |
| cultures_or_societies | Cultural groups for multi-culture settings | |
| religions_or_myths | Religious or mythological systems | |
| factions_or_power_structures | Political or social power groups | |
| economies_or_trade | Economic systems where plot-relevant | |
| flora_fauna | Natural world where plot-relevant | |
| maps_references | External reference links or internal document links | |

### Excluded

- Lore-dump fields that encourage background accumulation without downstream story utility
- Atmospheric description that does not constrain scene construction
- Technology inventories with no narrative consequence

## Relationships and dependencies

- **Depends on:** Concept Page, Premise Statement
- **Informs:** Location Sheet, World Rule Profile, Scene Card, Continuity Ledger
- **References:** Research Packet (for sourced world-building)
- **Feeds downstream:** Blueprint, Drafting workflow

## Template eligibility

**Template eligible now**

The World Document is a core writer-facing document with a scalable field set suitable for genre-adaptive forms.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `SettingPlan` and `WorldRuleProfile` in `models.py`, stored inside `NovelSpec`.

## Internal mapping note

- Current related repo file(s): `SettingPlan` in `models.py` (fields: `setting_overview`, `rules`, `locations`) and `WorldRuleProfile`, both stored inside `NovelSpec`
- Embedded or standalone status: Exists embedded
- Known internal naming: `SettingPlan`, `WorldRuleProfile`

## Notes

The World Document has a large advanced-tier section that is genre-dependent. For contemporary fiction, the required and recommended tiers may be sufficient. For speculative fiction (fantasy, sci-fi), the advanced fields become important. The field structure scales by genre need rather than requiring every project to fill every world-building field.
