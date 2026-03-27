# Feedback Packet — Invalid Missing Source 01

**Artifact:** Feedback Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-600001",
    "type": "feedback_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-22",
    "updated": "2025-02-22",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Missing feedback_source.",
    "tags": ["feedback"]
  },
  "feedback_items": [
    {
      "category": "tone",
      "severity": "low",
      "note": "Tone is steady.",
      "recommendation": "No change."
    }
  ]
}
```

## Expected Failure
- Missing required field `feedback_source`.

## Repo Basis
- `required` list in `feedback_packet.schema.json` includes `feedback_source`.

## Assumptions
None.
