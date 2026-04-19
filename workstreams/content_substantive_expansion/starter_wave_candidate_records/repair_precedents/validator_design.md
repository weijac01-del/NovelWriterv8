# Validator Design — `repair_precedents` Integration Pass

1. Same-category cross-severity scaffold-duplication check
2. Same-severity cross-category scaffold-duplication check
3. Boilerplate downstream-use reuse check
4. Boilerplate repair-implication reuse check
5. Boilerplate escalation-rule reuse check
6. Boilerplate validation-check reuse check
7. Boilerplate provenance-template check
8. Boilerplate linked-construct/rationale reuse check
9. “severity label changed but actual repair posture did not” check
10. “category label changed but actual repair logic did not” check
11. Runtime-summary duplication check for promoted precedent summaries
12. “still describable as one 10x5 matrix with nouns swapped” failure check

Implement with normalized signatures + fuzzy similarity. Fail open with explicit offending record pairs.
