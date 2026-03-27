---
title: "Revision Packet Canonical Schema"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision Packet Canonical Schema

## Purpose
Define the structured payload for each revision pass, capturing targeted issues, applied edits, and QA references.

## Scope
Revision Packets are created for developmental, continuity, or line passes across chapters or full manuscripts. They must reference the locked Novel Spec and any applicable QA results.

## Stable ID Rules
- **id format:** `revision_packet_<slug>_<YYYYMMDD>_<seq>`
- **id immutability:** IDs never change after creation.

## Versioning Rules
- Semantic versioning `MAJOR.MINOR.PATCH` for the schema.
- Revision packets use `packet_version` to track successive edits.

## Traceability Requirements
- Must reference `spec_id`, `spec_revision`, and the target draft artifact.
- Any resolved issue must retain its original `issue_id`.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `revision_packet_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | Must be <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | Must be >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | Must follow MAJOR.MINOR.PATCH | Schema version |
| source_refs | array | URIs/paths | yes | [] | Each entry must resolve | Provenance pointers |
| rights_flags | array | controlled | yes | [] | Must align with rights policy | Rights/compliance flags |
| tags | array | controlled | no | [] | Must use tag taxonomy | Topical labels |
| status | string | draft/active/retired | yes | draft | Must be valid status | Lifecycle state |
| packet_version | string | `v<NN>` | yes | v01 | Increment on change | Packet version |
| spec_id | string | `spec_*` | yes | n/a | Must resolve | Locked spec |
| spec_revision | string | `r<NN>` | yes | n/a | Must match spec | Spec revision |
| target_ref | string | path/URI | yes | n/a | Must resolve | Draft target |
| target_version | string | SemVer | yes | n/a | Must be valid | Draft version |
| revision_pass | string | developmental/continuity/line | yes | n/a | Allowed set | Pass type |
| revision_scope | string | chapter/manuscript | yes | chapter | Allowed set | Revision scope |
| continuity_ledger_id | string | `continuity_*` | no | null | Required for continuity pass | Continuity link |
| qa_results_ref | string | path/URI | no | null | Must resolve | QA results reference |
| pass_summary | string | free text | yes | n/a | <= 500 chars | High-level summary |
| issues | array | structured | yes | [] | Non-empty | Issue list |
| change_log_ref | string | path/URI | no | null | Must resolve | Change log pointer |

## Validation Rules
- `revision_pass` must match the `revision_scope` requirements.
- Continuity passes require `continuity_ledger_id`.
- `issues` must include at least one entry with `status` set to `resolved`.

## Invariants
- Revision Packets must not modify locked spec fields.
- Issue IDs remain stable across successive packets.

## Common Failure Modes
- Missing QA references for high-severity edits.
- Issue lists that omit resolved changes.
