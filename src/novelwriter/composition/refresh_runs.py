"""Refresh-run seam for downstream Flow Through backend slices.

This module intentionally provides scaffold interfaces only. Flow Through run
execution is deferred to the dedicated refresh implementation slice.
"""

from __future__ import annotations

from typing import Any


class RefreshRunService:
    """Boundary object for future chapter refresh run orchestration."""

    def start_refresh(self, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        raise NotImplementedError("Refresh runs are not yet implemented in this backend slice.")
