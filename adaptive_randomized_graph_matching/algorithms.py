from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Sequence, Set, Tuple

import networkx as nx


@dataclass(frozen=True)
class Pattern:
    """Small labeled undirected graph pattern."""

    vertices: Tuple[int, ...]
    edges: Tuple[Tuple[int, int, str], ...]


@dataclass
class SearchStats:
    """Internal accounting shared by all search methods."""

    candidates_examined: int = 0
    recursive_states: int = 0


def build_pattern(pattern_size: int, edges: Sequence[Tuple[int, int, str]]) -> Pattern:
    """Construct and validate a labeled pattern."""
    if pattern_size <= 0:
        raise ValueError("pattern_size must be positive")

    mapped_edges: List[Tuple[int, int, str]] = []
    seen_pairs: Set[Tuple[int, int]] = set()
    used_vertices: Set[int] = set()

    for u, v, label in edges:
        u = int(u)
        v = int(v)
        if not (0 <= u < pattern_size and 0 <= v < pattern_size):
            raise ValueError("Pattern edge endpoint is outside 0..pattern_size-1")
        if u == v:
            raise ValueError("Self-loops are not supported in a pattern")
        pair = tuple(sorted((u, v)))
        if pair in seen_pairs:
            raise ValueError(f"Duplicate pattern edge: {pair}")
        seen_pairs.add(pair)
        used_vertices.update((u, v))
        mapped_edges.append((u, v, str(label)))

    if used_vertices != set(range(pattern_size)):
        raise ValueError("Every pattern vertex must appear in at least one pattern edge")

    return Pattern(vertices=tuple(range(pattern_size)), edges=tuple(mapped_edges))


def _pattern_adjacency(pattern: Pattern) -> Dict[int, List[Tuple[int, str]]]:
    adjacency = {v: [] for v in pattern.vertices}
    for u, v, label in pattern.edges:
        adjacency[u].append((v, label))
        adjacency[v].append((u, label))
    return adjacency


def _incident_label_counts(graph: nx.Graph, vertex: int) -> Counter:
    return Counter(data.get("label") for _, _, data in graph.edges(vertex, data=True))


def _candidate_domains(graph: nx.Graph, pattern: Pattern) -> Dict[int, List[int]]:
    """Vertices that satisfy cheap degree and incident-label necessary conditions."""
    adjacency = _pattern_adjacency(pattern)
    graph_label_counts = {v: _incident_label_counts(graph, v) for v in graph.nodes()}
    domains: Dict[int, List[int]] = {}

    for p in pattern.vertices:
        required_labels = Counter(label for _, label in adjacency[p])
        required_degree = len(adjacency[p])
        candidates = []
        for g in graph.nodes():
            if graph.degree(g) < required_degree:
                continue
            counts = graph_label_counts[g]
            if all(counts[label] >= needed for label, needed in required_labels.items()):
                candidates.append(g)
        domains[p] = candidates
    return domains


def _pattern_order(pattern: Pattern, domains: Mapping[int, Sequence[int]]) -> List[int]:
    adjacency = _pattern_adjacency(pattern)
    return sorted(
        pattern.vertices,
        key=lambda p: (len(domains[p]), -len(adjacency[p]), p),
    )


def _edge_constraints_hold(
    graph: nx.Graph,
    pattern_adj: Mapping[int, Sequence[Tuple[int, str]]],
    pattern_vertex: int,
    graph_vertex: int,
    mapping: Mapping[int, int],
) -> bool:
    for other_pattern_vertex, required_label in pattern_adj[pattern_vertex]:
        if other_pattern_vertex not in mapping:
            continue
        other_graph_vertex = mapping[other_pattern_vertex]
        if not graph.has_edge(graph_vertex, other_graph_vertex):
            return False
        if graph[graph_vertex][other_graph_vertex].get("label") != required_label:
            return False
    return True


def _search_embeddings(
    graph: nx.Graph,
    pattern: Pattern,
    domains: Mapping[int, Sequence[int]],
    *,
    allowed_by_role: Mapping[int, Set[int]] | None = None,
    colors: Mapping[int, int] | None = None,
    require_colorful: bool = False,
) -> Tuple[List[Tuple[int, ...]], SearchStats]:
    """Backtracking subgraph-isomorphism search with shared accounting."""
    pattern_adj = _pattern_adjacency(pattern)
    order = _pattern_order(pattern, domains)
    mapping: Dict[int, int] = {}
    used_graph_vertices: Set[int] = set()
    used_colors: Set[int] = set()
    matches: Set[Tuple[int, ...]] = set()
    stats = SearchStats()

    def backtrack(depth: int) -> None:
        stats.recursive_states += 1
        if depth == len(order):
            matches.add(tuple(sorted(mapping.values())))
            return

        p = order[depth]
        role_allowed = allowed_by_role[p] if allowed_by_role is not None else None

        for g in domains[p]:
            if role_allowed is not None and g not in role_allowed:
                continue
            if g in used_graph_vertices:
                continue

            color = colors[g] if colors is not None else None
            if require_colorful and color in used_colors:
                continue

            stats.candidates_examined += 1
            if not _edge_constraints_hold(graph, pattern_adj, p, g, mapping):
                continue

            mapping[p] = g
            used_graph_vertices.add(g)
            if require_colorful:
                used_colors.add(color)  # type: ignore[arg-type]

            backtrack(depth + 1)

            if require_colorful:
                used_colors.remove(color)  # type: ignore[arg-type]
            used_graph_vertices.remove(g)
            del mapping[p]

    if all(domains[p] for p in pattern.vertices):
        backtrack(0)
    return sorted(matches), stats


def exact_pattern_search(graph: nx.Graph, pattern: Pattern) -> List[Tuple[int, ...]]:
    """Find every labeled embedding, independent of graph-node ordering."""
    matches, _ = exact_pattern_search_with_stats(graph, pattern)
    return matches


def exact_pattern_search_with_stats(graph: nx.Graph, pattern: Pattern) -> Tuple[List[Tuple[int, ...]], dict]:
    """Exact search plus comparable work counters for benchmarking."""
    domains = _candidate_domains(graph, pattern)
    matches, stats = _search_embeddings(graph, pattern, domains)
    return matches, {
        "candidates_examined": stats.candidates_examined,
        "recursive_states": stats.recursive_states,
    }


def randomized_color_coding_search(
    graph: nx.Graph,
    pattern: Pattern,
    trials: int = 50,
    random_seed: int | None = None,
) -> dict:
    """Standard color-coding search: randomly color vertices with k colors and find colorful embeddings."""
    if trials <= 0:
        raise ValueError("trials must be positive")

    rng = random.Random(random_seed)
    vertices = list(graph.nodes())
    k = len(pattern.vertices)
    domains = _candidate_domains(graph, pattern)
    all_matches: Set[Tuple[int, ...]] = set()
    candidates_examined = 0
    recursive_states = 0

    for _ in range(trials):
        colors = {v: rng.randrange(k) for v in vertices}
        matches, stats = _search_embeddings(
            graph,
            pattern,
            domains,
            colors=colors,
            require_colorful=True,
        )
        all_matches.update(matches)
        candidates_examined += stats.candidates_examined
        recursive_states += stats.recursive_states

    return {
        "matches": sorted(all_matches),
        "candidates_examined": candidates_examined,
        "recursive_states": recursive_states,
        "trials": trials,
    }


def _adaptive_role_weights(
    graph: nx.Graph,
    pattern: Pattern,
    domains: Mapping[int, Sequence[int]],
) -> Dict[int, Dict[int, float]]:
    """Role-specific compatibility scores based only on local graph evidence."""
    adjacency = _pattern_adjacency(pattern)
    label_counts = {v: _incident_label_counts(graph, v) for v in graph.nodes()}
    weights: Dict[int, Dict[int, float]] = {}

    for p in pattern.vertices:
        required_labels = Counter(label for _, label in adjacency[p])
        required_degree = max(1, len(adjacency[p]))
        role_weights: Dict[int, float] = {}
        for g in domains[p]:
            counts = label_counts[g]
            label_surplus = sum(counts[label] / needed for label, needed in required_labels.items())
            degree_fit = min(graph.degree(g) / required_degree, 4.0)
            # Log scaling prevents hubs from completely dominating the sampler.
            role_weights[g] = 1.0 + math.log1p(label_surplus) + 0.35 * math.log1p(degree_fit)
        weights[p] = role_weights
    return weights


def _weighted_sample_without_replacement(
    rng: random.Random,
    population: Sequence[int],
    weights: Sequence[float],
    sample_size: int,
) -> List[int]:
    """Portable weighted sampling without replacement using repeated roulette draws."""
    items = list(population)
    probs = [max(0.0, float(w)) for w in weights]
    selected: List[int] = []
    sample_size = min(sample_size, len(items))

    for _ in range(sample_size):
        total = sum(probs)
        if total <= 0:
            idx = rng.randrange(len(items))
        else:
            threshold = rng.random() * total
            running = 0.0
            idx = len(items) - 1
            for i, weight in enumerate(probs):
                running += weight
                if running >= threshold:
                    idx = i
                    break
        selected.append(items.pop(idx))
        probs.pop(idx)
    return selected


def adaptive_randomized_search(
    graph: nx.Graph,
    pattern: Pattern,
    trials: int = 50,
    random_seed: int | None = None,
    alpha: float = 0.75,
    role_sample_size: int | None = None,
    role_sample_exponent: float = 0.65,
    role_sample_multiplier: float = 2.5,
    min_role_coverage: float = 0.0,
    coverage_activation_threshold: int | None = None,
) -> dict:
    """Adaptive randomized search with role-aware weighted exploration.

    alpha controls exploitation versus uniform exploration:
    1.0 means fully score-weighted; 0.0 means uniform random sampling.

    role_sample_exponent and role_sample_multiplier control the role-domain
    subsample size: ceil(domain_size ** exponent * multiplier).

    min_role_coverage optionally imposes a linear floor on the sampled fraction:
    target_size >= ceil(domain_size * min_role_coverage). A value of 0.0
    preserves the original behavior.

    coverage_activation_threshold can delay that floor until a role candidate
    domain reaches a specified size. None applies the floor to every domain,
    preserving the coverage-aware behavior introduced previously.
    """
    if trials <= 0:
        raise ValueError("trials must be positive")
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0 and 1")
    if role_sample_exponent < 0:
        raise ValueError("role_sample_exponent must be non-negative")
    if role_sample_multiplier < 0:
        raise ValueError("role_sample_multiplier must be non-negative")
    if not 0.0 <= min_role_coverage <= 1.0:
        raise ValueError("min_role_coverage must be between 0 and 1")
    if coverage_activation_threshold is not None and coverage_activation_threshold <= 0:
        raise ValueError("coverage_activation_threshold must be positive or None")

    vertices = list(graph.nodes())
    if not vertices:
        return {
            "matches": [],
            "candidates_examined": 0,
            "recursive_states": 0,
            "trials": trials,
            "alpha": alpha,
            "min_role_coverage": min_role_coverage,
            "coverage_activation_threshold": coverage_activation_threshold,
        }

    rng = random.Random(random_seed)
    k = len(pattern.vertices)
    domains = _candidate_domains(graph, pattern)
    role_weights = _adaptive_role_weights(graph, pattern, domains)
    all_matches: Set[Tuple[int, ...]] = set()
    candidates_examined = 0
    recursive_states = 0

    for _ in range(trials):
        allowed_by_role: Dict[int, Set[int]] = {}
        for p in pattern.vertices:
            population = list(domains[p])
            if not population:
                allowed_by_role[p] = set()
                continue

            if role_sample_size is None:
                # Sublinear budget plus an optional minimum coverage floor.
                # The floor prevents the sampled fraction from vanishing as domains grow.
                sublinear_target = int(
                    math.ceil((len(population) ** role_sample_exponent) * role_sample_multiplier)
                )
                coverage_active = (
                    min_role_coverage > 0.0
                    and (
                        coverage_activation_threshold is None
                        or len(population) >= coverage_activation_threshold
                    )
                )
                coverage_target = (
                    int(math.ceil(len(population) * min_role_coverage))
                    if coverage_active
                    else 0
                )
                target_size = max(2 * k, sublinear_target, coverage_target)
            else:
                target_size = role_sample_size
            target_size = min(len(population), max(k, target_size))

            raw = role_weights[p]
            avg = sum(raw[g] for g in population) / len(population)
            mixed_weights = [alpha * raw[g] + (1.0 - alpha) * avg for g in population]
            sample = _weighted_sample_without_replacement(rng, population, mixed_weights, target_size)
            allowed_by_role[p] = set(sample)

        matches, stats = _search_embeddings(
            graph,
            pattern,
            domains,
            allowed_by_role=allowed_by_role,
        )
        all_matches.update(matches)
        candidates_examined += stats.candidates_examined
        recursive_states += stats.recursive_states

    return {
        "matches": sorted(all_matches),
        "candidates_examined": candidates_examined,
        "recursive_states": recursive_states,
        "trials": trials,
        "alpha": alpha,
        "min_role_coverage": min_role_coverage,
        "coverage_activation_threshold": coverage_activation_threshold,
    }


def evaluate_match_quality(
    true_matches: Iterable[Tuple[int, ...]],
    reported_matches: Iterable[Tuple[int, ...]],
) -> Dict[str, float]:
    """Measure recall and precision relative to exact matches."""
    true_set = {tuple(sorted(m)) for m in true_matches}
    reported_set = {tuple(sorted(m)) for m in reported_matches}

    true_positives = len(reported_set & true_set)
    recall = true_positives / len(true_set) if true_set else (1.0 if not reported_set else 0.0)
    precision = true_positives / len(reported_set) if reported_set else (1.0 if not true_set else 0.0)
    return {"recall": recall, "precision": precision}


def generate_graph_with_pattern(
    num_vertices: int,
    pattern: Pattern,
    edge_probability: float = 0.05,
    label_distribution: Dict[str, float] | None = None,
    seed: int | None = None,
    num_planted_patterns: int = 3,
    graph_model: str = "erdos_renyi",
) -> Tuple[nx.Graph, List[Tuple[int, ...]]]:
    """Generate a labeled graph and plant one or more guaranteed pattern embeddings.

    graph_model can be "erdos_renyi" or "barabasi_albert". The latter is a simple
    real-world-style heavy-tailed network model used as an additional experiment.
    """
    if num_vertices <= 0:
        raise ValueError("num_vertices must be positive")
    if num_vertices < len(pattern.vertices):
        raise ValueError("num_vertices must be at least the pattern size")
    if num_planted_patterns <= 0:
        raise ValueError("num_planted_patterns must be positive")

    rng = random.Random(seed)
    if label_distribution is None:
        label_distribution = {"friend": 0.5, "coworker": 0.3, "family": 0.2}

    if graph_model == "erdos_renyi":
        graph = nx.Graph()
        graph.add_nodes_from(range(num_vertices))
        for i in range(num_vertices):
            for j in range(i + 1, num_vertices):
                if rng.random() < edge_probability:
                    graph.add_edge(i, j, label=sample_label(label_distribution, rng))
    elif graph_model == "barabasi_albert":
        m = max(1, min(num_vertices - 1, int(round(max(edge_probability, 0.01) * num_vertices / 2))))
        topology = nx.barabasi_albert_graph(num_vertices, m, seed=seed)
        graph = nx.Graph()
        graph.add_nodes_from(topology.nodes())
        for u, v in topology.edges():
            graph.add_edge(u, v, label=sample_label(label_distribution, rng))
    else:
        raise ValueError("graph_model must be 'erdos_renyi' or 'barabasi_albert'")

    planted: List[Tuple[int, ...]] = []
    available = list(range(num_vertices))
    rng.shuffle(available)
    k = len(pattern.vertices)

    for plant_index in range(num_planted_patterns):
        start = (plant_index * k) % len(available)
        if start + k <= len(available):
            embedding = tuple(available[start : start + k])
        else:
            embedding = tuple(rng.sample(range(num_vertices), k))

        for u, v, label in pattern.edges:
            graph.add_edge(embedding[u], embedding[v], label=label)
        planted.append(tuple(sorted(embedding)))

    return graph, sorted(set(planted))


def sample_label(label_distribution: Dict[str, float], rng: random.Random) -> str:
    """Draw one label from a categorical distribution with a single threshold draw."""
    labels = list(label_distribution.keys())
    weights = list(label_distribution.values())
    total = sum(weights)
    if total <= 0:
        raise ValueError("label_distribution must have positive total weight")

    threshold = rng.random() * total
    running = 0.0
    for label, weight in zip(labels, weights):
        running += weight
        if threshold <= running:
            return label
    return labels[-1]


def run_experiment_suite(
    num_vertices: int = 200,
    edge_probability: float = 0.04,
    trials: int = 30,
    seed: int | None = 42,
) -> List[dict]:
    """Convenience comparison for interactive use."""
    pattern = build_pattern(
        pattern_size=4,
        edges=[
            (0, 1, "friend"),
            (1, 2, "coworker"),
            (2, 3, "friend"),
            (0, 3, "family"),
        ],
    )
    graph, planted = generate_graph_with_pattern(
        num_vertices=num_vertices,
        pattern=pattern,
        edge_probability=edge_probability,
        seed=seed,
        num_planted_patterns=3,
    )

    exact_matches, exact_stats = exact_pattern_search_with_stats(graph, pattern)
    random_result = randomized_color_coding_search(graph, pattern, trials=trials, random_seed=seed)
    adaptive_result = adaptive_randomized_search(graph, pattern, trials=trials, random_seed=seed)

    rows = []
    for method, result in [
        ("exact", {"matches": exact_matches, **exact_stats}),
        ("randomized_color_coding", random_result),
        ("adaptive_randomized", adaptive_result),
    ]:
        metrics = evaluate_match_quality(exact_matches, result["matches"])
        planted_metrics = evaluate_match_quality(planted, result["matches"])
        rows.append(
            {
                "method": method,
                "candidates_examined": result["candidates_examined"],
                "matches": result["matches"],
                "recall": metrics["recall"],
                "precision": metrics["precision"],
                "planted_recall": planted_metrics["recall"],
            }
        )
    return rows


if __name__ == "__main__":
    for row in run_experiment_suite():
        print(row)
