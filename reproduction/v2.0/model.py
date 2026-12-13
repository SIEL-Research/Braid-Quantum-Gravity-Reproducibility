"""Conditional receiver on the original source. No replacement of bulk or wall evolution."""
from fractions import Fraction as F
from itertools import product
import numpy as np
k=np.kron
I=np.eye(5,dtype=np.int64)
p=I[4]
J=I[[0,3,2,1,4]]
def crossing(cols,negative):
    R=np.eye(25,dtype=np.int64)[cols]
    R[negative]*=-1
    return R

def parent(R):
    # Cr(T)[ab,cd]=T[b,Jd,Ja,c]. Integer numerators through L.
    def cr(M):
        idx=[0,3,2,1,4]
        return M.reshape(5,5,5,5).transpose(2,0,3,1)[idx][:,:,:,idx].reshape(25,25)
    C=cr(R)
    P=np.outer(J.ravel(),J.ravel())
    H=6*C+3*R@C-3*R@C@C+3*cr(R@C)-25*P-6*C@P@C+12*P@C+12*C@P
    assert np.array_equal(H,H.T) and np.array_equal(H@H@H,16*H@H-60*H)
    assert np.array_equal(H@k(p,p),2*J.ravel())
    F12=H@H-10*H+12*np.eye(25,dtype=np.int64)
    L12=np.trace((k(J,I)@F12@k(J,I)@H@R).reshape(5,5,5,5),axis1=1,axis2=3)
    assert (L12%12==0).all()
    return H,L12//12

def classify(R,L,u,v,edges=(-7,-5,-4)):
    W=(p,u,v)
    lines=[]
    for x in W:
        t=int(x@L@x)//int(x@x)
        lines.append(t if np.array_equal(L@x,t*x) else None)
    strict=all(np.array_equal(R@k(p,x),k(x,p)) and np.array_equal(R@k(x,p),k(p,x)) for x in I)
    # Check all nine images, do not require a signed swap to test invariance.
    B=k(np.stack(W,1),np.stack(W,1))
    D=B.T@B
    proj4=B@np.diag(4//D.diagonal())@B.T
    closed=np.array_equal(proj4@R@B,4*R@B)
    y=(R@k(p+u,p+v)).reshape(5,5)
    minor=int((p@y@p)*(v@y@u)-(p@y@u)*(v@y@p))
    swap=all(np.array_equal(R@k(x,z),k(z,x)) for x,z in product(W,repeat=2))
    if closed and strict: assert (minor!=0) != swap
    match=set(lines)==set(edges)
    return dict(strict=strict,closed=closed,minor=minor,swap=swap,lines=lines,match=match,
                eligible=bool(strict and closed and minor and match))

def record(gates,x,group=None,measure=True):
    # Exact sparse Kraus enumeration for the marked-cup input (occupation 0 or 2).
    # All branch vectors use a common denominator 2 and implicit input norm sqrt(x.x).
    first=gates[0]@x
    target=gates[2]@gates[1]@first
    n=int(x@x)
    parts=[]
    for U in group if group is not None else [None]:
        if U is None:
            buckets={():2*first}
        else:
            y=U@first
            buckets={}
            for i in np.flatnonzero(y):
                word=np.unravel_index(int(i),(5,5,5))
                occ=[j for j,a in enumerate(word) if a!=4]
                assert len(occ) in (0,2)
                for choices in product((False,True),repeat=len(occ)):
                    lost=tuple((j,int(word[j])) for j,c in zip(occ,choices) if c)
                    out=list(word)
                    for j,_ in lost: out[j]=4
                    bucket=buckets.setdefault(lost,np.zeros(125,dtype=np.int64))
                    bucket[np.ravel_multi_index(out,(5,5,5))]+=int(y[i])*(1 if occ else 2)
        den=mass=marked=0
        raw=[]
        for tag,vec in buckets.items():
            z=vec if U is None else U.T@vec
            yes=z.copy().reshape(5,5,5)
            yes[:,:,:4]=0
            yes=yes.ravel()
            marked+=int(yes@yes)
            mass+=int(z@z)
            overlaps=[int(target@gates[2]@gates[1]@w) for w in ((yes,z-yes) if measure else (z,))]
            den+=sum(a*a for a in overlaps)
            raw.append([tag,int(z@z),overlaps])
        assert mass==4*n
        parts.append(dict(return_prob=str(F(den,4*n*n)),tail=str(F(marked,4*n)),branches=raw))
    return dict(prob=str(sum(F(b['return_prob']) for b in parts)/len(parts)),parts=parts)

def wall(g):
    # Fixed chart, tau=e0. Exact rational reflection.
    v=g[:,0]
    return g-2*v*v.T/g[0,0]
