# Editorial Assessment

## Definition summary

The Editorial Assessment holds the diagnostic editorial result used to drive revision. It captures the assessment identity, draft version, source, feedback scope, major issues, strengths, recommended next steps, and optional structured findings with severity and evidence. It is a static diagnostic snapshot — distinct from the Revision Plan (which is prescriptive and live).

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Editorial Assessment |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Now |

## Short purpose

Hold the diagnostic editorial result used to drive revision.

## Definition boundaries

**What belongs in this item:**
- Assessment identity and draft version
- Source (self, beta reader, critique partner, professional editor)
- Feedback scope (full manuscript, chapters, structure only, prose only)
- Major issues and strengths identified
- Recommended next steps
- Structured findings with category, severity, evidence
- Quality scores and governance metadata

**What does not belong in this item:**
- Mandatory numeric scorecards for every issue
- Vague "AI confidence" fields exposed to writers
- Software-jargon fields
- Revision instructions (those belong in the Revision Plan)

**How it differs from nearby item types:**
- **Editorial Assessment vs Revision Plan:** The Editorial Assessment is diagnostic (what is wrong); the Revision Plan is prescriptive (what to do about it)
- **Editorial Assessment vs Beta Feedback Memo:** The Editorial Assessment is a structured diagnostic document; the Beta Feedback Memo captures raw reader feedback
- **Editorial Assessment vs Reverse Outline:** The Reverse Outline captures what the manuscript actually does; the Editorial Assessment evaluates how well it works
- **Editorial Assessment vs Revision Pass Brief:** The Editorial Assessment is project-level diagnosis; the Revision Pass Brief is per-pass scoping

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| assessment_id | Stable assessment identifier | |
| manuscript_title | Title of the assessed manuscript | |
| draft_version | Which draft this assesses | |
| source | Who produced the assessment | self / beta_reader / critique_partner / professional_editor |
| feedback_scope | What scope the assessment covers | full_manuscript / chapters / structure_only / prose_only |
| major_issues_identified | Top issues found | |
| strengths_identified | Top strengths found | |
| recommended_next_steps | What should happen next | |
| status | Assessment completion state | not_started / in_progress / complete / archived |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| overall_quality_score | Quality score on 0-1 scale | Maps to `EditorialBrief.overall_quality_score` |
| weaknesses | Identified weaknesses | Maps to `EditorialBrief.weaknesses` |
| findings | Structured findings | Each: category, severity, title, description, evidence, location, recommendation |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| linked_draft_version | Reference to the assessed draft | |
| linked_reverse_outline | Reference to the corresponding reverse outline | |
| qa_summary | Summarized evaluator results | |
| revision_summary | Summarized revision cycle results | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| style_consistency_score | Voice, tone, pacing, diction sub-scores | From `StyleConsistencyAnalyzer` |
| narrative_health_score | Overall narrative health metric | From `NarrativeIntelligenceReport` |
| governance_metadata | Gate verdict, spec lock status, generation info | |

### Excluded

- Mandatory numeric scorecards for every issue
- Vague "AI confidence" fields exposed to writers
- Software-jargon fields

## Relationships and dependencies

- **Depends on:** Draft Manuscript, Continuity Ledger
- **Informs:** Revision Plan, Revision Pass Brief
- **May reference:** Reverse Outline, Beta Feedback Memo
- **Feeds downstream:** Revision workflow

## Template eligibility

**Template eligible now**

The Editorial Assessment is a core writer-facing document with a clear field set suitable for a structured assessment form.

## Runtime-promotion note

**Possible runtime candidate**

Current repo has related objects (`EvalReport`, `QaResults`, `EditorialBrief`) but no single clean standalone canonical document. Unification is plausible.

## Internal mapping note

- Current related repo file(s): `EvalReport` in `artifacts.py`; `QaResults` in `models.py`; `EvalHarness` runs 17 evaluators; `EditorialBrief` in `editorial_intelligence.py`
- Embedded or standalone status: Partial (multiple related objects, no unified standalone)
- Known internal naming: `EvalReport`, `QaResults`, `EditorialBrief`

## Notes

The Editorial Assessment is currently spread across multiple runtime objects. A key future task is determining whether to unify these into a single canonical Editorial Assessment document or maintain them as complementary views feeding a unified definition.
