# QA Results — Invalid Target ID Pattern 01

**Artifact:** QA Results

## Payload (JSON)
```json
{
  "metadata": {
    "id": "QA-800003",
    "type": "qa_results",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-06",
    "updated": "2025-03-06",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Target id uses lowercase.",
    "tags": ["qa"]
  },
  "target_id": "ch-0103",
  "overall_status": "pass",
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
- `target_id` must match pattern `^[A-Z0-9]+(?:-[A-Z0-9]+)*$`.

## Repo Basis
- `target_id` pattern in `qa_results.schema.json`.

## Assumptions
None.
