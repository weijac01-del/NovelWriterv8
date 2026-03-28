"""Stage registry and contracts for the execution layer."""

from novelwriter.stages.contracts import ArtifactContract, StageContract
from novelwriter.stages.registry import StageRegistry

__all__ = [
    "ArtifactContract",
    "StageContract",
    "StageRegistry",
]
