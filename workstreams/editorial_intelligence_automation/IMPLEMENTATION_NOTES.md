# Editorial Intelligence and Automation — Implementation Notes

## Overview

This workstream implements the production-ready Editorial Intelligence and Automation layer for NovelWriter. It provides governed, traceable editorial intelligence that integrates with the existing pipeline architecture.

## Architecture

### Core Module: `src/novelwriter/editorial_intelligence.py`

The editorial intelligence engine operates as a **post-QA / post-revision enhancement layer** in the Golden Path pipeline. It does not bypass any existing governance gates — it adds intelligence on top of them.

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `EditorialIntelligenceEngine` | Main orchestrator — generates editorial briefs and narrative intelligence reports |
| `EditorialGatekeeper` | Policy engine — validates all automation against governance rules |
| `EditorialDecisionLog` | Governed, append-only log — records every editorial automation decision |
| `StyleConsistencyAnalyzer` | AI-powered style analysis — scores voice, tone, pacing, diction consistency |
| `EditorialBrief` | Primary output — structured intelligence brief per pipeline run |
| `NarrativeIntelligenceReport` | Aggregated narrative intelligence — QA + continuity + editorial signals |

### Governance Model

The editorial intelligence layer enforces the pipeline's governance invariants:

1. **Spec Lock Required** — Editorial automation will not run on unlocked specs (default policy)
2. **QA Gate Optional** — Can be configured to require QA pass before editorial analysis
3. **Decision Limits** — Configurable maximum number of auto-applied decisions per run
4. **Category Restrictions** — Specific editorial categories can be restricted to recommendation-only
5. **Confidence Thresholds** — Auto-apply requires minimum confidence scores

### Decision Types

| Type | Behavior |
|------|----------|
| `auto_applied` | Automatically applied when confidence > threshold and limits not reached |
| `recommendation` | Suggested action — requires human review |
| `gated` | Blocked by governance policy — spec lock, QA pass, etc. |
| `deferred` | Postponed due to auto-decision limit |

## Prompt Definitions

Two new prompt definitions added to `src/novelwriter/ai/prompts/definitions/`:

- **`editorial_style_analysis.prompt.yml`** — Style consistency analysis across chapters
- **`editorial_narrative_analysis.prompt.yml`** — Narrative intelligence combining QA, continuity, and editorial signals

Both are loaded automatically via the existing `PromptRegistry.load_defaults()` mechanism.

## Mock Responses

Two new mock response stages added to `MockAIProvider` for testing and offline development:

- **`editorial_style_analysis`** — Returns structured style consistency scores with findings
- **`editorial_narrative_analysis`** — Returns narrative intelligence with strengths, weaknesses, recommendations, tension arc, theme tracking, and pacing analysis

## Integration

The editorial intelligence engine integrates through the existing `AIExecutor`:

```python
from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode
from novelwriter.editorial_intelligence import EditorialIntelligenceEngine

executor = AIExecutor(AILayerConfig(mode=AIMode.mock))
engine = EditorialIntelligenceEngine(executor=executor)

brief = engine.generate_brief(
    run_id="run-001",
    chapters=[{"chapter_number": "1", "text": "..."}],
    spec_locked=True,
    manuscript_title="Paper Territories",
)

print(f"Quality: {brief.overall_quality_score}")
print(f"Strengths: {brief.strengths}")
print(f"Recommendations: {brief.recommendations}")
```

## Tests

49 tests in `tests/test_editorial_intelligence.py` covering:

- Enum values and model construction
- GatekeeperPolicy defaults and custom configuration
- EditorialGatekeeper policy enforcement (all gate paths)
- EditorialDecisionLog traceability (logging, filtering, persistence)
- StyleConsistencyAnalyzer (with/without chapters, run_id tracing)
- EditorialIntelligenceEngine (brief generation, governance blocking, QA/revision integration, persistence, custom policies)
- NarrativeIntelligenceReport generation

## Files Modified

| File | Change |
|------|--------|
| `src/novelwriter/editorial_intelligence.py` | **NEW** — Core editorial intelligence engine |
| `src/novelwriter/ai/prompts/definitions/editorial_style_analysis.prompt.yml` | **NEW** — Style analysis prompt |
| `src/novelwriter/ai/prompts/definitions/editorial_narrative_analysis.prompt.yml` | **NEW** — Narrative analysis prompt |
| `src/novelwriter/ai/providers/mock.py` | **MODIFIED** — Added 2 mock response stages |
| `tests/test_editorial_intelligence.py` | **NEW** — 49 tests |
| `workstreams/editorial_intelligence_automation/manifest.json` | **NEW** — Workstream manifest |
| `workstreams/editorial_intelligence_automation/IMPLEMENTATION_NOTES.md` | **NEW** — This document |
