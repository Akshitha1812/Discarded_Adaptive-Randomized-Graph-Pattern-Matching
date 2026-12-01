# Coverage-Aware Adaptive Sampling Refinement

This experiment tests the large-N failure mode identified in the earlier stress test: the fixed sublinear sampling budget `3 * D^0.65` samples a shrinking fraction of each role candidate domain as `D` grows.

## Refinement

The adaptive role-sampling budget now optionally supports a minimum domain-coverage floor:

```text
sample_size = min(D, max(3 * D^0.65, rho * D))
```

where `D` is the safe candidate-domain size and `rho` is `min_role_coverage`.

- `rho = 0.0` exactly preserves the previous method.
- The tested coverage-aware refinement uses `rho = 0.50`.
- Scoring, alpha, pattern matching, verification, and trial count are unchanged.

The hypothesis was that large-N recall was collapsing because the sampled fraction became too small, not because role-aware structural scoring itself stopped working.

## Why 50% was tested

At n=800, the confirmed multiplier-3.0 rule was sampling only about 29-31% of large role domains. Floors below 20% therefore had no effect at all. Exploratory probes showed that 40% improved recall but was still inconsistent, while 50% restored high recall across all tested n=800 regimes without the very large cost of a 60% floor.

The 50% value should therefore be understood as an experimentally useful coverage floor for this project, not a universal constant.

## Fresh multi-seed ER degree-8 validation

Balanced labels, 20 trials, alpha=0.75, exponent=0.65, multiplier=3.0, three fresh seeds per size.

| n | Method | Recall | Planted recall | Runtime (s) | Candidates |
|---:|---|---:|---:|---:|---:|
| 200 | Exact | 1.000 | 1.000 | 0.101 | 350,960 |
| 200 | Color-coding | 0.861 | 0.889 | 0.649 | 1,535,813 |
| 200 | Fixed-budget adaptive | 0.940 | 1.000 | 0.262 | 682,131 |
| 200 | Coverage-aware adaptive | 0.909 | 1.000 | 0.266 | 697,043 |
| 400 | Exact | 1.000 | 1.000 | 0.368 | 1,339,548 |
| 400 | Color-coding | 0.898 | 1.000 | 2.448 | 5,959,226 |
| 400 | Fixed-budget adaptive | 0.633 | 0.667 | 0.529 | 1,211,991 |
| 400 | Coverage-aware adaptive | **0.989** | **1.000** | **1.008** | **2,672,061** |
| 800 | Exact | 1.000 | 1.000 | 1.439 | 5,101,788 |
| 800 | Color-coding | 0.895 | 0.778 | 9.611 | 22,709,543 |
| 800 | Fixed-budget adaptive | 0.335 | 0.000 | 1.174 | 2,296,218 |
| 800 | Coverage-aware adaptive | **0.944** | **1.000** | **3.851** | **10,204,166** |

At n=800, relative to color-coding, coverage-aware adaptive achieved:

- +4.85 percentage points recall
- about 60.0% lower runtime
- about 55.1% fewer candidate assignment attempts
- 1.000 planted recall versus 0.778

The fixed-budget adaptive method was faster than exact at n=800, but only because recall had collapsed to 0.335. The coverage-aware variant restores recall, which removes that misleading runtime crossover.

## Fresh hard-case validation

Two fresh seeds per condition, balanced labels. These runs compare exact, the fixed-budget confirmed adaptive method, and the 50% coverage-aware refinement.

| Model | Degree | n | Fixed-budget recall | Coverage-aware recall | Exact time (s) | Coverage-aware time (s) |
|---|---:|---:|---:|---:|---:|---:|
| BA | 8 | 400 | 0.871 | **0.988** | 0.441 | 1.165 |
| BA | 8 | 800 | 0.545 | **0.994** | 2.055 | 5.342 |
| ER | 12 | 400 | 0.586 | **0.957** | 0.851 | 1.916 |
| ER | 12 | 800 | 0.222 | **0.939** | 3.451 | 7.381 |
| BA | 12 | 400 | 0.741 | **0.978** | 1.162 | 2.686 |
| BA | 12 | 800 | 0.471 | **0.986** | 5.757 | 12.461 |

The result is consistent across all tested hard regimes: the fixed-budget rule loses coverage as domains grow, while the 50% floor restores high recall.

## Same-seed n=800 cost probes against color-coding

These are exploratory single-seed comparisons on the same graph for each method. They are included to check whether restored recall simply makes the adaptive method more expensive than color-coding.

| Model | Degree | Color recall | Coverage recall | Color time | Coverage time | Runtime reduction | Candidate reduction |
|---|---:|---:|---:|---:|---:|---:|---:|
| ER | 8 | 0.842 | **0.947** | 10.08 s | **3.92 s** | 61.1% | 55.5% |
| BA | 8 | 0.869 | **0.996** | 10.79 s | **4.94 s** | 54.2% | 42.1% |
| ER | 12 | 0.897 | **0.948** | 19.95 s | **7.53 s** | 62.2% | 51.8% |
| BA | 12 | 0.877 | **0.988** | 25.12 s | **11.26 s** | 55.2% | 35.0% |

Thus, in these n=800 probes, the coverage-aware variant recovered more true matches than color-coding while still using substantially less runtime and search work.

## n=1000 exploratory stress check

One fresh seed per regime. This is a stress check, not a multi-seed statistical claim.

| Model | Degree | Coverage-aware recall | Exact time | Coverage-aware time |
|---|---:|---:|---:|---:|
| ER | 8 | **1.000** | 2.37 s | 6.21 s |
| BA | 8 | **0.991** | 3.29 s | 8.65 s |
| ER | 12 | **0.919** | 5.14 s | 11.66 s |
| BA | 12 | **0.992** | 7.87 s | 17.58 s |

The 50% floor prevents the catastrophic recall collapse seen with the fixed budget at n=1000. The hardest homogeneous dense case, ER degree 12, still falls to about 0.919 recall, showing that a fixed 50% floor is not a universal solution.

## Updated finding

The large-N failure was substantially a **budget-scaling problem**.

The fixed rule `3 * D^0.65` eventually samples too small a fraction of each candidate domain. Introducing a minimum coverage fraction restores high recall at n=400-800 and dramatically improves n=1000 recall.

However, preserving coverage removes the apparent runtime advantage over exact search. Exact remains faster in the tested high-recall regime. Therefore the refined contribution is:

> Role-aware adaptive sampling can outperform randomized color-coding in recall and search cost, but an accuracy-preserving large-N version needs its candidate budget to scale with domain growth. A 50% coverage floor is an effective empirical refinement through n=800 in these tests, though it increases cost and is not universally sufficient at n=1000.

## Scientific interpretation

This refinement separates two effects that were previously mixed together:

1. **Role-aware scoring works:** when enough candidates are allowed into the search, high recall is recovered.
2. **The old budget rule was too aggressive:** the earlier large-N speedup came mainly from examining too little of the candidate space.

So the large-N stress result no longer looks like unexplained algorithm failure. It identifies a concrete accuracy-cost control variable: **candidate-domain coverage**.

## Limitations of this refinement

- The 50% floor was tested on the existing 4-vertex labeled cycle only.
- The strongest multi-seed large-N validation is concentrated at n=400 and n=800.
- n=1000 results are exploratory one-seed stress checks.
- The floor improves recall by doing more work, so it does not beat the exact baseline on runtime.
- A fixed 50% floor is still heuristic and can be insufficient in the hardest n=1000 regime.
- A more principled future method could adapt the coverage target to domain size, uncertainty, or search feedback rather than using one fixed fraction.

## Reproducibility

Implementation support is exposed through:

```python
adaptive_randomized_search(..., min_role_coverage=0.5)
```

and through the benchmark CLI:

```bash
python benchmark.py ... --role-sample-multiplier 3.0 --min-role-coverage 0.5
```

Raw and aggregated validation data are stored in `experiments/coverage_aware_validation/`.
