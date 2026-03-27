# Research Packet — Valid 01

**Artifact:** Research Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-300001",
    "type": "research_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-15",
    "updated": "2025-02-15",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Research on lighthouse operations.",
    "tags": ["research", "lighthouse"]
  },
  "research_questions": ["What staffing patterns are typical for remote lighthouses?"],
  "sources": [
    {
      "title": "Coastal Operations Handbook",
      "source_type": "manual",
      "citation": "Internal archive, 2019 edition",
      "notes": "Use for operational realism."
    }
  ],
  "key_findings": ["Most stations rotate crews every six weeks."],
  "citations": ["Coastal Operations Handbook"]
}
```

## Repo Basis
- `ResearchSource` structure and required fields in `research_packet.schema.json`.
- Required arrays: `research_questions`, `sources`, `key_findings`, `citations`.

## Assumptions
None.
