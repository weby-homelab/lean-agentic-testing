#!/usr/bin/env python3
"""Validate testing-profile.yaml/.json schema and reject weakened mandatory gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore[assignment]

REQUIRED_TOP_LEVEL = (
    "schema_version",
    "project_id",
    "languages",
    "test_runners",
    "source_roots",
    "test_roots",
    "commands",
    "mandatory_gates",
    "global_invalidation_triggers",
    "performance_budgets",
    "evidence_requirements",
)

SHELL_WRAPPERS = {
    "sh",
    "bash",
    "zsh",
    "dash",
    "ksh",
    "fish",
    "cmd",
    "cmd.exe",
    "powershell",
    "powershell.exe",
    "pwsh",
    "pwsh.exe",
}
SHELL_INLINE_FLAGS = {
    "-c",
    "-lc",
    "-ic",
    "/c",
    "/k",
    "-command",
    "-enc",
    "-encodedcommand",
}
FORBIDDEN_COMMAND_TOKENS = (";", "&&", "||", "$(", "`", "|", "|| true", "|| :")
COMMAND_GROUPS = (
    "static_checks",
    "focused_checks",
    "doc_checks",
    "integration_checks",
    "full_regression",
    "release_gates",
    "scheduled_checks",
)
STRING_LIST_FIELDS = (
    "languages",
    "source_roots",
    "test_roots",
    "global_invalidation_triggers",
    "evidence_requirements",
)
NON_EMPTY_LIST_FIELDS = ("languages", "global_invalidation_triggers")


def _load_structured_profile(profile_path: Path) -> tuple[Any, str | None]:
    raw = profile_path.read_text(encoding="utf-8")
    if profile_path.suffix.lower() == ".json":
        try:
            return json.loads(raw), None
        except json.JSONDecodeError as exc:
            return None, f"JSON parse error: {exc}"
    if yaml is None:
        return (
            None,
            "PyYAML is required for YAML profiles. Install with 'pip install pyyaml' or use a .json profile.",
        )
    try:
        return yaml.safe_load(raw), None
    except yaml.YAMLError as exc:
        return None, f"YAML parse error: {exc}"


def _check_argv(label: str, argv: Any, errors: list[str]) -> None:
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x for x in argv):
        errors.append(f"{label}: argv must be a non-empty list of strings")
        return

    exe_name = Path(argv[0].replace("\\", "/")).name.lower()
    if exe_name == "eval":
        errors.append(f"{label}: forbidden 'eval' executable invocation")
        return

    if exe_name in SHELL_WRAPPERS:
        for flag in argv[1:]:
            if flag.lower() in SHELL_INLINE_FLAGS:
                errors.append(f"{label}: forbidden shell wrapper invocation '{argv[0]} {flag}'")
                return

    for token in argv:
        for bad in FORBIDDEN_COMMAND_TOKENS:
            if bad in token:
                errors.append(f"{label}: forbidden unsafe/suppressive token {bad!r} in command")
                return


def _check_string_list(data: dict[str, Any], field: str, errors: list[str]) -> None:
    if field not in data:
        return
    val = data[field]
    if not isinstance(val, list) or not all(isinstance(x, str) and x.strip() for x in val):
        errors.append(f"{field} must be a list of non-empty strings")
    elif field in NON_EMPTY_LIST_FIELDS and not val:
        errors.append(f"{field} must be non-empty")


def validate_policy(profile_path: Path, *, min_coverage_floor: float = 0.0) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not profile_path.is_file():
        return {
            "valid": False,
            "path": str(profile_path),
            "errors": [f"Profile not found: {profile_path}"],
            "warnings": [],
        }

    try:
        data, load_err = _load_structured_profile(profile_path)
    except OSError as exc:
        return {
            "valid": False,
            "path": str(profile_path),
            "errors": [f"Profile read error: {exc}"],
            "warnings": [],
        }

    if load_err is not None:
        return {"valid": False, "path": str(profile_path), "errors": [load_err], "warnings": []}

    if not isinstance(data, dict):
        return {
            "valid": False,
            "path": str(profile_path),
            "errors": ["Profile root must be a mapping"],
            "warnings": [],
        }

    for key in REQUIRED_TOP_LEVEL:
        if key not in data:
            errors.append(f"Missing required field: {key}")

    schema_ver = data.get("schema_version")
    if isinstance(schema_ver, bool) or schema_ver != 1:
        errors.append(f"Unsupported schema_version: {schema_ver!r} (expected integer 1)")

    for field in STRING_LIST_FIELDS:
        _check_string_list(data, field, errors)

    gates = data.get("mandatory_gates")
    if isinstance(gates, dict):
        if gates.get("continue_on_error") is True:
            errors.append("mandatory_gates.continue_on_error must not be true")
        if gates.get("require_ci") is False:
            errors.append(
                "mandatory_gates.require_ci must not be false (local runs cannot replace CI)"
            )
        floor = gates.get("coverage_floor")
        if floor is not None:
            if (
                isinstance(floor, bool)
                or not isinstance(floor, (int, float))
                or not (0 <= float(floor) <= 100)
            ):
                errors.append(
                    f"mandatory_gates.coverage_floor must be a number 0..100, got {floor!r}"
                )
            elif float(floor) < min_coverage_floor:
                errors.append(
                    f"mandatory_gates.coverage_floor ({floor}) is below required minimum ({min_coverage_floor})"
                )
        req_checks = gates.get("required_checks")
        if not isinstance(req_checks, list) or not req_checks:
            errors.append("mandatory_gates.required_checks must be a non-empty list")
    elif "mandatory_gates" in data:
        errors.append("mandatory_gates must be a mapping")

    commands = data.get("commands")
    known_command_names: set[str] = set()
    if isinstance(commands, dict):
        if "focused_template" in commands and commands["focused_template"] is not None:
            _check_argv("commands.focused_template", commands["focused_template"], errors)
        for group in COMMAND_GROUPS:
            items = commands.get(group, [])
            if not isinstance(items, list):
                errors.append(f"commands.{group} must be a list")
                continue
            for idx, entry in enumerate(items):
                if not isinstance(entry, dict) or not entry.get("name"):
                    errors.append(f"commands.{group}[{idx}] must be a mapping with 'name'")
                    continue
                known_command_names.add(str(entry["name"]))
                _check_argv(f"commands.{group}[{idx}]({entry['name']})", entry.get("argv"), errors)
        if not commands.get("full_regression"):
            errors.append("commands.full_regression must be non-empty for conservative T6 fallback")
    elif "commands" in data:
        errors.append("commands must be a mapping")

    if isinstance(gates, dict) and isinstance(gates.get("required_checks"), list):
        for check_name in gates["required_checks"]:
            if check_name not in known_command_names:
                errors.append(
                    f"mandatory_gates.required_checks references undefined command '{check_name}'"
                )

    budgets = data.get("performance_budgets")
    if isinstance(budgets, dict):
        if budgets.get("mode") not in {"informational", "blocking"}:
            errors.append("performance_budgets.mode must be 'informational' or 'blocking'")
        elif budgets.get("mode") == "blocking":
            warnings.append(
                "Blocking performance budgets on wall-clock time may cause flaky CI failures"
            )

    return {
        "valid": len(errors) == 0,
        "path": str(profile_path),
        "project_id": data.get("project_id"),
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path, help="Path to testing-profile.yaml or .json")
    parser.add_argument("--min-coverage-floor", type=float, default=0.0)
    args = parser.parse_args(argv)
    result = validate_policy(args.profile, min_coverage_floor=args.min_coverage_floor)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
