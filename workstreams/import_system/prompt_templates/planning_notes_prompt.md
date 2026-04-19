# Planning Notes — Document-Specific Prompt Section

## Document Type: Planning Notes

Planning Notes are bounded, execution-oriented planning support notes.
They must remain focused and actionable — not a general-purpose scratchpad
or a Blueprint dump.

## Required Output Fields

Your JSON `fields` object must include:

| Field | Required | Description |
|-------|----------|-------------|
| `note_context` | No | What prompted this planning note |
| `note_content` | Yes | The core planning content |
| `linked_scope` | No | What part of the project this note relates to |
| `downstream_action` | No | What action this note supports |
| `working_answer` | No | Current working answer or resolution |

**Important:** Planning notes must not become:
- Blueprint dumping
- Prose drafting
- Admin journaling
- An unbounded catch-all scratchpad

Keep notes bounded and execution-oriented.

## Envelope Shape

```json
{
  "contract_version": "v2.planning_import.v1",
  "target_document": {
    "kind": "planning_notes",
    "label": "<note label>",
    "template_asset_id": "planning_note",
    "document_id": "<document id from prompt>"
  },
  "result_status": "ok",
  "fields": { ... },
  "open_questions": [],
  "warnings": [],
  "unmapped_source_material": []
}
```
