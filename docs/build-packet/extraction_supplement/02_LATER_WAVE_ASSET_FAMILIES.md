# Later-Wave Asset Families

## Purpose

This file defines the later-wave families that the extraction round should support in raw form.

## 1. Voice packs

### What a voice pack is

A voice pack is a structured asset that captures durable voice behavior for either:
- an archetypal character type
- or a character-specific voice model

### What extraction should target

Extraction should support fields such as:
- voice label
- voice model type
- idiolect tendencies
- cadence tendencies
- lexical preferences
- taboo phrases or avoided constructions
- dialogue markers
- interiority markers
- emotional leakage patterns
- stress shifts
- class/register markers
- directness/hedging tendencies

### What extraction should not target

Do not treat memorable lines or signature quotes as the payload.

The target is:
- pattern
- preference
- behavior
- register
- constraint

not reusable finished text.

## 2. Phrase-pattern packs

### What a phrase-pattern pack is

A phrase-pattern pack is an originality-safe structural language asset.

It should encode:
- abstract shapes
- transition patterns
- scene-exit patterns
- escalation patterns
- interiority pressure patterns
- rhetorical move templates

It should not encode:
- stock lines
- quotable fragments
- canned emotional sentences
- cool one-liners

### What extraction should target

Extraction should support fields such as:
- pattern family
- goal
- abstract shape
- usage notes
- forbidden forms
- originality rules
- likely anti-patterns
- cliché risks

## 3. Giant persona systems

### What this means

This refers to broad persona or character-description source classes that provide:
- trait bundles
- role bundles
- dialogue behavior signals
- interpersonal style profiles
- conflict styles
- value hierarchies
- speech habits

### Why extract now

These are high-value raw inputs for:
- later voice-pack construction
- character-spec enrichment
- dialogue QA
- persona differentiation

### What extraction should target

Extraction should support:
- persona archetype candidates
- trait clusters
- role labels
- motive labels
- relationship stance candidates
- dialogue posture candidates
- inconsistency markers

## 4. Omnibus scene databases

### What this means

This refers to source classes containing many scenes, scene-like units, or structured scene annotations across books/scripts/dialogue sets.

### Why extract now

These are useful for:
- scene-function mining
- move-pattern mining
- pacing analysis
- tension structure analysis
- scene boundary heuristics
- phrase-pattern derivation

### What extraction should target

Extraction should support:
- scene unit IDs
- scene-function candidates
- scene transition types
- move-pattern candidates
- tension-state candidates
- reveal/escalation/aftermath markers
- scene density metrics

## 5. Massive general-purpose narrative graphs

### What this means

This refers to graph-like resources that model relationships among:
- characters
- events
- frames
- entities
- roles
- conversational turns
- scene units
- causal or narrative links

### Why extract now

These are useful for:
- continuity tools
- relationship modeling
- character interaction systems
- scene-network reasoning
- later QA and validation

### What extraction should target

Extraction should support:
- node tables
- edge tables
- node types
- edge types
- confidence/weight
- graph scope
- source provenance
- graph-to-pack relevance tags

## Governing conclusion

The extraction round should support these later-wave families **as evidence systems**, not as immediate pack-construction obligations.
