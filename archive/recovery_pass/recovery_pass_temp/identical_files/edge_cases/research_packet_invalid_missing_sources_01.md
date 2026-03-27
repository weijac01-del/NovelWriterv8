# Research Packet — Invalid Missing Sources 01

**Artifact:** Research Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-400001",
    "type": "research_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-17",
    "updated": "2025-02-17",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Missing sources array.",
    "tags": ["research"]
  },
  "research_questions": ["What is the typical ship log format?"],
  "key_findings": ["Logs often separate weather and maintenance entries."],
  "citations": ["Harbor Log Review"]
}
```

## Expected Failure
- Missing required field `sources`.

## Repo Basis
- `required` list in `research_packet.schema.json` includes `sources`.

## Assumptions
None.
