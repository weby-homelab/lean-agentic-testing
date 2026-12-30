# Agentic TDD & Test Contract Integrity

## 11-Step Workflow (New Behavior & Bug Fixes)

1. **Understand** — identify the requirement and its authoritative source (spec, ADR, issue, user request).
2. **Define contract** — record `initial state`, `input`, `action`, `expected result`, `expected side effects`, `forbidden side effects`, and `failure behavior` (use `templates/test-contract.md`).
3. **Risk assessment** — score impact, likelihood, dependencies, reversibility, and invariant criticality.
4. **Existing evidence** — search existing tests first; extend parameterized/existing tests rather than duplicating setup.
5. **Select test level** — choose the cheapest trustworthy level (`L0–L4`) and initial tier (`T1–T2`).
6. **RED** — add or activate the contract test, run it **before** changing production code, and confirm it fails for the **expected behavioral reason**.
   - Import errors, missing dependencies, resource failures, syntax errors, and coverage threshold errors are **NOT** behavioral Red.
7. **GREEN** — implement the minimum production change required to satisfy the contract. Re-run the targeted test.
8. **REFACTOR** — tidy structure without altering observable behavior (keep separate from behavioral edits per Kent Beck's *Tidy First?*).
9. **Impact verification** — expand via `T2 → T3 → T4–T6` based on dependency graph and risk.
10. **Final gate** — run mandatory project gates defined in `.agents/testing-profile.yaml` (or `.json`) and CI requirements.
11. **Evidence** — report exact commands, working directory, exit codes, durations, counts, and remaining uncertainty.

## Special Cases

- **Mechanical refactoring**: verify baseline Green → add characterization tests if behavior is unprotected → refactor → verify behavioral equivalence (do not force artificial Red).
- **Documentation-only changes**: run `L0` checks (diff hygiene, links, doc-drift, strict build) without inventing unnecessary unit tests.
- **Bug fixes / regressions**: reproduce the exact bug in a RED test before fixing; assert absence of forbidden side effects on failure paths.

## Test Oracle Integrity & Forbidden Practices

An independent oracle derives expected outputs from requirements, specs, math, or golden vectors — never from the implementation under test.

Forbidden:
- Computing `expected` by calling the production function under test.
- Adjusting `expected` values to match buggy `actual` outputs.
- Silently deleting failing tests or weakening assertions to reach Green.
- Adding unjustified `skip` or `xfail` markers.
- Blindly accepting changed snapshot/golden files without contract review.
- Lowering coverage floors or suppressing warnings-as-errors.
- Mocking the very decision/rule being verified.
- Asserting only mock call counts when observable state/output matters.
- Hiding flakiness behind blanket retries.
- Replacing command receipts with textual assurances.

Contract changes are allowed **only** when backed by an explicit, documented requirement change.
