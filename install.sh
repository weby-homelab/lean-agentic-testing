#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="lean-agentic-testing"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

TARGET="all"
MODE="symlink"
DRY_RUN=0
UNINSTALL=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Install or uninstall Universal Lean Agentic Testing & TDD v2.0 as an Agent Skill.

Options:
  --target <name>   antigravity | opencode | codex | claude | all (default: all)
  --mode <mode>     symlink | copy (default: symlink)
  --dry-run         Show actions without modifying the filesystem
  --uninstall       Remove installed skill directory/symlink for target(s)
  -h, --help        Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      [[ $# -ge 2 ]] || { echo "Error: --target requires a value" >&2; exit 2; }
      TARGET="$2"
      shift 2
      ;;
    --mode)
      [[ $# -ge 2 ]] || { echo "Error: --mode requires a value" >&2; exit 2; }
      MODE="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$MODE" != "symlink" && "$MODE" != "copy" ]]; then
  echo "Error: --mode must be 'symlink' or 'copy', got '$MODE'" >&2
  exit 2
fi

dest_for() {
  local name="$1"
  case "$name" in
    antigravity) printf '%s\n' "${HOME}/.agents/skills/${SKILL_NAME}" ;;
    opencode)    printf '%s\n' "${HOME}/.config/opencode/skills/${SKILL_NAME}" ;;
    codex)       printf '%s\n' "${HOME}/.codex/skills/${SKILL_NAME}" ;;
    claude)      printf '%s\n' "${HOME}/.claude/skills/${SKILL_NAME}" ;;
    *)
      echo "Error: unknown target '$name'" >&2
      exit 2
      ;;
  esac
}

case "$TARGET" in
  all) TARGETS=(antigravity opencode codex claude) ;;
  antigravity|opencode|codex|claude) TARGETS=("$TARGET") ;;
  *)
    echo "Error: unknown target '$TARGET'" >&2
    usage >&2
    exit 2
    ;;
esac

PAYLOAD_ITEMS=(SKILL.md SPEC.md scripts references templates)

run_cmd() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run]'
    printf ' %q' "$@"
    printf '\n'
  else
    "$@"
  fi
}

install_one() {
  local name="$1"
  local dest
  dest="$(dest_for "$name")"
  local parent
  parent="$(dirname -- "$dest")"

  if [[ "$UNINSTALL" -eq 1 ]]; then
    if [[ -L "$dest" || -e "$dest" ]]; then
      echo "Removing (${name}): ${dest}"
      run_cmd rm -rf -- "$dest"
    else
      echo "Already absent (${name}): ${dest}"
    fi
    return 0
  fi

  echo "Installing (${name}, mode=${MODE}): ${dest}"
  run_cmd mkdir -p -- "$parent"

  if [[ "$MODE" == "symlink" ]]; then
    if [[ -e "$dest" && ! -L "$dest" ]]; then
      echo "Error: destination exists and is not a symlink (${dest}). Remove it or use --mode copy." >&2
      exit 1
    fi
    run_cmd ln -sfn -- "$SCRIPT_DIR" "$dest"
  else
    if [[ -L "$dest" ]]; then
      run_cmd rm -f -- "$dest"
    fi
    run_cmd mkdir -p -- "$dest"
    for item in "${PAYLOAD_ITEMS[@]}"; do
      if [[ -e "${SCRIPT_DIR}/${item}" ]]; then
        run_cmd rm -rf -- "${dest}/${item}"
        run_cmd cp -R -- "${SCRIPT_DIR}/${item}" "${dest}/${item}"
      fi
    done
  fi
}

for t in "${TARGETS[@]}"; do
  install_one "$t"
done

if [[ "$DRY_RUN" -eq 0 && "$UNINSTALL" -eq 0 ]]; then
  echo "Done. Optional YAML support: python3 -m pip install 'PyYAML>=6.0' (JSON profiles require stdlib only)."
fi
