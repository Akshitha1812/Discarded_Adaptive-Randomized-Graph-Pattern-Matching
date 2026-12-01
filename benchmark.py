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

METHODS = ["exact", "randomized_color_coding", "adaptive_randomized"]


def _measure(callable_obj):
    """Return (result, elapsed_seconds, peak_python_memory_mb)."""
    tracemalloc.start()
    start = time.perf_counter()
    result = callable_obj()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak / (1024 * 1024)


def _run_single_method(
    method_name,
    graph,
    pattern,
    trials,
    seed,
    alpha,
    role_sample_exponent=0.65,
    role_sample_multiplier=2.5,
    min_role_coverage=0.0,
    coverage_activation_threshold=None,
):
    if method_name == "exact":
        (matches, stats), elapsed, peak_mb = _measure(
            lambda: exact_pattern_search_with_stats(graph, pattern)
        )
        return {
            "method": method_name,
            "matches": matches,
            "time_sec": elapsed,
            "peak_memory_mb": peak_mb,
            **stats,
        }

    if method_name == "randomized_color_coding":
        result, elapsed, peak_mb = _measure(
            lambda: randomized_color_coding_search(
                graph,
                pattern,
                trials=trials,
                random_seed=seed,
            )
        )
        return {
            **result,
            "method": method_name,
            "time_sec": elapsed,
            "peak_memory_mb": peak_mb,
        }

    if method_name == "adaptive_randomized":
        result, elapsed, peak_mb = _measure(
            lambda: adaptive_randomized_search(
                graph,
                pattern,
                trials=trials,
                random_seed=seed,
                alpha=alpha,
                role_sample_exponent=role_sample_exponent,
                role_sample_multiplier=role_sample_multiplier,
                min_role_coverage=min_role_coverage,
                coverage_activation_threshold=coverage_activation_threshold,
            )
        )
        return {
            **result,
            "method": method_name,
            "time_sec": elapsed,
            "peak_memory_mb": peak_mb,
        }

    raise ValueError(f"Unknown method: {method_name}")


def _mean(values):
    return statistics.fmean(values) if values else 0.0


def _stdev(values):
    return statistics.stdev(values) if len(values) > 1 else 0.0


def aggregate_rows(rows):
    grouped = defaultdict(list)
    key_fields = (
        "graph_model",
        "label_profile",
        "graph_size",
        "edge_probability",
        "method",
    )
    for row in rows:
        key = tuple(row[field] for field in key_fields)
        grouped[key].append(row)

    aggregated = []
    metrics = [
        "time_sec",
        "peak_memory_mb",
        "candidates_examined",
        "recursive_states",
        "matches_found",
        "true_matches",
        "recall",
        "precision",
        "planted_recall",
    ]
    for key, group in sorted(grouped.items(), key=lambda item: str(item[0])):
        output = dict(zip(key_fields, key))
        output["repeats"] = len(group)
        for metric in metrics:
            values = [float(row[metric]) for row in group]
            output[f"{metric}_mean"] = _mean(values)
            output[f"{metric}_std"] = _stdev(values)
        aggregated.append(output)
    return aggregated


def benchmark(
    sizes=None,
    densities=None,
    trials=20,
    repeats=3,
    seed=42,
    label_profiles=None,
    graph_models=None,
    planted_patterns=3,
    alpha=0.75,
    role_sample_exponent=0.65,
    role_sample_multiplier=2.5,
    min_role_coverage=0.0,
    coverage_activation_threshold=None,
    output_dir=".",
):
    if sizes is None:
        sizes = [50, 100, 200]
    if densities is None:
        densities = [0.02, 0.04, 0.06]
    if label_profiles is None:
        label_profiles = ["friend_heavy"]
    if graph_models is None:
        graph_models = ["erdos_renyi"]

    unknown_profiles = sorted(set(label_profiles) - set(LABEL_PROFILES))
    if unknown_profiles:
        raise ValueError(f"Unknown label profiles: {unknown_profiles}")

    pattern = build_pattern(
        pattern_size=4,
        edges=[
            (0, 1, "friend"),
            (1, 2, "coworker"),
            (2, 3, "friend"),
            (0, 3, "family"),
        ],
    )

    rows = []
    total_graphs = len(sizes) * len(densities) * len(label_profiles) * len(graph_models) * repeats
    graph_index = 0

    for graph_model in graph_models:
        for label_profile in label_profiles:
            label_distribution = LABEL_PROFILES[label_profile]
            for num_vertices in sizes:
                for edge_probability in densities:
                    for repeat in range(repeats):
                        graph_index += 1
                        graph_seed = (
                            seed
                            + repeat * 100_003
                            + num_vertices * 101
                            + int(edge_probability * 10_000)
                            + sum(ord(ch) for ch in graph_model + label_profile)
                        )
                        graph, planted = generate_graph_with_pattern(
                            num_vertices=num_vertices,
                            pattern=pattern,
                            edge_probability=edge_probability,
                            label_distribution=label_distribution,
                            seed=graph_seed,
                            num_planted_patterns=planted_patterns,
                            graph_model=graph_model,
                        )

                        exact_result = _run_single_method(
                            "exact",
                            graph,
                            pattern,
                            trials,
                            graph_seed,
                            alpha,
                            role_sample_exponent,
                            role_sample_multiplier,
                            min_role_coverage,
                            coverage_activation_threshold,
                        )
                        exact_matches = exact_result["matches"]
                        exact_set = {tuple(sorted(m)) for m in exact_matches}
                        planted_set = {tuple(sorted(m)) for m in planted}
                        if not planted_set.issubset(exact_set):
                            missing = sorted(planted_set - exact_set)
                            raise AssertionError(
                                f"Exact search missed planted matches for seed {graph_seed}: {missing}"
                            )

                        method_results = [exact_result]
                        for method in METHODS[1:]:
                            method_results.append(
                                _run_single_method(
                                    method,
                                    graph,
                                    pattern,
                                    trials,
                                    graph_seed,
                                    alpha,
                                    role_sample_exponent,
                                    role_sample_multiplier,
                                    min_role_coverage,
                                    coverage_activation_threshold,
                                )
                            )

                        for result in method_results:
                            metrics = evaluate_match_quality(exact_matches, result["matches"])
                            reported_set = {tuple(sorted(m)) for m in result["matches"]}
                            planted_recall = (
                                len(planted_set & reported_set) / len(planted_set)
                                if planted_set
                                else 1.0
                            )
                            rows.append(
                                {
                                    "graph_model": graph_model,
                                    "label_profile": label_profile,
                                    "graph_size": num_vertices,
                                    "edge_probability": edge_probability,
                                    "repeat": repeat,
                                    "seed": graph_seed,
                                    "method": result["method"],
                                    "time_sec": result["time_sec"],
                                    "peak_memory_mb": result["peak_memory_mb"],
                                    "candidates_examined": result.get("candidates_examined", 0),
                                    "recursive_states": result.get("recursive_states", 0),
                                    "matches_found": len(result["matches"]),
                                    "true_matches": len(exact_matches),
                                    "planted_patterns": len(planted_set),
                                    "recall": metrics["recall"],
                                    "precision": metrics["precision"],
                                    "planted_recall": planted_recall,
                                    "trials": 1 if result["method"] == "exact" else trials,
                                    "alpha": alpha if result["method"] == "adaptive_randomized" else None,
                                    "role_sample_exponent": role_sample_exponent if result["method"] == "adaptive_randomized" else None,
                                    "role_sample_multiplier": role_sample_multiplier if result["method"] == "adaptive_randomized" else None,
                                    "min_role_coverage": min_role_coverage if result["method"] == "adaptive_randomized" else None,
                                    "coverage_activation_threshold": coverage_activation_threshold if result["method"] == "adaptive_randomized" else None,
                                }
                            )

                        print(
                            f"[{graph_index:>3}/{total_graphs}] "
                            f"model={graph_model:<17} profile={label_profile:<12} "
                            f"n={num_vertices:<4} p={edge_probability:.2f} repeat={repeat + 1}/{repeats}"
                        )

    aggregated = aggregate_rows(rows)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    (output_path / "results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    (output_path / "results_aggregated.json").write_text(
        json.dumps(aggregated, indent=2), encoding="utf-8"
    )

    print("\nSaved raw results to results.json")
    print("Saved aggregated results to results_aggregated.json")
    print("\nOverall method summary:")
    for method in METHODS:
        method_rows = [r for r in rows if r["method"] == method]
        print(
            f"{method:<24} "
            f"time={_mean([r['time_sec'] for r in method_rows]):.4f}s  "
            f"recall={_mean([r['recall'] for r in method_rows]):.3f}  "
            f"planted_recall={_mean([r['planted_recall'] for r in method_rows]):.3f}  "
            f"precision={_mean([r['precision'] for r in method_rows]):.3f}"
        )

    return rows, aggregated


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Benchmark adaptive randomized labeled graph pattern matching"
    )
    parser.add_argument("--sizes", nargs="*", type=int, default=[50, 100, 200])
    parser.add_argument("--densities", nargs="*", type=float, default=[0.02, 0.04, 0.06])
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--label-profiles",
        nargs="*",
        choices=sorted(LABEL_PROFILES),
        default=["friend_heavy"],
    )
    parser.add_argument(
        "--graph-models",
        nargs="*",
        choices=["erdos_renyi", "barabasi_albert"],
        default=["erdos_renyi"],
    )
    parser.add_argument("--planted-patterns", type=int, default=3)
    parser.add_argument("--alpha", type=float, default=0.75)
    parser.add_argument(
        "--role-sample-exponent", type=float, default=0.65, help="Role-sampling exponent"
    )
    parser.add_argument(
        "--role-sample-multiplier",
        type=float,
        default=2.5,
        help="Role-sampling multiplier",
    )
    parser.add_argument(
        "--min-role-coverage",
        type=float,
        default=0.0,
        help="Minimum fraction of each role domain sampled per adaptive trial",
    )
    parser.add_argument(
        "--coverage-activation-threshold",
        type=int,
        default=None,
        help="Activate min-role-coverage only when a role domain reaches this size",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=".",
        help="Directory for saving results (default: current directory)",
    )
    args = parser.parse_args()

    benchmark(
        sizes=args.sizes,
        densities=args.densities,
        trials=args.trials,
        repeats=args.repeats,
        seed=args.seed,
        label_profiles=args.label_profiles,
        graph_models=args.graph_models,
        planted_patterns=args.planted_patterns,
        alpha=args.alpha,
        role_sample_exponent=args.role_sample_exponent,
        role_sample_multiplier=args.role_sample_multiplier,
        min_role_coverage=args.min_role_coverage,
        coverage_activation_threshold=args.coverage_activation_threshold,
        output_dir=args.output_dir,
    )
