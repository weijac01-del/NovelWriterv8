# Seed Packet — Valid 01

**Artifact:** Seed Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-100001",
    "type": "seed_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-01",
    "updated": "2025-02-01",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Seed notes for a lighthouse mystery.",
    "tags": ["seed", "mystery"]
  },
  "title": "The Fog Ledger",
  "premise": "A coastal accountant finds coded entries in a derelict lighthouse log.",
  "content_summary": "The seed outlines a quiet investigation that escalates into a maritime conspiracy.",
  "themes": ["trust", "secrecy"],
  "characters": ["Mara Solis", "Evan Pike"],
  "setting": "Wind-scoured fishing town on the northern coast",
  "source_notes": "User-provided synopsis from personal notes.",
  "extraction_notes": "Themes inferred from the logbook motif."
}
```

## Repo Basis
- `metadata` required fields and enums from `seed_packet.schema.json`.
- Required content fields: `title`, `premise`, `content_summary`, `themes`, `characters`, `setting`, `source_notes`, `extraction_notes`.

## Assumptions
None.
