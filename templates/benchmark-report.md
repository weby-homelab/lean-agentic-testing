# Testing Benchmark Report Template

- **Project**: `<name & path>`
- **Git SHA (Before / After)**: `<sha>` / `<sha>`
- **Host / OS / CPU / RAM**: `<specs>`
- **Concurrency Limits**: `<OMP_NUM_THREADS, CARGO_BUILD_JOBS, etc.>`
- **Cache State**: `<cold | warm>`
- **Sample Count**: `<n runs before / after>`

## Impact Categories (Keep Strictly Separated!)

1. **Real speedup of identical suite** (`same_suite_speedup`)
2. **Time saved via selective execution** (`selective_execution`)
3. **Reduction in redundant runs** (`redundant_run_reduction`)
4. **Work shifted to another stage** (`stage_shift`)
5. **Change in total full-regression cost** (`total_regression`)

## Summary Table

| Metric | Before | After | Delta | Change % | Evidence Tag |
| --- | --- | --- | --- | --- | --- |
| Collection time | N/A | N/A | N/A | N/A | NOT MEASURED |
| Focused test | N/A | N/A | N/A | N/A | NOT MEASURED |
| Module suite | N/A | N/A | N/A | N/A | NOT MEASURED |
| Full suite | N/A | N/A | N/A | N/A | NOT MEASURED |
| Coverage gate | N/A | N/A | N/A | N/A | NOT MEASURED |

> `Reduction % = (Before - After) / Before * 100` | `Speedup = Before / After`. Never compute percentages for missing, non-comparable, or parity-mismatched baselines.

## Limitations & Unverified Claims

- `<list caveats, skipped checks, simulated vs measured items>`
