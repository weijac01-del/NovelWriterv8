# Source Material Taxonomy and AI Usage Model

**Project:** NovelWriter
**Status:** Active canonical reference
**Date:** 2026-04-19 (revised second-pass)
**Depends on:** `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1. Purpose

This document defines the canonical model for classifying all source material in the NovelWriter repository that bears on AI operation families, and for mapping that source material to the seven AI operation families established in ADR 0003.

It exists because the repository contains a large and heterogeneous set of content files, bundles, libraries, extraction lanes, runtime wrappers, provenance archives, and staged corpus material, and because prior documentation has not provided a single coherent account of what this material actually is, where it actually lives, how direct it actually is for AI use, whether it is governed or wrapped or staged, and where the genuine depth sits versus where the simplifying surface presentation sits.

This document provides that account, and does so through a two-layer model that keeps the repository structure honest while still permitting useful conceptual grouping.

## 2. Governing Principles

1. **Repo-native first.** Classification starts from the actual repository: directories, files, promoted layers, extraction lanes, runtime wrappers. The primary inventory axis is the one the repository already has, not one imposed on top.
2. **Conceptual overlays are secondary.** Craft-category grouping (scene craft, dialogue craft, editorial diagnostics, and so on) is useful for reasoning about AI usage and coverage, but it is an interpretive layer. It annotates the repo-native layer; it does not replace it.
3. **Directness is earned through audit, not declared through naming.** A file called "pack" is not automatically rich substrate. A directory labeled "library" is not automatically a retrievable resource. Classification reflects observed content characteristics.
4. **Wrappers are not depth.** Runtime bundles, registries, and search indexes deliver or reduce deeper content. They are not the substrate. They are counted and classified separately.
5. **Hidden depth exists in extraction lanes.** Genuine source depth may live in `Source Material/Working/agent_*` and similar extraction infrastructure, even when the reduced runtime surface presentation looks shallow. The taxonomy must name this explicitly.
6. **Provenance-only is not runtime.** Preserved raw uploads, preprocessing archives, and handoff documentation serve traceability only. They do not feed AI operations at runtime.
7. **Staged corpus is not runtime substrate.** LitBank manifests, work rows, pilot samples, and deferred derived-signal scaffolding are staged for future promotion. They are not current runtime substrate.
8. **Unresolved traces are recorded, not lost.** When a file cannot be cleanly classified, it is recorded in the ledger's unresolved-trace section with observed evidence, not silently dropped.
9. **Architecture scores are judgments.** Directness, usefulness, and confidence scores in the ledgers are architect-maintained judgments supported by evidence, not raw computed facts. They are honest and revisable.

## 3. The Two-Layer Architecture Model

NovelWriter's source material is classified in two layers. The layers do not compete; they coexist.

### 3.1 Layer A: Repo-Native Source Taxonomy (authoritative primary)

Layer A is the primary inventory axis. It classifies by what actually exists in the repository. Every file, directory, or promoted content layer that bears on AI operation families has exactly one Layer A assignment (a bucket and a sub-bucket, where sub-buckets are defined repo-natively).

Layer A is organized into eight top-level buckets: A through H. Within each bucket, sub-buckets are defined by repository structure: by directory, by file, by promoted canonical path, or by extraction-lane family. Sub-bucket identity is tied to the repository, not to a conceptual grouping.

Layer A answers the question: **what material is actually there?**

### 3.2 Layer B: Conceptual and Functional Overlay (secondary)

Layer B is a set of overlay tags applied to Layer A entries. Overlay tags group repo-native sources into craft-category and functional-role categories: scene craft, character craft, dialogue and voice craft, description and setting support, pacing and rhythm support, editorial diagnostics, revision and repair support, structural and planning support, composition controls, provenance-only and traceability support, wrapper and delivery infrastructure.

A single Layer A entry may carry multiple overlay tags. An overlay tag may span many Layer A entries. The overlay is many-to-many.

Layer B answers the question: **what role does this material play in product and AI use?**

### 3.3 Why two layers

The first-pass draft of this canon used conceptual grouping as the primary axis and tried to enumerate sub-buckets like "Scene Craft Pack" as though they were repo entities. They are not. The actual repo entities are files and directories with their own identities, some of which carry scene-craft content, some of which carry character-craft content, and some of which mix. Collapsing the repo's actual structure into conceptual bins produces classification that looks clean but cannot be honestly populated and cannot be kept truthful as the repo evolves.

The two-layer model fixes this:

- The ledger is populated from repository scans against Layer A. Codex and auditors identify files and directories as they actually are.
- Overlay tags are applied on top. A fiction-bundle pack file that contains scene craft and pacing material gets both overlay tags.
- Queries like "what feeds Family 5 Insert-and-Adapt for environmental description" are answered by joining Layer A entries with Layer B tags, not by pretending there is a single repo entity called "description and setting support."

### 3.4 Layer authority

When Layer A and Layer B appear to conflict, Layer A wins. The repository is the source of truth about what exists. The overlay is the source of truth about what it is used for.

### 3.5 Layer A is the authoritative inventory axis in the ledgers

Both ledgers under `docs/architecture/ledgers/` are Layer A first. Every inventory entry has a repo-native sub-bucket identity. Overlay tags appear as a `conceptual_overlay_tags` field on each entry, not as a separate sub-bucket structure.

## 4. Layer A: Bucket Overview

Eight top-level buckets.

| Code | Bucket | Scope |
|---|---|---|
| A | Canonical Composition Controls | Templates, structure models, heuristics, craft ontology, planning templates, source index. Primarily control and scaffolding content. |
| B | Canonical Editorial Knowledge Packs | The fiction editorial bundle (and any other canonical pack bundles subsequently promoted) as they exist in the repository. Sub-buckets are per-file. |
| C | Legacy Editorial Library Packs | The pre-existing `libraries/editorial_packs/` tree: diction, scene lexicon, voice, phrase pattern, editorial rule, narrative graph. Sub-buckets are per-pack-directory. |
| D | Genre/Style/Repair Libraries | `libraries/genre_bundles/`, `libraries/style_presets/`, `libraries/repair_precedents/`. Sub-buckets are per-library-directory. |
| E | Provenance and Raw Inputs | `content/10_provenance/`, preserved raw uploads, preprocessing bundles, handoff archives. Traceability-only. |
| F | Working Extraction Lanes | `Source Material/Working/agent_*` and related extraction infrastructure. Hidden source depth may reside here. Sub-buckets are per-lane-family. |
| G | Corpus-Stage Material | `content/30_corpus/` LitBank manifests, work rows, pilot samples, derived-signal scaffolding, audit artifacts. Staged; not runtime. |
| H | Runtime Delivery Wrappers and Indexes | `content/40_runtime/` surface bundles, registries, search indexes. Delivery layers, not content depth. |

These eight buckets are the full set. Any file in the repository that bears on AI source material, pack content, or governed substrate belongs to exactly one bucket. Files that are clearly out of scope (application code, infrastructure, tests, unrelated documentation) are not classified in this taxonomy.

### 4.1 Relationship between Bucket F and Bucket H

Bucket F covers extraction infrastructure that produces content. Bucket H covers runtime delivery artifacts that consume and reduce content. Bucket F is upstream of Bucket H in the content pipeline. Bucket F may contain hidden depth; Bucket H contains wrappers over depth that lives elsewhere.

This distinction matters because the repository contains cases where the visible runtime artifact (a surface bundle) is thin, while the extraction lane that produced the underlying canonical asset is rich. Treating only Bucket H as the substrate would understate actual coverage; treating Bucket H as depth would overstate it. Both errors are specific failure modes the two-layer model prevents.

## 5. Bucket A: Canonical Composition Controls

### 5.1 Scope

Bucket A contains governed assets that define structural and procedural control for composition, planning, and drafting. These assets tell the system how to organize and constrain work; they do not by themselves contain rich expressive prose substrate, except where craft-ontology entries or heuristic entries contain substantive descriptive text.

### 5.2 Repo-native sub-buckets

Sub-buckets in Bucket A correspond to the promoted canonical asset families under `content/20_canonical_assets/`.

- **A.1 Blueprint section templates.** `content/20_canonical_assets/templates/blueprint_sections/`. One entry per template file. Per-file enumeration by Codex at audit time.
- **A.2 Planning templates.** `content/20_canonical_assets/templates/planning_templates/`. One entry per template file.
- **A.3 Structure models.** `content/20_canonical_assets/structure_models/core/`. One entry per structure model file (for example, save-the-cat, four-act, three-act, hero-journey, others as present).
- **A.4 Writing heuristics.** `content/20_canonical_assets/heuristics/writing/`. One entry per heuristic file or heuristic family.
- **A.5 Craft ontology.** `content/20_canonical_assets/resources/craft_ontology/`. One entry per ontology file.
- **A.6 Source index / source map.** `content/20_canonical_assets/source_index/core/`. One entry per index file.

Sub-bucket identity is by file or by cohesive file family within the directory. Codex populates actual file identities in the ledger at audit time.

### 5.3 Expected overlay tags

Typical Layer B overlay tags for Bucket A entries include: `composition-controls`, `structural-and-planning-support`. Craft ontology entries often carry craft-category overlay tags (`scene-craft`, `character-craft`, etc.) when their content covers those categories. Heuristics entries may carry `editorial-diagnostics` or craft-category tags depending on content.

### 5.4 Typical substantive depth types

Most Bucket A entries are `abstraction-control` (templates, indexes) or `semi-structured` (structure models, heuristics, ontology). Bucket A is not the repository's rich expressive prose substrate. Its value is in shaping prompt construction, planning surfaces, and structural constraints.

### 5.5 AI usage role

Bucket A entries typically serve as prompt-shaping context, validation constraints, option constraints, and scaffolds for Family 1 (Planning Acceleration). They are not the primary retrieval source for Families 2, 3, 4, or 5. Exact per-sub-bucket eligibility is recorded in the AI Usage Coverage Ledger.

## 6. Bucket B: Canonical Editorial Knowledge Packs

### 6.1 Scope

Bucket B is the governed pack content promoted into `content/20_canonical_assets/editorial_packs/`. At the time of this canon, the promoted content is the fiction editorial bundle. Future promotions (additional canonical bundles) extend this bucket.

### 6.2 Repo-native sub-buckets (per-file)

Sub-buckets in Bucket B are defined **per-file**, not per-craft-category. Each file in the promoted pack bundle is its own sub-bucket and its own ledger entry. The file retains its real identity.

For the fiction bundle specifically, this means one sub-bucket per file under `content/20_canonical_assets/editorial_packs/fiction_bundle/`. Codex enumerates the actual files and records their real filenames in the ledger at audit time.

A single file typically contains multiple entries (for example, a dozen scene-craft entries, several pacing entries, and a handful of diagnostic entries within one file). The file is the sub-bucket; the entries inside it are recorded in the entry counts.

### 6.3 Overlay tags are applied per file

Conceptual overlay tags (`scene-craft`, `character-craft`, `dialogue-and-voice-craft`, `description-and-setting-support`, `pacing-and-rhythm-support`, `editorial-diagnostics`, `revision-and-repair-support`, others) are applied as tags on each Layer A per-file entry. A single file typically carries multiple overlay tags because pack files commonly span more than one craft category.

This is the core correction from the first-pass draft: the canon does not prescribe conceptual sub-bucket names (no "Scene Craft Pack" as a canonical sub-bucket); the canon prescribes per-file sub-buckets with overlay tags.

### 6.4 Substantive depth types

Bucket B is the repository's richest candidate substrate layer. Depending on file content, entries may be classified as `rich-direct`, `semi-structured`, `diagnostic-rule`, or mixed. The final classification for each file is determined by Codex audit against doc 16 Section 15 directness criteria.

The canon does not assert in advance that any particular Bucket B file is rich-direct. It asserts that Bucket B is where the genuine substrate, if any, currently lives, and that classification is earned through evidence.

### 6.5 Visibility

Per the content pipeline rules, Bucket B content is tagged hidden runtime support. Pack file bodies are not surfaced as writer-facing browsable content. Only labels, summaries, status, and metadata appear in reference panels. This visibility policy does not diminish substrate value where it exists; it governs surfacing.

### 6.6 AI usage role

Bucket B entries with rich-direct or semi-structured depth are primary-substrate candidates for Families 2, 3, 4, 5, 7, and diagnostic-rubric candidates for Family 6, depending on overlay tags and depth. Exact per-sub-bucket (per-file) eligibility is recorded in the AI Usage Coverage Ledger after Codex audit.

## 7. Bucket C: Legacy Editorial Library Packs

### 7.1 Scope

Bucket C contains the pre-existing `libraries/editorial_packs/` tree. These packs existed before the phase-one canonical editorial bundle promotion and have heterogeneous characteristics.

### 7.2 Repo-native sub-buckets (per-pack-directory)

Sub-buckets in Bucket C are defined per-pack-directory. Codex enumerates and records actual contents at audit time.

- **C.1 Diction pack.** `libraries/editorial_packs/diction_pack/`.
- **C.2 Scene lexicon pack.** `libraries/editorial_packs/scene_lexicon_pack/`.
- **C.3 Voice pack.** `libraries/editorial_packs/voice_pack/`.
- **C.4 Phrase pattern pack.** `libraries/editorial_packs/phrase_pattern_pack/`.
- **C.5 Editorial rule pack.** `libraries/editorial_packs/editorial_rule_pack/`.
- **C.6 Narrative graph pack.** `libraries/editorial_packs/narrative_graph/`.

### 7.3 Substantive depth expectations

Prior audits (see `docs/editorial/ASSET_INVENTORY.md` and related notes) indicate that Bucket C is dominated by `abstraction-control` and `diagnostic-rule` content. Specifically:

- **Named packs are not necessarily rich vocabulary or prose banks.** Despite names such as "diction pack" or "voice pack", these are primarily profile-and-parameter scaffolds, not large exemplar libraries. The canon does not inflate them to rich-direct status without evidence.
- **Some packs are primarily diagnostic.** Editorial rule pack, phrase pattern pack, and portions of scene lexicon pack are rule and evaluation substrate, primarily useful for Family 6 (Audit-and-Diagnose).
- **Narrative graph is a metadata-style interaction motif library.** Primarily `abstraction-control` with `diagnostic-rule` characteristics.

Codex confirms or adjusts these expectations against actual file contents at audit time.

### 7.4 Overlay tags

Typical overlay tags on Bucket C entries: `composition-controls` (for profile and parameter packs), `editorial-diagnostics` (for rule and lexicon packs), `revision-and-repair-support` (for editorial rule pack), `dialogue-and-voice-craft` (for voice pack where it carries voice-profile content), `description-and-setting-support` (limited), and others as evidence supports.

### 7.5 AI usage role

Bucket C entries most commonly serve as target-profile sources for Family 4 (Align-and-Rewrite), diagnostic-rubric sources for Family 6, and prompt-shaping context for Families 2 and 3. Primary-substrate eligibility is limited and must be evidence-supported.

## 8. Bucket D: Genre, Style, and Repair Libraries

### 8.1 Scope

Bucket D contains constraint and target-profile libraries.

### 8.2 Repo-native sub-buckets

- **D.1 Genre bundles.** `libraries/genre_bundles/`. Per-file entries.
- **D.2 Style presets.** `libraries/style_presets/`. Per-file entries.
- **D.3 Repair precedents.** `libraries/repair_precedents/`. Per-file or per-entry as applicable.

### 8.3 Substantive depth expectations

Bucket D is dominated by `abstraction-control` and `semi-structured` content. Genre bundles and style presets are template-shallow as expressive substrate but machine-usable as constraint and target profiles. Repair precedents are currently seed-only per prior audits; they are `diagnostic-rule` with limited content depth at present.

### 8.4 Overlay tags

Typical overlay tags: `composition-controls`, `editorial-diagnostics`, `revision-and-repair-support`. Genre bundles may also carry `structural-and-planning-support` where they include beat or structure cues.

### 8.5 AI usage role

Primarily target-profile for Family 4, constraint context for Families 2, 3, 7, diagnostic-rubric for Family 6, and option-constraint for Family 7.

## 9. Bucket E: Provenance and Raw Inputs

### 9.1 Scope

Bucket E contains traceability-only material.

### 9.2 Repo-native sub-buckets

- **E.1 Raw uploaded bundles.** Preserved archives under `content/10_provenance/` and `Source Material/Working/raw/`. Codex enumerates actual archive files.
- **E.2 Preprocessing bundles.** Preserved preprocessing archives (for example, any retained `novelwriter_preprocessing_bundle_*.zip`).
- **E.3 Editorial seed bundles.** Pre-ingestion seed bundles preserved under provenance paths.
- **E.4 Handoff and schema documentation (provenance copies).** Source-to-surface mapping evidence and schema-handoff docs preserved for traceability.

### 9.3 Substantive depth types

All Bucket E entries are `provenance-only`. They are not runtime content.

### 9.4 Overlay tags

Bucket E entries carry the overlay tag `provenance-only-traceability-support`. They do not carry craft-category overlay tags, because they are not used for AI operation family substrate.

### 9.5 AI usage role

None. No AI operation family is eligible to use Bucket E content as runtime substrate. Role in the ledger is recorded as `not-eligible` for all families.

## 10. Bucket F: Working Extraction Lanes

### 10.1 Scope

Bucket F covers the repository's active extraction and production infrastructure. This is where hidden source depth may reside.

### 10.2 Repo-native sub-buckets

Sub-buckets in Bucket F are per-lane or per-lane-family. Codex enumerates actual lanes at audit time. Typical lanes include:

- **F.1 Working raw and staging areas.** `Source Material/Working/raw/` (raw inputs for extraction), `Source Material/Working/staging/` (if present), and equivalent staging paths.
- **F.2 Agent extraction lanes.** `Source Material/Working/agent_*` directories. Each agent lane is its own sub-bucket entry. These lanes often produce the canonical assets that land in Bucket A, B, or elsewhere.
- **F.3 Working schemas, validators, and build artifacts.** Schema definitions and validator code local to extraction lanes; intermediate outputs produced during `novelwriter build-content` runs that are retained in the repository.

### 10.3 Hidden depth

Bucket F is the bucket where the repository may hold **richer source material than is visible through simplified library names or runtime bundles**. Extraction lanes can contain source excerpts, extracted passages, intermediate normalization forms, and other material that has not yet been promoted to a canonical path.

The canon calls this out explicitly: a thin Bucket H surface bundle does not imply thin substrate; the substrate may live in Bucket F.

### 10.4 Substantive depth types

Mixed. Extraction lanes may contain `rich-direct`, `semi-structured`, `runtime-wrapper`, `provenance-only`, or `staged-corpus` content depending on the lane. Codex classifies each sub-bucket entry individually, with attention to whether a lane contains genuine source depth pending promotion.

### 10.5 Overlay tags

Bucket F entries carry the overlay tag `wrapper-and-delivery-infrastructure` when they are pure infrastructure, and craft-category overlay tags when they contain substantive content (for example, `scene-craft` on an agent lane that is extracting scene-craft material into a promoted canonical asset).

### 10.6 AI usage role

Bucket F entries are typically not consumed directly by AI operation families at runtime. They are the upstream producers of the canonical assets that Families 2 through 7 consume. A lane may be recorded as a `source_of_depth_for` reference to a Bucket A, B, C, or D entry to document provenance of content depth.

### 10.7 Classification hazard

A recurring repository failure mode is treating a working-lane output (for example, an intermediate pack entry in an agent lane's output directory) as though it were already canonical. The ledger enforces the distinction: a file is Bucket F unless and until it has been promoted into a canonical path in another bucket.

## 11. Bucket G: Corpus-Stage Material

### 11.1 Scope

Bucket G contains staged corpus material under `content/30_corpus/`. Per the content pipeline doc, this material is preserved for future promotion but is not surfaced in any runtime UI in phase one.

### 11.2 Repo-native sub-buckets

- **G.1 Corpus manifests.** `content/30_corpus/manifests/`.
- **G.2 Work manifest rows.** `content/30_corpus/normalized/litbank/work_manifest_rows/` (and equivalent for other corpora if added).
- **G.3 Pilot entity samples.** `content/30_corpus/normalized/litbank/pilot_samples/`.
- **G.4 Work indexes.** `content/30_corpus/work_indexes/`.
- **G.5 Derived signal scaffolding.** `content/30_corpus/derived_signals/`.
- **G.6 Ingest audit.** `content/30_corpus/audit/`.

### 11.3 Substantive depth types

All Bucket G entries are `staged-corpus` at present. Individual entries may be `runtime-wrapper` (indexes, registries) or `provenance-only` (audit artifacts) as appropriate.

### 11.4 Overlay tags

Bucket G entries carry the overlay tag `staged-corpus-pending-promotion`. No craft-category overlay tags at phase one, because no Bucket G content is runtime substrate.

### 11.5 AI usage role

None in phase one. Promotion of any Bucket G content to runtime substrate requires canon amendment or an explicit roadmap promotion decision.

## 12. Bucket H: Runtime Delivery Wrappers and Indexes

### 12.1 Scope

Bucket H covers runtime delivery artifacts: surface bundles, registries, and search indexes produced by the content pipeline to serve the app.

### 12.2 Repo-native sub-buckets

- **H.1 Surface bundles.** `content/40_runtime/surface_bundles/blueprint/bundle.json`, `content/40_runtime/surface_bundles/guided_workflow/bundle.json`, `content/40_runtime/surface_bundles/planning_studio/bundle.json`, `content/40_runtime/surface_bundles/writing_studio/bundle.json`, `content/40_runtime/surface_bundles/reference_panels/bundle.json`, and any other surface bundles added subsequently. One sub-bucket entry per bundle.
- **H.2 Registries.** `content/40_runtime/registries/asset_registry.json`, `content/40_runtime/registries/runtime_bundle_registry.json`. One sub-bucket entry per registry.
- **H.3 Search indexes.** `content/40_runtime/search_indexes/surface_search_index.json`, and any other search indexes added.

### 12.3 Substantive depth types

All Bucket H entries are `runtime-wrapper`. They reference, summarize, or route content that lives in Bucket A, B, or elsewhere. They are not themselves substrate.

### 12.4 Overlay tags

Bucket H entries carry the overlay tag `wrapper-and-delivery-infrastructure`. They do not carry craft-category overlay tags, because they are not substrate.

### 12.5 AI usage role

Bucket H is **not eligible as primary substrate, diagnostic-rubric source, or target-profile source for any AI operation family**. Its role is delivery: it routes or reduces content from other buckets to runtime consumers. Treating a Bucket H entry as substrate is the wrapper-vs-substance error, and the ledger enforces the distinction.

### 12.6 Classification hazard

A recurring repository failure mode is treating a surface bundle as the substrate it references. For example, the Writing Studio surface bundle contains compact references to heuristics that exist in full in Bucket A; the bundle is not the heuristics, the bundle is the delivery layer. The ledger records this by:

- assigning the surface bundle a Bucket H sub-bucket identity
- counting it under `wrapper_only_count`
- classifying its depth as `runtime-wrapper`
- marking it `not-eligible` for primary-substrate role in the coverage ledger

The Bucket A heuristic that it references is separately recorded in the ledger and carries the substantive classification.

## 13. Layer B: Conceptual Overlay Tags

### 13.1 Canonical overlay tag inventory

The canonical overlay tag inventory is as follows. These tags are applied to Layer A entries in the Source Material Inventory Ledger's `conceptual_overlay_tags` field. A Layer A entry may carry zero, one, or many overlay tags.

Craft-category tags:
- `scene-craft`
- `character-craft`
- `dialogue-and-voice-craft`
- `description-and-setting-support`
- `pacing-and-rhythm-support`

Functional-role tags:
- `editorial-diagnostics`
- `revision-and-repair-support`
- `structural-and-planning-support`
- `composition-controls`
- `provenance-only-traceability-support`
- `wrapper-and-delivery-infrastructure`
- `staged-corpus-pending-promotion`

This list is the full canonical set. New overlay tags require canon amendment.

### 13.2 Tag application rules

1. Tags are applied to repo-native Layer A entries, not to hypothetical conceptual groupings.
2. A single entry may carry multiple craft-category tags when its content spans categories (for example, a pack file that contains both scene-craft and pacing-and-rhythm content).
3. Functional-role tags are generally exclusive to each other on a given entry (an entry is rarely both `composition-controls` and `provenance-only-traceability-support`), but exceptions are permitted when evidence supports.
4. An entry with functional-role tag `wrapper-and-delivery-infrastructure` does not carry craft-category tags.
5. An entry with functional-role tag `provenance-only-traceability-support` does not carry craft-category tags.
6. An entry with functional-role tag `staged-corpus-pending-promotion` does not carry craft-category tags at phase one.

### 13.3 Tag semantics (brief)

- **scene-craft**: content about scene construction, scene pressure, scene shape, scene turn, scene vs sequel.
- **character-craft**: content about character voice, motivation, wants and needs, contradiction, change.
- **dialogue-and-voice-craft**: content about dialogue function, subtext, pacing of dialogue, dialogue tags, voice profiles.
- **description-and-setting-support**: content about environmental description, sensory specificity, setting as pressure, description pacing.
- **pacing-and-rhythm-support**: content about scene rhythm, chapter rhythm, paragraph rhythm, sentence rhythm.
- **editorial-diagnostics**: content that provides rules, rubrics, failure signatures, or evaluation criteria for reading and assessing prose.
- **revision-and-repair-support**: content that provides priorities, triage rules, repair precedents, non-regression patterns, or revision sequencing guidance.
- **structural-and-planning-support**: content that shapes story structure, beat sequencing, chapter spine, planning decomposition.
- **composition-controls**: content that parameterizes, scaffolds, profiles, or controls composition and transformation without itself being prose substrate.
- **provenance-only-traceability-support**: traceability material only.
- **wrapper-and-delivery-infrastructure**: runtime bundles, registries, search indexes, build artifacts.
- **staged-corpus-pending-promotion**: corpus-stage material not yet promoted to runtime.

### 13.4 The overlay enables craft-category coverage queries

Layer B exists so that questions of the form "what feeds Family 5 Insert-and-Adapt for environmental description" or "what diagnostic rubrics cover character craft failure patterns" can be answered by querying the Layer A ledger for entries carrying the relevant overlay tags. The overlay does not replace Layer A; it makes Layer A queryable by concept.

## 14. Substantive Depth Types

Every Layer A entry carries a `substantive_depth_type` classification. This field is the honest reading of what the entry actually contains.

Canonical values:

1. **rich-direct.** The entry contains substantive prose, craft exposition, or retrievable text usable as direct AI retrieval substrate. Example: a fiction bundle file whose entries carry descriptive craft content with illustrative passages.
2. **semi-structured.** The entry combines structural metadata with substantive descriptive text, usable primarily as prompt-shaping context and secondarily as partial substrate. Example: structure model beat descriptions, craft ontology definitions.
3. **abstraction-control.** The entry defines parameters, profiles, scaffolds, or control structures without substantive prose. Example: a Blueprint section template, a diction-profile scaffold.
4. **diagnostic-rule.** The entry defines rules, rubrics, failure signatures, or evaluation criteria. Example: editorial rule pack entries, scene QC rubrics.
5. **runtime-wrapper.** The entry is a runtime-facing summary, registry, search index, or delivery bundle that references content without carrying it. Example: a surface bundle file.
6. **provenance-only.** The entry is preserved for traceability and is not used at runtime. Example: a preserved raw upload archive.
7. **staged-corpus.** The entry is corpus-stage material not promoted to runtime. Example: a LitBank manifest row.
8. **hidden-extraction-depth.** The entry lives in an extraction lane (Bucket F) and contains substantive source depth pending promotion. This classification exists to make hidden depth explicit.

### 14.1 Mixed depth

A sub-bucket may contain entries of multiple depth types. The ledger records the `dominant_substantive_depth_type` plus any observed secondary types and counts per type.

### 14.2 Depth is observed, not assumed

Codex and auditors classify depth based on observed content. Filenames, directory names, and prior documentation are evidence but not conclusive. The ledger notes field records the basis for the classification.

## 15. Directness Classification

`directness_class` is a coarser-grained classification used for AI operation eligibility reasoning. It is related to `substantive_depth_type` but expresses the specific question "how directly does this entry feed AI prose operations?"

### 15.1 Canonical directness values

1. **direct-substrate.** Usable as retrieval source for AI composition, insertion, or rewrite. Corresponds to `rich-direct` depth and some `semi-structured` depth with sufficient prose content.
2. **semi-direct.** Usable as prompt-shaping context or partial substrate for adaptation. Corresponds to most `semi-structured` depth.
3. **indirect-control.** Parameters, profiles, scaffolds, or control structures that shape AI behavior without providing prose substrate. Corresponds to `abstraction-control` depth.
4. **diagnostic.** Rules, rubrics, evaluation criteria. Corresponds to `diagnostic-rule` depth.
5. **delivery-only.** Runtime wrappers and indexes. Corresponds to `runtime-wrapper` depth.
6. **non-runtime.** Not usable at runtime (corresponds to `provenance-only`, `staged-corpus`).
7. **hidden-pending.** `hidden-extraction-depth` that has not yet been promoted to a directly-usable path.

### 15.2 Directness classification rule

Classification follows the observed content evidence. The ledger's notes field records the specific characteristics (presence of substantive prose, presence of rules, presence of parameters) that support the assignment.

## 16. Runtime Readiness Classification

`runtime_readiness` describes whether the entry is currently wired into runtime behavior.

### 16.1 Canonical runtime readiness values

1. **live.** Wired into runtime through a specific documented integration (for example, loaded through `GovernedContentProvider` into a surface bundle and consumed by the corresponding page).
2. **ready-not-wired.** Present in the repository with adequate structure to serve a runtime purpose, but no runtime integration is currently in place.
3. **partial-readiness.** Some entries in the sub-bucket are runtime-ready; others require normalization or classification.
4. **not-ready.** Present but not runtime-suitable in current form (needs normalization, ingestion, or promotion).
5. **not-applicable.** Not intended for runtime use.

### 16.2 Runtime readiness evidence

Cross-referenced against the content pipeline doc's live-integration section, the app's direct-file loading paths, presence or absence of governed runtime bundles, and presence or absence of validation and loader code.

## 17. Surface Visibility

`surface_visibility` describes how, if at all, the entry surfaces to the writer.

Canonical values:

1. **writer-visible-primary.** The entry appears as primary writer-facing content (for example, Blueprint template field labels).
2. **writer-visible-reference.** The entry appears as reference material in a writer-facing surface (for example, compact writing cues in Writing Studio reference pane).
3. **hidden-runtime-support.** Consumed by the app at runtime but not surfaced directly to the writer (for example, fiction bundle entries used in prompt construction).
4. **internal-infrastructure.** Not consumed at runtime; used only for infrastructure, build, or audit purposes.
5. **provenance-archive.** Preserved for traceability only.
6. **staged.** Not yet surfaced.

## 18. Governance Status

`governance_status` reflects the governance classification per the Governance State Model and the content pipeline visibility rules.

Canonical values:

1. **canonical.** Promoted into `content/20_canonical_assets/` under a governed family.
2. **legacy-in-place.** Exists in legacy repository locations, consumed by the app directly without canonical promotion.
3. **provenance-preserved.** Preserved under provenance; not promoted.
4. **staged.** Under `content/30_corpus/` or other staging path; not promoted.
5. **runtime-delivery.** Under `content/40_runtime/`; a delivery artifact, not substrate.
6. **infrastructure.** Extraction or build infrastructure.
7. **deferred.** Canon-defined but not yet populated.
8. **unresolved.** Classification pending.

## 19. Provenance Confidence

`provenance_confidence` records the traceability quality for the sub-bucket.

Integer 0-5 scale. Definitions in Section 22 (Scores Block Definitions).

## 20. Counts Block Definitions

Every Layer A sub-bucket entry in the Source Material Inventory Ledger carries a `counts` block. The canonical count fields are defined here.

### 20.1 File-level counts

- **file_count.** Number of files in the sub-bucket's repo path or paths.
- **entry_count.** Number of semantic entries within the sub-bucket. An entry is typically one JSON envelope object, one pack entry, one manifest row, or one asset. May exceed file_count when files contain multiple entries.
- **variant_count.** Number of variants or parameter variations within a given entry class. Applicable mostly to parameter-profile packs (diction, voice, style presets) where a single entry may have multiple variants.
- **family_count.** Number of cohesive families or groupings within the sub-bucket, if the sub-bucket is itself a heterogeneous grouping.
- **domain_count.** Number of domain or topic coverage areas represented in the sub-bucket (for example, a genre bundle directory covers N distinct genres; domain_count would be N).

### 20.2 Classification-derived counts

- **promoted_canonical_count.** Count of entries currently at a canonical path under `content/20_canonical_assets/`.
- **staged_only_count.** Count of entries staged under `content/30_corpus/` or other staging paths without promotion.
- **wrapper_only_count.** Count of entries classified as `runtime-wrapper` (Bucket H or equivalent). These are excluded from substrate counts.
- **provenance_only_count.** Count of entries classified as `provenance-only`. Excluded from substrate counts.
- **direct_runtime_eligible_count.** Count of entries that are both `direct-substrate` or `semi-direct` in directness and `live` or `ready-not-wired` in runtime readiness. This is the honest count of substrate the AI operation families can draw on now or with wiring.
- **unresolved_trace_count.** Count of files or directories observed in the sub-bucket's path that could not be cleanly classified and are recorded in the ledger's unresolved_traces section.

### 20.3 Counting rules

1. Counts are computed from actual repository state at audit time, not from prior ledger values.
2. Wrapper entries are counted under `wrapper_only_count` and are never included in substrate-related counts.
3. Provenance entries are counted under `provenance_only_count` and never in substrate counts.
4. Unresolved traces are counted separately and always recorded in the unresolved_traces list.
5. A file that contains multiple entries may contribute to `file_count` as 1 and to `entry_count` as many.

## 21. Architecture Scores Block

Every Layer A sub-bucket entry in the Source Material Inventory Ledger carries an `architecture_scores` block. Scores are architect-maintained judgments supported by observed evidence, not raw computed facts.

### 21.1 Score fields

- **directness_score.** 0-5. How directly the sub-bucket feeds AI prose operations.
- **runtime_readiness_score.** 0-5. How wired into runtime the sub-bucket is.
- **provenance_quality_score.** 0-5. How well-traced the sub-bucket's origins are.
- **governance_confidence_score.** 0-5. How cleanly classified, statused, and governed the sub-bucket is.
- **composition_usefulness_score.** 0-5. Usefulness for Families 2 and 3 (Chapter Composition and Refresh).
- **diagnostic_usefulness_score.** 0-5. Usefulness for Family 6 (Audit-and-Diagnose).
- **flow_through_usefulness_score.** 0-5. Usefulness for Family 3 specifically (Chapter Refresh / Flow Through).

### 21.2 Score definitions

All scores are 0-5 integers. Higher is better.

**5**: strong, well-evidenced, clearly applicable.
**4**: substantive and applicable with minor caveats.
**3**: partial applicability or partial evidence; serviceable.
**2**: limited applicability or evidence.
**1**: marginal; present but of low utility in this dimension.
**0**: not applicable or absent in this dimension (for example, `composition_usefulness_score: 0` for a provenance-only entry).

### 21.3 Score evidence

Every score assignment must be supported by a citation in the entry's `notes` field describing the observed content characteristics that support the score. Codex and auditors may revise scores; revisions must also be evidence-supported.

### 21.4 Scores are judgments

These scores are explicitly architecture judgments. They are not algorithmically derived, not computed from counts, and not automatable in a meaningful sense. They may be revisited as understanding improves. The ledger format accommodates score revision with audit-trail retention.

## 22. AI Usage Mapping

Every Layer A sub-bucket maps to the AI operation families that may use it, recorded in the AI Usage Coverage Ledger.

### 22.1 Role specifiers

Per doc 15 and this doc:

1. **primary-substrate.** The sub-bucket is a primary retrieval source for the family.
2. **prompt-shaping-context.** The sub-bucket informs prompt construction.
3. **target-profile.** The sub-bucket defines a rewrite or composition target.
4. **diagnostic-rubric.** The sub-bucket defines evaluation criteria or failure signatures.
5. **validation-constraint.** The sub-bucket provides constraints that composed or rewritten content must satisfy.
6. **option-constraint.** The sub-bucket constrains the option space for generated options.
7. **source-of-depth-for.** The sub-bucket is an extraction lane or upstream producer of depth that lives in another sub-bucket. Used primarily for Bucket F entries to document provenance of canonical content depth.
8. **not-eligible.** The sub-bucket is explicitly not eligible for this family.

### 22.2 Eligibility rules

Eligibility rules follow directness and family semantics:

- **Families 2, 3** may use `direct-substrate` or `semi-direct` entries as primary-substrate; `indirect-control` or `diagnostic` entries as prompt-shaping-context or validation-constraint. `delivery-only` and `non-runtime` entries are `not-eligible`.
- **Family 4** may use `direct-substrate` or `semi-direct` as primary-substrate, `indirect-control` as target-profile, `diagnostic` for post-rewrite validation.
- **Family 5** must use `direct-substrate` or `semi-direct` as primary-substrate; `indirect-control` alone produces freeform rescue output (per doc 15 Section 7).
- **Family 6** primarily uses `diagnostic` entries as diagnostic-rubric, with `direct-substrate` and `semi-direct` as reference context.
- **Family 7** uses `direct-substrate` and `semi-direct` as primary-substrate; `indirect-control` and `diagnostic` as option-constraint.
- **Family 1** uses `indirect-control` and `semi-direct` as scaffolds and context; `direct-substrate` as reference.

### 22.3 Prohibited or non-primary usage

Some sub-buckets are explicitly disqualified from certain roles. The ledger records this under `prohibited_or_nonprimary_usage`. Examples:

- Bucket H (runtime wrappers) is `not-eligible` as primary-substrate, diagnostic-rubric, or target-profile for every family.
- Bucket E (provenance-only) is `not-eligible` for every family.
- Bucket G (staged-corpus) is `not-eligible` for every family at phase one.
- Named packs that are `abstraction-control` in depth are `not-eligible` as primary-substrate for Family 5 specifically, because Family 5 requires prose substrate.

## 23. Wrapper vs Substantive Content Rule

A recurring classification failure in the repository is treating a runtime wrapper over substantive content as though it were itself substantive. This rule prevents that.

### 23.1 Definition of wrapper content

Content is classified as `runtime-wrapper` depth when all of the following hold:

1. It is under `content/40_runtime/`, a `surface_bundles/*/bundle.json`, a registry file, a search index, or any other compact runtime-facing artifact.
2. Its content consists primarily of references, identifiers, summaries, labels, or metadata over content that exists elsewhere.
3. It does not itself contain substantive prose, rules, or parameters.

### 23.2 Counting and classification consequences

- Wrapper entries belong to Bucket H.
- Wrapper entries are counted under `wrapper_only_count`.
- Wrapper entries do not contribute to `direct_runtime_eligible_count`.
- Wrapper entries are `not-eligible` for primary-substrate, diagnostic-rubric, or target-profile roles.
- Wrapper entries' presence does not confer substantive content status on the underlying referenced content; that content is separately classified in its own bucket.

### 23.3 Enforcement

Codex and any other ledger populator must distinguish wrappers from substantive content per this rule. A ledger entry that conflates a runtime wrapper with the content it references is a ledger defect and must be corrected.

## 24. Unresolved Trace Rule

Not every file in the repository cleanly fits a sub-bucket. Rather than silently dropping unresolved traces, the ledger records them.

### 24.1 Definition of unresolved trace

An unresolved trace is a file or directory observed during ledger audit that:

- exists in a content-relevant path (`content/`, `libraries/`, `Source Material/`, `agent_*`, or similar), AND
- does not cleanly match any Layer A sub-bucket, AND
- cannot be confidently classified as out-of-scope infrastructure.

### 24.2 Recording requirement

Every unresolved trace is recorded in the `unresolved_traces` section of the Source Material Inventory Ledger with:

- the file or directory path
- observed characteristics (size, structure, presence of substantive content, any header metadata)
- any candidate sub-bucket classifications considered and rejected, with reasons
- a provisional disposition (candidate-for-new-sub-bucket, candidate-for-existing-sub-bucket-pending-review, candidate-for-archive, other)
- the audit run that recorded the trace
- count of audits during which the trace has remained unresolved

### 24.3 Resolution cadence

Unresolved traces are reviewed at each ledger update. A trace that remains unresolved across three consecutive audits is escalated: either a canon amendment is required to add a sub-bucket or overlay tag, or the trace is formally archived with a disposition.

### 24.4 Codex rule

Codex may not silently skip unresolved traces. If an audit run encounters a file that does not fit, Codex must record it with the required fields. Codex may not assign arbitrary classifications to avoid recording a trace as unresolved.

## 25. The Two Ledgers

Two architecture-level ledgers persist this taxonomy. Both ledgers live under `docs/architecture/ledgers/`.

### 25.1 Source Material Inventory Ledger

**Path:** `docs/architecture/ledgers/SOURCE_MATERIAL_INVENTORY_LEDGER.yaml`

**Purpose:** the Layer A inventory of the repository, with Layer B overlay tags applied to each entry, and counts and architecture scores per sub-bucket.

**Primary fields per sub-bucket entry:**
- `primary_bucket` (A through H)
- `primary_subbucket` (repo-native identifier within the bucket)
- `repo_path_family` (actual repository path or paths)
- `source_layer_type` (canonical, legacy-in-place, provenance-preserved, staged, runtime-delivery, infrastructure, deferred, unresolved)
- `substantive_depth_type` (dominant) and `secondary_substantive_depth_types` (list, optional)
- `directness_class`
- `runtime_readiness`
- `surface_visibility`
- `governance_status`
- `provenance_confidence`
- `conceptual_overlay_tags` (list, drawn from Section 13.1)
- `allowed_ai_operation_families` (list of family codes with roles)
- `prohibited_or_nonprimary_usage` (list of family codes with reasons)
- `counts` (block per Section 20)
- `architecture_scores` (block per Section 21)
- `notes`
- `unresolved_trace_gaps` (list of unresolved trace references local to this sub-bucket)
- `last_audited` and `last_audited_by`

### 25.2 AI Usage Coverage Ledger

**Path:** `docs/architecture/ledgers/AI_USAGE_COVERAGE_LEDGER.yaml`

**Purpose:** the mapping from AI operation families to Layer A sub-buckets, with roles, readiness, overlay tag summaries, and gap flags.

**Primary fields per operation family entry:**
- `operation_family_code` and `operation_family_name`
- `pack_backed_required`, `writer_gated`, `produces_manuscript_text`
- `eligible_sub_buckets` (list, each referencing a Layer A sub-bucket by `primary_bucket` and `primary_subbucket`, with role, readiness, overlay-tag summary, substrate contribution note, and blocking flag)
- `coverage_summary` (counts of sub-buckets by role and by readiness)
- `overlay_coverage_summary` (per craft-category overlay tag, count of eligible sub-buckets covering that tag; this surfaces craft-category gaps)
- `gap_flags` (list with code, severity, rationale, first-raised audit, current status, target resolution)
- `notes`, `last_audited`, `last_audited_by`

### 25.3 Ledger authority

The ledgers are derived artifacts under this document. This document is canon; the ledgers are the populated inventory of what this canon describes. When this document and a ledger conflict, this document wins.

### 25.4 Ledger update cadence

The ledgers are updated on every material repository change that affects source material. Minor changes within stable classifications are captured in the next scheduled audit; structural changes trigger immediate ledger updates.

## 26. Coverage Gap Framework

The AI Usage Coverage Ledger records gap flags per operation family. Two kinds of gap are tracked: role gaps and overlay-coverage gaps.

### 26.1 Role gap flags

- **primary-substrate-absent.** A family has no sub-bucket with `direct-substrate` or sufficient `semi-direct` content eligible as primary-substrate.
- **diagnostic-rubric-absent.** Family 6 has no sub-bucket eligible as diagnostic-rubric with adequate depth.
- **target-profile-absent.** Family 4 has no sub-bucket eligible as target-profile.
- **flow-through-thin.** Family 3 has a flow-through-usefulness-score aggregate below the threshold set in the ledger.
- **freeform-rescue-likely.** Families 5 or 7 have freeform-rescue-likelihood aggregates above the threshold.
- **readiness-gap.** Eligible sub-buckets are not-ready or partial-readiness and block coverage.

### 26.2 Overlay-coverage gap flags

The overlay layer enables a second gap class: for a given craft-category overlay tag, is there adequate substrate coverage?

- **overlay-coverage-absent.** For an operation family and a specific overlay tag, no eligible sub-bucket carries the tag. Example: Family 5 Insert-and-Adapt for `description-and-setting-support` has no eligible sub-bucket tagged `description-and-setting-support` at `live` or `ready-not-wired`.
- **overlay-coverage-thin.** Coverage exists but is below a minimum-depth threshold.

Overlay-coverage gap flags are computed by joining Layer A entries' overlay tags against Layer B eligibility. They make craft-category gaps visible.

### 26.3 Gap flag lifecycle

Gap flags are raised by ledger audits. They are closed only by evidence of resolution (new substrate promotion, readiness wiring, threshold evaluation). Codex raises gap flags; Codex does not close them. Closure requires human review and roadmap acknowledgment.

## 27. Explicitly Rejected

This model rejects:

1. Using conceptual craft categories as primary sub-bucket identities. They are overlay tags, not Layer A sub-buckets.
2. Classifying by filename. Classification must be evidence-based.
3. Treating Bucket C packs as uniformly rich substrate.
4. Treating any Bucket H runtime wrapper as depth.
5. Treating any Bucket G staged-corpus material as runtime substrate.
6. Treating any Bucket E provenance material as available to AI operations.
7. Silently dropping unresolved traces.
8. Populating ledger entries without evidence.
9. Pretending architecture scores are computed facts rather than judgments.
10. Allowing gap flags to persist unaddressed without roadmap acknowledgment.
11. Adding new AI operation families without canon amendment.
12. Adding new overlay tags without canon amendment.
13. Collapsing Layer A and Layer B into a single taxonomy.
14. Ignoring hidden depth in Bucket F when assessing substrate coverage.
15. Counting wrapper-only or provenance-only entries in direct-runtime-eligible counts.

## 28. Open Questions

1. What thresholds for `flow-through-thin`, `freeform-rescue-likely`, and `overlay-coverage-thin` should drive gap flags? Initial proposals: flow-through-aggregate below 3.0; freeform-rescue-aggregate at or above 3.5; overlay-coverage-thin when fewer than two eligible sub-buckets carry a given craft-category tag with `direct-substrate` or `semi-direct` depth.
2. Should Bucket G promotion criteria live in this document or in a separate corpus-promotion policy doc?
3. How are future external pack additions (third-party packs, if ever permitted) classified? Under which bucket?
4. Should operation receipts in Family runtime feed back into ledger coverage statistics (for example, recurring freeform receipts on a given overlay tag signal a specific gap)?
5. How does the overlay tag system interact with future user-authored packs (if ever supported)?
6. Should Bucket F lanes carry explicit `produces_depth_for` back-references to the canonical entries they feed, to make hidden-depth provenance navigable?

Open questions are tracked in the active issues ledger when they become blocking for implementation.

## 29. Bottom Line

NovelWriter's source material is classified in two layers. Layer A is repo-native: eight buckets (A through H), sub-buckets tied to actual files, directories, and promoted paths, with each sub-bucket carrying depth type, directness class, runtime readiness, surface visibility, governance status, provenance confidence, counts, architecture scores, and notes. Layer B is a conceptual overlay of craft-category and functional-role tags applied to Layer A entries, enabling craft-category coverage queries and gap analysis without replacing the repo-native backbone.

Genuine substrate, where it exists, lives in Bucket B and (where audit evidence supports) in parts of Buckets A, C, and D. Hidden depth may live in Bucket F extraction lanes. Wrappers live in Bucket H and are not substrate. Provenance lives in Bucket E. Staged corpus lives in Bucket G. Unresolved traces are recorded, not dropped.

The ledgers under `docs/architecture/ledgers/` are the live authoritative inventory and usage map, populated from repository scan evidence, scored through architect judgment, and updated on every material change.

This is how the product doctrine in ADR 0003 becomes verifiable.
