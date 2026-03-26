# Concept Packet — Invalid Missing Trope Bundle 01

**Artifact:** Concept Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CPT-200001",
    "type": "concept_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-12",
    "updated": "2025-02-12",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Missing trope bundle.",
    "tags": ["concept"]
  },
  "logline": "A courier becomes the sole witness to a quiet coup.",
  "pitch": "Political thriller with personal stakes.",
  "target_audience": "Adult thriller readers",
  "reader_promise": "A tense flight through shifting alliances.",
  "differentiation": "Focuses on civilian logistics instead of agents.",
  "recommended_style_palette_id": "STYLE-200001",
  "risk_flags": ["violent content"]
}
```

## Expected Failure
- Missing required field `trope_bundle`.

## Repo Basis
- `required` list in `concept_packet.schema.json` includes `trope_bundle`.

## Assumptions
None.
