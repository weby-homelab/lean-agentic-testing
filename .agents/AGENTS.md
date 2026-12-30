# Local Agent Instructions

This repository dogfoods **Universal Lean Agentic Testing & TDD v2.0**.

- Active profile: `.agents/testing-profile.yaml`
- Canonical skill: `SKILL.md` | Specification: `SPEC.md`
- Use focused `pytest` runs during iteration (`T1–T3`) and run `ruff check .`, `ruff format --check .`, `validate_test_policy.py`, `bash -n install.sh`, and `pytest -v` before PR/release.
- Never weaken assertions, remove `T6` fallbacks, or skip cross-platform CI checks.
