# NeuroShield interactive notebook laboratory

**S0 synthetic research only.** No real EEG, external datasets, downloaded model weights, personal data, hardware control, clinical inference or helmet safety claims. No new core runtime dependencies.

## Start locally

From a trusted checkout of the repository (Python 3.10–3.12 recommended):

```sh
python -m venv .venv
# macOS / Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m pip install -r notebooks/requirements.txt
python -m jupyter lab
```

Open `notebooks/00_start_here.ipynb`; use the Python 3 kernel from this environment. Run All, then edit parameters or use the manual Run Interact buttons in notebooks 01–03. If widgets do not render, call the corresponding Python function directly. Review code before running any notebook.

| Notebook | What to explore | Workflow |
|---|---|---|
| [00](00_start_here.ipynb) | Audit research map; plot and search catalog | open-eeg-ecosystem |
| [01](01_impact_mechanics.ipynb) | Real repository toy solver; stiffness, damping, convergence | impact-model |
| [02](02_synthetic_eeg_emg.ipynb) | Actual synthetic overlay and session contract; quality thresholds, rejected clocks | synthetic-neural-events |
| [03](03_electrode_observability.ipynb) | Independent fictional forward matrix, singular spectrum, null space | visualization-and-cad (teaching extension) |
| [04](04_personal_reference_and_leakage.ipynb) | Fictional session-held-out baseline, null control, contextual reference | synthetic-neural-events (teaching extension) |

Notebooks 03–04 are stand-alone mathematical teaching demonstrations, not new validated scientific kernels, pretrained models or implementations of draft PRs. They use no real electrode coordinates. The core package remains stdlib-only. Notebook requirements use bounded dependency ranges, not a fully locked environment.

## Reproduce

```sh
python notebooks/check_notebooks.py
python -m neuroshield.research_map audit --root .
python -m unittest discover -s tests -v
```

The check validates notebook schemas, rejects saved outputs, executes every code cell in a fresh Python kernel, and leaves tracked notebook files unchanged. It does not exercise browser widget callbacks, confirm offline dependency installation, or validate physiological or mechanical claims. CI runs the notebook check separately from core tests.

Do not commit executed notebooks, real recordings, credentials, participant metadata, or generated output. Notebook results are examples, not evidence promotion. See [evidence contract](../docs/research-contract.md) and [contributor instructions](../CONTRIBUTING.md).
