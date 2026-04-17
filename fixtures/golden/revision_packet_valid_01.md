# Revision Packet — Valid 01

> Historical / compatibility-only fixture.
> `revision_packet` is retired from the active schema registry on the current default branch.
> Keep this fixture only for archived-schema compatibility and historical interpretation.

**Artifact:** Revision Packet

## Payload (JSON)
```json
{
  "metadata": {
    "id": "PKT-REV-000101",
    "type": "revision_packet",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-02",
    "updated": "2025-02-02",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Continuity revision pass for chapters 5-6.",
    "tags": ["revision", "continuity"]
  },
  "spec_id": "spec_mystery_20250202_01",
  "spec_revision": "r02",
  "target_ref": "/06_EXPORTS/drafts/chapters_05_06_v1.md",
  "target_version": "v1.0",
  "revision_pass": "continuity",
  "revision_scope": "manuscript",
  "pass_summary": "Aligned timeline details and corrected location continuity.",
  "issues": [
    {
      "issue_id": "rev_issue_timeline_gap",
      "severity": "high",
      "description": "Timeline contradiction between chapters 5 and 6.",
      "proposed_fix": "Shift the timeline note to align with travel duration.",
      "status": "resolved"
    }
  ],
  "qa_results_ref": "/qa/results/continuity_pass_v1.json",
  "change_log_ref": "/06_EXPORTS/change_logs/continuity_pass_v1.md"
}
```

## Repo Basis
- `metadata` required fields and enums from `pipeline/03_PIPELINE/schemas/archived/revision_packet.schema.json`.
- Required fields: `spec_id`, `spec_revision`, `target_ref`, `target_version`, `revision_pass`, `revision_scope`, `pass_summary`, `issues`.

## Assumptions
None.
