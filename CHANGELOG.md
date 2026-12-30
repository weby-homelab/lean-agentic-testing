# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.1] - 2026-12-30

### Added
- Universal AI agent integration guides (`docs/agent-integration-guide.md` and `docs/uk/agent-integration-guide.uk.md`) with copy-paste rule blocks, agent-by-agent setup matrix (Antigravity, OpenCode, Codex, Claude Code, Cursor, GitHub Copilot, Windsurf, Cline/Roo Code, Aider), execution playbook, and JSON output interpretation tables.
- Universal AI agent instructions section in `README.md` and `README.uk.md`.
- Real-world example profile `examples/bash-powershell-cli.testing-profile.yaml` for cross-platform Bash + PowerShell + Python `unittest` repositories.
- Stack detection and conservative selection support for Bash (`tests/*.sh`), PowerShell (`tests/*.ps1`), and standalone `unittest`-only Python repositories.

### Fixed
- Marked all `scripts/*.py` executable (`0755`) so `EXE001` passes under strict standalone Ruff configs.
- Fixed `select_tests.py` AST matching for PEP 420 namespace and flat Python packages (e.g., `app/parser_service.py` imported as `from app.parser_service import ...`) by checking both full dotted paths and `source_roots`-stripped stems.
- Added `"app"` to `detect_test_stack.py` `source_roots` discovery.
- Fixed `select_tests.py` command generation to use configured `unittest` runner (without pytest-only `--override-ini=addopts=`) when `pytest` is absent.

## [2.0.0] - 2026-12-30

### Added
- Public open-source release of **Universal Lean Agentic Testing & TDD v2.0** under the MIT license.
- Bilingual documentation in English (`README.md`, `SKILL.md`, `SPEC.md`, `docs/case-study-power-framework.md`) and Ukrainian (`README.uk.md`, `docs/uk/SKILL.uk.md`, `docs/uk/SPEC.uk.md`, `docs/uk/case-study-power-framework.uk.md`).
- Five cross-platform CLI tools (`scripts/`):
  - `detect_test_stack.py` — Python, Rust, JS/TS (`vitest`, `jest`, `playwright`, `mocha`, `bun test`, `npm test`), Go, and unknown stack detection with lockfile discovery.
  - `validate_test_policy.py` — policy validation rejecting weakened gates, `continue_on_error: true`, `require_ci: false`, shell wrappers, chaining/metacharacters, and `bool`-as-`int` traps; supports `.json` profiles with zero external dependencies and `.yaml` with `PyYAML`.
  - `select_tests.py` — conservative Test Impact Analysis (`L0–L4` / `T0–T7`) with staged/unstaged/untracked Git diffs, `**/` globs, configurable `source_roots`, Rust `Cargo.toml` package-name resolution, Python/JS/TS/Go heuristics, and automatic fallback to `T6` when impact is unknown or zero tests match code changes.
  - `profile_tests.py` — multi-run wall/CPU/RSS/duration profiler with safe GNU `time` probing, Windows path/encoding support, and JUnit/pytest/cargo output parsing.
  - `compare_test_runs.py` — baseline-vs-after comparison with environment parity checks, strict pass/fail parity gating (`parity_mismatch` blocks fake speedups), and impact category separation.
- Portable installer `install.sh` supporting Antigravity, OpenCode, Codex, and Claude Code (`--target`, `--mode copy|symlink`, `--dry-run`, `--uninstall`).
- Templates (`templates/testing-profile.yaml`, `templates/test-contract.md`, `templates/benchmark-report.md`), 7 progressive-disclosure reference guides (`references/`), and 3 real-world profile examples (`examples/`).
- Dogfooding `.agents/testing-profile.yaml`, `.agents/AGENTS.md`, and cross-platform GitHub Actions CI (`ubuntu-latest`, `macos-latest`, `windows-latest`, Python 3.11–3.14, plus pure-stdlib smoke job).

### Fixed
- Eliminated `"eval"` substring false positives in `validate_test_policy.py` (paths like `tests/test_eval.py` and `tests/retrieval/` are now allowed; `eval` as executable, shell wrappers including `cmd /c` and `pwsh -Command`, and chaining/pipe metacharacters are rejected).
- Rejected Python `bool` values masquerading as `int` for `schema_version` (`True == 1`) and `coverage_floor`.
- Replaced unconditional `--no-cov` in `select_tests.py` and `templates/testing-profile.yaml` with `--override-ini=addopts=` so focused runs do not crash in repositories without `pytest-cov`.
- Fixed `_changed_from_git` in `select_tests.py` to include staged (`git diff --cached`), unstaged, and untracked changes.
- Fixed `**/` glob matching, `_module_stem_from_path` stripping configured `source_roots`, code-inside-`docs/` detection, and Rust workspace package name resolution.
- Fixed macOS/BSD `/usr/bin/time -f` crashes in `profile_tests.py` by explicitly probing GNU `time --version`, fixed Windows relative path separator checks, added UTF-8 replacement decoding, and fixed pytest duration parsing for parametrized nodeids containing spaces.
- Fixed `compare_test_runs.py` so failing runs (`exit_code != 0`) return `status: "parity_mismatch"` with `reduction_pct: null` and `speedup: null` instead of reporting fake speedups.
- Fixed `detect_test_stack.py` to recognize `pytest.ini`, `setup.cfg`, and `tox.ini` even without `pyproject.toml`, and to guard against `null` fields in `package.json`.
