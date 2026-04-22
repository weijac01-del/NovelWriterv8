from __future__ import annotations

import json
from pathlib import Path

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode, InferenceStatus, StageConfig
from novelwriter.ai.providers.registry import AIProviderRegistry
from novelwriter.governance.dependency_graph import DependencyGraph
from novelwriter.governance import api as governance_api
from novelwriter.governance.persistence import GovernancePersistenceAdapter
from novelwriter.governance.propagation_engine import ImpactPropagationEngine
from novelwriter.orchestrator import AgentRole, ExecutionEngine, StepDefinition
from novelwriter.providers import MockProvider, ProviderRegistry
from novelwriter.web import app as web_app
from novelwriter.web import workflow_jobs
from novelwriter.web.workflow_jobs import _load_json_with_health


class _AlwaysFailProvider:
    provider_id = "failing-real"

    def is_available(self):
        return True

    def complete(self, **_kwargs):
        raise RuntimeError("provider exploded")


def test_orchestrator_surfaces_preferred_provider_downgrade(tmp_path: Path) -> None:
    registry = ProviderRegistry()
    registry.register("MOCK-001", MockProvider())
    engine = ExecutionEngine(registry, tmp_path)
    step = StepDefinition(
        step_id="s1",
        step_type="draft",
        agent_role=AgentRole.drafter,
        task_type="scene_drafting",
        prompt_template="write",
        provider_preference="MISSING-PROVIDER",
    )

    record = engine._execute_step(step, {})

    assert record.status.value == "completed"
    assert record.error_message is None
    assert record.warnings
    assert "Preferred provider" in record.warnings[0]


def test_pipeline_analytics_load_health_and_parse_warnings(tmp_path: Path) -> None:
    from novelwriter.pipeline_analytics import PipelineAnalytics

    analytics = PipelineAnalytics(tmp_path)
    assert analytics.load_status.state == "no_analytics_yet"

    (tmp_path / "pipeline_analytics.json").write_text("{not-json", encoding="utf-8")
    corrupt = PipelineAnalytics(tmp_path)
    assert corrupt.load_status.state == "corrupt"

    class _Stage:
        stage = "qa_evaluation"
        summary = "PASS: nope/total checks passed"
        status = "success"

    qa = corrupt._extract_qa_metric(type("R", (), {"stages": [_Stage()], "revision_applied": False}))
    assert qa is not None
    assert qa.parse_warnings


def test_governance_load_status_distinguishes_absent_corrupt_partial(tmp_path: Path) -> None:
    pid = "P1"
    adapter = GovernancePersistenceAdapter(pid, data_dir=tmp_path)
    engine = ImpactPropagationEngine(DependencyGraph(pid))

    assert adapter.load_into(engine).state == "missing"

    state_file = tmp_path / pid / "governance_state.json"
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text("{bad", encoding="utf-8")
    assert adapter.load_into(engine).state == "corrupt"

    state_file.write_text(
        json.dumps({"dependency_edges": [{"not": "an edge"}], "impact_reports": {}, "reconcile_records": {}, "record_meta": {"x": ["only-one"]}}),
        encoding="utf-8",
    )
    partial = adapter.load_into(engine)
    assert partial.state == "loaded_with_warnings"
    assert partial.warnings


def test_governance_api_load_status_recovers_after_successful_save(tmp_path: Path) -> None:
    project_id = "P2"
    governance_api._engines.clear()
    governance_api._graphs.clear()
    governance_api._adapters.clear()

    state_file = tmp_path / project_id / "governance_state.json"
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text("{broken", encoding="utf-8")

    governance_api._get_or_create_engine(project_id, data_dir=tmp_path)
    assert governance_api._get_load_status(project_id).state == "corrupt"

    governance_api._save_engine(project_id)
    assert governance_api._get_load_status(project_id).state == "loaded"


def test_governance_api_load_status_refreshes_after_external_repair(tmp_path: Path) -> None:
    project_id = "P3"
    governance_api._engines.clear()
    governance_api._graphs.clear()
    governance_api._adapters.clear()

    state_file = tmp_path / project_id / "governance_state.json"
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text("{broken", encoding="utf-8")

    governance_api._get_or_create_engine(project_id, data_dir=tmp_path)
    assert governance_api._get_load_status(project_id).state == "corrupt"

    state_file.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "dependency_edges": [],
                "impact_reports": {},
                "reconcile_records": {},
                "record_meta": {},
            }
        ),
        encoding="utf-8",
    )
    assert governance_api._get_load_status(project_id).state == "loaded"


def test_governance_api_load_status_refreshes_after_external_corruption(tmp_path: Path) -> None:
    project_id = "P4"
    governance_api._engines.clear()
    governance_api._graphs.clear()
    governance_api._adapters.clear()

    state_file = tmp_path / project_id / "governance_state.json"
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "dependency_edges": [],
                "impact_reports": {},
                "reconcile_records": {},
                "record_meta": {},
            }
        ),
        encoding="utf-8",
    )

    governance_api._get_or_create_engine(project_id, data_dir=tmp_path)
    assert governance_api._get_load_status(project_id).state == "loaded"

    state_file.write_text("{broken", encoding="utf-8")
    assert governance_api._get_load_status(project_id).state == "corrupt"


def test_ai_real_mode_no_implicit_mock_fallback_and_prompt_failure() -> None:
    cfg = AILayerConfig(mode=AIMode.real, persist_records=False)
    assert cfg.mode == AIMode.real

    reg = AIProviderRegistry()
    reg.register(_AlwaysFailProvider(), default=True)
    from novelwriter.ai.providers.mock import MockAIProvider

    reg.register(MockAIProvider())
    executor = AIExecutor(cfg, provider_registry=reg)

    failed_real = executor.run_stage(
        StageConfig(
            stage_name="drafting",
            model_id="m",
            prompt_id="drafting",
            fallback_to_mock=True,
        ),
        variables={"chapter_outline": "x", "context": "y"},
    )
    assert failed_real.status == InferenceStatus.inference_failure
    assert failed_real.provider_id == "failing-real"

    missing_prompt = executor.run_stage(
        StageConfig(stage_name="x", model_id="m", prompt_id="missing"),
        variables={"x": "y"},
    )
    assert missing_prompt.status == InferenceStatus.inference_failure
    assert "not registered" in str(missing_prompt.error_message)


def test_ai_persistence_failure_sets_audit_flag(tmp_path: Path) -> None:
    cfg = AILayerConfig(mode=AIMode.mock, persist_records=True, records_dir="/dev/null/blocked")
    executor = AIExecutor(cfg)
    record = executor.run_stage(
        StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting"),
        variables={},
    )
    assert record.audit_persisted is False
    assert record.audit_persistence_error


def test_workflow_json_health_loader() -> None:
    p = Path("/tmp/nonexistent-workflow-health.json")
    payload, status = _load_json_with_health(p)
    assert payload is None
    assert status == "missing"


def test_composition_snapshot_surfaces_degraded_required_load(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(web_app, "ARTIFACT_DIR", tmp_path)
    monkeypatch.setattr(web_app, "_project_spec_payload", lambda _pid: (_ for _ in ()).throw(RuntimeError("missing spec")))
    monkeypatch.setattr(web_app, "_project_runtime_controls_payload", lambda _pid: {"selected_packs": {}})

    packet = {"revision_id": "R1", "mode_metadata": {"workflow_mode": "hybrid"}}
    record = web_app._build_composition_snapshot("PROJ", "CH1", packet, 1)
    assert record["load_health"] == "degraded"
    assert any("spec_load_failed" in warning for warning in record["load_warnings"])


def test_refresh_run_seam_remains_loud() -> None:
    from novelwriter.composition.refresh_runs import RefreshRunService

    with __import__("pytest").raises(NotImplementedError):
        RefreshRunService().start_refresh()


def test_golden_path_surfaces_analytics_degradation(monkeypatch, tmp_path: Path) -> None:
    from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

    class _FailingAnalytics:
        def __init__(self, *args, **kwargs):
            pass

        def record_run(self, _result):
            raise RuntimeError("analytics write failed")

    monkeypatch.setattr("novelwriter.golden_path.PipelineAnalytics", _FailingAnalytics)
    runner = GoldenPathRunner(output_dir=tmp_path)
    prepared = runner.prepare_concepts(
        GoldenPathInput(seed_idea="A quiet cartographer maps impossible storms.")
    )
    selected = prepared.auto_selected_concept_id or prepared.concept_candidates[0].concept.metadata.id
    result = runner.complete_from_greenlight(prepared, selected)
    assert any("Pipeline analytics degraded" in warning for warning in result.warnings)


def test_session_loader_distinguishes_invalid_payloads(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(web_app, "CHECKPOINT_DIR", tmp_path)

    missing = web_app._load_golden_path_session_if_present("RUN-MISSING")
    assert missing is None

    invalid_json = tmp_path / "golden-path-session-RUN-BAD-JSON.json"
    invalid_json.write_text("{broken", encoding="utf-8")
    try:
        web_app._load_golden_path_session_if_present("RUN-BAD-JSON")
        assert False, "invalid json must not be treated as absent"
    except web_app.HTTPException as exc:
        assert exc.status_code == 409
        assert exc.detail["session_state_health"] == "unreadable"

    invalid_root = tmp_path / "golden-path-session-RUN-BAD-ROOT.json"
    invalid_root.write_text("[]", encoding="utf-8")
    try:
        web_app._load_golden_path_session_if_present("RUN-BAD-ROOT")
        assert False, "invalid root must not be treated as absent"
    except web_app.HTTPException as exc:
        assert exc.status_code == 409
        assert exc.detail["session_state_health"] == "invalid_root"

    invalid_shape = tmp_path / "golden-path-session-RUN-BAD-SHAPE.json"
    invalid_shape.write_text(json.dumps({"run_id": "RUN-BAD-SHAPE", "status": "running"}), encoding="utf-8")
    try:
        web_app._load_golden_path_session_if_present("RUN-BAD-SHAPE")
        assert False, "invalid shape must not be treated as absent"
    except web_app.HTTPException as exc:
        assert exc.status_code == 409
        assert exc.detail["session_state_health"] == "invalid_shape"


def test_run_detail_marks_workflow_state_unavailable_when_state_file_missing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(web_app, "CHECKPOINT_DIR", tmp_path)
    run_id = "RUN-NO-WS"
    session_path = tmp_path / f"golden-path-session-{run_id}.json"
    session_path.write_text(
        json.dumps(
            {
                "run_id": run_id,
                "project_id": "PROJ-1",
                "project_title": "P",
                "status": "running",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
                "prepared": {"input": {"title": "P", "genre": "G"}},
            }
        ),
        encoding="utf-8",
    )

    session = web_app._load_golden_path_session(run_id)
    detail = web_app._golden_path_run_detail(session)
    assert detail["workflow_state"]["authoritative"] is False
    assert detail["workflow_state"]["workflow_state_health"] == "missing"


def test_execute_locked_spec_job_fails_closed_on_unreadable_existing_workflow_state(
    tmp_path: Path, monkeypatch
) -> None:
    run_id = "RUN-UNREADABLE-STATE"
    state_path = tmp_path / f"workflow-state-{run_id}.json"
    state_path.write_text("{broken", encoding="utf-8")
    (tmp_path / f"golden-path-session-{run_id}.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        workflow_jobs.PreparedSpecRun,
        "model_validate",
        staticmethod(lambda _payload: object()),
    )

    with __import__("pytest").raises(RuntimeError, match="Workflow state is unreadable/invalid"):
        workflow_jobs.execute_locked_spec_job(
            run_id=run_id,
            checkpoint_dir=str(tmp_path),
            output_dir=str(tmp_path),
            spec_run_payload={},
        )


def test_execute_locked_spec_job_fails_closed_on_invalid_root_existing_workflow_state(
    tmp_path: Path, monkeypatch
) -> None:
    run_id = "RUN-INVALID-ROOT-STATE"
    state_path = tmp_path / f"workflow-state-{run_id}.json"
    state_path.write_text("[]", encoding="utf-8")
    (tmp_path / f"golden-path-session-{run_id}.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        workflow_jobs.PreparedSpecRun,
        "model_validate",
        staticmethod(lambda _payload: object()),
    )

    with __import__("pytest").raises(RuntimeError, match="Workflow state is unreadable/invalid"):
        workflow_jobs.execute_locked_spec_job(
            run_id=run_id,
            checkpoint_dir=str(tmp_path),
            output_dir=str(tmp_path),
            spec_run_payload={},
        )


def test_execute_locked_spec_job_allows_missing_existing_workflow_state(tmp_path: Path, monkeypatch) -> None:
    run_id = "RUN-MISSING-STATE"
    session_path = tmp_path / f"golden-path-session-{run_id}.json"
    session_path.write_text(
        json.dumps({"run_id": run_id, "status": "running", "updated_at": "2026-01-01T00:00:00Z"}),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        workflow_jobs.PreparedSpecRun,
        "model_validate",
        staticmethod(lambda _payload: object()),
    )

    class _FakeRunner:
        def __init__(self, output_dir):
            self.output_dir = output_dir

        def complete_from_locked_spec(self, _spec_run, progress_callback=None):
            class _Result:
                def __init__(self, rid: str):
                    self.success = True
                    self.error = None
                    self.run_id = rid

                def model_dump(self, mode="json"):
                    return {"run_id": self.run_id, "success": True}

            result = _Result(run_id)
            if progress_callback is not None:
                progress_callback(result)
            return result

    monkeypatch.setattr(workflow_jobs, "GoldenPathRunner", _FakeRunner)
    monkeypatch.setattr(
        workflow_jobs,
        "_workflow_payload",
        lambda *_args, **_kwargs: {"run_id": run_id, "status": "completed"},
    )
    monkeypatch.setattr(workflow_jobs, "_append_event", lambda *_args, **_kwargs: None)

    out = workflow_jobs.execute_locked_spec_job(
        run_id=run_id,
        checkpoint_dir=str(tmp_path),
        output_dir=str(tmp_path),
        spec_run_payload={},
    )
    assert out["status"] == "completed"
