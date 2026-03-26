# Chapter Packet — Invalid Chapter Number Type 01 (Assumed)

**Artifact:** Chapter Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CH-0102",
    "type": "chapter_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-03-05",
    "updated": "2025-03-05",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Chapter number provided as a string.",
    "tags": ["chapter"]
  },
  "chapter_number": "four",
  "chapter_title": "Crosswind",
  "pov": "Nira",
  "summary": "A dispute over the ration line.",
  "content": "The caravan slowed as the wind shifted...",
  "continuity_updates": [],
  "qa_results_id": "QA-700004"
}
```

## Expected Failure
- Assumed `chapter_number` must be an integer.

## Repo Basis
- No chapter packet schema in repo; failure derived from assumed typing.

## Assumptions
- Assumed `chapter_number` is an integer.
