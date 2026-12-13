"""Run all inherited v1.3 checks, then compare the finite and local v2.0 results."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit("Assertions must be enabled. Run without -O or PYTHONOPTIMIZE.")
sys.dont_write_bytecode = True

import controls
import contrast
import run
import spectral
import wall_check

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_inputs():
    for path, digest in read(HERE / "inputs.json")["sha256"].items():
        if sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed baseline input: {path}")


def canonical(value):
    return json.dumps(json.loads(json.dumps(value)), sort_keys=True, allow_nan=False)


def compare(actual, expected):
    if set(actual) != set(expected):
        raise ValueError("Different result groups")
    for key, result in actual.items():
        if canonical(result) != canonical(expected[key]):
            raise ValueError(f"Changed v2.0 result: {key}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, help="Write a new JSON file with all v2.0 results")
    args = cli.parse_args()
    if args.output and args.output.exists():
        cli.error("Please specify a new output file")
    check_inputs()
    expected = read(HERE / "expected.json")
    control = controls.evaluate()
    compare({"synthetic": control}, {"synthetic": expected["synthetic"]})
    print("Synthetic controls verified. Running v1.3 ...", flush=True)
    prior = HERE.parent / "v1.3"
    subprocess.run([sys.executable, "-E", "-B", str(prior / "verify.py")], cwd=ROOT, check=True)
    check_inputs()
    # v1.3 just compared every field of the history record to the live computation.
    history = read(prior / "expected.json")["braid_history"]["sectors"]
    source = read(HERE.parent / "v1.2" / "crossings.json")
    data = run.evaluate(source, history)
    data["synthetic"] = control
    data["spectral"] = spectral.evaluate(source, data["operators"], data["selection"])
    data["chart"] = wall_check.evaluate()
    data["contrast"] = contrast.evaluate(source)
    check_inputs()
    compare(data, expected)
    print("T1: 25 columns reconstructed in each of", len(data["operators"]), "sectors")
    print("T2: sector sets", data["selection"])
    print("T3: local chart and frame checks, slope difference", data["chart"]["order"])
    for key, pair in data["histories"].items():
        a, b = (Fraction(row["prob"]) for row in pair)
        print(f"C.6 / T4: {key}: AAB={a}, BAA={b}, difference={a-b}")
    for sector, row in data["contrast"].items():
        prob = Fraction(row["plus_numerator"], row["denominator"])
        print(f"T5: s={sector}, plus probability={prob}")
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
    print("All v2.0 result groups matched.")


if __name__ == "__main__":
    main()
