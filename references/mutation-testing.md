# Mutation Testing & L4 Quality Assurance

Code coverage measures **execution**, not **verification**. AI-generated tests frequently inflate line coverage while missing strong assertions ("photographing bugs"). Mutation testing evaluates whether tests actually kill small injected faults.

## When to Run L4 Mutation Analysis

- After migrating or simplifying tests for critical invariants.
- When reviewing AI-generated tests for core business/security logic.
- On high-risk modules (authz, parser/validator, hash-chain ledger, rollback, issuer tokens).
- **Never** run full mutation suites automatically after every micro-edit.

## Safety Rule

Always execute manual or automated mutation experiments inside an **isolated temporary copy** (e.g., `/tmp/mutation-copy`) — never leave experimental defects in the working tree or release artifacts. Clean up the temporary copy immediately after recording the report.

## Mutant Classification Taxonomy

Record every mutant accurately — never collapse everything into a single pass/fail percentage:

| Status | Meaning |
| --- | --- |
| `killed` | At least one test failed on the mutated code (desired). |
| `survived` | All tests passed despite the behavioral fault (assertion gap!). |
| `equivalent` | Mutation does not change observable semantics (cannot be killed). |
| `invalid` | Mutation failed to compile/parse or caused unrelated harness crash. |
| `timeout` | Test execution exceeded timeout (e.g., infinite loop). |
| `uncovered` | No test executed the mutated line. |
| `inconclusive` | Environment/flaky interference prevented reliable attribution. |

## Formula & Honesty Rule

```text
Mutation Score (non-equivalent) = killed / (killed + survived + timeout) * 100
```

Report sample size, selected files, mutant operators, and any excluded/untested areas. **Never** present a small targeted mutation sample as a universal guarantee of zero bugs.

## Thoughtworks Radar Context (Vol. 35, Nov 2026)

Mutation testing is placed in the **Trial** ring in Thoughtworks Technology Radar Vol. 35 (November 2026) specifically to guard against weak AI-generated "perpetually green" test suites.
