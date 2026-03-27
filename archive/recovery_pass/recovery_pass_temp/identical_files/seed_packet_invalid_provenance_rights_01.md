# Seed Packet — Invalid Provenance Rights 01

**Artifact:** Seed Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-200003",
    "type": "seed_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-03",
    "updated": "2025-02-03",
    "provenance": {
      "source": "user",
      "rights": "free_to_use"
    },
    "summary": "Provenance rights not in enum.",
    "tags": ["seed"]
  },
  "title": "Glass Harbor",
  "premise": "A diver finds a sealed city beneath a frozen bay.",
  "content_summary": "The seed is about exploring the submerged ruins.",
  "themes": ["curiosity"],
  "characters": ["Reese"],
  "setting": "Frozen harbor",
  "source_notes": "User recollection.",
  "extraction_notes": "Initial extraction."
}
```

## Expected Failure
- `metadata.provenance.rights` must be one of: `public_domain`, `owned`, `licensed`, `unknown`, `do_not_use_for_generation`.

## Repo Basis
- `ProvenanceRights` enum in `seed_packet.schema.json`.

## Assumptions
None.
