# Final Results and Conclusions

This is the authoritative final project summary. Earlier experiment folders are retained for provenance, but the final recommended adaptive method is the **candidate-domain-triggered coverage** configuration described in Section 7.

## 1. Comprehensive baseline

The verified baseline contains 108 graph instances and 324 raw method rows across sizes 50/100/200, densities 0.02/0.04/0.06, Erdos-Renyi and Barabasi-Albert graphs, friend-heavy and balanced labels, and three repeats.

| Method | Runtime | Recall | Planted recall | Candidates | Precision |
|---|---:|---:|---:|---:|---:|
| Exact | 0.106144 s | 1.000000 | 1.000000 | 144,374 | 1.000 |
| Color-coding | 0.696131 s | 0.867501 | 0.873457 | 516,903 | 1.000 |
| Original adaptive | 0.303175 s | 0.942996 | 0.932099 | 166,317 | 1.000 |

The original adaptive method already improved recall and reduced work relative to color-coding, but later diagnosis found recall weaknesses in some n=200 conditions.

## 2. First adaptive refinement: multiplier 3.0

A parameter study showed that sampling breadth mattered much more than small changes to alpha. Increasing only the role-sample multiplier from 2.5 to 3.0 was chosen as the smallest defensible change.

Fresh n=200 confirmation showed:

- recall 0.963687
- planted recall 0.972222
- precision 1.000
- 0 of 12 model/density/profile cells below color-coding recall
- 42.7% less runtime than color-coding
- 48.1% fewer candidate assignment attempts than color-coding

A separate fresh full 50/100/200 validation over 180 graphs gave:

| Method | Recall | Planted recall | Runtime | Candidates |
|---|---:|---:|---:|---:|
| Exact | 1.000000 | 1.000000 | 0.049538 s | 139,243 |
| Color-coding | 0.849082 | 0.844444 | 0.300744 s | 503,195 |
| Original adaptive | 0.947158 | 0.938889 | 0.128007 s | 162,405 |
| Confirmed adaptive, multiplier 3.0 | **0.989668** | **0.987037** | **0.197329 s** | **292,283** |

The multiplier-3.0 method therefore became the confirmed small-domain adaptive configuration.

## 3. Large-domain failure diagnosis

A larger-n stress test showed that the fixed sublinear sample budget

`S(D) = 3 * D^0.65`

samples a decreasing fraction of the role domain as `D` grows. This reduced runtime but caused severe recall loss at larger candidate-domain sizes.

The important finding was that the failure was mainly a **candidate-budget scaling problem**, not evidence that the role-aware structural scoring itself stopped being useful.

## 4. Coverage-aware refinement

Adding a minimum 50% role-domain coverage floor,

`S(D) = min(D, max(3 * D^0.65, 0.50 * D))`,

restored high recall at n=400-1000 in the tested large-domain regimes, but applying the floor everywhere added unnecessary work to small domains.

This motivated the final refinement.

## 5. Final refinement: candidate-domain-triggered coverage

The final method activates the 50% floor only when the *actual role candidate domain* is at least 250 vertices:

```text
if D < 250:
    S(D) = min(D, max(2k, ceil(3 * D^0.65)))
else:
    S(D) = min(D, max(2k, ceil(3 * D^0.65), ceil(0.50 * D)))
```

Final configuration:

- alpha = 0.75
- exponent = 0.65
- multiplier = 3.0
- minimum coverage = 0.50
- coverage activation threshold = 250
- trials = 20

The threshold applies independently to each pattern role, so the method adapts to the actual search-domain size rather than switching on a hard-coded graph `n`.

## 6. Why threshold 250?

Observed role-domain sizes were approximately:

- n=200: 156-196
- n=300: 238-293
- n=400: 297-390
- n=800: 605-777
- n=1000: 761-972

A threshold sweep over 250/300/350 showed:

- n=200: threshold 250 exactly preserves the confirmed multiplier-3 behavior
- n=400: threshold 250 recall 0.9668; threshold 300 recall 0.9644; threshold 350 recall 0.9154
- n=800: all tested thresholds activate and produce recall 0.9712 on the tuning set

Threshold 350 was too late in some n=400 regimes. Threshold 250 was selected as the most conservative transition point that preserves all n<=200 behavior while activating coverage before the observed large-domain collapse.

The threshold remains empirical, not theoretically optimal.

## 7. Fresh validation of the unified method

### n<=200

For any graph with n<=200, a role domain satisfies `D <= n < 250`. Therefore the coverage floor can never activate. The final domain-adaptive method is exactly identical to the already held-out multiplier-3 method over the complete 50/100/200 validation.

It therefore retains:

- recall **0.989668**
- planted recall **0.987037**
- precision **1.000**
- runtime **0.197329 s**
- candidates **292,283**

versus color-coding recall 0.849082, runtime 0.300744 s, candidates 503,195.

### Fresh n=300 transition test

Across both graph models and target average degrees 8/12:

| Method | Recall | Planted recall | Runtime | Candidates |
|---|---:|---:|---:|---:|
| Exact | 1.0000 | 1.0000 | 0.531 s | 1,425,344 |
| Color-coding | 0.8754 | 0.8333 | 3.126 s | 4,997,031 |
| Fixed multiplier-3 adaptive | 0.8431 | 0.7917 | 0.742 s | 1,513,161 |
| **Domain-adaptive 250** | **0.9432** | **0.9167** | **1.201 s** | **2,512,975** |

Relative to color-coding, the final method provided +6.78 percentage points recall, 61.6% lower runtime, and 49.7% fewer candidate assignment attempts.

### Fresh hard n=400 validation

Across ER degree 12, BA degree 8, and BA degree 12 on new seeds:

| Method | Recall | Runtime | Candidates |
|---|---:|---:|---:|
| Exact | 1.0000 | 1.056 s | 2,948,411 |
| Color-coding | 0.8458 | 6.082 s | 9,782,296 |
| Fixed multiplier-3 adaptive | 0.7191 | 1.188 s | 2,197,403 |
| **Domain-adaptive 250** | **0.9714** | **2.617 s** | **5,472,230** |

Versus color-coding: +12.55 percentage points recall, 57.0% lower runtime, 44.1% fewer candidates.

### Fresh hard n=800 validation

| Method | Recall | Runtime | Candidates |
|---|---:|---:|---:|
| Exact | 1.0000 | 4.468 s | 12,461,855 |
| Color-coding | 0.8749 | 24.918 s | 40,418,565 |
| Fixed multiplier-3 adaptive | 0.4450 | 2.406 s | 4,163,197 |
| **Domain-adaptive 250** | **0.9775** | **11.187 s** | **23,069,482** |

Versus color-coding: +10.26 percentage points recall, 55.1% lower runtime, 42.9% fewer candidates.

Fresh n=800 per-regime domain-adaptive recall was:

- ER degree 12: 0.9567
- BA degree 8: 0.9878
- BA degree 12: 0.9880

An independent ER degree-8 seed set produced domain-adaptive recall 0.9892 at n=400 and 0.9439 at n=800 while remaining about 59% faster than color-coding.

## 8. Exploratory n=1000 stress point

At n=1000, every tested role domain exceeds 250, so the final rule is identical to the previously tested 50% floor. One-seed stress checks gave recall:

- ER degree 8: 1.000
- BA degree 8: 0.991
- ER degree 12: 0.919
- BA degree 12: 0.992

These are exploratory, not multi-seed headline results. The ER degree-12 case shows that the final method is not claimed to preserve >=95% recall universally.

## 9. What the final method actually solves

The project no longer needs one manually selected configuration for small graphs and another for large graphs.

The final algorithm uses one role-domain-aware budget:

1. small role domains retain the cheaper validated multiplier-3 sublinear search;
2. once a role domain becomes large enough, coverage protection activates automatically;
3. the activation decision is based on the actual candidate domain, not graph size.

This directly addresses the experimentally observed limitation that a fixed sampling-budget rule did not scale with candidate-domain growth.

## 10. Final defensible conclusion

> In the fully held-out 50-200 benchmark, the final domain-adaptive method is identical to the confirmed multiplier-3 method and retains approximately 99% recall with 100% precision while remaining cheaper than randomized color-coding. As candidate domains grow, a domain-triggered 50% coverage floor substantially prevents the fixed-budget recall collapse. Fresh n=300/400/800 tests show the unified method remains more accurate and substantially cheaper than color-coding. Exact pruned search remains faster when high recall is required, so the contribution is a stronger randomized cost-versus-recall trade-off, not universal dominance over exact search.

## 11. Remaining limitations

- Exact search is still faster in the tested high-recall regime.
- Threshold 250 and the 50% floor are empirically chosen, not theoretically derived.
- Large-n experiments have fewer repeats than the main 50-200 validation.
- The project still uses one four-vertex labeled cycle and synthetic ER/BA graphs.
- The n=1000 ER degree-12 stress case reached only 0.919 recall.

The next logical research step would be to replace the hard threshold/floor pair with a continuously adaptive budget learned or calibrated from domain size and observed search coverage, while retaining the current role-aware structural scoring.
