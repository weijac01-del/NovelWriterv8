# Feedback Packet — Invalid Items Type 01

**Artifact:** Feedback Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-600003",
    "type": "feedback_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-02-24",
    "updated": "2025-02-24",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Feedback items provided as an object.",
    "tags": ["feedback"]
  },
  "feedback_source": "User Survey",
  "feedback_items": {
    "category": "clarity",
    "severity": "low",
    "note": "Mostly clear.",
    "recommendation": "Keep as is."
  }
}
```

## Expected Failure
- `feedback_items` must be an array of `FeedbackItem` objects.

## Repo Basis
- `feedback_items` type in `feedback_packet.schema.json`.

## Assumptions
None.
