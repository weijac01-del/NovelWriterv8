# Integration Notes

- Copy staged files from `prepared_source_tree/libraries/repair_precedents/` into live tree only after validator implementation.
- Validate contract, duplication rules, and link-target existence before promotion.
- Regenerate promoted runtime artifacts only in integration pass.
- Fail open on uncertainty; never auto-fallback to old matrix templates.
