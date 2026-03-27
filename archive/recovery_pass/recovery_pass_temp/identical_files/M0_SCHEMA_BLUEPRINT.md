# M0 Schema Blueprint (Draft)

Purpose: provide a shared, implementation-ready specification for M0 schemas and
cross-cutting conventions. This file is non-executable and intended to avoid
implementation conflicts by locking down shared assumptions.

## Global Conventions

### Stable IDs
- Format: `<PREFIX>-<ZERO_PADDED>` (e.g., `PKT-000123`, `SPEC-000012`).
- Prefixes:
  - `PKT` = packet (seed/research/feedback)
  - `CPT` = concept packet
  - `SPEC` = novel spec
  - `LEDGER` = continuity ledger
  - `STYLE` = style palette
  - `QA` = QA report
  - `RUN` = pipeline run
- ID appears in:
  - filename
  - metadata header (for markdown)
  - JSON fields `id`

### Versioning
- Semantic: `vMAJOR.MINOR`.
- Write-once artifacts must never be edited in place; create new versions.
- Pointer files track the current canonical version.

### Common Metadata Fields
Apply to all artifacts where meaningful:
- `id` (stable ID)
- `type` (artifact type)
- `status` (`draft|active|locked|superseded|archived`)
- `version` (`vX.Y`)
- `created` (ISO date)
- `updated` (ISO date)
- `run_id` (optional)
- `depends_on` (array of IDs)
- `tags` (array)
- `provenance`:
  - `source` (`user|generated|imported|web|vendor|other`)
  - `rights` (`public_domain|owned|licensed|unknown|do_not_use_for_generation`)
  - `notes` (optional)
- `summary` (1–3 sentences)

## M0 Schemas

### 1) Seed Packet (`SeedPacket`)
Purpose: capture seed inputs for optional idea capture and downstream synthesis.

Required fields:
- `id`, `type="seed_packet"`, `status`, `version`, `created`, `updated`
- `provenance` (rights required)
- `seed_summary` (short overview)
- `seed_format` (enum: `short_story|novella|chapter|outline|synopsis|concept_note|other`)
- `signals`:
  - `premise`
  - `genre_signals`
  - `tone_signals`
  - `themes`
  - `hooks`
- `entities`:
  - `characters` (list)
  - `settings` (list)
  - `objects` (list)

Optional fields:
- `extracted_plot_beats`
- `constraints` (banned topics, taboo list)
- `expansion_suggestions`

Forward-compat notes:
- allow `signals.additional` and `entities.additional` for future fields.

### 2) Concept Packet (`ConceptPacket`)
Purpose: represent synthesized concepts from trends + seed + market signals.

Required fields:
- `id`, `type="concept_packet"`, `status`, `version`, `created`, `updated`
- `logline`
- `pitch`
- `target_audience`
- `reader_promise`
- `tropes` (`must|prefer|avoid`)
- `differentiation_angle`
- `recommended_style_palette_id`
- `risk_flags` (list)
- `rationale` (list of source signals)

Optional fields:
- `scorecard` (per scoring rubric)
- `source_seed_packet_id`

### 3) Research Packet (`ResearchPacket`)
Purpose: capture external research inputs (manual or automated).

Required fields:
- `id`, `type="research_packet"`, `status`, `version`, `created`, `updated`
- `provenance` (rights required)
- `topics` (list)
- `notes` (summary notes)

Optional fields:
- `sources` (list of citations/urls)
- `constraints`

### 4) Feedback Packet (`FeedbackPacket`)
Purpose: capture editorial or user feedback.

Required fields:
- `id`, `type="feedback_packet"`, `status`, `version`, `created`, `updated`
- `feedback_source` (enum: `editor|beta_reader|user|automated|other`)
- `summary`
- `issues` (list with severity + remediation suggestions)

Optional fields:
- `target_artifact_id`

### 5) Novel Spec (`NovelSpec`)
Purpose: locked variable set used for drafting.

Required fields:
- `id`, `type="novel_spec"`, `status` (`locked` when finalized)
- `version`, `created`, `updated`
- `concept_packet_id`
- `commercial_positioning`:
  - `genre`, `subgenre`, `audience_segment`, `promise_statement`
  - `tropes` (`must|prefer|avoid`)
  - `content_ratings` (violence/profanity/sexual content)
  - `comps_shape` (non-copy positioning)
  - `series_strategy`
- `story_architecture`:
  - `beat_model`
  - `act_summaries`
  - `midpoint_turn`
  - `climax_design`
  - `theme_statement`
  - `motif_plan`
  - `twist_budget`
- `characters` (list with arcs and relationships)
- `setting_world_rules`:
  - `constraints`, `timeline`, `locations`
- `chapter_scene_plan`:
  - `chapter_count`, `target_lengths`, `scene_cards`, `pov_plan`
- `style_prose_controls`:
  - `style_palette_id`
  - `slider_overrides`
  - `banned_moves`
  - `style_qa_checks`
- `continuity_ledger_id`

Optional fields:
- `user_overrides` (explicit edits with rationale)
- `validation_warnings`

### 6) Continuity Ledger (`ContinuityLedger`)
Purpose: canonical fact store + setup/payoff tracking.

Required fields:
- `id`, `type="continuity_ledger"`, `status`, `version`, `created`, `updated`
- `facts` (list of canonical facts)
- `setup_payoff` (list)
- `unresolved_threads` (list)

Optional fields:
- `entities_index` (characters/locations/objects)

### 7) Style Palette (`StylePalette`)
Purpose: parameterized style model with QA expectations.

Required fields:
- `id`, `type="style_palette"`, `status`, `version`, `created`, `updated`
- `sliders` (tone, diction, rhythm, pov distance, content intensity)
- `constraints` (e.g., banned moves)
- `qa_expectations` (list of checks)

Optional fields:
- `genre_bands`, `age_bands`

### 8) QA Results (`QAResults`)
Purpose: pass/fail report with severity and remediation.

Required fields:
- `id`, `type="qa_results"`, `status`, `version`, `created`, `updated`
- `target_artifact_id`
- `overall_result` (`pass|fail|warn`)
- `issues`:
  - `severity` (`low|medium|high`)
  - `description`
  - `remediation`
  - `rule_id`

Optional fields:
- `metrics` (counts, ratios)
- `notes`

## Registry Index (Recommendation)
Create `schema_registry.json`:
- List each schema with:
  - `name`
  - `version`
  - `path`
  - `description`
  - `example_path`
  - `forward_compat_notes`

## Next Steps (Implementation Handoff)
- Convert this blueprint into Pydantic models + JSON Schema exports.
- Create golden examples per schema in `09_TESTS/fixtures`.
- Add schema validation tests and a small smoke run.
