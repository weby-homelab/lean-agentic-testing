"""Comprehensive regression tests for Universal Lean Agentic Testing & TDD v2.0."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
EXAMPLES_DIR = REPO_ROOT / "examples"


def _run_script(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _base_profile(overrides: dict[str, object] | None = None) -> dict[str, object]:
    data: dict[str, object] = {
        "schema_version": 1,
        "project_id": "demo",
        "languages": ["python"],
        "test_runners": [{"name": "pytest", "command": ["pytest"]}],
        "source_roots": ["src"],
        "test_roots": ["tests"],
        "commands": {
            "static_checks": [{"name": "lint", "argv": ["ruff", "check", "src"]}],
            "focused_template": ["pytest", "{target}", "-q", "--override-ini=addopts="],
            "full_regression": [{"name": "full", "argv": ["pytest", "tests"]}],
        },
        "mandatory_gates": {
            "coverage_floor": 70,
            "require_ci": True,
            "continue_on_error": False,
            "required_checks": ["lint", "full"],
        },
        "global_invalidation_triggers": ["pyproject.toml"],
        "performance_budgets": {"mode": "informational", "static_s": 10},
        "evidence_requirements": ["exit_code"],
    }
    if overrides:
        data.update(overrides)
    return data


def test_detect_stack_python_variants_rust_js_go_and_unknown(tmp_path: Path) -> None:
    # Python with pyproject.toml
    py_repo = tmp_path / "py"
    py_repo.mkdir()
    (py_repo / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\naddopts = "-q"\n', encoding="utf-8"
    )
    (py_repo / "tests").mkdir()
    data = json.loads(_run_script("detect_test_stack.py", str(py_repo)).stdout)
    assert data["status"] == "ok"
    assert "python" in data["languages"]
    assert data["test_runners"][0]["name"] == "pytest"

    # Python with pytest.ini + requirements.txt (no pyproject.toml)
    py_ini = tmp_path / "py_ini"
    py_ini.mkdir()
    (py_ini / "requirements.txt").write_text("pytest\n", encoding="utf-8")
    (py_ini / "pytest.ini").write_text("[pytest]\naddopts = -q\n", encoding="utf-8")
    data_ini = json.loads(_run_script("detect_test_stack.py", str(py_ini)).stdout)
    assert data_ini["status"] == "ok"
    assert data_ini["test_runners"][0]["name"] == "pytest"
    assert data_ini["test_runners"][0]["config_file"] == "pytest.ini"

    # Rust workspace
    rs_repo = tmp_path / "rs"
    rs_repo.mkdir()
    (rs_repo / "Cargo.toml").write_text('[workspace]\nmembers = ["crates/a"]\n', encoding="utf-8")
    (rs_repo / "Cargo.lock").write_text("", encoding="utf-8")
    data_rs = json.loads(_run_script("detect_test_stack.py", str(rs_repo)).stdout)
    assert data_rs["languages"] == ["rust"]
    assert data_rs["test_runners"][0]["command"] == ["cargo", "test", "--workspace"]
    assert "Cargo.lock" in data_rs["metadata_files"]

    # JS/TS with vitest + pnpm-lock.yaml + null dependencies
    js_repo = tmp_path / "js"
    js_repo.mkdir()
    (js_repo / "pnpm-lock.yaml").write_text("", encoding="utf-8")
    (js_repo / "package.json").write_text(
        json.dumps(
            {
                "dependencies": None,
                "devDependencies": {"typescript": "^5.0.0", "vitest": "^2.0.0"},
                "scripts": None,
            }
        ),
        encoding="utf-8",
    )
    data_js = json.loads(_run_script("detect_test_stack.py", str(js_repo)).stdout)
    assert data_js["languages"] == ["typescript"]
    assert data_js["test_runners"][0]["name"] == "vitest"
    assert "pnpm-lock.yaml" in data_js["metadata_files"]

    # Go service
    go_repo = tmp_path / "go"
    go_repo.mkdir()
    (go_repo / "go.mod").write_text("module example.com/svc\n", encoding="utf-8")
    (go_repo / "go.sum").write_text("", encoding="utf-8")
    data_go = json.loads(_run_script("detect_test_stack.py", str(go_repo)).stdout)
    assert data_go["languages"] == ["go"]
    assert data_go["test_runners"][0]["name"] == "go_test"
    assert "go.sum" in data_go["metadata_files"]

    # Unknown stack
    unknown_repo = tmp_path / "empty"
    unknown_repo.mkdir()
    data_u = json.loads(_run_script("detect_test_stack.py", str(unknown_repo)).stdout)
    assert data_u["status"] == "unknown_stack"
    assert data_u["unknown_components"]

    # Nonexistent path
    res_missing = _run_script("detect_test_stack.py", str(tmp_path / "nope"))
    assert res_missing.returncode == 2


def test_validate_policy_allows_eval_substrings_and_json_profile(tmp_path: Path) -> None:
    prof = _base_profile()
    prof["commands"] = {
        "static_checks": [{"name": "lint", "argv": ["ruff", "check", "tests/retrieval"]}],
        "focused_checks": [{"name": "eval_tests", "argv": ["pytest", "tests/test_eval.py"]}],
        "focused_template": ["pytest", "{target}", "-q", "--override-ini=addopts="],
        "full_regression": [{"name": "full", "argv": ["pytest", "tests"]}],
    }
    json_path = tmp_path / "profile.json"
    json_path.write_text(json.dumps(prof), encoding="utf-8")

    ok = _run_script("validate_test_policy.py", str(json_path), "--min-coverage-floor", "70")
    assert ok.returncode == 0, ok.stdout
    assert json.loads(ok.stdout)["valid"] is True


def test_validate_policy_rejects_weakened_gates_bool_traps_and_shells(tmp_path: Path) -> None:
    # Boolean-as-int traps
    bool_prof = _base_profile({"schema_version": True})
    bool_prof["mandatory_gates"] = {
        "coverage_floor": True,
        "require_ci": True,
        "continue_on_error": False,
        "required_checks": ["lint", "full"],
    }
    p_bool = tmp_path / "bool.json"
    p_bool.write_text(json.dumps(bool_prof), encoding="utf-8")
    r_bool = _run_script("validate_test_policy.py", str(p_bool))
    assert r_bool.returncode == 1
    errs_bool = json.loads(r_bool.stdout)["errors"]
    assert any("schema_version" in e for e in errs_bool)
    assert any("coverage_floor" in e for e in errs_bool)

    # Weakened gates
    weak_prof = _base_profile()
    weak_prof["mandatory_gates"] = {
        "coverage_floor": 50,
        "require_ci": False,
        "continue_on_error": True,
        "required_checks": ["lint", "full"],
    }
    p_weak = tmp_path / "weak.json"
    p_weak.write_text(json.dumps(weak_prof), encoding="utf-8")
    r_weak = _run_script("validate_test_policy.py", str(p_weak), "--min-coverage-floor", "70")
    assert r_weak.returncode == 1
    errs_weak = json.loads(r_weak.stdout)["errors"]
    assert any("coverage_floor" in e for e in errs_weak)
    assert any("require_ci" in e for e in errs_weak)
    assert any("continue_on_error" in e for e in errs_weak)

    # Shell wrappers, eval executable, and metacharacters (incl. focused_template)
    for bad_argv in (
        ["eval", "pytest"],
        ["bash", "-lc", "pytest"],
        ["zsh", "-c", "pytest"],
        ["cmd", "/c", "pytest"],
        ["pwsh", "-Command", "pytest"],
        ["ruff", "check", "src;rm -rf /"],
        ["pytest", "tests", "&&", "echo"],
        ["pytest", "$(id)"],
        ["pytest", "tests", "|", "cat"],
    ):
        prof = _base_profile()
        prof["commands"] = {
            "static_checks": [{"name": "lint", "argv": bad_argv}],
            "full_regression": [{"name": "full", "argv": ["pytest", "tests"]}],
        }
        p_bad = tmp_path / "shell.json"
        p_bad.write_text(json.dumps(prof), encoding="utf-8")
        res = _run_script("validate_test_policy.py", str(p_bad))
        assert res.returncode == 1, f"expected rejection for {bad_argv}"
        assert json.loads(res.stdout)["valid"] is False

    # Bad focused_template
    ft_prof = _base_profile()
    ft_prof["commands"] = {
        "static_checks": [{"name": "lint", "argv": ["ruff", "check", "src"]}],
        "focused_template": ["sh", "-c", "pytest {target}"],
        "full_regression": [{"name": "full", "argv": ["pytest", "tests"]}],
    }
    p_ft = tmp_path / "ft.json"
    p_ft.write_text(json.dumps(ft_prof), encoding="utf-8")
    assert _run_script("validate_test_policy.py", str(p_ft)).returncode == 1


def test_repo_profile_and_all_examples_are_valid() -> None:
    targets = [
        REPO_ROOT / ".agents" / "testing-profile.yaml",
        *sorted(EXAMPLES_DIR.glob("*.yaml")),
    ]
    assert len(targets) >= 4
    for prof in targets:
        res = _run_script("validate_test_policy.py", str(prof))
        assert res.returncode == 0, f"{prof.name} invalid: {res.stdout}"
        assert json.loads(res.stdout)["valid"] is True


def test_select_tests_docs_ast_globs_source_roots_and_no_forced_no_cov(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / "lib" / "pkg").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "docs").mkdir()
    (repo / ".agents").mkdir()
    (repo / "lib" / "pkg" / "calc.py").write_text("def add(a, b): return a + b\n", encoding="utf-8")
    (repo / "lib" / "pkg" / "orphan.py").write_text("def mystery(): return 1\n", encoding="utf-8")
    (repo / "tests" / "test_calc.py").write_text(
        "from pkg.calc import add\ndef test_add(): assert add(1, 2) == 3\n",
        encoding="utf-8",
    )
    (repo / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (repo / "docs" / "build_helper.py").write_text("X = 1\n", encoding="utf-8")
    (repo / ".agents" / "testing-profile.json").write_text(
        json.dumps(
            _base_profile(
                {
                    "source_roots": ["lib"],
                    "doc_roots": ["docs", "README.md"],
                    "dependency_mappings": [
                        {
                            "pattern": "lib/**/*.py",
                            "tests": ["tests/test_calc.py"],
                            "tier": "T2",
                            "reason": "recursive lib rule",
                        }
                    ],
                }
            )
        ),
        encoding="utf-8",
    )

    # Docs only -> T0 / L0
    docs = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--changed", "docs/guide.md").stdout
    )
    assert docs["tier"] == "T0" and docs["level"] == "L0"

    # Code file inside docs/ is NOT docs-only -> unmapped -> T6
    docs_py = json.loads(
        _run_script(
            "select_tests.py", "--repo", str(repo), "--changed", "docs/build_helper.py"
        ).stdout
    )
    assert docs_py["tier"] == "T6" and docs_py["fallback_triggered"] is True

    # Recursive glob matches zero-subdir file (lib/top.py) and nested file (lib/pkg/calc.py)
    (repo / "lib" / "top.py").write_text("TOP = 1\n", encoding="utf-8")
    top = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--changed", "./lib/top.py").stdout
    )
    assert top["tier"] == "T2" and top["fallback_triggered"] is False
    argv = top["commands"][0]["argv"]
    assert "--override-ini=addopts=" in argv
    assert "--no-cov" not in argv

    # Strip custom source root 'lib' and match AST import
    (repo / ".agents" / "testing-profile.json").write_text(
        json.dumps(_base_profile({"source_roots": ["lib"], "doc_roots": ["docs", "README.md"]})),
        encoding="utf-8",
    )
    calc = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--changed", "lib/pkg/calc.py").stdout
    )
    assert calc["tier"] == "T2"
    assert calc["selected_tests"] == ["tests/test_calc.py"]

    # Unmapped code -> conservative T6 fallback
    empty = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--changed", "lib/pkg/orphan.py").stdout
    )
    assert empty["tier"] == "T6" and empty["fallback_triggered"] is True


def test_select_tests_rust_package_name_js_go_and_staged_git_diff(tmp_path: Path) -> None:
    repo = tmp_path / "poly"
    (repo / "crates" / "ledger-dir" / "src").mkdir(parents=True)
    (repo / "crates" / "ledger-dir" / "Cargo.toml").write_text(
        '[package]\nname = "custom-ledger-pkg"\nversion = "0.1.0"\n',
        encoding="utf-8",
    )
    (repo / "crates" / "ledger-dir" / "src" / "lib.rs").write_text(
        "pub fn x() {}\n", encoding="utf-8"
    )

    (repo / "web" / "__tests__").mkdir(parents=True)
    (repo / "web" / "math.ts").write_text("export const x = 1;\n", encoding="utf-8")
    (repo / "web" / "__tests__" / "math.test.ts").write_text(
        "test('x', () => {});\n", encoding="utf-8"
    )
    (repo / "package.json").write_text(
        json.dumps({"devDependencies": {"vitest": "^2.0.0"}}),
        encoding="utf-8",
    )

    (repo / "internal" / "auth").mkdir(parents=True)
    (repo / "internal" / "auth" / "auth.go").write_text("package auth\n", encoding="utf-8")
    (repo / "internal" / "auth" / "auth_test.go").write_text("package auth\n", encoding="utf-8")

    (repo / ".agents").mkdir()
    (repo / ".agents" / "testing-profile.json").write_text(
        json.dumps(_base_profile({"source_roots": ["crates", "web", "internal"]})),
        encoding="utf-8",
    )

    rs = json.loads(
        _run_script(
            "select_tests.py", "--repo", str(repo), "--changed", "crates/ledger-dir/src/lib.rs"
        ).stdout
    )
    assert rs["commands"] == [
        {
            "name": "cargo_test_custom-ledger-pkg",
            "argv": ["cargo", "test", "-p", "custom-ledger-pkg"],
        }
    ]

    js = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--changed", "web/math.ts").stdout
    )
    assert js["commands"] == [
        {"name": "js_selected", "argv": ["npx", "vitest", "run", "web/__tests__/math.test.ts"]}
    ]

    go = json.loads(
        _run_script(
            "select_tests.py", "--repo", str(repo), "--changed", "internal/auth/auth.go"
        ).stdout
    )
    assert go["commands"] == [
        {"name": "go_test_selected", "argv": ["go", "test", "./internal/auth"]}
    ]

    # Verify --git-diff detects staged (--cached) changes
    subprocess.run(["git", "-C", str(repo), "init", "-b", "main"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.name", "Test"], check=True, capture_output=True
    )
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.email", "test@example.com"],
        check=True,
        capture_output=True,
    )
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "init"], check=True, capture_output=True
    )
    (repo / "internal" / "auth" / "auth.go").write_text(
        "package auth // staged\n", encoding="utf-8"
    )
    subprocess.run(
        ["git", "-C", str(repo), "add", "internal/auth/auth.go"], check=True, capture_output=True
    )
    staged_plan = json.loads(
        _run_script("select_tests.py", "--repo", str(repo), "--git-diff").stdout
    )
    assert staged_plan["commands"] == [
        {"name": "go_test_selected", "argv": ["go", "test", "./internal/auth"]}
    ]


def test_profile_and_compare_parity_and_nodeid_spaces(tmp_path: Path) -> None:
    b_path = tmp_path / "before.json"
    a_path = tmp_path / "after.json"
    b = _run_script(
        "profile_tests.py",
        "--name",
        "b",
        "--runs",
        "2",
        "--out",
        str(b_path),
        "--",
        sys.executable,
        "-c",
        "import time; time.sleep(0.05)",
    )
    a = _run_script(
        "profile_tests.py",
        "--name",
        "a",
        "--runs",
        "2",
        "--out",
        str(a_path),
        "--",
        sys.executable,
        "-c",
        "import time; time.sleep(0.02)",
    )
    assert b.returncode == 0 and a.returncode == 0
    c = json.loads(
        _run_script(
            "compare_test_runs.py",
            "--before",
            str(b_path),
            "--after",
            str(a_path),
            "--category",
            "same_suite_speedup",
        ).stdout
    )
    assert c["status"] == "ok"
    assert c["parity_ok"] is True
    assert c["comparable"] is True
    assert c["sufficient_samples"] is False
    assert c["reduction_pct"] > 0

    # Non-zero exit code MUST block fake speedup
    fail_after = tmp_path / "fail_after.json"
    f = _run_script(
        "profile_tests.py",
        "--name",
        "fail",
        "--runs",
        "1",
        "--out",
        str(fail_after),
        "--",
        sys.executable,
        "-c",
        "raise SystemExit(1)",
    )
    assert f.returncode == 1
    pm = json.loads(
        _run_script(
            "compare_test_runs.py",
            "--before",
            str(b_path),
            "--after",
            str(fail_after),
        ).stdout
    )
    assert pm["status"] == "parity_mismatch"
    assert pm["parity_ok"] is False
    assert pm["reduction_pct"] is None
    assert pm["speedup"] is None

    # Invalid min_samples < 1 rejected
    assert (
        _run_script(
            "compare_test_runs.py",
            "--before",
            str(b_path),
            "--after",
            str(a_path),
            "--min-samples",
            "0",
        ).returncode
        == 2
    )

    # Import helpers to verify GNU time probe and parametrized nodeids with spaces
    sys.path.insert(0, str(SCRIPTS_DIR))
    try:
        import profile_tests

        assert profile_tests._is_gnu_time(sys.executable) is False
        parsed = profile_tests._parse_pytest_durations(
            "0.12s call     tests/test_x.py::test_case[hello world param]\n"
        )
        assert parsed is not None
        assert parsed["top_entries"][0]["nodeid"] == "tests/test_x.py::test_case[hello world param]"
    finally:
        sys.path.remove(str(SCRIPTS_DIR))


@pytest.mark.skipif(os.name == "nt", reason="install.sh is a POSIX Bash script")
def test_install_sh_dry_run_copy_and_uninstall(tmp_path: Path) -> None:
    env = {**os.environ, "HOME": str(tmp_path)}
    installer = str(REPO_ROOT / "install.sh")

    dry = subprocess.run(
        ["bash", installer, "--target", "claude", "--mode", "copy", "--dry-run"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert dry.returncode == 0
    dest = tmp_path / ".claude" / "skills" / "lean-agentic-testing"
    assert not dest.exists()

    inst = subprocess.run(
        ["bash", installer, "--target", "claude", "--mode", "copy"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert inst.returncode == 0, inst.stderr
    assert (dest / "SKILL.md").is_file()
    assert (dest / "SPEC.md").is_file()
    assert (dest / "scripts" / "select_tests.py").is_file()

    rem = subprocess.run(
        ["bash", installer, "--target", "claude", "--uninstall"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert rem.returncode == 0, rem.stderr
    assert not dest.exists()


def test_detect_and_select_bash_powershell_unittest_and_pep420(tmp_path: Path) -> None:
    # Bash + PowerShell + standalone unittest repo
    cli_repo = tmp_path / "cli"
    (cli_repo / "tests").mkdir(parents=True)
    (cli_repo / "cli.sh").write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    (cli_repo / "cli.ps1").write_text("Write-Output 'ok'\n", encoding="utf-8")
    (cli_repo / "tests" / "run_all.sh").write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    (cli_repo / "tests" / "test_bash.sh").write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    (cli_repo / "tests" / "test_cli.ps1").write_text("# ps test\n", encoding="utf-8")
    (cli_repo / "tests" / "test_parity.py").write_text("import unittest\n", encoding="utf-8")
    det = json.loads(_run_script("detect_test_stack.py", str(cli_repo)).stdout)
    assert det["status"] == "ok"
    assert set(det["languages"]) >= {"bash", "powershell", "python"}
    runner_names = {r["name"] for r in det["test_runners"]}
    assert {"bash_tests", "pwsh_tests", "unittest"} <= runner_names

    (cli_repo / ".agents").mkdir()
    (cli_repo / ".agents" / "testing-profile.json").write_text(
        json.dumps(
            _base_profile(
                {
                    "languages": ["bash", "powershell", "python"],
                    "test_runners": [
                        {"name": "bash_tests", "command": ["bash", "tests/run_all.sh"]},
                        {"name": "pwsh_tests", "command": ["pwsh", "-NoProfile", "-File"]},
                        {"name": "unittest", "command": ["python3", "-m", "unittest"]},
                    ],
                    "source_roots": ["."],
                    "test_roots": ["tests"],
                    "dependency_mappings": [
                        {
                            "pattern": "cli.sh",
                            "tests": ["tests/test_bash.sh"],
                            "tier": "T2",
                            "reason": "Bash CLI",
                        },
                        {
                            "pattern": "cli.ps1",
                            "tests": ["tests/test_cli.ps1", "tests/test_parity.py"],
                            "tier": "T2",
                            "reason": "PS CLI + parity",
                        },
                    ],
                }
            )
        ),
        encoding="utf-8",
    )
    sh_plan = json.loads(
        _run_script("select_tests.py", "--repo", str(cli_repo), "--changed", "cli.sh").stdout
    )
    assert sh_plan["commands"] == [
        {"name": "bash_test_test_bash", "argv": ["bash", "tests/test_bash.sh"]}
    ]

    ps_plan = json.loads(
        _run_script("select_tests.py", "--repo", str(cli_repo), "--changed", "cli.ps1").stdout
    )
    cmd_map = {c["name"]: c["argv"] for c in ps_plan["commands"]}
    assert cmd_map["pwsh_test_test_cli"] == ["pwsh", "-NoProfile", "-File", "tests/test_cli.ps1"]
    assert cmd_map["unittest_selected"] == ["python3", "-m", "unittest", "tests/test_parity.py"]
    assert "--override-ini=addopts=" not in cmd_map["unittest_selected"]

    # PEP 420 namespace package (no app/__init__.py)
    ns_repo = tmp_path / "ns"
    (ns_repo / "app").mkdir(parents=True)
    (ns_repo / "tests").mkdir()
    (ns_repo / ".agents").mkdir()
    (ns_repo / "app" / "parser_service.py").write_text("def parse(x): return x\n", encoding="utf-8")
    (ns_repo / "tests" / "test_parser.py").write_text(
        "from app.parser_service import parse\ndef test_p(): assert parse(1) == 1\n",
        encoding="utf-8",
    )
    (ns_repo / ".agents" / "testing-profile.json").write_text(
        json.dumps(_base_profile({"source_roots": ["app"], "test_roots": ["tests"]})),
        encoding="utf-8",
    )
    ns_det = json.loads(_run_script("detect_test_stack.py", str(ns_repo)).stdout)
    assert "app" in ns_det["source_roots"]
    ns_plan = json.loads(
        _run_script(
            "select_tests.py", "--repo", str(ns_repo), "--changed", "app/parser_service.py"
        ).stdout
    )
    assert ns_plan["fallback_triggered"] is False
    assert ns_plan["selected_tests"] == ["tests/test_parser.py"]


@pytest.mark.skipif(os.name == "nt", reason="POSIX executable bits")
def test_cli_scripts_are_executable() -> None:
    scripts = sorted(SCRIPTS_DIR.glob("*.py"))
    assert len(scripts) == 5
    for s in scripts:
        assert os.access(s, os.X_OK), f"{s.name} must be executable (+x)"
