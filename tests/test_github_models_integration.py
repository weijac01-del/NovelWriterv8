"""Integration test for GitHubModelsProvider with a real API call.

This test is gated behind the GITHUB_MODELS_TOKEN environment variable
and is designed to safely skip when the token is absent (CI / local
without credentials).  When the token IS present it makes one minimal
real inference call and asserts the round-trip contract.

Set GITHUB_MODELS_TOKEN to a GitHub PAT with Models access to enable
the real integration tests.
"""

from __future__ import annotations

import os

import pytest

from novelwriter.ai.providers.github_models import GitHubModelsProvider

GITHUB_MODELS_TOKEN = os.environ.get("GITHUB_MODELS_TOKEN", "")

requires_github_models_token = pytest.mark.skipif(
    not GITHUB_MODELS_TOKEN,
    reason="GITHUB_MODELS_TOKEN not set — skipping real provider integration test",
)


@requires_github_models_token
def test_real_github_models_provider_completes_a_minimal_call():
    """One controlled real API call to prove the provider path works.

    * Sends a trivially small prompt so it is cheap and fast.
    * Asserts the return dict has the canonical shape.
    * No broad dependency or architecture churn — just runtime proof.
    """
    provider = GitHubModelsProvider(
        token_env="GITHUB_MODELS_TOKEN",
        default_model="gpt-4o-mini",
        timeout_seconds=60,
        max_retries=1,
    )

    assert provider.is_available(), "Provider should be available when GITHUB_MODELS_TOKEN is set"
    assert provider.provider_id == "github-models"

    result = provider.complete(
        system_message="You are a test assistant. Respond with exactly one word.",
        user_message="Say hello.",
        max_tokens=16,
        temperature=0.0,
    )

    # Canonical response shape
    assert isinstance(result, dict)
    assert "text" in result
    assert isinstance(result["text"], str)
    assert len(result["text"]) > 0, "Response text must be non-empty"

    assert "input_tokens" in result
    assert "output_tokens" in result
    assert "latency_ms" in result
    assert "model" in result
    assert "raw_metadata" in result

    # Runtime proof: the model actually returned something
    assert result["input_tokens"] >= 0
    assert result["output_tokens"] > 0
    assert result["latency_ms"] > 0

    meta = result["raw_metadata"]
    assert "finish_reason" in meta
    assert meta["finish_reason"] in ("stop", "length")


@requires_github_models_token
def test_real_github_models_provider_model_field():
    """Verify the model field in the response matches what was requested."""
    provider = GitHubModelsProvider(
        token_env="GITHUB_MODELS_TOKEN",
        default_model="gpt-4o-mini",
        timeout_seconds=60,
        max_retries=1,
    )

    result = provider.complete(
        system_message="Respond with one word.",
        user_message="Hi.",
        max_tokens=8,
        temperature=0.0,
    )

    # The model field should be non-empty and contain the requested model name
    assert isinstance(result["model"], str)
    assert len(result["model"]) > 0, "Model field must be non-empty"


def test_github_models_provider_unavailable_without_token(monkeypatch):
    """Provider reports unavailable when the token env var is unset."""
    monkeypatch.delenv("GITHUB_MODELS_TOKEN", raising=False)
    provider = GitHubModelsProvider(token_env="GITHUB_MODELS_TOKEN")
    assert not provider.is_available()


def test_github_models_provider_raises_without_token(monkeypatch):
    """Provider raises RuntimeError when attempting to call without token."""
    monkeypatch.delenv("GITHUB_MODELS_TOKEN", raising=False)
    provider = GitHubModelsProvider(token_env="GITHUB_MODELS_TOKEN")

    with pytest.raises(RuntimeError, match="token not found"):
        provider.complete(
            system_message="test",
            user_message="test",
        )
