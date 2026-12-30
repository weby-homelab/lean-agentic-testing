#!/usr/bin/env python3
"""Profile a structured test command across repeated runs without fabricating metrics."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

_TIME_RE = re.compile(
    r"__LAT_TIME__\s+real=([\d.]+)\s+user=([\d.]+)\s+sys=([\d.]+)\s+maxrss_kb=(\d+)"
)
_PYTEST_DUR_RE = re.compile(r"^\s*([\d.]+)s\s+(setup|call|teardown)\s+(.+?)\s*$", re.MULTILINE)
_CARGO_RESULT_RE = re.compile(
    r"test result:\s+\w+\.\s+(\d+)\s+passed;\s+(\d+)\s+failed;\s+(\d+)\s+ignored;.*?finished in\s+([\d.]+)s"
)


def _resolve_executable(cmd0: str, cwd: Path) -> str:
    candidate = Path(cmd0)
    if candidate.is_absolute():
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
        if os.name == "nt":
            found = shutil.which(str(candidate))
            if found:
                return found
        raise FileNotFoundError(f"Executable not found or not executable: {cmd0}")
    if "/" in cmd0 or "\\" in cmd0:
        rel = (cwd / candidate).resolve()
        if rel.is_file() and os.access(rel, os.X_OK):
            return str(rel)
        if os.name == "nt":
            found = shutil.which(str(rel))
            if found:
                return found
        raise FileNotFoundError(f"Executable not found or not executable: {rel}")
    found = shutil.which(cmd0)
    if found is None:
        raise FileNotFoundError(f"Executable not found on PATH: {cmd0}")
    return found


def _is_gnu_time(time_bin: str) -> bool:
    """Return True only if time_bin is GNU time (supports -f format string)."""
    try:
        res = subprocess.run(  # noqa: S603
            [time_bin, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    output = f"{res.stdout}\n{res.stderr}"
    return "GNU" in output


def _parse_junit(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    root = ET.parse(path).getroot()  # noqa: S314
    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0, "time_s": 0.0}
    suites = list(root.iter("testsuite")) if root.tag != "testsuite" else [root]
    for suite in suites:
        for key in ("tests", "failures", "errors", "skipped"):
            totals[key] += int(suite.attrib.get(key, "0"))
        totals["time_s"] += float(suite.attrib.get("time", "0"))
    totals["time_s"] = round(totals["time_s"], 4)
    return totals


def _parse_pytest_durations(stdout: str) -> dict[str, Any] | None:
    rows = _PYTEST_DUR_RE.findall(stdout)
    if not rows:
        return None
    phase_totals = {"setup": 0.0, "call": 0.0, "teardown": 0.0}
    entries: list[dict[str, Any]] = []
    for dur_s, phase, nodeid in rows:
        val = float(dur_s)
        phase_totals[phase] = round(phase_totals[phase] + val, 4)
        entries.append({"duration_s": val, "phase": phase, "nodeid": nodeid})
    return {
        "phase_totals_observed_s": phase_totals,
        "count_parsed": len(entries),
        "top_entries": sorted(entries, key=lambda x: -x["duration_s"])[:20],
    }


def _parse_cargo_totals(text: str) -> dict[str, Any] | None:
    matches = _CARGO_RESULT_RE.findall(text)
    if not matches:
        return None
    return {
        "passed": sum(int(m[0]) for m in matches),
        "failed": sum(int(m[1]) for m in matches),
        "ignored": sum(int(m[2]) for m in matches),
        "reported_exec_s": round(sum(float(m[3]) for m in matches), 4),
        "binaries": len(matches),
    }


def _lock_hashes(cwd: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for name in (
        "uv.lock",
        "Cargo.lock",
        "package-lock.json",
        "pnpm-lock.yaml",
        "yarn.lock",
        "go.sum",
    ):
        p = cwd / name
        if p.is_file():
            hashes[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def _percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    idx = min(len(s) - 1, int(pct * (len(s) - 1)))
    return round(s[idx], 4)


def profile_command(
    name: str,
    argv: list[str],
    *,
    cwd: Path,
    runs: int = 1,
    timeout_s: int = 600,
    junit_path: Path | None = None,
    category: str = "measurement",
) -> dict[str, Any]:
    if not argv:
        raise ValueError("Command argv must not be empty")
    if runs < 1:
        raise ValueError("runs must be >= 1")
    resolved = _resolve_executable(argv[0], cwd)
    safe_argv = [resolved, *argv[1:]]
    time_bin = shutil.which("/usr/bin/time") or shutil.which("time")
    use_gnu_time = bool(
        time_bin
        and Path(time_bin).name.lower() == "time"
        and Path(time_bin).is_file()
        and _is_gnu_time(time_bin)
    )

    samples: list[dict[str, Any]] = []
    last_stdout = ""
    last_stderr = ""
    for i in range(runs):
        cmd = (
            [time_bin, "-f", "__LAT_TIME__ real=%e user=%U sys=%S maxrss_kb=%M", *safe_argv]
            if use_gnu_time and time_bin
            else safe_argv
        )
        t0 = time.monotonic()
        proc = subprocess.run(  # noqa: S603
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=False,
        )
        wall_s = round(time.monotonic() - t0, 4)
        user_s = sys_s = maxrss_kb = None
        if use_gnu_time:
            m = _TIME_RE.search(proc.stderr)
            if m:
                user_s = float(m.group(2))
                sys_s = float(m.group(3))
                maxrss_kb = int(m.group(4))
        samples.append(
            {
                "run": i + 1,
                "exit_code": proc.returncode,
                "wall_s": wall_s,
                "user_s": user_s,
                "sys_s": sys_s,
                "maxrss_kb": maxrss_kb,
            }
        )
        last_stdout = proc.stdout
        last_stderr = proc.stderr

    walls = [s["wall_s"] for s in samples]
    users = [s["user_s"] for s in samples if s["user_s"] is not None]
    syss = [s["sys_s"] for s in samples if s["sys_s"] is not None]
    rsss = [s["maxrss_kb"] for s in samples if s["maxrss_kb"] is not None]

    return {
        "schema_version": 1,
        "name": name,
        "category": category,
        "captured_at": datetime.now(UTC).isoformat(),
        "command": argv,
        "cwd": str(cwd.resolve()),
        "runs": runs,
        "gnu_time_used": use_gnu_time,
        "environment": {
            "os": platform.platform(),
            "cpu_count": os.cpu_count(),
            "python_version": platform.python_version(),
            "lock_hashes": _lock_hashes(cwd),
        },
        "exit_codes": [s["exit_code"] for s in samples],
        "metrics": {
            "median_s": round(statistics.median(walls), 4),
            "min_s": round(min(walls), 4),
            "max_s": round(max(walls), 4),
            "stdev_s": round(statistics.stdev(walls), 4) if len(walls) > 1 else 0.0,
            "p90_s": _percentile(walls, 0.9),
            "median_user_s": round(statistics.median(users), 4) if users else None,
            "median_sys_s": round(statistics.median(syss), 4) if syss else None,
            "median_maxrss_kb": int(statistics.median(rsss)) if rsss else None,
        },
        "pytest_durations": _parse_pytest_durations(last_stdout),
        "cargo_totals": _parse_cargo_totals(last_stdout + "\n" + last_stderr),
        "junit_totals": _parse_junit(junit_path) if junit_path else None,
        "samples": samples,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True)
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--junit", type=Path, default=None)
    parser.add_argument("--category", default="measurement")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("cmd", nargs=argparse.REMAINDER, help="Command after --")
    args = parser.parse_args(argv)
    cmd = list(args.cmd)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        parser.error("Provide command after --")
    try:
        report = profile_command(
            args.name,
            cmd,
            cwd=args.cwd,
            runs=args.runs,
            timeout_s=args.timeout,
            junit_path=args.junit,
            category=args.category,
        )
    except (FileNotFoundError, ValueError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 2
    payload = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0 if all(code == 0 for code in report["exit_codes"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
