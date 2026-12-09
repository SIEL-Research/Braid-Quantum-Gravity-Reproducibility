# Free-wall clock and shear charges

Version 1.3 adds a Hamiltonian boundary sector on the constant-amplitude pp wave. The forward six-face action, fixed incoming and coarse transports, free side walls, and phase-clock transport are specified in the manuscript. Equation labels W1–W4 refer to the embedding, wall potential, generator and bracket, respectively. The bulk HDA and the formal QME retain the separate hypotheses of version 1.2.

## Reproduce the checks

From the repository root, use a Python 3.12 environment and install the pinned requirements.

    python -m pip install -r reproduction/v1.3/requirements.txt
    python reproduction/v1.3/verify.py

Each script computes its own residuals or variational identities before its reported expressions are compared with expected.json. A failure gives a nonzero exit status.

| Manuscript result | Source of the calculation | Discriminating check |
|---|---|---|
| W1, finite stationary shear and translated wall | affine_stencil.py, translated.py, layer_coefficients.json | All 40 Euler rows vanish after inserting the layer coefficients. At independent rational values, compare the full stencil with the matrix variation in source_core.py. |
| W2–W4, Hamiltonian charges | two_clocks.py | Obtain the cap coefficients from the ordered face, reject the alternate insertion, integrate the potential by parts and compare the Poisson bracket including the field-dependent measure. |
| W5, upper-wall order signal | order.py, translated.py | Evaluate both finite orders on a common plateau and the same rotation density with a translated wall. The pure-normal comparison printed by order.py is a formal direction at the seed. |
| W6, transverse profile condition | transverse_stencil.py, transverse.py | Eliminate four finite null-link coefficients, check the backward-site equation and evaluate an exact frame example with curved link coefficient but zero metric shear. |
| W7–W9, stretch and tilt on a constant-curvature wave | stretch_stationarity.py, stretch_charges.py | Solve the 6 coefficient equations (determinant −a²μh²), substitute into all 40 Euler rows, and compare independent ordered face insertions. Compose both finite moves to get STFF′. The three lower-wall moments supply the potential; contraction gives the Hamiltonians and their central bracket. |
| E1–E2, same coarse data and opposite area velocities | normal_flux.py | Read the 1,080 spatial edges, 216 temporal words and 108 mixed words. Check the endpoint phases for every factor. Differentiate the induced area along the embedded normal and recover the signed refined holonomy from four oriented legs. Swapping inverse legs in a changed frame fails. |
| Appendix C.4, diagonal Brinkmann wave | diagonal_wave.py | Solve for the finite coframe correction, substitute it into all 40 equations, check the curved faces and five-link refinement, and perturb one coefficient to obtain nonzero residuals. |
| E3, two polarizations at two cuts | polarization_stationarity.py, polarization_charges.py | On the 1/5 grid, check stationarity and fixed incoming momenta at all 66 triangular nodes (degree bound 10). Directly differentiate the five face slots for each of two charges, on each cut. Recover every invariant coefficient at 231 nodes per cut (degree bound 20). A wrong link insertion fails on both cuts. |
| E4, intermediate measurement of braid history | braid_history.py | Rebuild eight signed crossings from the public v1.2 input. The two histories have the same endpoint. Project after their first crossing and sum both branches: final target probabilities 1 and 17/25. |

The [equation map](statement_map.json) gives PDF pages in the 42-page English author-review draft dated 4 December 2026. The last line of a successful run is `Verified all 11 calculations.` Each calculation can also be run separately using its Python filename. Run without Python optimization so the mathematical assertions are active; the main runner starts its own clean interpreters. All calculation inputs are local after installing the requirements.

### Inputs and conventions

`source_core.py` differentiates the original six ordered Palatini faces before restriction to the wave. In W7–W9 the symbol J in the stretch script denotes the profile derivative F′, R denotes the stretch duration S, and reported charges are divided by κ. The retained-path input lists (t, x, y, z, axis, sign) for each oriented leg on the N=5 grid; negative legs are traversed in reverse.

For the separate fixed-grid E3 calculation, `polarization_grid.npz` stores integer cell/edge coordinates and the internal and incoming component indices of the open grid. `polarization_profiles.json` gives the two amplitude coefficients by phase t+x; omitted entries vanish. The code constructs the affine coframes and exponentiates the nilpotent link logs with normalization 1/800. It assembles the original forward and backward face contributions on that grid. The 66 unisolvent nodes check 12,000 coframe rows, 3,402 internal link rows and 1,458 incoming momenta. On slices 2 and 3 the reconstructed determinants at zero amplitude are −1/204800000 and −3/204800000. Frozen values in `expected.json` serve as comparisons after the calculations.

The Jacobi identity, compact-support integrals, passage to the continuum and the inverse-function argument are explained in the manuscript. These results have the wall profiles, transports and frames specified for each calculation. E4 concerns an intermediate measurement on the finite carrier; a coupling to the gravitational wall charge remains open. For the inherited interior HDA, local QME and finite-source results see the [v1.2 evidence index](../v1.2/THEOREM_EVIDENCE_INDEX_v1.2.md).
