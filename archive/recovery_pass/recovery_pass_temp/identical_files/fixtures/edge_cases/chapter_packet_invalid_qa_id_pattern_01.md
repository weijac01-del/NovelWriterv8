# Chapter Packet — Invalid QA Results ID Pattern 01 (Assumed)

**Artifact:** Chapter Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CH-0103",
    "type": "chapter_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-06",
    "updated": "2025-03-06",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "QA results id uses lowercase.",
    "tags": ["chapter"]
  },
  "chapter_number": 4,
  "chapter_title": "Dry Wells",
  "pov": "Nira",
  "summary": "The caravan debates a detour.",
  "content": "Nira watched the horizon shift with the heat...",
  "continuity_updates": ["The group loses a water cart."],
  "qa_results_id": "qa-700005"
}
```

## Expected Failure
- Assumed `qa_results_id` must follow the base ID pattern `^[A-Z0-9]+(?:-[A-Z0-9]+)*$`.

## Repo Basis
- No chapter packet schema in repo; failure derived from assumed base ID pattern.

## Assumptions
- Assumed `qa_results_id` uses the base ID pattern from other schemas.
