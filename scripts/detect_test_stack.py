#!/usr/bin/env python3
"""Detect repository languages, test runners, configs, and unknown components."""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path
from typing import Any


def detect_stack(repo_path: Path) -> dict[str, Any]:
    """Inspect repository metadata files without modifying anything."""
    repo = repo_path.resolve()
    if not repo.is_dir():
        raise FileNotFoundError(f"Repository path is not a directory: {repo}")

    languages: list[str] = []
    runners: list[dict[str, Any]] = []
    metadata_files: list[str] = []
    workflows: list[str] = []
    unknown_components: list[str] = []
    source_roots: list[str] = []
    test_roots: list[str] = []

    pyproject = repo / "pyproject.toml"
    pytest_ini = repo / "pytest.ini"
    setup_cfg = repo / "setup.cfg"
    tox_ini = repo / "tox.ini"

    def _has_pytest_section(path: Path) -> bool:
        if not path.is_file():
            return False
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return False
        return "[pytest]" in text or "[tool:pytest]" in text

    if pyproject.is_file():
        languages.append("python")
        metadata_files.append("pyproject.toml")
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            unknown_components.append(f"unreadable pyproject.toml: {exc}")
            data = {}
        pytest_cfg = data.get("tool", {}).get("pytest", {}).get("ini_options")
        if (
            pytest_cfg is not None
            or pytest_ini.is_file()
            or _has_pytest_section(setup_cfg)
            or _has_pytest_section(tox_ini)
            or (repo / "tests").is_dir()
        ):
            cfg_file = (
                "pyproject.toml"
                if pytest_cfg is not None
                else ("pytest.ini" if pytest_ini.is_file() else None)
            )
            runners.append(
                {
                    "name": "pytest",
                    "command": ["pytest"],
                    "config_file": cfg_file,
                    "has_addopts": bool(pytest_cfg and pytest_cfg.get("addopts")),
                }
            )
        for candidate in (
            "uv.lock",
            "poetry.lock",
            "tach.toml",
            "pytest.ini",
            "setup.cfg",
            "tox.ini",
        ):
            if (repo / candidate).is_file():
                metadata_files.append(candidate)
    elif any(
        (repo / candidate).is_file()
        for candidate in ("setup.py", "setup.cfg", "requirements.txt", "pytest.ini", "tox.ini")
    ):
        languages.append("python")
        for candidate in ("setup.py", "setup.cfg", "requirements.txt", "pytest.ini", "tox.ini"):
            if (repo / candidate).is_file():
                metadata_files.append(candidate)
        if pytest_ini.is_file() or _has_pytest_section(setup_cfg) or _has_pytest_section(tox_ini):
            runners.append(
                {
                    "name": "pytest",
                    "command": ["pytest"],
                    "config_file": "pytest.ini" if pytest_ini.is_file() else "setup.cfg",
                }
            )
        else:
            runners.append(
                {"name": "unittest", "command": ["python3", "-m", "unittest"], "config_file": None}
            )

    cargo_toml = repo / "Cargo.toml"
    if cargo_toml.is_file():
        languages.append("rust")
        metadata_files.append("Cargo.toml")
        if (repo / "Cargo.lock").is_file():
            metadata_files.append("Cargo.lock")
        try:
            cargo_data = tomllib.loads(cargo_toml.read_text(encoding="utf-8"))
            is_workspace = "workspace" in cargo_data
        except (OSError, tomllib.TOMLDecodeError) as exc:
            unknown_components.append(f"unreadable Cargo.toml: {exc}")
            is_workspace = False
        runners.append(
            {
                "name": "cargo_test",
                "command": ["cargo", "test", "--workspace"] if is_workspace else ["cargo", "test"],
                "config_file": "Cargo.toml",
                "workspace": is_workspace,
            }
        )

    package_json = repo / "package.json"
    if package_json.is_file():
        metadata_files.append("package.json")
        for lock in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock"):
            if (repo / lock).is_file():
                metadata_files.append(lock)
        try:
            pkg_raw = json.loads(package_json.read_text(encoding="utf-8"))
            pkg = pkg_raw if isinstance(pkg_raw, dict) else {}
        except (OSError, json.JSONDecodeError) as exc:
            unknown_components.append(f"unreadable package.json: {exc}")
            pkg = {}
        deps_raw = pkg.get("dependencies")
        dev_raw = pkg.get("devDependencies")
        scripts_raw = pkg.get("scripts")
        deps = {
            **(deps_raw if isinstance(deps_raw, dict) else {}),
            **(dev_raw if isinstance(dev_raw, dict) else {}),
        }
        scripts = scripts_raw if isinstance(scripts_raw, dict) else {}
        languages.append(
            "typescript"
            if "typescript" in deps or (repo / "tsconfig.json").is_file()
            else "javascript"
        )
        matched_js_runner = False
        if "vitest" in deps:
            runners.append(
                {
                    "name": "vitest",
                    "command": ["npx", "vitest", "run"],
                    "config_file": "package.json",
                }
            )
            matched_js_runner = True
        if "jest" in deps:
            runners.append(
                {"name": "jest", "command": ["npx", "jest"], "config_file": "package.json"}
            )
            matched_js_runner = True
        if "@playwright/test" in deps:
            runners.append(
                {
                    "name": "playwright",
                    "command": ["npx", "playwright", "test"],
                    "config_file": "package.json",
                }
            )
            matched_js_runner = True
        if "mocha" in deps:
            runners.append(
                {"name": "mocha", "command": ["npx", "mocha"], "config_file": "package.json"}
            )
            matched_js_runner = True
        if not matched_js_runner:
            test_script = str(scripts.get("test", ""))
            if "bun test" in test_script:
                runners.append(
                    {"name": "bun_test", "command": ["bun", "test"], "config_file": "package.json"}
                )
            elif test_script:
                runners.append(
                    {"name": "npm_test", "command": ["npm", "test"], "config_file": "package.json"}
                )
            else:
                unknown_components.append("JS/TS package.json without recognized test runner")

    if (repo / "go.mod").is_file():
        languages.append("go")
        metadata_files.append("go.mod")
        if (repo / "go.sum").is_file():
            metadata_files.append("go.sum")
        runners.append(
            {"name": "go_test", "command": ["go", "test", "./..."], "config_file": "go.mod"}
        )

    # Standalone Python tests without pyproject.toml / requirements.txt
    if "python" not in languages and (repo / "tests").is_dir():
        has_py_tests = any((repo / "tests").glob("test_*.py")) or any(
            (repo / "tests").glob("*_test.py")
        )
        if has_py_tests:
            languages.append("python")
            runners.append(
                {
                    "name": "unittest",
                    "command": ["python3", "-m", "unittest"],
                    "config_file": None,
                }
            )

    # Bash shell scripts & tests
    if any(repo.glob("*.sh")) and (repo / "tests").is_dir() and any((repo / "tests").glob("*.sh")):
        languages.append("bash")
        run_all = repo / "tests" / "run_all.sh"
        runners.append(
            {
                "name": "bash_tests",
                "command": ["bash", "tests/run_all.sh"] if run_all.is_file() else ["bash"],
                "config_file": "tests/run_all.sh" if run_all.is_file() else None,
            }
        )

    # PowerShell scripts & tests
    if (
        any(repo.glob("*.ps1"))
        and (repo / "tests").is_dir()
        and any((repo / "tests").glob("*.ps1"))
    ):
        languages.append("powershell")
        ps_tests = sorted(p.relative_to(repo).as_posix() for p in (repo / "tests").glob("*.ps1"))
        runners.append(
            {
                "name": "pwsh_tests",
                "command": ["pwsh", "-NoProfile", "-File", ps_tests[0]],
                "config_file": ps_tests[0],
            }
        )

    for candidate in (
        "src",
        "app",
        "crates",
        "python",
        "plugins",
        "scripts",
        "lib",
        "internal",
        "pkg",
        "cmd",
    ):
        if (repo / candidate).is_dir():
            source_roots.append(candidate)
    for candidate in ("tests", "test", "__tests__", "spec"):
        if (repo / candidate).is_dir():
            test_roots.append(candidate)

    wf_dir = repo / ".github" / "workflows"
    if wf_dir.is_dir():
        workflows = sorted(p.relative_to(repo).as_posix() for p in wf_dir.glob("*.y*ml"))

    profile_yaml = repo / ".agents" / "testing-profile.yaml"
    profile_json = repo / ".agents" / "testing-profile.json"
    profile_path = (
        profile_yaml
        if profile_yaml.is_file()
        else (profile_json if profile_json.is_file() else None)
    )

    if not languages:
        unknown_components.append("No recognized language manifest found")
    if not runners:
        unknown_components.append("No recognized test runner detected")

    return {
        "schema_version": 1,
        "repo": str(repo),
        "languages": sorted(set(languages)),
        "test_runners": runners,
        "metadata_files": sorted(set(metadata_files)),
        "workflows": workflows,
        "source_roots": source_roots,
        "test_roots": test_roots,
        "has_testing_profile": profile_path is not None,
        "testing_profile_path": str(profile_path) if profile_path is not None else None,
        "unknown_components": unknown_components,
        "status": "ok" if runners else "unknown_stack",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Repository root directory")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args(argv)
    try:
        report = detect_stack(args.repo)
    except FileNotFoundError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 2
    payload = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
