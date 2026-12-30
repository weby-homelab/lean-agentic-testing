# Fixture & Test Data Engineering

## Fighting DB World-Building & Heavy Setup Graphs

Before reusing or creating an expensive fixture, audit:
1. Does this test actually need it?
2. How many objects/files/tables does it create?
3. How much disk/network/subprocess I/O does it execute?
4. What hidden/autouse dependencies does it pull in?
5. How many times per test run is it initialized?
6. Can setup scope shrink (e.g., pure value object instead of full app/vault)?
7. Is immutable data safely shareable?

## Core Principles

- **Minimal valid objects** — construct only fields required for the invariant under test.
- **Explicit dependencies** — prefer passing collaborators directly over hidden `autouse` side effects.
- **Deterministic factories** — fixed timestamps, seeded PRNGs, SHA-256-based lexical fakes (no randomized Python `hash()`).
- **Isolated mutable state** — fresh temp dir / DB per test for any mutating operation.
- **Controlled clock & no arbitrary sleeps** — use injected clocks or bounded polling loops (`time.monotonic()` deadlines), never `time.sleep(2)` guesses.
- **Synthetic data only** — never copy production data, private vaults, or live secrets into fixtures.
- **Zero accidental network** — enforce offline flags (e.g., `HF_HUB_OFFLINE=1`, `OFFLINE_MODE=1`) and hermetic doubles.
- **Independent cleanup** — ensure sockets, child processes, and temp dirs are torn down even on failure (warnings-as-errors catches leaks).

## Scope & Transaction Caveats

- Never put **mutable** state in `session`-scoped fixtures. Immutable schemas/vectors/compiled templates are safe to share.
- Use transactional rollback **only** when it does not hide real commit semantics. For testing `COMMIT`, deferred constraints, WAL recovery, cross-process visibility, or concurrency, use real database/process boundaries.

## Equivalents Beyond SQL

Apply the same discipline to:
- **Temporary workspaces/vaults**: create only 1–2 files needed instead of copying full directory trees.
- **Filesystem trees & permissions**: verify ancestor permissions (e.g., `0700` basetemp when testing strict `lstat` security checks).
- **Daemons & subprocesses**: reserve real binary spawning for L2/L3 boundary tests; test parsing/policy/state transitions directly in L1.
- **Indexes & ML models**: isolate model caches (`HF_HUB_CACHE`) in `conftest.py` so unit tests never re-hash multi-gigabyte model files on disk; keep real neural/model loading marked `real_neural` outside blocking CI.
