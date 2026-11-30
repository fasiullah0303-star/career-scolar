"""Run every PRAC1 experiment, then build the results tables and figures.

    python run_experiments.py --quick        # 1. check everything works (a few minutes)
    python run_experiments.py                # 2. the real experiments E0-E5
    python run_experiments.py --runs E0 E4   #    or only some of them

Each run starts in its own Python process, so one failed run cannot affect
the others and every federated run gets a fresh simulation runtime.
Quick-mode results go to results_quick/, so they never mix with real results.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from prac1.compare import make_report
from prac1.config import EXPERIMENTS

PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", nargs="+", default=[e.run_id for e in EXPERIMENTS],
                        help="which experiments to run (default: E0 E1 E2 E3 E4 E5)")
    parser.add_argument("--quick", action="store_true",
                        help="tiny budget to test the pipeline (results are NOT meaningful)")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-dir", default=None,
                        help="default: results/ (or results_quick/ with --quick)")
    parser.add_argument("--num-workers", type=int, default=2,
                        help="data-loading workers for the centralized run (use 0 on Windows)")
    args = parser.parse_args()

    data_dir = (PROJECT_ROOT / args.data_dir).resolve()
    results_dir = (PROJECT_ROOT / (args.results_dir or ("results_quick" if args.quick else "results"))).resolve()
    results_dir.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(p for p in [str(PROJECT_ROOT), env.get("PYTHONPATH", "")] if p)

    known = {e.run_id: e for e in EXPERIMENTS}
    failed = []
    for run_id in args.runs:
        exp = known[run_id]
        module = "prac1.centralized" if exp.approach == "centralized" else "prac1.federated"
        cmd = [sys.executable, "-m", module, "--data-dir", str(data_dir),
               "--results-dir", str(results_dir)]
        if exp.approach == "federated":
            cmd += ["--run", run_id]
        else:
            cmd += ["--num-workers", str(args.num_workers)]
        if args.quick:
            cmd.append("--quick")

        print(f"\n{'=' * 70}\n{run_id}: {exp.purpose}\n{'=' * 70}", flush=True)
        t0 = time.perf_counter()
        status = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env).returncode
        minutes = (time.perf_counter() - t0) / 60
        if status == 0:
            print(f"{run_id} finished in {minutes:.1f} min", flush=True)
        else:
            print(f"{run_id} FAILED (exit code {status}) after {minutes:.1f} min", flush=True)
            failed.append(run_id)

    print(f"\n{'=' * 70}\nBuilding tables and figures\n{'=' * 70}")
    make_report(results_dir)
    if failed:
        print(f"\nThese runs failed: {', '.join(failed)}. Scroll up for their errors.")
        sys.exit(1)


if __name__ == "__main__":
    main()
