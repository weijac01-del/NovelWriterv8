from __future__ import annotations

import json
import logging
import secrets
import sys
from datetime import date
from pathlib import Path

import typer
from pydantic import ValidationError

logger = logging.getLogger(__name__)

from novelwriter.content_pipeline import build_content_tree, validate_content_tree
from novelwriter.models import SCHEMA_MODEL_REGISTRY

app = typer.Typer(add_completion=False)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas"
SCHEMA_EXAMPLES_DIR = SCHEMA_DIR / "examples"
SCHEMA_REGISTRY_PATH = REPO_ROOT / "pipeline" / "03_PIPELINE" / "SCHEMA_REGISTRY.json"


def _generate_id(prefix: str) -> str:
    token = secrets.token_hex(3).upper()
    return f"{prefix}-{token}"


@app.command("export-schemas")
def export_schemas() -> None:
    """Export JSON schema files and update the schema registry."""
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)

    registry_entries = []
    for name, model in SCHEMA_MODEL_REGISTRY.items():
        schema_path = SCHEMA_DIR / f"{name}.schema.json"
        schema = model.model_json_schema()
        schema["title"] = name
        schema["version"] = "v1.0"
        schema["description"] = schema.get("description") or model.__doc__ or name
        schema_path.write_text(json.dumps(schema, indent=2, sort_keys=True))
        registry_entries.append(
            {
                "name": name,
                "version": "v1.0",
                "schema_path": str(schema_path.relative_to(REPO_ROOT)),
                "description": schema.get("description") or name,
                "forward_compat_notes": schema.get("forward_compat_notes", ""),
            }
        )

    registry = {
        "id": "REG-SCHEMA",
        "type": "schema_registry",
        "status": "active",
        "version": "v1.0",
        "created": "2025-01-28",
        "updated": date.today().isoformat(),
        "entries": registry_entries,
    }
    SCHEMA_REGISTRY_PATH.write_text(json.dumps(registry, indent=2, sort_keys=True))
    typer.echo(f"Exported {len(registry_entries)} schemas to {SCHEMA_DIR}.")


@app.command("smoke")
def smoke() -> None:
    """Run a smoke validation across schema examples."""
    errors = []
    for example_path in sorted(SCHEMA_EXAMPLES_DIR.glob("*.json")):
        payload = json.loads(example_path.read_text())
        schema_key = example_path.stem
        model = SCHEMA_MODEL_REGISTRY.get(schema_key)
        if not model:
            errors.append(f"No model registered for {schema_key}.")
            continue
        try:
            model.model_validate(payload)
        except ValidationError as exc:
            errors.append(f"{schema_key}: {exc}")

    if errors:
        typer.echo("Smoke run failed:")
        for error in errors:
            typer.echo(f"- {error}")
        raise typer.Exit(code=1)

    typer.echo("Smoke run passed.")


@app.command("ingest")
def ingest(
    source: Path = typer.Option(..., exists=True, readable=True, help="Path to source file."),
    corpus: str = typer.Option("static", help="Target corpus: static or run."),
    tags: str | None = typer.Option(None, help="Comma-separated tags."),
    summary: str = typer.Option("Ingested corpus item.", help="Short summary."),
    rights: str = typer.Option("unknown", help="Rights classification."),
) -> None:
    """Ingest a corpus file as metadata-only entry."""
    target_root = (
        REPO_ROOT / "pipeline" / "01_CORPUS_STATIC"
        if corpus == "static"
        else REPO_ROOT / "pipeline" / "02_CORPUS_RUNS"
    )
    ingest_dir = target_root / "ingested"
    ingest_dir.mkdir(parents=True, exist_ok=True)

    metadata = {
        "id": _generate_id("CORP"),
        "type": "corpus_item",
        "status": "active",
        "version": "v1.0",
        "created": date.today().isoformat(),
        "updated": date.today().isoformat(),
        "depends_on": [],
        "tags": [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else [],
        "provenance": {"source": "imported", "rights": rights},
        "summary": summary,
        "original_path": str(source.resolve()),
        "media_type": source.suffix.lstrip(".").lower(),
    }

    record_path = ingest_dir / f"{metadata['id']}__{source.stem}.json"
    record_path.write_text(json.dumps(metadata, indent=2, sort_keys=True))
    typer.echo(f"Ingested metadata to {record_path}.")


@app.command("build-content")
def build_content() -> None:
    """Build the governed content tree and runtime bundles."""
    summary = build_content_tree()
    typer.echo(
        "Built content tree: "
        f"{summary['canonical_asset_count']} canonical assets, "
        f"{summary['corpus_record_count']} corpus records, "
        f"{summary['runtime_bundle_count']} runtime bundles."
    )


@app.command("validate-content")
def validate_content() -> None:
    """Validate the governed content tree and runtime bundles."""
    summary = validate_content_tree()
    typer.echo(
        "Validated content tree: "
        f"{summary['canonical_asset_count']} canonical assets, "
        f"{summary['corpus_record_count']} corpus records, "
        f"{summary['runtime_bundle_count']} runtime bundles."
    )


# ---------------------------------------------------------------------------
# Program D / L – Eval & Benchmark commands
# ---------------------------------------------------------------------------


@app.command("eval")
def run_eval(
    content_file: Path = typer.Option(
        ..., exists=True, readable=True, help="Text file to evaluate."
    ),
    target_id: str = typer.Option("TARGET-001", help="Artifact ID for the evaluation target."),
    output_dir: Path = typer.Option(None, help="Directory for eval report output."),
) -> None:
    """Run the full evaluation harness on a text file."""
    from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry

    content = content_file.read_text()
    registry = EvaluatorRegistry.create_default_registry()
    harness = EvalHarness(registry)
    report = harness.evaluate_target(target_id=target_id, content=content, context={})

    typer.echo(f"Overall score: {report.overall_score:.2f}  passed: {report.overall_passed}")
    typer.echo(f"Issues by severity: {report.issue_count_by_severity}")
    if report.repair_recommendations:
        typer.echo("Repair recommendations:")
        for rec in report.repair_recommendations:
            typer.echo(f"  - {rec}")

    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"eval_report_{target_id}.json"
        out_path.write_text(report.model_dump_json(indent=2))
        typer.echo(f"Report saved to {out_path}")


@app.command("benchmark")
def run_benchmark(
    output_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "benchmarks", help="Directory for benchmark output."
    ),
) -> None:
    """Run the built-in benchmark stress-test suite."""
    from novelwriter.eval_engine import BenchmarkFixtures, EvalHarness, EvaluatorRegistry

    registry = EvaluatorRegistry.create_default_registry()
    harness = EvalHarness(registry)
    scenarios = BenchmarkFixtures.all_scenarios()
    run = harness.run_benchmark(scenarios=scenarios, provider_id="builtin-heuristic")

    typer.echo(f"Benchmark complete: {run.passed_count} passed, {run.failed_count} failed")
    typer.echo(f"Aggregate score: {run.aggregate_score:.2f}")

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"benchmark_{run.metadata.id}.json"
    out_path.write_text(run.model_dump_json(indent=2))
    typer.echo(f"Results saved to {out_path}")


# ---------------------------------------------------------------------------
# Program K – Export commands
# ---------------------------------------------------------------------------


@app.command("export")
def export_artifacts(
    input_dir: Path = typer.Option(..., exists=True, help="Directory with JSON artifacts."),
    output_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS", help="Export output directory."
    ),
    fmt: str = typer.Option("json", help="Export format: json, markdown, or html."),
    project_id: str = typer.Option(..., help="Project identifier."),
) -> None:
    """Export artifacts from a directory in the chosen format."""
    from pydantic import BaseModel as PydanticBase

    from novelwriter.export_engine import ExportEngine, ExportFormat, GovernanceExportGate

    artifacts: list[PydanticBase] = []
    for p in sorted(input_dir.glob("*.json")):
        try:
            data = json.loads(p.read_text())
            if isinstance(data, dict) and "metadata" in data:
                art_type = data["metadata"].get("type", "")
                from novelwriter.artifacts import ARTIFACT_MODEL_REGISTRY

                model_cls = ARTIFACT_MODEL_REGISTRY.get(art_type) or SCHEMA_MODEL_REGISTRY.get(
                    art_type
                )
                if model_cls:
                    artifacts.append(model_cls.model_validate(data))
        except (json.JSONDecodeError, ValidationError, OSError) as exc:
            logger.debug("Skipping unreadable artifact %s: %s", p.name, exc)
            continue

    if not artifacts:
        typer.echo("No valid artifacts found.")
        raise typer.Exit(code=1)

    try:
        export_fmt = ExportFormat(fmt)
    except ValueError:
        typer.echo(f"Unknown format '{fmt}'. Use json, markdown, or html.")
        raise typer.Exit(code=1) from None

    engine = ExportEngine(output_base=output_dir, governance_gate=GovernanceExportGate(project_id))
    manifest = engine.export(artifacts=artifacts, format=export_fmt, project_id=project_id)
    typer.echo(f"Exported {len(manifest.artifacts_exported)} artifacts → {manifest.output_dir}")


# ---------------------------------------------------------------------------
# Program G – Provider commands
# ---------------------------------------------------------------------------


@app.command("providers")
def list_providers() -> None:
    """List registered providers and their configurations."""
    from novelwriter.providers import MockProvider, ProviderRegistry

    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)
    typer.echo("Registered providers:")
    for pid in reg.list_providers():
        prov = reg.get(pid)
        cfg = prov.get_config()
        typer.echo(f"  {pid}: {cfg.provider_type.value} / {cfg.model_name}")


# ---------------------------------------------------------------------------
# Program B – Orchestrator commands
# ---------------------------------------------------------------------------


@app.command("run-pipeline")
def run_pipeline(
    pipeline: str = typer.Option("full", help="Pipeline: full, chapter, repair, benchmark."),
    project_id: str = typer.Option(..., help="Project identifier."),
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "checkpoints", help="Checkpoint directory."
    ),
    resume_from: str | None = typer.Option(None, help="Checkpoint ID to resume from."),
) -> None:
    """Execute a pipeline using the graph orchestrator with mock provider."""
    from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
    from novelwriter.providers import MockProvider, ProviderRegistry

    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)

    engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=checkpoint_dir)

    if pipeline == "full":
        graph = PipelineFactory.full_novel_pipeline()
    elif pipeline == "chapter":
        graph = PipelineFactory.chapter_pipeline("CH-001")
    elif pipeline == "repair":
        graph = PipelineFactory.repair_pipeline()
    elif pipeline == "benchmark":
        graph = PipelineFactory.benchmark_pipeline()
    else:
        typer.echo(f"Unknown pipeline '{pipeline}'.")
        raise typer.Exit(code=1)

    trace = engine.execute(
        graph=graph, project_id=project_id, initial_context={}, resume_from=resume_from
    )
    typer.echo(f"Pipeline '{pipeline}' complete. Success: {trace.success}")
    typer.echo(
        f"Steps: {len(trace.steps)}  Tokens: {trace.total_tokens}  "
        f"Cost: ${trace.total_cost_estimate:.4f}"
    )
    if trace.failure_step:
        typer.echo(f"Failed at step: {trace.failure_step}")


# ---------------------------------------------------------------------------
# Program S – Spec builder commands
# ---------------------------------------------------------------------------


@app.command("spec-build")
def spec_build(
    concept_json: Path = typer.Argument(..., help="Path to a ConceptPacket JSON file."),
    seed_json: Path = typer.Argument(..., help="Path to a SeedPacket JSON file."),
    genre: str = typer.Option("Fiction", help="Primary genre label."),
    chapter_count: int = typer.Option(24, min=3, max=60, help="Number of chapters."),
    target_word_count: int = typer.Option(80000, min=10000, help="Target word count."),
    output: Path | None = typer.Option(None, help="Output path for the generated NovelSpec JSON."),
    ai_mode: str = typer.Option("mock", help="AI mode: mock, real, offline."),
) -> None:
    """Build a NovelSpec from a concept and seed using the AI spec builder."""
    from novelwriter.ai import AILayerConfig, AIMode
    from novelwriter.models import ConceptPacket, SeedPacket
    from novelwriter.spec_builder import SpecBuilder

    concept = ConceptPacket.model_validate_json(concept_json.read_text(encoding="utf-8"))
    seed = SeedPacket.model_validate_json(seed_json.read_text(encoding="utf-8"))

    mode_map = {"mock": AIMode.mock, "real": AIMode.real, "offline": AIMode.offline}
    mode = mode_map.get(ai_mode, AIMode.mock)
    config = AILayerConfig(mode=mode, persist_records=False)

    builder = SpecBuilder(ai_config=config)
    result = builder.build(
        concept,
        seed,
        genre=genre,
        chapter_count=chapter_count,
        target_word_count=target_word_count,
    )

    spec_json = result.spec.model_dump_json(indent=2)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(spec_json, encoding="utf-8")
        typer.echo(f"NovelSpec written to {output}")
    else:
        typer.echo(spec_json)

    method = "AI" if result.ai_used else "procedural fallback"
    typer.echo(f"\nSpec built via {method}.", err=True)
    if result.issues:
        for issue in result.issues:
            typer.echo(f"  ⚠ {issue}", err=True)


# ---------------------------------------------------------------------------
# Program L – Research commands
# ---------------------------------------------------------------------------


@app.command("research")
def run_research(
    output_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "research", help="Research output directory."
    ),
) -> None:
    """Run a full provider benchmark suite in research mode."""
    from novelwriter.providers import MockProvider, ProviderRegistry
    from novelwriter.research import ResearchRunner

    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)

    runner = ResearchRunner(provider_registry=reg, output_dir=output_dir)
    result = runner.run_benchmark_suite(provider_ids=[mock.get_config().provider_id])

    typer.echo(f"Research run complete: {len(result.benchmark_runs)} benchmark runs")
    typer.echo(f"Best provider per task: {result.best_provider_per_task}")
    path = runner.save_results(result)
    typer.echo(f"Results saved to {path}")


# ---------------------------------------------------------------------------
# Program 7 – Editorial control plane commands
# ---------------------------------------------------------------------------


@app.command("editorial-checkpoints")
def editorial_checkpoints(
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "checkpoints", help="Checkpoint directory."
    ),
) -> None:
    """List available checkpoint snapshots for inspection."""
    from novelwriter.editorial import RunInspector

    inspector = RunInspector(checkpoint_dir)
    typer.echo(json.dumps(inspector.list_checkpoints(), indent=2, default=str))


@app.command("editorial-run-report")
def editorial_run_report(
    checkpoint_id: str = typer.Option(..., help="Checkpoint ID to render."),
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "checkpoints", help="Checkpoint directory."
    ),
    output_path: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial" / "run_report.html",
        help="Output HTML report path.",
    ),
) -> None:
    """Generate an HTML run report from a checkpoint snapshot."""
    from novelwriter.editorial import HTMLReportGenerator, RunInspector

    inspector = RunInspector(checkpoint_dir)
    checkpoint = inspector.load_checkpoint(checkpoint_id)
    if checkpoint is None:
        typer.echo(f"Checkpoint '{checkpoint_id}' not found in {checkpoint_dir}.")
        raise typer.Exit(code=1)

    report_path = HTMLReportGenerator().generate_run_report(checkpoint, output_path)
    typer.echo(f"Run report written to {report_path}")


@app.command("editorial-qa-report")
def editorial_qa_report(
    input_file: Path = typer.Option(..., exists=True, readable=True, help="EvalReport JSON file."),
    output_path: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial" / "qa_report.html",
        help="Output HTML report path.",
    ),
) -> None:
    """Generate an HTML QA report from an EvalReport JSON artifact."""
    from novelwriter.artifacts import EvalReport
    from novelwriter.editorial import HTMLReportGenerator

    try:
        report = EvalReport.model_validate_json(input_file.read_text())
    except ValidationError as exc:
        typer.echo(f"Failed to parse EvalReport JSON from {input_file}: {exc}")
        raise typer.Exit(code=1) from None
    report_path = HTMLReportGenerator().generate_qa_report(report, output_path)
    typer.echo(f"QA report written to {report_path}")


@app.command("editorial-ledger-report")
def editorial_ledger_report(
    input_file: Path = typer.Option(
        ..., exists=True, readable=True, help="LedgerVersion JSON file."
    ),
    output_path: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial" / "ledger_report.html",
        help="Output HTML report path.",
    ),
) -> None:
    """Generate an HTML continuity ledger report from a LedgerVersion JSON artifact."""
    from novelwriter.artifacts import LedgerVersion
    from novelwriter.editorial import HTMLReportGenerator

    try:
        ledger = LedgerVersion.model_validate_json(input_file.read_text())
    except ValidationError as exc:
        typer.echo(f"Failed to parse LedgerVersion JSON from {input_file}: {exc}")
        raise typer.Exit(code=1) from None
    report_path = HTMLReportGenerator().generate_ledger_report(ledger, output_path)
    typer.echo(f"Ledger report written to {report_path}")


@app.command("editorial-context-summary")
def editorial_context_summary(
    input_file: Path = typer.Option(
        ..., exists=True, readable=True, help="ContextBundle JSON file."
    ),
) -> None:
    """Summarize context bundle composition and budget utilization."""
    from novelwriter.artifacts import ContextBundle
    from novelwriter.editorial import ContextBundleInspector

    try:
        bundle = ContextBundle.model_validate_json(input_file.read_text())
    except ValidationError as exc:
        typer.echo(f"Failed to parse ContextBundle JSON from {input_file}: {exc}")
        raise typer.Exit(code=1) from None
    inspector = ContextBundleInspector()
    payload = {
        "summary": inspector.summarize_bundle(bundle),
        "budget": inspector.check_budget_utilization(bundle),
    }
    typer.echo(json.dumps(payload, indent=2))


@app.command("run-golden-path")
def run_golden_path(
    seed_idea: str = typer.Argument(..., help="Core story idea / premise."),
    title: str = typer.Option("Untitled Novel", help="Working title."),
    genre: str = typer.Option("Literary Fiction", help="Primary genre."),
    chapter_count: int = typer.Option(12, min=3, max=60, help="Number of chapters."),
    target_word_count: int = typer.Option(60000, min=10000, help="Target word count."),
    enable_revision: bool = typer.Option(False, help="Enable automated revision when QA fails."),
    max_revision_cycles: int = typer.Option(3, min=1, max=10, help="Max revision cycles."),
    output_dir: Path | None = typer.Option(None, help="Output directory for export bundle."),
    ai_spec: bool = typer.Option(False, help="Use AI-driven spec builder."),
) -> None:
    """Run the complete Golden Path pipeline from seed idea to export.

    Optionally enables automated multi-pass revision when QA fails.
    """
    from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

    user_input = GoldenPathInput(
        seed_idea=seed_idea,
        title=title,
        genre=genre,
        chapter_count=chapter_count,
        target_word_count=target_word_count,
        use_ai_spec_builder=ai_spec,
        enable_revision=enable_revision,
        max_revision_cycles=max_revision_cycles,
    )

    out = Path(output_dir) if output_dir else None
    runner = GoldenPathRunner(output_dir=out)
    result = runner.run(user_input)

    typer.echo(f"\n{'='*60}")
    typer.echo(f"Golden Path Run: {result.run_id}")
    typer.echo(f"{'='*60}")
    typer.echo(f"Success: {result.success}")
    typer.echo(f"Stages completed: {len(result.stages)}")
    for stage in result.stages:
        emoji = "✅" if stage.status.value == "success" else "❌"
        typer.echo(f"  {emoji} {stage.stage}: {stage.summary}")

    if result.revision_applied and result.revision_log:
        typer.echo("\n--- Revision Summary ---")
        typer.echo(f"  Passes: {result.revision_log.total_passes}")
        typer.echo(f"  Issues found: {result.revision_log.total_issues_found}")
        typer.echo(f"  Issues resolved: {result.revision_log.total_issues_resolved}")
        typer.echo(f"  Complete: {result.revision_log.revision_complete}")

    if result.export:
        typer.echo("\n--- Export ---")
        typer.echo(f"  ID: {result.export.export_id}")
        typer.echo(f"  Chapters: {result.export.chapter_count}")
        typer.echo(f"  Words: {result.export.total_word_count:,}")
        typer.echo(f"  QA: {'PASSED' if result.export.qa_passed else 'FAILED'}")
        if result.export.files_written:
            typer.echo(f"  Files: {len(result.export.files_written)}")

    if result.error:
        typer.echo(f"\nError: {result.error}", err=True)
        raise typer.Exit(code=1)


# ---------------------------------------------------------------------------
# Execution Subsystem CLI commands
# ---------------------------------------------------------------------------


@app.command("list-stages")
def list_stages() -> None:
    """List all registered execution stages and their contracts."""
    from novelwriter.stages import StageRegistry

    registry = StageRegistry.with_defaults()
    typer.echo(f"Registered execution stages ({len(registry)}):\n")
    for stage_id in registry.list_ids():
        contract = registry.get(stage_id)
        typer.echo(f"  {stage_id}")
        typer.echo(f"    Display name : {contract.display_name}")
        typer.echo(f"    Description  : {contract.description}")
        typer.echo(f"    Input type   : {contract.input_contract.artifact_type}")
        typer.echo(f"    Input fields : {contract.input_contract.required_fields}")
        typer.echo(f"    Output type  : {contract.output_contract.artifact_type}")
        typer.echo(f"    Output fields: {contract.output_contract.required_fields}")
        typer.echo(f"    Prompt       : {contract.prompt_template_id}")
        typer.echo()


@app.command("run-execution")
def run_execution(
    seed_idea: str = typer.Argument(..., help="Core story idea / premise."),
    genre: str = typer.Option("Fantasy", help="Primary genre."),
    title: str = typer.Option("Untitled", help="Working title."),
    stages: str = typer.Option(
        "concept_refinement,novel_spec_synthesis,arc_chapter_generation",
        help="Comma-separated stage IDs to execute.",
    ),
    run_id: str = typer.Option("", help="Optional run ID (auto-generated if empty)."),
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_checkpoints",
        help="Directory for checkpoints.",
    ),
    evidence_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_evidence",
        help="Directory for execution evidence.",
    ),
) -> None:
    """Run an artifact-aware execution chain through the stage registry.

    Drives the execution subsystem: concept → spec → chapters (or any stage subset).
    Produces traceable artifacts with checkpoint/resume support.
    """
    from novelwriter.execution import ArtifactRef, ExecutionEngine
    from novelwriter.execution.checkpoint import CheckpointManager
    from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
    from novelwriter.stages import StageRegistry

    stage_ids = [s.strip() for s in stages.split(",") if s.strip()]

    registry = StageRegistry.with_defaults()
    missing = registry.validate_chain(stage_ids)
    if missing:
        typer.echo(f"Unknown stages: {missing}", err=True)
        typer.echo(f"Valid stages: {registry.list_ids()}", err=True)
        raise typer.Exit(code=1)

    seed = ArtifactRef(
        artifact_id="SEED-CLI-001",
        artifact_type="seed_packet",
        content={"seed_idea": seed_idea, "genre": genre, "title": title},
    )

    engine = ExecutionEngine(
        registry=registry,
        provider=ExecutionProviderAdapter(),
        checkpoint_manager=CheckpointManager(checkpoint_dir=checkpoint_dir),
        evidence_dir=evidence_dir,
    )

    typer.echo(f"Executing stages: {stage_ids}")
    run = engine.execute_chain(
        stage_ids=stage_ids,
        initial_artifacts={"SEED-CLI-001": seed},
        run_id=run_id or None,
    )

    typer.echo(f"\n{'='*60}")
    typer.echo(f"Execution Run: {run.run_id}")
    typer.echo(f"{'='*60}")
    typer.echo(f"Status: {run.status.value}")
    typer.echo(f"Stages: {len(run.stage_outcomes)} completed")
    for outcome in run.stage_outcomes:
        emoji = "✅" if outcome.status.value == "completed" else "❌"
        typer.echo(
            f"  {emoji} {outcome.stage_id}"
            f" ({outcome.duration_ms}ms,"
            f" provider={outcome.provider_id})"
        )

    typer.echo(f"\nArtifacts produced: {len(run.produced_artifacts)}")
    for aid, art in run.produced_artifacts.items():
        typer.echo(f"  {aid}: {art.artifact_type} (stage={art.stage_id}, v{art.version})")

    if run.checkpoint:
        typer.echo(f"\nCheckpoint saved: {run.checkpoint.run_id}")
        typer.echo(f"  Completed: {run.checkpoint.completed_stages}")
        typer.echo(f"  Next: {run.checkpoint.next_stage_id or '(done)'}")

    evidence_path = evidence_dir / f"{run.run_id}.evidence.json"
    if evidence_path.exists():
        typer.echo(f"\nEvidence: {evidence_path}")


@app.command("execution-status")
def execution_status(
    run_id: str = typer.Argument(..., help="Execution run ID to inspect."),
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_checkpoints",
        help="Directory for checkpoints.",
    ),
    evidence_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_evidence",
        help="Directory for execution evidence.",
    ),
) -> None:
    """Inspect the status and evidence of an execution run."""
    evidence_path = evidence_dir / f"{run_id}.evidence.json"
    if evidence_path.exists():
        data = json.loads(evidence_path.read_text(encoding="utf-8"))
        typer.echo(json.dumps(data, indent=2))
        return

    from novelwriter.execution.checkpoint import CheckpointManager

    mgr = CheckpointManager(checkpoint_dir=checkpoint_dir)
    cp = mgr.load(run_id)
    if cp:
        typer.echo(f"Checkpoint for {run_id}:")
        typer.echo(f"  Completed stages: {cp.completed_stages}")
        typer.echo(f"  Next stage: {cp.next_stage_id or '(done)'}")
        typer.echo(f"  Artifacts: {list(cp.artifacts.keys())}")
        return

    typer.echo(f"No evidence or checkpoint found for run '{run_id}'.", err=True)
    raise typer.Exit(code=1)


@app.command("resume-execution")
def resume_execution(
    run_id: str = typer.Argument(..., help="Run ID to resume from checkpoint."),
    stages: str = typer.Option(
        "",
        help="Comma-separated remaining stage IDs (auto-derived if empty).",
    ),
    checkpoint_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_checkpoints",
        help="Directory for checkpoints.",
    ),
    evidence_dir: Path = typer.Option(
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_evidence",
        help="Directory for execution evidence.",
    ),
) -> None:
    """Resume a paused execution run from its last checkpoint."""
    from novelwriter.execution import ExecutionEngine
    from novelwriter.execution.checkpoint import CheckpointManager
    from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
    from novelwriter.stages import StageRegistry

    remaining = [s.strip() for s in stages.split(",") if s.strip()] or None

    engine = ExecutionEngine(
        registry=StageRegistry.with_defaults(),
        provider=ExecutionProviderAdapter(),
        checkpoint_manager=CheckpointManager(checkpoint_dir=checkpoint_dir),
        evidence_dir=evidence_dir,
    )

    run = engine.resume_from_checkpoint(run_id, remaining_stages=remaining)
    if run is None:
        typer.echo(f"No resumable checkpoint found for '{run_id}'.", err=True)
        raise typer.Exit(code=1)

    typer.echo(f"Resumed run: {run.run_id} — status: {run.status.value}")
    for outcome in run.stage_outcomes:
        emoji = "✅" if outcome.status.value == "completed" else "❌"
        typer.echo(f"  {emoji} {outcome.stage_id} ({outcome.duration_ms}ms)")


@app.command("source-registry")
def source_registry_cmd(
    batch_dir: Path = typer.Option(
        ...,
        exists=True,
        readable=True,
        help="Path to a batch directory containing batch_manifest.json.",
    ),
    output: Path = typer.Option(
        REPO_ROOT
        / "workstreams"
        / "source_intelligence_retrieval"
        / "staging"
        / "source_registry.json",
        help="Output path for the registry JSON file.",
    ),
) -> None:
    """Build the source registry from a batch directory."""
    from novelwriter.source_registry import SourceRegistry

    registry = SourceRegistry()
    for manifest_name in ("batch_manifest.json", "production_manifest.json"):
        manifest_path = batch_dir / manifest_name
        if manifest_path.exists():
            entries = registry.ingest_batch_manifest(manifest_path)
            typer.echo(f"Ingested {len(entries)} sources from {manifest_name}.")
    if registry.violations:
        typer.echo(f"  {len(registry.violations)} gating violation(s) recorded.")
    registry.save(output)
    typer.echo(f"Registry saved to {output} ({len(registry)} entries).")


@app.command("source-retrieve")
def source_retrieve_cmd(
    batch_dir: Path = typer.Option(
        ...,
        exists=True,
        readable=True,
        help="Path to a batch directory with outputs/ subdirectory.",
    ),
    record_type: str | None = typer.Option(None, help="Filter by record type."),
    pack_family: str | None = typer.Option(None, help="Filter by pack family."),
    min_confidence: float | None = typer.Option(None, help="Minimum extraction confidence."),
    limit: int = typer.Option(20, help="Maximum results."),
) -> None:
    """Query the source/evidence layer from a batch directory."""
    from novelwriter.source_retrieval import SourceRetriever, load_batch_outputs

    registry, store = load_batch_outputs(batch_dir)
    retriever = SourceRetriever(registry, store)
    result = retriever.retrieve(
        record_type=record_type,
        pack_family=pack_family,
        min_confidence=min_confidence,
        limit=limit,
    )
    typer.echo(f"Retrieved {result.count} records.")
    typer.echo(f"  Governance: {result.source_governance}")
    for rec in result.records[:5]:
        typer.echo(
            f"  - {rec.record_id} type={rec.record_type} " f"conf={rec.extraction_confidence:.2f}"
        )
    if result.count > 5:
        typer.echo(f"  ... and {result.count - 5} more.")


@app.command("source-stats")
def source_stats_cmd(
    batch_dir: Path = typer.Option(
        ...,
        exists=True,
        readable=True,
        help="Path to a batch directory with outputs/ subdirectory.",
    ),
) -> None:
    """Show statistics for the source/evidence layer."""
    from novelwriter.source_retrieval import load_batch_outputs

    registry, store = load_batch_outputs(batch_dir)
    typer.echo(f"Registry: {len(registry)} sources")
    violations = registry.validate_all()
    if violations:
        typer.echo(f"  {len(violations)} gating violation(s)")
    stats = store.stats()
    typer.echo(f"Record store: {stats['total_records']} records from {stats['loaded_files']} files")
    for rtype, count in sorted(stats["record_type_counts"].items()):
        typer.echo(f"  {rtype}: {count}")
    for family, count in sorted(stats["pack_family_counts"].items()):
        typer.echo(f"  [pack] {family}: {count}")


@app.command("serve")
def serve_control_plane(
    host: str = typer.Option("127.0.0.1", help="Host interface."),
    port: int = typer.Option(8000, help="Port to bind."),
) -> None:
    """Launch the NovelWriter local web control plane."""
    import uvicorn

    uvicorn.run("novelwriter.web.app:app", host=host, port=port, reload=False)


# ---------------------------------------------------------------------------
# Platform reliability & governance sub-commands
# ---------------------------------------------------------------------------

platform_app = typer.Typer(help="Platform reliability & governance tooling.")
app.add_typer(platform_app, name="platform")


@platform_app.command("setup-validate")
def platform_setup_validate(
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Run pre-flight environment validation checks."""
    from workstreams.platform_reliability_governance.cli import cmd_setup_validate

    raise typer.Exit(code=cmd_setup_validate(output_json=json_output))


@platform_app.command("diagnose")
def platform_diagnose(
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Run runtime diagnostics for all system components."""
    from workstreams.platform_reliability_governance.cli import cmd_diagnose

    raise typer.Exit(code=cmd_diagnose(output_json=json_output))


@platform_app.command("check-governance")
def platform_check_governance(
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Run governance policy compliance checks."""
    from workstreams.platform_reliability_governance.cli import cmd_check_governance

    raise typer.Exit(code=cmd_check_governance(output_json=json_output))


@platform_app.command("check-integrity")
def platform_check_integrity(
    directory: str = typer.Option("", "--dir", help="Directory to scan."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Verify artifact integrity with corruption detection."""
    from workstreams.platform_reliability_governance.cli import cmd_check_integrity

    d = Path(directory) if directory else None
    raise typer.Exit(code=cmd_check_integrity(directory=d, output_json=json_output))


@platform_app.command("validate-manifest")
def platform_validate_manifest(
    path: str = typer.Option("", "--path", help="Manifest file path."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Validate MASTER_MANIFEST.json or a specified manifest."""
    from workstreams.platform_reliability_governance.cli import cmd_validate_manifest

    p = Path(path) if path else None
    raise typer.Exit(code=cmd_validate_manifest(manifest_path=p, output_json=json_output))


@platform_app.command("audit-log")
def platform_audit_log(
    event_type: str = typer.Option("", "--type", help="Filter by event type."),
    artifact_id: str = typer.Option("", "--artifact", help="Filter by artifact ID."),
    run_id: str = typer.Option("", "--run", help="Filter by run ID."),
    limit: int = typer.Option(50, "--limit", help="Max events to return."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Query the structured audit trail."""
    from workstreams.platform_reliability_governance.cli import cmd_audit_log

    raise typer.Exit(
        code=cmd_audit_log(
            event_type=event_type or None,
            artifact_id=artifact_id or None,
            run_id=run_id or None,
            limit=limit,
            output_json=json_output,
        )
    )


if __name__ == "__main__":
    sys.exit(app())
