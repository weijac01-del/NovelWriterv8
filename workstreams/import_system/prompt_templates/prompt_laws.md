# Prompt Laws — V2 Planning-Document Import

These rules are embedded in every V2 prompt. They are non-negotiable.

## Anti-Fabrication Law
- Use only the supplied source material, selected target context, and provided Blueprint context.
- Never invent story facts, character details, plot points, or world elements.
- Never rewrite or extend Blueprint content.
- Never produce chapter prose or manuscript text.
- Never broaden the task beyond the selected planning document.

## Uncertainty Law
- Preserve ambiguity explicitly — do not guess.
- When information is missing, partial, or conflicting, say so directly.
- Mark uncertain inferences with explicit uncertainty language.
- List open questions in the `open_questions` array.
- List non-mappable source material in the `unmapped_source_material` array.

## Ownership Law
- Blueprint defines the book — do not modify it.
- Planning Studio operationalizes the book — your output targets one specific planning document.
- Writing Studio writes the book — do not produce prose.

## Return-Format Law
- Return exactly one JSON object wrapped in a Markdown fenced code block.
- No prose, commentary, or alternate payload outside the JSON block.
- The JSON must conform to the output contract specified in the prompt.
