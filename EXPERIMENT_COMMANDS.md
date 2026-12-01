# Reproducible Experiment Commands

Run from the project root (`Randomized_project/`).

## Baseline preservation and tests

```powershell
python -m pytest -q
New-Item -ItemType Directory -Force experiments/baseline_verified
Copy-Item results.json, results_aggregated.json, RESULTS_NOTES.md, *.png experiments/baseline_verified/ -Force
git rev-parse HEAD | Out-File -Encoding ascii experiments/baseline_verified/git_state.txt
git status --porcelain=v1 | Out-File -Encoding ascii experiments/baseline_verified/git_status.txt
```

## Parameterized benchmark

```powershell
python benchmark.py --sizes 50 100 200 --densities 0.02 0.04 0.06 --trials 20 --repeats 3 --seed 42 --label-profiles friend_heavy balanced --graph-models erdos_renyi barabasi_albert --alpha 0.75 --role-sample-exponent 0.65 --role-sample-multiplier 2.5 --output-dir experiments/example_benchmark
```

## One-factor-at-a-time parameter sweep

```powershell
python -m experiments.run_experiment_study --tuning-seed 9100 --output-dir experiments/parameter_sweep
python -m experiments.analyze_experiments
```

The sweep covers 100/200 vertices, densities 0.02/0.04/0.06, both graph models, both label profiles, and 3 tuning repeats. It varies one factor at a time around alpha=0.75, exponent=0.65, multiplier=2.5, and trials=20.

## Held-out validation

Selected tuning candidate: alpha=1.00, exponent=0.70, multiplier=3.0, trials=30.

```powershell
python -m experiments.run_heldout_validation --seed 20261130 --repeats 5 --alpha 1.0 --role-sample-exponent 0.70 --role-sample-multiplier 3.0 --trials 30 --output-dir experiments/heldout_validation
```

## Constant-average-degree scalability

```powershell
python -m experiments.run_scalability --seed 88000 --alpha 0.75 --role-sample-exponent 0.65 --role-sample-multiplier 2.5 --trials 20 --output-dir experiments/scalability
```

## Corrected scalability

```powershell
python -m experiments.run_scalability --seed 88000 --alpha 0.75 --role-sample-exponent 0.65 --role-sample-multiplier 2.5 --trials 20 --output-dir experiments/scalability
```

## Final n=200 confirmation

```powershell
python -m experiments.run_final_confirmation_n200 --seed 30301201 --repeats 10 --output-dir experiments/final_confirmation_n200
```

## Fresh full-range confirmation

```powershell
python -m experiments.run_final_confirmation_full --seed 40402402 --repeats 5 --output-dir experiments/final_confirmation_full
```

## Final verification

```powershell
python -m pytest -q
```
