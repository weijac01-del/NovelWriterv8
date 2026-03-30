"""Runtime diagnostics — deep health checks and component readiness.

Provides structured diagnostics beyond the basic health endpoint:
- Component readiness (backend, artifact store, AI providers)
- Resource usage monitoring
- Pipeline stage health
- Dependency graph integrity
- Configuration consistency
"""

from __future__ import annotations

import importlib
import json
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


class ComponentStatus(str, Enum):
    """Health status of a system component."""

    healthy = "healthy"
    degraded = "degraded"
    unhealthy = "unhealthy"
    unknown = "unknown"


@dataclass
class ComponentHealth:
    """Health assessment for a single component."""

    component: str
    status: ComponentStatus
    message: str
    latency_ms: float = 0.0
    details: dict = field(default_factory=dict)


@dataclass
class ResourceUsage:
    """System resource usage snapshot."""

    disk_total_bytes: int = 0
    disk_used_bytes: int = 0
    disk_free_bytes: int = 0
    disk_usage_pct: float = 0.0
    artifact_count: int = 0
    artifact_total_size_bytes: int = 0


@dataclass
class DiagnosticsReport:
    """Comprehensive diagnostics report."""

    timestamp: str = ""
    overall_status: ComponentStatus = ComponentStatus.unknown
    components: list[ComponentHealth] = field(default_factory=list)
    resource_usage: ResourceUsage | None = None
    configuration: dict = field(default_factory=dict)
    pipeline_status: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()

    @property
    def healthy(self) -> bool:
        return self.overall_status == ComponentStatus.healthy

    def summary(self) -> str:
        lines = [
            f"Diagnostics Report: {self.overall_status.value.upper()}",
            f"  Timestamp: {self.timestamp}",
            "",
            "Components:",
        ]
        for c in self.components:
            icon = {
                "healthy": "✓",
                "degraded": "⚠",
                "unhealthy": "✗",
                "unknown": "?",
            }[c.status.value]
            latency = f" ({c.latency_ms:.0f}ms)" if c.latency_ms > 0 else ""
            lines.append(f"  {icon} {c.component}: {c.message}{latency}")
        if self.resource_usage:
            ru = self.resource_usage
            lines.extend(
                [
                    "",
                    "Resources:",
                    f"  Disk: {ru.disk_usage_pct:.1f}% used "
                    f"({ru.disk_free_bytes // (1024**2)}MB free)",
                    f"  Artifacts: {ru.artifact_count} "
                    f"({ru.artifact_total_size_bytes // 1024}KB total)",
                ]
            )
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "overall_status": self.overall_status.value,
            "healthy": self.healthy,
            "components": [
                {
                    "component": c.component,
                    "status": c.status.value,
                    "message": c.message,
                    "latency_ms": c.latency_ms,
                    "details": c.details,
                }
                for c in self.components
            ],
            "resource_usage": (
                {
                    "disk_total_bytes": self.resource_usage.disk_total_bytes,
                    "disk_used_bytes": self.resource_usage.disk_used_bytes,
                    "disk_free_bytes": self.resource_usage.disk_free_bytes,
                    "disk_usage_pct": self.resource_usage.disk_usage_pct,
                    "artifact_count": self.resource_usage.artifact_count,
                    "artifact_total_size_bytes": self.resource_usage.artifact_total_size_bytes,
                }
                if self.resource_usage
                else None
            ),
            "configuration": self.configuration,
            "pipeline_status": self.pipeline_status,
        }


# ---------------------------------------------------------------------------
# Individual diagnostic checks
# ---------------------------------------------------------------------------


def check_backend_importable() -> ComponentHealth:
    """Check if core backend modules can be imported."""
    start = time.monotonic()
    modules = [
        "novelwriter.models",
        "novelwriter.golden_path",
        "novelwriter.orchestrator",
        "novelwriter.export_engine",
        "novelwriter.continuity_ledger",
        "novelwriter.eval_engine",
    ]
    failed: list[str] = []
    for mod_name in modules:
        try:
            importlib.import_module(mod_name)
        except ImportError:
            failed.append(mod_name)
    elapsed = (time.monotonic() - start) * 1000
    if not failed:
        return ComponentHealth(
            component="backend_modules",
            status=ComponentStatus.healthy,
            message=f"All {len(modules)} core modules importable",
            latency_ms=elapsed,
        )
    if len(failed) < len(modules):
        return ComponentHealth(
            component="backend_modules",
            status=ComponentStatus.degraded,
            message=f"{len(failed)}/{len(modules)} modules failed import",
            latency_ms=elapsed,
            details={"failed_modules": failed},
        )
    return ComponentHealth(
        component="backend_modules",
        status=ComponentStatus.unhealthy,
        message="No core modules importable",
        latency_ms=elapsed,
        details={"failed_modules": failed},
    )


def check_web_app_importable() -> ComponentHealth:
    """Check if the web/API layer can be imported."""
    start = time.monotonic()
    try:
        importlib.import_module("novelwriter.web.app")
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="web_app",
            status=ComponentStatus.healthy,
            message="Web app module importable",
            latency_ms=elapsed,
        )
    except ImportError as e:
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="web_app",
            status=ComponentStatus.unhealthy,
            message=f"Cannot import web app: {e}",
            latency_ms=elapsed,
        )


def check_artifact_store(store_dirs: list[Path] | None = None) -> ComponentHealth:
    """Check artifact storage directories for readiness."""
    start = time.monotonic()
    if store_dirs is None:
        base = Path.cwd()
        store_dirs = [
            base / "02_CORPUS_RUNS",
            base / "04_SPECS",
            base / "05_DRAFTS",
            base / "06_EXPORTS",
        ]
    existing = [d for d in store_dirs if d.exists()]
    writable = [d for d in existing if os.access(d, os.W_OK)]
    elapsed = (time.monotonic() - start) * 1000

    if len(writable) == len(store_dirs):
        return ComponentHealth(
            component="artifact_store",
            status=ComponentStatus.healthy,
            message=f"All {len(store_dirs)} artifact directories ready",
            latency_ms=elapsed,
        )
    if writable:
        return ComponentHealth(
            component="artifact_store",
            status=ComponentStatus.degraded,
            message=f"{len(writable)}/{len(store_dirs)} directories writable",
            latency_ms=elapsed,
            details={
                "missing": [str(d) for d in store_dirs if d not in existing],
                "not_writable": [str(d) for d in existing if d not in writable],
            },
        )
    return ComponentHealth(
        component="artifact_store",
        status=ComponentStatus.unhealthy,
        message="No artifact directories available",
        latency_ms=elapsed,
    )


def check_golden_path_components() -> ComponentHealth:
    """Verify all Golden Path pipeline components are available."""
    start = time.monotonic()
    components = [
        ("InputNormalizer", "novelwriter.golden_path"),
        ("ConceptGenerator", "novelwriter.golden_path"),
        ("SpecValidator", "novelwriter.golden_path"),
        ("GoldenPathRunner", "novelwriter.golden_path"),
    ]
    available: list[str] = []
    missing: list[str] = []
    for class_name, module_name in components:
        try:
            mod = importlib.import_module(module_name)
            if hasattr(mod, class_name):
                available.append(class_name)
            else:
                missing.append(class_name)
        except ImportError:
            missing.append(class_name)
    elapsed = (time.monotonic() - start) * 1000

    if not missing:
        return ComponentHealth(
            component="golden_path_pipeline",
            status=ComponentStatus.healthy,
            message=f"All {len(components)} pipeline components available",
            latency_ms=elapsed,
        )
    if available:
        return ComponentHealth(
            component="golden_path_pipeline",
            status=ComponentStatus.degraded,
            message=f"{len(available)}/{len(components)} components available",
            latency_ms=elapsed,
            details={"missing": missing},
        )
    return ComponentHealth(
        component="golden_path_pipeline",
        status=ComponentStatus.unhealthy,
        message="No pipeline components available",
        latency_ms=elapsed,
    )


def check_governance_policies(repo_root: Path | None = None) -> ComponentHealth:
    """Check governance policy files are present and parseable."""
    start = time.monotonic()
    if repo_root is None:
        repo_root = Path.cwd()
    gov_dir = repo_root / "governance"
    if not gov_dir.exists():
        docs_gov_dir = repo_root / "docs" / "governance"
        if docs_gov_dir.exists():
            gov_dir = docs_gov_dir
    if not gov_dir.exists():
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="governance_policies",
            status=ComponentStatus.unhealthy,
            message="governance/ directory not found",
            latency_ms=elapsed,
        )
    policy_files = list(gov_dir.glob("*.md"))
    elapsed = (time.monotonic() - start) * 1000

    if len(policy_files) >= 6:
        return ComponentHealth(
            component="governance_policies",
            status=ComponentStatus.healthy,
            message=f"{len(policy_files)} policy files present",
            latency_ms=elapsed,
        )
    return ComponentHealth(
        component="governance_policies",
        status=ComponentStatus.degraded,
        message=f"Only {len(policy_files)} policy files (expected ≥6)",
        latency_ms=elapsed,
        details={"found": [f.name for f in policy_files]},
    )


def check_schema_definitions(repo_root: Path | None = None) -> ComponentHealth:
    """Check schema definition files are present."""
    start = time.monotonic()
    if repo_root is None:
        repo_root = Path.cwd()
    schema_dirs = [
        repo_root / "schemas",
        repo_root / "docs" / "schemas",
        repo_root / "pipeline" / "03_PIPELINE" / "schemas",
    ]
    schema_dir = next((path for path in schema_dirs if path.exists()), None)
    if schema_dir is None:
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="schema_definitions",
            status=ComponentStatus.unhealthy,
            message="schemas/ directory not found",
            latency_ms=elapsed,
        )
    schema_files = list(schema_dir.glob("*.md"))
    if not schema_files:
        schema_files = list(schema_dir.glob("*.json"))
    elapsed = (time.monotonic() - start) * 1000

    if len(schema_files) >= 8:
        return ComponentHealth(
            component="schema_definitions",
            status=ComponentStatus.healthy,
            message=f"{len(schema_files)} schema definitions present",
            latency_ms=elapsed,
        )
    return ComponentHealth(
        component="schema_definitions",
        status=ComponentStatus.degraded,
        message=f"Only {len(schema_files)} schema files (expected ≥8)",
        latency_ms=elapsed,
        details={"found": [f.name for f in schema_files]},
    )


def check_master_manifest(repo_root: Path | None = None) -> ComponentHealth:
    """Validate MASTER_MANIFEST.json structure and content."""
    start = time.monotonic()
    if repo_root is None:
        repo_root = Path.cwd()
    manifest_candidates = [
        repo_root / "MASTER_MANIFEST.json",
        repo_root / "docs" / "MASTER_MANIFEST.json",
    ]
    manifest_path = next((path for path in manifest_candidates if path.exists()), None)
    if manifest_path is None:
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="master_manifest",
            status=ComponentStatus.unhealthy,
            message="MASTER_MANIFEST.json not found",
            latency_ms=elapsed,
        )
    try:
        data = json.loads(manifest_path.read_text())
        elapsed = (time.monotonic() - start) * 1000
        if isinstance(data, dict) and ("entries" in data or "artifacts" in data or len(data) > 0):
            return ComponentHealth(
                component="master_manifest",
                status=ComponentStatus.healthy,
                message="MASTER_MANIFEST.json valid JSON",
                latency_ms=elapsed,
                details={"keys": list(data.keys()) if isinstance(data, dict) else []},
            )
        return ComponentHealth(
            component="master_manifest",
            status=ComponentStatus.degraded,
            message="MASTER_MANIFEST.json has unexpected structure",
            latency_ms=elapsed,
        )
    except json.JSONDecodeError as e:
        elapsed = (time.monotonic() - start) * 1000
        return ComponentHealth(
            component="master_manifest",
            status=ComponentStatus.unhealthy,
            message=f"MASTER_MANIFEST.json invalid JSON: {e}",
            latency_ms=elapsed,
        )


def measure_resource_usage(
    artifact_dirs: list[Path] | None = None,
) -> ResourceUsage:
    """Measure disk and artifact resource usage."""
    usage = ResourceUsage()

    # Disk usage for CWD
    try:
        stat = os.statvfs(str(Path.cwd()))
        usage.disk_total_bytes = stat.f_blocks * stat.f_frsize
        usage.disk_free_bytes = stat.f_bavail * stat.f_frsize
        usage.disk_used_bytes = usage.disk_total_bytes - usage.disk_free_bytes
        if usage.disk_total_bytes > 0:
            usage.disk_usage_pct = (usage.disk_used_bytes / usage.disk_total_bytes) * 100
    except (OSError, AttributeError):
        pass  # statvfs not available on all platforms

    # Artifact counts and sizes
    if artifact_dirs is None:
        base = Path.cwd()
        artifact_dirs = [
            base / "02_CORPUS_RUNS",
            base / "04_SPECS",
            base / "05_DRAFTS",
            base / "06_EXPORTS",
        ]
    for d in artifact_dirs:
        if d.exists():
            for f in d.rglob("*"):
                if f.is_file():
                    usage.artifact_count += 1
                    try:
                        usage.artifact_total_size_bytes += f.stat().st_size
                    except OSError:
                        pass
    return usage


# ---------------------------------------------------------------------------
# Aggregate diagnostics
# ---------------------------------------------------------------------------


def run_diagnostics(
    repo_root: Path | None = None,
    include_resources: bool = True,
) -> DiagnosticsReport:
    """Run comprehensive diagnostics and return a structured report.

    This is the main entry point for runtime diagnostics.
    """
    report = DiagnosticsReport()

    # Component checks
    report.components.append(check_backend_importable())
    report.components.append(check_web_app_importable())
    report.components.append(check_artifact_store())
    report.components.append(check_golden_path_components())
    report.components.append(check_governance_policies(repo_root))
    report.components.append(check_schema_definitions(repo_root))
    report.components.append(check_master_manifest(repo_root))

    # Resource usage
    if include_resources:
        report.resource_usage = measure_resource_usage()

    # Configuration snapshot
    report.configuration = {
        "python_version": f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}",
        "cwd": str(Path.cwd()),
        "backend_host": os.environ.get("NOVELWRITER_BACKEND_HOST", "127.0.0.1"),
        "backend_port": os.environ.get("NOVELWRITER_BACKEND_PORT", "8000"),
    }

    # Pipeline stage status
    report.pipeline_status = _check_pipeline_stage_artifacts(repo_root)

    # Compute overall status
    statuses = [c.status for c in report.components]
    if all(s == ComponentStatus.healthy for s in statuses):
        report.overall_status = ComponentStatus.healthy
    elif any(s == ComponentStatus.unhealthy for s in statuses):
        report.overall_status = ComponentStatus.unhealthy
    elif any(s == ComponentStatus.degraded for s in statuses):
        report.overall_status = ComponentStatus.degraded
    else:
        report.overall_status = ComponentStatus.unknown

    return report


def _check_pipeline_stage_artifacts(repo_root: Path | None = None) -> dict:
    """Check which pipeline stage artifact directories exist and have content."""
    if repo_root is None:
        repo_root = Path.cwd()
    stages = {
        "corpus_runs": repo_root / "02_CORPUS_RUNS",
        "specs": repo_root / "04_SPECS",
        "drafts": repo_root / "05_DRAFTS",
        "exports": repo_root / "06_EXPORTS",
    }
    result: dict = {}
    for stage_name, stage_dir in stages.items():
        if stage_dir.exists():
            count = sum(1 for _ in stage_dir.rglob("*") if _.is_file())
            result[stage_name] = {"exists": True, "file_count": count}
        else:
            result[stage_name] = {"exists": False, "file_count": 0}
    return result
