# Safe Test Migration Protocol

Never delete or downgrade a test without proving the protected behavior remains guarded.

## Required Mapping Before Any Change

| Existing test | Protected behavior | Existing dependencies | Current cost | Replacement | New level | Verification evidence | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |

## 8 Valid Migration Decisions

- `KEEP` — valuable and cost-effective as-is.
- `EXTEND` — add missing boundary/invariant case (prefer parameterization).
- `MOVE_TO_UNIT` — extract pure domain logic (Functional Core) and cover at L1 while keeping minimal L2 wiring check.
- `SIMPLIFY_FIXTURE` — strip unneeded setup graph/world-building without weakening contract.
- `KEEP_INTEGRATION` — real boundary semantics (DB commit, WAL, Landlock, IPC, cross-process) cannot be replaced by mocks.
- `MERGE_PROVEN_DUPLICATES` — combine identical contract assertions only after proving equal defect detection.
- `MOVE_TO_SCHEDULED` — non-blocking heavy benchmark/soak with owner and escalation (never critical PR safety invariants!).
- `REMOVE_PROVEN_REDUNDANCY` — remove only with documented duplicate coverage + negative control proof.

## 8-Step Safe Migration Sequence

1. Keep the old test intact.
2. Create the replacement test.
3. Run **both** old and new tests and confirm Green.
4. Inject controlled/historical defect(s) in an **isolated copy** and verify the new test catches them.
5. Verify isolation and order independence of the new test.
6. Measure execution time before vs after (separated by impact category).
7. Confirm the critical invariant remains protected (no dropped side-effect or failure checks).
8. Only then remove proven redundancy (never automatically via scripts).

If the old test caught a defect that the replacement misses, **reject the migration**.
