"""Validate and execute only the committed S0 teaching notebook allowlist."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
EXPECTED = (
    "00_start_here.ipynb",
    "01_impact_mechanics.ipynb",
    "02_synthetic_eeg_emg.ipynb",
    "03_electrode_observability.ipynb",
    "04_personal_reference_and_leakage.ipynb",
)

def main():
    assert {p.name for p in HERE.glob("*.ipynb")} == set(EXPECTED)
    for name in EXPECTED:
        path = HERE / name
        assert not path.is_symlink()
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        assert book.metadata.neuroshield.evidence_tier == "S0"
        assert all(not c.outputs and c.execution_count is None
                   for c in book.cells if c.cell_type == "code"), name
        NotebookClient(book, timeout=180, kernel_name="python3",
                       allow_errors=False, resources={"metadata": {"path": str(HERE)}}).execute()
        print(f"PASS: {name}", flush=True)

if __name__ == "__main__":
    main()
