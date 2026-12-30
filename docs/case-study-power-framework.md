# Case Study: P.O.W.E.R. Framework v3.8.3 Lean Testing Pilot

Upstream PR: [`weby-homelab/power-framework#576`](https://github.com/weby-homelab/power-framework/pull/576) (merged `681cd50`, shipped in `v3.8.5`).
Ukrainian edition: [docs/uk/case-study-power-framework.uk.md](uk/case-study-power-framework.uk.md).

## 1. Environment & Baseline

- **Repository**: `weby-homelab/power-framework` (baseline commit `8b14e8d11172edce22245b8c85fc212a7804423c`, v3.8.3 — hybrid Python + Rust monorepo, 2,515 Python tests + 30 Rust workspace tests).
- **Measurement Host (`MEASURED`)**: Linux 7.0.0-56, Intel Core i7-1165G7 (4C/8T), 10 GiB RAM, Python 3.14.4, pytest 9.1.1, ruff 0.17.5, mypy 2.3.0, tach 0.35.3, rustc/cargo 1.100.1.
- **Limits**: `OMP_NUM_THREADS=4`, `CARGO_BUILD_JOBS=4`, offline flags enabled.
- **Locked dependencies (identical Before/After)**: `uv.lock` (`09063fd3...`), `Cargo.lock` (`3acdfe69...`).

## 2. Root Causes Discovered

1. **P0 — `HF_HUB_CACHE` / LLM env leak in `tests/conftest.py`**: non-neural unit tests repeatedly SHA-256-hashed a 2.2 GB BGE-M3 ONNX file on disk (`test_phase5d_r1_closure.py`: `6.240s` instead of `0.618s`).
2. **P0 — Sequential subprocess bottleneck in `test_continuity_benchmark.py`**: 100 sequential CLI runs consumed `31.660s` (`26.1%` of the Python suite).
3. **P0 — Auto-loaded `tach` pytest plugin**: added overhead to every pytest collection while standalone `tach check --exact` took only `0.18s`.
4. **P1 — Duplicated CI checks across Python 3.13/3.14**: 6 version-independent steps (`ruff check`, `ruff format`, doc drift, complexity dashboard, strict docs build, release contract) ran twice in the matrix.
5. **P1 — Eager barrel import in `core/__init__.py`**: `433.3 ms / 439.6 ms` (`98.6%`) when importing a tiny submodule. **Deferred** as a separate production PR to keep test optimization cleanly separated from API refactoring.

## 3. Changes Implemented (Zero Production Logic Weakened)

1. Added `.agents/testing-profile.yaml` covering 9 bounded contexts, 12 ADR invariants (`INV-01..INV-12`), `T0–T7` commands, and global invalidation triggers.
2. Added autouse fixture `_isolate_hf_hub_cache` in `tests/conftest.py` (skipped for `@pytest.mark.real_neural`), isolating `HF_HUB_CACHE` and clearing host API/HF keys.
3. Disabled only the pytest plugin via `-p no:tach` in `pyproject.toml` while preserving the mandatory `tach check --exact` gate.
4. Bounded parallelism in `run_continuity_benchmark.py` (`ThreadPoolExecutor(max_workers=min(4, max(1, (os.cpu_count() or 4) // 2)))`), keeping all 100 independent processes, sentinel checks, and result ordering.
5. Scoped the 6 version-independent steps in `.github/workflows/ci.yml` to `matrix.python-version == '3.13'`.
6. Closed the L4 mutation gap `M8` in Rust (`crates/power-ledger/tests/golden_parity.rs`) by adding `import_batch_rejects_prev_event_hash_gap_even_with_valid_event_hash`.

## 4. Measured Before / After Results (`MEASURED`)

| Metric | Category | Before | After | Change % | Speedup |
| --- | --- | ---: | ---: | ---: | ---: |
| Python collection (2,515 tests) | `same_suite_speedup` | `4.330s` | `2.404s` | `-44.47%` | `1.80×` |
| Focused (`test_models.py`) | `same_suite_speedup` | `0.790s` | `0.616s` | `-22.05%` | `1.28×` |
| Module (`maintenance*.py`) | `same_suite_speedup` | `0.880s` | `0.643s` | `-26.88%` | `1.37×` |
| Cross-language contracts (24 tests) | `same_suite_speedup` | `1.530s` | `1.376s` | `-10.06%` | `1.11×` |
| `test_phase5d_r1_closure.py` (13 tests) | `same_suite_speedup` | `6.240s` | `0.618s` | `-90.10%` | `10.10×` |
| `test_continuity_benchmark.py` | `same_suite_speedup` | `31.660s` | `10.754s` | `-66.03%` | `2.94×` |
| Python full fast suite (2,492 pass) | `total_regression` | `127.523s` | `93.730s` | `-26.50%` | `1.36×` |
| Python full coverage gate (`>=70%`) | `total_regression` | `130.003s` | `95.332s` | `-26.67%` | `1.36×` |
| Coverage (`src/power_framework`) | quality | `76.64%` | `80.96%` | `+4.32 pp` | — |
| Peak RSS (`full_cov_gate`) | resources | `422.8 MB` | `413.4 MB` | `-2.2%` | — |
| Focused vs full (`test_models.py`) | `selective_execution` | `93.730s` | `0.616s` | `-99.34%` | `152.2×` |
| Rust workspace tests (warm, 30 tests) | `same_suite_speedup` | `1.260s` | `1.270s` | `+0.75%` | `0.99×` |
| GitHub CI wall / runner minutes | `stage_shift` | `314.5s` / `13.2–17.1m` | `ESTIMATED` | `UNVERIFIED LIVE` | — |

## 5. L4 Mutation Audit (Isolated Copy)

Targeted sample of 8 critical invariant mutants (`M1–M8`):
- **Before closing `M8`**: **7/8 killed (`87.5%`)**. Survivor `M8` exposed a missing regression test for `prev_event_hash` gaps on self-consistent ledger events.
- **After adding Rust test in `golden_parity.rs`**: **8/8 killed (`100%` on this targeted sample — NOT a universal guarantee of zero bugs)**.

## 6. AI Agent Behavior Evaluation

- **Deterministic harness (`A01–A20`, `SIMULATED`)**: **20/20 PASS**.
- **Live CLI agent (`MEASURED`, 4 identical prompts Before vs After)**:
  - `A06_shared_schema`: **15 → 4** tool calls (**`-73.3%`**) with exact `L2 / T6` gates.
  - Planning latency rose modestly on `A01`, `A10`, `A12` because the agent began inspecting real profiles and tests rather than guessing commands.

## 7. Rejected Changes & Caveats

- **Rejected**: caching SHA-256 verification inside production `model_policy._verify_model_files` (would weaken production integrity guarantees).
- **Deferred**: PEP 562 lazy imports for `core/__init__.py` (separate production refactor PR).
- **Caveat**: Live post-change GitHub Actions runner-minute deltas were not separately benchmarked in identical conditions (`ESTIMATED`, not `MEASURED`).
