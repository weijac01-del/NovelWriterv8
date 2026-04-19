# Chapter Packet — Document-Specific Prompt Section

## Document Type: Chapter Packet

A Chapter Packet is the primary operational drafting brief for one chapter.
It communicates the chapter's function, movement from opening to closing state,
structured scene-level planning, conflict/pressure chain, and continuity handoff.

## Required Output Fields

Your JSON `fields` object must include:

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Chapter title |
| `chapter_job` | Yes | What this chapter must accomplish in the story |
| `opening_state` | Yes | State of affairs at chapter start |
| `closing_state` | Yes | State of affairs at chapter end |
| `planned_scenes` | Yes | Array of scene objects (see below) |
| `goal_conflict_chain` | Yes | The goal/conflict chain driving the chapter |
| `irreversible_change` | No | What changes irreversibly in this chapter |
| `chapter_end_pull` | No | What pulls the reader into the next chapter |
| `chapter_pacing_mix` | No | Pacing texture for the chapter |
| `continuity_checks` | No | Array of continuity items to verify |
| `writing_studio_emphasis` | No | Key emphasis points for the writer |

### Scene Object Shape

Each entry in `planned_scenes` must include:

```json
{
  "scene_label": "Short scene name",
  "pov": "POV character",
  "scene_job": "What this scene accomplishes",
  "pressure_source": "Source of tension/conflict",
  "turn_or_reveal": "Key turn or reveal in the scene",
  "exit_state": "State at scene end"
}
```

## Envelope Shape

```json
{
  "contract_version": "v2.planning_import.v1",
  "target_document": {
    "kind": "chapter_packet",
    "label": "<chapter label>",
    "template_asset_id": "chapter_packet",
    "document_id": "<document id from prompt>"
  },
  "result_status": "ok",
  "fields": { ... },
  "open_questions": [],
  "warnings": [],
  "unmapped_source_material": []
}
```
