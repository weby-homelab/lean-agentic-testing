---
name: lean-agentic-testing
version: 2.0.1
description: "Universal Lean Agentic Testing & TDD v2.0 — ризик-орієнтований відбір тестів (L0-L4, T0-T7), поведінковий Red-Green-Refactor, цілісність контрактів, інженерія фікстур, безпечна міграція, Test Impact Analysis та відтворюване профілювання Before/After для Python, Rust, JS/TS, Go і невідомих стеків."
---

# Lean Agentic Testing & TDD v2.0 (Українська довідка)

Канонічна англомовна версія скіла: [../../SKILL.md](../../SKILL.md).
Повна специфікація українською: [SPEC.uk.md](SPEC.uk.md).
Виміряний кейс: [case-study-power-framework.uk.md](case-study-power-framework.uk.md).
Інструкція для будь-якого AI-агента: [agent-integration-guide.uk.md](agent-integration-guide.uk.md).

## Коли активувати

Реалізація фіч, виправлення багів, рефакторинг, створення тестів, міграція або видалення тестів, оптимізація CI, рев'ю покриття, аналіз регресій, розслідування повільних/нестабільних (flaky) тестів, онбординг нового проєкту.

## 11-кроковий алгоритм Agentic TDD

1. **Understand** — визнач вимогу та її першоджерело (заборонено вигадувати контракт із коду).
2. **Define Contract** — зафіксуй initial state, input, action, expected result, очікувані та заборонені побічні ефекти, поведінку при відмові ([../../templates/test-contract.md](../../templates/test-contract.md)).
3. **Assess Risk** — оціни impact, likelihood, залежності, оборотність і критичність інваріантів.
4. **Check Existing Evidence** — спершу знайди наявні тести; розширюй існуючі замість дублікатів.
5. **Select Level & Tier** — обери найдешевший достовірний рівень (`L0–L4`) і обсяг запуску (`T0–T7`).
6. **RED** — запусти цільовий тест до реалізації й переконайся, що він падає з **очікуваної поведінкової причини** (import/resource/syntax/coverage error — не Red).
7. **GREEN** — внеси мінімально необхідну зміну й повтори цільову перевірку.
8. **REFACTOR** — покращ структуру без зміни поведінки (окремим кроком від поведінкових змін).
9. **Impact Verification** — розшир перевірки відповідно до залежностей (`T1 → T2 → T3 → T4–T6`).
10. **Final Gate** — виконай обов'язковий gate проєкту (`<repo>/.agents/testing-profile.yaml` або `.json` має пріоритет над евристиками; локальний Green не замінює CI).
11. **Evidence** — зафіксуй точні команди, CWD, exit codes, тривалість, лічильники та залишкові ризики.

## Виконувані інструменти (`scripts/`)

Потрібен **Python 3.11+**. `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py` та `.json`-профілі працюють **виключно на stdlib** (нуль залежностей). Для `.yaml`/`.yml`-профілів потрібен `PyYAML>=6.0`.

```bash
SKILL_DIR="${SKILL_DIR:-$HOME/.agents/skills/lean-agentic-testing}"

python3 "${SKILL_DIR}/scripts/detect_test_stack.py" <repo>
python3 "${SKILL_DIR}/scripts/validate_test_policy.py" <repo>/.agents/testing-profile.yaml
python3 "${SKILL_DIR}/scripts/select_tests.py" --repo <repo> --changed path/to/file.py --dry-run
python3 "${SKILL_DIR}/scripts/profile_tests.py" --name focused --runs 5 --cwd <repo> --out /tmp/run.json -- pytest tests/test_core.py -q
python3 "${SKILL_DIR}/scripts/compare_test_runs.py" --before baseline.json --after after.json --category same_suite_speedup
```

## Заборонені практики та fallback

- **Невідомий impact або 0 відібраних тестів для коду** → обов'язковий fallback на `T6`.
- **Немає середовища / збій інфраструктури** → явно позначати `BLOCKED` / `UNVERIFIED`, не симулювати Green.
- **Заборонено**: очікуваний результат через production-функцію, підгонка `expected` під `actual`, мовчазне видалення/послаблення асертів, необґрунтований `skip`/`xfail`, зниження coverage floor, тестування лише mock-викликів замість поведінки, маскування flaky через сліпі retries.
