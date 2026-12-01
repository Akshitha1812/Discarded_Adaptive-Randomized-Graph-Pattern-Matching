# Sync this corrected version with your existing VS Code folder

Your screenshot shows the local project at approximately:

`C:\Users\bsaks\Randomized_project`

The safest approach is to keep your local virtual environment and replace only the project source/result files.

## Option A: Simple Windows Explorer replacement

1. Close any running benchmark/test process in VS Code.
2. Make a backup copy of your current `Randomized_project` folder.
3. Extract the corrected ZIP.
4. In the corrected folder, copy these into your existing VS Code project:
   - `adaptive_randomized_graph_matching\`
   - `tests\`
   - `benchmark.py`
   - `plot_results.py`
   - `README.md`
   - `requirements.txt`
   - `SYNC_WITH_VSCODE.md`
5. Choose **Replace files in the destination** when Windows asks.
6. Do **not** copy `.venv` from the ZIP over your existing `.venv`.
7. Re-open the existing folder in VS Code.
8. In the VS Code terminal run:

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python benchmark.py --sizes 50 100 --densities 0.02 0.04 --trials 15 --repeats 2 --label-profiles friend_heavy --graph-models erdos_renyi
python plot_results.py
```

## Option B: PowerShell copy while preserving `.venv`

Assume the corrected ZIP was extracted to Downloads as:

`C:\Users\bsaks\Downloads\Randomized_project_corrected\Randomized_project`

Run:

```powershell
$src = "C:\Users\bsaks\Downloads\Randomized_project_corrected\Randomized_project"
$dst = "C:\Users\bsaks\Randomized_project"

Copy-Item "$src\adaptive_randomized_graph_matching" $dst -Recurse -Force
Copy-Item "$src\tests" $dst -Recurse -Force
Copy-Item "$src\benchmark.py" $dst -Force
Copy-Item "$src\plot_results.py" $dst -Force
Copy-Item "$src\README.md" $dst -Force
Copy-Item "$src\requirements.txt" $dst -Force
Copy-Item "$src\SYNC_WITH_VSCODE.md" $dst -Force
```

This leaves `C:\Users\bsaks\Randomized_project\.venv` untouched.

## If you edited the VS Code copy after sending the ZIP

Before replacing files, use VS Code's Source Control or a diff tool to compare your local changes. If the only local changes were generated `results.json` / PNG files, you can safely regenerate those from the corrected code.

For future work, Git is the easiest way to keep versions aligned. Initialize the project once with `git init`, commit a known-good version, and then changes made locally are easy to compare or revert.
