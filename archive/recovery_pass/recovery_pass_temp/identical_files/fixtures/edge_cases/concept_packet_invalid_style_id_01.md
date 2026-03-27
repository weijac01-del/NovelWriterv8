# Concept Packet — Invalid Style Palette ID 01

**Artifact:** Concept Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CPT-200002",
    "type": "concept_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-13",
    "updated": "2025-02-13",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Bad style palette id.",
    "tags": ["concept"]
  },
  "logline": "A botanist hears signals from a dying forest.",
  "pitch": "Eco-thriller with speculative elements.",
  "target_audience": "Adult speculative readers",
  "reader_promise": "A creeping mystery with moral urgency.",
  "trope_bundle": {
    "must": ["environmental stakes"],
    "prefer": ["quiet dread"],
    "avoid": ["sudden apocalypse"]
  },
  "differentiation": "Treats the forest as a system, not a monster.",
  "recommended_style_palette_id": "style-01",
  "risk_flags": ["bleak ending"]
}
```

## Expected Failure
- `recommended_style_palette_id` fails pattern `^[A-Z0-9]+(?:-[A-Z0-9]+)*$`.

## Repo Basis
- `recommended_style_palette_id` pattern in `concept_packet.schema.json`.

## Assumptions
None.
