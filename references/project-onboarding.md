# Universal Project Onboarding Guide

Connect any existing or future project to **Universal Lean Agentic Testing & TDD v2.0** without installing heavy toolchains or copying the entire protocol into every repository.

## 8-Step Onboarding Procedure

1. **Discover local governance**: read repo `README.md`, `CONTRIBUTING.md`, `.agents/AGENTS.md`, ADRs, and `.github/workflows/`.
2. **Detect stack automatically**:
   ```bash
   python3 "${SKILL_DIR}/scripts/detect_test_stack.py" <repo>
   ```
   Supported detection: Python (`pytest`/`unittest`), Rust (`cargo test`), JS/TS (`vitest`/`jest`/`playwright`/`mocha`/`bun test`/`npm test`), Go (`go test`), plus explicit reporting of unknown components.
3. **Identify existing checks & mandatory gates**: extract exact CI commands, coverage floors, warning flags, typecheckers, linters, architecture checks, packaging/security gates.
4. **Create `<repo>/.agents/testing-profile.yaml`** (or `.json` for pure-stdlib environments): start from `templates/testing-profile.yaml` (or `examples/`) and fill real verified commands, source/test roots, domain boundaries, dependency mappings, critical invariants, global invalidation triggers, and informational performance budgets.
5. **Validate the profile**:
   ```bash
   python3 "${SKILL_DIR}/scripts/validate_test_policy.py" <repo>/.agents/testing-profile.yaml
   ```
6. **Verify test selection**: run `select_tests.py --dry-run` on representative changed files (docs, single unit file, shared schema, lockfile, unknown file) and confirm expected tier & fallback behavior.
7. **Capture baseline**: measure current collection/focused/module/full/static runs before optimizing anything (`profile_tests.py`).
8. **Link briefly from local `.agents/AGENTS.md`**: add a 2–4 line pointer to `.agents/testing-profile.yaml` and the installed skill; do **not** duplicate the full canonical protocol.

## Stack Notes

- **Python**: prefer explicit `pytest` paths during T1–T3 (note: `--override-ini=addopts=` safely avoids crashing when `pytest-cov` is absent); preserve project `addopts`, coverage floor, and warnings-as-errors at T6/CI. Watch out for slow auto-loaded pytest plugins (measure collection time!).
- **Rust**: use `cargo test -p <crate>` for T1–T3, `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo test --workspace` at T6/CI. Respect CPU limits (`CARGO_BUILD_JOBS`).
- **JS/TS**: use the repo's lockfile and runner (`npx vitest run <file>` / `npx jest <file>` / `npm test -- <file>`); keep `lint`, `typecheck`, and `build` in final gate.
- **Go**: use `go test ./pkg/...` during T1–T3 and `go test -race ./...` + `go vet ./...` at T6/CI.
- **Unknown stack**: report `unknown_stack`, apply `L0–L4` / `T0–T7` conceptually, and require explicit manual confirmation before assuming any test command.

## Default `SKILL_DIR` Locations

- **Antigravity**: `$HOME/.agents/skills/lean-agentic-testing`
- **OpenCode**: `$HOME/.config/opencode/skills/lean-agentic-testing`
- **Codex**: `$HOME/.codex/skills/lean-agentic-testing`
- **Claude Code**: `$HOME/.claude/skills/lean-agentic-testing`
