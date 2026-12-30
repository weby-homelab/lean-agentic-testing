---
name: lean-agentic-testing
version: 2.0.1
description: "Universal Lean Agentic Testing & TDD v2.0 — risk-based test selection (L0-L4, T0-T7), behavior-driven Red-Green-Refactor, contract integrity, fixture engineering, safe test migration, Test Impact Analysis, and reproducible Before/After profiling across Python, Rust, JS/TS, Go, and unknown stacks."
---

# Lean Agentic Testing & TDD v2.0

A compact, evidence-based testing protocol and CLI toolkit for AI coding agents (**Antigravity**, **OpenCode**, **Codex**, **Claude Code**).

- Canonical specification: [SPEC.md](SPEC.md)
- Ukrainian reference: [docs/uk/SKILL.uk.md](docs/uk/SKILL.uk.md)
- Measured case study: [docs/case-study-power-framework.md](docs/case-study-power-framework.md)
- Universal AI agent integration guide: [docs/agent-integration-guide.md](docs/agent-integration-guide.md)

## Activation Triggers

Activate for: feature implementation, bug fixing, refactoring, test creation, test migration/removal, CI optimization, coverage review, regression analysis, slow test investigation, flaky test investigation, and project onboarding.

## 11-Step Agentic TDD Algorithm

1. **Understand** — identify the requirement and its authoritative source (never invent contracts from code).
2. **Define Contract** — specify initial state, input, action, expected result, expected/forbidden side effects, and failure behavior ([templates/test-contract.md](templates/test-contract.md)).
3. **Assess Risk** — evaluate impact, likelihood, dependencies, reversibility, and invariant criticality.
4. **Check Existing Evidence** — search existing tests first; extend instead of duplicating.
5. **Select Level & Tier** — choose the cheapest trustworthy level (`L0–L4`) and execution tier (`T0–T7`).
6. **RED** — run the target test before implementing; verify it fails for the **expected behavioral reason** (import/resource/syntax/coverage errors are NOT Red).
7. **GREEN** — apply the minimal production change; re-run the targeted test.
8. **REFACTOR** — improve structure without changing observable behavior (separate from behavioral edits).
9. **Impact Verification** — expand checks along dependencies (`T1 → T2 → T3 → T4–T6`).
10. **Final Gate** — run mandatory project gates (`<repo>/.agents/testing-profile.yaml` or `.json` overrides general heuristics; local Green never replaces CI).
11. **Evidence** — report exact commands, working directory, exit codes, durations, counts, and remaining uncertainty.

> Mechanical refactoring: baseline Green → characterization tests → refactor → equivalence.
> Documentation-only changes: `T0` / `L0` checks (diff hygiene, links, doc-drift, strict build) without artificial unit tests.

## Levels (`L0–L4`) & Tiers (`T0–T7`)

- **L0 Static**: format, lint, typecheck, schema, architecture boundaries, static security.
- **L1 Pure Domain**: pure logic without DB/network/I/O, deterministic clock & seed, minimal mocks.
- **L2 Component / Contract / Integration**: real boundaries (HTTP, CLI, serialization, authz, DB, FS, processes, cross-language).
- **L3 System / E2E**: critical user journeys, packaging, upgrade/rollback, PR smoke + scheduled/pre-release.
- **L4 Suite QA**: mutation testing, negative controls, flaky detection, order independence (not after every micro-edit).

| Tier | Scope | Typical Trigger |
| --- | --- | --- |
| `T0` | No execution | Reading code, planning (docs still run `L0`) |
| `T1` | Exact test | New test, tiny rule fix |
| `T2` | Related test group | Function fix / boundary value |
| `T3` | Changed module | Single-module refactor |
| `T4` | Dependent modules | Shared helper / internal API change |
| `T5` | Relevant integration | Permissions, authz, HTTP/CLI contract |
| `T6` | Full project regression | Schema, lockfile, global fixture, unknown impact, **0 selected for code** |
| `T7` | System & release gate | Release candidate, packaging, upgrade/rollback |

## Executable CLI Tools (`scripts/`)

Requires **Python 3.11+**. `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py`, and `.json` profile usage require **zero external dependencies** (stdlib only). `.yaml`/`.yml` profiles require `PyYAML>=6.0`. All tools use `shell=False`, no `eval`, and never auto-delete tests.

```bash
# Point SKILL_DIR at your installed skill location (e.g., ~/.agents/skills/lean-agentic-testing)
SKILL_DIR="${SKILL_DIR:-$HOME/.agents/skills/lean-agentic-testing}"

# 1. Detect languages, lockfiles, and test runners
python3 "${SKILL_DIR}/scripts/detect_test_stack.py" <repo>

# 2. Validate testing profile & block weakened mandatory gates
python3 "${SKILL_DIR}/scripts/validate_test_policy.py" <repo>/.agents/testing-profile.yaml

# 3. Select minimal tests from changed paths (conservative T6 fallback)
python3 "${SKILL_DIR}/scripts/select_tests.py" --repo <repo> --changed path/to/file.py --dry-run

# 4. Profile repeated runs (wall, GNU time user/sys/RSS, pytest/cargo/JUnit totals)
python3 "${SKILL_DIR}/scripts/profile_tests.py" --name focused --runs 5 --cwd <repo> --out /tmp/run.json -- pytest tests/test_core.py -q

# 5. Compare Baseline vs After with strict pass/fail parity & category checks
python3 "${SKILL_DIR}/scripts/compare_test_runs.py" --before baseline.json --after after.json --category same_suite_speedup
```

## Failure Handling & Forbidden Practices

- **Unknown impact or 0 selected tests for code** → conservative fallback to `T6` (never treat empty selection as success).
- **Missing test environment / infrastructure failure** → report `BLOCKED` / `UNVERIFIED`, never simulate Green.
- **Forbidden**: computing `expected` via the production function under test, fitting `expected` to buggy `actual`, silently removing/weakening assertions, unjustified `skip`/`xfail`, lowering coverage floors, testing only mock calls instead of behavior, hiding flakiness behind blind retries.

## Progressive Disclosure

- [references/testing-decision-matrix.md](references/testing-decision-matrix.md) — `L0–L4`, `T0–T7`, risk axes, and Tests as Data.
- [references/agentic-tdd.md](references/agentic-tdd.md) — 11-step TDD, contracts, oracle integrity, characterization tests.
- [references/test-selection.md](references/test-selection.md) — TIA hierarchy, redundant-run prevention, conservative fallback.
- [references/fixture-engineering.md](references/fixture-engineering.md) — avoiding heavy setup graphs and DB world-building.
- [references/safe-migration.md](references/safe-migration.md) — 8 migration decisions and 8-step safe replacement protocol.
- [references/mutation-testing.md](references/mutation-testing.md) — L4 mutation analysis, mutant taxonomy, honesty rules.
- [references/project-onboarding.md](references/project-onboarding.md) — onboarding Python, Rust, JS/TS, Go, and unknown stacks.
- [templates/testing-profile.yaml](templates/testing-profile.yaml), [templates/test-contract.md](templates/test-contract.md), [templates/benchmark-report.md](templates/benchmark-report.md).
