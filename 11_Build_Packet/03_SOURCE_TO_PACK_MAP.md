# Source-to-Pack Map

## Purpose

This file maps the best open-source inputs to the relevant pack families.

## Governing principle

External sources should enrich and validate packs.
They should not dictate the architecture.
They should not be used as direct retrieval fuel for copyrighted phrasing.

## High-priority source categories

### A. Fiction corpora
Use for:

- scene distribution analysis
- pacing baselines
- dialogue ratio baselines
- emotional density trends
- scene-function candidate mining

Best examples:

- cleaned Gutenberg derivatives
- fiction-filtered public-domain corpora

Feeds:

- scene lexicon packs
- style QA baselines
- later phrase-pattern abstraction

### B. Book-scale NLP / extraction tools
Use for:

- quote attribution
- character presence tracking
- dialogue structure
- character interaction graphs
- continuity signals

Best examples:

- BookNLP

Feeds:

- voice packs
- dialogue QA
- continuity QA
- scene boundary heuristics

### C. Semantic / lexical resources
Use for:

- event/action classes
- frame-role structure
- emotion labels
- semantic clustering

Best examples:

- VerbNet
- FrameNet tools
- emotion/sentiment lexicon tools

Feeds:

- scene lexicon packs
- QA checks
- scene-function abstraction

### D. Persona / dialogue datasets
Use for:

- dialogue-behavior scaffolding
- character consistency modeling
- persona differentiation

Best examples:

- Synthetic persona dialogue sources
- character-attribute datasets

Feeds:

- voice packs
- dialogue QA
- character-spec enrichment

### E. Domain-specific structured sources
Use for:

- domain authenticity
- vocabulary bands
- jargon filtering
- false-note avoidance

Best examples:

- legal corpora/dictionaries
- cyber ontology sources
- medical public terminology sources
- military terminology sources

Feeds:

- diction packs
- domain QA

## Practical rule

Every source should be tagged by:

- source type
- license/provenance status
- ingestion method
- allowed downstream uses
- related pack families
- QA-only versus generation-adjacent use

## Most important warning

Never let raw source text become a hidden imitation layer.
Only derived, abstracted, originality-safe features should flow into downstream generation.
