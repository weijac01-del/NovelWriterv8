# Foundational Non-Identical/Uncertain Recovery Audit Report
Date: 2026-03-26 (UTC)
Scope: foundational product files + governance + workflows + schemas + libraries + QA + rubrics + indexes.

## Method
1. Loaded `recovery_pass/pass1_manifest.json`.
2. Filtered only `present_but_not_identical_files` and `unmatched_or_uncertain_files`.
3. Restricted to requested foundational scope.
4. Compared old vs live length (lines/chars) and content to identify where old appears materially richer/more operationally useful.

## Coverage
- Total pass1 entries in non-identical/uncertain classes: **14**
- In-scope entries found: **2**

## In-Scope Findings
| Classification | Live path | Old path | Old lines | Live lines | Old chars | Live chars | Old materially richer? |
|---|---|---|---:|---:|---:|---:|---|
| `present_but_not_identical_files` | `START_HERE.md` | `oldsourcematerial/START_HERE.md` | 59 | 89 | 1875 | 3603 | No |
| `present_but_not_identical_files` | `indexes/SCHEMAS_INDEX.md` | `oldsourcematerial/indexes/SCHEMAS_INDEX.md` | 39 | 40 | 1618 | 1697 | No |

## Result
- Cases where old file appears materially richer while non-identical/uncertain: **0**
- No in-scope cases met the “old materially richer” threshold in these classes.

## Notes
- `unmatched_or_uncertain_files` had no in-scope foundational entries in pass1.
- This report complements `foundation_false_identical_audit.md` (which covered only `identical_files`).
