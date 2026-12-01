# Final superseding scientific update

**The comprehensive 108-graph baseline replaces the older 27-graph package below.** The old package remains archived in `experiments/baseline_old_single_profile/`.

Recalculated comprehensive baseline (324 raw rows):

| Method | Runtime (s) | Recall | Planted recall | Candidates | Precision |
|---|---:|---:|---:|---:|---:|
| Exact | 0.106144 | 1.000000 | 1.000000 | 144374 | 1.000 |
| Randomized color-coding | 0.696131 | 0.867501 | 0.873457 | 516903 | 1.000 |
| Adaptive original | 0.303175 | 0.942996 | 0.932099 | 166317 | 1.000 |

Fresh n=200 confirmation seed base: 30301201, 10 repeats. Candidate A (multiplier 3.0) had 0.963687 recall and 0/12 losses versus color-coding. Candidate B (exponent 0.70) had 0.987951 recall and 0/12 losses. Candidate A is preferred as the smaller change. Full-range fresh confirmation seed base: 40402402, 5 repeats, 720 rows: confirmed adaptive recall 0.989668, original adaptive 0.947158, color-coding 0.849082. At n=200 it had 0 losses, 42.624% lower runtime, and 48.224% fewer candidates than color-coding.

---

# Current validated results

The included `results.json`, `results_aggregated.json`, and PNG files were regenerated from the corrected implementation using:

```bash
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --label-profiles friend_heavy --graph-models erdos_renyi
python plot_results.py
```

These are representative synthetic-network results, not the optional comprehensive two-model/two-label-profile experiment.

## Overall means across the included runs

| Method | Mean runtime | Mean recall | Mean planted recall | Precision |
|---|---:|---:|---:|---:|
| Exact | 0.142 s | 1.000 | 1.000 | 1.000 |
| Randomized color-coding | 0.610 s | 0.886 | 0.914 | 1.000 |
| Adaptive randomized | 0.237 s | 0.936 | 0.963 | 1.000 |

## By graph size

### 50 vertices

- Exact: recall 1.000, about 1,106 candidate assignments
- Color-coding: recall 0.881, about 7,511 candidate assignments
- Adaptive: recall 1.000, about 15,236 candidate assignments

At this small size, exact search is clearly preferable. Randomization adds overhead without providing a benefit.

### 100 vertices

- Exact: recall 1.000, about 17,233 candidate assignments
- Color-coding: recall 0.925, about 91,396 candidate assignments
- Adaptive: recall 1.000, about 63,739 candidate assignments

Adaptive search reaches full mean recall here, but exact search is still faster.

### 200 vertices

- Exact: recall 1.000, about 346,526 candidate assignments
- Color-coding: recall 0.850, about 1,264,337 candidate assignments
- Adaptive: recall 0.807, about 330,680 candidate assignments

At the largest tested size, adaptive search examines slightly fewer candidate assignments than exact search and far fewer than color-coding, but it pays for that reduction with lower recall. This is a useful research trade-off to discuss.

## Defensible presentation conclusion

The corrected experiments do **not** justify saying that adaptive randomization universally beats exact search. Instead, they show:

1. Exact pruned search is strongest on small sparse graphs.
2. Standard color-coding has good recall but substantial repeated-search overhead in this implementation.
3. Adaptive search can improve the randomized trade-off. Across these runs it achieved higher overall recall than standard color-coding while using much less runtime and search work, although recall falls at the largest graph size.
4. The adaptive sampling budget is therefore a meaningful parameter: increasing it should improve recall but increase runtime/candidate work.

That is a stronger research story than claiming a win that the data does not support.
