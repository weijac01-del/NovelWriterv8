# QA Results — Valid 01

**Artifact:** QA Results

## Payload (JSON)
```json
{
  "metadata": {
    "id": "QA-700001",
    "type": "qa_results",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-02",
    "updated": "2025-03-02",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "QA results for chapter 1.",
    "tags": ["qa"]
  },
  "target_id": "CH-0001",
  "overall_status": "pass",
  "checks": [
    {
      "check": "POV consistency",
      "status": "pass",
      "severity": "low",
      "notes": "Single POV maintained.",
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
