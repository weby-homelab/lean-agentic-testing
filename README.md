<div align="center">

# ⚡ Universal Lean Agentic Testing & TDD v2.0

**Risk-based `L0–L4` / `T0–T7` testing protocol, anti-cheating guardrails, and CLI toolkit for AI coding agents.**

**English** | [Українська](README.uk.md)

[![CI](https://github.com/weby-homelab/lean-agentic-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/weby-homelab/lean-agentic-testing/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/weby-homelab/lean-agentic-testing?color=2563eb&logo=github)](https://github.com/weby-homelab/lean-agentic-testing/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-16a34a.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Stacks](https://img.shields.io/badge/Stacks-Python%20%7C%20Rust%20%7C%20JS%2FTS%20%7C%20Go-7c3aed)](SPEC.md)
[![Agents](https://img.shields.io/badge/Agents-Antigravity%20%7C%20OpenCode%20%7C%20Codex%20%7C%20Claude%20Code-0ea5e9)](SKILL.md)

*Make AI-assisted testing faster, sharper, and impossible to fake — without bloating your repos.*

</div>

---

## Why Lean Agentic Testing v2.0?

Most AI "testing skills" are vague prompt checklists. **Universal Lean Agentic Testing & TDD v2.0** pairs an evidence-backed engineering specification with **5 hardened, auditable Python CLI tools** (`shell=False`, no `eval`, zero auto-deletion of tests).

| Naive AI Agent Testing | Lean Agentic Testing v2.0 |
| --- | --- |
| Runs the entire `pytest`/`vitest` suite after editing a README | Routes docs-only changes to **`T0 / L0`** (diff, links, drift) |
| Loops full regression after every single line edit | Runs focused **`T1–T3`** feedback, expands to **`T4–T6`** by dependency graph |
| Treats `0 selected tests` for a code change as a pass | Enforces **conservative `T6` fallback** on empty or unknown impact |
| Weakens assertions, adds `skip`, or lowers coverage floors to reach Green | Blocks weakened policies via **`validate_test_policy.py`** |
| Claims "10× faster!" after breaking tests or comparing different machines | Blocks fake speedups via **`parity_mismatch`** & environment parity checks |
| Leaves weak "perpetually green" AI tests unchecked | Uses targeted isolated **`L4` mutation testing** on critical invariants |

---

## How It Works

### 1. 11-Step Agentic TDD & Risk-Based Decision Pipeline (`L0–L4` / `T0–T7`)

```mermaid
flowchart TD
    A["1. Understand Requirement & Source"] --> B["2. Define Independent Contract"]
    B --> C["3. Assess Risk: Impact / Likelihood / Criticality"]
    C --> D["4. Check Existing Evidence & Tests"]
    D --> E{"5. Change Type?"}

    E -->|"Docs / Markdown / Assets"| D0["T0 / L0: Diff, Links, Drift, Strict Build"]
    E -->|"Mechanical Refactor"| R0["Baseline Green -> Characterization Tests"]
    E -->|"New Behavior / Bug Fix"| F["6. RED: Target Fails for Behavioral Reason"]

    F --> G["7. GREEN: Minimal Fix (T1-T2)"]
    R0 --> R1["Refactor Cleanly (Keep Behavior Identical)"]
    G --> H["8. REFACTOR: Tidy First (Separate Step)"]
    R1 --> I
    H --> I["9. Impact Verification: Expand T2 -> T3 -> T4-T6"]
    I --> J["10. Final Gate: Repo Policy & Authoritative CI"]
    D0 --> K["11. Evidence Receipts & Remaining Uncertainty"]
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

### 2. Conservative TIA & Anti-Cheating Oracle Guardrails

```mermaid
flowchart LR
    CH["Changed Files (Git diff / staged / untracked)"] --> G1{"Global Trigger? (lockfile / schema / conftest)"}
    G1 -->|"Yes"| T6["T6 Full Regression (Mandatory Safety Net)"]
    G1 -->|"No"| G2{"Docs Only? (no code in docs/)"}
    G2 -->|"Yes"| T0["T0 / L0 Doc Checks"]
    G2 -->|"No"| MAP["Dependency Map: Rules + AST + Crate + JS/Go"]
    MAP --> G3{"All Code Mapped & Tests > 0?"}
    G3 -->|"No / Unknown"| T6
    G3 -->|"Yes"| SEL["Focused Run (T1-T5, shell=False)"]
    SEL --> POL["validate_test_policy.py"]
    POL --> PROF["profile_tests.py (Multi-Run)"]
    PROF --> CMP{"compare_test_runs.py: Exit Parity OK?"}
    CMP -->|"No"| PM["BLOCKED: parity_mismatch"]
    CMP -->|"Yes"| EV["Verified Receipt + CI Gate"]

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

## Measured Efficiency (Real Pilot — Not Marketing Claims)

Measured on [`weby-homelab/power-framework`](https://github.com/weby-homelab/power-framework/pull/576) (hybrid Python + Rust monorepo, 2,515 Python tests + 30 Rust workspace tests; Linux, i7-1165G7, Python 3.14.4, identical lockfiles Before/After). Full methodology and caveats: **[docs/case-study-power-framework.md](docs/case-study-power-framework.md)**.

| Metric | Category | Before | After | Change | Speedup |
| --- | --- | ---: | ---: | ---: | ---: |
| `test_phase5d_r1_closure.py` (HF cache leak isolated) | `same_suite_speedup` | `6.240s` | `0.618s` | **`-90.10%`** | **`10.10×`** |
| `test_continuity_benchmark.py` (bounded parallelism) | `same_suite_speedup` | `31.660s` | `10.754s` | **`-66.03%`** | **`2.94×`** |
| Python collection (2,515 tests, `-p no:tach`) | `same_suite_speedup` | `4.330s` | `2.404s` | **`-44.47%`** | **`1.80×`** |
| Full Python fast suite (2,492 passed) | `total_regression` | `127.523s` | `93.730s` | **`-26.50%`** | **`1.36×`** |
| Full coverage gate (`>=70%`) | `total_regression` | `130.003s` | `95.332s` | **`-26.67%`** | **`1.36×`** |
| Source coverage (`src/power_framework`) | quality | `76.64%` | `80.96%` | **`+4.32 pp`** | — |
| Focused vs full (`test_models.py`) | `selective_execution` | `93.730s` | `0.616s` | **`-99.34%`** | **`152.2×`** |
| L4 targeted mutation audit (8 critical invariants) | assertion strength | `7/8` (`87.5%`) | **`8/8` (`100%`)** | Closed Rust `M8` gap | — |
| Live CLI agent tool calls (`A06_shared_schema`) | `MEASURED` agent | `15 calls` | **`4 calls`** | **`-73.3%`** | **`3.75×`** |

> **Honesty rule:** We strictly separate `same_suite_speedup`, `selective_execution`, `total_regression`, `stage_shift`, and `redundant_run_reduction`. Targeted mutation results (`8/8`) cover the 8 selected invariants only — never a universal guarantee of zero bugs. Live GitHub CI wall-clock deltas after PR #576 are marked `UNVERIFIED LIVE` in the case study until separately benchmarked.

---

## Quick Start & Installation

### 1. Clone and install into your AI coding agent(s)

```bash
git clone https://github.com/weby-homelab/lean-agentic-testing.git
cd lean-agentic-testing

# Symlink into Antigravity, OpenCode, Codex, and Claude Code (default: all)
./install.sh

# Or choose one agent and copy mode (e.g., for read-only containers)
./install.sh --target claude --mode copy

# Preview actions without touching the filesystem
./install.sh --dry-run

# Uninstall cleanly
./install.sh --target codex --uninstall
```

Default destination paths:
- **Antigravity**: `~/.agents/skills/lean-agentic-testing`
- **OpenCode**: `~/.config/opencode/skills/lean-agentic-testing`
- **Codex**: `~/.codex/skills/lean-agentic-testing`
- **Claude Code**: `~/.claude/skills/lean-agentic-testing`

### 2. Dependencies (Minimal by Design)

- **Python 3.11+** required.
- **Zero external dependencies** for `detect_test_stack.py`, `profile_tests.py`, `compare_test_runs.py`, and `.json` profiles!
- Optional **`PyYAML>=6.0`** only if you use `.yaml`/`.yml` profiles:
  ```bash
  python3 -m pip install 'PyYAML>=6.0'
  ```

### 3. Onboard Any Project in 60 Seconds

```bash
SKILL_DIR="$HOME/.agents/skills/lean-agentic-testing"

python3 "$SKILL_DIR/scripts/detect_test_stack.py" /path/to/repo
cp "$SKILL_DIR/templates/testing-profile.yaml" /path/to/repo/.agents/testing-profile.yaml
# Edit .agents/testing-profile.yaml with your real CI gates, then validate:
python3 "$SKILL_DIR/scripts/validate_test_policy.py" /path/to/repo/.agents/testing-profile.yaml
```

See ready-made examples in [examples/](examples/):
- [Python + Rust Monorepo](examples/python-rust-monorepo.testing-profile.yaml)
- [TypeScript + Vitest](examples/typescript-vitest.testing-profile.yaml)
- [Go Service](examples/go-service.testing-profile.yaml)
- [Bash + PowerShell + Python unittest CLI](examples/bash-powershell-cli.testing-profile.yaml)

---

## Universal Instructions for Any AI Coding Agent

Works with **Antigravity**, **OpenCode**, **Codex**, **Claude Code**, **Cursor**, **GitHub Copilot**, **Windsurf**, **Cline / Roo Code**, **Aider**, and custom CLI agents. Full playbook & JSON output guide: **[docs/agent-integration-guide.md](docs/agent-integration-guide.md)**.

Copy this rule block into your `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`, or `.windsurfrules`:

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

## Executable CLI Cookbook

| Script | Purpose | Stdlib-Only? |
| --- | --- | :---: |
| `scripts/detect_test_stack.py` | Detect Python (`pyproject.toml`/`pytest.ini`/`setup.cfg`/standalone `tests/`), Rust, JS/TS (`vitest`/`jest`/`playwright`/`mocha`/`bun test`), Go, Bash, PowerShell, lockfiles, workflows, and unknown stacks | Yes |
| `scripts/validate_test_policy.py` | Validate profile schema and reject weakened gates (`continue_on_error: true`, `require_ci: false`, lowered `coverage_floor`, `eval`, shell wrappers like `bash -lc` / `cmd /c` / `pwsh -Command`, pipes/chaining, `bool`-as-`int`) | JSON: Yes / YAML: `PyYAML` |
| `scripts/select_tests.py` | Plan minimal trustworthy tests from `--changed` or `--git-diff` (staged + unstaged + untracked), with `**/` globs, PEP 420 / `source_roots` Python AST matching, Rust `Cargo.toml` package lookup, JS/TS colocated, Go package, Bash/PowerShell/`unittest` heuristics, and conservative `T6` fallback | JSON: Yes / YAML: `PyYAML` |
| `scripts/profile_tests.py` | Profile repeated runs with wall time, safe GNU `time` probing (`user`/`sys`/`maxrss_kb`, cleanly falling back on macOS/Windows), and pytest/cargo/JUnit totals | Yes |
| `scripts/compare_test_runs.py` | Compare Baseline vs After JSON with environment parity checks, sample-size warnings, and strict **`parity_mismatch`** blocking of fake speedups | Yes |

### Example: `select_tests.py` (Conservative Fallback in Action)

```bash
python3 scripts/select_tests.py --repo . --changed README.md --dry-run
# -> tier: "T0", level: "L0", commands: [{"name": "diff_check", ...}]

python3 scripts/select_tests.py --repo . --changed pyproject.toml --dry-run
# -> tier: "T6", level: "L2", fallback_triggered: true, commands: full_regression
```

### Example: `compare_test_runs.py` (Blocks Fake Speedups)

```json
{
  "status": "parity_mismatch",
  "category": "same_suite_speedup",
  "parity_ok": false,
  "before_exit_codes": [0, 0, 0, 0, 0],
  "after_exit_codes": [1, 1, 1, 1, 1],
  "delta_s": null,
  "reduction_pct": null,
  "speedup": null,
  "warnings": [
    "One or more runs exited non-zero; parity mismatch blocks speedup calculation."
  ]
}
```

---

## Anti-Cheating Oracle Integrity Rules

Every agent using this skill agrees never to:
1. Compute `expected` by calling the production function under test.
2. Adjust `expected` values to match buggy `actual` outputs.
3. Silently delete failing tests or weaken assertions to reach Green.
4. Add unjustified `skip` or `xfail` markers.
5. Blindly accept changed snapshot/golden files without contract review.
6. Lower coverage floors or suppress warnings-as-errors.
7. Mock the very business rule being verified or assert only mock calls.
8. Hide flakiness behind blind retries.
9. Replace actual command receipts with prose assurances.

---

## Documentation Map

- **Agent Skill**: [SKILL.md](SKILL.md) (English) · [docs/uk/SKILL.uk.md](docs/uk/SKILL.uk.md) (Українська)
- **Full 26-Section Protocol**: [SPEC.md](SPEC.md) (English) · [docs/uk/SPEC.uk.md](docs/uk/SPEC.uk.md) (Українська)
- **Case Study**: [docs/case-study-power-framework.md](docs/case-study-power-framework.md) · [docs/uk/case-study-power-framework.uk.md](docs/uk/case-study-power-framework.uk.md)
- **Progressive References**: [references/](references/) (decision matrix, agentic TDD, test selection, fixture engineering, safe migration, mutation testing, project onboarding)
- **Templates**: [testing-profile.yaml](templates/testing-profile.yaml) · [test-contract.md](templates/test-contract.md) · [benchmark-report.md](templates/benchmark-report.md)
- **Dogfooding & Governance**: [.agents/testing-profile.yaml](.agents/testing-profile.yaml) · [SECURITY.md](SECURITY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [CITATION.cff](CITATION.cff)

---

## License

Released under the [MIT License](LICENSE) © 2026 [weby-homelab](https://github.com/weby-homelab).
