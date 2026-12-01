# Final reproducible commands

```powershell
python -m pytest -q
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --label-profiles friend_heavy balanced --graph-models erdos_renyi barabasi_albert
python plot_results.py
python -m experiments.run_scalability --seed 88000 --alpha 0.75 --role-sample-exponent 0.65 --role-sample-multiplier 2.5 --trials 20 --output-dir experiments/scalability
python -m experiments.run_final_confirmation_n200 --seed 30301201 --repeats 10 --output-dir experiments/final_confirmation_n200
python -m experiments.run_final_confirmation_full --seed 40402402 --repeats 5 --output-dir experiments/final_confirmation_full
```

Seed bases are intentionally separate: tuning 9100, old heldout 20261130, n=200 final confirmation 30301201, scalability 88000, full-range final confirmation 40402402.

## Coverage-aware adaptive refinement

The final large-domain refinement is exposed through `--min-role-coverage` while preserving the previous behavior at 0.0.

Example API-equivalent benchmark configuration:

```bash
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --label-profiles friend_heavy balanced --graph-models erdos_renyi barabasi_albert --alpha 0.75 --role-sample-exponent 0.65 --role-sample-multiplier 3.0 --min-role-coverage 0.5
```

Large-domain validation scripts:

```bash
PYTHONPATH=. python experiments/run_coverage_aware_validation.py
PYTHONPATH=. python experiments/run_coverage_aware_hardcases.py
PYTHONPATH=. python experiments/run_coverage_aware_n1000_stress.py
```

See `experiments/coverage_aware_validation/COVERAGE_AWARE_REFINEMENT_REPORT.md` for scope and interpretation.

## Final domain-adaptive refinement

Run all tests:

```bash
python -m pytest -q
```

Run the final recommended configuration through the standard benchmark:

```bash
python benchmark.py \
  --sizes 50 100 200 \
  --densities 0.02 0.04 0.06 \
  --trials 20 \
  --repeats 3 \
  --label-profiles friend_heavy balanced \
  --graph-models erdos_renyi barabasi_albert \
  --alpha 0.75 \
  --role-sample-exponent 0.65 \
  --role-sample-multiplier 3.0 \
  --min-role-coverage 0.5 \
  --coverage-activation-threshold 250
```

Reproduce the threshold sweep:

```bash
PYTHONPATH=. python experiments/run_domain_adaptive_threshold_sweep.py
```

Reproduce fresh hard-case validation:

```bash
PYTHONPATH=. python experiments/run_domain_adaptive_fresh_validation.py
```

Reproduce the n=300 transition test:

```bash
PYTHONPATH=. python experiments/run_domain_adaptive_transition_n300.py
```

The final report is:

`experiments/domain_adaptive_final/DOMAIN_ADAPTIVE_REFINEMENT_REPORT.md`
