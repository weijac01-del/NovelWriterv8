# Topic Signal — Invalid Missing Summary 01 (Assumed)

**Artifact:** Topic Signal

## Payload (JSON)
```json
{
  "metadata": {
    "id": "SIG-200001",
    "type": "topic_signal",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-27",
    "updated": "2025-02-27",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Missing signal_summary.",
    "tags": ["trend"]
  },
  "signal_title": "Cold Storage Mysteries",
  "rationale": "Supports isolated settings.",
  "score": 0.52,
  "risk_flags": ["isolation"],
  "sources": ["internal scan"]
}
```

## Expected Failure
- Missing assumed field `signal_summary`.

## Repo Basis
- No topic signal schema in repo; failure derived from assumed required fields.

## Assumptions
- Assumed `signal_summary` is required for topic signals.
