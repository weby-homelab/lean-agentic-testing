# Contributing

Thank you for helping make AI-assisted software testing faster, stricter, and more honest!

## Dogfooding Workflow

This repository follows its own standard (`.agents/testing-profile.yaml`):

1. **Understand & define contract** before editing code.
2. **Keep changes scoped**: separate behavioral fixes, refactoring, and docs changes.
3. **Run focused checks (`T1–T3`)** during iteration, then expand to the full gate before opening a PR:
   ```bash
   ruff check .
   ruff format --check .
   pytest -v
   python3 scripts/validate_test_policy.py .agents/testing-profile.yaml
   python3 scripts/validate_test_policy.py examples/python-rust-monorepo.testing-profile.yaml
   python3 scripts/validate_test_policy.py examples/typescript-vitest.testing-profile.yaml
   python3 scripts/validate_test_policy.py examples/go-service.testing-profile.yaml
   bash -n install.sh
   ```
4. **Never weaken gates**: do not add blind `skip`/`xfail`, lower assertions, or bypass `T6` fallback on unknown impact.

## Adding Stack Heuristics

When adding support for a new language or test runner in `detect_test_stack.py` or `select_tests.py`:
- Keep pure-stdlib compatibility for `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py`, and JSON-profile usage.
- Always default to **conservative `T6` fallback** when a changed file cannot be mapped with high confidence.
- Add focused regression tests covering both positive detection and malformed/unknown edge cases.
- Use `shell=False` and structured argv lists everywhere.

## Bilingual Documentation

`README.md`, `SKILL.md`, `SPEC.md`, and `docs/case-study-power-framework.md` are the canonical English sources. Matching Ukrainian editions live in `README.uk.md` and `docs/uk/`. When changing normative rules or CLI flags, please update both languages (or note the pending translation in your PR).

## Commit Style

Prefer conventional commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`) and attach exact validation commands and exit codes in your PR description.
