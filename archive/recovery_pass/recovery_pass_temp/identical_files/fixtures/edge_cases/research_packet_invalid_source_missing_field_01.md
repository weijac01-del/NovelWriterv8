# Research Packet — Invalid Source Missing Field 01

**Artifact:** Research Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-400002",
    "type": "research_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-18",
    "updated": "2025-02-18",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Source missing citation.",
    "tags": ["research"]
  },
  "research_questions": ["How do lighthouse crews track supply runs?"],
  "sources": [
    {
      "title": "Supply Ledger Notes",
      "source_type": "notes",
      "notes": "Mentions a recurring vendor."
    }
  ],
  "key_findings": ["Supplies are consolidated monthly."],
  "citations": ["Supply Ledger Notes"]
}
```

## Expected Failure
- `sources[0]` missing required field `citation`.

## Repo Basis
- `ResearchSource` required fields in `research_packet.schema.json`.

## Assumptions
None.
