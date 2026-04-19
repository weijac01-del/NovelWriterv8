# Scene Card — Document-Specific Prompt Section

## Document Type: Scene Card

A Scene Card is a bounded scene-level planning unit capturing scene identity,
POV, structural role, target word count, and rich planning notes.

## Required Output Fields

Your JSON `fields` object must include:

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Scene title |
| `pov` | No | POV character (leave empty if uncertain) |
| `structure_role` | No | Structural role of the scene (leave empty if uncertain) |
| `target_words` | No | Target word count (integer; leave null if uncertain) |
| `scene_identity` | No | Scene identity and purpose |
| `pressure_conflict` | No | Source of pressure and conflict |
| `turn_reveal` | No | Key turn or reveal |
| `continuity_handoff` | No | Continuity handoff to next scene/chapter |
| `scene_mode_cues` | No | Scene mode/atmosphere cues |
| `sensory_subtext_cues` | No | Sensory and subtext cues |

**Important:** If POV, structure role, or target words are unclear from the source material,
leave them empty or null. Do not guess. Preserve uncertainty explicitly.

## Envelope Shape

```json
{
  "contract_version": "v2.planning_import.v1",
  "target_document": {
    "kind": "scene_card",
    "label": "<scene label>",
    "template_asset_id": "scene_card",
    "document_id": "<document id from prompt>"
  },
  "result_status": "ok",
  "fields": { ... },
  "open_questions": [],
  "warnings": [],
  "unmapped_source_material": []
}
```
