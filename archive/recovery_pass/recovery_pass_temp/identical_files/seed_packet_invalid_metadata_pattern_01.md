# Seed Packet — Invalid Metadata Pattern 01

**Artifact:** Seed Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "pkt-200002",
    "type": "seed_packet",
    "status": "active",
    "version": "1.0",
    "created": "2025-02-02",
    "updated": "2025-02-02",
    "provenance": {
      "source": "user",
      "rights": "owned"
    },
    "summary": "Lowercase id and malformed version.",
    "tags": ["seed"]
  },
  "title": "River of Ember",
  "premise": "A ferry pilot escorts refugees through volcanic canals.",
  "content_summary": "The seed tracks a difficult crossing.",
  "themes": ["sacrifice"],
  "characters": ["Jaro", "Lina"],
  "setting": "Volcanic delta",
  "source_notes": "Personal draft.",
  "extraction_notes": "Initial extraction."
}
```

## Expected Failure
- `metadata.id` fails pattern `^[A-Z0-9]+(?:-[A-Z0-9]+)*$`.
- `metadata.version` fails pattern `^v\d+\.\d+$`.

## Repo Basis
- `BaseMetadata.id` and `BaseMetadata.version` patterns in `seed_packet.schema.json`.

## Assumptions
None.
