# Submission Tracker

## Definition summary

The Submission Tracker holds the submission log across agents, editors, and responses. It is an operational publishing-path document that tracks who was queried, when, what materials were sent, and the current response status. It has a database/table structure rather than a traditional narrative document structure.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Submission Tracker |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold the submission log across agents, editors, and responses.

## Definition boundaries

**What belongs in this item:**
- Agent/editor name
- Date sent and materials sent
- Response status
- Agent target notes and personalization
- Response date and follow-up date

**What does not belong in this item:**
- Full query letter text duplicated per submission entry (link to the Query Letter)
- Full manuscript content
- Agent research beyond submission context

**How it differs from nearby item types:**
- **Submission Tracker vs Query Letter:** The Query Letter is the submission document; the Submission Tracker logs submission activity
- **Submission Tracker vs Distribution Checklist:** The Submission Tracker is for traditional-path agent/editor submissions; the Distribution Checklist is for indie-path platform distribution

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| agent_or_editor | Name of the agent or editor queried | |
| date_sent | Date the submission was sent | |
| materials_sent | List of materials included in the submission | |
| response_status | Current response state | pending / full_requested / partial_requested / rejected / offer / no_response |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| agent_target_notes | Research notes on this agent | |
| response_date | Date of response | |
| follow_up_date | Planned follow-up date | |
| personalization_notes | Notes on how the query was personalized | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Full query letter text duplicated per submission entry

## Relationships and dependencies

- **Depends on:** Query Letter, Synopsis
- **Informs:** Submission strategy decisions
- **Feeds downstream:** Publishing workflow

## Template eligibility

**Template eligible later**

The Submission Tracker is a valid document but is operational and specific to the traditional publishing path.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Database/table structure, not a traditional document.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Submission Tracker has a database/table structure rather than a traditional narrative document structure. Each row is a submission entry. Template design should reflect this tabular nature.
