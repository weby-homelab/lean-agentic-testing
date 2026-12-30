# Testing Decision Matrix (`L0–L4` & `T0–T7`)

## Test Levels (`L0–L4`)

| Level | Focus | Allowed Dependencies | Feedback Goal (Local Budget) |
| --- | --- | --- | --- |
| **L0 Static** | Format, lint, typing, schema, architecture boundaries, static security | Source AST / config only | `<= 10s` (informational) |
| **L1 Pure Domain** | Calculations, business rules, validation, parsing, state transitions, normalization | None: no real DB, network, external service, or real filesystem I/O; controlled clock & seed | `<= 5s` focused / `<= 60s` suite |
| **L2 Component / Contract / Integration** | HTTP/CLI contracts, serialization, authn/authz, tenant isolation, DB constraints, transactions, FS/process boundaries, concurrency, idempotency, cross-language parity | Real boundary under test; synthetic/ephemeral state | Targeted seconds to low minutes |
| **L3 System / E2E** | Critical user journeys, multi-process, packaging, install, upgrade, rollback | Production-like ephemeral environment | Short smoke on PR (`<= 10m` total PR); extended on schedule/pre-release |
| **L4 Suite QA** | Mutation testing, negative controls, flaky detection, order independence, assertion strength, useless mock detection | Isolated copy / test runner instrumentation | On-demand, scheduled, or critical change (never after every micro-edit) |

## Execution Tiers (`T0–T7`)

| Tier | Scope | Typical Change | Fallback Rule |
| --- | --- | --- | --- |
| `T0` | No test execution | Reading code, planning, exploration | Docs still run `L0` doc/link checks when modified |
| `T1` | Exact single test | Writing a new test, tiny rule fix | Must fail for behavioral reason in RED |
| `T2` | Related test group | Single function fix, boundary value | Expand if callers touch other modules |
| `T3` | Changed module | Single-module refactor | Add characterization tests if untested |
| `T4` | Dependent modules | Shared helper / internal API change | Derive via AST/import/crate graph |
| `T5` | Relevant integration suite | Permissions, authz, HTTP/CLI contract, persistence | Include forbidden side-effect assertions |
| `T6` | Full project regression | Lockfile, schema, global fixture, unknown impact, **0 selected tests for code** | Never treat empty selection as success |
| `T7` | System & release verification | Release candidate, packaging, upgrade/rollback | Required pre-release; CI remains authoritative |

## Risk-Based Selection Axes

Evaluate each behavior on:
1. **Impact**: blast radius if invariant fails (data corruption, security breach, silent authority inversion).
2. **Likelihood**: complexity, concurrency, edge cases, cross-language drift.
3. **Dependencies**: number of callers, shared schemas, global fixtures.
4. **Reversibility**: easy rollback vs irreversible mutation / leaked secret.
5. **Criticality**: binding ADR/security invariant vs cosmetic output.

> Rule: **Criticality of risk outweighs speed.** Never downgrade a high-risk invariant to a weaker check solely to save seconds.

## Tests as Data (Matteo Vaccari, November 2026)

When AI agents write both implementation and procedural tests, they may weaken assertions or couple expectations to implementation bugs. Express high-value acceptance specifications as **declarative tabular/structured data** (YAML, JSON, CSV, golden vectors) parsed by an independent runner/harness. Keep human-approved data contracts separate from production implementation edits.

- **Classification**: `VERIFIED PRACTICE` (Thoughtworks Technology Radar Vol. 35, Nov 2026 — **Assess** ring for *Tests as Data over Tests as Code*; Martin Fowler / Matteo Vaccari, 2026-11-11) — apply selectively to domain rules, decision tables, schema parity, and golden vectors.

## Local Numeric Budgets Disclaimer

Targets such as `<= 10s` static, `<= 5s` focused, `<= 60s` domain unit, and `<= 10m` PR are **`LOCAL POLICY` heuristics**, not universal industry standards. Calibrate them per project after measuring baseline performance and keep unvalidated budgets in `informational` mode.
