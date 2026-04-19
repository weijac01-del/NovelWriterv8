# Validator Design — scene_lexicon_pack staging integration

## Goal
Block cross-product template reuse and require irreducible family/subtype distinctness before live integration.

## Rule set required in integration pass
1. **Runtime-summary cross-product template detection**
   - Normalize summary/definition text by removing family and subtype tokens.
   - Fail when ≥8 records share the same normalized summary skeleton.
2. **Provenance template detection**
   - Fail if provenance notes match `Authored for [family] coverage bucket '[subtype]'` or equivalent token-swapped templates.
3. **Same-subtype cross-family scaffold detection**
   - For fixed subtype, compare pairwise Jaccard similarity of action/interaction/pressure fields.
   - Fail when similarity >0.72 after family lexeme stripping.
4. **Same-family cross-subtype scaffold detection**
   - For fixed family, compare subtype pairs.
   - Fail when subtype-specific pressure/action logic overlap >0.70.
5. **Over-reused repair-implication detection**
   - Fail if identical repair_implication object appears in >6 records.
6. **Over-reused downstream-use detection**
   - Fail if identical downstream_use+guidance tuple appears in >10 records.
7. **Repeated phrase-pattern/repair link-target overuse detection**
   - Fail if a single linked target id is used by >20% of pack records.
8. **Family-distinctness failure detection**
   - Maintain required family keyword vectors; each record must hit ≥3 family anchors and include one continuity anchor.
9. **Subtype-distinctness failure detection**
   - Maintain subtype intent vectors; each record must hit subtype action + subtype pressure + subtype continuity markers.
10. **Still describable as scene-mode profile grid detection**
   - Fail if pack can be losslessly summarized as 10x10 subtype/family matrix with one shared scaffold template.
   - Implement by computing scaffold diversity score over definition + downstream + repair + link patterns; threshold must exceed 0.55.

## Fail-open behavior
- Validator must return explicit failure payloads with offending record IDs and similarity traces.
- Never silently downgrade failures to warnings.
