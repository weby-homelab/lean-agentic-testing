# Security Policy

## Safety Model & Design Guarantees

`lean-agentic-testing` CLI scripts are built to run safely inside autonomous AI coding agent loops:

- **No shell execution (`shell=False`)**: all subprocess invocations pass explicit argv lists.
- **No `eval` / `exec`**: policy files and JSON outputs are parsed via `yaml.safe_load` or `json.loads` / `tomllib.loads` / `ast.parse`.
- **No automatic test deletion or mutation**: `select_tests.py` is strictly read-only planning (`--dry-run` behavior), and migration rules forbid automated test removal.
- **Policy validator guardrails (`validate_test_policy.py`)**:
  - Rejects `eval` as executable.
  - Rejects shell wrappers (`sh`, `bash`, `zsh`, `dash`, `ksh`, `fish`, `cmd`, `cmd.exe`, `powershell`, `pwsh`) invoked with inline execution flags (`-c`, `-lc`, `-ic`, `/c`, `/k`, `-command`, `-enc`, `-encodedcommand`).
  - Rejects shell chaining, piping, command substitution, and suppression tokens (`;`, `&&`, `||`, `|`, `$(`, `` ` ``, `|| true`, `|| :`).
  - Rejects `mandatory_gates.continue_on_error: true`, `mandatory_gates.require_ci: false`, and lowered `coverage_floor` thresholds.

### Threat Model Caveat

`validate_test_policy.py` is a **policy hygiene gate**, not an OS sandbox or container. Always review third-party `.agents/testing-profile.yaml` files and execute untrusted repositories inside an isolated environment.

## Reporting a Vulnerability

Please open a private security advisory on GitHub Security Advisories for `weby-homelab/lean-agentic-testing` or contact `rekvizitor.ua@gmail.com`. Do not post exploit details or secrets in public issues.

Supported version: `2.x` (`main`).
