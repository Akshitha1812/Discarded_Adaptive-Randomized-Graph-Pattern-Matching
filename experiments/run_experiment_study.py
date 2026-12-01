from __future__ import annotations

import argparse
import json
import statistics
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search_with_stats,
    generate_graph_with_pattern,
    randomized_color_coding_search,
)

LABEL_PROFILES = {
    "friend_heavy": {"friend": 0.50, "coworker": 0.30, "family": 0.20},
    "balanced": {"friend": 1 / 3, "coworker": 1 / 3, "family": 1 / 3},
}
PATTERN = build_pattern(
    pattern_size=4,
    edges=[(0, 1, "friend"), (1, 2, "coworker"), (2, 3, "friend"), (0, 3, "family")],
)


def measure(fn):
    tracemalloc.start()
    start = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak / (1024 * 1024)


def mean(values):
    return statistics.fmean(values) if values else 0.0


def stdev(values):
    return statistics.stdev(values) if len(values) > 1 else 0.0


def aggregate_sweep(rows):
    grouped = defaultdict(list)
    for row in rows:
        key = (row["factor"], row["parameter_value"])
        grouped[key].append(row)
    out = []
    for (factor, value), group in sorted(grouped.items(), key=lambda x: str(x[0])):
        item = {"factor": factor, "parameter_value": value, "repeats": len(group)}
        for metric in ("recall", "planted_recall", "time_sec", "candidates_examined", "peak_memory_mb", "recursive_states", "precision"):
            vals = [float(r[metric]) for r in group]
            item[f"{metric}_mean"] = mean(vals)
            item[f"{metric}_std"] = stdev(vals)
        out.append(item)
    return out


def aggregate_general(rows):
    grouped = defaultdict(list)
    key_names = ("graph_model", "label_profile", "graph_size", "edge_probability", "method")
    for row in rows:
        grouped[tuple(row[k] for k in key_names)].append(row)
    out = []
    metrics = ("recall", "planted_recall", "precision", "time_sec", "peak_memory_mb", "candidates_examined", "recursive_states")
    for key, group in sorted(grouped.items(), key=lambda x: str(x[0])):
        item = dict(zip(key_names, key)); item["repeats"] = len(group)
        for metric in metrics:
            vals = [float(r[metric]) for r in group]
            item[f"{metric}_mean"] = mean(vals)
            item[f"{metric}_std"] = stdev(vals)
        out.append(item)
    return out


def run_sweep(out_dir: Path, tuning_seed: int = 9100):
    out_dir.mkdir(parents=True, exist_ok=True)
    factors = {
        "alpha": [0.00, 0.25, 0.50, 0.75, 1.00],
        "role_sample_exponent": [0.50, 0.60, 0.65, 0.70, 0.80],
        "role_sample_multiplier": [1.5, 2.0, 2.5, 3.0, 3.5],
        "trials": [5, 10, 20, 30, 40],
    }
    defaults = {"alpha": 0.75, "role_sample_exponent": 0.65, "role_sample_multiplier": 2.5, "trials": 20}
    raw = []
    n200 = []

    for factor, values in factors.items():
        print(f"Running factor sweep: {factor}")
        conditions = 0
        for graph_model in ("erdos_renyi", "barabasi_albert"):
            for label_profile, label_distribution in LABEL_PROFILES.items():
                for num_vertices in (100, 200):
                    for edge_probability in (0.02, 0.04, 0.06):
                        for repeat in range(3):
                            conditions += 1
                            graph_seed = tuning_seed + repeat * 100_003 + num_vertices * 101 + int(edge_probability * 10_000) + sum(ord(c) for c in graph_model + label_profile)
                            graph, planted = generate_graph_with_pattern(
                                num_vertices=num_vertices,
                                pattern=PATTERN,
                                edge_probability=edge_probability,
                                label_distribution=label_distribution,
                                seed=graph_seed,
                                num_planted_patterns=3,
                                graph_model=graph_model,
                            )
                            (exact_matches, exact_stats), exact_time, exact_mem = measure(lambda: exact_pattern_search_with_stats(graph, PATTERN))
                            planted_set = {tuple(sorted(m)) for m in planted}
                            if not planted_set.issubset({tuple(sorted(m)) for m in exact_matches}):
                                raise AssertionError("Exact search missed planted match")
                            random_result, random_time, random_mem = measure(lambda: randomized_color_coding_search(graph, PATTERN, trials=20, random_seed=graph_seed))
                            random_metrics = evaluate_match_quality(exact_matches, random_result["matches"])
                            random_planted = len(planted_set & {tuple(sorted(m)) for m in random_result["matches"]}) / len(planted_set)

                            for value in values:
                                config = dict(defaults)
                                config[factor] = value
                                adaptive_result, adaptive_time, adaptive_mem = measure(lambda c=config: adaptive_randomized_search(
                                    graph, PATTERN,
                                    trials=c["trials"], random_seed=graph_seed, alpha=c["alpha"],
                                    role_sample_exponent=c["role_sample_exponent"],
                                    role_sample_multiplier=c["role_sample_multiplier"],
                                ))
                                metrics = evaluate_match_quality(exact_matches, adaptive_result["matches"])
                                reported_set = {tuple(sorted(m)) for m in adaptive_result["matches"]}
                                row = {
                                    "factor": factor, "parameter_value": value,
                                    "graph_model": graph_model, "label_profile": label_profile,
                                    "graph_size": num_vertices, "edge_probability": edge_probability,
                                    "repeat": repeat, "seed": graph_seed,
                                    "recall": metrics["recall"], "precision": metrics["precision"],
                                    "planted_recall": len(planted_set & reported_set) / len(planted_set),
                                    "time_sec": adaptive_time, "peak_memory_mb": adaptive_mem,
                                    "candidates_examined": adaptive_result["candidates_examined"],
                                    "recursive_states": adaptive_result["recursive_states"],
                                    "matches_found": len(adaptive_result["matches"]),
                                    "true_matches": len(exact_matches),
                                    "alpha": config["alpha"], "role_sample_exponent": config["role_sample_exponent"],
                                    "role_sample_multiplier": config["role_sample_multiplier"], "trials": config["trials"],
                                }
                                raw.append(row)

                            if factor == "alpha" and num_vertices == 200:
                                original_config = defaults
                                original_result, original_time, original_mem = measure(lambda: adaptive_randomized_search(
                                    graph, PATTERN, trials=20, random_seed=graph_seed, alpha=0.75,
                                    role_sample_exponent=0.65, role_sample_multiplier=2.5,
                                ))
                                original_metrics = evaluate_match_quality(exact_matches, original_result["matches"])
                                original_reported = {tuple(sorted(m)) for m in original_result["matches"]}
                                base_rows = [
                                    ("exact", exact_matches, exact_stats, exact_time, exact_mem),
                                    ("randomized_color_coding", random_result["matches"], random_result, random_time, random_mem),
                                    ("adaptive_randomized_original", original_result["matches"], original_result, original_time, original_mem),
                                ]
                                for method, matches, stats, elapsed, mem in base_rows:
                                    mt = evaluate_match_quality(exact_matches, matches)
                                    ms = {tuple(sorted(m)) for m in matches}
                                    n200.append({
                                        "graph_model": graph_model, "label_profile": label_profile,
                                        "graph_size": num_vertices, "edge_probability": edge_probability,
                                        "repeat": repeat, "seed": graph_seed, "method": method,
                                        "recall": mt["recall"], "precision": mt["precision"],
                                        "planted_recall": len(planted_set & ms) / len(planted_set),
                                        "time_sec": elapsed, "peak_memory_mb": mem,
                                        "candidates_examined": stats.get("candidates_examined", 0),
                                        "recursive_states": stats.get("recursive_states", 0),
                                    })
                            print(f"{factor}: condition {conditions}/72", end="\r")
    (out_dir / "sweep_raw.json").write_text(json.dumps(raw, indent=2), encoding="utf-8")
    (out_dir / "sweep_aggregated.json").write_text(json.dumps(aggregate_sweep(raw), indent=2), encoding="utf-8")
    (out_dir / "n200_diagnosis_raw.json").write_text(json.dumps(n200, indent=2), encoding="utf-8")
    (out_dir / "n200_diagnosis_aggregated.json").write_text(json.dumps(aggregate_general(n200), indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tuning-seed", type=int, default=9100)
    parser.add_argument("--output-dir", default="experiments/parameter_sweep")
    args = parser.parse_args()
    run_sweep(Path(args.output_dir), args.tuning_seed)


if __name__ == "__main__":
    main()
