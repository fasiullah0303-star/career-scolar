"""Turn the saved run results into the tables and figures for the report.

Reads results/E*.json and results/partitions/*.json and writes:
  results/summary.csv            one row per run (for spreadsheets)
  results/summary.md             the same table + an automatic hypothesis check
  results/fig_accuracy.png       test accuracy vs. passes over the data
  results/fig_communication.png  data moved over the network per run
  results/fig_training_time.png  training time per run
  results/fig_partitions.png     class mix of every client, per data split

Needs only numpy and matplotlib, so it also runs on a laptop without PyTorch.
    python -m prac1.compare --results-dir results
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files; no screen needed
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RUN_COLORS = {"E0": "#1b1b1b", "E1": "#0072B2", "E2": "#56B4E9", "E3": "#E69F00",
              "E4": "#D55E00", "E5": "#009E73"}  # colour-blind-safe (Okabe-Ito)
CLASS_NAMES = ["airplane", "automobile", "bird", "cat", "deer",
               "dog", "frog", "horse", "ship", "truck"]


def load_runs(results_dir: Path) -> list[dict]:
    runs = []
    for path in sorted(results_dir.glob("E*.json")):
        run = json.loads(path.read_text())
        run["_id"] = run["experiment"]["run_id"]
        runs.append(run)
    return runs


def summary_rows(runs: list[dict]) -> list[dict]:
    baseline = next((r for r in runs if r["_id"] == "E0"), None)
    base_acc = baseline["totals"]["final_test_accuracy"] if baseline else None
    rows = []
    for r in runs:
        exp, tot = r["experiment"], r["totals"]
        raw = tot.get("raw_data_upload_bytes_equivalent", tot["comm_bytes"])
        rows.append({
            "Run": r["_id"],
            "Approach": exp["approach"].capitalize(),
            "Clients": exp["num_clients"] if exp["approach"] == "federated" else "1 cloud server",
            "Data partition": {"iid": "IID", "pooled": "All data pooled"}.get(
                exp["partition"], f"Dirichlet α={exp['alpha']}"),
            "Strategy": {"fedavg": "FedAvg", "sgd": "SGD"}.get(
                exp["strategy"], f"FedProx (μ={exp['proximal_mu']})"),
            "Final accuracy (%)": round(100 * tot["final_test_accuracy"], 2),
            "Best accuracy (%)": round(100 * tot["best_test_accuracy"], 2),
            "Gap to centralized (pp)": (round(100 * (tot["final_test_accuracy"] - base_acc), 2)
                                        if base_acc is not None else ""),
            "Training time (s)": round(tot["train_time_s"], 1),
            "Parallel-device estimate (s)": (round(tot["parallel_estimate_s"], 1)
                                             if "parallel_estimate_s" in tot else ""),
            "Data moved (MB)": round(tot["comm_bytes"] / 1e6, 1),
            "Data moved vs. raw upload": round(tot["comm_bytes"] / raw, 2) if raw else "",
            "Stability (std of acc. change, pp)": round(stability(r), 2),
        })
    return rows


def stability(run: dict) -> float:
    """Std. dev. of the round-to-round change in test accuracy over the second half
    of training, in percentage points. Higher = a jumpier, less stable model."""
    acc = np.array([h["test_accuracy"] for h in run["history"]]) * 100
    if len(acc) < 4:
        return 0.0
    second_half = acc[len(acc) // 2:]
    return float(np.std(np.diff(second_half)))


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def hypothesis_check(runs: list[dict]) -> list[str]:
    """Automatic first look at H1-H4. Interpret it yourself in the report."""
    by_id = {r["_id"]: r for r in runs}

    def acc(i):
        return 100 * by_id[i]["totals"]["final_test_accuracy"]

    lines = []
    if {"E0", "E1"} <= by_id.keys():
        gap = acc("E0") - acc("E1")
        lines.append(f"- **H1** (IID FedAvg within 5 pp of centralized): gap = {gap:.2f} pp -> "
                     f"{'supported' if gap <= 5 else 'not supported'}.")
    if {"E1", "E3", "E4"} <= by_id.keys():
        a = [acc(i) for i in ("E1", "E3", "E4")]
        s = [stability(by_id[i]) for i in ("E1", "E3", "E4")]
        falls = a[0] > a[1] > a[2]
        lines.append(f"- **H2** (accuracy falls as heterogeneity grows): IID {a[0]:.2f}% -> "
                     f"α=0.5 {a[1]:.2f}% -> α=0.1 {a[2]:.2f}% "
                     f"({'falls at each step' if falls else 'does not fall at every step'}); "
                     f"stability {s[0]:.2f} / {s[1]:.2f} / {s[2]:.2f} pp.")
    if {"E4", "E5"} <= by_id.keys():
        diff = acc("E5") - acc("E4")
        lines.append(f"- **H3** (FedProx beats FedAvg at α=0.1): {diff:+.2f} pp -> "
                     f"{'supported' if diff > 0 else 'not supported'}. Differences under ~1 pp "
                     f"may be noise from a single seed.")
    fl = [r for r in runs if r["experiment"]["approach"] == "federated"]
    if fl:
        parts = []
        for r in fl:
            tot = r["totals"]
            raw = tot["raw_data_upload_bytes_equivalent"]
            parts.append(f"{r['_id']} {tot['comm_bytes'] / 1e6:.1f} MB "
                         f"({tot['comm_bytes'] / raw:.2f}x raw upload)")
        lines.append("- **H4** (FL communication vs. one-off raw-data upload): " + "; ".join(parts) + ".")
    return lines


def write_markdown(rows: list[dict], runs: list[dict], path: Path) -> None:
    headers = list(rows[0].keys())
    out = ["# PRAC1 results summary", ""]
    if any(r.get("quick") for r in runs):
        out += ["> **QUICK MODE RESULTS: pipeline check only. Do not use these numbers in the report.**", ""]
    out += ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    out += ["", "## Automatic hypothesis check", ""] + hypothesis_check(runs)
    env = runs[0].get("environment", {})
    out += ["", "## Hardware and software (state this in the report)", "",
            f"- Python {env.get('python')}, PyTorch {env.get('torch')}, Flower {env.get('flwr')}, "
            f"Ray {env.get('ray')}",
            f"- {env.get('cpu_count')} CPU cores; GPU: {env.get('gpu') or 'none'}",
            f"- Platform: {env.get('platform')}", ""]
    path.write_text("\n".join(out), encoding="utf-8")


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


def plot_accuracy(runs: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for r in runs:
        x = [h["data_passes"] for h in r["history"]]
        y = [100 * h["test_accuracy"] for h in r["history"]]
        dashed = r["_id"] == "E0"
        ax.plot(x, y, label=r["label"], color=RUN_COLORS.get(r["_id"]),
                linestyle="--" if dashed else "-", linewidth=2 if r["_id"] in ("E0", "E4", "E5") else 1.5)
    _style(ax, "Test accuracy vs. training passes over the data",
           "Passes over the training data (epochs; FL: rounds × local epochs)", "Test accuracy (%)")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_communication(runs: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ids = [r["_id"] for r in runs]
    mb = [r["totals"]["comm_bytes"] / 1e6 for r in runs]
    colors = [RUN_COLORS.get(i) for i in ids]
    bars = ax.bar(ids, mb, color=colors)
    for bar, value in zip(bars, mb):
        ax.annotate(f"{value:.0f} MB", (bar.get_x() + bar.get_width() / 2, value),
                    ha="center", va="bottom", fontsize=9, xytext=(0, 3), textcoords="offset points")
    raw = next((r["totals"].get("raw_data_upload_bytes_equivalent") for r in runs
                if r["experiment"]["approach"] == "federated"), None)
    if raw:
        ax.axhline(raw / 1e6, color="#1b1b1b", linestyle=":", linewidth=1,
                   label=f"One-off raw-data upload for centralized training ({raw / 1e6:.0f} MB)")
        ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.0))
        ax.set_ylim(top=max(mb) * 1.22)   # headroom so the legend clears the bars
    _style(ax, "Data moved over the network per run",
           "Run (E0 = raw images uploaded once; E1-E5 = model weights, all rounds)", "Megabytes (MB)")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_training_time(runs: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ids = [r["_id"] for r in runs]
    measured = [r["totals"]["train_time_s"] / 60 for r in runs]
    parallel = [r["totals"].get("parallel_estimate_s", r["totals"]["train_time_s"]) / 60 for r in runs]
    x = np.arange(len(ids))
    ax.bar(x - 0.2, measured, width=0.4, label="Measured on this machine",
           color=[RUN_COLORS.get(i) for i in ids])
    ax.bar(x + 0.2, parallel, width=0.4, label="Estimate if each client had its own device",
           color=[RUN_COLORS.get(i) for i in ids], alpha=0.45)
    ax.set_xticks(x, ids)
    _style(ax, "Training time per run", "Run", "Minutes")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_partitions(results_dir: Path, path: Path) -> bool:
    files = sorted((results_dir / "partitions").glob("*.json"))
    infos = [json.loads(f.read_text()) for f in files]
    infos = [i for i in infos if i["num_clients"] == 10] or infos   # the 10-client splits
    if not infos:
        return False
    order = {"iid": 0, "dirichlet": 1}
    infos.sort(key=lambda i: (order.get(i["partition"], 2), -(i["alpha"] or 0)))
    fig, axes = plt.subplots(1, len(infos), figsize=(4 * len(infos), 4), sharey=True)
    axes = np.atleast_1d(axes)
    cmap = plt.get_cmap("tab10")
    for ax, info in zip(axes, infos):
        counts = np.array(info["class_counts"], dtype=float)
        shares = counts / counts.sum(axis=1, keepdims=True)
        bottom = np.zeros(len(shares))
        for c in range(shares.shape[1]):
            ax.bar(np.arange(len(shares)), shares[:, c], bottom=bottom, color=cmap(c),
                   label=CLASS_NAMES[c] if c < len(CLASS_NAMES) else str(c))
            bottom += shares[:, c]
        title = "IID" if info["partition"] == "iid" else f"Dirichlet α = {info['alpha']}"
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Client")
        ax.set_xticks(np.arange(len(shares)))
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Share of the client's images")
    axes[-1].legend(fontsize=7, frameon=False, bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.suptitle("Class mix of each client's data", x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return True


def make_report(results_dir: str | Path) -> None:
    results_dir = Path(results_dir)
    runs = load_runs(results_dir)
    if not runs:
        print(f"No results found in {results_dir}. Run the experiments first.")
        return
    rows = summary_rows(runs)
    write_csv(rows, results_dir / "summary.csv")
    write_markdown(rows, runs, results_dir / "summary.md")
    plot_accuracy(runs, results_dir / "fig_accuracy.png")
    plot_communication(runs, results_dir / "fig_communication.png")
    plot_training_time(runs, results_dir / "fig_training_time.png")
    plot_partitions(results_dir, results_dir / "fig_partitions.png")
    print(f"Wrote summary.csv, summary.md and figures to {results_dir}")
    print((results_dir / "summary.md").read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results-dir", default="results")
    args = parser.parse_args(argv)
    make_report(args.results_dir)


if __name__ == "__main__":
    main()
