# QA Results — Valid 02

**Artifact:** QA Results

## Payload (JSON)
```json
{
  "metadata": {
    "id": "QA-700002",
    "type": "qa_results",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-03",
    "updated": "2025-03-03",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "QA results for chapter 2.",
    "tags": ["qa"]
  },
  "target_id": "CH-0002",
  "overall_status": "fail",
  "checks": [
    {
      "check": "Repetition",
      "status": "fail",
      "severity": "medium",
      "notes": "Repeated phrasing in two adjacent paragraphs.",
      "remediation": "Rephrase the repeated sentences or merge the beats."
    },
    {
      "check": "Continuity",
      "status": "pass",
      "severity": "low",
      "notes": "No continuity breaks detected.",
      "remediation": ""
    }
  ]
}
```

## Repo Basis
- `QaCheckResult` required fields and enums in `qa_results.schema.json`.
- Required fields: `metadata`, `target_id`, `overall_status`, `checks`.

## Assumptions
None.
