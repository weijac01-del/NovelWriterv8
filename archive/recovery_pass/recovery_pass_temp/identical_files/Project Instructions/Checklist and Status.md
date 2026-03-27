## Checklist / Status (What we’ve got, what’s done, what’s next)

### What we’ve got (current artifacts in this Master Development Plan)

- [x] A single, tech-agnostic **Project Overview** (purpose + scope)
- [x] Defined **Corpus & Source Material** model:
  - [x] Static corpora (always present, versioned)
  - [x] Additional corpus inputs (run-specific, full-stack material)
  - [x] Corpus governance rules (provenance/rights, versioning, traceability, separation)
- [x] An end-to-end **phase model** (Phase 0–8)
- [x] A modular **system component map** (Vault, Trend, Style, Idea Capture, Synthesis, Assessment, Spec, Draft, QA, Revision, Review UI)
- [x] **Implementation options** (AI-only, webapp+API, hybrid, Custom GPT)
- [x] **Key design requirements** (traceability, determinism, versioning, originality, user control)
- [x] **Development roadmap** with workstreams and milestones (M0–M7)

### Done (planning decisions already captured in this document)

- [x] Split the pipeline into distinct phases (commercial research → style capture → idea capture → synthesis → assessment → spec → drafting/review → revision)
- [x] Established the concept of **Packets** (Seed Packet, Concept Packet, Research Packet, Feedback Packet, etc.) vs **Novel Spec** (variables) vs **Static Corpora**
- [x] Required **locking/versioning** at key points (spec v1.0; manuscript versions; change logs)
- [x] Made **QA gating** a first-class module (objective checks per chapter / per pass)

### To do (work remaining to turn this into a buildable plan)

#### A) Definitions & Data Models (M0)
- [ ] Draft **AI-optimized file management system** (folder structure, naming conventions, index/sub-index strategy, manifests, pointer files, metadata templates)
- [ ] Define canonical schemas for:
  - [ ] Packet formats (Seed Packet, Concept Packet, Research Packet, Feedback Packet)
  - [ ] Novel Spec (complete variable taxonomy + field definitions)
  - [ ] Continuity Ledger (entities, timeline, setup/payoff, unresolved threads)
  - [ ] Style Palette model (sliders + constraints + QA checks)
  - [ ] QA Results model (pass/fail + severity + suggested remediation)
- [ ] Define cross-cutting identifiers (stable IDs for characters/locations/scenes) and versioning conventions

#### B) Corpus & Knowledge Vault (M1)
- [ ] Decide ingestion formats (docx/pdf/md/txt/json) and normalization rules
- [ ] Implement indexing strategy (keyword + tags + optional embeddings) and retrieval interface
- [ ] Implement provenance/rights tracking (required metadata fields)
- [ ] Define “do not use for generation” vs “analysis-only” flags for sensitive/copyrighted materials

#### C) Commercial Trend Research (M2)
- [ ] Define target sources (news/social/retailer lists/forums) and allowable collection methods
- [ ] Design scoring rubric for “Viral/Commercial Potential” + risk flags
- [ ] Implement Topic Signal output format (ranked list + rationale + evidence + risk)

#### D) Style System (M3)
- [ ] Define how author/style corpora become parameter palettes (including safe originality constraints)
- [ ] Build the Style QA checklist library (objective checks)
- [ ] Define how styles map to genre bands / age bands / topic clusters

#### E) Idea Capture (M3/M4 dependency)
- [ ] Define supported uploads (short story, draft chapter, outline, etc.) and extraction outputs
- [ ] Implement Seed Packet extraction: premise, tone, themes, cast, setting rules, hooks
- [ ] Define merge rules: Seed Packet ↔ Topic Signals ↔ Concept Packets

#### F) Concept Pipeline (M4)
- [ ] Implement Topic Synthesis: Concept Packet generator (logline/pitch/promise/tropes/differentiation/style/risk)
- [ ] Implement Topic Assessment: scoring + shortlist (Greenlight Candidates)
- [ ] Define user selection UX and override points

#### G) Spec System (M4)
- [ ] Build the Novel Spec Builder (populate all required variable sections)
- [ ] Build Spec Validator (completeness + consistency + ratings compliance)
- [ ] Build Spec Review/Edit/Lock workflow + spec versioning

#### H) Drafting + QA (M5)
- [ ] Implement chapter packet drafting loop (chapter text + ledger updates + QA results)
- [ ] Implement QA Gatekeeper rules (POV, continuity, repetition, ratings, structure alignment)
- [ ] Implement regeneration controls (bounded changes within locked spec)

#### I) Revision Pipeline (M6)
- [ ] Implement revision passes (developmental, continuity, line) with change logs
- [ ] Define acceptance thresholds to advance between passes

#### J) Output & Export (M7)
- [ ] Define output artifacts and export formats (manuscript, outline, marketing pack, logs)
- [ ] Compile “publish-ready package” templates (front/back matter, blurb, keywords)

### Immediate next step (recommended)
- [ ] Write **M0 canonical data models** (Packets, Novel Spec, Continuity Ledger, Style Palettes, QA Results) — everything else depends on these.

