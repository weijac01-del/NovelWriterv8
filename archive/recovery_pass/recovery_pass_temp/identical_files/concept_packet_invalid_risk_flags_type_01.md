# Concept Packet — Invalid Risk Flags Type 01

**Artifact:** Concept Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "CPT-200003",
    "type": "concept_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-14",
    "updated": "2025-02-14",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Risk flags provided as a string.",
    "tags": ["concept"]
  },
  "logline": "A paramedic uncovers a falsified relief operation.",
  "pitch": "A disaster-response thriller with institutional corruption.",
  "target_audience": "Adult thriller readers",
  "reader_promise": "High urgency and moral conflict.",
  "trope_bundle": {
    "must": ["institutional coverup"],
    "prefer": ["grounded realism"],
    "avoid": ["superheroics"]
  },
  "differentiation": "Keeps action within realistic emergency logistics.",
  "recommended_style_palette_id": "STYLE-200003",
  "risk_flags": "intense scenes"
}
```

## Expected Failure
- `risk_flags` must be an array of strings, not a string.

## Repo Basis
- `risk_flags` type in `concept_packet.schema.json`.

## Assumptions
None.
