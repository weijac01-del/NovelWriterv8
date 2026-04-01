# Premise Statement

## Definition summary

The Premise Statement captures the core story engine in distilled form: who the protagonist is, what destabilizes their world, what they are trying to achieve, and what is at stake. It sits early in the project foundation layer, after the Seed Note and before or alongside the Concept Page. It feeds into Blueprint planning and downstream structure work.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Premise Statement |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

State the core premise and project hook in durable form.

## Definition boundaries

**What belongs in this item:**
- Protagonist descriptor (functional role, not a name-only label)
- Inciting problem
- Central objective
- Stakes or cost of failure
- Distinctive angle or irony
- Ending logic (compressed)

**What does not belong in this item:**
- Beat names, scene counts, chapter counts
- Full backstory
- Framework-specific labels
- Market positioning detail (that belongs in Market Positioning Note)

**How it differs from nearby item types:**
- **Premise vs Seed Note:** The Seed Note is the raw idea; the Premise distills the story engine from that idea
- **Premise vs Logline:** The Premise is the internal structural engine; the Logline is the compressed market-facing pitch line
- **Premise vs Concept Page:** The Premise is one component of the broader Concept Page
- **Premise vs One-Page Summary:** The Premise is pre-arc; the One-Page Summary maps the full arc

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| protagonist_descriptor | Who the story is about in functional terms | |
| inciting_problem | What destabilizes the status quo | |
| central_objective | What the protagonist is trying to achieve | |
| stakes_or_cost_of_failure | What is lost if the protagonist fails | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| ironic_or_distinctive_angle | What makes this premise non-generic | |
| ending_logic | Compressed sense of where the story resolves | Separates premise from pure hook |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| tone_signal | Whether the same premise reads comic, dark, cozy, or epic | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| linked_concept_id | Reference to the concept packet this premise feeds | |

### Excluded

- Beat names, scene counts, chapter counts
- Full backstory
- Framework-specific labels

## Relationships and dependencies

- **Depends on:** Seed Note
- **Informs:** Concept Page, Logline, One-Page Summary
- **Feeds downstream:** Blueprint, Market Positioning Note, Structure Planning

## Template eligibility

**Template eligible now**

The Premise Statement has a small, focused field set that maps directly to a fillable writer-facing form.

## Runtime-promotion note

**Possible runtime candidate**

Currently exists as embedded content inside `ConceptPacket` and Blueprint fields. A standalone runtime document is plausible but not yet implemented.

## Internal mapping note

- Current related repo file(s): Partially embedded in `ConceptPacket.logline` and Blueprint fields
- Embedded or standalone status: Exists embedded
- Known internal naming: No standalone schema exists yet

## Notes

The Premise Statement is structurally simple but foundationally important. Its current embedded status means runtime promotion would require extracting it into a standalone document type.
