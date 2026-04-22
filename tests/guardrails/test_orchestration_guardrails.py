from __future__ import annotations

import logging

from novelwriter.orchestrator import AgentRole, ExecutionEngine, GraphDefinition, StepDefinition
from novelwriter.providers import MockProvider, ProviderRegistry

def test_provider_preference_downgrade_is_observable(tmp_path, caplog) -> None:
    registry = ProviderRegistry()
    provider = MockProvider(provider_id="fallback-provider")
    registry.register(provider.get_config().provider_id, provider)
    engine = ExecutionEngine(registry, checkpoint_dir=tmp_path, deterministic=True)

    graph = GraphDefinition(
        graph_id="g1",
        name="guardrail",
        steps=[
            StepDefinition(
                step_id="s1",
                step_type="concept",
                agent_role=AgentRole.concept_strategist,
                task_type="concept_generation",
                prompt_template="{seed}",
                provider_preference="missing-provider",
            )
        ],
        entry_steps=["s1"],
        terminal_steps=["s1"],
    )

    with caplog.at_level(logging.WARNING):
        trace = engine.execute(graph=graph, project_id="PROJ-1", initial_context={"seed": "x"})

    record = trace.steps[0]
    explicit_signal = (
        "preferred" in caplog.text.lower()
        or "fallback" in caplog.text.lower()
        or bool(record.warnings)
    )
    assert explicit_signal, "downgrade must be explicitly surfaced to callers"
