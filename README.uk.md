<div align="center">

# ⚡ Universal Lean Agentic Testing & TDD v2.0

**Ризик-орієнтований протокол тестування `L0–L4` / `T0–T7`, анти-чітерські запобіжники та CLI-інструментарій для AI-агентів.**

[English](README.md) | **Українська**

[![CI](https://github.com/weby-homelab/lean-agentic-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/weby-homelab/lean-agentic-testing/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/weby-homelab/lean-agentic-testing?color=2563eb&logo=github)](https://github.com/weby-homelab/lean-agentic-testing/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-16a34a.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Stacks](https://img.shields.io/badge/Stacks-Python%20%7C%20Rust%20%7C%20JS%2FTS%20%7C%20Go-7c3aed)](SPEC.md)
[![Agents](https://img.shields.io/badge/Agents-Antigravity%20%7C%20OpenCode%20%7C%20Codex%20%7C%20Claude%20Code-0ea5e9)](docs/uk/SKILL.uk.md)

*Робить AI-тестування швидким, точним і без самообману — без роздування ваших репозиторіїв.*

</div>

---

## Чому Lean Agentic Testing v2.0?

Більшість публічних «testing skills» — це один промпт із загальними порадами. **Universal Lean Agentic Testing & TDD v2.0** поєднує строгий інженерний стандарт із **5 перевіреними, безпечними Python CLI-інструментами** (`shell=False`, без `eval`, без автовидалення тестів).

| Наївне AI-тестування | Lean Agentic Testing v2.0 |
| --- | --- |
| Ганяє весь `pytest`/`vitest` після правки README | Направляє зміни лише в документації на **`T0 / L0`** (diff, посилання, drift) |
| Запускає повну регресію після кожного мікро-редагування | Дає швидкий **`T1–T3`** фідбек і розширює до **`T4–T6`** за графом залежностей |
| Вважає `0 відібраних тестів` для коду успіхом | Робить **консервативний fallback на `T6`** при порожньому чи невідомому impact |
| Послаблює асерти, додає `skip` або знижує coverage floor | Блокує послаблення політики через **`validate_test_policy.py`** |
| Рапортує «прискорення в 10×», зламавши тести чи порівнявши різні машини | Блокує фейкові прискорення через **`parity_mismatch`** і перевірку середовища |
| Залишає слабкі «вічно зелені» AI-тести без перевірки | Виконує точковий ізольований **`L4` мутаційний аудит** критичних інваріантів |

---

## Як це працює

### 1. 11-кроковий Agentic TDD та вибір рівня (`L0–L4` / `T0–T7`)

```mermaid
flowchart TD
    A["1. Understand: Вимога та першоджерело"] --> B["2. Define Contract: Незалежний оракул"]
    B --> C["3. Assess Risk: Impact / Likelihood / Criticality"]
    C --> D["4. Check Existing Evidence і тести"]
    D --> E{"5. Тип зміни?"}

    E -->|"Docs / Markdown / Ассети"| D0["T0 / L0: Diff, Links, Drift, Strict Build"]
    E -->|"Механічний рефакторинг"| R0["Baseline Green -> Characterization Tests"]
    E -->|"Нова поведінка / Багфікс"| F["6. RED: Тест падає з поведінкової причини"]

    F --> G["7. GREEN: Мінімальний фікс (T1-T2)"]
    R0 --> R1["Рефакторинг без зміни поведінки"]
    G --> H["8. REFACTOR: Tidy First (окремим кроком)"]
    R1 --> I
    H --> I["9. Impact Verification: T2 -> T3 -> T4-T6"]
    I --> J["10. Final Gate: Профіль репо та обов'язковий CI"]
    D0 --> K["11. Evidence Receipts і залишкові ризики"]
    J --> K

    classDef start fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff,stroke-width:2px;
    classDef gate fill:#7c3aed,stroke:#4c1d95,color:#ffffff,stroke-width:2px;
    classDef red fill:#dc2626,stroke:#7f1d1d,color:#ffffff,stroke-width:2px;
    classDef green fill:#16a34a,stroke:#14532d,color:#ffffff,stroke-width:2px;
    classDef info fill:#0284c7,stroke:#0c4a6e,color:#ffffff,stroke-width:2px;
    classDef done fill:#0f766e,stroke:#134e4a,color:#ffffff,stroke-width:2px;

    class A,B,C,D start;
    class E,J gate;
    class F red;
    class G,H,R0,R1 green;
    class D0,I info;
    class K done;
```

### 2. Консервативний TIA та анти-чітерські запобіжники

```mermaid
flowchart LR
    CH["Змінені файли (Git diff / staged / untracked)"] --> G1{"Global Trigger? (lockfile / schema / conftest)"}
    G1 -->|"Так"| T6["T6 Повна регресія (страховка)"]
    G1 -->|"Ні"| G2{"Лише Docs? (без коду в docs/)"}
    G2 -->|"Так"| T0["T0 / L0 Doc Checks"]
    G2 -->|"Ні"| MAP["Мапінг: Rules + AST + Crate + JS/Go"]
    MAP --> G3{"Увесь код покрито і тестів > 0?"}
    G3 -->|"Ні / Невідомо"| T6
    G3 -->|"Так"| SEL["Фокусний запуск (T1-T5, shell=False)"]
    SEL --> POL["validate_test_policy.py"]
    POL --> PROF["profile_tests.py (мульти-замір)"]
    PROF --> CMP{"compare_test_runs.py: Exit Parity OK?"}
    CMP -->|"Ні"| PM["BLOCKED: parity_mismatch"]
    CMP -->|"Так"| EV["Перевірений Receipt + CI Gate"]

    classDef input fill:#0369a1,stroke:#0c4a6e,color:#ffffff,stroke-width:2px;
    classDef decide fill:#b45309,stroke:#78350f,color:#ffffff,stroke-width:2px;
    classDef safe fill:#15803d,stroke:#14532d,color:#ffffff,stroke-width:2px;
    classDef fallback fill:#dc2626,stroke:#7f1d1d,color:#ffffff,stroke-width:2px;
    classDef tool fill:#4f46e5,stroke:#312e81,color:#ffffff,stroke-width:2px;

    class CH input;
    class G1,G2,G3,CMP decide;
    class T0,SEL,EV safe;
    class T6,PM fallback;
    class MAP,POL,PROF tool;
```

---

## Виміряна ефективність (реальний пілот)

Виміряно на [`weby-homelab/power-framework`](https://github.com/weby-homelab/power-framework/pull/576) (гібридний Python + Rust монорепозиторій, 2 515 Python-тестів і 30 Rust-тестів; Linux, i7-1165G7, Python 3.14.4, ідентичні lockfiles Before/After). Деталі та обмеження: **[docs/uk/case-study-power-framework.uk.md](docs/uk/case-study-power-framework.uk.md)**.

| Метрика | Категорія | Before | After | Зміна | Прискорення |
| --- | --- | ---: | ---: | ---: | ---: |
| `test_phase5d_r1_closure.py` (ізоляція HF-кешу) | `same_suite_speedup` | `6.240s` | `0.618s` | **`-90.10%`** | **`10.10×`** |
| `test_continuity_benchmark.py` (обмежена паралелізація) | `same_suite_speedup` | `31.660s` | `10.754s` | **`-66.03%`** | **`2.94×`** |
| Колекція Python (2 515 тестів, `-p no:tach`) | `same_suite_speedup` | `4.330s` | `2.404s` | **`-44.47%`** | **`1.80×`** |
| Повний швидкий Python-сьют (2 492 pass) | `total_regression` | `127.523s` | `93.730s` | **`-26.50%`** | **`1.36×`** |
| Повний coverage gate (`>=70%`) | `total_regression` | `130.003s` | `95.332s` | **`-26.67%`** | **`1.36×`** |
| Покриття коду (`src/power_framework`) | якість | `76.64%` | `80.96%` | **`+4.32 pp`** | — |
| Фокусний проти повного (`test_models.py`) | `selective_execution` | `93.730s` | `0.616s` | **`-99.34%`** | **`152.2×`** |
| L4 цільовий мутаційний аудит (8 інваріантів) | сила асертів | `7/8` (`87.5%`) | **`8/8` (`100%`)** | Закрито Rust `M8` | — |
| Виклики інструментів живого CLI-агента (`A06`) | `MEASURED` агент | `15` | **`4`** | **`-73.3%`** | **`3.75×`** |

> **Правило чесності:** ми суворо розділяємо `same_suite_speedup`, `selective_execution`, `total_regression`, `stage_shift` і `redundant_run_reduction`. Результат мутації (`8/8`) стосується лише 8 обраних інваріантів, а не є універсальною гарантією відсутності багів. Пост-змінні live GitHub CI метрики позначено як `UNVERIFIED LIVE` до окремого заміру.

---

## Швидкий старт і встановлення

```bash
git clone https://github.com/weby-homelab/lean-agentic-testing.git
cd lean-agentic-testing

# Symlink у Antigravity, OpenCode, Codex та Claude Code (за замовчуванням: all)
./install.sh

# Або один агент у режимі копіювання
./install.sh --target claude --mode copy

# Перегляд дій без змін на диску
./install.sh --dry-run

# Видалення
./install.sh --target codex --uninstall
```

Шляхи встановлення за замовчуванням:
- **Antigravity**: `~/.agents/skills/lean-agentic-testing`
- **OpenCode**: `~/.config/opencode/skills/lean-agentic-testing`
- **Codex**: `~/.codex/skills/lean-agentic-testing`
- **Claude Code**: `~/.claude/skills/lean-agentic-testing`

### Залежності

- **Python 3.11+**.
- **Нуль зовнішніх залежностей** для `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py` та `.json`-профілів.
- Опційний **`PyYAML>=6.0`** лише для `.yaml`/`.yml`-профілів: `python3 -m pip install 'PyYAML>=6.0'`.

### Підключення будь-якого проєкту

```bash
SKILL_DIR="$HOME/.agents/skills/lean-agentic-testing"

python3 "$SKILL_DIR/scripts/detect_test_stack.py" /path/to/repo
cp "$SKILL_DIR/templates/testing-profile.yaml" /path/to/repo/.agents/testing-profile.yaml
# Заповніть реальні CI-команди та перевірте профіль:
python3 "$SKILL_DIR/scripts/validate_test_policy.py" /path/to/repo/.agents/testing-profile.yaml
```

Готові приклади в [examples/](examples/):
- [Python + Rust монорепозиторій](examples/python-rust-monorepo.testing-profile.yaml)
- [TypeScript + Vitest](examples/typescript-vitest.testing-profile.yaml)
- [Go-сервіс](examples/go-service.testing-profile.yaml)
- [Bash + PowerShell + Python unittest CLI](examples/bash-powershell-cli.testing-profile.yaml)

---

## Універсальні інструкції для будь-якого AI-агента

Підходить для **Antigravity**, **OpenCode**, **Codex**, **Claude Code**, **Cursor**, **GitHub Copilot**, **Windsurf**, **Cline / Roo Code**, **Aider** та будь-якого CLI-агента. Повний плейбук і довідник JSON-відповідей: **[docs/uk/agent-integration-guide.uk.md](docs/uk/agent-integration-guide.uk.md)**.

Скопіюйте цей блок у `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md` або `.windsurfrules`:

```markdown
## Testing Mandate (Universal Lean Agentic Testing & TDD v2.0)

Before creating or running tests, identify the behavioral contract, existing evidence,
affected dependencies, and cheapest trustworthy verification level (L0-L4 / T0-T7).

1. Docs-only changes -> T0/L0 checks only (diff, links, drift, strict docs build).
2. Feature / bugfix -> Red-Green-Refactor: confirm behavioral RED failure before coding.
3. Iteration -> run `select_tests.py --repo . --git-diff --dry-run` for focused T1-T4.
4. Safety fallback -> unknown impact, global trigger, or 0 tests for code => T6 full regression.
5. Pre-PR / release -> run all mandatory project gates (`required_checks`, coverage floor).
6. Anti-cheating -> never weaken assertions, add blind skip/xfail, compute expected from
   production code, lower coverage floors, or claim speedup on `parity_mismatch`.
7. Evidence -> report exact commands, exit codes, durations, counts, and mark unrun
   checks as `UNVERIFIED` / `BLOCKED`.
```

---

## Мапа документації

- **Скілл**: [docs/uk/SKILL.uk.md](docs/uk/SKILL.uk.md) (Українська) · [SKILL.md](SKILL.md) (English)
- **Повна специфікація (26 розділів)**: [docs/uk/SPEC.uk.md](docs/uk/SPEC.uk.md) · [SPEC.md](SPEC.md)
- **Виміряний кейс**: [docs/uk/case-study-power-framework.uk.md](docs/uk/case-study-power-framework.uk.md) · [docs/case-study-power-framework.md](docs/case-study-power-framework.md)
- **Довідники**: [references/](references/) | **Шаблони**: [templates/](templates/)
- **Безпека та внесок**: [SECURITY.md](SECURITY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [CITATION.cff](CITATION.cff)

---

## Ліцензія

Опубліковано під ліцензією [MIT](LICENSE) © 2026 [weby-homelab](https://github.com/weby-homelab).
