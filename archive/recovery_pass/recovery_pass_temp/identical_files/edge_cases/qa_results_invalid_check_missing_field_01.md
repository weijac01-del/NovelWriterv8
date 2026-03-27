# QA Results — Invalid Check Missing Field 01

**Artifact:** QA Results

## Payload (JSON)
```json
{
  "metadata": {
    "id": "QA-800002",
    "type": "qa_results",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-05",
    "updated": "2025-03-05",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Check missing remediation.",
    "tags": ["qa"]
  },
  "target_id": "CH-0102",
  "overall_status": "fail",
  "checks": [
    {
      "check": "Continuity",
      "status": "fail",
      "severity": "high",
      "notes": "Timeline inconsistency detected."
    }
  ]
}
```

## Expected Failure
- `checks[0]` missing required field `remediation`.

## Repo Basis
- `QaCheckResult` required fields in `qa_results.schema.json`.

## Assumptions
None.
