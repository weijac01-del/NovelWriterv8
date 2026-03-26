# Edge Case Fixtures

These fixtures intentionally violate schema requirements or documented constraints. They are designed to trigger ingestion, validation, or QA failures aligned to repo schemas.

## Structure
- **Artifact**: The artifact name and intended invalidation.
- **Payload (JSON)**: The JSON object that should fail validation.
- **Expected Failure**: The schema rule or constraint that should be triggered.
- **Repo Basis**: Schema fields and constraints targeted.
- **Assumptions**: Only present when the repo has no schema; otherwise `None`.

## Repo Basis
- Seed Packet: `03_PIPELINE/schemas/seed_packet.schema.json`
- Concept Packet: `03_PIPELINE/schemas/concept_packet.schema.json`
- Research Packet: `03_PIPELINE/schemas/research_packet.schema.json`
- Feedback Packet: `03_PIPELINE/schemas/feedback_packet.schema.json`
- QA Results: `03_PIPELINE/schemas/qa_results.schema.json`
- Topic Signal: _Assumed stub_ (no schema found in repo).
- Chapter Packet: _Assumed stub_ (no schema found in repo).
