# Validator Design — voice_pack staging integration

## Scope
Rules for integration pass validation against `libraries/editorial_packs/voice_pack` and promoted runtime catalog entries for `voice_pack`.

## Required rules
1. **Pairwise runtime-summary duplication check**  
   For each archetype pair, compare normalized runtime summaries in `libraries/editorial_packs/promoted_runtime/runtime_option_catalog.json`; fail if identical.
2. **Pairwise stress-shift duplication check**  
   Fail if sibling records in a pair have equal normalized `stress_shift`.
3. **Pairwise repair-implication duplication check**  
   Fail if sibling `repair_implication` objects normalize to the same content.
4. **Pairwise dialogue-marker duplication check**  
   Fail if sorted normalized `dialogue_markers` lists match within a pair.
5. **Pairwise interiority-marker duplication check**  
   Fail if sorted normalized `interiority_markers` lists match within a pair.
6. **Pairwise linked-construct/rationale overuse check**  
   Fail if both sibling records share the same linked target set and rationale skeleton.
7. **Archetype-family same skeleton check**  
   Build a fingerprint over role_context + status_behavior + intimacy_behavior + stress_shift + cadence + lexical preferred terms; fail if sibling fingerprints match.
8. **Pack-wide provenance template check**  
   Fail if provenance notes match template regex `^Authored for voice archetype .+` for all records or if >40% of records are near-identical after role label removal.
9. **Generic role-context check**  
   Fail records with overly generic contexts (e.g., `leadership role`, `high pressure scenario`) using denylist + minimum specificity token checks.
10. **Generic status/intimacy behavior check**  
   Fail records where status/intimacy strings are below specificity threshold (length, unique token count, and banned generic phrase set).

## Integration implementation notes
- Normalize by lowercasing, trimming whitespace, and stripping punctuation.
- Report pair-level diffs with exact offending fields.
- Fail open: on parse/model errors, return explicit error status and stop promotion.
