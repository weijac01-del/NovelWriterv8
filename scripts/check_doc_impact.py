from __future__ import annotations

import subprocess
import sys
from pathlib import Path

AUTHORITATIVE_CURRENT_STATE = "docs/CURRENT_STATE.md"
AUTHORITATIVE_ACTIVE_ISSUES = "docs/ACTIVE_ISSUES.md"
DOC_IMPACT_RECEIPT = "docs/status/DOC_IMPACT.yaml"

PROTECTED_PREFIXES = (
    ".github/",
    "docs/architecture/",
    "docs/editorial/",
    "docs/testing/",
    "frontend/",
    "libraries/",
    "pipeline/",
    "scripts/",
    "src/",
    "tests/",
    "workstreams/",
)

PROTECTED_FILES = {
    "AGENTS.md",
    "CONTRIBUTING.md",
    "README.md",
    "pyproject.toml",
}

PLACEHOLDER_TOKENS = {
    "",
    "n/a",
    "na",
    "none",
    "pending",
    "placeholder",
    "tbd",
    "todo",
    "update this file only for a justified no_doc_impact result.",
    "wip",
    "in progress",
    "coming soon",
    "not yet implemented",
    "under construction",
    "draft",
}


def _run_git(*args: str, check: bool = True) -> str:
    completed = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if check and completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or completed.stdout.strip() or "git command failed")
    return completed.stdout


def _changed_from_base() -> set[str]:
    changed = set()
    try:
        output = _run_git("diff", "--name-only", "origin/main...HEAD", check=True)
        changed.update(line.strip() for line in output.splitlines() if line.strip())
    except RuntimeError:
        # Local repos or shallow clones may not have origin/main available yet.
        pass
    return changed


def _changed_in_worktree() -> set[str]:
    changed: set[str] = set()
    output = _run_git("status", "--porcelain", check=True)
    for line in output.splitlines():
        if not line:
            continue
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        changed.add(path.strip())
    return changed


def _all_changed_files() -> list[str]:
    changed = _changed_from_base()
    changed.update(_changed_in_worktree())
    return sorted(changed)


def _is_protected(path: str) -> bool:
    if path in {
        AUTHORITATIVE_CURRENT_STATE,
        AUTHORITATIVE_ACTIVE_ISSUES,
        DOC_IMPACT_RECEIPT,
    }:
        return False
    if path in PROTECTED_FILES:
        return True
    return any(path.startswith(prefix) for prefix in PROTECTED_PREFIXES)


def _parse_scalar(raw_value: str):
    value = raw_value.strip()
    if value == "[]":
        return []
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [item.strip().strip('"').strip("'") for item in inner.split(",")]
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    return value


def _parse_receipt(path: Path) -> dict[str, object]:
    data: dict[str, object] = {}
    current_list_key: str | None = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if current_list_key is None:
                raise ValueError("List item found before a list key.")
            existing = data.setdefault(current_list_key, [])
            if not isinstance(existing, list):
                raise ValueError(f"Key '{current_list_key}' is not a list.")
            existing.append(stripped[2:].strip().strip('"').strip("'"))
            continue
        if ":" not in line:
            raise ValueError(f"Cannot parse line: {raw_line}")
        key, value = line.split(":", 1)
        key = key.strip()
        parsed = _parse_scalar(value)
        if value.strip() == "" and parsed != []:
            # Block-style list: key has no inline value, list items follow
            parsed = []
            data[key] = parsed
        else:
            data[key] = parsed
        current_list_key = key if parsed == [] else None

    return data


def _is_real_text(value: object) -> bool:
    if not isinstance(value, str):
        return False
    normalized = value.strip().lower()
    return normalized not in PLACEHOLDER_TOKENS


def _validate_receipt(path: Path, protected_changes: list[str]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not path.exists():
        return False, [f"Missing receipt: {DOC_IMPACT_RECEIPT}"]

    try:
        data = _parse_receipt(path)
    except ValueError as exc:
        return False, [str(exc)]

    required_keys = {
        "result",
        "current_state_updated",
        "active_issues_updated",
        "current_state_sections",
        "active_issues_changes",
        "justification",
        "related_code_paths",
        "verification_summary",
    }
    missing = sorted(required_keys - set(data))
    if missing:
        errors.append(f"Receipt missing required keys: {', '.join(missing)}")

    if data.get("result") != "no_doc_impact":
        errors.append("Receipt result must be 'no_doc_impact' when status docs were not updated.")

    if data.get("current_state_updated") is not False:
        errors.append("Receipt must record current_state_updated: false for no_doc_impact.")

    if data.get("active_issues_updated") is not False:
        errors.append("Receipt must record active_issues_updated: false for no_doc_impact.")

    if not _is_real_text(data.get("justification")):
        errors.append("Receipt justification must contain a concrete non-placeholder explanation.")

    related = data.get("related_code_paths")
    if not isinstance(related, list) or not related:
        errors.append("Receipt related_code_paths must list the impacted paths.")
    else:
        related_set = {str(item) for item in related}
        missing_paths = [path for path in protected_changes if path not in related_set]
        if missing_paths:
            errors.append(
                "Receipt related_code_paths must include every protected changed path: "
                + ", ".join(missing_paths)
            )

    verification = data.get("verification_summary")
    if not isinstance(verification, list) or not verification:
        errors.append("Receipt verification_summary must list the checks that were run.")

    return not errors, errors


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    changed_files = _all_changed_files()
    if not changed_files:
        print("PASS: no changed files detected.")
        return 0

    protected_changes = [path for path in changed_files if _is_protected(path)]
    if not protected_changes:
        print("PASS: no protected paths changed.")
        return 0

    if AUTHORITATIVE_CURRENT_STATE in changed_files:
        print("PASS: current-state doc updated.")
        return 0

    if AUTHORITATIVE_ACTIVE_ISSUES in changed_files:
        print("PASS: active-issues doc updated.")
        return 0

    if DOC_IMPACT_RECEIPT in changed_files:
        valid, errors = _validate_receipt(repo_root / DOC_IMPACT_RECEIPT, protected_changes)
        if valid:
            print("PASS: doc impact receipt updated with a valid no_doc_impact justification.")
            return 0
        print("FAIL: invalid doc impact receipt.", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("FAIL: protected paths changed without doc impact resolution.", file=sys.stderr)
    print("Changed protected paths:", file=sys.stderr)
    for path in protected_changes:
        print(f"- {path}", file=sys.stderr)
    print(
        (
            "Resolve doc impact by updating docs/CURRENT_STATE.md, "
            "docs/ACTIVE_ISSUES.md, or docs/status/DOC_IMPACT.yaml."
        ),
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
