# Reproduce Braid Quantum Gravity v2.1

Version 2.1 combines the published computational checks in one command.
The scientific inputs, calculations and reference results are unchanged
from [the v2.0 checkout](https://github.com/SIEL-Research/Braid-Quantum-Gravity-Reproducibility/tree/8111c798f40b1cca4b7ea189de76c625185fd59a).

## Run the full suite

Download and extract the **whole repository**, or clone it. Use Python 3.12
from the repository root. On macOS or Linux, create the environment outside
the checkout so the inventory checks scan only the repository.

```sh
python3.12 -m venv ../bqg-env
source ../bqg-env/bin/activate
python -m pip install -r reproduction/v2.1/requirements.txt
python reproduction/v2.1/verify.py
```

After installation the last line is the only command needed. No network,
credentials or Git history are required. Leave assertions enabled. Some
symbolic calculations take several minutes. The program may print
`Running diagonal_wave ...` and continue computing silently.

## What runs

| Stage | Coverage | Where to inspect the checks |
|---|---|---|
| 1 | Reconstruct the eight finite representatives, check the evidence inventory, and run the bundled verifiers and tests. | [Original suite](../../scripts/verify_all.py) and [scope](../../VERIFICATION_SCOPE.md) |
| 1 | Recover the pointing line for all eight matrices and compute the nonzero shift example after (S7). The test compares both JSON outputs to the published values. | [Exact comparisons](../../tests/test_v12_navigation.py) and [v1.2 index](../v1.2/THEOREM_EVIDENCE_INDEX_v1.2.md) |
| 2 | Replay the eleven free-wall and history calculations for (W1)–(W9) and (E1)–(E4). | [Equation guide](../v1.3/README.md) |
| 2 | Check the finite selection conditions, local frame chart, history contrasts and coherent probe for (T1)–(T5). | [Selection guide](../v2.0/README.md) and [equation map](../v2.0/statement_map.json) |

Stage 1 includes the v1.2 tests. Stage 2 calls the v2.0 verifier, which
runs v1.3 internally. Each suite runs once. [Input hashes](inputs.json)
cover the inherited supplements and the v1.2 test driver. They are checked
before and after each stage. The original manifest covers the earlier inventory.

A successful run exits with code 0 and ends with
`BQG v2.1: all published executable checks passed.` A mismatch, a missing
input or a failed subprocess stops the run with a nonzero exit code.
Restore the pinned checkout before retrying. Keep the expected files intact.

## Analytic results

For the general smooth hypersurface-deformation brackets, read the
[derivation](../v1.2/NEW_PROOF_GUIDE.md). For the local perturbative
quantum master equation, see the [proof route](../v1.2/QME_PROOF_ROUTE.md).
The scripts evaluate the specified examples and finite constructions.
The [scope notes](../v1.2/OPEN_INTERFACES.md) distinguish these from
finite-parent questions. Physical realization and experimental tests of
the proposed interpretation require separate evidence.
