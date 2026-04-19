# Sequence Notes — Document-Specific Prompt Section

## Document Type: Sequence Notes

Sequence Notes capture sequence-level ordering, causality, escalation,
and reveal timing. They are about structural flow across chapters,
not individual chapter planning.

## Required Output Fields

Your JSON `fields` object must include:

| Field | Required | Description |
|-------|----------|-------------|
| `sequence_scope` | Yes | What span of chapters/story this sequence covers |
| `ordering_logic` | No | Why events are in this order |
| `causality_and_escalation` | No | How events cause and escalate each other |
| `planned_changes` | No | Changes planned for the sequence |
| `weak_links` | No | Identified weak links in the sequence |
| `redundancy_drag_risks` | No | Redundancy or pacing drag risks |

**Important:** Sequence notes must preserve sequence-level logic.
Do not degrade into chapter-level planning or Blueprint rewriting.
Keep content bounded to the selected sequence scope.

## Envelope Shape

```json
{
  "contract_version": "v2.planning_import.v1",
  "target_document": {
    "kind": "sequence_notes",
    "label": "<sequence label>",
    "template_asset_id": "sequence_refinement",
    "document_id": "<document id from prompt>"
  },
  "result_status": "ok",
  "fields": { ... },
  "open_questions": [],
  "warnings": [],
  "unmapped_source_material": []
}
```
