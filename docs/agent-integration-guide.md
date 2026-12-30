# Universal AI Agent Integration Guide

Ukrainian edition: [docs/uk/agent-integration-guide.uk.md](uk/agent-integration-guide.uk.md).

This guide shows how to connect **any** AI coding agent — **Antigravity**, **OpenCode**, **Codex**, **Claude Code**, **Cursor**, **GitHub Copilot**, **Windsurf**, **Cline / Roo Code**, **Aider**, or custom CLI agents — to **Universal Lean Agentic Testing & TDD v2.0**.

---

## 1. Universal Copy-Paste Rule Block

Paste this concise block into your agent's global or repository instructions file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`, `.windsurfrules`, etc.):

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

## 2. Agent-by-Agent Setup Matrix

| AI Agent | Global / Project Instructions File | Skill Location | Recommended Install Command |
| --- | --- | --- | --- |
| **Antigravity (`agy`)** | `~/.agents/AGENTS.md` / `GEMINI.md` / `<repo>/.agents/AGENTS.md` | `~/.agents/skills/lean-agentic-testing` | `./install.sh --target antigravity` |
| **OpenCode** | `~/.config/opencode/AGENTS.md` / `<repo>/AGENTS.md` | `~/.config/opencode/skills/lean-agentic-testing` | `./install.sh --target opencode` |
| **Codex** | `~/.codex/AGENTS.md` / `<repo>/AGENTS.md` | `~/.codex/skills/lean-agentic-testing` | `./install.sh --target codex` |
| **Claude Code** | `~/.claude/CLAUDE.md` / `<repo>/CLAUDE.md` | `~/.claude/skills/lean-agentic-testing` | `./install.sh --target claude` |
| **Cursor** | `<repo>/.cursorrules` or `<repo>/.cursor/rules/testing.mdc` | Copy rule block above + reference `SKILL.md` | Clone + reference path |
| **GitHub Copilot** | `<repo>/.github/copilot-instructions.md` | Copy rule block above | Clone + reference path |
| **Windsurf** | `<repo>/.windsurfrules` | Copy rule block above | Clone + reference path |
| **Cline / Roo Code** | `<repo>/.clinerules` / `<repo>/.roo/rules/` | Copy rule block above | Clone + reference path |
| **Aider / Custom CLI** | `CONVENTIONS.md` / system prompt | Pass `--read SKILL.md` or inject rule block | Clone + `--read` |

> **Single Source of Truth tip:** Use `--mode symlink` (the default of `install.sh`) pointing to your cloned repository so updates propagate immediately to every connected agent.

---

## 3. Autonomous Execution Playbook (Step-by-Step)

### Phase A — Before Editing Code
```bash
SKILL_DIR="${SKILL_DIR:-$HOME/.agents/skills/lean-agentic-testing}"

# 1. Detect stack (stdlib only — always works)
python3 "${SKILL_DIR}/scripts/detect_test_stack.py" .

# 2. If .agents/testing-profile.yaml (or .json) exists, validate it first
python3 "${SKILL_DIR}/scripts/validate_test_policy.py" .agents/testing-profile.yaml
```
- If `valid` is `false` → **STOP** and report the exact `errors` array; do NOT bypass weakened gates or shell wrappers.
- If no profile exists yet → follow [../references/project-onboarding.md](../references/project-onboarding.md) or fall back conservatively to repository CI commands.

### Phase B — During Development (`T1–T4`)
```bash
# Plan the minimal trustworthy tests from unstaged + staged + untracked changes
python3 "${SKILL_DIR}/scripts/select_tests.py" --repo . --git-diff --dry-run
```
- Execute only the structured `argv` entries inside `commands` (never wrap them in `sh -c`).
- For bug fixes and new features, run the target test **before** editing production code and confirm it fails for the expected behavioral reason (not an import, syntax, or missing-dependency error).

### Phase C — Before Commit / PR / Release (`T5–T7`)
1. Run all entries referenced by `mandatory_gates.required_checks` (plus `full_regression` if `fallback_triggered: true`, a global trigger changed, or before PR/CI).
2. Inspect `git diff` (both `+` and `-` lines) to confirm zero silent test deletions, assertion weakening, or stray debug code.
3. If claiming a performance improvement, capture repeated runs with `profile_tests.py` and verify via `compare_test_runs.py`!

### Phase D — Handling Missing Dependencies or Failures
- **No `PyYAML` installed:** `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py`, and `.json` profiles work with **zero external dependencies** (Python 3.11+ stdlib only). Use `.agents/testing-profile.json` or install `PyYAML>=6.0`.
- **Missing database / Docker / service:** Report `BLOCKED` or `UNVERIFIED` explicitly with the exact missing requirement. Never mock away the boundary and pretend integration tests passed.

---

## 4. Interpreting Tool JSON Outputs

### `select_tests.py`
| Field | Agent Action |
| --- | --- |
| `tier: "T0"`, `level: "L0"` | Run only `doc_checks` (no heavy unit/integration suites). |
| `tier: "T1"`–`"T5"`, `fallback_triggered: false` | Run each `commands[i].argv` directly (`shell=False`) for fast iteration. |
| `tier: "T6"`, `fallback_triggered: true` | **Mandatory full regression** — read `reasons` to see why escalation occurred (global trigger, unmapped code, or 0 selected tests). |
| Exit code `2` | Tool/git/profile error — fix root cause, do not ignore. |

### `validate_test_policy.py`
| Field | Agent Action |
| --- | --- |
| `valid: true`, exit `0` | Profile obeys schema and safety rules (no shell wrappers, no weakened gates). |
| `valid: false`, exit `1` | Fix every item in `errors` before running automated commands. |

### `compare_test_runs.py`
| Field | Agent Action |
| --- | --- |
| `status: "ok"`, `parity_ok: true` | Safe to cite `delta_s`, `reduction_pct`, `speedup` — **and** report `warnings` (e.g., `comparable: false` or `sufficient_samples: false`). |
| `status: "parity_mismatch"`, `parity_ok: false` | **Never claim a speedup.** One or more runs exited non-zero; fix test/parity failure first. |
| `status: "insufficient_data"` | Do not compute or invent percentages; re-measure baseline properly. |
