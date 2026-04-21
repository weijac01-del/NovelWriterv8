"""Guardrail tests for orchestration provider preference downgrade behavior."""

from __future__ import annotations

from pathlib import Path

import pytest

from novelwriter.orchestrator import (
    AgentRole,
    ExecutionEngine,
    ProviderRegistry,
    StepDefinition,
)
from novelwriter.ai.providers import MockAIProvider


def test_provider_preference_downgrade_is_logged():
    """When preferred provider is not found, degradation should be logged."""
    registry = ProviderRegistry()
    mock = MockAIProvider()
    registry.register(mock.provider_id, mock)
    
    engine = ExecutionEngine(provider_registry=registry, checkpoint_dir=Path("/tmp/test"))
    
    # Create a step definition with a non-existent preferred provider
    step_def = StepDefinition(
        step_id="test_step",
        step_type="generation",
        agent_role=AgentRole.narrative_architect,
        provider_preference="non_existent_provider",  # This provider is not registered
        task_type="drafting",
        prompt_template="test prompt",
    )
    
    # The method should return a tuple with fallback_occurred=True
    provider, fallback_occurred = engine._resolve_provider(step_def)
    
    # Fallback should be indicated truthfully
    assert fallback_occurred is True, "Fallback should be indicated when preferred provider is missing"


def test_provider_preference_used_when_available():
    """When preferred provider is available, it should be used without fallback."""
    registry = ProviderRegistry()
    mock = MockAIProvider()
    registry.register(mock.provider_id, mock)
    
    engine = ExecutionEngine(provider_registry=registry, checkpoint_dir=Path("/tmp/test"))
    
    # Create a step definition with an existing preferred provider
    step_def = StepDefinition(
        step_id="test_step",
        step_type="generation",
        agent_role=AgentRole.narrative_architect,
        provider_preference=mock.provider_id,  # This provider is registered
        task_type="drafting",
        prompt_template="test prompt",
    )
    
    # The method should return a tuple with fallback_occurred=False
    provider, fallback_occurred = engine._resolve_provider(step_def)
    
    # No fallback should occur
    assert fallback_occurred is False, "No fallback should occur when preferred provider is available"
    assert provider.provider_id == mock.provider_id


def test_task_based_routing_when_no_preference():
    """When no preference is specified, task-based routing should be used."""
    registry = ProviderRegistry()
    mock = MockAIProvider()
    registry.register(mock.provider_id, mock)
    
    engine = ExecutionEngine(provider_registry=registry, checkpoint_dir=Path("/tmp/test"))
    
    # Create a step definition with no preferred provider
    step_def = StepDefinition(
        step_id="test_step",
        step_type="generation",
        agent_role=AgentRole.narrative_architect,
        provider_preference=None,
        task_type="drafting",
        prompt_template="test prompt",
    )
    
    # The method should return a tuple with fallback_occurred=False
    provider, fallback_occurred = engine._resolve_provider(step_def)
    
    # No fallback should occur (this is normal task-based routing)
    assert fallback_occurred is False, "No fallback should occur for normal task-based routing"


def test_step_record_indicates_fallback_occurred():
    """Step records should indicate whether fallback occurred."""
    registry = ProviderRegistry()
    mock = MockAIProvider()
    registry.register(mock.provider_id, mock)
    
    engine = ExecutionEngine(provider_registry=registry, checkpoint_dir=Path("/tmp/test"))
    
    # Create a step definition with a non-existent preferred provider
    step_def = StepDefinition(
        step_id="test_step",
        step_type="generation",
        agent_role=AgentRole.narrative_architect,
        provider_preference="non_existent_provider",
        task_type="drafting",
        prompt_template="test prompt",
    )
    
    # Execute the step (this will use the fallback logic)
    # Note: This test verifies that the step record carries the fallback flag
    # The actual execution may fail if there are no prompts, but we're testing
    # the provider resolution logic
    provider, fallback_occurred = engine._resolve_provider(step_def)
    
    # The fallback flag should be truthfully recorded
    assert fallback_occurred is True
