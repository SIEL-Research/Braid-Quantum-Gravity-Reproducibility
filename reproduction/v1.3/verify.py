"""Run the exact checks in clean subprocesses and compare their reported expressions."""
import json
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
expected = json.loads((base / "expected.json").read_text())
checks = ("two_clocks", "order", "translated", "transverse", "stretch_stationarity",
          "stretch_charges", "normal_flux", "diagonal_wave", "polarization_stationarity",
          "polarization_charges", "braid_history")
if set(checks) != set(expected):
    raise ValueError("Expected record and replay list disagree")
for name in checks:
    print(f"Running {name} ...", flush=True)
    command = [sys.executable, "-E", "-B", str(base / (name + ".py"))]
    run = subprocess.run(command, cwd=base, check=True, text=True, stdout=subprocess.PIPE)
    if json.loads(run.stdout) != expected[name]:
        raise ValueError(f"Changed symbolic result in {name}")
    print(f"{name}: verified", flush=True)
print(f"Verified all {len(checks)} calculations.")
