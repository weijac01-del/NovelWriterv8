# Repo-Side Pack Authoring Templates

> **Status:** Current to live repo state  
> **Audience:** Contributors adding records to repo-side library families  
> **Scope:** Source record authoring templates for the five target families

---

## Overview

This document provides copy-paste authoring templates and field-by-field guidance for each of the five repo-side pack families. Use these templates to ensure your source records pass validation and promotion gates.

---

## Promoted vs Runtime-Consumed Truth

| Family | Source Records | Promoted | Runtime-Consumed | Downstream Consumer |
|--------|---------------|----------|------------------|---------------------|
| `scene_lexicon_pack` | ✅ Yes | ✅ Yes | ✅ **Yes** | `scene_engine.py` |
| `repair_precedents` | ✅ Yes | ✅ Yes | ✅ **Yes** | Repair loading path |
| `diction_pack` | ✅ Yes | ✅ Yes | ❌ **No** | *Not yet surfaced* |
| `voice_pack` | ✅ Yes | ✅ Yes | ❌ **No** | *Not yet surfaced* |
| `phrase_pattern_pack` | ✅ Yes | ✅ Yes | ❌ **No** | *Not yet surfaced* |

**Critical:** Do not claim runtime consumption for `diction_pack`, `voice_pack`, or `phrase_pattern_pack` just because they have promoted outputs. They are promoted but not yet honestly claimed as live runtime selectors.

---

## 1. Scene Lexicon Pack Template

**Record ID Pattern:** `SLX-{SCENE_FAMILY_ABBREV}-{SUBTYPE}-{VARIANT}-V{VERSION}`

**Example:** `SLX-INDH-URGENT-INSTRUCTION-V1`

```json
{
  "schema_version": "1.0",
  "family": "scene_lexicon_pack",
  "record_id": "SLX-XXXX-XXXX-XXXX-V1",
  "definition": "One-sentence definition of what this scene lexicon record provides.",
  "scene_family": "industrial_hazardous",
  "subtype": "urgent_instruction",
  "environment_type": "Description of physical environment and why it loads the scene.",
  "narrative_function": "When to bring this pair in and what question the room really asks.",
  "emotional_pressure_profile": {
    "baseline": "Before anyone acts, the scene is already skewed...",
    "escalation_triggers": [
      "Escalation lands when...",
      "A second spike arrives when...",
      "The peak is when..."
    ],
    "release_valves": [
      "Relief is only credible after...",
      "A release valve appears when..."
    ]
  },
  "sensory_channels": [
    "one sensory cue that exposes...",
    "a second cue showing why...",
    "the concrete trace that later allows..."
  ],
  "action_affordances": [
    "Start the scene where...",
    "The record fails if...",
    "The scene's turn should leave behind..."
  ],
  "interaction_affordances": [
    "Let authority redistribute according to...",
    "Write one interaction pivot that...",
    "The social geometry is wrong unless..."
  ],
  "continuity_risks": [
    "The downstream book has to keep paying for this scene through...",
    "The story should still be able to verify that...",
    "The long tail of the scene should be..."
  ],
  "cliche_or_taboo_signals": [
    "Reject the version that still reads like...",
    "The swap test...",
    "Watch for Cliche drift risk..."
  ],
  "linked_constructs": [
    {
      "family": "phrase_pattern_pack",
      "record_id": "PPP-XXXX-XXXX-V1",
      "relation": "interaction_pattern",
      "rationale": "Why this link is kept..."
    },
    {
      "family": "repair_precedents",
      "record_id": "PREC-XXXX-XXXX-V1",
      "relation": "failure_repair",
      "rationale": "Why this precedent matches..."
    }
  ],
  "repair_implication": {
    "downstream_use": "For this scene family and subtype, downstream usage is valid only when...",
    "failure_if_ignored": "For this scene family and subtype, leaving this defect unresolved creates...",
    "repair_guidance": "For this scene family and subtype, repair by rewriting..."
  },
  "downstream_uses": [
    {
      "use_case": "scene_engine_prompt_shaping",
      "guidance": "Prompt shaping must preserve..."
    },
    {
      "use_case": "continuity_diagnostics",
      "guidance": "Continuity review should fail when..."
    },
    {
      "use_case": "editorial_revision_targeting",
      "guidance": "Editorial revision should inspect..."
    }
  ],
  "support_strength": "medium",
  "provenance": {
    "source": "repo_authored",
    "rights": "owned",
    "method": "manual_authoring_against_contract",
    "source_refs": [
      "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md"
    ],
    "notes": "Authorship notes if needed."
  },
  "genre_overlays": ["literary_realism", "thriller"],
  "time_of_day_bias": "optional time-of-day notes",
  "weather_bias": "optional weather notes",
  "crowding_profile": "optional crowding notes",
  "class_or_institutional_signal": "optional class/institutional notes",
  "threat_profile": "optional threat notes",
  "dialogue_effect": "The dialogue field should reveal that...",
  "pacing_effect": "Pacing should follow the fact that..."
}
```

### Required Field Guidance

| Field | Required | Validation Notes |
|-------|----------|------------------|
| `scene_family` | ✅ Yes | Must be one of: `ceremonial_formal`, `decayed_neglected_interior`, `domestic_private`, `industrial_hazardous`, `medical_clinical`, `military_field`, `natural_threshold`, `political_bureaucratic`, `religious_sacred`, `transitional_public` |
| `subtype` | ✅ Yes | Must be unique within scene_family coverage |
| `emotional_pressure_profile` | ✅ Yes | All three sub-fields required |
| `linked_constructs` | ✅ Yes | Minimum 2 required |
| `downstream_uses` | ✅ Yes | Minimum 2 distinct use_cases |
| `repair_implication` | ✅ Yes | All three sub-fields required |

---

## 2. Diction Pack Template

**Record ID Pattern:** `DP-{DOMAIN}-{SUBDOMAIN}-{VARIANT}-V{VERSION}`

**Example:** `DP-MILITARY-COMMAND-BRIEF-V1`

```json
{
  "record_id": "DP-XXXX-XXXX-XXXX-V1",
  "schema_version": "library.diction-domain-record.v1",
  "family": "diction_pack",
  "domain": "military",
  "subdomain": "command_brief_and_contingency",
  "register_scope": "Description of register coverage.",
  "reader_facing_goal": "What the diction should achieve for readers.",
  "definition": "One-sentence definition of this diction domain.",
  "core_terms": ["term1", "term2", "term3"],
  "support_terms": ["term4", "term5"],
  "confusable_terms": ["distinction1 vs distinction2"],
  "terms_to_translate_for_reader": ["jargon1", "jargon2"],
  "terms_to_avoid_or_limit": ["avoid1", "avoid2"],
  "insider_usage_pattern": [
    "How insiders phrase things...",
    "Status reports prioritize...",
    "Fatigue may color..."
  ],
  "narrator_usage_pattern": [
    "Narration should translate...",
    "Keep pressure in...",
    "Use concrete..."
  ],
  "dialogue_usage_pattern": [
    "Dialogue should use...",
    "Orders belong to...",
    "Questions should ask for..."
  ],
  "density_guidance": "lean|moderate|dense",
  "false_note_signals": [
    "Briefings sound like...",
    "Scenes describe stress but omit..."
  ],
  "authenticity_rules": [
    "State objective...",
    "Anchor authority in..."
  ],
  "collocations": ["phrase1", "phrase2"],
  "status_markers": ["marker1", "marker2"],
  "tone_variants": ["variant1", "variant2"],
  "genre_bias": ["genre1", "genre2"],
  "historical_or_period_notes": ["note1"],
  "linked_constructs": [
    {
      "family": "voice_pack",
      "record_id": "VP-XXXX-XXXX-V1",
      "relation": "tone_alignment",
      "rationale": "Why this voice aligns..."
    },
    {
      "family": "repair_precedents",
      "record_id": "PREC-XXXX-XXXX-V1",
      "relation": "repair_route",
      "rationale": "Why this precedent fits..."
    }
  ],
  "repair_implication": {
    "downstream_use": "Use to restore...",
    "failure_if_ignored": "Diction turns either...",
    "repair_guidance": "Rebuild around..."
  },
  "downstream_uses": [
    {
      "use_case": "prompt_shaping",
      "guidance": "Prompt scenes through..."
    },
    {
      "use_case": "constraint_enforcement",
      "guidance": "Reject prose that..."
    },
    {
      "use_case": "repair",
      "guidance": "When diction slackens..."
    }
  ],
  "support_strength": "high",
  "provenance": {
    "source": "repo_authored",
    "rights": "owned",
    "method": "manual_authoring_against_contract",
    "source_refs": [
      "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md"
    ],
    "notes": "Authorship notes."
  }
}
```

### Required Field Guidance

| Field | Required | Validation Notes |
|-------|----------|------------------|
| `domain` | ✅ Yes | Must be unique across diction_pack; check existing |
| `subdomain` | ✅ Yes | Should be specific (e.g., `command_brief_and_contingency`) |
| `core_terms` | ✅ Yes | Minimum 5-7 terms |
| `insider_usage_pattern` | ✅ Yes | Array of 2-3 patterns |
| `linked_constructs` | ✅ Yes | Minimum 2 required |
| `downstream_uses` | ✅ Yes | Minimum 2 distinct use_cases |
| `repair_implication` | ✅ Yes | All three sub-fields required |

---

## 3. Voice Pack Template

**Record ID Pattern:** `VP-{ARCHETYPE_ABBREV}-{VARIANT}-{VARIANT_DETAIL}-V{VERSION}`

**Example:** `VP-CMD-SIEGE-CAPTAIN-V1`

```json
{
  "archetype_label": "Commanding — siege captain",
  "cadence_profile": {
    "interruption_style": "description of interruption behavior",
    "pause_style": "description of pause behavior",
    "sentence_shape": "description of sentence structure",
    "turn_length_bias": "brief under urgency, extends only for..."
  },
  "definition": "One-sentence definition of this voice archetype.",
  "dialogue_markers": ["marker1", "marker2", "marker3"],
  "directness_profile": "High-level directness description.",
  "downstream_uses": [
    {
      "guidance": "Compose as though...",
      "use_case": "controlled_generation"
    },
    {
      "guidance": "Mark the voice as off-model if...",
      "use_case": "diagnostics"
    },
    {
      "guidance": "The repair pass should recover...",
      "use_case": "repair"
    }
  ],
  "false_note_signals": [
    "same language as...",
    "cinematic monologues every scene"
  ],
  "family": "voice_pack",
  "genre_overlays": ["historical", "fantasy"],
  "hedging_profile": "low|medium|high",
  "humor_profile": "This record's humor is...",
  "idiolect": {
    "directness": "high|medium|low",
    "formality": "high|mid|low",
    "hedging_rate": "low|medium|high",
    "metaphor_tendency": "low|medium|high",
    "verbosity": "low|medium|high"
  },
  "interiority_markers": ["marker1", "marker2", "marker3"],
  "interruption_behavior": "description",
  "intimacy_behavior": "description of intimacy signaling",
  "lexical_preferences": {
    "avoided_terms": ["always", "never"],
    "preferred_terms": ["term1", "term2", "term3"],
    "taboo_phrases": ["phrase1", "phrase2"]
  },
  "linked_constructs": [
    {
      "family": "diction_pack",
      "rationale": "Why this diction keeps voice anchored...",
      "record_id": "DP-XXXX-XXXX-V1",
      "relation": "supports_register"
    },
    {
      "family": "repair_precedents",
      "rationale": "Why this precedent matches defect signature...",
      "record_id": "PREC-XXXX-XXXX-V1",
      "relation": "repair_route"
    }
  ],
  "metaphor_tendency": "low|medium|high",
  "provenance": {
    "method": "manual_authoring_against_contract",
    "notes": "Authorship notes.",
    "rights": "owned",
    "source": "repo_authored",
    "source_refs": [
      "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md"
    ]
  },
  "record_id": "VP-XXXX-XXXX-XXXX-V1",
  "repair_implication": {
    "downstream_use": "This repair record matters in revisions where...",
    "failure_if_ignored": "Without this voice correction, passages lose...",
    "repair_guidance": "Do not start by polishing prose. Re-establish..."
  },
  "role_context": "static perimeter command where...",
  "schema_version": "library.voice-archetype-record.v1",
  "silence_behavior": "Use silence to...",
  "status_behavior": "Frames authority as...",
  "stress_shift": "Stress pushes toward...",
  "support_strength": "high"
}
```

### Required Field Guidance

| Field | Required | Validation Notes |
|-------|----------|------------------|
| `archetype_label` | ✅ Yes | Format: "Archetype — variant" |
| `cadence_profile` | ✅ Yes | All four sub-fields required |
| `idiolect` | ✅ Yes | All five sub-fields required |
| `linked_constructs` | ✅ Yes | Minimum 2 required |
| `downstream_uses` | ✅ Yes | Must include controlled_generation, diagnostics, repair |
| `repair_implication` | ✅ Yes | All three sub-fields required |
| `stress_shift` | ✅ Yes | Required for voice archetype depth |

---

## 4. Phrase Pattern Pack Template

**Record ID Pattern:** `PPP-{PATTERN_FAMILY_ABBREV}-{MECHANIC}-{VARIANT}-V{VERSION}`

**Example:** `PPP-CONCEDE-AFTERMATH-LEDGER-V1`

```json
{
  "abstract_shape": "A character does X under Y while Z; the key move is...",
  "allowed_variations": [
    "Adapt setting, but keep...",
    "You may alter pacing if...",
    "Leave the ending unresolved only when..."
  ],
  "conflict_intensity_band": "low|medium|high",
  "definition": "One-sentence definition including the scene_use_case context.",
  "disclosure_bias": "strategic partial revelation...",
  "dominance_bias": "appears subordinate while...",
  "downstream_uses": [
    {
      "guidance": "Use when drafting scenes where...",
      "use_case": "controlled_generation"
    },
    {
      "guidance": "Diagnose whether...",
      "use_case": "diagnostics"
    },
    {
      "guidance": "Repair scenes where...",
      "use_case": "repair"
    }
  ],
  "family": "phrase_pattern_pack",
  "forbidden_forms": [
    "Do not let the...",
    "Do not treat the..."
  ],
  "linked_constructs": [
    {
      "family": "scene_lexicon_pack",
      "rationale": "Why this scene intensifies...",
      "record_id": "SLX-XXXX-XXXX-V1",
      "relation": "setting_synergy"
    },
    {
      "family": "repair_precedents",
      "rationale": "Use the precedent when...",
      "record_id": "PREC-XXXX-XXXX-V1",
      "relation": "repair_route"
    }
  ],
  "negative_indicators": [
    "The mechanism is named but no turn is forced...",
    "Responses remain interchangeable..."
  ],
  "nonverbal_pairings": [
    "nonverbal cue 1",
    "nonverbal cue 2"
  ],
  "originality_rules": [
    "Keep the engine on...",
    "Differentiate records by..."
  ],
  "pattern_family": "concession_under_threat",
  "pressure_vector": "the key move is...",
  "provenance": {
    "method": "manual_authoring_against_contract",
    "notes": "Authorship notes.",
    "rights": "owned",
    "source": "repo_authored",
    "source_refs": [
      "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md"
    ]
  },
  "record_id": "PPP-XXXX-XXXX-XXXX-V1",
  "relational_dynamic": "pattern family dynamic where...",
  "repair_implication": {
    "downstream_use": "Use this pattern family when...",
    "failure_if_ignored": "Scenes lose governing mechanics...",
    "repair_guidance": "Repair by restoring..."
  },
  "resolution_or_nonresolution_shape": "End state is determined by...",
  "scene_use_case": "a whistleblower accepts disciplinary transfer...",
  "schema_version": "library.phrase-pattern-record.v1",
  "support_strength": "high",
  "tempo_bias": "compressed under threat, then deliberate...",
  "turn_structure": {
    "follow_through_move": "Follow-through changes...",
    "pressure_move": "Pressure source: ...",
    "response_move": "Possible responses are: ...",
    "setup_move": "A character faces..."
  }
}
```

### Required Field Guidance

| Field | Required | Validation Notes |
|-------|----------|------------------|
| `pattern_family` | ✅ Yes | Must be one of existing families or new with justification |
| `scene_use_case` | ✅ Yes | Specific contextual scenario |
| `turn_structure` | ✅ Yes | All four moves required |
| `linked_constructs` | ✅ Yes | Minimum 2 required |
| `downstream_uses` | ✅ Yes | Must include controlled_generation, diagnostics, repair |
| `repair_implication` | ✅ Yes | All three sub-fields required |
| `forbidden_forms` | ✅ Yes | Minimum 1 forbidden form |

---

## 5. Repair Precedents Template

**Record ID Pattern:** `PREC-{DEFECT_ABBREV}-{SEVERITY}-{SCOPE}-V{VERSION}`

**Example:** `PREC-CONT-HIGH-PUBLIC-V1`

```json
{
  "continuity_risks": [
    "Risk1...",
    "Risk2..."
  ],
  "defect_category": "continuity_drift",
  "definition": "One-sentence definition of when to use this precedent.",
  "detection_signals": [
    "Signal1...",
    "Signal2...",
    "Signal3..."
  ],
  "downstream_uses": [
    {
      "guidance": "Name the exact...",
      "use_case": "handoff_trace"
    },
    {
      "guidance": "Apply repair to...",
      "use_case": "sequence_patch"
    },
    {
      "guidance": "Treat the repaired section as blocked until...",
      "use_case": "callback_gate"
    }
  ],
  "escalation_rule": "Escalate before acceptance when...",
  "family": "repair_precedents",
  "genre_specific_notes": ["note1"],
  "human_review_trigger": "Human review is required because...",
  "likely_cause": "description of typical cause",
  "linked_constructs": [
    {
      "family": "scene_lexicon_pack",
      "rationale": "Use the linked scene record to test...",
      "record_id": "SLX-XXXX-XXXX-V1",
      "relation": "situational_context"
    },
    {
      "family": "phrase_pattern_pack",
      "rationale": "Helps restage...",
      "record_id": "PPP-XXXX-XXXX-V1",
      "relation": "repair_alignment_reference"
    }
  ],
  "provenance": {
    "method": "manual_authoring_against_contract",
    "notes": "Authorship notes.",
    "rights": "owned",
    "source": "repo_authored",
    "source_refs": [
      "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md"
    ]
  },
  "record_id": "PREC-XXXX-XXXX-XXXX-V1",
  "repair_implication": {
    "downstream_use": "Makes the visible section answer honestly...",
    "failure_if_ignored": "Readers will keep experiencing...",
    "repair_guidance": "Use repair_strategy where..."
  },
  "repair_steps": [
    "Step 1...",
    "Step 2...",
    "Step 3..."
  ],
  "repair_strategy": "adjust_continuity|rebuild_scene|voice_repair|diction_fix|other",
  "scene_specific_notes": [],
  "schema_version": "library.repair-precedent-record.v1",
  "scope_of_damage": "description of damage scope",
  "severity": "low|medium|high|critical",
  "support_strength": "high",
  "validation_checks": [
    "Check1...",
    "Check2...",
    "Check3..."
  ],
  "voice_specific_notes": ["note1"],
  "when_regeneration_is_required": "Regenerate when...",
  "when_surgical_fix_is_enough": "A surgical fix is enough only when..."
}
```

### Required Field Guidance

| Field | Required | Validation Notes |
|-------|----------|------------------|
| `defect_category` | ✅ Yes | Must be one of: `continuity_drift`, `contradiction`, `diction_false_note`, `exposition_overload`, `pacing_distortion`, `relational_incoherence`, `scene_pressure_failure`, `structure_beat_mismatch`, `voice_collapse` |
| `severity` | ✅ Yes | One of: low, medium, high, critical |
| `repair_strategy` | ✅ Yes | Specific strategy name |
| `repair_steps` | ✅ Yes | Minimum 3 steps |
| `detection_signals` | ✅ Yes | Minimum 2 signals |
| `linked_constructs` | ✅ Yes | Minimum 2 required |
| `downstream_uses` | ✅ Yes | Minimum 2 distinct use_cases |

---

## Taxonomy Hygiene Checklist

Before introducing new labels, verify against existing canonical terms:

### Scene Lexicon Pack — Existing Scene Families
- `ceremonial_formal`
- `decayed_neglected_interior`
- `domestic_private`
- `industrial_hazardous`
- `medical_clinical`
- `military_field`
- `natural_threshold`
- `political_bureaucratic`
- `religious_sacred`
- `transitional_public`

### Diction Pack — Existing Domains
- `academic`
- `aristocratic`
- `bureaucratic`
- `criminal`
- `legal`
- `medical`
- `military`
- `occult`
- `religious`
- `rural`
- `speculative`
- `street`

### Phrase Pattern Pack — Existing Pattern Families
- `concession_under_threat`
- `confession_derailment`
- `disclosure_resistance`
- `false_alignment_before_rupture`
- `hostile_compliance`
- `instruction_under_duress`
- `nested_authority_appeal`
- `strategic_hesitation`

### Repair Precedents — Existing Defect Categories
- `continuity_drift`
- `contradiction`
- `diction_false_note`
- `exposition_overload`
- `pacing_distortion`
- `relational_incoherence`
- `scene_pressure_failure`
- `structure_beat_mismatch`
- `voice_collapse`

**Guidance:** Reuse existing labels where possible. Check spelling consistency before introducing new terms. Avoid fossilizing typoed labels in content and tests.

---

## Common Validation Failures to Avoid

1. **Duplicate `record_id`**: Check all families for ID uniqueness
2. **Broken `linked_constructs`**: Verify target `record_id` exists in declared `family`
3. **Insufficient `downstream_uses`**: Minimum 2 required, 3 preferred
4. **Missing `repair_implication`**: All three sub-fields (downstream_use, failure_if_ignored, repair_guidance) required
5. **Wrong family in cross-link**: A link claiming `voice_pack` must actually point to a voice_pack record
6. **Schema version mismatch**: Use exact schema version strings from templates

---

## Branch Scope Discipline for Pack Work

### Source-Only Pack Branches
- Edit only source JSON files under family roots
- Do not modify shared test assertions expecting exact counts
- Run `novelwriter build-content` and `novelwriter validate-content` before committing

### When to Create Family-Specific Additive Tests
- When adding records to a family with active parallel branches
- When testing new pattern families or subtypes
- When coverage gating needs family-specific verification

### Why Shared Generated Outputs Belong in a Rollup Branch
- `promoted_runtime/` outputs are derived, not authored
- Multiple parallel branches editing shared catalogs create merge conflicts
- Rollup branches consolidate promotion manifest and catalog updates

### Test Assertion Guidance
- **Prefer** additive family-specific tests over modifying shared generic tests
- **Avoid** exact total-count assertions unless testing promotion gating itself
- **Avoid** exact-order assertions unless testing sort order specifically
- Use `>=` range checks for parallel pack work branches

---

## Related Documents

- `docs/repo_pack_intake.md` — Full intake and promotion pipeline
- `docs/repo_pack_runtime_truth_matrix.md` — Promoted vs runtime-consumed truth matrix
- `docs/content_pipeline.md` — Governed content tree documentation
- `workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md` — Record contracts
