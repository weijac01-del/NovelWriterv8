# Seed Packet — Invalid Missing Fields 01

**Artifact:** Seed Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-200001",
    "type": "seed_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-01",
    "updated": "2025-02-01",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Missing themes and characters.",
    "tags": ["seed"]
  },
  "title": "Starlight Bargain",
  "premise": "A mechanic trades away memories for a ship.",
  "content_summary": "Outline only; required arrays omitted.",
  "setting": "Orbital scrapyard",
  "source_notes": "User notes.",
  "extraction_notes": "Incomplete extraction."
}
```

## Expected Failure
- Missing required fields: `themes`, `characters`.

## Repo Basis
- `required` list in `seed_packet.schema.json` includes `themes` and `characters`.

## Assumptions
None.
