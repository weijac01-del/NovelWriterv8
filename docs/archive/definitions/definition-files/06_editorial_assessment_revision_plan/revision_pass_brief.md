# Revision Pass Brief

## Definition summary

The Revision Pass Brief holds per-pass scope, exclusions, and done criteria for a single revision pass. It scopes what this pass is looking at, what it is explicitly not touching, and how to know when the pass is complete. It is a per-pass document — ephemeral relative to the project-level Revision Plan.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Revision Pass Brief |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Next |

## Short purpose

Hold per-pass scope, exclusions, and done criteria for a revision pass.

## Definition boundaries

**What belongs in this item:**
- Pass type and number
- Scope statement and exclusions
- Pass-specific checklist
- Done criteria
- Inputs and expected outputs
- Link to parent Revision Plan

**What does not belong in this item:**
- Prose-level editing instructions during a structural pass
- Structural instructions during a line pass
- Scope from other passes bleeding in
- Full revision strategy (that belongs in the Revision Plan)

**How it differs from nearby item types:**
- **Revision Pass Brief vs Revision Plan:** The Revision Plan is the overall revision strategy; the Revision Pass Brief scopes a single pass within that strategy
- **Revision Pass Brief vs Editorial Assessment:** The Editorial Assessment is project-level diagnosis; the Revision Pass Brief is per-pass execution scoping
- **Revision Pass Brief vs Scene Surgery Worksheet:** The Revision Pass Brief scopes a full pass; the Scene Surgery Worksheet focuses on repairing a single broken scene

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| pass_type | Type of revision pass | structural / scene / continuity / prose_line / copy_proof |
| pass_number | Sequential pass number | |
| scope_statement | What this pass is looking at | |
| exclusions | What this pass is explicitly not touching | |
| checklist | Pass-specific criteria | |
| done_criteria | How to know the pass is complete | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| inputs | Which documents feed this pass | |
| expected_outputs | What this pass should produce | |
| linked_revision_plan | Reference to the parent Revision Plan | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| issues_addressed | Number of issues this pass addresses | |
| issues_resolved | Number of issues resolved in this pass | |
| qa_before | Editorial Review status before pass | pass / fail |
| qa_after | Editorial Review status after pass | pass / fail |
| summary | Post-pass summary of what happened | |

### Advanced

None defined.

### Excluded

- Prose-level editing instructions during a structural pass
- Structural instructions during a line pass
- Scope from other passes bleeding in

## Relationships and dependencies

- **Depends on:** Revision Plan, Editorial Assessment
- **Informs:** Draft Manuscript (revised), Continuity Ledger updates
- **Feeds downstream:** Next revision pass, updated Revision Plan

## Template eligibility

**Template eligible later**

The Revision Pass Brief is a valid document but the pre-pass brief has no standalone schema yet. Template priority follows core revision documents.

## Runtime-promotion note

**Possible runtime candidate**

`RevisionPassResult` in `models.py` tracks completed passes but the pass brief as a pre-pass scoping document has no standalone schema.

## Internal mapping note

- Current related repo file(s): `RevisionPassResult` in `models.py` tracks completed passes
- Embedded or standalone status: Missing (as pre-pass brief)
- Known internal naming: `RevisionPassResult` (post-pass result, not pre-pass brief)

## Notes

The Revision Pass Brief enforces pass isolation — each pass has a defined scope, explicit exclusions, and clear done criteria. This prevents scope creep where a structural pass drifts into line-editing or a continuity pass drifts into structural revision.
