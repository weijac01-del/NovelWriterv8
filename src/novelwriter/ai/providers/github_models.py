"""GitHub Models provider — primary experimental inference backbone.

Uses the GitHub Models inference endpoint (Azure AI Inference compatible)
for chat completions.  Requires a GitHub token with Models access.

Architecture note: GitHub Models is treated as the experimental/dev
inference layer.  The provider abstraction ensures future portability
to other providers (OpenAI, Anthropic, local models, etc.).
"""

from __future__ import annotations

import json
import os
import time
from typing import Any

from novelwriter.ai.providers.base import AIProvider


class GitHubModelsProvider(AIProvider):
    """AI provider backed by GitHub Models inference API.

    Parameters
    ----------
    token_env:
        Name of the environment variable holding the GitHub token.
    api_base_url:
        Base URL for the inference endpoint.
    default_model:
        Model to use when none is specified per-call.
    timeout_seconds:
        HTTP request timeout.
    max_retries:
        Number of retries on transient failures.
    """

    def __init__(
        self,
        *,
        token_env: str = "GITHUB_TOKEN",
        api_base_url: str = "https://models.inference.ai.azure.com",
        default_model: str = "gpt-4o-mini",
        timeout_seconds: int = 120,
        max_retries: int = 2,
    ) -> None:
        self._token_env = token_env
        self._api_base_url = api_base_url.rstrip("/")
        self._default_model = default_model
        self._timeout = timeout_seconds
        self._max_retries = max_retries
        self._provider_id = "github-models"

    @property
    def provider_id(self) -> str:
        return self._provider_id

    @property
    def model_name(self) -> str:
        return self._default_model

    def _get_token(self) -> str | None:
        return os.environ.get(self._token_env)

    def is_available(self) -> bool:
        """Check if the provider has a valid token configured."""
        token = self._get_token()
        return token is not None and len(token) > 0

    def supports_structured_output(self) -> bool:
        return True

    def complete(
        self,
        *,
        system_message: str,
        user_message: str,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        top_p: float = 1.0,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Call GitHub Models chat completion endpoint.

        Uses ``httpx`` for HTTP calls (already a project dependency).
        """
        token = self._get_token()
        if not token:
            raise RuntimeError(
                f"GitHub Models token not found in ${self._token_env}. "
                "Set the environment variable to enable real AI inference."
            )

        target_model = model or self._default_model
        url = f"{self._api_base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        body = {
            "model": target_model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p,
        }

        import httpx

        last_error: Exception | None = None
        for attempt in range(self._max_retries + 1):
            start = time.monotonic()
            try:
                response = httpx.post(
                    url,
                    headers=headers,
                    json=body,
                    timeout=self._timeout,
                )
                latency_ms = int((time.monotonic() - start) * 1000)

                if response.status_code == 401:
                    raise RuntimeError("GitHub Models authentication failed (HTTP 401).")
                if response.status_code == 429:
                    # Rate limited — retry after brief delay
                    if attempt < self._max_retries:
                        time.sleep(2 ** attempt)
                        continue
                response.raise_for_status()

                data = response.json()
                choice = data["choices"][0]
                usage = data.get("usage", {})

                return {
                    "text": choice["message"]["content"],
                    "input_tokens": usage.get("prompt_tokens", 0),
                    "output_tokens": usage.get("completion_tokens", 0),
                    "latency_ms": latency_ms,
                    "model": data.get("model", target_model),
                    "raw_metadata": {
                        "finish_reason": choice.get("finish_reason"),
                        "id": data.get("id"),
                        "system_fingerprint": data.get("system_fingerprint"),
                    },
                }

            except httpx.TimeoutException as exc:
                latency_ms = int((time.monotonic() - start) * 1000)
                last_error = exc
                if attempt < self._max_retries:
                    time.sleep(1)
                    continue
                raise RuntimeError(
                    f"GitHub Models request timed out after {self._timeout}s "
                    f"({self._max_retries + 1} attempts)."
                ) from exc

            except httpx.HTTPStatusError as exc:
                last_error = exc
                if attempt < self._max_retries and exc.response.status_code >= 500:
                    time.sleep(2 ** attempt)
                    continue
                raise RuntimeError(
                    f"GitHub Models HTTP error: {exc.response.status_code} — "
                    f"{exc.response.text[:300]}"
                ) from exc

            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    "GitHub Models returned invalid JSON response."
                ) from exc

        # Should not reach here, but just in case
        raise RuntimeError(
            f"GitHub Models call failed after {self._max_retries + 1} attempts: {last_error}"
        )
