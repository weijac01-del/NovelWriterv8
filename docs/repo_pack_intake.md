# Repo-Side Pack Intake and Promotion Pipeline

Status: Draft, current to the live repo state reflected in `docs/CURRENT_STATE.md` and `docs/content_pipeline.md`.
Audience: Contributors adding, repairing, validating, promoting, or wiring repo-side pack families.
Scope: Repo-side packs and substantive library families only. This document does **not** govern user-upload import flows or planning/chapter import workflows.

---

## 1. Purpose

NovelWriter has an established repo-side pack pipeline, but the implementation truth is currently split across `docs/content_pipeline.md`, `docs/CURRENT_STATE.md`, and the executable pipeline code under `src/novelwriter/content_pipeline/` and `src/novelwriter/library_content/`.

This document consolidates that operational truth into one contributor playbook.

Its purpose is to answer, for repo-side packs:

- what counts as a “pack” in the current repo
- where source records live
- what the intake path is
- what validation and promotion gates exist
- what files are generated
- what it means for a family to be “promoted” versus “actually live at runtime”
- how to add records safely without breaking catalog, manifest, or runtime coherence
- what remains explicitly out of scope or deferred

This document is descriptive of the **current implemented pipeline**. It is not architecture canon for unrelated systems.

---

## 2. Scope boundary: there are two different content systems

NovelWriter currently has two distinct content lanes that contributors must not confuse.

### A. Governed five-trunk content tree under `content/`

This is the governed asset system documented in `docs/content_pipeline.md` and built by `src/novelwriter/content_pipeline/build.py`.

It owns:

- governance receipts and reports
- preserved provenance/raw uploads
- canonical asset envelopes
- corpus staging
- compact runtime surface bundles and registries

It is the home for:

- product assets
- editorial bundle canonicalization
- corpus staging
- governed runtime surface bundles

### B. Repo-side substantive library lane under `libraries/`

This is the separate pack lane for repo-authored substantive libraries validated and promoted by `src/novelwriter/library_content/pipeline.py`.

It currently governs exactly these five target families:

- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`
- `repair_precedents`

This document covers **lane B**, while noting where it interacts with lane A.

### What this document does not cover

This document does **not** cover:

- user-upload import systems
- chapter draft import
- V2 planning import
- governed canonical asset authoring under `content/20_canonical_assets`
- LitBank/corpus ingestion as such
- Blueprint/Planning/Writing document import pipelines

---

## 3. Current implementation truth

As of the current live repo state:

- repo-side substantive library families are live for the five target families above
- those families are authored as **one-record-per-file** source libraries
- machine-enforced family contracts validate source records
- graph integrity is validated across linked constructs before promotion
- richness and coverage gating must pass before promotion
- promoted outputs, runtime catalogs, and the promotion manifest must remain coherent with current source records
- only reduced runtime-safe outputs under `promoted_runtime/` are eligible for runtime consumption
- actual live runtime consumption is **partial**, not universal

### Current runtime truth by family

#### `scene_lexicon_pack`

This family is both:

- validated and promoted repo-side, and
- actually consumed at runtime

The current repo state says `scene_engine.py` consumes one selected/default promoted scene lexicon record plus validated source record fields.

#### `repair_precedents`

This family is promoted repo-side and loaded from the record library rather than the old two-entry aggregate stub. It participates in the runtime-safe promoted lane and repair loading path.

#### `voice_pack`, `diction_pack`, `phrase_pattern_pack`

These are promoted repo-side, but the repo explicitly does **not** claim a truthful live runtime-control selector or downstream consumer for them yet.

That distinction matters.

A family may be:

1. source-authored,
2. validated,
3. promoted, and yet still
4. **not surfaced as a live runtime selector**.

Do not overstate runtime integration just because promoted outputs exist.

---

## 4. Authority sources for this pipeline

Contributors should treat the following as the operative authority stack for repo-side packs.

### Primary documentation

- `docs/content_pipeline.md`
- `docs/CURRENT_STATE.md`

### Executable implementation authority

- `src/novelwriter/content_pipeline/build.py`
- `src/novelwriter/content_pipeline/access.py`
- `src/novelwriter/library_content/__init__.py`
- `src/novelwriter/library_content/pipeline.py`
- family-specific validators under `src/novelwriter/library_content/`

### Design/support references named by the library pipeline

The repo-side library pipeline itself cites these design references:

- `workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md`
- `workstreams/content_system_expansion/02_RICHNESS_BENCHMARK.md`
- `workstreams/content_system_expansion/03_COVERAGE_MATRICES.md`
- `workstreams/content_system_expansion/04_BUILD_ORDER_AND_ACCEPTANCE_CRITERIA.md`
- `docs/content_pipeline.md`

Those references matter for intent and acceptance criteria, but the live code and `CURRENT_STATE.md` control what is true **now**.

---

## 5. Directory map

### Repo-side source roots

The pipeline resolves family roots as follows.

#### Editorial-pack-rooted families

These source records live under:

- `libraries/editorial_packs/scene_lexicon_pack/`
- `libraries/editorial_packs/diction_pack/`
- `libraries/editorial_packs/voice_pack/`
- `libraries/editorial_packs/phrase_pattern_pack/`

#### Repair family

This source library lives under:

- `libraries/repair_precedents/`

### Promoted runtime roots

Promoted runtime-safe outputs are written under:

- `libraries/editorial_packs/promoted_runtime/scene_lexicon_pack/`
- `libraries/editorial_packs/promoted_runtime/diction_pack/`
- `libraries/editorial_packs/promoted_runtime/voice_pack/`
- `libraries/editorial_packs/promoted_runtime/phrase_pattern_pack/`
- `libraries/repair_precedents/promoted_runtime/repair_precedents/`

### Shared runtime catalogs

The current catalogs are written to:

- `libraries/editorial_packs/promoted_runtime/runtime_option_catalog.json`
- `libraries/repair_precedents/promoted_runtime/runtime_option_catalog.json`

### Promotion manifest

The repo-side promotion manifest is written to:

- `libraries/editorial_packs/promotion_manifest.json`

### Governance report emission

When the governed content build runs on the real repo root, the repo library lane also emits:

- `content/00_governance/repo_library_content_report.json`

This is the main governance receipt for repo-side library validation/promotion status.

---

## 6. What counts as a repo-side “pack” right now

In the current repo, a repo-side pack is not just any JSON bundle.

For this pipeline, a “pack” means a family of validated one-record-per-file source records belonging to one of the five target families, with:

- family-specific schema validation
- required linked-construct validation
- richness/coverage requirements
- promotable reduced runtime-safe records
- catalog participation
- manifest participation

### Current target families

The pipeline hardcodes these five target families:

- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`
- `repair_precedents`

### Families not governed by this lane

The current docs also note that:

- `editorial_rule_pack`
- `narrative_graph`

remain on their existing direct-file loading paths.

They are named in the promotion manifest family list for compatibility/history reasons, but they are **not** part of the five-family validated substantive pack lane described here.

---

## 7. Source-record model

### One-record-per-file is mandatory

Repo-side substantive library families are authored as **one-record-per-file** libraries.

This is not an aggregate-JSON workflow.

Each source record:

- lives as its own JSON file
- is parsed by a family-specific Pydantic model
- must pass family-specific validation
- may reference other constructs through `linked_constructs`
- must carry enough downstream-use and provenance data to survive promotion into runtime-safe form

### Source discovery rules

The pipeline discovers source files by recursively globbing `**/*.json` under the family source root, excluding:

- anything under `promoted_runtime/`
- `promotion_manifest.json`

So the contributor rule is simple:

- put new source records under the correct family root
- keep them out of promoted output directories
- do not treat the manifest as source content

---

## 8. Family contracts and minimum thresholds

The repo-side lane enforces both schema contracts and richness thresholds.

### Family minimum record counts

The pipeline currently hardcodes these minimums:

- `scene_lexicon_pack`: **100**
- `diction_pack`: **12**
- `voice_pack`: **24**
- `phrase_pattern_pack`: **80**
- `repair_precedents`: **50**

If the family record count is below its required minimum, promotion fails.

### Family-specific record models

The pipeline validates each family against its dedicated record model:

- `SceneLexiconRecord`
- `DictionDomainRecord`
- `VoiceArchetypeRecord`
- `PhrasePatternRecord`
- `RepairPrecedentRecord`

### Family-specific validators

The pipeline also invokes family-specific validators:

- `validate_scene_lexicon_pack`
- `validate_diction_pack`
- `validate_voice_pack`
- `validate_phrase_pattern_pack`
- `validate_repair_precedents`

These validators enforce depth/coherence requirements beyond base schema shape.

---

## 9. Richness gating model

A family is not promotable just because it parses cleanly.

The pipeline computes a richness score across five dimensions:

- record count
- record thickness
- variety
- machine usability
- downstream impact

Each category is effectively scored on a pass/fail basis, with a total score threshold for promotion.

### A family passes only if

- it has no accumulated failure reasons, and
- its total richness score is at least **18**

### Record thickness expectations

The pipeline currently expects, at minimum:

- at least two linked constructs per record
- at least two downstream uses per record

Family-specific validators then add deeper checks.

### Machine usability expectations

The pipeline checks:

- duplicate `record_id` collisions
- structural parseability
- coherence of reduced runtime projections

### Downstream impact expectations

A record must vary downstream use cases. The pipeline currently fails records that do not support at least two distinct use cases.

---

## 10. Coverage and variety rules by family

The variety dimension is family-specific and important.

### `scene_lexicon_pack`

Current enforced rules include:

- coverage of at least **10 scene families**
- no one scene family exceeding **20% dominance** of the library

### `diction_pack`

Current enforced rules include:

- coverage of at least **12 domain/subdomain buckets**
- depth requirements such as minimum core term/dialogue pattern richness

### `voice_pack`

Current enforced rules include:

- coverage of at least **12 archetype families**
- each voice archetype family must have **at least two variants**

### `phrase_pattern_pack`

Current enforced rules include:

- coverage of at least **10 pattern families**
- no one pattern family exceeding **20% dominance**

### `repair_precedents`

Current enforced rules include:

- coverage of at least **10 defect categories**
- each defect category must show **severity breadth**, currently at least four severities per category

---

## 11. Graph integrity rules

Graph integrity is a first-class validation gate.

Each source record may include `linked_constructs`. The pipeline validates that:

- the linked target `record_id` exists somewhere in the indexed family set
- the declared linked family matches the actual family of the target record

### Hard failures include

- linking to a missing record
- linking to the wrong family
- duplicate `record_id` collisions across families

This means repo-side pack authoring is not just local record correctness. Cross-record graph correctness is required before promotion.

---

## 12. Default-record and catalog behavior

Each family gets a default record for runtime selection purposes.

### Default record selection

The pipeline prefers specific hardcoded default IDs when present.

Current preferred defaults are:

- `scene_lexicon_pack`: `SLX-INDH-URGENT-INSTRUCTION-V1`
- `diction_pack`: `DP-MILITARY-COMMAND-BRIEF-V1`
- `voice_pack`: `VP-CMD-SIEGE-CAPTAIN-V1`
- `phrase_pattern_pack`: `PPP-INSTRUCT-CLOCK-PRESSURE-V1`
- `repair_precedents`: `PREC-CONT-HIGH-PUBLIC-V1`

If the preferred default is absent, the pipeline falls back to the lexicographically first available `record_id`.

### Why this matters

Changing record IDs, removing the preferred default, or adding a more appropriate default candidate has downstream runtime consequences and can invalidate the promotion manifest.

---

## 13. Promotion outputs

Promotion does **not** ship raw source records directly to runtime selectors.

Instead, the pipeline derives reduced runtime-safe records and catalogs.

### For each promoted source record, the pipeline writes

- one reduced runtime option record JSON under that family’s `promoted_runtime/` directory

Each reduced runtime record includes, at minimum:

- `schema_version`
- `family`
- `record_id`
- `label`
- `summary`
- `selection_cues`
- `coverage_bucket`
- `support_strength`
- `provenance`
- `downstream_uses`
- `source_record_path`

### Runtime catalogs

The pipeline also writes runtime option catalogs.

#### Editorial families catalog

Written to:

- `libraries/editorial_packs/promoted_runtime/runtime_option_catalog.json`

Contains family registries for:

- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`

#### Repair catalog

Written to:

- `libraries/repair_precedents/promoted_runtime/runtime_option_catalog.json`

Contains the registry for:

- `repair_precedents`

### Promotion manifest

The pipeline writes a promotion manifest to:

- `libraries/editorial_packs/promotion_manifest.json`

This tracks:

- family reports
- default records
- record counts
- coverage and score metrics
- output paths
- promoted asset IDs for editorial families
- the governance report path

---

## 14. Validation versus promotion versus runtime consumption

Contributors must keep these three stages separate.

### Stage 1: source validation

The family source records parse and pass validation.

### Stage 2: promotion

The pipeline writes reduced runtime-safe outputs, catalogs, and manifest entries.

### Stage 3: actual runtime consumption

A downstream runtime consumer actually loads and uses the promoted artifacts.

These are not synonyms.

### Current truth

- all five target families participate in source validation and promotion
- only a subset are currently claimed as live runtime consumers/selectors
- `scene_lexicon_pack` is the clearest live runtime-consumed family
- `voice_pack`, `diction_pack`, and `phrase_pattern_pack` are explicitly **not yet claimed** as truthful live runtime-control selectors

Do not document or present “promoted” as though it automatically means “user can now select it in the app.”

---

## 15. Commands and build behavior

### Core governed content commands

The documented commands are:

```bash
novelwriter build-content
novelwriter validate-content
```

### What they do for repo-side packs

When run against the real repo content root, the governed content build/validate path also exercises the repo-side library lane.

Specifically:

- `build_content_tree()` invokes `build_repo_library_content(...)` for the real repo
- `validate_content_tree()` invokes:
  - `validate_repo_library_content(...)`
  - `validate_promoted_library_outputs(...)`

So the normal content build/validate commands are also the practical entry point for repo-side pack promotion and verification.

### Practical contributor implication

If you add or change repo-side pack records, you should expect to run the content build/validate flow, not just ad hoc family parsing.

---

## 16. End-to-end contributor workflow for adding or updating records in an existing family

This is the current operational workflow for repo-side packs.

### Step 1: choose the correct family

Decide whether the new material belongs in:

- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`
- `repair_precedents`

Do **not** create a new family casually. New families require pipeline, validator, model, and documentation changes.

### Step 2: add one JSON source record per file

Place the new record in the appropriate family source root.

Rules:

- one record per file
- valid family schema
- no duplicate `record_id`
- no writes into `promoted_runtime/`
- no edits to generated artifacts as a substitute for source edits

### Step 3: fill required substantive depth

Make sure the record is not merely syntactically valid.

It needs:

- meaningful linked constructs
- sufficient downstream uses
- family-appropriate depth
- coherent provenance/support fields
- enough specificity to survive runtime reduction without turning generic

### Step 4: verify graph integrity

Check that any `linked_constructs` actually point to existing records in the correct family.

### Step 5: run content build

Run:

```bash
novelwriter build-content
```

This rebuilds the governed content tree and, on the real repo, also rebuilds repo-side promoted library outputs.

### Step 6: run content validation

Run:

```bash
novelwriter validate-content
```

This validates:

- canonical governed content tree
- runtime bundles
- repo-side family contracts
- graph integrity
- richness thresholds
- promoted output/source coherence
- runtime catalog coherence
- stale manifest/runtime artifact drift

### Step 7: inspect generated outputs

Review at least:

- `libraries/*/promoted_runtime/...`
- `libraries/editorial_packs/promotion_manifest.json`
- `content/00_governance/repo_library_content_report.json`
- any touched runtime option catalog(s)

### Step 8: confirm runtime truth

Determine whether your change is:

- source-only improvement
- promoted-runtime improvement
- actual live runtime-consumer improvement

Do not claim the third if only the first two are true.

### Step 9: update docs if behavior truth changed

If your work changes contributor-facing or runtime-facing truth, update:

- `docs/CURRENT_STATE.md`
- `docs/content_pipeline.md`
- possibly `docs/status/DOC_IMPACT.yaml`

---

## 17. Workflow for adding a brand-new family

This is much more invasive and should be treated as architecture-affecting work.

A new repo-side pack family requires, at minimum:

1. a new family source root under `libraries/`
2. a new Pydantic record model
3. a new family validator
4. addition to `TARGET_FAMILIES`
5. addition to `FAMILY_MODELS`
6. addition to `FAMILY_MINIMUMS`
7. addition to `PREFERRED_DEFAULT_RECORD_IDS` or explicit default strategy review
8. a new variety scorer in `VARIETY_SCORERS`
9. support in runtime-label/summary/selection-cue/coverage projection helpers
10. promotion path support in catalog generation
11. docs updates describing whether the family is promoted only or actually runtime-consumed
12. test coverage for schema, validation, promotion, and runtime coherence

### Current recommendation

Do **not** add a new family casually. The present pipeline is explicitly targeted to the current five substantive families.

---

## 18. Failure conditions that block promotion

The current pipeline can fail promotion for many reasons.

### Source-level failures

- malformed JSON
- schema/model validation failure
- duplicate `record_id`
- missing required fields

### Cross-record failures

- linked construct points to missing record
- linked construct declares wrong family
- cross-family `record_id` collision

### Richness failures

- family below minimum record count
- insufficient linked constructs
- insufficient downstream uses
- inadequate variety coverage
- dominant overconcentration in a single category
- family-specific depth failures

### Promotion coherence failures

- runtime-safe reduced outputs stale relative to source records
- promoted file set stale
- manifest default stale
- manifest record count stale
- manifest output paths stale
- manifest promoted asset IDs stale/incomplete
- editorial or repair runtime catalog stale or inconsistent

### Runtime-projection quality failures

The pipeline also explicitly rejects runtime outputs that are too generic or incoherent for several families.

---

## 19. Generated artifacts contributors should treat as derived, not hand-authored truth

The following are derived outputs and should not be treated as the primary authoring surface:

- `libraries/*/promoted_runtime/**/*.json`
- `libraries/editorial_packs/promoted_runtime/runtime_option_catalog.json`
- `libraries/repair_precedents/promoted_runtime/runtime_option_catalog.json`
- `libraries/editorial_packs/promotion_manifest.json`
- `content/00_governance/repo_library_content_report.json`
- content build receipts and governance reports produced from the build/validate path

The correct source of truth remains the one-record-per-file source records under the family source roots.

If a promoted output is wrong, fix the source record or the projection logic, then rebuild.

Do not manually patch generated outputs as though they were canonical source content.

---

## 20. Runtime loading helpers and what they mean

The repo-side pipeline exposes loading helpers through `src/novelwriter/library_content/`.

Important helpers include:

- `load_promotion_manifest(...)`
- `load_promoted_runtime_record(...)`
- `load_runtime_option_catalog(...)`
- `load_repair_runtime_option_catalog(...)`
- `load_runtime_options_for_family(...)`
- `load_runtime_option_payload(...)`
- `load_source_library_record(...)`

### Contributor interpretation

These helpers mean the current repo has a genuine promoted-runtime read layer.

They do **not** mean every family has a truthful surfaced selector or UX.

Again, promoted availability and live UI/runtime consumption are separate truths.

---

## 21. Relationship to the governed content tree

Repo-side packs are deliberately **not** promoted into the governed canonical asset system by default.

The content pipeline documentation is explicit:

- repo-side library families remain where they are in the repo
- they are loaded by their existing direct-file or promoted-runtime paths
- contributors should not move them into `content/20_canonical_assets` without explicit approval

### Practical rule

Do not “clean up” repo-side pack families by migrating them into the governed content tree unless there is explicit architecture approval for that migration.

The current system intentionally keeps them separate.

---

## 22. What is live now versus deferred

### Live now

- source-authoring for the five target families
- machine-enforced validation
- graph integrity validation
- richness and coverage gating
- promoted runtime-safe outputs
- runtime catalogs
- promotion manifest
- governance reporting into `content/00_governance/repo_library_content_report.json`
- partial live runtime consumption

### Explicitly not implied by this pipeline

- universal user-facing pack browser
- universal runtime selectors for every promoted family
- automatic migration of repo-side families into governed canonical assets
- permission to ship raw source records directly to frontend/runtime UI

### Family-specific runtime caveat

At present, the repo does **not** claim truthful downstream consumers for all promoted families.

That limitation must remain visible in contributor docs and product claims.

---

## 23. Contributor checklist for pack intake

Use this checklist whenever you intake or modify repo-side pack content.

### Intake checklist

- Confirm the work belongs to one of the five supported target families.
- Confirm you are editing source records, not promoted outputs.
- Add one JSON record per file in the correct family root.
- Ensure `record_id` uniqueness across the repo-side family graph.
- Add valid linked constructs only to existing records in the correct family.
- Ensure the record has enough linked constructs and downstream uses.
- Ensure family-specific depth and coverage expectations are satisfied.
- Run `novelwriter build-content`.
- Run `novelwriter validate-content`.
- Inspect `promotion_manifest.json` and `repo_library_content_report.json`.
- Inspect changed promoted runtime files for coherence.
- Confirm whether runtime consumption truth changed or not.
- Update docs if contributor/runtime truth changed.

### Anti-pattern checklist

Do **not**:

- hand-edit `promoted_runtime/` files as the source of truth
- bypass source validation by only patching manifest/catalog files
- claim a family is “live in the app” just because it now has promoted outputs
- move repo-side families into the governed content tree without approval
- add a new family without updating pipeline code, validators, and docs
- ship raw heavy source records directly to a runtime-control UI

---

## 23.5. Branch Scope Discipline and Taxonomy Hygiene

### Branch Scope Discipline for Pack Work

Contributors working on repo-side pack families must understand branch-scope discipline to avoid merge conflicts and testing friction.

#### Source-Only Pack Branches

When creating branches for pack work:

- **Edit only source JSON files** under family roots (e.g., `libraries/editorial_packs/phrase_pattern_pack/`)
- **Do not commit** generated outputs under `promoted_runtime/`
- **Do not modify** shared test assertions that assert exact total counts
- **Run** `novelwriter build-content` and `novelwriter validate-content` locally to verify
- **Merge** via rollup branch when generated outputs need to be committed

#### When to Create Family-Specific Additive Tests

Create family-specific tests (rather than modifying shared generic tests) when:

- Adding records to a family with active parallel branches
- Testing new pattern families, subtypes, or domains
- Verifying family-specific coverage gating
- Working on promoted-only families (diction_pack, voice_pack, phrase_pattern_pack)

**Why:** Family-specific tests isolate your branch from other in-flight pack work. Shared tests with exact count assertions create brittle coupling between unrelated branches.

#### Why Shared Generated Outputs Belong in a Rollup Branch

The `promoted_runtime/` directory contains derived artifacts, not authored source:

- **Catalogs** are regenerated from all current source records
- **Promotion manifests** aggregate across all families
- **Runtime option files** are projections of source records

When multiple parallel branches each modify shared catalogs:
- Merge conflicts are guaranteed
- Each branch's view becomes stale immediately
- Rollup branches consolidate the "single truth" rebuild

**Guidance:** Keep your pack branch source-only. Let a rollup branch handle the generated output commits.

### Test Assertion Guidance for Parallel Pack Work

When writing tests for pack work:

| Assertion Type | Guidance |
|---------------|----------|
| Exact total count (e.g., `assert count == 100`) | **Avoid** — creates brittle tests that break when other families add records |
| Exact order assertions (e.g., `assert items[0].id == "X"`) | **Avoid** — unless testing sort order specifically |
| Range checks (e.g., `assert count >= 80`) | **Prefer** — allows additive growth without breaking |
| Family-specific additive tests | **Prefer** — test your new records without asserting on other families |
| Existence checks (e.g., `assert "X" in ids`) | **Prefer** — verifies your records exist without counting others |

**Golden rule:** Additive family-specific tests are preferred over modifying shared generic tests when parallel pack branches are active.

### Taxonomy Hygiene

Before introducing new family, subtype, or category labels, verify against existing canonical terms.

#### Reuse Existing Labels

The repo has established canonical terminology. Check for existing labels before creating new ones:

**Scene Lexicon Pack — Existing Scene Families:**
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

**Diction Pack — Existing Domains:**
- `academic`, `aristocratic`, `bureaucratic`, `criminal`, `legal`
- `medical`, `military`, `occult`, `religious`, `rural`
- `speculative`, `street`

**Phrase Pattern Pack — Existing Pattern Families:**
- `concession_under_threat`, `confession_derailment`, `disclosure_resistance`
- `false_alignment_before_rupture`, `hostile_compliance`, `instruction_under_duress`
- `nested_authority_appeal`, `strategic_hesitation`

**Repair Precedents — Existing Defect Categories:**
- `continuity_drift`, `contradiction`, `diction_false_note`
- `exposition_overload`, `pacing_distortion`, `relational_incoherence`
- `scene_pressure_failure`, `structure_beat_mismatch`, `voice_collapse`

#### Spelling Consistency

Before introducing new terms:

1. **Check spelling** of existing similar terms
2. **Search** the repo for existing variants
3. **Prefer** the existing spelling even if it seems inconsistent
4. **Document** intentional variations if they exist

#### Avoid Fossilizing Typos

If you discover a typo in an existing label:

- **Do not** replicate the typo in new records
- **Do not** create new records using the typoed label
- **Consider** filing a repair issue to fix the canonical label
- **Document** the mismatch if the typo is already in released content

**Example:** If a family has both `neogtiation` (typo) and `negotiation` (correct) variants, prefer `negotiation` for new records and consider deprecating the typo.

---

## 24. Recommended repo-side pack intake policy

For contributors, the operative policy should be:

1. **Author source truth only in the family source roots.**
2. **Treat promotion outputs as derived artifacts.**
3. **Treat validation and promotion as mandatory, not optional.**
4. **Treat manifest/catalog coherence as part of correctness.**
5. **Treat runtime-consumed status as a separate claim that must be earned and documented.**
6. **Keep repo-side packs separate from the governed canonical asset tree unless explicitly approved otherwise.**

---

## 25. Related Documents

This document is part of the repo-side pack documentation set:

- `docs/repo_pack_authoring_templates.md` — Copy-paste templates and field guidance for all five families
- `docs/repo_pack_runtime_truth_matrix.md` — Explicit promoted-vs-runtime-consumed matrix
- `docs/content_pipeline.md` — Governed content tree documentation
- `docs/CURRENT_STATE.md` — Authoritative current implementation truth

---

## 27. Suggested future improvements

The current repo-side pipeline is real and substantial, but contributor ergonomics would improve if the repo later adds:

- a dedicated CLI subcommand for repo library build/validate status only
- explicit tests/docs for current live consumers of `scene_lexicon_pack` and `repair_precedents`
- a top-level contributor doc linking this workflow from the main README or contributor guide

These are improvements, not statements that the current pipeline is absent.

---

## 28. Bottom line

NovelWriter **does** have an established repo-side pack intake and promotion pipeline.

It is currently implemented as:

- source-authored one-record-per-file libraries under `libraries/`
- validated by family-specific models and richness/graph gates
- promoted into reduced runtime-safe artifacts and catalogs under `promoted_runtime/`
- tracked in a promotion manifest and governance report
- partially consumed at runtime, with runtime truth intentionally narrower than promotion truth

That is the current system contributors should follow.
