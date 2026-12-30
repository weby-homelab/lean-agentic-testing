# Кейс: Пілот Lean Testing у P.O.W.E.R. Framework v3.8.3

PR в апстрімі: [`weby-homelab/power-framework#576`](https://github.com/weby-homelab/power-framework/pull/576) (злито `681cd50`, увійшло в реліз `v3.8.5`).
Англомовна версія: [docs/case-study-power-framework.md](../case-study-power-framework.md).

## 1. Середовище та baseline

- **Репозиторій**: `weby-homelab/power-framework` (baseline `8b14e8d11172edce22245b8c85fc212a7804423c`, v3.8.3 — гібридний Python + Rust монорепозиторій: 2 515 Python-тестів і 30 Rust-тестів).
- **Хост вимірювань (`MEASURED`)**: Linux 7.0.0-56, Intel Core i7-1165G7 (4C/8T), 10 GiB RAM, Python 3.14.4, pytest 9.1.1, ruff 0.17.5, mypy 2.3.0, tach 0.35.3, rustc/cargo 1.100.1.
- **Обмеження**: `OMP_NUM_THREADS=4`, `CARGO_BUILD_JOBS=4`, офлайн-прапорці.
- **Локи (незмінні Before/After)**: `uv.lock` (`09063fd3...`), `Cargo.lock` (`3acdfe69...`).

## 2. Виявлені першопричини

1. **P0 — Витік `HF_HUB_CACHE` / LLM env у `tests/conftest.py`**: non-neural unit-тести повторно SHA-256 хешували 2.2 GB BGE-M3 ONNX-файл на диску (`test_phase5d_r1_closure.py`: `6.240s` замість `0.618s`).
2. **P0 — Послідовні subprocess у `test_continuity_benchmark.py`**: 100 послідовних CLI-запусків займали `31.660s` (`26.1%` Python-сьюту).
3. **P0 — Автозавантажений `tach` pytest plugin**: створював зайвий overhead на кожну колекцію, тоді як окремий `tach check --exact` триває `0.18s`.
4. **P1 — Дублювання в CI-матриці Python 3.13/3.14**: 6 version-independent кроків (`ruff check`, `ruff format`, doc drift, complexity dashboard, strict docs build, release contract) ганялись двічі.
5. **P1 — Eager barrel імпорт у `core/__init__.py`**: `433.3 ms / 439.6 ms` (`98.6%`). **Відкладено** в окремий production-рефакторинг PR.

## 3. Впроваджені зміни (без послаблення production-логіки)

1. Додано `.agents/testing-profile.yaml` (9 bounded contexts, 12 ADR-інваріантів `INV-01..INV-12`, `T0–T7`, global invalidation triggers).
2. Додано autouse-фікстуру `_isolate_hf_hub_cache` у `tests/conftest.py` (пропускається для `@pytest.mark.real_neural`).
3. Вимкнено лише pytest-плагін через `-p no:tach` у `pyproject.toml` (обов'язковий `tach check --exact` повністю збережено).
4. Обмежена паралелізація у `run_continuity_benchmark.py` (`ThreadPoolExecutor(max_workers=min(4, max(1, (os.cpu_count() or 4) // 2)))`) зі збереженням усіх 100 незалежних процесів та порядку результатів.
5. Обмежено 6 version-independent кроків у `.github/workflows/ci.yml` гілкою `matrix.python-version == '3.13'`.
6. Закрито L4 мутаційну прогалину `M8` у Rust (`crates/power-ledger/tests/golden_parity.rs`: `import_batch_rejects_prev_event_hash_gap_even_with_valid_event_hash`).

## 4. Виміряні результати Before / After (`MEASURED`)

| Метрика | Категорія | Before | After | Зміна % | Прискорення |
| --- | --- | ---: | ---: | ---: | ---: |
| Колекція Python (2 515 тестів) | `same_suite_speedup` | `4.330s` | `2.404s` | `-44.47%` | `1.80×` |
| Фокусний (`test_models.py`) | `same_suite_speedup` | `0.790s` | `0.616s` | `-22.05%` | `1.28×` |
| Модуль (`maintenance*.py`) | `same_suite_speedup` | `0.880s` | `0.643s` | `-26.88%` | `1.37×` |
| Міжмовні контракти (24 тести) | `same_suite_speedup` | `1.530s` | `1.376s` | `-10.06%` | `1.11×` |
| `test_phase5d_r1_closure.py` (13 тестів) | `same_suite_speedup` | `6.240s` | `0.618s` | `-90.10%` | `10.10×` |
| `test_continuity_benchmark.py` | `same_suite_speedup` | `31.660s` | `10.754s` | `-66.03%` | `2.94×` |
| Повний швидкий Python-сьют (2 492 pass) | `total_regression` | `127.523s` | `93.730s` | `-26.50%` | `1.36×` |
| Повний coverage gate (`>=70%`) | `total_regression` | `130.003s` | `95.332s` | `-26.67%` | `1.36×` |
| Покриття (`src/power_framework`) | якість | `76.64%` | `80.96%` | `+4.32 pp` | — |
| Peak RSS (`full_cov_gate`) | ресурси | `422.8 MB` | `413.4 MB` | `-2.2%` | — |
| Фокусний проти повного (`test_models.py`) | `selective_execution` | `93.730s` | `0.616s` | `-99.34%` | `152.2×` |
| Rust workspace (warm, 30 тестів) | `same_suite_speedup` | `1.260s` | `1.270s` | `+0.75%` | `0.99×` |
| GitHub CI wall / runner minutes | `stage_shift` | `314.5s` / `13.2–17.1m` | `ESTIMATED` | `UNVERIFIED LIVE` | — |

## 5. L4 мутаційний аудит (ізольована копія)

Цільова вибірка з 8 мутантів критичних інваріантів (`M1–M8`):
- **До закриття `M8`**: **7/8 убито (`87.5%`)** — виявлено відсутній регресійний тест для розриву `prev_event_hash` на self-consistent події ledger.
- **Після додавання Rust-тесту в `golden_parity.rs`**: **8/8 убито (`100%` на цільовій вибірці; НЕ є універсальною гарантією відсутності багів)**.

## 6. Оцінка поведінки AI-агентів

- **Детермінований сьют (`A01–A20`, `SIMULATED`)**: **20/20 PASS**.
- **Живий CLI-агент (`MEASURED`, 4 однакові промпти Before vs After)**:
  - `A06_shared_schema`: **15 → 4** виклики інструментів (**`-73.3%`**) із точними `L2 / T6` гейтами.
  - Латентність планування помірно зросла на `A01`, `A10`, `A12`, бо агент почав читати реальні профілі та тести замість здогадок.

## 7. Відхилені зміни та застереження

- **Відхилено**: кешування SHA-256 усередині production `model_policy._verify_model_files` (ризик послаблення перевірки цілісності моделей).
- **Відкладено**: ліниві імпорти PEP 562 у `core/__init__.py` (окремий production PR).
- **Застереження**: живі пост-змінні GitHub Actions runner minutes окремо не порівнювались в ідентичних умовах (`ESTIMATED`, не `MEASURED`).
