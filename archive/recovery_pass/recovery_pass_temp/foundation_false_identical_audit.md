# Foundational False-Identical Audit Report
Date: 2026-03-26 (UTC)
Scope: foundational product files + governance + workflows + schemas + libraries + QA + rubrics + indexes.

## Method
1. Loaded `recovery_pass/pass1_manifest.json`.
2. Filtered entries where `classification == "identical_files"` and live path is in scope.
3. Re-compared old vs current file contents byte-for-byte (UTF-8 text read, ignoring decode errors).
4. Flag criterion: old file is materially richer/longer/useful **and** content is not equal despite "identical" label.

## Results
- In-scope files classified as identical: **318**
- In-scope files successfully re-checked: **318**
- False "identical" cases found: **0**

No false-identical cases were found in the requested scope.

## Notes
- This audit intentionally ignores files classified as `present_but_not_identical` or `unmatched_or_uncertain`; those are outside the false-identical question.
- If needed, a second audit can rank non-identical files by operational richness delta.
