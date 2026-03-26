# Feedback Packet — Valid 02

**Artifact:** Feedback Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-500002",
    "type": "feedback_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-02-21",
    "updated": "2025-02-21",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Workshop feedback on midpoint chapter.",
    "tags": ["feedback", "workshop"]
  },
  "feedback_source": "Workshop Group 3",
  "feedback_items": [
    {
      "category": "character",
      "severity": "low",
      "note": "The protagonist's motive feels underexplained.",
      "recommendation": "Add a brief memory to clarify the decision."
    },
    {
      "category": "clarity",
      "severity": "medium",
      "note": "The handoff between scenes is abrupt.",
      "recommendation": "Insert a transitional sentence to anchor time." 
    }
  ]
}
```

## Repo Basis
- `FeedbackItem` required fields in `feedback_packet.schema.json`.
- Required fields: `metadata`, `feedback_source`, `feedback_items`.

## Assumptions
None.
