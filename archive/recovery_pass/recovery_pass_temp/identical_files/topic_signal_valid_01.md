# Topic Signal — Valid 01 (Assumed)

**Artifact:** Topic Signal

## Payload (JSON)
```json
{
  "metadata": {
    "id": "SIG-100001",
    "type": "topic_signal",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-25",
    "updated": "2025-02-25",
    "provenance": {
      "source": "generated",
      "rights": "owned"
    },
    "summary": "Trend signal for coastal infrastructure risks.",
    "tags": ["trend", "coastal"]
  },
  "signal_title": "Coastal Signal Resilience",
  "signal_summary": "Interest in how remote coastal facilities manage extreme storms.",
  "rationale": "Fits maritime mystery seeds and highlights real-world stakes.",
  "score": 0.78,
  "risk_flags": ["extreme weather"],
  "sources": ["internal trend scan 2025-02"]
}
```

## Repo Basis
- No topic signal schema in repo; fields are assumed for fixture coverage.

## Assumptions
- Assumed a `topic_signal` payload contains `metadata` plus `signal_title`, `signal_summary`, `rationale`, `score`, `risk_flags`, and `sources`.
- Assumed `score` is a 0.0–1.0 float.
