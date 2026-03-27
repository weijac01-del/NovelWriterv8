---
title: "Revision Pass QA Checklist"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision Pass QA Checklist

## Purpose
Ensure revision passes are traceable, aligned to the locked spec, and fully documented.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| checklist_id | string | `qa_revision_*` | yes | n/a | Must be unique | Checklist ID |
| revision_packet_ref | string | path/URI | yes | n/a | Must resolve | Revision Packet reference |
| checks | array | structured | yes | [] | Non-empty | Checklist items |
| completed_at | datetime | ISO-8601 | no | null | Valid date | Completion time |

## Checklist
- [ ] Revision pass type matches `revision_pass`.
- [ ] `spec_id` and `spec_revision` resolve to locked spec.
- [ ] Issues list includes severity and resolution status.
- [ ] Change log reference included for high-severity issues.
- [ ] QA results reference attached when available.

## Validation Rules
- All checklist items must pass before packet is marked `active`.

## Common Failure Modes
- Unresolved issues marked as resolved.
- Missing references to QA results.

## Change Log
- 2026-01-28: Initial revision pass QA checklist defined.
