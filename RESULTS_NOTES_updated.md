# Results notes

## Comprehensive verified baseline

The root `results.json` and `results_aggregated.json` contain 108 graph instances and 324 raw graph-method rows. Recalculated means:

| Method | Runtime (s) | Recall | Planted recall | Candidates | Precision |
|---|---:|---:|---:|---:|---:|
| Exact | 0.106144 | 1.000000 | 1.000000 | 144374 | 1.000 |
| Randomized color-coding | 0.696131 | 0.867501 | 0.873457 | 516903 | 1.000 |
| Adaptive original | 0.303175 | 0.942996 | 0.932099 | 166317 | 1.000 |

The old 27-graph package is preserved in `experiments/baseline_old_single_profile/`.

## Final targeted adaptive configuration

Fresh n=200 confirmation with seed base 30301201 and 10 repeats found:

- Original adaptive: recall 0.839385, 7/12 cells below color-coding.
- Multiplier 3.0 candidate: recall 0.963687, 0/12 cells below color-coding.
- Exponent 0.70 candidate: recall 0.987951, 0/12 cells below color-coding.

The multiplier 3.0 change is preferred because it is the smaller one-parameter change and remains efficient. A 720-row fresh full-range confirmation used seed base 40402402. Confirmed adaptive overall recall was 0.989668 versus 0.849082 for color-coding and 0.947158 for original adaptive. At n=200, confirmed adaptive had 0 recall-loss cells, 42.624% lower runtime, and 48.224% fewer candidates than color-coding.

Alpha=0.75 remains the original heuristic configuration rather than an experimentally proven optimum.
