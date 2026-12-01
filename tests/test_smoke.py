import networkx as nx
import random
from collections import Counter

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search,
    exact_pattern_search_with_stats,
    generate_graph_with_pattern,
    randomized_color_coding_search,
    sample_label,
)
from benchmark import _run_single_method


def test_exact_search_is_independent_of_node_ordering():
    pattern = build_pattern(
        pattern_size=4,
        edges=[
            (0, 1, "friend"),
            (1, 2, "coworker"),
            (2, 3, "friend"),
            (0, 3, "family"),
        ],
    )
    graph = nx.Graph()
    # Deliberately map pattern vertices to non-sorted graph nodes.
    mapping = {0: 40, 1: 10, 2: 30, 3: 20}
    for u, v, label in pattern.edges:
        graph.add_edge(mapping[u], mapping[v], label=label)

    matches = exact_pattern_search(graph, pattern)
    assert tuple(sorted(mapping.values())) in matches


def test_generator_planted_patterns_are_found_by_exact_search():
    pattern = build_pattern(
        pattern_size=3,
        edges=[(0, 1, "friend"), (1, 2, "coworker")],
    )
    graph, planted = generate_graph_with_pattern(
        num_vertices=30,
        pattern=pattern,
        edge_probability=0.03,
        label_distribution={"friend": 0.6, "coworker": 0.4},
        seed=7,
        num_planted_patterns=3,
    )

    exact, stats = exact_pattern_search_with_stats(graph, pattern)
    assert set(planted).issubset(set(exact))
    assert stats["candidates_examined"] > 0


def test_randomized_methods_only_report_true_matches():
    pattern = build_pattern(
        pattern_size=3,
        edges=[(0, 1, "friend"), (1, 2, "friend")],
    )
    graph, _ = generate_graph_with_pattern(
        num_vertices=35,
        pattern=pattern,
        edge_probability=0.06,
        label_distribution={"friend": 1.0},
        seed=11,
        num_planted_patterns=2,
    )
    exact = exact_pattern_search(graph, pattern)
    random_result = randomized_color_coding_search(graph, pattern, trials=12, random_seed=11)
    adaptive_result = adaptive_randomized_search(graph, pattern, trials=12, random_seed=11)

    random_metrics = evaluate_match_quality(exact, random_result["matches"])
    adaptive_metrics = evaluate_match_quality(exact, adaptive_result["matches"])
    assert random_metrics["precision"] == 1.0
    assert adaptive_metrics["precision"] == 1.0
    assert random_result["candidates_examined"] > 0
    assert adaptive_result["candidates_examined"] > 0


def test_alpha_changes_adaptive_sampling_path_but_stays_valid():
    pattern = build_pattern(
        pattern_size=3,
        edges=[(0, 1, "friend"), (1, 2, "coworker")],
    )
    graph, _ = generate_graph_with_pattern(
        num_vertices=40,
        pattern=pattern,
        edge_probability=0.08,
        seed=9,
        num_planted_patterns=2,
    )
    exact = exact_pattern_search(graph, pattern)

    uniformish = adaptive_randomized_search(
        graph, pattern, trials=5, random_seed=9, alpha=0.0
    )
    weighted = adaptive_randomized_search(
        graph, pattern, trials=5, random_seed=9, alpha=1.0
    )
    assert set(uniformish["matches"]).issubset(set(exact))
    assert set(weighted["matches"]).issubset(set(exact))


def test_adaptive_parameter_defaults_preserve_valid_search():
    pattern = build_pattern(
        pattern_size=4,
        edges=[(0, 1, "friend"), (1, 2, "coworker"), (2, 3, "friend"), (0, 3, "family")],
    )
    graph, _ = generate_graph_with_pattern(
        num_vertices=50,
        pattern=pattern,
        edge_probability=0.04,
        seed=123,
        num_planted_patterns=3,
    )
    default_result = _run_single_method(
        "adaptive_randomized", graph, pattern, 20, 123, 0.75
    )
    explicit_result = _run_single_method(
        "adaptive_randomized", graph, pattern, 20, 123, 0.75, 0.65, 2.5
    )
    assert default_result["matches"] == explicit_result["matches"]
    assert default_result["candidates_examined"] == explicit_result["candidates_examined"]


def test_adaptive_parameters_are_exposed_by_direct_algorithm_api():
    pattern = build_pattern(pattern_size=3, edges=[(0, 1, "friend"), (1, 2, "coworker")])
    graph, _ = generate_graph_with_pattern(
        num_vertices=40,
        pattern=pattern,
        edge_probability=0.05,
        seed=18,
        num_planted_patterns=2,
    )
    result = adaptive_randomized_search(
        graph,
        pattern,
        trials=5,
        random_seed=18,
        alpha=0.5,
        role_sample_exponent=0.7,
        role_sample_multiplier=3.0,
    )
    assert result["trials"] == 5
    assert result["alpha"] == 0.5


def test_categorical_label_sampling_matches_balanced_profile():
    rng = random.Random(12345)
    labels = {
        sample_label({"friend": 1/3, "coworker": 1/3, "family": 1/3}, rng)
        for _ in range(30000)
    }
    counts = Counter(
        sample_label({"friend": 1/3, "coworker": 1/3, "family": 1/3}, rng)
        for _ in range(30000)
    )
    assert set(labels) == {"friend", "coworker", "family"}
    for label in ("friend", "coworker", "family"):
        assert 0.31 < counts[label] / 30000 < 0.35


def test_min_role_coverage_zero_preserves_original_behavior():
    pattern = build_pattern(4, [(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])
    graph, _ = generate_graph_with_pattern(80, pattern, edge_probability=0.05, seed=321, num_planted_patterns=3)
    a = adaptive_randomized_search(graph, pattern, trials=8, random_seed=321, alpha=.75, role_sample_exponent=.65, role_sample_multiplier=3.0)
    b = adaptive_randomized_search(graph, pattern, trials=8, random_seed=321, alpha=.75, role_sample_exponent=.65, role_sample_multiplier=3.0, min_role_coverage=0.0)
    assert a["matches"] == b["matches"]
    assert a["candidates_examined"] == b["candidates_examined"]


def test_min_role_coverage_is_validated_and_preserves_precision():
    pattern = build_pattern(4, [(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])
    graph, _ = generate_graph_with_pattern(100, pattern, edge_probability=0.04, seed=654, num_planted_patterns=3)
    exact = exact_pattern_search(graph, pattern)
    result = adaptive_randomized_search(graph, pattern, trials=8, random_seed=654, alpha=.75, role_sample_exponent=.65, role_sample_multiplier=3.0, min_role_coverage=0.2)
    assert set(result["matches"]).issubset(set(exact))
    assert result["min_role_coverage"] == 0.2
    import pytest
    with pytest.raises(ValueError):
        adaptive_randomized_search(graph, pattern, min_role_coverage=1.1)


def test_coverage_activation_threshold_preserves_small_domain_behavior():
    pattern = build_pattern(4, [(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])
    graph, _ = generate_graph_with_pattern(
        120, pattern, edge_probability=0.05,
        label_distribution={"friend": 1/3, "coworker": 1/3, "family": 1/3},
        seed=777, num_planted_patterns=3,
    )
    base = adaptive_randomized_search(
        graph, pattern, trials=6, random_seed=777, alpha=.75,
        role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=0.0,
    )
    triggered = adaptive_randomized_search(
        graph, pattern, trials=6, random_seed=777, alpha=.75,
        role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=.5, coverage_activation_threshold=250,
    )
    assert triggered["matches"] == base["matches"]
    assert triggered["candidates_examined"] == base["candidates_examined"]


def test_coverage_activation_threshold_matches_floor_when_domain_is_large():
    pattern = build_pattern(4, [(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])
    graph, _ = generate_graph_with_pattern(
        400, pattern, edge_probability=0.03,
        label_distribution={"friend": 1/3, "coworker": 1/3, "family": 1/3},
        seed=778, num_planted_patterns=3,
    )
    always = adaptive_randomized_search(
        graph, pattern, trials=4, random_seed=778, alpha=.75,
        role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=.5,
    )
    triggered = adaptive_randomized_search(
        graph, pattern, trials=4, random_seed=778, alpha=.75,
        role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=.5, coverage_activation_threshold=250,
    )
    assert triggered["matches"] == always["matches"]
    assert triggered["candidates_examined"] == always["candidates_examined"]
    assert triggered["coverage_activation_threshold"] == 250


def test_coverage_activation_threshold_validation():
    pattern = build_pattern(3, [(0,1,"friend"),(1,2,"coworker")])
    graph, _ = generate_graph_with_pattern(30, pattern, edge_probability=.05, seed=779, num_planted_patterns=2)
    import pytest
    with pytest.raises(ValueError):
        adaptive_randomized_search(graph, pattern, coverage_activation_threshold=0)


def test_benchmark_forwards_coverage_activation_threshold(tmp_path):
    from benchmark import benchmark
    rows_triggered, _ = benchmark(
        sizes=[100], densities=[0.04], trials=3, repeats=1, seed=880,
        label_profiles=["balanced"], graph_models=["erdos_renyi"],
        alpha=.75, role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=.5, coverage_activation_threshold=250,
        output_dir=str(tmp_path / "triggered"),
    )
    rows_base, _ = benchmark(
        sizes=[100], densities=[0.04], trials=3, repeats=1, seed=880,
        label_profiles=["balanced"], graph_models=["erdos_renyi"],
        alpha=.75, role_sample_exponent=.65, role_sample_multiplier=3.0,
        min_role_coverage=0.0, coverage_activation_threshold=None,
        output_dir=str(tmp_path / "base"),
    )
    a = next(r for r in rows_triggered if r["method"] == "adaptive_randomized")
    b = next(r for r in rows_base if r["method"] == "adaptive_randomized")
    assert a["coverage_activation_threshold"] == 250
    assert a["candidates_examined"] == b["candidates_examined"]
    assert a["recall"] == b["recall"]
