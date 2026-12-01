from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METHODS = ["exact", "randomized_color_coding", "adaptive_randomized"]
LABELS = {
    "exact": "Exact",
    "randomized_color_coding": "Randomized color-coding",
    "adaptive_randomized": "Adaptive randomized",
}


def load_results(path="results.json"):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Results file not found: {path}")
    return json.loads(p.read_text(encoding="utf-8"))


def _mean(values):
    return sum(values) / len(values) if values else 0.0


def _by_size(results, metric, graph_model="erdos_renyi"):
    grouped = defaultdict(list)
    for row in results:
        if row["graph_model"] != graph_model:
            continue
        grouped[(row["graph_size"], row["method"])].append(float(row[metric]))

    sizes = sorted({size for size, _ in grouped})
    output = {
        method: [_mean(grouped[(size, method)]) for size in sizes]
        for method in METHODS
    }
    return sizes, output


def _line_plot(results, metric, ylabel, title, filename, log_y=False):
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    sizes, values = _by_size(results, metric)
    for method in METHODS:
        ax.plot(sizes, values[method], marker="o", label=LABELS[method])
    ax.set_title(title)
    ax.set_xlabel("Graph size (vertices)")
    ax.set_ylabel(ylabel)
    if log_y:
        ax.set_yscale("log")
    if metric in {"recall", "precision", "planted_recall"}:
        ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)
    print(f"Saved {filename}")


def plot_all(results):
    _line_plot(
        results,
        "time_sec",
        "Mean runtime (seconds)",
        "Runtime vs graph size",
        "runtime_by_size.png",
        log_y=True,
    )
    _line_plot(
        results,
        "candidates_examined",
        "Mean candidate assignments examined",
        "Search work vs graph size",
        "candidates_by_size.png",
        log_y=True,
    )
    _line_plot(
        results,
        "recall",
        "Mean recall",
        "Pattern recall vs graph size",
        "recall_by_size.png",
    )
    _line_plot(
        results,
        "planted_recall",
        "Mean planted-pattern recall",
        "Planted-pattern recovery vs graph size",
        "planted_recall_by_size.png",
    )
    _line_plot(
        results,
        "peak_memory_mb",
        "Peak Python memory (MB)",
        "Peak memory vs graph size",
        "memory_by_size.png",
        log_y=True,
    )

    # One compact presentation summary for the most important three metrics.
    summary = defaultdict(list)
    for row in results:
        if row["graph_model"] == "erdos_renyi":
            summary[row["method"]].append(row)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    metrics = [
        ("time_sec", "Runtime (s)", True),
        ("recall", "Recall", False),
        ("candidates_examined", "Candidates examined", True),
    ]
    for ax, (metric, title, log_y) in zip(axes, metrics):
        vals = [_mean([float(r[metric]) for r in summary[m]]) for m in METHODS]
        ax.bar([LABELS[m] for m in METHODS], vals)
        ax.set_title(title)
        ax.tick_params(axis="x", labelrotation=18)
        if log_y:
            ax.set_yscale("log")
        if metric == "recall":
            ax.set_ylim(0, 1.05)
    fig.suptitle("Adaptive Randomized Graph Pattern Matching: Overall Results")
    fig.tight_layout()
    fig.savefig("results_summary.png", dpi=200)
    plt.close(fig)
    print("Saved results_summary.png")


if __name__ == "__main__":
    try:
        plot_all(load_results())
    except FileNotFoundError as exc:
        print(exc)
        print("Run benchmark.py first.")
