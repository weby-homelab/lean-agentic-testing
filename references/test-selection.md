# Intelligent Test Selection & Test Impact Analysis (TIA)

## Reliable Impact Sources (Ranked)

1. **Global invalidation triggers** — lockfiles, root build configs (`pyproject.toml`, `Cargo.toml`, `uv.lock`, `Cargo.lock`, `package-lock.json`, `go.sum`), global `conftest.py`, shared schemas (`contracts/`), CI policy configs → force `T6`.
2. **Explicit profile mappings** — `<repo>/.agents/testing-profile.yaml` (or `.json`) `dependency_mappings` and `critical_invariants`.
3. **Static dependency graph** — Python AST imports, Rust crate/module dependencies, TS/JS colocated & `__tests__/` matches, Go package tests.
4. **Build / workspace ownership** — package/crate root (`crates/ledger/` → resolves `[package].name` from `Cargo.toml` and plans `cargo test -p <name>`).
5. **Filename convention** — auxiliary signal only (`foo.py` ↔ `test_foo.py`); never the sole justification to skip tests.

## Conservative Fallback Rules

- Unknown impact or unmapped file type (non-doc) → escalate to **`T6` (full project regression)**.
- **Zero selected tests** for a code/config change → escalate to **`T6`**. Empty selection is NEVER a passing test run.
- Documentation-only changes (`.md`, `.mdx`, `.rst`, `.adoc`, images, badges, `LICENSE`, `CITATION.cff`) → `T0` / `L0` doc gates (link check, doc-drift, strict build), never heavy functional suites unless a doc-test/policy test explicitly covers the file. Code files inside `docs/` are still treated as code.
- Local selective runs **never replace** mandatory CI gates or pre-PR full regression gates defined by the repository.

## Redundant Execution Prevention

Before re-running a test command, check what changed since the last run:
- source code under test;
- test files themselves;
- fixtures or shared `conftest.py`;
- lockfiles / installed dependencies;
- configuration / environment variables (`APP_*`, `OMP_NUM_THREADS`, offline flags);
- explicit stability check (flaky investigation).

Do **not** repeat an identical passing command with no state change. Unknown state requires re-execution. Do not rely on local caches to bypass mandatory CI gates.

## Industry Context

- **Deterministic TIA** (Google/Bazel dependency graphs): sound when build graph is complete.
- **Predictive Test Selection (PTS)** (Meta): probabilistic ML selection over historical failures; always paired with full scheduled regression and safety nets. Not justified for small/medium repos where deterministic selection + fast targeted suites already achieve sub-second feedback.
