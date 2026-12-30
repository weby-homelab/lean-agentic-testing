#!/usr/bin/env python3
"""Compare baseline vs after profiling JSON runs with environment, parity, & category checks."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

VALID_CATEGORIES = (
    "same_suite_speedup",
    "selective_execution",
    "redundant_run_reduction",
    "stage_shift",
    "total_regression",
)


def compare_runs(
    before: dict[str, Any],
    after: dict[str, Any],
    *,
    category: str = "same_suite_speedup",
    min_samples: int = 5,
) -> dict[str, Any]:
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid category {category!r}; expected one of {VALID_CATEGORIES}")
    if min_samples < 1:
        raise ValueError(f"min_samples must be >= 1, got {min_samples}")

    warnings: list[str] = []
    b_env = before.get("environment") or {}
    a_env = after.get("environment") or {}
    comparable = True
    env_diffs: list[str] = []
    for key in ("os", "cpu_count", "python_version", "lock_hashes"):
        if b_env.get(key) != a_env.get(key):
            comparable = False
            env_diffs.append(f"{key}: before={b_env.get(key)!r} vs after={a_env.get(key)!r}")
    if not comparable:
        warnings.append("Environments differ; treat percentage changes with caution.")

    b_runs = int(before.get("runs") or 0)
    a_runs = int(after.get("runs") or 0)
    sufficient_samples = b_runs >= min_samples and a_runs >= min_samples
    if not sufficient_samples:
        warnings.append(
            f"Insufficient samples (before={b_runs}, after={a_runs}, recommended>={min_samples})."
        )

    b_exit = list(before.get("exit_codes") or [])
    a_exit = list(after.get("exit_codes") or [])
    parity_ok = not any(c != 0 for c in b_exit) and not any(c != 0 for c in a_exit)

    b_med = (before.get("metrics") or {}).get("median_s")
    a_med = (after.get("metrics") or {}).get("median_s")
    if b_med is None or a_med is None or b_med <= 0:
        return {
            "status": "insufficient_data",
            "category": category,
            "comparable": comparable,
            "parity_ok": parity_ok,
            "env_diffs": env_diffs,
            "sufficient_samples": sufficient_samples,
            "before_median_s": b_med,
            "after_median_s": a_med,
            "delta_s": None,
            "reduction_pct": None,
            "speedup": None,
            "warnings": [
                *warnings,
                "Missing or non-positive baseline median_s; percentages omitted.",
            ],
        }

    if not parity_ok:
        return {
            "status": "parity_mismatch",
            "name_before": before.get("name"),
            "name_after": after.get("name"),
            "category": category,
            "comparable": comparable,
            "parity_ok": False,
            "env_diffs": env_diffs,
            "sufficient_samples": sufficient_samples,
            "before_runs": b_runs,
            "after_runs": a_runs,
            "before_exit_codes": b_exit,
            "after_exit_codes": a_exit,
            "before_median_s": b_med,
            "after_median_s": a_med,
            "delta_s": None,
            "reduction_pct": None,
            "speedup": None,
            "warnings": [
                *warnings,
                "One or more runs exited non-zero; parity mismatch blocks speedup calculation.",
            ],
        }

    delta_s = round(a_med - b_med, 4)
    reduction_pct = round(((b_med - a_med) / b_med) * 100.0, 2)
    speedup = round(b_med / a_med, 3) if a_med > 0 else None

    return {
        "status": "ok",
        "name_before": before.get("name"),
        "name_after": after.get("name"),
        "category": category,
        "comparable": comparable,
        "parity_ok": True,
        "env_diffs": env_diffs,
        "sufficient_samples": sufficient_samples,
        "before_runs": b_runs,
        "after_runs": a_runs,
        "before_median_s": b_med,
        "after_median_s": a_med,
        "delta_s": delta_s,
        "reduction_pct": reduction_pct,
        "speedup": speedup,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--category", default="same_suite_speedup", choices=VALID_CATEGORIES)
    parser.add_argument("--min-samples", type=int, default=5)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        before = json.loads(args.before.read_text(encoding="utf-8"))
        after = json.loads(args.after.read_text(encoding="utf-8"))
        result = compare_runs(before, after, category=args.category, min_samples=args.min_samples)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 2
    payload = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
