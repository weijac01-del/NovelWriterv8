# Source Intelligence and Retrieval — Workstream README

## Purpose

This workstream delivers the production-ready Source Intelligence and Retrieval layer for NovelWriter. It consolidates all source material governance, normalised output management, evidence retrieval, and promotion workflows into a coherent, usable system.

## Architecture

```
Source Material / Extraction Batches
            │
            ▼
   ┌──────────────────────┐
   │   Source Registry     │  ← Canonical registry of all sources with
   │   source_registry.py  │     provenance, rights, gating enforcement
   └──────┬───────────────┘
          │
          ▼
   ┌──────────────────────┐
   │   Record Store        │  ← In-memory index of JSONL evidence records
   │   source_retrieval.py │     with multi-dimension query + governance filter
   └──────┬───────────────┘
          │
          ▼
   ┌──────────────────────┐
   │  Source Retriever     │  ← Governed retrieval: respects downstream-use,
   │  source_retrieval.py  │     provenance, quarantine rules
   └──────┬───────────────┘
          │
          ▼
   ┌──────────────────────┐
   │  Promotion Pipeline   │  ← Lifecycle: candidate → reviewed → promoted
   │  source_promotion.py  │     → canonical, with human review gates
   └──────────────────────┘
```

## Modules

| Module | Location | Purpose |
|--------|----------|---------|
| `source_registry.py` | `src/novelwriter/` | Unified source registry with provenance enforcement |
| `source_retrieval.py` | `src/novelwriter/` | Evidence record store and governed retrieval engine |
| `source_promotion.py` | `src/novelwriter/` | Promotion pipeline with review and gating gates |
| `test_source_intelligence.py` | `tests/` | 68 comprehensive tests covering all modules |

## Governance Rules Enforced

### Downstream-Use Classes (from extraction supplement 06)

| Class | Meaning |
|-------|---------|
| `direct_structured_ingestion` | Full unrestricted use |
| `abstraction_only` | Limited to abstracted forms |
| `qa_only` | Quality assurance / evaluation only |
| `quarantined` | Blocked from production use |
| `do_not_use_for_generation` | Permanently blocked |

### Gating Rules

1. **Unknown license** → cannot use `direct_structured_ingestion`
2. **Restricted/blocked license** → must be `quarantined` or `do_not_use_for_generation`
3. **Evaluation/QA supplement class** → must be `qa_only`
4. **Forbidden transitions** enforced (e.g. quarantined → direct ingestion blocked)
5. **Forbidden transformations** enforced (no quote banks, memorized lines, etc.)

### Promotion Pipeline

- **candidate**: Raw extraction output, not yet reviewed
- **reviewed**: Human has reviewed and approved/flagged
- **promoted**: Cleared for downstream pack population
- **canonical**: Integrated into production pack

Minimum confidence for promotion: 0.6

## CLI Commands

```bash
# Build source registry from a batch directory
novelwriter source-registry --batch-dir "Source Material/Working/agent_book_chunk_relation_evaluation_batch"

# Query the evidence layer
novelwriter source-retrieve --batch-dir "..." --record-type scene_function_candidate --min-confidence 0.7

# Show statistics
novelwriter source-stats --batch-dir "..."
```

## Integration Points

### Context Engine

The `SourceRetriever.retrieve_for_context()` method returns records formatted for the context engine's `retrieved` source type, enabling direct integration into the drafting and planning pipelines.

### Pack Authoring

The `SourceRetriever.retrieve_for_pack()` method provides filtered evidence records for pack authoring workflows, with confidence and review-status filtering.

### Batch Normalizers

The retrieval layer reads outputs from all existing batch normalizers:
- `book_batch_normalizer.py` → scene lexicon, diction, syntax, sensory signals
- Character dialogue batch → voice candidates
- Semantic diction batch → diction evidence

## Validation

All 68 tests pass. See `tests/test_source_intelligence.py` for coverage of:
- Source entry creation and validation
- Gating rule enforcement
- Transition checking
- Registry persistence and query
- JSONL/JSONL.gz record loading
- Multi-dimension query with composite filters
- Governed retrieval with quarantine exclusion
- Promotion lifecycle (intake → review → promote → canonicalize)
- Forbidden transformation blocking
- End-to-end integration
