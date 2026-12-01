# Domain-Adaptive Sampling-Budget Refinement

## Research question

The coverage-aware experiments showed that a fixed sublinear role-sampling budget,

`S(D) = 3 * D^0.65`,

lost recall as candidate domains grew, while an always-on 50% coverage floor restored recall but added unnecessary work on small graphs. This final refinement asks whether one algorithm can adapt the budget to the *candidate-domain size itself*.

## Final rule

For each pattern role with candidate-domain size `D`, the final tested rule is:

```text
if D < 250:
    S(D) = min(D, max(2k, ceil(3 * D^0.65)))
else:
    S(D) = min(D, max(2k, ceil(3 * D^0.65), ceil(0.50 * D)))
```

with:

- `alpha = 0.75`
- exponent `0.65`
- multiplier `3.0`
- 20 trials
- minimum coverage `0.50`
- coverage activation threshold `250`

The threshold is applied independently to each pattern role. Therefore two graphs with the same `n` can activate coverage differently if their role candidate domains differ.

## Why candidate-domain size, not graph size?

The failure mechanism was tied to the number of eligible candidates per role, not directly to `n`. Fresh domain diagnostics showed approximately:

- n=200: role domains ~156-196
- n=300: role domains ~238-293
- n=400: role domains ~297-390
- n=800: role domains ~605-777
- n=1000: role domains ~761-972

A threshold near 250 therefore leaves the fully validated n<=200 regime unchanged, activates around the transition region near n=300 when domains actually become large, and is fully active in the observed n>=400 failure regime.

## Threshold tuning experiment

Tuning seed base: `818181`. Two repeats per condition. Balanced labels. Models: Erdos-Renyi and Barabasi-Albert. Target average degrees: 8 and 12. Sizes: 200, 400, 800.

Tested thresholds: 250, 300, 350, plus the fixed-budget method and the always-on 50% floor.

### Mean results by n

| n | Method | Recall | Planted recall | Runtime | Candidates |
|---:|---|---:|---:|---:|---:|
| 200 | Fixed confirmed adaptive | 0.9525 | 0.9167 | 0.522 s | 1,037,395 |
| 200 | Domain threshold 250 | 0.9525 | 0.9167 | 0.521 s | 1,037,395 |
| 200 | Always-on 50% floor | 0.9695 | 0.9583 | 0.572 s | 1,160,359 |
| 400 | Fixed confirmed adaptive | 0.7357 | 0.5417 | 1.025 s | 1,918,691 |
| 400 | Domain threshold 250 | **0.9668** | **0.9583** | 2.175 s | 4,638,369 |
| 400 | Domain threshold 300 | 0.9644 | 0.9167 | 2.132 s | 4,520,729 |
| 400 | Domain threshold 350 | 0.9154 | 0.7917 | 1.878 s | 3,910,149 |
| 800 | Fixed confirmed adaptive | 0.3965 | 0.3750 | 2.400 s | 3,871,604 |
| 800 | Domain threshold 250 | **0.9712** | **0.9583** | 10.263 s | 20,760,713 |
| 800 | Always-on 50% floor | 0.9712 | 0.9583 | 9.829 s | 20,760,713 |

Threshold 350 activated too late in some n=400 BA degree-8 / ER degree-8 role domains and lost recall. Threshold 250 was chosen because it preserved the small-domain behavior while activating the proven coverage protection consistently before the observed large-domain recall collapse. Threshold 300 was close but slightly less robust in the transition region.

This threshold is empirical, not theoretically optimal.

## Fresh transition test at n=300

Fresh seed base: `949494`. Two repeats per model/degree regime.

At n=300, some domains are above 250 while BA degree-8 domains remain around 238-240, creating a direct test of partial activation.

### Overall n=300 result

| Method | Recall | Planted recall | Runtime | Candidates |
|---|---:|---:|---:|---:|
| Exact | 1.0000 | 1.0000 | 0.531 s | 1,425,344 |
| Color-coding | 0.8754 | 0.8333 | 3.126 s | 4,997,031 |
| Fixed confirmed adaptive | 0.8431 | 0.7917 | 0.742 s | 1,513,161 |
| **Domain-adaptive threshold 250** | **0.9432** | **0.9167** | **1.201 s** | **2,512,975** |

Relative to color-coding, domain-adaptive search at n=300 achieved:

- +6.78 percentage points recall
- 61.6% lower runtime
- 49.7% fewer candidate assignment attempts

The transition behaved as intended. For BA degree 8, domains stayed below 250 and the algorithm exactly matched the fixed confirmed adaptive path; its recall was 0.8994 versus color-coding 0.8777. For the other n=300 regimes, coverage activated and substantially improved recall.

## Independent fresh hard-case validation

Fresh seed base: `939393`, not used in threshold tuning. Two repeats per condition. Balanced labels. Hard regimes: ER degree 12, BA degree 8, BA degree 12. Sizes: 400 and 800.

### Aggregate fresh validation

| n | Method | Recall | Planted recall | Runtime | Candidates |
|---:|---|---:|---:|---:|---:|
| 400 | Exact | 1.0000 | 1.0000 | 1.056 s | 2,948,411 |
| 400 | Color-coding | 0.8458 | 0.7778 | 6.082 s | 9,782,296 |
| 400 | Fixed confirmed adaptive | 0.7191 | 0.4444 | 1.188 s | 2,197,403 |
| 400 | **Domain-adaptive threshold 250** | **0.9714** | **0.9444** | **2.617 s** | **5,472,230** |
| 800 | Exact | 1.0000 | 1.0000 | 4.468 s | 12,461,855 |
| 800 | Color-coding | 0.8749 | 1.0000 | 24.918 s | 40,418,565 |
| 800 | Fixed confirmed adaptive | 0.4450 | 0.1667 | 2.406 s | 4,163,197 |
| 800 | **Domain-adaptive threshold 250** | **0.9775** | **0.9444** | **11.187 s** | **23,069,482** |

Relative to color-coding:

- n=400: +12.55 percentage points recall, 57.0% lower runtime, 44.1% fewer candidates
- n=800: +10.26 percentage points recall, 55.1% lower runtime, 42.9% fewer candidates

### Fresh per-regime n=800 recall

| Regime | Color-coding | Fixed adaptive | Domain-adaptive 250 |
|---|---:|---:|---:|
| ER degree 12 | 0.8666 | 0.3315 | **0.9567** |
| BA degree 8 | 0.8968 | 0.5343 | **0.9878** |
| BA degree 12 | 0.8613 | 0.4690 | **0.9880** |

In all three fresh hard regimes, the domain-adaptive method had higher recall and lower runtime than color-coding.

## Independent ER degree-8 validation already present in the project

The earlier coverage validation uses seed base `707070`, independent of the threshold tuning seeds. All n=200 role domains were below 250; all n=400/800 domains were above 250. Therefore threshold-250 behavior is exactly the confirmed adaptive method at n=200 and exactly the 50%-coverage method at n=400/800.

| n | Domain-adaptive recall | Color recall | Domain-adaptive runtime | Color runtime |
|---:|---:|---:|---:|---:|
| 200 | **0.9399** | 0.8608 | **0.262 s** | 0.649 s |
| 400 | **0.9892** | 0.8977 | **1.008 s** | 2.448 s |
| 800 | **0.9439** | 0.8954 | **3.851 s** | 9.611 s |

The domain-adaptive method used about 55% fewer candidate assignment attempts than color-coding in these ER degree-8 n=400/800 runs.

## Relationship to the fully held-out 50-200 experiment

The final full-range confirmation previously tested 180 fresh graphs (720 raw method rows) across sizes 50/100/200, both graph models, both label profiles, and five repeats.

Because a role candidate domain can never contain more graph vertices than `n`, every domain in that experiment satisfies `D <= 200 < 250`. The new coverage floor is therefore *never activated* in that experiment. The domain-adaptive algorithm is exactly identical to the already validated multiplier-3 confirmed adaptive configuration there.

It therefore retains the previously verified held-out results:

- recall: **0.989668**
- planted recall: **0.987037**
- precision: **1.000**
- runtime: **0.197329 s**
- candidates: **292,283**

versus color-coding:

- recall: 0.849082
- runtime: 0.300744 s
- candidates: 503,195

Thus the unified rule does not sacrifice the successful 50-200 behavior.

## n=1000 exploratory stress interpretation

At n=1000, all observed role domains are far above 250, so the final domain-adaptive rule is identical to the already tested 50% coverage-aware rule. The one-seed stress observations remain:

- ER degree 8: recall 1.000
- BA degree 8: recall 0.991
- ER degree 12: recall 0.919
- BA degree 12: recall 0.992

These are exploratory one-seed checks and are not treated as the same evidence strength as the fresh multi-seed n=300/400/800 validation.

## What the refinement solved

The project previously needed two manually chosen regimes:

1. multiplier-3 fixed sublinear sampling for n<=200;
2. an always-on 50% floor for larger graphs.

The final rule removes that manual graph-size switch. It uses one algorithm whose sampling budget responds to the actual role candidate-domain size.

The experimental story is now:

1. role-aware sampling beats uninformed color-coding in the original benchmark;
2. larger domains expose a fixed-budget recall collapse;
3. a coverage floor restores large-domain recall;
4. applying that floor everywhere is unnecessary at small domains;
5. a domain-triggered floor preserves small-domain efficiency and activates coverage only when the actual search domain is large.

## What remains unresolved

- Exact pruned search is still faster when high recall is required. In the fresh hard validation, exact averaged 1.056 s versus 2.617 s for domain-adaptive at n=400, and 4.468 s versus 11.187 s at n=800.
- Threshold 250 and coverage 50% are empirically selected, not theoretically derived.
- Large-n evidence still has fewer seeds than the primary 50-200 validation.
- Experiments use one four-vertex labeled cycle on synthetic ER/BA graphs.
- The ER degree-12 n=1000 one-seed stress case still had only 0.919 recall, so the method is not claimed to preserve >=95% recall universally.

## Final recommended configuration

For this project, the final recommended adaptive method is:

```text
alpha = 0.75
role_sample_exponent = 0.65
role_sample_multiplier = 3.0
min_role_coverage = 0.50
coverage_activation_threshold = 250
trials = 20
```

The strongest supported claim is:

> A candidate-domain-triggered coverage budget unifies the successful small-domain and large-domain adaptive strategies. It preserves the previously validated ~99% recall at n<=200, substantially prevents the fixed-budget recall collapse at n=300-800, and remains both more accurate and cheaper than randomized color-coding on fresh large-domain tests. Exact pruned search remains faster in the tested high-accuracy regime.
