# Research Packet — Invalid Citations Type 01

**Artifact:** Research Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-400003",
    "type": "research_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-02-19",
    "updated": "2025-02-19",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Citations provided as a string.",
    "tags": ["research"]
  },
  "research_questions": ["What are common supply disruptions?"],
  "sources": [
    {
      "title": "Coastal Disruption Brief",
      "source_type": "report",
      "citation": "Briefing 2022-04",
      "notes": "Lists common delays."
    }
  ],
  "key_findings": ["Storm closures are the top cause of delays."],
  "citations": "Coastal Disruption Brief"
}
```

## Expected Failure
- `citations` must be an array of strings.

## Repo Basis
- `citations` type in `research_packet.schema.json`.

## Assumptions
None.
