"""Run every published BQG verification suite from a single checkout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STAGES = (
    ("Finite source, evidence inventory and v1.2 pointing and S7", "scripts/verify_all.py"),
    ("v1.3 free wall and histories, then v2.0 selection and probes",
     "reproduction/v2.0/verify.py"),
)


def check_inputs():
    pins = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))["sha256"]
    for name, expected in pins.items():
        path = ROOT / name
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Missing or changed reference file: {name}")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    if not __debug__:
        raise SystemExit("Assertions must be enabled. Run without -O or PYTHONOPTIMIZE.")
    check_inputs()
    for index, (title, script) in enumerate(STAGES, 1):
        print(f"\n[{index}/{len(STAGES)}] {title}", flush=True)
        result = subprocess.run([sys.executable, "-E", "-B", script], cwd=ROOT)
        if result.returncode:
            raise SystemExit(f"Verification failed in {script} (exit {result.returncode})")
        check_inputs()
    print("\nBQG v2.1: all published executable checks passed.")


if __name__ == "__main__":
    main()
