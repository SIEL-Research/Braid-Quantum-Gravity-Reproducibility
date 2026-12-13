"""Synthetic checks for exchange, mismatch, loss of interference and pure stretch."""
import numpy as np
from sympy import Matrix, diag
from model import k, I, F, p, wall, classify, record


def evaluate():
    S=np.eye(25,dtype=int).reshape(5,5,25).transpose(1,0,2).reshape(25,25)
    u,v=I[0],I[1]
    T=S.copy()
    T[:,[1,5]]*=-1
    L=np.diag([-5,-7,1,3,-4])
    probes=[classify(M,A,u,v) for M,A in [(T,L),(S,L),(T,np.diag([3,-7,1,-5,-4])),(S,np.zeros_like(L))]]
    assert [r['eligible'] for r in probes]==[True,False,False,False]
    assert probes[2]['minor'] and not probes[2]['match'] and probes[3]['minor']==0
    A,B=k(S,I),k(I,S)
    x=k(k(p,p)+k(I[0],I[0])+k(I[1],I[1]),p)
    Y=np.eye(125,dtype=int)
    probs=[record((B,A,A),x,group,obs) for group,obs in [(None,False),(None,True),([Y],True),([Y],False)]]
    assert [F(z['prob']) for z in probs]==[1,F(5,9),F(5,18),F(1,2)]
    g=diag(-1,1,1,1)
    M=Matrix.eye(4);M[3,2]=2
    N=diag(1,1,2,1)
    tests=[wall(Z.T*g*Z) for Z in [M,Matrix.eye(4),N]]
    assert [q[2,3] for q in tests]==[2,0,0] and tests[2]!=tests[1]
    return dict(selection=probes,history=probs,metric=[str(z) for z in tests])
