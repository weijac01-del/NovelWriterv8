# QA Results — Invalid Overall Status 01

**Artifact:** QA Results

## Payload (JSON)
```json
{
  "metadata": {
    "id": "QA-800001",
    "type": "qa_results",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-04",
    "updated": "2025-03-04",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Invalid overall status value.",
    "tags": ["qa"]
  },
  "target_id": "CH-0101",
  "overall_status": "warning",
  "checks": [
    {
      "check": "POV consistency",
      "status": "pass",
      "severity": "low",
      "notes": "Stable POV.",
      "remediation": ""
    }
  ]
}
```

## Expected Failure
- `overall_status` must be `pass` or `fail`.

## Repo Basis
- `overall_status` enum in `qa_results.schema.json`.

## Assumptions
None.
