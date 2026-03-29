---
id: PROMPT-REVISION-PACKET
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
type: prompt
depends_on: [SCHEMA-REVISION-PACKET]
tags: [prompt, revision]
provenance:
  source: generated
  rights: owned
summary: Prompt for generating a revision packet payload.
---

# Revision Packet Prompt

## Goal
Generate a Revision Packet that captures the revision pass, issues resolved, and Editorial Review references.

## Instructions
1. Use the locked Blueprint and draft target as authoritative references.
2. Identify issues with severity, status, and proposed fixes.
3. Summarize the revision outcomes in `pass_summary`.
4. Provide stable IDs and references in required fields.
5. Keep compatibility field names such as `spec_id` and `qa_results_ref` unchanged unless a verified schema migration explicitly requires otherwise.
6. Output valid JSON that aligns to `/schemas/revision_packet.md`.

## Input
- Locked Blueprint excerpt
- Draft target excerpt
- Editorial Review results (optional)
- Change log (optional)

## Output Format (JSON)
```json
{
  "metadata": {
    "id": "PKT-REV-000001",
    "type": "revision_packet",
    "status": "active",
    "version": "v1.0",
    "created": "YYYY-MM-DD",
    "updated": "YYYY-MM-DD",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Developmental revision pass for chapter 3.",
    "tags": ["revision", "developmental"]
  },
  "spec_id": "spec_project_20250201_01",
  "spec_revision": "r01",
  "target_ref": "/06_EXPORTS/drafts/chapter_03_v1.md",
  "target_version": "v1.0",
  "revision_pass": "developmental",
  "revision_scope": "chapter",
  "pass_summary": "Resolved pacing issues and tightened midpoint reveal.",
  "issues": [
    {
      "issue_id": "rev_issue_pacing_midpoint",
      "severity": "medium",
      "description": "Chapter 3 pacing stalls during the midpoint reveal.",
      "proposed_fix": "Trim exposition and move reveal to scene end.",
      "status": "resolved"
    }
  ],
  "qa_results_ref": "/qa/results/chapter_03_dev_pass.json",
  "change_log_ref": "/06_EXPORTS/change_logs/revision_log_v1.md"
}
```
