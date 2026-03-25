## START HERE — AI Story Generator Master Plan (Tech-Agnostic)

This project is a **Master Development Plan** for building an **AI Story Generator** that produces commercially viable, human-feeling novels via a **multi-phase pipeline**.

The system is **source-doc driven** and separates:

- **Static corpora (always present, versioned):** writing craft, author style models, tone/voice parameter ranges, commercial variables, curated examples.
- **Run-specific corpus inputs (full-stack material):** uploaded seed stories/novellas, topical short stories generated from trend research, research packets, feedback packets, etc.

The pipeline runs through staged phases (ingestion → trend research → style capture → optional idea capture → synthesis → assessment → spec building → drafting/review → revision), producing a locked **Novel Spec** (the variable set) before long-form drafting begins. Outputs are versioned and traceable back to inputs and user overrides.

### How the documents stitch together (read order)

1) **Project Overview: Variable-First Novel Generation System (Tech-Agnostic)**
   - The top-level vision: purpose, corpora model, end-to-end phases, modules, options, requirements, and milestones.
   - Use this when you need to understand “what are we building?”

2) **File Management System (AI-Optimized)**
   - The organizational backbone: folder structure, metadata conventions, indexing strategy, pointer files, and “context packs.”
   - Use this when you need to understand “how do we store everything so AI can navigate it reliably?”

3) **Checklist / Status (What we’ve got, what’s done, what’s next)**
   - The actionable plan: what’s already defined vs what remains, mapped to milestones M0–M7.
   - Use this when you need to understand “what do we do next?”

### Operating rule for all future work

When producing any new artifact (schema, packet template, spec template, scoring rubric, QA checklist, prompt set), it must:

- fit into the **phase model** in the Project Overview,
- have a clear place in the **file system** (and be indexable),
- advance an item in the **Checklist**, ideally starting with **M0 canonical data models**.

### Recommended “next deliverable” (to anchor development)

Draft M0 canonical schemas:

- Packet formats (Seed Packet, Concept Packet, Research Packet, Feedback Packet)
- Novel Spec (variable taxonomy)
- Continuity Ledger
- Style Palette model
- QA Results model

These become the foundation for the Trend Harvester, Spec Builder, Draft Engine, and Revision Pipeline.

### Index

- Project Overview
- File Management System (AI-Optimized)
- Checklist / Status

