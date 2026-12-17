# Braid Quantum Gravity — Public Reproduction Repository

This repository contains public data and code for independently reconstructing
and testing computational claims made in the Subjectivity-Intersection Braid
Quantum Gravity preprint series. The original evidence inventory is aligned with v1.0.

The paper and the reproduction package have different roles:

- the paper states definitions, principal equations, scoped theorem claims and
  interpretation boundaries;
- this repository stores machine-readable inputs, executable checks, expected
  outputs and tests.

The [preprint series is archived on Zenodo](https://doi.org/10.5281/zenodo.23047902).
Use the version-specific paper record for manuscript citations.

## Version 2.1 — run all published checks

Use the [v2.1 guide](reproduction/v2.1/README.md) for setup, the
equation map and the analytic proof references. Start with the full
checkout and a fresh Python 3.12 environment outside the repository.
Run these commands at the repository root.

    python -m pip install -r reproduction/v2.1/requirements.txt
    python reproduction/v2.1/verify.py

This runs the original source and evidence suite, the v1.2 pointing and
shift examples, all eleven v1.3 calculations and the v2.0 checks for
T1–T5. The individual commands below remain available for narrower runs.

## Version 2.0 braid selection and shared spacetime

The [v2.0 reproduction guide](reproduction/v2.0/README.md) maps equations
T1–T5 to code and reference outputs. It explains how to distinguish the two
reference-preserving crossings and why the event-matching condition matters.
The command below also replays all eleven [v1.3 free-wall and history
calculations](reproduction/v1.3/README.md). Use Python 3.12.

    python -m pip install -r reproduction/v2.0/requirements.txt
    python reproduction/v2.0/verify.py

The operational conditions select sector 5 in the fixed family. All eight
representatives remain in the geometric comparison. The ideal projection
probabilities are conditional predictions.

## Version 1.3 free-wall sector

The [free-wall reproduction guide](reproduction/v1.3/README.md) maps equations
W1–W9 and E1–E4 to executable checks. It covers phase clocks, shear, the
stretch–tilt commutator, lower-wall work and the comparisons in Appendix C.
From the repository root with Python 3.12:

    python -m pip install -r reproduction/v1.3/requirements.txt
    python reproduction/v1.3/verify.py

## Version 1.2 interior and finite-source results

The [complete v1.2 theorem and evidence index](reproduction/v1.2/THEOREM_EVIDENCE_INDEX_v1.2.md)
covers every slot in the v1.2 manuscript's Appendix C and C.1. Each row
gives the current paper locator and the public route to its source, proof,
code, or open obligation. The [v1.2 reproduction instructions](reproduction/v1.2/README.md)
give the commands for the exact checks.

## Archived version 1.0 inventory

All 53 theorem-like statements in v1.0 are indexed in
[`THEOREM_EVIDENCE_INDEX_v1.0.md`](THEOREM_EVIDENCE_INDEX_v1.0.md). Every row
opens a dedicated, self-contained English evidence page under
[`evidence/statements/`](evidence/statements/README.md). The reader-facing
route does not terminate in a private research repository, an internal task
page, or a Japanese-only audit. Each entry terminates in one of three public
evidence classes:

- repository-local executable code and frozen result artifacts;
- a repository-local analytic proof;
- a checked reduction to a named external theorem, with the model hypotheses
  stated explicitly.

All reader-facing and machine-readable endpoints use publication-neutral
identifiers and repository-relative paths.

This is an evidence-reachability closure. It is not a claim that all 53 results
have received independent third-party replication.

The gate definition, counts and reproduction boundary are recorded in
[`EVIDENCE_REACHABILITY_AUDIT_v1.0.md`](EVIDENCE_REACHABILITY_AUDIT_v1.0.md).

## Finding a statement in the paper

The `V100-*` identifiers are stable evidence-ledger identifiers, not the
printed numbering in the manuscript. Use the **Paper locator** column in
[`THEOREM_EVIDENCE_INDEX_v1.0.md`](THEOREM_EVIDENCE_INDEX_v1.0.md) to move in
either direction between an evidence ID and the printed theorem, proposition
or corollary number. The same mapping, including the physical PDF page, is
available as [`theorems/paper_locator_v1.json`](theorems/paper_locator_v1.json).

For example, `V100-THE-07` is `Theorem 6.2` on PDF page 6. The numbers differ
because definitions, source laws and scope conditions share the manuscript's
section-level theorem counter, while the evidence IDs count each statement
kind separately.

## Canonical-source executable scope

The package reconstructs all eight signed `25 x 25` Braid representatives from
the printed sparse definition and verifies, in exact integer/rational
arithmetic:

- involution and Yang--Baxter relations;
- the common distinguished point;
- endpoint involution and cup/cap relation;
- the exact source Hamiltonian polynomial;
- the Brauer projectors;
- the marker characteristic polynomial;
- the eight distinct three-character sector labels.

The result is deliberately bounded: the eight representatives are inequivalent
real typed-gauge orbits, and selection of one physical sector remains open.

## Quick start

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/verify_manifest.py
.venv/bin/python scripts/verify_source.py
.venv/bin/python scripts/verify_theorem_coverage_v1.py
.venv/bin/python scripts/verify_public_navigation.py
.venv/bin/python scripts/verify_version_cleanliness.py
.venv/bin/python scripts/verify_evidence_integrity.py
.venv/bin/python scripts/verify_vendored_packages.py
.venv/bin/python -m unittest discover -s tests -v
```

Or run the same sequence with one command:

```bash
.venv/bin/python scripts/verify_all.py
```

Expected top-level result:

```json
{
  "status": "PASS",
  "representatives": 8,
  "real_typed_orbits": 8,
  "physical_sector_selection": "OPEN"
}
```

## Layout

```text
data/       frozen machine-readable source inputs
evidence/   vendored calculation packages and integrity manifest
expected/   frozen expected verification output
src/        reusable reconstruction and exact-check code
scripts/    command-line entry points
tests/      independent public regression tests
theorems/   v1.0 inventory, evidence ledger and analytic proofs
```

The same commands run in GitHub Actions for every push and pull request.

See `CLAIM_TEST_MAP.md` for the evidence classes and scientific boundary of
each group of claims.

## Provenance policy

This package is self-contained for evidence navigation and canonical-source
reconstruction. The vendored packages use publication-neutral identifiers. No
reader must access a separate research checkout or mutable project ledger to
reach the evidence. File history documents development; it is not a premise of
the mathematics.

## Citation

Cite the applicable Zenodo manuscript record and the repository commit used
for the executable evidence. The [v1.0 executable inventory is pinned to
commit 6d68794](https://github.com/SIEL-Research/Braid-Quantum-Gravity-Reproducibility/tree/6d68794cbc075d24415d0a02f8a9974803f91616).

## Scientific status

This repository is an evidence and reproduction instrument, not an additional
theoretical claim. A gate marked `PASS` establishes that its evidence is
present, addressable and structurally complete under the declared rule. It
does not promote an open bridge, establish physical-sector selection, validate
the full quantum-gravity interpretation, or substitute for independent review.
