# Research Packet

## Definition summary

The Research Packet holds sourced project research with provenance and findings. It captures research questions, sources (with type, citation, and notes), key findings, allowed use permissions, and source confidence levels. It is one of the most clearly implemented document types in the current repo.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | World / Setting / Research Pack |
| **Item** | Research Packet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Now |

## Short purpose

Hold sourced project research with provenance and findings.

## Definition boundaries

**What belongs in this item:**
- Research questions
- Sources with type, citation, and notes
- Key findings
- Allowed use permissions and source confidence
- Open questions from this research

**What does not belong in this item:**
- Raw copyrighted text passages stored as generation fuel
- Source material without provenance
- World-building decisions (those belong in the World Document)
- Character development (those belong in Character Documents)

**How it differs from nearby item types:**
- **Research Packet vs World Document:** The Research Packet captures sourced findings; the World Document captures the project's world-building decisions derived from research
- **Research Packet vs Seed Note:** The Seed Note captures the raw idea; the Research Packet captures structured research with provenance

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| research_questions | Questions this research addresses | Exists in current model |
| sources | Research sources with structured entries | Each: title, source_type, citation, notes. Exists in current model |
| key_findings | Findings from this research | Exists in current model |
| citations | Formatted citations | Exists in current model |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| allowed_use | Use permission level | analysis_only / generative_allowed / blocked |
| source_confidence | Confidence in source reliability | verified / likely / uncertain / unverified |
| open_questions | Unanswered questions from this research | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| source_fingerprint | Hash for deduplication | From research schema doc |
| publication_date | Date of publication | |

### Advanced

None defined.

### Excluded

- Raw copyrighted text passages stored as generation fuel
- Source material without provenance

## Relationships and dependencies

- **Depends on:** Project concept (Seed Note, Concept Page)
- **Informs:** World Document, Character Document, Continuity Ledger
- **May be referenced by:** Seed Note (via linked_research_ids)
- **Feeds downstream:** Blueprint, planning documents

## Template eligibility

**Template eligible now**

The Research Packet has a clear field set suitable for a structured research capture form.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `ResearchPacket` in `models.py` and `research_packet.schema.json`. Already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `ResearchPacket` in `models.py`; `research_packet.schema.json`
- Embedded or standalone status: Exists standalone
- Known internal naming: `ResearchPacket`, `research_packet`

## Notes

The Research Packet is one of the most clearly implemented items in the current repo. Its provenance and allowed-use fields are especially important for AI-assisted systems to maintain source integrity.
