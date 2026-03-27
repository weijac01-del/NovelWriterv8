# Chapter Packet — Valid 01 (Assumed)

**Artifact:** Chapter Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CH-0001",
    "type": "chapter_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-02",
    "updated": "2025-03-02",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Chapter 1 draft for The Fog Ledger.",
    "tags": ["chapter", "draft"]
  },
  "chapter_number": 1,
  "chapter_title": "Ledger in the Fog",
  "pov": "Mara Solis",
  "summary": "Mara discovers the coded entries and decides to investigate.",
  "content": "Mara traced the brittle pages with her thumb, counting the odd gaps between entries...",
  "continuity_updates": ["Mara learns the lighthouse changed hands in 1998."],
  "qa_results_id": "QA-700001"
}
```

## Repo Basis
- No chapter packet schema in repo; fields are assumed for fixture coverage.

## Assumptions
- Assumed chapter packets include `metadata`, `chapter_number`, `chapter_title`, `pov`, `summary`, `content`, `continuity_updates`, and `qa_results_id`.
- Assumed `chapter_number` is an integer and `qa_results_id` uses the base ID pattern.
