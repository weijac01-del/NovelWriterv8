# NovelWriter Demo Projects & Fixtures

## Overview

NovelWriter ships with demo fixtures and CLI commands that let you exercise the full Golden Path pipeline without external AI providers. This document explains how to run demos, what output to expect, and how to validate results.

---

## Golden Path Demo Fixture

The primary demo fixture lives at:

```
fixtures/golden_path_demo.json
```

This file contains a pre-configured seed packet with all fields needed to drive the pipeline end-to-end. Additional fixtures are organized under:

- **`fixtures/golden/`** — 15 valid example packets (seed, chapter, research, concept, feedback, topic signal, QA results, revision variants)
- **`fixtures/edge_cases/`** — 22 intentionally invalid cases for validation and error-handling tests

---

## Running a Demo

### CLI Demo (Golden Path)

```bash
novelwriter run-golden-path \
  "A reluctant detective in a rain-soaked city..." \
  --output-dir demo_output
```

This command:

1. Accepts a seed idea as a quoted string argument.
2. Drives the idea through all 13 Golden Path stages (concept generation → evaluation → greenlight → spec generation → spec lock → planning → drafting → continuity → QA → repair → revision → export → manifest).
3. Writes all artifacts to the specified `--output-dir`.

### Smoke Test

```bash
novelwriter smoke
```

Validates schema examples and confirms the runtime can load and process fixture data without errors. Use this as a quick health check after installation or configuration changes.

### Web Demo

1. **Start the server:**

   ```bash
   novelwriter serve
   ```

2. **Open the UI:** Navigate to `http://localhost:8000` (redirects to `/new-run`).

3. **Enter a seed idea** in the text area on the New Run page.

4. **Greenlight the concept** when prompted — this enforces the mandatory greenlight checkpoint.

5. **Watch the pipeline** execute stage by stage. Progress is visible in the run detail view.

Available frontend routes:

| Route | Purpose |
|---|---|
| `/new-run` | Start a new Golden Path run |
| `/dashboard` | Overview of all runs |
| `/runs` | List of pipeline runs |
| `/runs/:checkpointId` | Detail view for a specific run |
| `/artifacts` | Browse all generated artifacts |
| `/artifacts/:artifactId` | View a single artifact |
| `/editor/:artifactId` | Edit an artifact |
| `/compare/:artifactId/:otherRevision` | Diff two artifact revisions |
| `/analytics` | Pipeline analytics |
| `/settings` | Configuration |

---

## Expected Output Structure

After a successful Golden Path run, `demo_output/` contains:

```
demo_output/
├── manuscript.md          # Final drafted manuscript
├── spec.json              # Locked novel specification
├── qa_report.md           # QA gate evaluation results
├── planning.md            # Planning-stage outline and structure
├── continuity.json        # Continuity ledger (cross-chapter consistency)
└── manifest.json          # Run manifest with stage metadata and traceability
```

| File | Description |
|---|---|
| `manuscript.md` | The generated novel draft in Markdown format |
| `spec.json` | The validated and locked specification that governed drafting |
| `qa_report.md` | Structural and narrative evaluator results with severity ratings |
| `planning.md` | Chapter-level planning output from the planning stage |
| `continuity.json` | Canonical continuity ledger tracking entities, events, and consistency |
| `manifest.json` | Full run manifest including stage timestamps, inference records, and versioning metadata |

---

## Validation

### Full Test Suite

```bash
pytest tests/test_golden_path.py -v
```

This runs the Golden Path integration tests, verifying that:

- All pipeline stages execute in correct order
- Greenlight checkpoint is enforced before spec generation
- Spec lock is enforced before drafting
- QA gates produce blocking/non-blocking results
- Output artifacts are well-formed and pass schema validation

### Broader Validation

```bash
# All backend tests (298 tests)
pytest tests/ -v

# Frontend tests (26 tests)
cd frontend && npm test
```

---

## Notes

- **Mock mode:** By default, demos run in mock mode (no external AI calls). Set provider configuration in settings to use real AI providers.
- **Fixture editing:** You can modify `fixtures/golden_path_demo.json` to experiment with different seed configurations.
- **Deterministic output:** Mock mode produces deterministic output, making it suitable for CI and regression testing.
