# Editorial Asset Inventory & Classification

> **WS-8A — Asset Inventory & Classification**
>
> Canonical audit of all editorial and library assets in the NovelWriter repository,
> classified by operational readiness and runtime integration status.

---

## Classification Scheme

| Classification | Definition |
|---|---|
| **Operational** | Already wired to runtime consumers and actively used in the pipeline |
| **High-value-unused** | Have runtime consumers in code but not fully integrated into the pipeline |
| **Later-useful** | Good assets that need new consumers to be built |
| **Archive-only** | Reference material only; no runtime integration planned |

---

## Asset Families

### 1. Genre Bundles

| Item | Details |
|---|---|
| **Directory** | `libraries/genre_bundles/` |
| **Files** | 31 Markdown genre definition files + `INDEX.md` |
| **Examples** | `mystery_cozy.md`, `thriller_psychological.md`, `fantasy_epic.md`, `scifi_space_opera.md`, `romance_contemporary.md`, `horror_gothic.md` |
| **Classification** | **Operational** |
| **Runtime Consumer** | Concept generation pipeline — genre bundles feed genre-specific parameters (tropes, tone, structure) into concept scoring, spec building, and arc decomposition |

---

### 2. Style Presets

| Item | Details |
|---|---|
| **Directory** | `libraries/style_presets/` |
| **Files** | 35+ Markdown style preset files + `INDEX.md` |
| **Examples** | `genteel_precise.md`, `tense_lean.md`, `noir_gritty.md`, `epic_lyrical.md`, `cinematic_fast.md`, `deep_pov_intimate.md` |
| **Classification** | **Operational** |
| **Runtime Consumer** | Spec building and `StyleFitEvaluator` — style presets define target tone, pacing, sentence-length ranges, and diction parameters consumed by the drafting and QA stages |

---

### 3. Repair Precedents

| Item | Details |
|---|---|
| **Directory** | `libraries/repair_precedents/` |
| **Files** | `revision_precedents.json` |
| **Classification** | **Operational** |
| **Runtime Consumer** | Revision pipeline — precedent rules define repair strategies (`adjust_continuity`, `manual_review`) keyed by category and severity, used to govern automated revision behaviour |

---

### 4. Editorial Rule Pack

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/editorial_rule_pack/` |
| **Files** | `ERP-SEMANTIC-GATING-V1.json` |
| **Classification** | **High-value-unused** |
| **Runtime Consumer** | `EditorialRuleEvaluator` in `evaluation/evaluators.py` — enforces semantic fidelity gating during QA to block generic abstraction drift. Loads diagnostic questions and goal to check drafts for spec-anchor preservation. |
| **Integration Status** | Evaluator implemented in WS-8B; wired into evaluation registry. |

---

### 5. Narrative Graph

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/narrative_graph/` |
| **Files** | `NG-INTERACTION-MOTIFS-V1.json` |
| **Classification** | **High-value-unused** |
| **Runtime Consumer** | `load_narrative_graph()` in `editorial_intelligence.py` — interaction motif graph for tracking institutional memory exchanges and archive-access conflict edges. Available for narrative analysis in the Editorial Intelligence Engine. |
| **Integration Status** | Loader implemented in WS-8B; full motif-based analysis to be wired in future sprint. |

---

### 6. Voice Pack

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/voice_pack/` |
| **Files** | `VP-DIALOGUE-BEHAVIOR-AGG-V1.json` |
| **Classification** | **High-value-unused** |
| **Runtime Consumer** | Should feed into `DialogueQualityEvaluator` or `StyleConsistencyAnalyzer` to enforce dialogue behaviour stability. No loader wired yet. |
| **Integration Status** | Asset exists; needs a dedicated loader and evaluator integration. |

---

### 7. Diction Pack

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/diction_pack/` |
| **Files** | `DP-GLOBAL-DICTION-SIGNALS-V1.json` |
| **Classification** | **High-value-unused** |
| **Runtime Consumer** | Should feed into `StyleFitEvaluator` or `StyleConsistencyAnalyzer` to enforce crisp, suspense-forward diction. No loader wired yet. |
| **Integration Status** | Asset exists; needs a dedicated loader and evaluator integration. |

---

### 8. Scene Lexicon Pack

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/scene_lexicon_pack/` |
| **Files** | `SLX-GLOBAL-SCENE-SIGNALS-V1.json` |
| **Classification** | **Later-useful** |
| **Runtime Consumer** | `load_scene_lexicon()` in `scene_engine.py` — scene signal vocabulary for institutional-memory conflict beats. Available for scene generation to enrich scene variety and ground conflict in record-control stakes. |
| **Integration Status** | Loader implemented in WS-8B; full scene-generation integration needs new consumer logic in `SceneDrafter`. |

---

### 9. Phrase Pattern Pack

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/phrase_pattern_pack/` |
| **Files** | `PPP-SCENE-MOVE-AGG-V1.json` |
| **Classification** | **Later-useful** |
| **Runtime Consumer** | Scene transition pattern vocabulary for clear scene turns. Should feed into `PacingEvaluator` or a future scene-transition QA evaluator. |
| **Integration Status** | Asset exists; no loader or consumer yet. Needs integration into QA for scene-turn quality checks. |

---

### 10. Promotion Manifest

| Item | Details |
|---|---|
| **Directory** | `libraries/editorial_packs/` |
| **Files** | `promotion_manifest.json`, `README.md` |
| **Classification** | **Archive-only** |
| **Purpose** | Metadata manifest referencing the 6 editorial pack families. Used for provenance tracking and asset management, not consumed by runtime code. |

---

## Summary Matrix

| Asset Family | Classification | Runtime Consumer | Status |
|---|---|---|---|
| Genre Bundles | Operational | Concept generation, arc decomposition | ✅ Active |
| Style Presets | Operational | Spec building, StyleFitEvaluator | ✅ Active |
| Repair Precedents | Operational | Revision pipeline | ✅ Active |
| Editorial Rule Pack | High-value-unused | EditorialRuleEvaluator (QA) | 🔶 Wired in WS-8B |
| Narrative Graph | High-value-unused | editorial_intelligence.py loader | 🔶 Wired in WS-8B |
| Voice Pack | High-value-unused | DialogueQualityEvaluator (planned) | ⬜ Needs wiring |
| Diction Pack | High-value-unused | StyleFitEvaluator (planned) | ⬜ Needs wiring |
| Scene Lexicon | Later-useful | scene_engine.py loader | 🔶 Loader only |
| Phrase Pattern Pack | Later-useful | PacingEvaluator (planned) | ⬜ Needs consumer |
| Promotion Manifest | Archive-only | — | 📁 Reference |
