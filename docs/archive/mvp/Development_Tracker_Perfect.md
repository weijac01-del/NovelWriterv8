# Development Tracker — Perfect (North Star)

> **Status:** Long-term vision tracker.
> **Purpose:** Define the fully realized system — what NovelWriter looks like when every planned capability is implemented and working.

---

## Architecture Canon Awareness

> This tracker aligns with the canonical product architecture defined in `PRODUCT_FOUNDATION.md`
> and `SYSTEM_WORKFLOW.md`. Product-facing terminology follows the Workflow / Writing Studio / Quick Draft
> model. Internal code identifiers are preserved where they refer to implementation-level names.

## Interpretation Guardrail

This tracker describes the **north-star destination** only. It is not a statement of what is currently implemented and it is not the MVP bar. Read alongside `Development_Tracker_MVP.md` and `docs/project-instructions/Checklist and Status.md`.

---

## Perfect Definition

The Perfect state is the fully automated, end-to-end novel generation Workflow where every stage from market research through export runs with minimal human intervention, all Editorial Review gates are enforced, all governance policies are automated, and the system consistently produces commercially viable, human-feeling novels from structured specifications.

This is the north-star destination. It is not expected in any single development cycle.

---

## Perfect-State Capabilities by Stage

### Stage 1: Market Research (Automated Trend Harvester)

| Capability | Description |
|------------|-------------|
| Live source connectors | Automated collection from news, social platforms, retailer trend lists, forums |
| Scheduled harvesting | Periodic or on-demand trend collection runs |
| VCP scoring automation | Automatic scoring of all candidates using the full rubric |
| Risk flagging automation | Automatic compliance, sensitivity, and platform-risk checks |
| Ranked signal output | Topic Signals with evidence links, rationales, and confidence scores |
| Source provenance tracking | Full audit trail for every external data point |

### Stage 2: Input Collection (Full Knowledge Vault)

| Capability | Description |
|------------|-------------|
| Multi-format ingestion | Automated PDF, DOCX, MD, TXT, HTML, CSV ingestion |
| Semantic search | Embedding-based + keyword + tag retrieval across the full vault |
| Deduplication engine | Content hash + similarity-based near-duplicate detection |
| Rights enforcement | Automatic blocking of `do_not_use_for_generation` materials |
| Project-specific isolation | Clean separation of static corpora from Project-specific inputs |
| Seed expansion engine | Automated extraction and expansion of user seeds into typed packets |

### Stage 3: Concept Workflow (Full Synthesis + Assessment)

| Capability | Description |
|------------|-------------|
| Automated synthesis | Combine trend signals + seed packets + market model → concept packets |
| Multi-concept generation | Generate and rank multiple concept variants per input set |
| Automated scoring | Full VCP + craft feasibility + production feasibility scoring |
| Risk assessment automation | Automated defamation, sensitivity, and platform-risk checks |
| Greenlight selection UI | User-facing interface for reviewing and selecting candidates |
| Concept comparison view | Side-by-side comparison of scored concept packets |

### Stage 4: Style System (Full Parameterization)

| Capability | Description |
|------------|-------------|
| Corpus-to-palette automation | Automated feature extraction → style palette generation |
| Style wizard UI | Interactive slider-based style selection with live preview descriptions |
| Genre-band mapping | Automatic style recommendation based on genre and audience |
| Originality enforcement | Automated imitation-risk detection and blocking |
| Style Editorial Review integration | Continuous style compliance checking during drafting |
| Style preset management | Create, edit, version, and share style palettes |

### Stage 5: Blueprint System (Full Variable Population + Lock)

| Capability | Description |
|------------|-------------|
| Automated Blueprint population | Concept packet + style palette + research → full Novel Blueprint |
| Blueprint review UI | Rich editor for reviewing and overriding every Blueprint variable |
| Readiness check automation | Automatic completeness, consistency, and compliance checking |
| Lock workflow | One-click lock with certificate generation and change-control setup |
| Post-lock change control | Formal change request workflow with rationale and approval tracking |
| Blueprint diff/compare | Visual comparison between Blueprint versions |

### Stage 6: Drafting (Full Chapter Loop + Editorial Review Gating)

| Capability | Description |
|------------|-------------|
| Blueprint-governed generation | Every generation decision traceable to a locked Blueprint variable |
| Chapter-level Editorial Review gating | Automatic pass/fail checks after each chapter |
| Bounded regeneration | Failed chapters regenerated within Blueprint constraints |
| Live continuity updates | Ledger updated and validated after each chapter |
| Traceability logging | Full audit trail: Blueprint ref, style palette, generation params, retry count |
| Progress dashboard | Real-time drafting progress with Editorial Review status per chapter |

### Stage 7: Continuity (Full Ledger Management)

| Capability | Description |
|------------|-------------|
| Propose → validate → commit | Structured fact update workflow |
| Conflict detection | Automatic flagging of contradictory facts |
| Setup/payoff tracking | Automated tracking of planted setups and their payoffs |
| Thread resolution tracking | Unresolved thread monitoring with alerts |
| Cross-chapter consistency | Global consistency checks across the full manuscript |
| Ledger visualization | Visual timeline/graph of facts, characters, and events |

### Stage 8: Revision (Full Multi-Pass Workflow)

| Capability | Description |
|------------|-------------|
| Developmental pass automation | Structure, arc, and pacing analysis with issue detection |
| Continuity pass automation | Automated ledger reconciliation and fact-checking |
| Line pass automation | Prose clarity, style compliance, voice, rhythm, repetition checks |
| Issue tracking | Structured issue capture with severity, proposed fixes, and status |
| Change log generation | Automatic change logs per revision pass |
| Acceptance thresholds | Defined criteria for advancing between passes |
| Regression detection | Verify revisions don't introduce new issues |

### Stage 9: Export (Full Packaging)

| Capability | Description |
|------------|-------------|
| Multi-format output | DOCX, EPUB, PDF with consistent formatting |
| Marketing package | Blurb, keywords, categories, back matter templates |
| Audit bundle | Spec snapshot, Editorial Review reports, revision logs, provenance manifest |
| Series support | Series bible generation, cross-book continuity, back-catalogue linking |
| Retailer metadata | Category/keyword optimization for target platforms |
| Immutable release packaging | Versioned, write-once export packages |

### Cross-Cutting: Governance Automation

| Capability | Description |
|------------|-------------|
| Automated manifest generation | Script-driven INDEX/MANIFEST regeneration |
| Metadata validation | Automatic checks for provenance, rights, version, and dependency fields |
| Pointer file consistency | Automated verification of canonical pointers |
| Orphan detection | Flagging of files without manifest or index entries |
| Policy matrix enforcement | Automatic risk → Editorial Review gate → block/allow rule evaluation |
| Agent governance | AI agent behavior monitoring and guardrail enforcement |

---

## Key Differences from MVP

| Aspect | MVP | Perfect |
|--------|-----|---------|
| Trend collection | Manual / semi-automated | Fully automated with live connectors |
| Concept generation | Manual + template | Automated synthesis with multi-variant scoring |
| Style capture | Preset selection | Corpus-to-palette automation with wizard UI |
| Blueprint building | Manual population with schema templates | Automated population from concept + style + research |
| Blueprint locking | CLI/API lock command | Rich review UI with one-click lock and change control |
| Drafting Editorial Review | Basic checks, manual review | Full automated Editorial Review gating per chapter |
| Revision | Manual passes | Automated three-pass revision Workflow |
| Export | Manual assembly | Automated multi-format packaging with audit bundle |
| Governance | Policy docs enforced manually | Automated policy matrix enforcement |
| Continuity | Ledger with manual updates | Automated propose → validate → commit with conflict detection |

---

## The Path from MVP to Perfect

The MVP proves the architecture works. The Perfect state automates it.

1. **Foundation (MVP):** Schema models, Workflow definitions, governance policies, and a working runtime that demonstrates the Workflow.
2. **Upstream automation:** Trend harvester connectors, concept synthesis, automated scoring.
3. **Spec system automation:** Automated Blueprint population, validation, lock workflow, and review UI.
4. **Draft integration:** Full Editorial Review gating in the chapter loop, automated continuity updates.
5. **Revision automation:** Multi-pass revision with structured change logs and regression checks.
6. **Export automation:** Multi-format packaging with audit bundles.
7. **Governance automation:** Automated manifest generation, metadata validation, policy enforcement.

Each step builds on the foundation. No step should bypass the architectural principles defined in `PRODUCT_FOUNDATION.md`.
