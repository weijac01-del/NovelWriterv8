# Query Letter

## Definition summary

The Query Letter holds the traditional-query submission document for agent/editor outreach. It captures the agent personalization hook, story hook, title, word count, genre, comps, synopsis hook, and author bio. It is a publishing-path document specific to the traditional publishing path.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Query Letter |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold the traditional-query submission document for agent/editor outreach.

## Definition boundaries

**What belongs in this item:**
- Agent personalization hook
- Story hook (1-3 sentences, pitch not synopsis)
- Title, word count, genre
- Comps (1-3 titles)
- Synopsis hook (brief plot summary)
- Author bio and publishing credits

**What does not belong in this item:**
- Full synopsis embedded in query (they are separate documents)
- "Elevator pitch" as a separate document (it is a component of the query)
- Manuscript content

**How it differs from nearby item types:**
- **Query Letter vs Synopsis:** The Query Letter is a pitch document that hooks the agent; the Synopsis is a full-arc summary with ending revealed
- **Query Letter vs Back Cover Blurb:** The Query Letter is agent-facing; the Blurb is reader-facing marketing copy
- **Query Letter vs Logline:** The Logline is a 1-2 sentence pitch line; the Query Letter is a full submission letter that contains a story hook

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| agent_personalization_hook | Why this specific agent | |
| story_hook | 1-3 sentence pitch (not the synopsis) | |
| title | Manuscript title | |
| word_count | Manuscript word count | |
| genre | Genre classification | |
| comps | Comparison titles | Each: title, author, year. 1-3 titles |
| synopsis_hook | Brief plot summary (not the full synopsis) | |
| author_bio | Author biography | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| publishing_credits | Relevant publishing history | |
| personalization_notes | Research notes on the agent | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| requested_materials | What the agent's guidelines say to include | |
| submission_date | Date of submission | |
| response_status | Current response state | pending / requested / rejected / offer |

### Advanced

None defined.

### Excluded

- Full synopsis embedded in query (they are separate documents)
- "Elevator pitch" as a separate document (it is a component of the query)

## Relationships and dependencies

- **Depends on:** Logline, Market Positioning Note, Synopsis, Comp Titles List
- **Informs:** Submission Tracker
- **References:** Comp Title Sheet (Publishing Context)
- **Feeds downstream:** Agent/editor submission workflow

## Template eligibility

**Template eligible later**

The Query Letter is a valid writer-facing document but is optional until the publishing path is active.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Publishing documents are referenced in export workflows.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema; publishing artifacts referenced in export workflows

## Notes

The Query Letter is specific to the traditional publishing path. Writers pursuing indie publishing may not need this document. The agent personalization hook is a key differentiator — a good query letter is tailored to the specific agent being queried.
