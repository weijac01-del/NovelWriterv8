# Integration Notes

## What this staging package does
- Rewrites all 100 live records in a staging-only source tree.
- Preserves record IDs and family folders for low-friction integration.
- Adds anti-template language across definition, provenance, downstream uses, and repair implications.

## Integration sequence (later live pass)
1. Run validator rules from `validator_design.md` against staged records.
2. Diff staged `prepared_source_tree` against live source pack.
3. Replace live files only after validator pass is clean.
4. Rebuild promoted runtime outputs and manifest in integration PR (not this pass).
5. Update `docs/CURRENT_STATE.md` in integration PR only if behavior claims change.

## Known limitations
- Linked construct diversity is improved but constrained by existing phrase-pattern and repair-precedent inventories.
- This pass intentionally does not alter live runtime catalogs, tests, or pipeline logic.
