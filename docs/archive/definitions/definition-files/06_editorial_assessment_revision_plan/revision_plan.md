# Revision Plan

## Definition summary

The Revision Plan holds the ordered revision strategy that translates editorial assessment into action. It captures priority issues with severity and category, the planned pass sequence, current pass status, and cross-document propagation notes. It is a live document — updated during revision — distinct from the Editorial Assessment (which is a static diagnostic snapshot).

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Revision Plan |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Now |

## Short purpose

Hold the ordered revision strategy that translates assessment into action.

## Definition boundaries

**What belongs in this item:**
- Priority issues with description, severity, category, pass assignment, status
- Planned pass sequence
- Current pass tracking
- Open/completed item counts
- Issue category tags
- Non-regression constraints

**What does not belong in this item:**
- Version numbers as software-style integers (v1.0.3)
- Sprint, story point, velocity, backlog, user story, acceptance criteria
- "Ticket ID" or similar software jargon
- Redundant summarizing fields that repeat what the pass brief captures

**How it differs from nearby item types:**
- **Revision Plan vs Editorial Assessment:** The Editorial Assessment is diagnostic (what is wrong); the Revision Plan is prescriptive (what to do about it)
- **Revision Plan vs Revision Pass Brief:** The Revision Plan is the overall strategy; the Revision Pass Brief scopes a single revision pass
- **Revision Plan vs Scene Surgery Worksheet:** The Revision Plan covers the full project; the Scene Surgery Worksheet focuses on a single broken scene

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| priority_issues | Ordered list of issues to address | Each: issue_id, description, severity, category, pass_assignment, status |
| pass_sequence_planned | Ordered pass types | Maps to existing revision pass types: developmental, continuity, line |
| current_pass | Which pass is currently active | |
| open_items_count | Number of unresolved issues | |
| completed_items_count | Number of resolved issues | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| linked_draft_version | Reference to the draft being revised | |
| linked_reverse_outline | Reference to the corresponding reverse outline | |
| linked_editorial_assessment | Reference to the driving editorial assessment | |
| issue_category_tags | Issue categories: structure / arc / pacing / continuity / prose / voice / dialogue / worldbuilding | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| severity_rating_per_issue | Severity: must_fix / high_impact / nice_to_have | |
| estimated_effort_per_issue | Effort estimate for each issue | |
| pass_assignment_per_issue | Which pass should address each issue | |
| deferred_items | Issues intentionally deferred to a later revision | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| non_regression_constraints | What must not break during revision | Exists in `RevisionPosture` |
| revision_changelog | What changed across draft versions | |
| cross_document_propagation_flags | Which other documents are affected by these changes | |

### Excluded

- Version numbers as software-style integers (v1.0.3)
- Sprint, story point, velocity, backlog, user story, acceptance criteria
- "Ticket ID" or similar software jargon
- Redundant summarizing fields that repeat what the pass brief captures

## Relationships and dependencies

- **Depends on:** Editorial Assessment, Reverse Outline, Beta Feedback Memo
- **Informs:** Revision Pass Brief, Scene Surgery Worksheet, Draft Manuscript
- **References:** Continuity Ledger
- **Feeds downstream:** Revised drafts, updated Continuity Ledger

## Template eligibility

**Template eligible now**

The Revision Plan is a core writer-facing document with a well-defined structure suitable for a revision planning form.

## Runtime-promotion note

**Possible runtime candidate**

Current repo has related structures (`RevisionLog`, `RevisionPipeline`, `RevisionPosture`) but no single unified Revision Plan document.

## Internal mapping note

- Current related repo file(s): `RevisionLog` in `models.py`; `RevisionPipeline` in `revision_engine.py`; `RevisionPosture` in `NovelSpec`
- Embedded or standalone status: Partial (multiple related structures)
- Known internal naming: `RevisionLog`, `RevisionPipeline`, `RevisionPosture`

## Notes

The Revision Plan is intentionally free of software-development jargon. Writers should see revision issues, passes, and priorities — not tickets, sprints, or backlogs.
