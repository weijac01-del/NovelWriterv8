---
title: "Revision Packet Template"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision Packet Template

## Purpose
Provide a fillable template for Revision Packet payloads.

## Template
```json
{
  "metadata": {
    "id": "PKT-REV-000000",
    "type": "revision_packet",
    "status": "draft",
    "version": "v1.0",
    "created": "YYYY-MM-DD",
    "updated": "YYYY-MM-DD",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "<short summary>",
    "tags": ["revision"]
  },
  "spec_id": "spec_<slug>_<YYYYMMDD>_<seq>",
  "spec_revision": "r01",
  "target_ref": "<path or URI>",
  "target_version": "v1.0",
  "revision_pass": "developmental",
  "revision_scope": "chapter",
  "pass_summary": "<summary of edits>",
  "issues": [
    {
      "issue_id": "rev_issue_<slug>",
      "severity": "medium",
      "description": "<issue description>",
      "proposed_fix": "<proposed fix>",
      "status": "open"
    }
  ],
  "qa_results_ref": "<path or URI>",
  "change_log_ref": "<path or URI>"
}
```

## Validation Rules
- Populate all required fields before setting `status` to `active`.
- Use stable IDs for `issue_id` entries.

## Change Log
- 2026-01-28: Initial revision packet template defined.
