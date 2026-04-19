# PR22 -> PR23 Carryover Audit (Corrected)

This receipt records what was carried from PR22 and what required substantive correction during PR23 remediation.

## Carried artifacts from PR22 scope

- phrase-pattern validator module and pipeline hook
- phrase-pattern test file scaffold
- seed triage and recovery salvage artifacts
- promoted runtime phrase outputs + runtime option catalog regeneration path

## Defects discovered at PR23 live head

The carried corpus still contained matrix-slot template prose in multiple families (including confession_derailment, false_alignment_before_rupture, hostile_compliance, interruption_seizure, and repair_and_reentry). The carried validator/tests were not strict enough to reject those patterns.

## Corrections applied now

- Rewrote all remaining templated records in those five families with record-specific interaction logic.
- Strengthened validator with explicit template-marker/scaffold rejection rules.
- Added regression tests that model the exact prior defect class (variation A/B/C, failure 1/2/3, family-prefixed move boilerplate, scaffold stem reuse).
- Regenerated promoted runtime phrase outputs from corrected source records.

## Truth statement

PR22 carryover alone was insufficient. This pass includes substantive corpus repair and stricter machine enforcement, not paperwork-only reconciliation.
