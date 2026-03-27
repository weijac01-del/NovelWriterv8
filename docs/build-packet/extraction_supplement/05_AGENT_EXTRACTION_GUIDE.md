# Agent Extraction Guide

## Purpose

This file tells AI agents what to extract now from the supplemental source classes.

## Guiding principle

Agents should prioritize **maximum structured raw extraction** while respecting the fixed packet’s architecture.

That means agents should extract:
- records
- fields
- tables
- graph objects
- candidate abstractions
- provenance
- risk metadata

They should not try to author final polished later-wave packs unless explicitly asked.

## What agents should extract for voice-pack support

Extract now:
- speaker or persona labels
- role/archetype labels
- dialogue-style tendencies
- lexical preferences
- avoided terms / taboo phrases if visible
- cadence indicators
- interruption tendencies
- directness/hedging tendencies
- emotional leakage patterns
- context-specific voice shifts

## What agents should extract for phrase-pattern support

Extract now:
- transition shapes
- scene-exit shapes
- escalation shapes
- interrogation turn shapes
- reveal shapes
- interiority pressure shapes
- forbidden stock forms
- cliché-prone structural patterns

Always abstract away from exact memorable phrasing.

## What agents should extract for giant persona systems

Extract now:
- persona IDs
- archetype labels
- trait clusters
- role clusters
- motive labels
- conflict-style labels
- relation-style labels
- dialogue posture labels
- consistency-change indicators

## What agents should extract for omnibus scene databases

Extract now:
- scene unit IDs
- scene family/function candidates
- scene transitions
- scene move sequences
- tension/intensity state changes
- dialogue/action balance
- sensory emphasis signals if derivable
- reveal/escalation/aftermath markers

## What agents should extract for narrative graphs

Extract now:
- nodes
- edges
- node types
- edge types
- event-role mappings
- relationship strengths or weights if visible
- interaction motifs
- continuity-relevant subgraphs

## Required output style for agent extraction

For each source, agents should try to return:
1. a source manifest
2. raw normalized records
3. candidate/evidence records
4. one synthesis-ready bundle per relevant target family

## What not to do

Do not:
- create quote banks
- preserve long signature passages as the payload
- collapse all extracted records into one undifferentiated JSON blob
- blur terms, patterns, rules, and anti-patterns together
- let giant persona systems become hidden voice-emulation engines
- let scene databases become retrieval proxies for prose

## Immediate use

This guide should let agents perform one-pass raw extraction now while keeping the outputs aligned with the later-wave families.
