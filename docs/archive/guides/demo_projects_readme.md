# NovelWriter Demo Projects & Fixtures

## Overview

NovelWriter ships with demo fixtures and CLI commands that let you exercise the current guided Workflow and project-scoped control plane without external AI providers. This document explains how to run demos, what output to expect, and how to validate results.

---

## Golden Path Demo Fixture

The primary demo fixture lives at:

```
fixtures/golden_path_demo.json
```

This file contains a pre-configured seed packet with all fields needed to drive the pipeline end-to-end. Additional fixtures are organized under:

- **`fixtures/golden/`** — 15 valid example packets (seed, chapter, research, concept, feedback, topic signal, Editorial Review results, revision variants)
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
2. Drives the idea through the governed Golden Path sequence (concept generation → evaluation → greenlight → Blueprint generation → readiness check / governing baseline → planning → drafting → continuity → Editorial Review → revision → export).
3. Writes all documents to the specified `--output-dir`.

### Smoke Test

```bash
novelwriter smoke
```

Validates schema examples and confirms the system can load and process fixture data without errors. Use this as a quick health check after installation or configuration changes.

### Web Demo

1. **Start the server:**

   ```bash
    novelwriter serve
    ```

2. **Open the UI:** Navigate to `http://localhost:8000` (the app enters through Project Selection at `/projects`).

3. **Start a new project** from Project Selection, then continue into the guided Workflow launch at `/new-run`.

4. **Enter a seed idea** in the guided Workflow launch form and create the project.

5. **Greenlight the concept** when prompted — this enforces the mandatory concept-selection checkpoint.

6. **Review the Blueprint, readiness, and lock step** before downstream drafting begins.

7. **Watch the Workflow** execute stage by stage. Progress is visible in the Workflow detail view, while project-scoped deep links reopen through the selected project context.

Key frontend routes:

| Route | Purpose |
|---|---|
| `/projects` | Project Selection and current-project switching |
| `/new-run` | Start a new guided Workflow for the selected or newly created project |
| `/dashboard?project_id=...` | Project Overview |
| `/runs?project_id=...` | Workflow History for a project |
| `/runs/:checkpointId` | Detail view for a specific Workflow |
| `/artifacts?project_id=...` | Documents for a project |
| `/workstation?project_id=...` | Writing Studio |
| `/planning?project_id=...` | Planning Board |
| `/analytics?project_id=...` | Progress & Quality |
| `/settings` | Configuration |

---

## Expected Output Structure

After a successful Golden Path Workflow, `demo_output/` contains:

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
| `spec.json` | The validated and locked Blueprint that governed drafting |
| `qa_report.md` | Structural and narrative Editorial Review results with severity ratings |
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

- All Workflow stages execute in correct order
- Greenlight checkpoint is enforced before Blueprint generation
- Blueprint lock is enforced before drafting
- Editorial Review gates produce blocking/non-blocking results
- Output documents are well-formed and pass schema readiness checks

### Broader Validation

```bash
# All backend tests
pytest tests/ -v

# Frontend tests
cd frontend && npm test
```

---

## Notes

- **Mock mode:** By default, demos run in mock mode (no external AI calls). Set provider configuration in settings to use real AI providers.
- **Fixture editing:** You can modify `fixtures/golden_path_demo.json` to experiment with different seed configurations.
- **Deterministic output:** Mock mode produces deterministic output, making it suitable for CI and regression testing.
