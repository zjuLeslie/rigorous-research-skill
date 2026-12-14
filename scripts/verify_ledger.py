#!/usr/bin/env python3
"""Zero-dependency audit & paired-statistics verifier for research ledgers.

Reads `<runs_dir>/<run_name>/manifest.json` and `ledger.jsonl`, verifies strict
protocol hash parity across methods, flags dev/blind leakage, and computes:
  - L2 interception F1 (if TP/FP/FN fields are populated)
  - L3 success rate, 95% Bootstrap CI, Delta Wins, Regressions, Exact McNemar p
  - L4 same-input Paired Ratios (geometric mean) for steps, tokens, and latency
"""

from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path
from typing import Any


def load_id_set(path: Path | None) -> set[str]:
    if path is None or not path.exists():
        return set()
    ids: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            ids.add(stripped)
    return ids


def exact_mcnemar_pvalue(b: int, c: int) -> float:
    """Two-sided exact binomial McNemar p-value for discordant pairs (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def bootstrap_rate_ci(
    outcomes: list[int], n_boot: int = 2000, seed: int = 42
) -> tuple[float, float]:
    """95% percentile bootstrap confidence interval for binary task outcomes."""
    n = len(outcomes)
    if n == 0:
        return (0.0, 0.0)
    rng = random.Random(seed)
    means: list[float] = []
    for _ in range(n_boot):
        s = sum(outcomes[rng.randrange(n)] for _ in range(n))
        means.append(s / n)
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[min(n_boot - 1, int(0.975 * n_boot))]
    return (lo, hi)


def geometric_mean_paired_ratio(
    method_vals: dict[str, float],
    base_vals: dict[str, float],
    task_ids: list[str],
    eps: float = 1e-9,
) -> float | None:
    logs: list[float] = []
    for tid in task_ids:
        m = method_vals.get(tid, 0.0)
        b = base_vals.get(tid, 0.0)
        if m > eps and b > eps:
            logs.append(math.log(m / b))
    if not logs:
        return None
    return math.exp(sum(logs) / len(logs))


def load_run(run_dir: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    manifest_path = run_dir / "manifest.json"
    ledger_path = run_dir / "ledger.jsonl"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries: dict[str, dict[str, Any]] = {}
    for line_no, line in enumerate(
        ledger_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        stripped = line.strip()
        if not stripped:
            continue
        row = json.loads(stripped)
        tid = str(row["task_id"])
        if tid in entries:
            raise ValueError(f"Duplicate task_id {tid!r} at {ledger_path}:{line_no}")
        entries[tid] = row
    return manifest, entries


def compute_f1(entries: list[dict[str, Any]]) -> float | None:
    tp = sum(int(e.get("tp_interceptions", 0)) for e in entries)
    fp = sum(int(e.get("fp_interceptions", 0)) for e in entries)
    fn = sum(int(e.get("fn_interceptions", 0)) for e in entries)
    if tp + fp + fn == 0:
        return None
    denom = 2 * tp + fp + fn
    return (2 * tp / denom) if denom > 0 else 0.0


def audit_runs(
    runs_dir: Path,
    baseline_name: str,
    dev_ids: set[str],
    exclude_dev: bool,
) -> tuple[str, bool]:
    run_dirs = sorted(
        p for p in runs_dir.iterdir()
        if p.is_dir() and (p / "manifest.json").exists() and (p / "ledger.jsonl").exists()
    )
    if not run_dirs:
        raise SystemExit(f"No valid run directories found in {runs_dir}")

    manifests: dict[str, dict[str, Any]] = {}
    ledgers: dict[str, dict[str, dict[str, Any]]] = {}
    for rdir in run_dirs:
        manifest, entries = load_run(rdir)
        method = str(manifest.get("method", rdir.name))
        manifests[method] = manifest
        ledgers[method] = entries

    if baseline_name not in manifests:
        raise SystemExit(
            f"Baseline {baseline_name!r} not found. Available methods: {sorted(manifests)}"
        )

    # 1. Hash parity audit
    parity_fields = [
        "eval_code_sha256",
        "task_list_sha256",
        "model_identifier",
        "weight_sha256",
    ]
    audit_warnings: list[str] = []
    hash_ok = True
    for field in parity_fields:
        values = {m: manifests[m].get(field, "") for m in manifests}
        unique = set(values.values())
        if len(unique) > 1:
            hash_ok = False
            audit_warnings.append(f"MISMATCH in `{field}`: {values}")

    # 2. Task alignment & dev leakage check
    base_tasks = set(ledgers[baseline_name].keys())
    common_tasks = set(base_tasks)
    for m, entries in ledgers.items():
        tset = set(entries.keys())
        if tset != base_tasks:
            hash_ok = False
            audit_warnings.append(
                f"Task set mismatch for `{m}`: "
                f"missing={len(base_tasks - tset)}, extra={len(tset - base_tasks)}"
            )
        common_tasks &= tset

    overlap_dev = common_tasks & dev_ids
    if overlap_dev and not exclude_dev:
        audit_warnings.append(
            f"DEV LEAKAGE WARNING: {len(overlap_dev)} tasks overlap with dev_ids "
            "(rerun with `--exclude-dev` to report pure blind metrics)."
        )

    eval_tasks = sorted(common_tasks - dev_ids if exclude_dev else common_tasks)
    if not eval_tasks:
        raise SystemExit("No tasks left to evaluate after filtering.")

    base_entries = ledgers[baseline_name]
    base_steps = {t: float(base_entries[t].get("env_steps", 0)) for t in eval_tasks}
    base_tokens = {
        t: float(
            base_entries[t].get("prompt_tokens", 0)
            + base_entries[t].get("completion_tokens", 0)
        )
        for t in eval_tasks
    }
    base_latency = {
        t: float(base_entries[t].get("wall_clock_sec", 0.0)) for t in eval_tasks
    }

    lines: list[str] = [
        "# Paired Experiment Audit Report",
        "",
        f"- **Runs audited**: {len(manifests)}",
        f"- **Baseline**: `{baseline_name}`",
        f"- **Evaluated independent tasks**: {len(eval_tasks)}"
        + (f" (`--exclude-dev` removed {len(overlap_dev)} dev tasks)" if exclude_dev else ""),
        f"- **Hash & Task Parity**: {'PASS' if hash_ok else 'FAIL'}",
        "",
    ]

    if audit_warnings:
        lines.append("## Audit Warnings")
        for w in audit_warnings:
            lines.append(f"- {w}")
        lines.append("")

    lines.extend(
        [
            "## L2–L4 Paired Comparison Table",
            "",
            "| Method | L2 F1 | L3 Success (95% CI) | ΔWins (Reg) | McNemar p | Steps | Aux | Rej | Step Ratio | Token Ratio | Latency Ratio |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )

    ordered_methods = [baseline_name] + sorted(
        m for m in manifests if m != baseline_name
    )

    for method in ordered_methods:
        entries_map = ledgers[method]
        rows = [entries_map[t] for t in eval_tasks]
        outcomes = [1 if r.get("success") else 0 for r in rows]
        wins = sum(outcomes)
        rate = wins / len(eval_tasks)
        ci_lo, ci_hi = bootstrap_rate_ci(outcomes)

        f1 = compute_f1(rows)
        f1_str = f"{f1:.3f}" if f1 is not None else "-"

        # Discordant pairs relative to baseline
        gained = sum(
            1 for t in eval_tasks
            if entries_map[t].get("success") and not base_entries[t].get("success")
        )
        lost = sum(
            1 for t in eval_tasks
            if not entries_map[t].get("success") and base_entries[t].get("success")
        )
        delta_wins = gained - lost
        pval = exact_mcnemar_pvalue(gained, lost) if method != baseline_name else 1.0
        p_str = "-" if method == baseline_name else f"{pval:.4f}"
        delta_str = "+0 (0)" if method == baseline_name else f"{delta_wins:+d} ({lost})"

        tot_steps = sum(int(r.get("env_steps", 0)) for r in rows)
        tot_aux = sum(int(r.get("aux_steps", 0)) for r in rows)
        tot_rej = sum(int(r.get("rejected_steps", 0)) for r in rows)

        m_steps = {t: float(entries_map[t].get("env_steps", 0)) for t in eval_tasks}
        m_tokens = {
            t: float(
                entries_map[t].get("prompt_tokens", 0)
                + entries_map[t].get("completion_tokens", 0)
            )
            for t in eval_tasks
        }
        m_latency = {
            t: float(entries_map[t].get("wall_clock_sec", 0.0)) for t in eval_tasks
        }

        sr = geometric_mean_paired_ratio(m_steps, base_steps, eval_tasks)
        tr = geometric_mean_paired_ratio(m_tokens, base_tokens, eval_tasks)
        lr = geometric_mean_paired_ratio(m_latency, base_latency, eval_tasks)

        fmt = lambda x: f"{x:.2f}x" if x is not None else "-"
        lines.append(
            f"| `{method}` | {f1_str} | "
            f"{wins}/{len(eval_tasks)} ({rate*100:.1f}%, [{ci_lo*100:.1f}%, {ci_hi*100:.1f}%]) | "
            f"{delta_str} | {p_str} | {tot_steps} | {tot_aux} | {tot_rej} | "
            f"{fmt(sr)} | {fmt(tr)} | {fmt(lr)} |"
        )

    lines.append("")
    return "\n".join(lines), hash_ok


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit manifest hashes and compute L2-L4 paired statistics."
    )
    parser.add_argument("--runs-dir", type=Path, required=True)
    parser.add_argument("--baseline", type=str, default="reactive")
    parser.add_argument("--dev-ids", type=Path, default=None)
    parser.add_argument(
        "--exclude-dev",
        action="store_true",
        help="Exclude dev_ids to report pure blind evaluation metrics",
    )
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with non-zero status if hash/task parity fails",
    )
    args = parser.parse_args()

    dev_ids = load_id_set(args.dev_ids)
    report, hash_ok = audit_runs(
        runs_dir=args.runs_dir,
        baseline_name=args.baseline,
        dev_ids=dev_ids,
        exclude_dev=args.exclude_dev,
    )
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"Wrote audit report to {args.output}")
    else:
        print(report)

    if args.strict and not hash_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
