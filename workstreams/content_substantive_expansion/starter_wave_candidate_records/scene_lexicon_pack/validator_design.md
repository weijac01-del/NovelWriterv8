# Validator Design — Fifth Corrective Pass

## Purpose

The validator must detect structural template reuse at multiple levels:
1. Exact opener duplication
2. Post-lead normalized-logic collision
3. Combinatoric grammar (rotating operator families)
4. Stitched-field recipes (recurring field-assembly patterns)
5. Generic closer reuse
6. Higher-order compositional grammar (label-preposition patterns)

## Detection Layers

### Layer 1: Opener Peak Detection
- Extract first 5 words of each tracked field for all records
- Count frequency of each opener
- Flag: any opener appearing more than 15% of records (>15 for 100-record pack)

### Layer 2: Post-Lead Logic Collision
- Extract words 6–30 of each tracked field
- Normalize (lowercase, collapse whitespace)
- Check for exact matches across same-subtype and same-family pairs
- Flag: any match indicates slot substitution

### Layer 3: Operator Pattern Detection
- Regex: `\b(note|warning|pressure|angle|test)\s+(on|for)\b` at field boundaries
- Count occurrences per record
- Flag: any record using these as structural operators (not incidental prose)

### Layer 4: Generic Closer Detection
- Maintain a blocklist of known reusable closers:
  - "That is the logic this record is trying to preserve"
  - "the scene earns this record if"
  - "a good fix writes"
  - "build the request around friction, not mood"
  - "the clean rewrite path is"
  - "earns its keep by"
- Flag: any occurrence

### Layer 5: Label-Preposition Pattern Detection
- Regex: `^(\w[\w\s]+ (?:note|warning|pressure|angle|test) (?:on|for) [\w\s]+):`
- Applied to the start of each tracked field
- Flag: any match (indicates operator-label field architecture)

### Layer 6: Stitched Recipe Detection
- For each record, check whether fields follow a consistent 3-part structure:
  - Sentence 1: affordance-derived
  - Sentence 2: continuity-risk-derived
  - Sentence 3: generic interpretive closer
- Flag: more than 20% of records sharing the same structural recipe

### Layer 7: Compositional Grammar Detection
- For each field across all records, cluster by sentence count and clause structure
- Flag: any structural cluster containing more than 15% of records

## Tracked Fields

- `definition`
- `narrative_function`
- `emotional_pressure_profile.baseline`
- `dialogue_effect`
- `pacing_effect`
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[0].guidance` (prompt_guidance)

## Acceptance Criteria

A pack passes structural diversity validation when:
1. No opener peak exceeds 15% (15 records for a 100-record pack)
2. No same-subtype or same-family pair shares more than 2 opener fields
3. Zero operator-label patterns detected
4. Zero generic closer matches
5. No structural recipe shared by more than 20% of records

## Current Pack Status

- Opener peaks: max 11 (11%) — PASS
- Strongest pair: 1 shared opener field — PASS
- Operator labels: 0 — PASS
- Generic closers: 0 — PASS
- Stitched recipes: eliminated — PASS
