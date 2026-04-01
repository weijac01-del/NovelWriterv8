# One-Page Summary

## Definition summary

The One-Page Summary is a compact pre-Blueprint story summary that captures the full arc — setup, inciting incident, major turns, and ending resolution — in concise form. It sits in the project foundation layer between concepting and full structure planning, and serves as an internal alignment tool and optional submission asset.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | One-Page Summary |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Needs verification |
| **Priority** | Next |

## Short purpose

Hold a compact pre-Blueprint story summary.

## Definition boundaries

**What belongs in this item:**
- Setup (opening condition)
- Inciting incident
- Major arc turns (midpoint, escalation, pre-climax)
- Ending resolution
- Primary character change
- Whether the ending is revealed

**What does not belong in this item:**
- Minor subplot summaries
- Every named character
- Full scene order (that is an outline, not a summary)
- Framework-specific beat vocabulary

**How it differs from nearby item types:**
- **One-Page Summary vs Premise:** The Premise is the distilled story engine; the One-Page Summary maps the full arc
- **One-Page Summary vs Logline:** The Logline is a pitch line; the One-Page Summary is a compressed narrative arc
- **One-Page Summary vs Synopsis:** The One-Page Summary is a planning-stage internal document; the Synopsis is a submission-ready publishing document with specific format requirements
- **One-Page Summary vs Macro Beat Sheet:** The One-Page Summary is a narrative summary; the Macro Beat Sheet is an ordered structural breakdown

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| setup | The opening condition | |
| inciting_incident | The turn that launches the story | |
| major_turns | The main arc pivots (midpoint, escalation, pre-climax) | Array of strings |
| ending_resolution | How the arc resolves | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| primary_character_change | What materially changes in the protagonist | |
| full_ending_revealed | Whether the ending is revealed in this summary | Must be true if used as a synopsis |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| theme_throughline | The governing idea as it emerges through the arc | |
| market_use_case | Where this summary is intended to be used (query, proposal, internal alignment, export packet) | |

### Advanced

None defined.

### Excluded

- Minor subplot summaries
- Every named character
- Full scene order (that is an outline, not a summary)

## Relationships and dependencies

- **Depends on:** Premise Statement, Concept Page
- **Informs:** Macro Beat Sheet, Chapter Outline, Synopsis
- **Feeds downstream:** Blueprint, Structure Planning

## Template eligibility

**Template eligible later**

The One-Page Summary is a valid writer-facing document but has lower priority than the core project-foundation items. Template creation should follow Seed Note, Premise, Concept Page.

## Runtime-promotion note

**Possible runtime candidate**

No standalone schema exists. Partially overlaps with synopsis concepts in the publishing pack.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Needs verification
- Known internal naming: No standalone schema

## Notes

The One-Page Summary partially overlaps with the Synopsis but serves a different purpose and audience. The Synopsis is a submission document that must reveal the ending; the One-Page Summary is an internal alignment tool that may or may not reveal the ending depending on its use case.
