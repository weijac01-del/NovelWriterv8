# Chapter Packet — Valid 02 (Assumed)

**Artifact:** Chapter Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CH-0002",
    "type": "chapter_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "2025-03-03",
    "updated": "2025-03-03",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Chapter 2 draft for Saltwind Run.",
    "tags": ["chapter", "draft"]
  },
  "chapter_number": 2,
  "chapter_title": "Ration Day",
  "pov": "Nira",
  "summary": "Nira negotiates the ration schedule and tensions surface.",
  "content": "Nira read the ration board aloud, forcing the crowd to hear the numbers...",
  "continuity_updates": ["Water rations cut by 10%.", "Galen disputes Nira's authority."],
  "qa_results_id": "QA-700002"
}
```

## Repo Basis
- No chapter packet schema in repo; fields are assumed for fixture coverage.

## Assumptions
- Assumed chapter packets include `metadata`, `chapter_number`, `chapter_title`, `pov`, `summary`, `content`, `continuity_updates`, and `qa_results_id`.
- Assumed `chapter_number` is an integer and `qa_results_id` uses the base ID pattern.
