# Універсальна інструкція інтеграції для будь-якого AI-агента

Англомовна версія: [docs/agent-integration-guide.md](../agent-integration-guide.md).

Цей посібник пояснює, як підключити **будь-якого** AI coding-агента — **Antigravity**, **OpenCode**, **Codex**, **Claude Code**, **Cursor**, **GitHub Copilot**, **Windsurf**, **Cline / Roo Code**, **Aider** або власний CLI-агент — до **Universal Lean Agentic Testing & TDD v2.0**.

---

## 1. Універсальний блок правил (Copy-Paste)

Скопіюйте цей короткий блок у глобальні або проєктні інструкції агента (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`, `.windsurfrules` тощо):

```markdown
## Testing Mandate (Universal Lean Agentic Testing & TDD v2.0)

Before creating or running tests, identify the behavioral contract, existing evidence,
affected dependencies, and cheapest trustworthy verification level (`L0–L4` / `T0–T7`).

1. Docs-only changes (`.md`, images, badges, `LICENSE`) -> run `T0 / L0` checks only
   (`git diff --check`, link/drift/strict docs build). Do NOT run heavy test suites.
2. Feature / bugfix -> follow Red–Green–Refactor: confirm the target test fails for the
   expected **behavioral** reason before implementing, make the minimal fix, then refactor.
3. Development iteration -> use `select_tests.py --repo . --git-diff --dry-run` for
   focused `T1–T4` feedback. Local `<repo>/.agents/testing-profile.yaml` (or `.json`)
   overrides generic heuristics.
4. Safety fallback -> if impact is unknown, a global trigger changed (lockfile, schema,
   root build config, `conftest.py`, CI config), or `0` tests are selected for code
   changes, escalate to `T6` (full regression). Never treat empty selection as a pass.
5. Pre-PR / commit / release -> run all mandatory project gates (`required_checks` and
   coverage floor). Local Green never replaces CI.
6. Anti-cheating rules -> never compute `expected` via the production function under test,
   never adjust `expected` to match buggy `actual`, never silently delete/weaken assertions,
   never add blind `skip`/`xfail`, never lower coverage floors, and never claim speedups
   when `compare_test_runs.py` reports `parity_mismatch`.
7. Evidence -> always report exact commands, working directory, exit codes, durations,
   pass/fail counts, and mark unrun or environment-blocked checks as `UNVERIFIED` / `BLOCKED`.
```

---

## 2. Матриця підключення за агентами

| AI-агент | Файл глобальних / проєктних правил | Шлях скіла | Рекомендоване встановлення |
| --- | --- | --- | --- |
| **Antigravity (`agy`)** | `~/.agents/AGENTS.md` / `GEMINI.md` / `<repo>/.agents/AGENTS.md` | `~/.agents/skills/lean-agentic-testing` | `./install.sh --target antigravity` |
| **OpenCode** | `~/.config/opencode/AGENTS.md` / `<repo>/AGENTS.md` | `~/.config/opencode/skills/lean-agentic-testing` | `./install.sh --target opencode` |
| **Codex** | `~/.codex/AGENTS.md` / `<repo>/AGENTS.md` | `~/.codex/skills/lean-agentic-testing` | `./install.sh --target codex` |
| **Claude Code** | `~/.claude/CLAUDE.md` / `<repo>/CLAUDE.md` | `~/.claude/skills/lean-agentic-testing` | `./install.sh --target claude` |
| **Cursor** | `<repo>/.cursorrules` або `<repo>/.cursor/rules/testing.mdc` | Вставте блок вище + посилання на `SKILL.md` | Клонування + посилання |
| **GitHub Copilot** | `<repo>/.github/copilot-instructions.md` | Вставте блок вище | Клонування + посилання |
| **Windsurf** | `<repo>/.windsurfrules` | Вставте блок вище | Клонування + посилання |
| **Cline / Roo Code** | `<repo>/.clinerules` / `<repo>/.roo/rules/` | Вставте блок вище | Клонування + посилання |
| **Aider / власний CLI** | `CONVENTIONS.md` / system prompt | `--read SKILL.md` або блок вище | Клонування + `--read` |

> **Єдине джерело правди:** використовуйте `--mode symlink` (за замовчуванням у `install.sh`), щоб оновлення репозиторію автоматично підхоплювались усіма агентами.

---

## 3. Автономний сценарій роботи агента

### Крок A — До редагування коду
```bash
SKILL_DIR="${SKILL_DIR:-$HOME/.agents/skills/lean-agentic-testing}"

# 1. Визначити стек (працює на чистому stdlib)
python3 "${SKILL_DIR}/scripts/detect_test_stack.py" .

# 2. Якщо є .agents/testing-profile.yaml (або .json), перевірити політику
python3 "${SKILL_DIR}/scripts/validate_test_policy.py" .agents/testing-profile.yaml
```
- Якщо `valid: false` → **ЗУПИНИТИСЯ** й повідомити точні помилки з `errors`; заборонено обходити послаблені gates або shell-обгортки.

### Крок B — Під час розробки (`T1–T4`)
```bash
# Підібрати мінімальні достовірні тести (unstaged + staged + untracked)
python3 "${SKILL_DIR}/scripts/select_tests.py" --repo . --git-diff --dry-run
```
- Виконуйте кожен `commands[i].argv` напряму (без `sh -c`).
- Для нових фіч та багфіксів переконайтесь у **поведінковому RED** до зміни production-коду.

### Крок C — Перед комітом / PR / релізом (`T5–T7`)
1. Пройдіть усі `mandatory_gates.required_checks` (і `full_regression`, якщо `fallback_triggered: true`, змінено global trigger або перед PR/CI).
2. Перевірте `git diff` (як `+`, так і `-` рядки) — жодних тихих видалень тестів чи послаблених асертів.
3. Заявляючи про прискорення, виконайте мульти-замір через `profile_tests.py` і перевірку через `compare_test_runs.py`.

### Крок D — Відсутні залежності або сервіси
- **Немає `PyYAML`:** `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py` та `.json`-профілі працюють **без жодної зовнішньої залежності** (Python 3.11+ stdlib).
- **Немає БД / Docker / сервісу:** явно позначайте перевірку як `BLOCKED` або `UNVERIFIED`.

---

## 4. Як агенту читати JSON-відповіді інструментів

| Інструмент | Ключовий стан | Дія агента |
| --- | --- | --- |
| `select_tests.py` | `tier: "T0"`, `level: "L0"` | Запустити лише `doc_checks` (без важких тест-сьютів). |
| `select_tests.py` | `tier: "T1"–"T5"`, `fallback_triggered: false` | Запустити `commands[i].argv` напряму (`shell=False`). |
| `select_tests.py` | `tier: "T6"`, `fallback_triggered: true` | **Обов'язкова повна регресія** (див. `reasons`). |
| `validate_test_policy.py` | `valid: false` (exit `1`) | Виправити всі пункти в `errors` до запуску команд. |
| `compare_test_runs.py` | `status: "parity_mismatch"`, `parity_ok: false` | **Заборонено заявляти прискорення** — є ненульові exit codes. |
| `compare_test_runs.py` | `status: "insufficient_data"` | Не вигадувати відсотки; переміряти baseline. |
