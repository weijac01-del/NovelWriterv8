# Topic Signal — Invalid Score Range 01 (Assumed)

**Artifact:** Topic Signal

## Payload (JSON)
```json
{
  "metadata": {
    "id": "SIG-200002",
    "type": "topic_signal",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-28",
    "updated": "2025-02-28",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Score out of assumed range.",
    "tags": ["trend"]
  },
  "signal_title": "Harbor Automation",
  "signal_summary": "Interest in automated ports and labor tension.",
  "rationale": "Pairs with modern economic thrillers.",
  "score": 1.8,
  "risk_flags": [],
  "sources": ["trend brief"]
}
```

## Expected Failure
- Assumed `score` must be between 0.0 and 1.0.

## Repo Basis
- No topic signal schema in repo; failure derived from assumed score constraints.

## Assumptions
- Assumed `score` is a 0.0–1.0 float.
