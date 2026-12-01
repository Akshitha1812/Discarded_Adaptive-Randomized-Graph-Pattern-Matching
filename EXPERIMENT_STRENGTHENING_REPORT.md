> **Final-status note:** This report preserves the chronological experiment history, including intermediate results that were later corrected or superseded. For the authoritative final baseline, confirmed adaptive configuration, and large-N interpretation, use `FINAL_RESULTS_AND_CONCLUSIONS.md`.

# Experiment Strengthening Report

## 1. Baseline reproduction

The existing verified benchmark configuration was preserved before edits. A copy is in `experiments/baseline_verified/`, including `results.json`, `results_aggregated.json`, `RESULTS_NOTES.md`, all PNG plots, Git HEAD, and repository status.

Verified baseline overall means:

| Method | Runtime (s) | Recall | Planted recall | Candidates | Precision |
|---|---:|---:|---:|---:|---:|
| Exact | 0.0947 | 1.000 | 1.000 | 144374 | 1.000 |
| Color-coding | 0.6209 | 0.868 | 0.873 | 516903 | 1.000 |
| Adaptive original | 0.2494 | 0.943 | 0.932 | 166317 | 1.000 |

Baseline scope: 108 graph instances, 324 raw graph-method runs, sizes 50/100/200, densities 0.02/0.04/0.06, Erdos-Renyi and Barabasi-Albert, friend-heavy/balanced labels, 3 repeats, and 20 randomized trials.

## 2. Parameter-sweep methodology

One-factor-at-a-time tuning used 100/200 vertices, both models and label profiles, densities 0.02/0.04/0.06, and 3 independent tuning repeats (tuning seed 9100). Each factor used its listed values while the remaining defaults were held at alpha=0.75, exponent=0.65, multiplier=2.5, and trials=20. Raw and aggregated JSON are in `experiments/parameter_sweep/`; plots are also stored there.

## 3. Complete parameter-sweep tables

Recall and cost are measured over all tuning rows.

### Alpha sweep

| Alpha | Recall mean | Recall std | Runtime mean (s) | Candidates mean | Candidates std |
|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.887656 | 0.150042 | 0.183062 | 212981 | 206842 |
| 0.25 | 0.903142 | 0.125359 | 0.188730 | 220508 | 217102 |
| 0.50 | 0.917121 | 0.117432 | 0.189975 | 225582 | 222391 |
| 0.75 | 0.915974 | 0.113124 | 0.194421 | 233451 | 232654 |
| 1.00 | 0.933743 | 0.102145 | 0.198412 | 239830 | 241104 |

### Role-sample exponent sweep

| Exponent | Recall mean | Recall std | Runtime mean (s) | Candidates mean | Candidates std |
|---:|---:|---:|---:|---:|---:|
| 0.50 | 0.383024 | 0.322499 | 0.067361 | 26784 | 18673 |
| 0.60 | 0.740840 | 0.265216 | 0.121182 | 107743 | 95944 |
| 0.65 | 0.915974 | 0.113124 | 0.195162 | 233451 | 232654 |
| 0.70 | 0.994018 | 0.014622 | 0.344572 | 526513 | 579434 |
| 0.80 | 1.000000 | 0.000000 | 1.536752 | 2873255 | 3796055 |

### Role-sample multiplier sweep

| Multiplier | Recall mean | Recall std | Runtime mean (s) | Candidates mean | Candidates std |
|---:|---:|---:|---:|---:|---:|
| 1.5 | 0.464438 | 0.310163 | 0.080088 | 48883 | 44087 |
| 2.0 | 0.758998 | 0.245353 | 0.123791 | 115708 | 111844 |
| 2.5 | 0.915974 | 0.113124 | 0.191272 | 233451 | 232654 |
| 3.0 | 0.983250 | 0.031250 | 0.287488 | 420929 | 433178 |
| 3.5 | 0.998718 | 0.004657 | 0.436344 | 704604 | 750401 |

### Trial sweep

| Trials | Recall mean | Recall std | Runtime mean (s) | Candidates mean | Candidates std |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.642235 | 0.288144 | 0.049970 | 59107 | 59690 |
| 10 | 0.795529 | 0.209104 | 0.091265 | 117170 | 117181 |
| 20 | 0.915974 | 0.113124 | 0.188938 | 233451 | 232654 |
| 30 | 0.962574 | 0.062650 | 0.275421 | 349777 | 347444 |
| 40 | 0.980605 | 0.036498 | 0.360288 | 466664 | 463658 |

## 4. Pareto analysis

Pareto and cost-quality plots:

- `experiments/parameter_sweep/alpha_vs_recall.png`
- `experiments/parameter_sweep/alpha_vs_runtime.png`
- `experiments/parameter_sweep/alpha_vs_candidates.png`
- `experiments/parameter_sweep/role_sample_exponent_vs_recall.png`, `_runtime.png`, and `_candidates.png`
- `experiments/parameter_sweep/role_sample_multiplier_vs_recall.png`, `_runtime.png`, and `_candidates.png`
- `experiments/parameter_sweep/trials_vs_recall.png`, `_runtime.png`, and `_candidates.png`
- `experiments/parameter_sweep/cost_quality_candidates_recall.png`
- `experiments/parameter_sweep/cost_quality_runtime_recall.png`
- `experiments/parameter_sweep/pareto_analysis.json`

Under the candidate-level mean dominance rule, alpha values 0.25/0.50/1.00 and the high-quality exponent/multiplier/trial choices appear efficient along the recall-cost frontier. Exponent 0.65 and multiplier 2.5 are not clearly dominated by 0.70/3.0 at their lower-cost operating point, but they have lower recall. Trials=20 is Pareto-trade-off sensible but is dominated in candidate count by no configuration while 30 adds recall and cost. The current 0.75 alpha is slightly less recall-oriented than alpha=1.00 while using almost the same cost.

## 5. Parameter-choice justification

- `alpha=0.75`: supported as a reasonable middle trade-off, but not uniquely optimal. Tuning mean recall rises from 0.917 at 0.50 to 0.934 at 1.00; 0.75 is 0.916. Thus 1.00 was more accurate in this sample, at modest extra cost.
- `exponent=0.65`: clearly weak relative to 0.70 for accuracy and is not a high-quality Pareto choice in this sweep: 0.994 recall at 0.70 versus 0.916 at 0.65.
- `multiplier=2.5`: clearly offers less recall than 3.0/3.5. The 3.0 point is a meaningful compromise (0.983 recall) and 3.5 gives 0.999 recall at higher cost.
- `trials=20`: sensible current compromise but 30 improves mean recall substantially (0.963) for 46% more runtime/candidates in the sweep; 40 has further gain at more cost. It is justified as the original presentation setting, not as the maximum-quality choice.
- Clearly poor: exponent 0.50/0.60 and multiplier 1.5/2.0, and 5 trials. These have much lower recall and large variance.
- Current 0.75/0.65/2.5/20 is not a pure cost minimum and is not full maximum quality, but it is near a moderate trade-off. It is Pareto-candidate efficient in its own operating point for some cost comparisons, while higher settings improve recall substantially.

The global tuning-selected candidate was alpha=1.00, exponent=0.70, multiplier=3.0, trials=30. It combines individually observed high-quality directions rather than tuning condition-specific parameters.

## 6. n=200 diagnosis

Detailed raw and detailed cell table:

- `experiments/parameter_sweep/n200_diagnosis_raw.json`
- `experiments/parameter_sweep/n200_diagnosis_aggregated.json`
- `experiments/n200_diagnosis/n200_detailed.json`

Original-adaptive versus color-coding findings:

| Graph model | Density | Profile | Adaptive recall | CC recall | Adaptive runtime (s) | CC runtime (s) | Adaptive candidates | CC candidates | Recall deficit? |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| BA | 0.02 | friend-heavy | 0.884259 | 0.886040 | 0.124832 | 0.163524 | 128571 | 249398 | Yes |
| BA | 0.06 | balanced | 0.826274 | 0.882533 | 0.544539 | 2.078843 | 779603 | 2918123 | Yes |
| BA | 0.06 | friend-heavy | 0.819983 | 0.848387 | 0.563911 | 1.526171 | 713087 | 2382033 | Yes |
| ER | 0.04 | balanced | 0.775094 | 0.892646 | 0.287440 | 0.740015 | 339101 | 1339729 | Yes |
| ER | 0.04 | friend-heavy | 0.766239 | 0.821084 | 0.324303 | 0.842088 | 305108 | 1149598 | Yes |
| ER | 0.06 | balanced | 0.673422 | 0.844285 | 0.489470 | 1.673774 | 623668 | 2739196 | Yes |
| ER | 0.06 | friend-heavy | 0.697280 | 0.861784 | 0.460068 | 1.656184 | 568891 | 2364061 | Yes |

No measured n=200 cell had adaptive runtime or candidate count greater than color-coding. The problem was therefore recall/capture quality rather than search-work excess. Dense Erdos-Renyi conditions showed the largest deficits. The tuning direction (higher exponent/multiplier/alpha/trials) can increase recall but does so at more cost and was not used to optimize individual cells.

## 7. Held-out validation

Fresh validation seed base: 20261130; 5 repeats. Raw data: `experiments/heldout_validation/heldout_raw.json`; aggregate: `experiments/heldout_validation/heldout_aggregated.json`.

Overall fresh-seed means:

| Method | Recall | Planted recall | Precision | Runtime (s) | Candidates | Memory (MB) | Recursive states |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact | 1.000000 | 1.000000 | 1.000 | 0.050324 | 137940 | 0.029760 | 962 |
| Color-coding | 0.864082 | 0.868519 | 1.000 | 0.328714 | 498461 | 0.172788 | 8689 |
| Original adaptive | 0.946105 | 0.942593 | 1.000 | 0.132111 | 162688 | 0.266994 | 3095 |
| Selected adaptive | 1.000000 | 1.000000 | 1.000 | 0.594216 | 1013198 | 0.604554 | 11809 |

Versus color-coding: selected recall +15.73%, runtime +80.77%, candidates +103.27%, planted recall +15.14 percentage points; versus original adaptive: selected recall +5.70 percentage points, runtime +349.78%, candidates +522.80%, planted recall +5.74 percentage points.

n=200 fresh-seed means:

| Method | Recall | Runtime (s) | Candidates | Memory (MB) | Recursive states |
|---|---:|---:|---:|---:|---:|
| Exact | 1.000 | 0.138297 | 393956 | 0.053080 | 2504 |
| Color-coding | 0.859607 | 0.913362 | 1391755 | 0.265592 | 21869 |
| Original adaptive | 0.843892 | 0.310491 | 397483 | 0.378159 | 5949 |
| Selected adaptive | 1.000 | 1.525016 | 2641781 | 1.170136 | 26058 |

The selected candidate improved recall on fresh seeds but lost the efficiency advantage that made the original adaptive method attractive. It is therefore retained as an experimental high-recall configuration, not silently promoted as the default.

## 8. Scalability results

The scalability study held approximate average degree constant. Erdos-Renyi used p=degree/(n-1); Barabasi-Albert used m=degree/2 rounded. It covered n=200/400/800, degrees 4/8/12, both models, 3 seeds, and a balanced-label one-pattern stress case.

Raw: `experiments/scalability/scalability_raw.json`; aggregate: `experiments/scalability/scalability_aggregated.json`.

A runtime crossover of adaptive versus exact was observed at n=800 in larger-degree regimes:

- Erdos-Renyi degree 12: exact 2.344 s, adaptive 1.728 s, CC 12.645 s, adaptive recall 0.159.
- Barabasi-Albert degree 8: exact 1.437 s, adaptive 1.253 s, CC 6.836 s.
- Barabasi-Albert degree 12: exact 3.247 s, adaptive 1.718 s, CC 14.516 s, adaptive recall 0.297.

All first observed adaptive-faster-than-exact points occur at n=800 because n=200/400 did not cross in the measured data. No claim is made beyond n=800. Even where adaptive had lower runtime, it had much lower recall and candidates; exact remained the fastest at most points and was fastest in all low-degree cases measured.

## 9. Comparison with original adaptive

On tuning data, the original 0.75/0.65/2.5/20 configuration is a low-cost and high-accuracy-vs-color-coding trade-off relative to exact. On fresh seeds it retained precision=1.000 and lower cost than the selected high-recall setting, but selected adaptive achieved perfect measured recall. The original remains visible and remains the reproducible default.

## 10. Negative or unexpected results

- Exact was not generally replaced as fastest: it remained fastest in the majority of scaling points.
- Adaptive could be faster than exact at n=800 for degree 12 ER and degree 8/12 BA, but recall fell sharply.
- Increasing role subsampling or trials improves recall in tuning but dramatically increases work.
- Some n=200 recall deficits remain: in tuned 3-seed n=200 cells, adaptive recall was below color-coding in 7 of 12 model/density/profile cells, but adaptive was never slower or candidate-higher than color-coding in this diagnosis.
- No statistical significance claim is made; only descriptive means and standard deviations are reported.

## 11. Updated defensible conclusions

- The original adaptive method is accurate and work-efficient in the baseline, but it is not universally better than color-coding at n=200.
- Alpha=0.75 is defensible but alpha=1.00 has higher tuning recall.
- Exponent=0.65 is a moderate-cost choice, while 0.70 improves recall.
- Multiplier=2.5 is a moderate-cost choice; 3.0/3.5 improve recall.
- Trials=20 is sensible but 30/40 improve recall at expected linear cost.
- The selected alternative provides perfect fresh-seed recall in this generated benchmark, but its cost is much higher.
- Runtime crossovers with exact exist only exploratory at n=800; they do not support extrapolation or adaptive recall superiority.

## 12. Updated limitations

The selected high-recall configuration has not been tested in every random regime outside the measured benchmark. Runtime measurements include Python/tracemalloc overhead and one machine. Graphs are synthetic; planted embeddings are guaranteed but results are not formal asymptotic claims. Parameter sweeps are one-factor-at-a-time, not a full interaction grid. No statistical significance test was run. Standard deviations are descriptive. Optional 5-node pattern complexity was not run because it would require separate generator and planted-occurrence verification changes.

## 13. New/modified files

- `benchmark.py`: explicit alpha/exponent/multiplier/output directory support.
- `adaptive_randomized_graph_matching/algorithms.py`: exponent/multiplier parameters for role subsampling, validation, and default-preserving behavior.
- `tests/test_smoke.py`: default and explicit adaptive parameter regressions.
- `experiments/run_experiment_study.py`: parameter sweeps and n=200 reference data.
- `experiments/analyze_experiments.py`: parameter plots, Pareto data, n=200 table.
- `experiments/run_heldout_validation.py`: fresh-seed 4-method validation.
- `experiments/run_scalability.py`: constant-average-degree 200/400/800 scaling.
- `EXPERIMENT_COMMANDS.md`: exact reproducible commands.
- `EXPERIMENT_STRENGTHENING_REPORT.md`: this report.

## Final scientific cleanup addendum

### Correct comprehensive baseline

The old 27-graph, Erdos-Renyi/friend-heavy package was archived in `experiments/baseline_old_single_profile/`. The rerun used 108 graph instances and produced 324 raw method rows. Recalculated root means are:

| Method | Runtime (s) | Recall | Planted recall | Candidates | Precision |
|---|---:|---:|---:|---:|---:|
| Exact | 0.106144 | 1.000000 | 1.000000 | 144374.175926 | 1.000 |
| Randomized color-coding | 0.696131 | 0.867501 | 0.873457 | 516902.916667 | 1.000 |
| Adaptive original | 0.303175 | 0.942996 | 0.932099 | 166317.194444 | 1.000 |

The old 27-graph data is preserved and not silently mixed into this baseline. Root `results.json` and `results_aggregated.json` now match the comprehensive package.

### Corrected scalability label distribution

The bugged scalability outputs were moved to `experiments/scalability_old_label_bug/`. Scalability was rerun with exact balanced labels (`friend=1/3`, `coworker=1/3`, `family=1/3`) using the shared categorical sampler.

In corrected data, adaptive never beats exact on recall. Measured adaptive-faster-than-exact crossings at n=800 or lower are:

- Barabasi-Albert, target degree 12: n=400, exact 1.1711 s, adaptive 0.9288 s, adaptive recall 0.493. Preceding n=200 exact 0.2747 s versus adaptive 0.4902 s.
- Erdos-Renyi, target degree 12: n=800, exact 3.6632 s, adaptive 1.9533 s, adaptive recall 0.130. Preceding n=400 exact 0.9774 s versus adaptive 1.0741 s.
- Barabasi-Albert, target degree 8: n=800, exact 1.7690 s, adaptive 1.4159 s, adaptive recall 0.358. Preceding n=400 exact 0.4455 s versus adaptive 0.6233 s.
- Barabasi-Albert, target degree 12: n=800, exact 4.7877 s, adaptive 2.2022 s, adaptive recall 0.259. Preceding n=400 exact 1.1711 s versus adaptive 0.9288 s.

No crossover is claimed beyond measured n=800.

### Why adaptive recall degraded at n=200

Fresh n=200 confirmation supports insufficient role-sampling growth as the most likely explanation. With 10 fresh repeats and seed base 30301201, the original adaptive method (0.65 exponent, 2.5 multiplier) had mean recall 0.839385 and 7 recall losses across 12 model/density/profile cells. Candidate A (multiplier 3.0) reached 0.963687 recall with 0 losses. Candidate B (exponent 0.70) reached 0.987951 recall with 0 losses.

This supports a role-domain subsampling-budget mechanism: increasing the number of candidates retained per role improves coverage as n=200 candidate domains grow. This remains a measured interpretation, not a proof of asymptotic behavior.

### Final n=200 targeted confirmation

Seed base: 30301201; 10 repeats; 600 raw rows; 12 graph-model/density/profile cells.

| Method | Recall | Planted recall | Precision | Runtime (s) | Candidates | Memory (MB) | Recursive states |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact | 1.000000 | 1.000000 | 1.000 | 0.128142 | 393345 | 0.052653 | 2510 |
| Color-coding | 0.858870 | 0.852778 | 1.000 | 0.803396 | 1387299 | 0.268012 | 21835 |
| Original adaptive | 0.839385 | 0.816667 | 1.000 | 0.293358 | 395696 | 0.375125 | 5922 |
| Candidate A, multiplier 3.0 | 0.963687 | 0.972222 | 1.000 | 0.460299 | 719322 | 0.632997 | 9039 |
| Candidate B, exponent 0.70 | 0.987951 | 0.975000 | 1.000 | 0.551899 | 923141 | 0.677110 | 10787 |

Candidate A:
- 0 of 12 cells below color-coding recall
- mean recall difference versus color-coding: +0.104818
- runtime reduction versus color-coding: 42.71% mean; 2 of 12 low-density cells had higher runtime
- candidate reduction versus color-coding: approximately 48.15% mean

Candidate B:
- 0 of 12 cells below color-coding recall
- mean recall difference versus color-coding: +0.129082
- runtime and candidate reductions were cell-dependent; at low-density Barabasi-Albert and Erdos-Renyi cases, it could be slower than color-coding

The defensible choice is **Candidate A**: it is the smaller one-parameter change, eliminates fresh-seed recall losses, and remains more efficient than color-coding on 10 of 12 cells.

### Full-range confirmation

Because Candidate A validated at n=200, it was tested across 50/100/200, both models, both profiles, 3 densities, and 5 fresh repeats using seed base 40402402. This produced 720 raw rows.

Overall:

| Method | Recall | Planted recall | Precision | Runtime (s) | Candidates | Memory (MB) | Recursive states |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact | 1.000000 | 1.000000 | 1.000 | 0.049538 | 139243 | 0.029180 | 969 |
| Color-coding | 0.849082 | 0.844444 | 1.000 | 0.300744 | 503195 | 0.171941 | 8755 |
| Original adaptive | 0.947158 | 0.938889 | 1.000 | 0.128007 | 162405 | 0.264858 | 3086 |
| Confirmed adaptive, multiplier 3.0 | 0.989668 | 0.987037 | 1.000 | 0.197329 | 292283 | 0.356828 | 4545 |

By size:

| Size | Exact recall/runtime/candidates | CC recall/runtime/candidates | Original recall/runtime/candidates | Confirmed recall/runtime/candidates |
|---:|---|---|---|---|
| 50 | 1.000 / 0.001853 s / 1339 | 0.839914 / 0.007189 s / 8784 | 1.000 / 0.018566 s / 17692 | 1.000 / 0.020662 s / 24694 |
| 100 | 1.000 / 0.008204 s / 18021 | 0.814899 / 0.058306 s / 93821 | 0.997391 / 0.065003 s / 71508 | 1.000 / 0.091241 s / 123681 |
| 200 | 1.000 / 0.138558 s / 398368 | 0.892432 / 0.836737 s / 1406980 | 0.844083 / 0.300453 s / 398014 | 0.969005 / 0.480086 s / 728474 |

Fresh n=200 full-range validation gave 0 confirmed-adaptive cells below color-coding recall. Confirmed adaptive runtime was 42.624% lower than color-coding and candidates were 48.224% lower.

### Alpha interpretation cleanup

Alpha=0.75 is the original heuristic configuration, not experimentally optimal. Tuning mean recall was 0.9171 at alpha=0.50 and 0.9160 at alpha=0.75; at 0.50 runtime and candidate cost were slightly lower. The parameter sweep therefore supports describing sampling-budget changes as much more consequential than changing alpha.
