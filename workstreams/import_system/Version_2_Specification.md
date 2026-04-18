# NovelWriter v7 — V2 Planning-Document Prompt-Pack Support
Status: proposed workstream specification and phased implementation plan  
Repository: `PMJAK/NovelWriterv7`  
Scope: broad V2 product definition plus phased implementation plan covering all waves  
Authority posture: forward-looking workstream spec; does not supersede architecture canon or current-state truth until adopted

---

# 1. Purpose

This document defines the corrected V2 feature family for NovelWriter v7.

V2 is **not** a narrow one-target feature at the product level. V2 is a **broad per-document Planning Studio prompt-pack and external-AI import system**. The product architecture spans all current Planning Studio document families. The implementation sequence is phased so the system can land safely and honestly.

This document therefore does two things at once:

1. defines the full V2 product architecture across all supported Planning Studio document families, and  
2. defines the phased implementation plan by wave, starting with Chapter Packets and extending to the other planning document types.

This is the corrected framing intended to preserve the original product intent while keeping implementation disciplined.

---

# 2. V2 product definition

V2 is a **per-document Planning Studio external-AI prompt-pack workflow**.

The canonical V2 user flow is:

1. the user opens Planning Studio,
2. the user selects one planning document,
3. the user clicks a prompt-generation action,
4. the app assembles Blueprint and project context appropriate to that selected document,
5. the app downloads a prompt file,
6. the user takes that prompt and their offline material to an external AI,
7. the external AI returns one structured result file,
8. the user uploads that result file back into NovelWriter for the same selected planning document,
9. the app validates, classifies, previews, and reviews the result,
10. the user approves or cancels,
11. the app commits only the allowed writable result into that same selected Planning Studio document.

V2 is therefore:

- per-document,
- Planning Studio only,
- Blueprint-contextual,
- external-AI-driven,
- review-before-commit,
- contract-first.

V2 is not:

- project-wide ingestion,
- Blueprint authoring or Blueprint import,
- Writing Studio prose import,
- in-app AI execution,
- cross-document synthesis,
- random multi-file reconciliation,
- or project-wide orchestration.

---

# 3. Governing product law

The V2 system must obey these rules everywhere.

## 3.1 Surface ownership

- Blueprint defines the book.
- Planning Studio operationalizes the book.
- Writing Studio writes the book.

## 3.2 Blueprint rule

- Blueprint remains manual.
- Blueprint is context only for V2.
- Blueprint is not an import target in V2.
- V2 must never create, rewrite, or silently infer authoritative Blueprint content.

## 3.3 Planning Studio rule

- V2 is strictly document-local inside Planning Studio.
- The selected planning document is the authoritative target.
- The returned file must never redirect the target to another document.

## 3.4 Anti-fake-state rule

- The system must not pretend that richer governed template fields are already live persisted fields if the current live save surface does not support them.
- The system must not silently drop important returned content.
- The system must not silently guess target identity, field values, or missing story facts.
- When information is missing, partial, or conflicting, the system must say so directly.

## 3.5 Uncertainty rule

- ambiguity is a first-class status,
- warnings are explicit,
- open questions are explicit,
- unmapped source material is explicit,
- and failure must be visible rather than smoothed over.

---

# 4. Current Planning Studio document inventory

The V2 architecture covers all four current Planning Studio document families:

1. Chapter Packets  
2. Scene Cards  
3. Sequence Notes  
4. Planning Notes  

The implementation rollout is phased, but the architecture is broad from the start.

---

# 5. Corrected scope model

## 5.1 Broad V2 product scope

V2 as a product family includes:

- one shared prompt-generation platform,
- one shared Blueprint context-assembly system,
- one shared returned-file envelope,
- one shared validation and classification model,
- one shared review-before-commit model,
- and four document-specific contract families:
  - Chapter Packet
  - Scene Card
  - Sequence Notes
  - Planning Notes

## 5.2 Phased implementation scope

The implementation should land in waves:

- **Wave 1:** Chapter Packets
- **Wave 2:** Scene Cards
- **Wave 3:** Planning Notes
- **Wave 4:** Sequence Notes

That means the codebase should gain the broad reusable V2 platform first, while live end-to-end support is enabled incrementally per document family.

---

# 6. Product goals

V2 exists to solve a very specific problem:

Users may already have offline planning material for one planning document. NovelWriter should be able to:

- generate the right context-aware prompt,
- define the exact returned contract,
- accept the result safely,
- and import it into the correct Planning Studio target.

The goals are:

1. deterministic prompt generation,
2. deterministic Blueprint context assembly,
3. deterministic returned-file validation,
4. deterministic mapping into the selected document,
5. explicit preservation of uncertainty and non-mappable content,
6. reuse of this contract layer later in V3 when the AI execution step moves inside the app.

---

# 7. High-level architecture

V2 consists of seven logical layers.

## 7.1 Target selection layer

The user must start from an already selected Planning Studio document. There is no global V2 import launcher in this version family.

## 7.2 Context assembly layer

The app assembles:

- selected target identity,
- selected target current saved state,
- relevant Blueprint context,
- relevant project setup context,
- optional user-supplied supplementary context.

## 7.3 Prompt generation layer

The app renders a Markdown prompt file from:

- a shared prompt skeleton,
- a document-specific prompt template,
- a document-specific context profile,
- and the shared/output contract definitions.

## 7.4 External execution layer

The user runs the prompt and their source material in an external AI environment. NovelWriter does not run the AI in V2.

## 7.5 Return-file intake layer

The user uploads a returned result file to the same selected planning document.

## 7.6 Validation and review layer

The app parses, validates, classifies, and previews the result.

## 7.7 Commit layer

On approval, the app commits only the allowed live-writable fields to the selected Planning Studio target.

---

# 8. Prompt-template architecture

## 8.1 Template strategy

Use four document-specific prompt templates, not one giant branchy master prompt:

- `chapter_packet`
- `scene_card`
- `sequence_notes`
- `planning_notes`

They should all be assembled from a shared prompt skeleton.

## 8.2 Shared prompt skeleton

The shared prompt skeleton should include:

1. role and task statement  
2. ownership law  
3. selected target identity block  
4. supplied source-material instruction block  
5. Blueprint context block  
6. current-document context block  
7. output contract block  
8. anti-fabrication rules  
9. uncertainty rules  
10. return-format rule  

## 8.3 Fixed prompt-law language

Every prompt must explicitly instruct the external AI to:

- use only the supplied source material, selected target context, and provided Blueprint context,
- never invent story facts,
- never rewrite Blueprint,
- never produce chapter prose,
- never broaden the task beyond the selected planning document,
- preserve ambiguity explicitly,
- preserve non-mappable source explicitly,
- return exactly one JSON payload and nothing else.

## 8.4 Prompt file format

The prompt should download as Markdown.

The returned result must be JSON.

---

# 9. Blueprint context assembly system

## 9.1 Blueprint section model

The context assembler works from the canonical seven-section Blueprint model:

1. Premise & Positioning  
2. Story Structure  
3. Cast  
4. World & Continuity  
5. Chapter Spine  
6. Style & Editorial Intent  
7. Revision Guardrails  

## 9.2 Source-of-truth order

Blueprint context should be resolved in this order:

1. canonical current Blueprint section data,
2. compatibility fallback only when canonical section data is unavailable,
3. never arbitrary artifacts as ordinary prompt context.

## 9.3 Normalized internal Blueprint payload

Before document-specific filtering, Blueprint should normalize into one internal story-facing object with:

- project summary,
- source mode,
- missing section list,
- section status map,
- normalized section payloads.

This normalized structure is internal only. It is not the user-facing prompt and not the returned contract.

## 9.4 Global exclusions

The context assembler must exclude:

- raw runtime metadata,
- artifact IDs,
- governance state,
- review state,
- route names,
- raw child-document envelope metadata,
- prompt-polluting compatibility detail,
- unrelated persistence nouns.

## 9.5 Compression rules

Blueprint content must be compressed before target filtering.

### Premise & Positioning
Keep high-signal narrative anchors. Compress concept and synopsis. Exclude trope bundles, comps, and series strategy by default.

### Story Structure
Keep structure model, conflict, themes, beat model, act summaries, midpoint, climax, and theme statement. Compress long framework notes. Exclude twist-budget by default.

### Cast
Keep protagonist anchor, compact character identity, compact relationship dynamics. Exclude raw IDs and full character biography detail by default.

### World & Continuity
Keep setting, overview, locations, rules, compact world-rule summaries. Exclude raw IDs and verbose enforcement notes by default.

### Chapter Spine
Keep chapter targets, target word count, chapter count, POV plan, and cliffhanger cadence.

### Style & Editorial Intent
Keep tone, POV, narrative style, pacing feel, reader experience goal, and stylistic non-negotiables. Compress verbose prose.

### Revision Guardrails
Keep only a compact priority/goal/guardrail bundle and non-regression constraints.

---

# 10. Document-specific Blueprint context profiles

## 10.1 Chapter Packet profile

### Why
Chapter Packets are the primary operational drafting brief per chapter.

### Primary Blueprint context
- Chapter Spine
- Story Structure
- Premise & Positioning

### Secondary Blueprint context
- Cast
- World & Continuity
- Style & Editorial Intent
- Revision Guardrails

### Payload guidance
Include:
- compressed story pressure and promise,
- compressed macro-turn and local chapter movement,
- selected chapter-spine context,
- relevant cast pressure lines,
- relevant continuity constraints,
- only the style and guardrail material that actually impacts the selected chapter.

## 10.2 Scene Card profile

### Why
Scene Cards are bounded scene-level planning units.

### Primary Blueprint context
- Chapter Spine
- Story Structure

### Secondary Blueprint context
- Cast
- World & Continuity
- Style & Editorial Intent

### Payload guidance
Include:
- chapter-local purpose,
- local story-structure function,
- active POV and relational pressure,
- scene-relevant continuity facts,
- minimal style context.

## 10.3 Sequence Notes profile

### Why
Sequence Notes are about order, causality, escalation, and reveal timing.

### Primary Blueprint context
- Story Structure
- Chapter Spine

### Secondary Blueprint context
- Premise & Positioning
- Cast
- World & Continuity

### Payload guidance
Include:
- relevant macro-turn chain,
- affected chapter-spine stretch,
- current ordering and escalation context,
- local reveal and causality constraints.

## 10.4 Planning Notes profile

### Why
Planning Notes are scope-sensitive and intentionally bounded.

### Primary Blueprint context
Scope-dependent only.

### Routing guidance
- character-logic note -> Cast
- continuity note -> World & Continuity
- structure-adjustment note -> Story Structure + Chapter Spine
- chapter-problem note -> Chapter Spine + local Story Structure
- style/exposition note -> Style & Editorial Intent

### Payload guidance
Keep Blueprint context minimal unless the note scope specifically requires more.

---

# 11. Shared return-file envelope

All V2 returned files should use one shared JSON envelope.

```json
{
  "contract_version": "v2.planning_import.v1",
  "target_document": {
    "kind": "chapter_packet | scene_card | sequence_notes | planning_notes",
    "label": "Writer-facing document label",
    "template_asset_id": "governed template asset id",
    "document_id": "selected document id from NovelWriter"
  },
  "result_status": "ok | insufficient_source | conflicted_source",
  "fields": {},
  "open_questions": [],
  "warnings": [],
  "unmapped_source_material": []
}
```

## 11.1 Envelope rules

- `contract_version` is required.
- `target_document.kind` is required.
- `target_document.template_asset_id` is required.
- `target_document.document_id` is required.
- `result_status` is required.
- `fields` is required.
- `open_questions`, `warnings`, and `unmapped_source_material` must always be present, even if empty.

## 11.2 Parser input rules

The importer may accept either:
- a raw `.json` file, or
- a Markdown file containing exactly one fenced JSON block and no competing payload.

## 11.3 Non-negotiable formatting rule

No prose explanation, postscript, commentary, or alternate payload may appear outside the JSON block.

---

# 12. Paired contract model

Each planning document type needs two linked contracts.

## 12.1 External Return Contract (ERC)

The strict JSON shape the external AI must return.

Purpose:
- stable AI-facing contract,
- captures governed planning semantics,
- reusable later in V3.

## 12.2 Import Acceptance Contract (IAC)

The importer-owned contract that validates the ERC and maps it into the live writable product surface.

Purpose:
- define what is actually importable now,
- define what must be synthesized into longform note bodies,
- define what is read-only or system-owned,
- prevent fake completion.

---

# 13. Document-specific contract families

# 13A. Chapter Packet

## 13A.1 Product role

Operational chapter-level drafting brief. Broadest Blueprint context. Richest planning semantics. First implementation wave.

## 13A.2 ERC

```json
{
  "title": "",
  "chapter_job": "",
  "opening_state": "",
  "closing_state": "",
  "irreversible_change": "",
  "chapter_end_pull": "",
  "planned_scenes": [
    {
      "scene_label": "",
      "pov": "",
      "scene_job": "",
      "pressure_source": "",
      "turn_or_reveal": "",
      "exit_state": ""
    }
  ],
  "chapter_pacing_mix": "",
  "goal_conflict_chain": "",
  "continuity_checks": [],
  "writing_studio_emphasis": ""
}
```

## 13A.3 ERC required fields when `result_status = ok`

- `title`
- `chapter_job`
- `opening_state`
- `closing_state`
- `planned_scenes`
- `goal_conflict_chain`

Optional:
- `irreversible_change`
- `chapter_end_pull`
- `chapter_pacing_mix`
- `continuity_checks`
- `writing_studio_emphasis`

## 13A.4 IAC

### Importable now
- `title`
- `planning_notes`

### Mapping rule
The importer must synthesize one deterministic structured `planning_notes` body from the richer ERC fields.

### Canonical synthesis structure

```text
Chapter Job
<chapter_job>

Opening State
<opening_state>

Closing State
<closing_state>

Irreversible Change
<irreversible_change>

Chapter-End Pull
<chapter_end_pull>

Planned Scenes
1. <scene_label> — POV: <pov>; Job: <scene_job>; Pressure: <pressure_source>; Turn: <turn_or_reveal>; Exit: <exit_state>
...

Goal / Conflict Chain
<goal_conflict_chain>

Continuity Checks
- <item>
...

Writing Studio Emphasis
<writing_studio_emphasis>
```

## 13A.5 Semantics

A valid Chapter Packet return must communicate:
- the chapter’s function,
- movement from opening to closing state,
- structured scene-level planning or equivalent drafting guidance,
- conflict/pressure chain,
- continuity or drafting handoff value.

---

# 13B. Scene Card

## 13B.1 Product role

Scene-level planning unit. Strongest structured live target after Chapter Packets.

## 13B.2 ERC

The Scene Card ERC should support both explicit typed fields and rich note content.

Recommended field family:

- `title`
- `pov`
- `structure_role`
- `target_words`
- rich scene-planning content fields or structured note sections covering:
  - scene identity
  - pressure/conflict
  - turn/reveal
  - continuity handoff
  - optional scene-mode cues
  - optional sensory/subtext cues

## 13B.3 IAC

### Importable now
- `title`
- `pov`
- `structure_role`
- `target_words`
- `notes`

### Mapping rule
Direct-map live scalar fields. Synthesize the richer remainder into `notes`.

### Key rule
If POV, structure role, or target words are unclear, the importer must not fake certainty. Preserve uncertainty explicitly and leave existing values unchanged where appropriate.

---

# 13C. Sequence Notes

## 13C.1 Product role

Sequence-level planning and refinement document focused on order, reveal timing, escalation, and structural flow.

## 13C.2 ERC

Use a sectioned-note contract with semantic sections such as:
- sequence scope
- ordering logic
- causality and escalation
- planned changes
- weak links
- redundancy/drag risks

## 13C.3 IAC

### Importable now
- one `notes` body

### Mapping rule
Synthesize the structured sequence content into one deterministic note body.

### Key rule
Do not fake a fully persisted structured sequence object when the live surface is still one note document.

---

# 13D. Planning Notes

## 13D.1 Product role

Bounded execution-oriented planning support note.

## 13D.2 ERC

Use a bounded sectioned-note contract with sections such as:
- note context
- note content
- linked scope
- downstream action
- optional working answer

## 13D.3 IAC

### Importable now
- one `notes` body

### Mapping rule
Synthesize the structured note content into one deterministic note body.

### Key rule
Planning Notes must not become:
- Blueprint dumping,
- prose drafting,
- admin journaling,
- or an unbounded catch-all scratchpad.

---

# 14. Classification model

Every parsed returned file must classify into one of four states:

- Acceptable
- Incomplete
- Ambiguous
- Malformed

## 14.1 Acceptable

All of the following are true:
- parseable,
- matches one supported document kind,
- consistent with the selected target,
- contains enough semantic content for that document type,
- preserves non-mappable material explicitly,
- nothing important appears to be silently dropped.

## 14.2 Incomplete

The result is parseable and target-consistent but too shallow, too generic, or too summary-like to serve the real planning purpose of that document type.

## 14.3 Ambiguous

The result:
- plausibly maps to more than one target,
- spans multiple chapters or scenes for a single selected target,
- materially conflicts with selected target identity,
- or blurs document boundaries enough that commit would amount to guessing.

## 14.4 Malformed

The result has:
- JSON syntax errors,
- wrong top-level shape,
- missing required keys,
- wrong field types,
- invalid section identifiers,
- multiple competing payloads,
- unsafe unexpected content,
- or prose outside the JSON block.

---

# 15. Review-before-commit system

The review system should be shared across all V2 document families.

## 15.1 Required review elements

- selected target summary,
- result status,
- parsed fields,
- synthesized live-write preview,
- warnings,
- open questions,
- unmapped source material,
- validation failures,
- approve / cancel actions.

## 15.2 Review behavior

- Acceptable -> allow approval
- Incomplete -> surface clearly; approval policy may be restricted
- Ambiguous -> no silent approval
- Malformed -> block commit

## 15.3 No-fake-certainty rule

The app must not auto-commit ambiguous or malformed results and must not blur uncertainty into apparent certainty.

---

# 16. Commit rules

The commit layer must:

- validate against the IAC,
- write only to the selected Planning Studio document,
- write only the live-writable fields allowed for that type,
- synthesize rich content into longform bodies where necessary,
- preserve non-mappable material explicitly,
- never mutate Blueprint,
- never mutate Writing Studio prose.

---

# 17. Shared repository structure recommendation

Suggested workstream package:

- `workstreams/import_system/V2_PLANNING_PROMPT_PACK_SPEC.md`
- `workstreams/import_system/V2_PLANNING_PROMPT_PACK_IMPLEMENTATION_PLAN.md`
- `workstreams/import_system/prompt_templates/chapter_packet_prompt.md`
- `workstreams/import_system/prompt_templates/scene_card_prompt.md`
- `workstreams/import_system/prompt_templates/sequence_notes_prompt.md`
- `workstreams/import_system/prompt_templates/planning_notes_prompt.md`
- `workstreams/import_system/examples/...`

Suggested implementation-facing code areas:

- shared V2 contracts / envelope types
- shared parser / validator
- shared context assembler
- shared review artifact model
- Planning Studio per-document integrations
- document-specific mappers and synthesis utilities

---

---

# Companion implementation plan

The phased implementation plan for all V2 waves is in the companion document:

- `novelwriter_v7_v2_planning_prompt_pack_implementation_plan_all_waves.md`
