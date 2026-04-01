## Pack 4: World / Setting / Research Pack

**Purpose:** Model the world's rules, settings, research inputs, and verified facts. Four logical layers: foundational world rules, setting/location reference, research notes and source tracking, and canonized facts.

**Pack type:** Core. Depth scales by genre and project need.

---

### 4.1 World Document

**Writer-facing label:** World & Setting
**Internal repo mapping:** `SettingPlan` in `models.py` (fields: `setting_overview`, `rules`, `locations`) and `WorldRuleProfile` (fields: `rule_id`, `domain`, `rule`, `cost`, `exception`, `enforcement_notes`), both stored inside `NovelSpec`.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| setting_overview | string | Exists in current `SettingPlan`. |
| rules | array[string] | Exists in current `SettingPlan`. High-level world constraints. |
| locations | array[string] | Exists in current `SettingPlan`. |
| time_period_and_duration | string | New field. When the story takes place and how much time passes. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| social_environment | string | Class, power, cultural norms. |
| domain_constraints | string | Professional, institutional, or technological limitations. |
| recurring_locations | array[object] | Each: name, function, sensory anchor, access rules. |
| key_facts_that_can_be_wrong | array[string] | Facts that need verification or carry continuity risk. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| glossary_or_terminology | array[object] | Each: term, definition. |
| atmosphere_notes | string | |

#### Advanced (genre-specific)

| Field | Type | Notes |
|---|---|---|
| magic_or_technology_rules | array[object] | Costs, limits, exceptions. For speculative genres. |
| cosmology | string | For fantasy/sci-fi. |
| histories_or_eras | array[string] | For heavy-worldbuilding genres. |
| cultures_or_societies | array[object] | For multi-culture settings. |
| religions_or_myths | array[string] | |
| factions_or_power_structures | array[object] | |
| economies_or_trade | string | |
| flora_fauna | array[string] | Where plot-relevant. |
| maps_references | array[string] | External reference links or internal document links. |

#### Excluded

- Lore-dump fields that encourage background accumulation without downstream story utility
- Atmospheric description that does not constrain scene construction
- Technology inventories with no narrative consequence

---

### 4.2 World Rule Profile

**Writer-facing label:** World Rule
**Internal repo mapping:** `WorldRuleProfile` in `models.py`. Fields: `rule_id`, `domain`, `rule`, `cost`, `exception`, `enforcement_notes`.
**Scope:** Per-rule. Child of World Document.

#### Required

| Field | Type | Notes |
|---|---|---|
| rule_id | StableId | Exists. |
| domain | string | Exists. What system the rule governs. |
| rule | string | Exists. The rule statement. |
| cost | string | Exists. What it costs to invoke, break, or circumvent. |
| exception | string | Exists. Known exceptions. |
| enforcement_notes | string | Exists. How scenes and QA should enforce. |

#### Excluded

- Rules without narrative consequence
- Rules that duplicate continuity ledger entries

---

### 4.3 Location Sheet

**Writer-facing label:** Location
**Internal repo mapping:** No standalone schema. Location data is a flat string array in `SettingPlan.locations`.
**Scope:** Per-location.

#### Required

| Field | Type | Notes |
|---|---|---|
| location_id | string | |
| location_name | string | |
| function_in_story | string | What narrative job this location performs. |
| sensory_anchor | string | Dominant sensory impression. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| access_rules | string | Who can enter, when, how. |
| associated_characters | array[string] | Who is usually here. |
| first_appearance | string | |

#### Optional

| Field | Type | Notes |
|---|---|---|
| state_changes | array[object] | Damage, destruction, transformation over time. |
| concealment_notes | string | Hidden areas, secret routes. |

#### Excluded

- Floorplan pixel coordinates
- Exact dimensions unless plot-critical

---

### 4.4 Research Packet

**Writer-facing label:** Research Notes
**Internal repo mapping:** `ResearchPacket` in `models.py`; `research_packet.schema.json`. Fields: `research_questions`, `sources`, `key_findings`, `citations`.
**Scope:** Project-level or topic-scoped.

#### Required

| Field | Type | Notes |
|---|---|---|
| research_questions | array[string] | Exists. |
| sources | array[ResearchSource] | Exists. Each: title, source_type, citation, notes. |
| key_findings | array[string] | Exists. |
| citations | array[string] | Exists. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| allowed_use | enum | analysis_only / generative_allowed / blocked. From research schema doc. |
| source_confidence | enum | verified / likely / uncertain / unverified. New. |
| open_questions | array[string] | Unanswered questions from this research. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| source_fingerprint | string | Hash for deduplication. From research schema doc. |
| publication_date | date | |

#### Excluded

- Raw copyrighted text passages stored as generation fuel
- Source material without provenance

---

### 4.5 Culture / Faction Sheet

**Writer-facing label:** Culture or Faction
**Internal repo mapping:** No standalone schema. Partially covered by world rules and setting.
**Scope:** Per-group.

#### Required

| Field | Type | Notes |
|---|---|---|
| group_id | string | |
| group_name | string | |
| group_type | enum | culture / faction / institution / family / species |
| norms_and_values | string | What the group believes and enforces. |
| role_in_story | string | What narrative function this group serves. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| power_position | string | Where they sit in the story's power structure. |
| internal_tensions | string | |
| relationship_to_protagonist | string | |
| key_members | array[string] | Character references. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| customs_or_rituals | array[string] | |
| taboos | array[string] | |
| language_or_register_notes | string | |

#### Excluded

- Encyclopedic cultural backstory unrelated to the story
- Real-world ethnic or cultural templates used as a shortcut

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)