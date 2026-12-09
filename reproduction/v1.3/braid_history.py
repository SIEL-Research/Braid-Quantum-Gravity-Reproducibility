"""Exact printed BQG crossing matrices, marked-tail readout, and matched wall geometry."""
from fractions import Fraction
import json
from pathlib import Path
import numpy as np

source = json.loads((Path(__file__).resolve().parents[1] / "v1.2" / "crossings.json").read_text())
columns = source["row_to_column"]
negative_rows = {sector["mask"]:sector["negative_rows"] for sector in source["sectors"]}
assert len(negative_rows) == 8
I5 = np.eye(5, dtype=int)
I3sites = np.eye(125, dtype=int)
cup = np.zeros((5,5), dtype=int)
cup[np.arange(5), [0,3,2,1,4]] = 1
initial = np.kron(cup.ravel(), I5[4])  # unnormalised, squared norm 5

def probabilities(gates):
    vector = initial
    trajectory = []
    for gate in gates:
        vector = gate @ vector
        marked = vector.reshape(5,5,5)[:,:,4].ravel()
        trajectory.append(Fraction(int(marked @ marked), int(vector @ vector)))
    return trajectory

def final_return_with_tail_record(gates, terminal):
    # Same ideal projective instrument after the first step in each history.
    first = gates[0] @ initial
    yes = np.zeros_like(first)
    yes.reshape(5,5,5)[:,:,4] = first.reshape(5,5,5)[:,:,4]
    weight = Fraction()
    for branch in (yes, first-yes):
        final = gates[2] @ (gates[1] @ branch)
        overlap = int(terminal @ final)
        weight += Fraction(overlap**2, int(terminal @ terminal)*int(initial @ initial))
    return weight

records = []
for sector, rows in negative_rows.items():
    R = np.zeros((25,25), dtype=int)
    R[np.arange(25), columns] = 1
    R[rows] *= -1
    A, B = np.kron(R, I5), np.kron(I5, R)
    assert np.array_equal(A @ A, I3sites) and np.array_equal(B @ B, I3sites)
    # Negative crossing is the adjoint in the printed unitary representation.
    assert np.array_equal(A.T, A)
    assert np.array_equal(B @ A @ A, A @ A @ B)
    assert np.array_equal(B @ A @ A, B)
    left = probabilities((A,A,B))
    right = probabilities((B,A,A))
    assert left == [1, 1, Fraction(1,5)]
    assert right == [Fraction(1,5)]*3
    terminal = B @ initial
    return_left = final_return_with_tail_record((A,A,B),terminal)
    return_right = final_return_with_tail_record((B,A,A),terminal)
    assert (return_left,return_right) == (1,Fraction(17,25))
    records.append(dict(sector=sector, left=[str(v) for v in left], right=[str(v) for v in right],
                        final_return_with_record=[str(return_left),str(return_right)]))

print(json.dumps({"sectors": records}, indent=2))
