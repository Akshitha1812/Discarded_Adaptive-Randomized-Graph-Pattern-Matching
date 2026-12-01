# Adaptive Randomized Graph Pattern Matching

Research prototype for finding small **labeled relationship patterns** in large graphs using exact search, randomized color-coding, and an adaptive randomized method.

## Research question

Can adaptive randomization reduce the amount of graph search work while maintaining high pattern-detection accuracy compared with an exact baseline and standard randomized color-coding?

The benchmark measures:

- runtime
- candidate assignments examined
- peak Python memory
- recall and precision against exact ground truth
- recall of deliberately planted patterns

It varies graph size, density, relationship-label distribution, random seed, and graph model. In addition to Erdos-Renyi graphs, the project includes a Barabasi-Albert heavy-tailed model as a simple real-world-style network topology.

## Implemented methods

### 1. Exact baseline

A complete backtracking subgraph search with degree and edge-label pruning. It checks **all valid vertex mappings**, so the answer no longer depends on graph-node ordering.

### 2. Randomized color-coding

Each trial randomly assigns one of `k` colors to every graph vertex, where `k` is the pattern size. The search then looks only for **colorful embeddings**, meaning all `k` matched vertices have distinct colors. Repeating independent colorings increases recall.

### 3. Adaptive randomized search

The proposed method builds role-specific candidate scores from:

- graph degree
- required relationship labels for each pattern role
- local counts of those labels

Each trial samples a limited candidate set for every pattern role using a weighted mixture of exploitation and uniform exploration. `alpha` controls that trade-off.

## Important correctness improvements in this version

- Exact search now considers arbitrary pattern-to-graph mappings instead of only one ordering per vertex subset.
- Randomized color-coding is now actual color-coding, not just shuffled vertex-pool sampling.
- Adaptive search now performs genuinely randomized weighted sampling and uses `alpha`.
- `candidates_examined` now counts attempted candidate assignments rather than simply reporting the number of trials.
- Benchmarks repeat across independent seeds and report variability-ready raw data.
- Peak Python memory is recorded with `tracemalloc`.
- Planted matches are automatically checked against the exact baseline. The benchmark aborts if exact search ever misses one.
- Plots use all benchmark rows rather than only the first result for each method.

## Final authoritative results

For the final verified numbers, confirmed multiplier-3.0 adaptive configuration, and large-n stress-test interpretation, see **`FINAL_RESULTS_AND_CONCLUSIONS.md`**. The older strengthening report is retained as experiment history and may contain superseded intermediate wording.

## Installation

From the project root:

```bash
python -m pip install -r requirements.txt
```

## Quick validation

```bash
python -m pytest -q
```

## Fast benchmark for development

Use this while editing code:

```bash
python benchmark.py --sizes 50 100 --densities 0.02 0.04 --trials 15 --repeats 2 --label-profiles friend_heavy --graph-models erdos_renyi
python plot_results.py
```

## Verified comprehensive baseline command

This is the command corresponding to the comprehensive 108-graph baseline stored in the project:

```bash
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --label-profiles friend_heavy balanced --graph-models erdos_renyi barabasi_albert
python plot_results.py
```

The full run produces:

- `results.json`: every individual run
- `results_aggregated.json`: mean and standard deviation grouped by experimental condition
- `results_summary.png`: compact three-metric presentation summary
- `runtime_by_size.png`
- `candidates_by_size.png`
- `recall_by_size.png`
- `planted_recall_by_size.png`
- `memory_by_size.png`


## Final domain-adaptive sampling refinement

The final recommended adaptive configuration uses the validated multiplier-3 budget for small role domains and activates a 50% coverage floor only when an actual role candidate domain reaches 250 vertices. This unifies the previous small-domain and large-domain configurations without switching on graph size.

```bash
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --label-profiles friend_heavy balanced --graph-models erdos_renyi barabasi_albert --role-sample-multiplier 3.0 --min-role-coverage 0.5 --coverage-activation-threshold 250
```

Final rule per role domain `D`:

```text
D < 250:  sample using 3 * D^0.65
D >= 250: sample at least max(3 * D^0.65, 0.50 * D)
```

See `experiments/domain_adaptive_final/DOMAIN_ADAPTIVE_REFINEMENT_REPORT.md` for the threshold sweep, fresh n=300 transition test, fresh n=400/800 validation, and remaining limitations. Earlier `coverage_aware_validation` experiments are retained as the evidence that motivated this final domain-triggered version.

## Files

- `adaptive_randomized_graph_matching/algorithms.py`: pattern definition, exact search, color-coding, adaptive search, graph generation
- `benchmark.py`: repeated experiments, timing, memory measurement, correctness checks, aggregation
- `plot_results.py`: presentation-ready plots from all result rows
- `tests/test_smoke.py`: correctness and regression tests
- `requirements.txt`: Python dependencies

## Interpreting results

Do not assume in advance that the adaptive method must win every metric. The defensible research conclusion is whatever the repeated experiments show. A useful result may be a trade-off, for example lower search work at the cost of some recall, or improved recall over color-coding at a comparable budget.

Precision should normally be 1.0 because every reported match is explicitly verified against the labeled pattern. Recall is the main accuracy trade-off.

## VS Code note

The project is ordinary Python code with no machine-specific paths. You can replace the corrected source files in your existing VS Code folder and keep your local `.venv`. See `SYNC_WITH_VSCODE.md` for safe copy instructions.

# Final experimental status

The final recommended method is the candidate-domain-triggered adaptive sampler (`alpha=.75`, exponent `.65`, multiplier `3.0`, 20 trials, 50% minimum coverage activated at role-domain size 250). It is exactly identical to the held-out multiplier-3 method for all n<=200, so it preserves the verified 0.989668 mean recall / 1.000 precision result there. Fresh transition and hard-case validation produced 0.9432 recall at n=300, 0.9714 at n=400, and 0.9775 at n=800 while remaining substantially cheaper than color-coding. Exact pruned search remains faster in the high-recall regime. See `FINAL_RESULTS_AND_CONCLUSIONS.md` for the authoritative numbers and `experiments/domain_adaptive_final/DOMAIN_ADAPTIVE_REFINEMENT_REPORT.md` for the final refinement study.
