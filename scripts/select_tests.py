#!/usr/bin/env python3
"""Select minimal trustworthy tests from changed paths with conservative T6 fallback."""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore[assignment]

DOC_EXTENSIONS = {
    ".md",
    ".mdx",
    ".rst",
    ".adoc",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg",
    ".svg",
    ".webp",
    ".gif",
    ".ico",
}
ROOT_DOC_NAMES = {"LICENSE", "COPYING", "NOTICE", "AUTHORS", "CITATION.cff"}
CODE_EXTENSIONS = {
    ".py",
    ".pyi",
    ".rs",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".go",
    ".sh",
    ".ps1",
    ".c",
    ".cpp",
    ".h",
}
JS_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
JS_TEST_RE = re.compile(r"\.(test|spec)\.(ts|tsx|js|jsx|mjs|cjs)$")
TIER_ORDER = {"T0": 0, "T1": 1, "T2": 2, "T3": 3, "T4": 4, "T5": 5, "T6": 6, "T7": 7}


def _max_tier(a: str, b: str) -> str:
    return a if TIER_ORDER.get(a, 6) >= TIER_ORDER.get(b, 6) else b


def _load_profile(profile_path: Path) -> dict[str, Any]:
    if not profile_path.is_file():
        return {}
    raw = profile_path.read_text(encoding="utf-8")
    if profile_path.suffix.lower() == ".json":
        data = json.loads(raw)
    else:
        if yaml is None:
            raise RuntimeError(
                "PyYAML is required to read YAML profiles. Install with 'pip install pyyaml' or use a .json profile."
            )
        data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise TypeError(f"Profile must be a mapping: {profile_path}")
    return data


def _find_default_profile(repo: Path) -> Path:
    yaml_path = repo / ".agents" / "testing-profile.yaml"
    if yaml_path.is_file():
        return yaml_path
    json_path = repo / ".agents" / "testing-profile.json"
    if json_path.is_file():
        return json_path
    return yaml_path


def _normalize_changed_path(raw: str) -> str:
    normalized = raw.replace("\\", "/").strip()
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def _matches_glob(path: str, pattern: str) -> bool:
    """Match glob patterns including '**/' matching zero or more subdirectories."""
    norm_pat = _normalize_changed_path(pattern)
    if path == norm_pat or fnmatch.fnmatchcase(path, norm_pat):
        return True
    if "**/" in norm_pat:
        # Convert glob into regex where '**/' matches zero or more directory segments.
        escaped = re.escape(norm_pat)
        escaped = escaped.replace(r"\*\*/", r"(?:.*/)?")
        escaped = escaped.replace(r"\*\*", r".*")
        escaped = escaped.replace(r"\*", r"[^/]*")
        escaped = escaped.replace(r"\?", r"[^/]")
        return re.fullmatch(escaped, path) is not None
    return False


def _git_lines(repo: Path, args: list[str], *, strict: bool = False) -> list[str]:
    res = subprocess.run(  # noqa: S603
        ["git", "-C", str(repo), *args],  # noqa: S607
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if res.returncode != 0:
        if strict:
            raise RuntimeError(
                f"git {' '.join(args)} failed (exit {res.returncode}): {res.stderr.strip()}"
            )
        return []
    return [_normalize_changed_path(line) for line in res.stdout.splitlines() if line.strip()]


def _changed_from_git(repo: Path, base: str | None) -> list[str]:
    paths: set[str] = set()
    if base:
        paths.update(_git_lines(repo, ["diff", "--name-only", base], strict=True))
    else:
        paths.update(_git_lines(repo, ["diff", "--name-only"], strict=True))
        paths.update(_git_lines(repo, ["diff", "--cached", "--name-only"], strict=True))
    paths.update(_git_lines(repo, ["ls-files", "--others", "--exclude-standard"], strict=False))
    return sorted(paths)


def _is_python_test_file(rel_path: str) -> bool:
    name = Path(rel_path).name
    return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))


def _module_stems_from_path(rel_path: str, source_roots: list[str] | None = None) -> list[str]:
    """Return candidate Python module stems for both full-path/PEP-420 and stripped source roots."""
    if not rel_path.endswith(".py"):
        return []
    no_ext = Path(rel_path).with_suffix("")
    full_parts = list(no_ext.parts)
    if full_parts and full_parts[-1] == "__init__":
        full_parts = full_parts[:-1]
    stems: list[str] = []
    if full_parts:
        stems.append(".".join(full_parts))

    roots = [r.strip("/").replace("\\", "/") for r in (source_roots or ["src", "python", "lib"])]
    norm_no_ext = no_ext.as_posix()
    for root in sorted(roots, key=len, reverse=True):
        if root and norm_no_ext.startswith(root + "/"):
            stripped_parts = list(Path(norm_no_ext[len(root) + 1 :]).parts)
            if stripped_parts and stripped_parts[-1] == "__init__":
                stripped_parts = stripped_parts[:-1]
            if stripped_parts:
                stripped = ".".join(stripped_parts)
                if stripped not in stems:
                    stems.append(stripped)
            break
    return stems


def _python_tests_importing(
    repo: Path, module_names: list[str] | str, test_roots: list[str]
) -> list[str]:
    """Find Python test files whose AST imports match any candidate module stem."""
    candidates = [module_names] if isinstance(module_names, str) else list(module_names)
    if not candidates:
        return []
    short_by_mod = {m: m.rsplit(".", 1)[-1] for m in candidates}
    matched: set[str] = set()
    for root_rel in test_roots:
        root = repo / root_rel
        if not root.is_dir():
            continue
        test_files = sorted(set(root.rglob("test_*.py")) | set(root.rglob("*_test.py")))
        for test_file in test_files:
            try:
                tree = ast.parse(test_file.read_text(encoding="utf-8"))
            except (OSError, SyntaxError, UnicodeDecodeError):
                continue
            hit = False
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module:
                    for module_name, short in short_by_mod.items():
                        if node.module == module_name or node.module.startswith(module_name + "."):
                            hit = True
                            break
                        if module_name.startswith(node.module + ".") and any(
                            alias.name == short for alias in node.names
                        ):
                            hit = True
                            break
                    if hit:
                        break
                elif isinstance(node, ast.Import):
                    for module_name in candidates:
                        if any(
                            alias.name == module_name or alias.name.startswith(module_name + ".")
                            for alias in node.names
                        ):
                            hit = True
                            break
                    if hit:
                        break
            if hit:
                matched.add(test_file.relative_to(repo).as_posix())
    return sorted(matched)


def _rust_package_name(repo: Path, crate_dir: str) -> str:
    cargo_toml = repo / "crates" / crate_dir / "Cargo.toml"
    if cargo_toml.is_file():
        try:
            data = tomllib.loads(cargo_toml.read_text(encoding="utf-8"))
            pkg_name = data.get("package", {}).get("name")
            if isinstance(pkg_name, str) and pkg_name.strip():
                return pkg_name.strip()
        except (OSError, tomllib.TOMLDecodeError):
            pass
    return crate_dir


def _js_tests_for_source(repo: Path, rel_path: str) -> list[str]:
    p = repo / rel_path
    stem = p.stem
    parent = p.parent
    candidates: list[Path] = []
    for ext in JS_EXTS:
        for suffix in (".test", ".spec"):
            candidates.append(parent / f"{stem}{suffix}{ext}")
            candidates.append(parent / "__tests__" / f"{stem}{suffix}{ext}")
    found: set[str] = set()
    for cand in candidates:
        if cand.is_file():
            found.add(cand.relative_to(repo).as_posix())
    return sorted(found)


def _detect_js_runner(repo: Path, profile: dict[str, Any]) -> list[str] | None:
    for runner in profile.get("test_runners") or []:
        if (
            isinstance(runner, dict)
            and runner.get("name") in {"vitest", "jest"}
            and isinstance(runner.get("command"), list)
            and runner["command"]
        ):
            return [str(x) for x in runner["command"]]
    pkg_json = repo / "package.json"
    if pkg_json.is_file():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
            deps = {
                **(pkg.get("dependencies") if isinstance(pkg.get("dependencies"), dict) else {}),
                **(
                    pkg.get("devDependencies")
                    if isinstance(pkg.get("devDependencies"), dict)
                    else {}
                ),
            }
            if "vitest" in deps:
                return ["npx", "vitest", "run"]
            if "jest" in deps:
                return ["npx", "jest"]
        except (OSError, json.JSONDecodeError):
            pass
    return None


def _is_doc_file(rel_path: str, doc_roots: list[str]) -> bool:
    p = Path(rel_path)
    if p.suffix.lower() in CODE_EXTENSIONS:
        return False
    if p.name in ROOT_DOC_NAMES:
        return True
    if p.suffix.lower() in DOC_EXTENSIONS:
        return True
    return any(
        rel_path == r or rel_path.startswith(r.rstrip("/") + "/")
        for r in doc_roots
        if r.endswith(".md")
    )


def select_tests(
    repo_path: Path,
    changed: list[str],
    *,
    profile_path: Path | None = None,
    unknown_impact: bool = False,
) -> dict[str, Any]:
    repo = repo_path.resolve()
    prof_path = profile_path or _find_default_profile(repo)
    profile = _load_profile(prof_path)
    source_roots = list(profile.get("source_roots") or ["src", "python", "lib"])
    test_roots = list(profile.get("test_roots") or ["tests"])
    doc_roots = list(profile.get("doc_roots") or ["docs", "README.md"])
    global_triggers = list(profile.get("global_invalidation_triggers") or [])
    mappings = list(profile.get("dependency_mappings") or [])
    commands_cfg = profile.get("commands") or {}

    changed = [_normalize_changed_path(p) for p in changed if p and p.strip()]
    if not changed:
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T0",
            "level": "L0",
            "selected_tests": [],
            "commands": [],
            "fallback_triggered": False,
            "reasons": ["No changed files supplied; T0 (no execution required)."],
            "has_profile": prof_path.is_file(),
        }

    if unknown_impact:
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T6",
            "level": "L2",
            "selected_tests": [],
            "commands": commands_cfg.get("full_regression", []),
            "fallback_triggered": True,
            "reasons": ["Explicit unknown impact; conservative fallback to T6 full regression."],
            "has_profile": prof_path.is_file(),
        }

    # Check global invalidation triggers first
    triggered_globals: list[str] = []
    for path in changed:
        for pat in global_triggers:
            if _matches_glob(path, pat):
                triggered_globals.append(f"{path} matched global trigger {pat}")

    if triggered_globals:
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T6",
            "level": "L2",
            "selected_tests": [],
            "commands": commands_cfg.get("full_regression", []),
            "fallback_triggered": True,
            "reasons": [
                *triggered_globals,
                "Global invalidation trigger requires T6 full regression.",
            ],
            "has_profile": prof_path.is_file(),
        }

    # Check docs-only changes
    if all(_is_doc_file(p, doc_roots) for p in changed):
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T0",
            "level": "L0",
            "selected_tests": [],
            "commands": commands_cfg.get(
                "doc_checks", [{"name": "diff_check", "argv": ["git", "diff", "--check"]}]
            ),
            "fallback_triggered": False,
            "reasons": [
                "Documentation-only changes detected; run L0 doc/link/drift checks without heavy functional suites."
            ],
            "has_profile": prof_path.is_file(),
        }

    selected: set[str] = set()
    reasons: list[str] = []
    tier = "T1"
    level = "L1"
    unmapped_code: list[str] = []

    for path in changed:
        matched_any = False
        if _is_doc_file(path, doc_roots):
            reasons.append(f"{path}: doc file (covered by L0 doc checks)")
            continue

        # Direct test files changed
        if _is_python_test_file(path) and (repo / path).is_file():
            selected.add(path)
            reasons.append(f"{path}: direct Python test file changed (T1)")
            matched_any = True
        elif JS_TEST_RE.search(path) and (repo / path).is_file():
            selected.add(path)
            reasons.append(f"{path}: direct JS/TS test file changed (T1)")
            matched_any = True
        elif path.endswith("_test.go") and (repo / path).is_file():
            pkg_dir = Path(path).parent.as_posix()
            pkg_target = "." if pkg_dir in {"", "."} else f"./{pkg_dir}"
            selected.add(f"go:{pkg_target}")
            reasons.append(f"{path}: direct Go test file changed (T1)")
            matched_any = True
        elif (
            path.endswith(".sh")
            and (Path(path).name.startswith("test_") or Path(path).name == "run_all.sh")
            and (repo / path).is_file()
        ):
            selected.add(path)
            reasons.append(f"{path}: direct Bash test file changed (T1)")
            matched_any = True
        elif (
            path.endswith(".ps1")
            and Path(path).name.startswith("test_")
            and (repo / path).is_file()
        ):
            selected.add(path)
            reasons.append(f"{path}: direct PowerShell test file changed (T1)")
            matched_any = True

        # Explicit profile mappings
        for rule in mappings:
            pat = str(rule.get("pattern", ""))
            if pat and _matches_glob(path, pat):
                rule_tests = list(rule.get("tests") or [])
                selected.update(rule_tests)
                rule_tier = str(rule.get("tier", "T3"))
                tier = _max_tier(tier, rule_tier)
                if rule_tier in {"T5", "T6", "T7"}:
                    level = "L2"
                reasons.append(f"{path}: matched rule '{pat}' -> {rule.get('reason', rule_tier)}")
                matched_any = True

        # AST import graph for Python source files (full/PEP-420 & stripped source_roots)
        if path.endswith(".py") and not _is_python_test_file(path):
            mods = _module_stems_from_path(path, source_roots)
            if mods:
                importers = _python_tests_importing(repo, mods, test_roots)
                if importers:
                    selected.update(importers)
                    tier = _max_tier(tier, "T2" if len(importers) <= 3 else "T4")
                    reasons.append(
                        f"{path}: AST import match for '{', '.join(mods)}' ({len(importers)} test file(s))"
                    )
                    matched_any = True

        # Rust crate mapping (resolves [package].name when Cargo.toml exists)
        if path.startswith("crates/") and path.endswith(".rs"):
            parts = Path(path).parts
            if len(parts) >= 2:
                crate = _rust_package_name(repo, parts[1])
                selected.add(f"crate:{crate}")
                tier = _max_tier(tier, "T3")
                level = "L2" if "tests" in parts else level
                reasons.append(f"{path}: Rust crate '{crate}' (cargo test -p {crate})")
                matched_any = True

        # JS/TS colocated / __tests__ source mapping
        if Path(path).suffix.lower() in JS_EXTS and not JS_TEST_RE.search(path):
            js_tests = _js_tests_for_source(repo, path)
            if js_tests:
                selected.update(js_tests)
                tier = _max_tier(tier, "T2")
                reasons.append(f"{path}: colocated JS/TS test match ({len(js_tests)} file(s))")
                matched_any = True

        # Go package mapping
        if path.endswith(".go") and not path.endswith("_test.go"):
            pkg_path = repo / Path(path).parent
            if pkg_path.is_dir() and any(pkg_path.glob("*_test.go")):
                pkg_dir = Path(path).parent.as_posix()
                pkg_target = "." if pkg_dir in {"", "."} else f"./{pkg_dir}"
                selected.add(f"go:{pkg_target}")
                tier = _max_tier(tier, "T2")
                reasons.append(f"{path}: Go package test match ({pkg_target})")
                matched_any = True

        if not matched_any:
            unmapped_code.append(path)

    # Conservative fallback if any non-doc file is unmapped or selection is empty
    if unmapped_code or not selected:
        why = (
            f"Unmapped changed file(s): {', '.join(unmapped_code)}"
            if unmapped_code
            else "Zero tests selected for code changes"
        )
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T6",
            "level": "L2",
            "selected_tests": sorted(selected),
            "commands": commands_cfg.get("full_regression", []),
            "fallback_triggered": True,
            "reasons": [*reasons, f"{why}; conservative fallback to T6 full regression."],
            "has_profile": prof_path.is_file(),
        }

    # Build structured commands (dry-run ready)
    cmds: list[dict[str, Any]] = []
    if tier in {"T6", "T7"}:
        cmds = list(commands_cfg.get("full_regression", []))
    else:
        py_candidates = sorted(
            t
            for t in selected
            if t.endswith(".py")
            or (
                not t.startswith(("crate:", "go:"))
                and not t.endswith((".sh", ".ps1"))
                and not JS_TEST_RE.search(t)
                and (repo / t).is_dir()
            )
        )
        selected_dirs = [t.rstrip("/") for t in py_candidates if (repo / t).is_dir()]
        py_targets = [
            t
            for t in py_candidates
            if not (t.endswith(".py") and any(t.startswith(d + "/") for d in selected_dirs))
        ]
        crates = sorted(t.split(":", 1)[1] for t in selected if t.startswith("crate:"))
        go_pkgs = sorted(t.split(":", 1)[1] for t in selected if t.startswith("go:"))
        js_targets = sorted(t for t in selected if JS_TEST_RE.search(t))
        sh_targets = sorted(t for t in selected if t.endswith(".sh"))
        ps1_targets = sorted(t for t in selected if t.endswith(".ps1"))

        if py_targets:
            runners_list = [r for r in (profile.get("test_runners") or []) if isinstance(r, dict)]
            pytest_runner = next(
                (
                    r
                    for r in runners_list
                    if r.get("name") == "pytest"
                    and isinstance(r.get("command"), list)
                    and r["command"]
                ),
                None,
            )
            unittest_runner = next(
                (
                    r
                    for r in runners_list
                    if r.get("name") == "unittest"
                    and isinstance(r.get("command"), list)
                    and r["command"]
                ),
                None,
            )
            if pytest_runner is None and unittest_runner is not None:
                unit_cmd = [str(x) for x in unittest_runner["command"]]
                cmds.append({"name": "unittest_selected", "argv": [*unit_cmd, *py_targets]})
            else:
                pytest_cmd = (
                    [str(x) for x in pytest_runner["command"]] if pytest_runner else ["pytest"]
                )
                extra_flags = ["-q", "--override-ini=addopts="]
                uses_no_tach = (repo / "tach.toml").is_file() or any(
                    "-p" in (entry.get("argv") or []) and "no:tach" in (entry.get("argv") or [])
                    for group in commands_cfg.values()
                    if isinstance(group, list)
                    for entry in group
                    if isinstance(entry, dict)
                )
                if uses_no_tach:
                    extra_flags.extend(["-p", "no:tach"])
                cmds.append(
                    {"name": "pytest_selected", "argv": [*pytest_cmd, *py_targets, *extra_flags]}
                )

        for crate in crates:
            cmds.append({"name": f"cargo_test_{crate}", "argv": ["cargo", "test", "-p", crate]})

        for sh_target in sh_targets:
            cmds.append({"name": f"bash_test_{Path(sh_target).stem}", "argv": ["bash", sh_target]})

        if ps1_targets:
            pwsh_prefix = ["pwsh", "-NoProfile", "-File"]
            for runner in profile.get("test_runners") or []:
                if (
                    isinstance(runner, dict)
                    and runner.get("name") in {"pwsh_tests", "pwsh", "powershell"}
                    and isinstance(runner.get("command"), list)
                    and runner["command"]
                ):
                    cmd_head = [str(x) for x in runner["command"]]
                    if cmd_head[-1].endswith(".ps1"):
                        cmd_head = cmd_head[:-1]
                    if cmd_head:
                        pwsh_prefix = cmd_head
                    break
            for ps1_target in ps1_targets:
                cmds.append(
                    {
                        "name": f"pwsh_test_{Path(ps1_target).stem}",
                        "argv": [*pwsh_prefix, ps1_target],
                    }
                )

        if js_targets:
            js_runner = _detect_js_runner(repo, profile)
            if js_runner is None:
                return {
                    "schema_version": 1,
                    "repo": str(repo),
                    "tier": "T6",
                    "level": "L2",
                    "selected_tests": sorted(selected),
                    "commands": commands_cfg.get("full_regression", []),
                    "fallback_triggered": True,
                    "reasons": [
                        *reasons,
                        "No JS/TS test runner configured or detected; conservative fallback to T6 full regression.",
                    ],
                    "has_profile": prof_path.is_file(),
                }
            cmds.append({"name": "js_selected", "argv": [*js_runner, *js_targets]})

        if go_pkgs:
            cmds.append({"name": "go_test_selected", "argv": ["go", "test", *go_pkgs]})

    if not cmds:
        return {
            "schema_version": 1,
            "repo": str(repo),
            "tier": "T6",
            "level": "L2",
            "selected_tests": sorted(selected),
            "commands": commands_cfg.get("full_regression", []),
            "fallback_triggered": True,
            "reasons": [
                *reasons,
                "No runnable command generated for selected targets; conservative fallback to T6 full regression.",
            ],
            "has_profile": prof_path.is_file(),
        }

    return {
        "schema_version": 1,
        "repo": str(repo),
        "tier": tier,
        "level": level,
        "selected_tests": sorted(selected),
        "commands": cmds,
        "fallback_triggered": False,
        "reasons": reasons,
        "has_profile": prof_path.is_file(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--profile", type=Path, default=None)
    parser.add_argument(
        "--changed", nargs="*", default=None, help="Explicit changed relative paths"
    )
    parser.add_argument("--git-diff", action="store_true", help="Read changed files from git diff")
    parser.add_argument("--base", default=None, help="Optional git base ref for --git-diff")
    parser.add_argument("--unknown-impact", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Plan only (default behavior)")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        if args.changed is not None:
            changed = args.changed
        elif args.git_diff:
            changed = _changed_from_git(args.repo, args.base)
        else:
            changed = []
        plan = select_tests(
            args.repo,
            changed,
            profile_path=args.profile,
            unknown_impact=args.unknown_impact,
        )
    except (RuntimeError, ValueError, TypeError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 2
    payload = json.dumps(plan, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
