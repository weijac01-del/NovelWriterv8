# Golden Fixtures

These fixtures are canonical, schema-aligned examples for NovelWriter artifacts. Each fixture is a markdown wrapper containing a JSON payload that should validate against the referenced schema (or explicit assumptions when schemas are missing).

## Structure
- **Artifact**: The artifact name and intended use.
- **Payload (JSON)**: The JSON object intended to validate against the schema.
- **Repo Basis**: Schema fields and constraints this fixture targets.
- **Assumptions**: Only present when the repo has no schema; otherwise `None`.

## Repo Basis
- Seed Packet: `03_PIPELINE/schemas/seed_packet.schema.json`
- Concept Packet: `03_PIPELINE/schemas/concept_packet.schema.json`
- Research Packet: `03_PIPELINE/schemas/research_packet.schema.json`
- Feedback Packet: `03_PIPELINE/schemas/feedback_packet.schema.json`
- QA Results: `03_PIPELINE/schemas/qa_results.schema.json`
- Topic Signal: _Assumed stub_ (no schema found in repo).
- Chapter Packet: _Assumed stub_ (no schema found in repo).
- Revision Packet: `03_PIPELINE/schemas/revision_packet.schema.json`
