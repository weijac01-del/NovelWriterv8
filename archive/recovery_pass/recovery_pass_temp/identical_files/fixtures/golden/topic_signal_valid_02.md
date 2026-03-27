# Topic Signal — Valid 02 (Assumed)

**Artifact:** Topic Signal

## Payload (JSON)
```json
{
  "metadata": {
    "id": "SIG-100002",
    "type": "topic_signal",
    "status": "active",
    "version": "v1.0",
    "created": "2025-02-26",
    "updated": "2025-02-26",
    "provenance": {
      "source": "imported",
      "rights": "licensed"
    },
    "summary": "Trend signal for desert supply lines.",
    "tags": ["trend", "logistics"]
  },
  "signal_title": "Supply Caravan Fragility",
  "signal_summary": "Readers respond to stories about fragile supply networks.",
  "rationale": "Supports survival narratives with clear logistical stakes.",
  "score": 0.64,
  "risk_flags": [],
  "sources": ["market brief 2025-Q1"]
}
```

## Repo Basis
- No topic signal schema in repo; fields are assumed for fixture coverage.

## Assumptions
- Assumed a `topic_signal` payload contains `metadata` plus `signal_title`, `signal_summary`, `rationale`, `score`, `risk_flags`, and `sources`.
- Assumed `score` is a 0.0–1.0 float.
