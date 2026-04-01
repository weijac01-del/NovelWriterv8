# Logline

## Definition summary

The Logline is the concise, market-facing story statement — typically one or two sentences — that conveys the protagonist, conflict, and stakes in hooky form. It sits in the project foundation layer alongside the Premise and Concept Page and is used for pitch events, query letters, internal alignment, and downstream planning.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Logline |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold the concise market-facing story statement.

## Definition boundaries

**What belongs in this item:**
- The one- or two-sentence pitch line
- Concise protagonist descriptor
- Problem/goal/stakes triangle
- World or context cue
- Tone signal

**What does not belong in this item:**
- Subplot detail
- Multiple POV lines
- Framework labels
- Tagline copy (distinct from logline)

**How it differs from nearby item types:**
- **Logline vs Premise:** The Premise is the internal structural engine; the Logline is the compressed external-facing pitch
- **Logline vs Concept Page:** The Logline is one field-level component of the broader Concept Page
- **Logline vs One-Page Summary:** The Logline is a pitch line; the One-Page Summary maps the full arc
- **Logline vs Back Cover Blurb:** The Logline is a pitch-event tool; the Blurb is reader-facing marketing copy

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| logline_text | The one- or two-sentence pitch line | |
| protagonist_descriptor | Concise role-based protagonist description | |
| problem_goal_stakes | The hooky conflict triangle | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| world_or_context_cue | Enough world/genre context for the line to land | |
| tone_signal | Useful where the same premise could read multiple ways | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| market_use_case | Where this logline is intended to be used (query, pitch event, internal) | |

### Advanced

None defined.

### Excluded

- Subplot detail
- Multiple POV lines
- Framework labels
- Tagline copy (distinct from logline per research)

## Relationships and dependencies

- **Depends on:** Premise Statement
- **Informs:** Concept Page, Query Letter, Back Cover Blurb
- **Feeds downstream:** Market Positioning Note, Blueprint

## Template eligibility

**Template eligible now**

The Logline has a minimal, focused field set suitable for a simple fillable form.

## Runtime-promotion note

**Possible runtime candidate**

Currently stored as a field inside `ConceptPacket`. Standalone promotion is possible but not yet implemented.

## Internal mapping note

- Current related repo file(s): Stored as `logline` field inside `ConceptPacket`
- Embedded or standalone status: Exists embedded
- Known internal naming: `ConceptPacket.logline`; no standalone schema

## Notes

The Logline is one of the most compact document types. Its standalone definition is valuable for boundary clarity even though it currently lives embedded inside the Concept Page.
