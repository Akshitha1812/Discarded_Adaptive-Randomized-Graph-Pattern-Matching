# Large-N Stress Test Report

## Purpose

This experiment asks a different question from the main 50-200-vertex validation: whether the **confirmed adaptive configuration** continues to preserve high recall as graph size increases, and whether any exact-vs-adaptive runtime crossover is still useful once recall is considered.

Confirmed adaptive configuration:

- `alpha = 0.75`
- `role_sample_exponent = 0.65`
- `role_sample_multiplier = 3.0`
- `trials = 20`

Balanced relationship labels were used and approximate average degree was held fixed at 8 or 12 as `n` increased. The 200/400/800 figures below are exploratory three-seed aggregates from the large-N check. The n=1000 figures are a one-seed stress rerun and should not be interpreted with the same statistical strength.

## Three-seed observations

| Model | Avg degree | n | Color recall | Confirmed adaptive recall | Exact runtime (s) | Confirmed adaptive runtime (s) |
|---|---:|---:|---:|---:|---:|---:|
| ER | 8 | 200 | 0.866 | 0.953 | 0.093 | 0.240 |
| ER | 8 | 400 | 0.826 | 0.628 | 0.373 | 0.540 |
| ER | 8 | 800 | 0.854 | 0.273 | 1.655 | 1.217 |
| ER | 12 | 200 | 0.858 | 0.870 | 0.213 | 0.405 |
| ER | 12 | 400 | 0.844 | 0.610 | 0.884 | 0.855 |
| ER | 12 | 800 | 0.874 | 0.294 | 3.637 | 1.831 |
| BA | 8 | 200 | 0.829 | 0.980 | 0.112 | 0.298 |
| BA | 8 | 400 | 0.852 | 0.873 | 0.452 | 0.627 |
| BA | 8 | 800 | 0.878 | 0.561 | 1.929 | 1.382 |
| BA | 12 | 200 | 0.861 | 0.959 | 0.287 | 0.561 |
| BA | 12 | 400 | 0.871 | 0.722 | 1.226 | 1.142 |
| BA | 12 | 800 | 0.869 | 0.447 | 5.071 | 2.558 |

## n=1000 one-seed stress rerun

| Model | Avg degree | Confirmed adaptive recall | Exact runtime (s) | Adaptive runtime (s) | Exact candidates | Adaptive candidates |
|---|---:|---:|---:|---:|---:|---:|
| ER | 8 | 0.2750 | 2.439 | 1.659 | 8,381,582 | 2,997,608 |
| ER | 12 | 0.2067 | 5.540 | 2.424 | 19,950,457 | 4,693,885 |
| BA | 8 | 0.4606 | 3.476 | 1.995 | 11,878,144 | 4,012,907 |
| BA | 12 | 0.3875 | 8.917 | 3.288 | 30,876,552 | 7,282,696 |

## What this shows

The confirmed multiplier-3 method is highly successful in the **validated 50-200 regime**, but the fixed sublinear role-sample budget does not preserve that accuracy indefinitely. The sample budget scales approximately as `3 * D^0.65`, so the fraction of each candidate domain retained decreases as the domain grows.

That creates the observed large-N trade-off:

- search work and runtime grow more slowly;
- adaptive can become faster than exact in some larger regimes;
- however, recall falls substantially at the same time.

Therefore, the current data do **not** establish a high-quality crossover where adaptive is both faster than exact and still maintains at least 0.95 recall. The correct conclusion is that the present fixed sampling schedule eventually becomes too restrictive as candidate domains grow.

## Why this matters

This is useful negative evidence, not a failed project. It identifies the next algorithmic bottleneck: future versions should make the role-sampling budget itself respond to domain growth, graph structure, or observed coverage instead of using one fixed sublinear rule at every scale.

## Scope warning

These large-N results are an exploratory stress study. The main scientific claim of the project should continue to rely on the fully held-out 50-200 validation, where the confirmed multiplier-3 adaptive method achieved about 0.990 recall with lower runtime and fewer candidate assignments than color-coding.
