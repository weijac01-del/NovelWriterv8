# Feedback Packet — Invalid Item Missing Field 01

**Artifact:** Feedback Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-600002",
    "type": "feedback_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-23",
    "updated": "2025-02-23",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Feedback item missing recommendation.",
    "tags": ["feedback"]
  },
  "feedback_source": "Editor Review",
  "feedback_items": [
    {
      "category": "structure",
      "severity": "high",
      "note": "Chapter order feels reversed."
    }
  ]
}
```

## Expected Failure
- `feedback_items[0]` missing required field `recommendation`.

## Repo Basis
- `FeedbackItem` required fields in `feedback_packet.schema.json`.

## Assumptions
None.
