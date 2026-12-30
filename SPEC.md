# Universal Lean Agentic Testing & TDD Protocol v2.0

> **Canonical Mandate:**
> *"Before creating or running tests, identify the behavioral contract, existing evidence, affected dependencies and cheapest trustworthy verification level. Apply behavior-driven Red–Green–Refactor where applicable. Run focused checks during development, expand verification according to change impact, and preserve mandatory project gates. Never silently weaken, remove or bypass regression protection. Report actual evidence and remaining uncertainty."*

Ukrainian edition: [docs/uk/SPEC.uk.md](docs/uk/SPEC.uk.md). Executable skill: [SKILL.md](SKILL.md).

---

## 1. Purpose and Scope

A single, stack-agnostic decision system for testing across repositories, covering AI coding agents (**Antigravity**, **OpenCode**, **Codex**, **Claude Code**) as well as human local and CI workflows without creating competing standards.

Primary optimization objective: **minimize the cost of trustworthy feedback without degrading defect and regression detection.** Raw test counts, LOC, and line coverage alone are not success metrics (`VERIFIED PRACTICE`).

## 2. Evidence-Based Principles

1. Every test protects a defined behavior. (`VERIFIED PRACTICE`)
2. Every test execution has a stated reason. (`VERIFIED PRACTICE`)
3. Removing a test requires proof that protection is preserved. (`VERIFIED PRACTICE`)
4. Prefer the cheapest trustworthy verification level. (`VERIFIED PRACTICE`)
5. Risk criticality outweighs speed. (`VERIFIED PRACTICE`)
6. Expected outcomes are derived independently from the implementation. (`VERIFIED PRACTICE`)
7. An agent may never weaken a contract merely to reach Green. (`LOCAL POLICY`)
8. Automated Test Impact Analysis always falls back conservatively to `T6`. (`VERIFIED PRACTICE`)
9. Full regression remains the safety net behind selective execution. (`VERIFIED PRACTICE`)
10. Every speedup or quality claim requires reproducible measurements. (`VERIFIED PRACTICE`)
11. Behavioral edits, refactoring, and test optimization are kept in separate steps. (`VERIFIED PRACTICE`, *Tidy First?*)
12. Local Green never replaces mandatory CI checks. (`LOCAL POLICY`)
13. Production behavior is not altered solely to make testing easier. (`LOCAL POLICY`)
14. Enforce deterministic execution, least privilege, and safety checks (`shell=False`, no `eval`). (`LOCAL POLICY`)

## 3. Universal Testing Algorithm

1. Define the behavior to protect and its requirement source.
2. Assess risk (impact, likelihood, dependencies, reversibility, criticality).
3. Check existing evidence and tests.
4. Decide whether a new test is needed (extend existing parameterized suites over duplicating setup).
5. Select the minimum trustworthy level (`L0–L4`) and dependency set.
6. Run focused verification (`T1–T4`).
7. Expand regression according to impact and invariants (`T4–T6`).
8. Execute mandatory project/CI gates.
9. Record reproducible receipts and remaining uncertainty.

## 4. Test Levels (`L0–L4`)

| Level | Purpose | Properties |
| --- | --- | --- |
| **L0 Static** | format, lint, typing, schema, architecture boundaries, static security | AST/config only; no runtime |
| **L1 Pure Domain** | calculations, rules, validation, parsing, state transitions | no real DB, network, or FS I/O; deterministic clock & seed; minimal mocks |
| **L2 Component / Contract / Integration** | HTTP/CLI contracts, authn/authz, tenant isolation, DB constraints, transactions, IPC, cross-language parity | real boundary with synthetic ephemeral state |
| **L3 System / E2E** | critical user journeys, packaging, install, upgrade, rollback | short smoke on PR + scheduled/pre-release |
| **L4 Suite QA** | mutation testing, negative controls, flaky detection, order independence | never after every micro-edit |

## 5. Execution Tiers (`T0–T7`)

- `T0` — no test execution (reading, planning; docs still run `L0` checks).
- `T1` — exact single test (new or narrowly edited test).
- `T2` — related test group (single function fix, boundary values).
- `T3` — changed module (single-module refactor).
- `T4` — dependent modules (shared helper or internal API change).
- `T5` — relevant integration (permissions, authz, contracts, persistence).
- `T6` — full project regression (lockfile, schema, global fixture, unknown impact, **0 selected tests for code**).
- `T7` — system & release gate (release candidate, packaging, upgrade/rollback).

## 6. Risk-Based Test Selection

Default to one representative happy path per operation; justify additional checks by independent risks (mechanical per-endpoint test quotas are `REJECTED`). For critical failure paths, explicitly assert the absence of forbidden side effects.

## 7. Agentic TDD

11-step cycle: `Understand → Define contract → Risk assessment → Existing evidence → Select test level → RED → GREEN → REFACTOR → Impact verification → Final gate → Evidence`.

- Import errors, missing dependencies, resource failures, and coverage threshold errors are **NOT** behavioral Red.
- For mechanical refactoring: baseline Green → characterization tests → refactor → equivalence.
- For documentation-only changes: `T0` / `L0` validation without artificial unit tests.

## 8. Independent Test Contracts

Each contract captures: `initial state`, `input`, `action`, `expected result`, `expected side effects`, `forbidden side effects`, and `failure behavior`. Template: [templates/test-contract.md](templates/test-contract.md).

## 9. Tests as Data

Following Matteo Vaccari (*Tests as Data*, November 11, 2026, `martinfowler.com`) and Thoughtworks Technology Radar Vol. 35 (November 2026, **Assess** ring for *Tests as Data over Tests as Code*, `VERIFIED PRACTICE`): when AI agents author both implementation and procedural tests, express human-approved contracts as declarative data (YAML/JSON/CSV/golden vectors) separated from the runner so agents cannot silently weaken expectations during refactoring.

## 10. Test Oracle Integrity

Forbidden practices (`LOCAL POLICY`, aligned with 2025–2026 LLM test oracle research):
- computing `expected` via the production function under test;
- fitting `expected` to buggy `actual` outputs;
- silently deleting failing tests or weakening assertions;
- unjustified `skip` / `xfail` markers;
- blindly accepting changed snapshot/golden outputs;
- lowering coverage floors;
- mocking the very rule/decision under test;
- asserting only mock call counts instead of observable state/output;
- hiding flakiness behind blanket retries;
- replacing actual command receipts with prose assurances.

## 11. Fixture Engineering

Eliminate DB world-building: minimal valid objects, explicit dependencies, deterministic factories (SHA-256 over randomized `hash()`), isolated mutable state, controlled clocks, no accidental network or arbitrary `sleep()`, and isolated external caches (e.g., `HF_HUB_CACHE`). Avoid transactional rollback when testing real `COMMIT`, deferred constraints, WAL recovery, or cross-process visibility. Apply the same discipline to temp workspaces, filesystems, daemons, processes, indexes, and ML models.

## 12. Functional Core, Imperative Shell

Per Gary Bernhardt (*Boundaries*, 2012, `VERIFIED PRACTICE`): separate pure domain decisions from I/O shells so the majority of checks run in fast, mock-free `L1`, leaving `L2` for real boundaries.

## 13. Contract Testing

Per Ian Robinson / Martin Fowler (*Consumer-Driven Contracts*, 2006, `VERIFIED PRACTICE`): validate service and cross-language boundaries (e.g., JSON Schema Draft 2020-12 between Rust `serde`/`schemars` and Python `Pydantic v2`) without heavy E2E environments.

## 14. Property-Based Testing

Use `Hypothesis` (Python) and `proptest` (Rust) for invariants, serialization, canonical JSON, parsing, and time boundaries (`VERIFIED PRACTICE`).

## 15. Mutation Testing

Placed in **Trial** on Thoughtworks Technology Radar Vol. 35 (November 2026, `VERIFIED PRACTICE`) to counter weak AI-generated "perpetually green" suites with high line coverage and feeble assertions. Always run in an **isolated temporary copy**, classify every mutant (`killed`, `survived`, `equivalent`, `invalid`, `timeout`, `uncovered`, `inconclusive`), and never present a small targeted sample as a universal guarantee.

## 16. Flaky Test Management

Per Google Testing Blog (*Flaky Tests at Google*, John Micco; *Where do our flaky tests come from?*, Jeff Listfield; *Hermetic Servers*, Narla & Salas — `VERIFIED PRACTICE`): root causes include race conditions, async waits, shared mutable state, non-hermetic network/cache, and oversized tests. Never mask flakiness with blind retries; quarantine with an owner, make tests hermetic, and fix the root cause.

## 17. Test Impact Analysis

Ranked sources: global invalidation triggers → explicit profile mappings → static dependency graph (AST imports / colocated tests / Go package) → build/workspace ownership (`Cargo.toml` package name) → filename convention (auxiliary only). Deterministic TIA (Google/Bazel style) is preferred for small/medium repos; Probabilistic PTS (Meta, `EXPERIMENTAL` at small scale) requires large failure histories. Empty selection for code changes always escalates to `T6`.

## 18. CI Critical Path Optimization

Track four metrics separately: (1) PR wall-clock wait, (2) total runner minutes, (3) test execution time, (4) environment setup time. Do not duplicate version-independent lint, doc-drift, and strict docs builds across every matrix leg. Never fabricate live GitHub Actions timings from local runs.

## 19. Safe Test Migration

8 allowed decisions: `KEEP`, `EXTEND`, `MOVE_TO_UNIT`, `SIMPLIFY_FIXTURE`, `KEEP_INTEGRATION`, `MERGE_PROVEN_DUPLICATES`, `MOVE_TO_SCHEDULED`, `REMOVE_PROVEN_REDUNDANCY`.
8-step sequence: keep old → create replacement → run both → negative control in isolated copy → verify isolation → compare timings → confirm invariant → remove proven redundancy only after proof.

## 20. Performance Budgets

Starter **`LOCAL POLICY` / `HEURISTIC`** targets (NOT universal industry standards):
- `static_checks`: `<= 10s`
- `focused_feedback`: `<= 5s`
- `domain_unit_suite`: `<= 60s`
- `pr_wall_clock`: `<= 10 min` (`600s`)

Keep mode **`informational`** until a statistically stable baseline exists.

## 21. Agent Behavior Evaluation

Evaluate on standardized scenarios (`A01–A20`), strictly distinguishing:
- **`SIMULATED`** — deterministic script verification (`select_tests.py`, `validate_test_policy.py`, `detect_test_stack.py`).
- **`MEASURED`** — live isolated LLM agent sessions on identical prompts before and after changes.

## 22. Project Onboarding

`detect_test_stack.py` → create `<repo>/.agents/testing-profile.yaml` (or `.json`) → `validate_test_policy.py` → verify `select_tests.py --dry-run` → capture baseline (`profile_tests.py`) → add a brief link in `<repo>/.agents/AGENTS.md`. Details: [references/project-onboarding.md](references/project-onboarding.md).

## 23. Exceptions and Escalation

Repository-local policies (`.agents/testing-profile.yaml` / `.json`) and mandatory CI gates override generic heuristics. Lowering coverage floors, adding temporary `skip`, or moving gates to scheduled runs requires documented risk justification, an owner, and a review date. Missing environments must be reported as `BLOCKED` / `UNVERIFIED`.

## 24. Definition of Done

1. Contract defined and risk-justified level/tier (`L0–L4`, `T0–T7`) chosen.
2. Red–Green–Refactor (or characterization for refactoring) followed.
3. Relevant focused and mandatory gates pass without weakened thresholds.
4. No silent test deletions or symptom masking.
5. Reproducible receipts attached (command, CWD, exit code, duration, counts, coverage) with explicit caveats.

## 25. Authoritative Sources (Verified Dec 2026)

| Source | Author / Org | Date | Classification | URL |
| --- | --- | --- | --- | --- |
| *Software Engineering at Google* | Titus Winters, Tom Manshreck, Hyrum Wright (Google) | 2020 (live) | `VERIFIED PRACTICE` | https://abseil.io/resources/swe-book |
| *Test Pyramid* | Martin Fowler (popularizing Mike Cohn's model) | 2012-05-01 | `VERIFIED PRACTICE` | https://martinfowler.com/bliki/TestPyramid.html |
| *The Practical Test Pyramid* | **Ham Vocke** (published on `martinfowler.com`) | 2018-02-26 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/practical-test-pyramid.html |
| *Tests as Data* | **Matteo Vaccari** (Thoughtworks Italia / `martinfowler.com`) | 2026-11-11 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/tests-as-data.html |
| *Test-Driven Development: By Example* & *Tidy First?* | Kent Beck | 2002 / 2023 | `VERIFIED PRACTICE` | https://www.oreilly.com/library/view/tidy-first/9781098151232/ |
| *Boundaries* (*Functional Core, Imperative Shell*) | Gary Bernhardt | 2012 | `VERIFIED PRACTICE` | https://www.destroyallsoftware.com/talks/boundaries |
| *Technology Radar* Vol. 35 (Mutation Testing: **Trial**; Tests as Data: **Assess**) | Thoughtworks | 2026-11 | `VERIFIED PRACTICE` | https://www.thoughtworks.com/radar |
| *State of AI-Assisted Software Development* | DORA (`dora.dev`) | 2025–2026 | `VERIFIED PRACTICE` | https://dora.dev/ |
| *Predictive Test Selection* | Meta Engineering | 2018 | `EXPERIMENTAL` (not needed for small repos) | https://engineering.fb.com/2018/11/21/developer-tools/predictive-test-selection/ |
| *Consumer-Driven Contracts* | Ian Robinson (`martinfowler.com`) | 2006 | `VERIFIED PRACTICE` | https://martinfowler.com/articles/consumerDrivenContracts.html |
| *Hypothesis* (Property-Based Testing) | David MacIver, Zac Hatfield-Dodds | Active 2026 | `VERIFIED PRACTICE` | https://hypothesis.works/ |
| *Flaky Tests at Google* / *Hermetic Servers* | John Micco, Jeff Listfield, Chaitali Narla, Diego Salas (Google) | 2014–2017 | `VERIFIED PRACTICE` | https://testing.googleblog.com/ |
| *LLM Test Oracle Problem & Mutation-Guided Testing* | ArXiv empirical studies | 2025–2026 | `VERIFIED PRACTICE` | https://arxiv.org/ |

> **Attribution corrections:** *The Practical Test Pyramid* is authored by **Ham Vocke**, not Martin Fowler; the original *Test Pyramid* concept belongs to Mike Cohn (written up by Martin Fowler); local numeric targets (`5s / 10s / 60s / 10m`) are `LOCAL POLICY`, not universal industry standards.

## 26. Measured Project Case Studies

- [P.O.W.E.R. Framework v3.8.3 Lean Testing Pilot (2026-12-29)](docs/case-study-power-framework.md) — merged upstream in [`weby-homelab/power-framework#576`](https://github.com/weby-homelab/power-framework/pull/576).
