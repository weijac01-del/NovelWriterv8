# Agent QA Notes (Recommendations Only)

## Summary
These are non-blocking recommendations based on gaps found while creating fixtures and test cases. No schema or QA suite files were modified.

## Recommendations
1. **Add a topic signal schema** (`topic_signal.schema.json`).
   - Capture required fields such as `signal_title`, `signal_summary`, `rationale`, `score`, `risk_flags`, and `sources`.
   - Define `score` range constraints (e.g., 0.0–1.0) and enumerate allowed `risk_flags` if desired.

2. **Add a chapter packet schema** (`chapter_packet.schema.json`).
   - Formalize required narrative fields (`chapter_number`, `chapter_title`, `pov`, `summary`, `content`, `continuity_updates`, `qa_results_id`).
   - Reuse `BaseMetadata` and the shared ID pattern for linked artifacts.

3. **Document QA suites in a `/qa/` directory** to formalize module-level checks.
   - Even lightweight markdown checklists would remove ambiguity for trend/style/spec/draft/revision QA expectations.
