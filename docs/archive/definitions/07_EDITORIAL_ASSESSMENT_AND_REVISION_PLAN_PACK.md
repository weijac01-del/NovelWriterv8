## Pack 6: Editorial Assessment + Revision Plan Pack

**Purpose:** Convert diagnosis into action. Separate the editorial assessment (diagnostic, external, static) from the revision plan (prescriptive, internal, live) from the pass brief (scoped, per-pass, ephemeral).

**Pack type:** Core. All modes, with depth varying.

---

### 6.1 Editorial Assessment

**Writer-facing label:** Editorial Assessment
**Internal repo mapping:** `EvalReport` in `artifacts.py` and `QaResults` in `models.py` serve related functions. `EvalHarness` runs 17 evaluators. `EditorialBrief` in `editorial_intelligence.py` is the AI-generated intelligence output.
**Scope:** Project-level. Static diagnostic snapshot.

#### Required

| Field | Type | Notes |
|---|---|---|
| assessment_id | string | |
| manuscript_title | string | |
| draft_version | string | Which draft this assesses. |
| source | enum | self / beta_reader / critique_partner / professional_editor |
| feedback_scope | enum | full_manuscript / chapters / structure_only / prose_only |
| major_issues_identified | array[string] | |
| strengths_identified | array[string] | |
| recommended_next_steps | string | |
| status | enum | not_started / in_progress / complete / archived |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| overall_quality_score | number | 0-1 scale. Maps to `EditorialBrief.overall_quality_score`. |
| weaknesses | array[string] | Maps to `EditorialBrief.weaknesses`. |
| findings | array[object] | Structured findings. Maps to `EditorialFinding` model. Each: category, severity, title, description, evidence, location, recommendation. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| linked_draft_version | string | |
| linked_reverse_outline | string | |
| qa_summary | object | Summarized QA evaluator results. |
| revision_summary | object | Summarized revision cycle results. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| style_consistency_score | object | From `StyleConsistencyAnalyzer`. Sub-scores: voice, tone, pacing, diction. |
| narrative_health_score | number | From `NarrativeIntelligenceReport`. |
| governance_metadata | object | Gate verdict, spec lock status, generation info. |

#### Excluded

- Mandatory numeric scorecards for every issue
- Vague "AI confidence" fields exposed to writers
- Software-jargon fields

---

### 6.2 Beta Feedback Memo

**Writer-facing label:** Beta Feedback
**Internal repo mapping:** `FeedbackPacket` in `models.py`; `feedback_packet.schema.json`. Fields: `feedback_source`, `feedback_items` (each: category, severity, note, recommendation).
**Scope:** Per-feedback-round.

#### Required

| Field | Type | Notes |
|---|---|---|
| feedback_source | string | Exists. Who provided the feedback. |
| feedback_items | array[FeedbackItem] | Exists. Each: category, severity, note, recommendation. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| reader_type | enum | beta_reader / critique_partner / sensitivity_reader / writing_group |
| reader_genre_familiarity | string | How well-matched the reader is. |
| pattern_frequency | object | How many readers flagged each issue. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| reader_reading_date | date | |
| conflicting_feedback_notes | string | Where readers disagreed. |

#### Excluded

- Merging beta notes with editorial notes (they answer different questions)
- Mandatory numeric scoring from beta readers

---

### 6.3 Reverse Outline

**Writer-facing label:** Reverse Outline
**Internal repo mapping:** Referenced in Canonical Document Taxonomy as a first-class document. No standalone schema yet.
**Scope:** Project-level. Post-draft diagnostic.

#### Required

| Field | Type | Notes |
|---|---|---|
| entries | array[object] | Each: chapter_or_scene_ref, summary, narrative_function, notes. |
| draft_version | string | Which draft this outlines. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| pov_per_entry | string | Whose lens governs each unit. |
| tension_level | string | Per-entry tension or stakes level. |
| thread_tags | array[string] | Which plotlines each entry services. |
| location | string | Where each unit takes place. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| color_coding_scheme | object | Thread-based or function-based color assignments. |
| word_count_per_entry | integer | |

#### Excluded

- Full prose content duplicated from the manuscript
- Revision instructions embedded in the reverse outline (those belong in the revision plan)

---

### 6.4 Revision Plan

**Writer-facing label:** Revision Plan
**Internal repo mapping:** Referenced in Canonical Document Taxonomy. `RevisionLog` in `models.py` tracks completed passes. `RevisionPipeline` in `revision_engine.py` implements multi-pass revision. `RevisionPosture` in `NovelSpec` defines priorities and guardrails.
**Scope:** Project-level. Live document.

#### Required

| Field | Type | Notes |
|---|---|---|
| priority_issues | array[object] | Ordered list. Each: issue_id, description, severity, category, pass_assignment, status. |
| pass_sequence_planned | array[string] | Ordered pass types. Maps to existing revision pass types: developmental, continuity, line. |
| current_pass | string | Which pass is active. |
| open_items_count | integer | |
| completed_items_count | integer | |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| linked_draft_version | string | |
| linked_reverse_outline | string | |
| linked_editorial_assessment | string | |
| issue_category_tags | array[string] | structure / arc / pacing / continuity / prose / voice / dialogue / worldbuilding |

#### Optional

| Field | Type | Notes |
|---|---|---|
| severity_rating_per_issue | enum | must_fix / high_impact / nice_to_have |
| estimated_effort_per_issue | string | |
| pass_assignment_per_issue | string | Which pass should address this issue. |
| deferred_items | array[object] | Issues intentionally deferred to a later revision. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| non_regression_constraints | array[string] | Exists in `RevisionPosture`. What must not break during revision. |
| revision_changelog | array[object] | What changed across draft versions. |
| cross_document_propagation_flags | array[string] | Which other documents are affected by these changes. |

#### Excluded

- Version numbers as software-style integers (v1.0.3)
- Sprint, story point, velocity, backlog, user story, acceptance criteria
- "Ticket ID" or similar software jargon
- Redundant summarizing fields that repeat what the pass brief captures

---

### 6.5 Revision Pass Brief

**Writer-facing label:** Revision Pass Brief
**Internal repo mapping:** `RevisionPassResult` in `models.py` tracks completed passes. The pass brief as a pre-pass scoping document has no standalone schema.
**Scope:** Per-pass.

#### Required

| Field | Type | Notes |
|---|---|---|
| pass_type | enum | structural / scene / continuity / prose_line / copy_proof. Research supports 5 pass types; repo currently uses 3 (developmental, continuity, line). |
| pass_number | integer | |
| scope_statement | string | What this pass is looking at. |
| exclusions | array[string] | What this pass is explicitly not touching. |
| checklist | array[string] | Pass-specific criteria. |
| done_criteria | string | How to know the pass is complete. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| inputs | array[string] | Which documents feed this pass. |
| expected_outputs | array[string] | What this pass should produce. |
| linked_revision_plan | string | |

#### Optional

| Field | Type | Notes |
|---|---|---|
| issues_addressed | integer | |
| issues_resolved | integer | |
| qa_before | enum | pass / fail |
| qa_after | enum | pass / fail |
| summary | string | Post-pass summary of what happened. |

#### Excluded

- Prose-level editing instructions during a structural pass
- Structural instructions during a line pass
- Scope from other passes bleeding in

---

### 6.6 Scene Surgery Worksheet

**Writer-facing label:** Scene Surgery Worksheet
**Internal repo mapping:** No standalone schema. Conceptually related to `RevisionTaskArtifact` in chapter packets.
**Scope:** Per-scene. Used when a scene is structurally broken.

#### Required

| Field | Type | Notes |
|---|---|---|
| scene_ref | string | Which scene needs surgery. |
| diagnosis | string | What is wrong (missing conflict, wrong POV, redundant, unclear stakes). |
| intended_fix | string | What the rewrite should accomplish. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| goal_after_fix | string | What the scene should achieve post-repair. |
| continuity_implications | array[string] | What downstream facts change. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| alternative_approaches | array[string] | Other possible fixes considered. |

#### Excluded

- Prose drafts inside the worksheet (it is a planning document, not a drafting surface)

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)