# Research Packet — Valid 02

**Artifact:** Research Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-300002",
    "type": "research_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-02-16",
    "updated": "2025-02-16",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Research on desert caravans and trade logistics.",
    "tags": ["research", "logistics"]
  },
  "research_questions": ["How do caravans ration water over long crossings?"],
  "sources": [
    {
      "title": "Trade Route Journal",
      "source_type": "journal",
      "citation": "Field notes, 2023",
      "notes": "Focus on rationing practices."
    }
  ],
  "key_findings": ["Ration schedules are posted publicly to reduce conflict."],
  "citations": ["Trade Route Journal"]
}
```

## Repo Basis
- `ResearchSource` structure and required fields in `research_packet.schema.json`.
- Required arrays: `research_questions`, `sources`, `key_findings`, `citations`.

## Assumptions
None.
