# Feedback Packet — Valid 01

**Artifact:** Feedback Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-500001",
    "type": "feedback_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-20",
    "updated": "2025-02-20",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Beta feedback on opening chapter.",
    "tags": ["feedback"]
  },
  "feedback_source": "Beta Reader A",
  "feedback_items": [
    {
      "category": "pacing",
      "severity": "medium",
      "note": "The opening spends too long on weather setup.",
      "recommendation": "Move the storm description into later beats."
    }
  ]
}
```

## Repo Basis
- `FeedbackItem` required fields in `feedback_packet.schema.json`.
- Required fields: `metadata`, `feedback_source`, `feedback_items`.

## Assumptions
None.
