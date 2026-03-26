"""CLI entry points for platform reliability and governance tooling.

Provides command-line interface for:
- setup-validate: Run pre-flight environment checks
- diagnose: Run runtime diagnostics
- validate-manifest: Validate artifact manifests
- check-governance: Run governance policy checks
- check-integrity: Verify artifact integrity
- audit-log: Query the audit trail
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def _get_repo_root() -> Path:
    """Attempt to find the repository root."""
    current = Path.cwd()
    for parent in [current, *current.parents]:
        if (parent / "pyproject.toml").exists() and (parent / "README.md").exists():
            return parent
    return current


def cmd_setup_validate(repo_root: Path | None = None, output_json: bool = False) -> int:
    """Run setup validation pre-flight checks.

    Returns 0 if all critical checks pass, 1 otherwise.
    """
    from .setup_validator import run_setup_validation

    if repo_root is None:
        repo_root = _get_repo_root()

    report = run_setup_validation(repo_root=repo_root)

    if output_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    return 0 if report.passed else 1


def cmd_diagnose(
    repo_root: Path | None = None,
    include_resources: bool = True,
    output_json: bool = False,
) -> int:
    """Run runtime diagnostics.

    Returns 0 if system is healthy, 1 otherwise.
    """
    from .runtime_diagnostics import run_diagnostics

    if repo_root is None:
        repo_root = _get_repo_root()

    report = run_diagnostics(repo_root=repo_root, include_resources=include_resources)

    if output_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    return 0 if report.healthy else 1


def cmd_validate_manifest(
    manifest_path: Path | None = None,
    output_json: bool = False,
) -> int:
    """Validate MASTER_MANIFEST.json or a specified manifest.

    Returns 0 if valid, 1 otherwise.
    """
    from .manifest_validator import validate_master_manifest

    if manifest_path is None:
        manifest_path = _get_repo_root() / "MASTER_MANIFEST.json"

    report = validate_master_manifest(manifest_path)

    if output_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    return 0 if report.valid else 1


def cmd_check_governance(
    artifacts_json: Path | None = None,
    spec_json: Path | None = None,
    output_json: bool = False,
) -> int:
    """Run governance policy checks.

    Returns 0 if compliant, 1 otherwise.
    """
    from .governance_enforcer import run_governance_check

    artifacts = None
    spec = None

    if artifacts_json and artifacts_json.exists():
        artifacts = json.loads(artifacts_json.read_text())
        if isinstance(artifacts, dict):
            artifacts = [artifacts]

    if spec_json and spec_json.exists():
        spec = json.loads(spec_json.read_text())

    report = run_governance_check(artifacts=artifacts, spec=spec)

    if output_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    return 0 if report.compliant else 1


def cmd_check_integrity(
    directory: Path | None = None,
    manifest_path: Path | None = None,
    output_json: bool = False,
) -> int:
    """Verify artifact integrity.

    If a manifest is provided, verifies files against stored checksums.
    Otherwise, scans directory for corruption.

    Returns 0 if all verified, 1 otherwise.
    """
    from .artifact_integrity import (
        IntegrityManifest,
        scan_and_verify_directory,
        verify_integrity_manifest,
    )

    if directory is None:
        directory = _get_repo_root()

    if manifest_path and manifest_path.exists():
        data = json.loads(manifest_path.read_text())
        manifest = IntegrityManifest.from_dict(data)
        report = verify_integrity_manifest(directory, manifest)
    else:
        report = scan_and_verify_directory(directory)

    if output_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.summary())

    return 0 if report.all_verified else 1


def cmd_audit_log(
    event_type: str | None = None,
    artifact_id: str | None = None,
    run_id: str | None = None,
    limit: int = 50,
    output_json: bool = False,
) -> int:
    """Query the audit trail.

    Returns 0 always (informational command).
    """
    from .audit_logger import AuditEventType, AuditLogger

    logger = AuditLogger()

    et = None
    if event_type:
        try:
            et = AuditEventType(event_type)
        except ValueError:
            print(f"Unknown event type: {event_type}")
            print(f"Valid types: {[e.value for e in AuditEventType]}")
            return 1

    events = logger.read_events(
        event_type=et,
        artifact_id=artifact_id,
        run_id=run_id,
        limit=limit,
    )

    if output_json:
        print(json.dumps([e.to_dict() for e in events], indent=2))
    else:
        print(f"Audit Log ({len(events)} events):")
        for event in events:
            ts = event.timestamp[:19] if event.timestamp else "?"
            ctx = f" [{event.artifact_id}]" if event.artifact_id else ""
            run = f" run={event.run_id}" if event.run_id else ""
            print(f"  {ts} {event.event_type.value}{ctx}{run} → {event.outcome}")

    return 0


def cmd_generate_integrity_manifest(
    directory: Path | None = None,
    output_path: Path | None = None,
    patterns: list[str] | None = None,
) -> int:
    """Generate an integrity manifest for a directory.

    Returns 0 on success, 1 on failure.
    """
    from .artifact_integrity import generate_integrity_manifest

    if directory is None:
        directory = _get_repo_root()

    manifest = generate_integrity_manifest(directory, patterns)

    data = json.dumps(manifest.to_dict(), indent=2)
    if output_path:
        output_path.write_text(data)
        print(f"Integrity manifest written to {output_path} ({len(manifest.entries)} entries)")
    else:
        print(data)

    return 0


# ---------------------------------------------------------------------------
# Main dispatcher
# ---------------------------------------------------------------------------


def main(args: list[str] | None = None) -> int:
    """Main CLI entry point for platform reliability tooling.

    Usage:
        python -m workstreams.platform_reliability_governance.cli <command> [options]

    Commands:
        setup-validate    Run pre-flight environment checks
        diagnose          Run runtime diagnostics
        validate-manifest Validate artifact manifests
        check-governance  Run governance policy checks
        check-integrity   Verify artifact integrity
        audit-log         Query the audit trail
        gen-integrity     Generate integrity manifest
    """
    if args is None:
        args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help"):
        print(main.__doc__)
        return 0

    command = args[0]
    output_json = "--json" in args

    if command == "setup-validate":
        return cmd_setup_validate(output_json=output_json)
    elif command == "diagnose":
        return cmd_diagnose(output_json=output_json)
    elif command == "validate-manifest":
        path = None
        for i, a in enumerate(args):
            if a == "--path" and i + 1 < len(args):
                path = Path(args[i + 1])
        return cmd_validate_manifest(manifest_path=path, output_json=output_json)
    elif command == "check-governance":
        return cmd_check_governance(output_json=output_json)
    elif command == "check-integrity":
        directory = None
        manifest = None
        for i, a in enumerate(args):
            if a == "--dir" and i + 1 < len(args):
                directory = Path(args[i + 1])
            elif a == "--manifest" and i + 1 < len(args):
                manifest = Path(args[i + 1])
        return cmd_check_integrity(
            directory=directory, manifest_path=manifest, output_json=output_json
        )
    elif command == "audit-log":
        event_type = None
        artifact_id = None
        run_id = None
        limit = 50
        for i, a in enumerate(args):
            if a == "--type" and i + 1 < len(args):
                event_type = args[i + 1]
            elif a == "--artifact" and i + 1 < len(args):
                artifact_id = args[i + 1]
            elif a == "--run" and i + 1 < len(args):
                run_id = args[i + 1]
            elif a == "--limit" and i + 1 < len(args):
                limit = int(args[i + 1])
        return cmd_audit_log(
            event_type=event_type,
            artifact_id=artifact_id,
            run_id=run_id,
            limit=limit,
            output_json=output_json,
        )
    elif command == "gen-integrity":
        directory = None
        output_path = None
        for i, a in enumerate(args):
            if a == "--dir" and i + 1 < len(args):
                directory = Path(args[i + 1])
            elif a == "--output" and i + 1 < len(args):
                output_path = Path(args[i + 1])
        return cmd_generate_integrity_manifest(
            directory=directory, output_path=output_path
        )
    else:
        print(f"Unknown command: {command}")
        print("Run with --help for usage information.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
