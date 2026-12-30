## Summary

<!-- Describe what changed and why. Separate behavioral fixes, refactoring, and docs. -->

## Linked Issue

Closes #<!-- issue number if applicable -->

## Lean Testing Verification Receipts

- **Level / Tier executed**: `<e.g., L0/T0 for docs, L1–L2/T2–T6 for code>`
- **Commands & exit codes**:
  - `ruff check .` → `<exit code>`
  - `pytest -v` → `<counts / exit code>`
  - `validate_test_policy.py` → `<result>`
- **Remaining uncertainty / UNVERIFIED**: `<none or list>`

## Checklist

- [ ] No weakened assertions, blind `skip`/`xfail`, or lowered coverage floors
- [ ] `shell=False`, no `eval`, conservative `T6` fallback preserved
- [ ] Bilingual docs updated if CLI flags or normative rules changed (or noted)
