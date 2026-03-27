# Topic Signal — Invalid Risk Flags Type 01 (Assumed)

**Artifact:** Topic Signal

## Payload (JSON)
```json
{
  "metadata": {
    "id": "SIG-200003",
    "type": "topic_signal",
    "status": "active",
    "version": "v1.0",
    "created": "2025-03-01",
    "updated": "2025-03-01",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Risk flags are not an array.",
    "tags": ["trend"]
  },
  "signal_title": "Supply Cache Heists",
  "signal_summary": "Stories about contested supply caches.",
  "rationale": "Adds conflict opportunities.",
  "score": 0.41,
  "risk_flags": "resource conflict",
  "sources": ["market brief"]
}
```

## Expected Failure
- Assumed `risk_flags` must be an array of strings.

## Repo Basis
- No topic signal schema in repo; failure derived from assumed field typing.

## Assumptions
- Assumed `risk_flags` is an array of strings.
