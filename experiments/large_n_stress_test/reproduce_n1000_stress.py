"""Reproduce the one-seed n=1000 stress points recorded in observed_summary.json."""
import random
import time
import networkx as nx

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search_with_stats,
    sample_label,
)

PATTERN = build_pattern(4, [
    (0, 1, "friend"),
    (1, 2, "coworker"),
    (2, 3, "friend"),
    (0, 3, "family"),
])
LABELS = {"friend": 1/3, "coworker": 1/3, "family": 1/3}

for model in ("erdos_renyi", "barabasi_albert"):
    for degree in (8, 12):
        n = 1000
        seed = 626262 + n * 101 + degree * 1000 + sum(ord(c) for c in model)
        if model == "erdos_renyi":
            graph = nx.gnp_random_graph(n, degree / (n - 1), seed=seed)
        else:
            graph = nx.barabasi_albert_graph(n, max(1, round(degree / 2)), seed=seed)
        graph = nx.Graph(graph)
        graph.add_nodes_from(range(n))
        rng = random.Random(seed)
        for u, v in graph.edges():
            graph[u][v]["label"] = sample_label(LABELS, rng)

        available = list(range(n))
        rng.shuffle(available)
        for i in range(3):
            embedding = tuple(available[i * 4:(i + 1) * 4])
            for u, v, label in PATTERN.edges:
                graph.add_edge(embedding[u], embedding[v], label=label)

        start = time.perf_counter()
        exact_matches, exact_stats = exact_pattern_search_with_stats(graph, PATTERN)
        exact_time = time.perf_counter() - start

        start = time.perf_counter()
        adaptive = adaptive_randomized_search(
            graph,
            PATTERN,
            trials=20,
            random_seed=seed,
            alpha=0.75,
            role_sample_exponent=0.65,
            role_sample_multiplier=3.0,
        )
        adaptive_time = time.perf_counter() - start
        quality = evaluate_match_quality(exact_matches, adaptive["matches"])

        print(
            model,
            degree,
            "recall", round(quality["recall"], 4),
            "exact_runtime", round(exact_time, 3),
            "adaptive_runtime", round(adaptive_time, 3),
            "exact_candidates", exact_stats["candidates_examined"],
            "adaptive_candidates", adaptive["candidates_examined"],
        )
