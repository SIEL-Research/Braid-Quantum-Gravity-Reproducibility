"""Extend the previous full stencil to both transverse null rotations at every incident site."""
from functools import lru_cache

import numpy as np
import sympy as s
from sympy.polys.rings import ring

import source_core as src


def source_rows():
    names="y k K j q rho".split()
    # Lowercase fields live at the present phase, uppercase at the preceding one.
    for ch in "bBdDfFnNlLwWvsm":
        names.extend(ch+i for i in "0123")
    for layer in ("prev","now","next"):
        for axis in ("yg","yl","zg","zl"):
            for suffix in ("m","","p"):
                names.extend(layer+axis+str(i)+suffix for i in range(3))
    R,*variables=ring(names,s.QQ)
    var=dict(zip(names,variables))
    def as_matrix(a):
        return np.array([[R(int(v)) for v in row] for row in a.tolist()],dtype=object)
    I,Z,eta=map(as_matrix,(src.I,src.Z,src.ETA))
    gen=list(map(as_matrix,src.GEN))
    G,L=gen[1]-gen[3],gen[2]-gen[4]
    half=s.QQ(1,2)
    def inv(M):
        return eta@M.T@eta
    @lru_cache(None)
    def field(site):
        past=site[0]+site[1]<0
        i=site[2]+1
        z=site[3]
        y=var["y"]+site[2]
        def val(ch,idx=i):
            return var[(ch.upper() if past else ch)+str(idx)]
        k,j=(var["K"],var["q"]) if past else (var["k"],var["j"])
        B=val("b")
        e=I.copy()
        V=var["v"+str(i)]+z*var["s"+str(i)]+z*z*var["m"+str(i)]*half
        for axis,sign in ((0,1),(1,-1)):
            e[axis,0]=(var["rho"]+sign)*half+V
            e[axis,1]=(var["rho"]-sign)*half-V
            e[axis,2]=val("w")
            e[axis,3]=val("d")
        e[2,3]=val("l")
        e[2,0]=val("f")+j*z
        e[3,0]=val("n")
        e[2,1],e[3,1]=-e[2,0],-e[3,0]
        alg=G*(k*(B+z))+L*(k*y)
        U=I+alg+(alg@alg)*half
        phase=site[0]+site[1]
        layer="prev" if phase<0 else "next" if phase>0 else "now"
        def transverse(axis):
            suffix={-1:"m",0:"",1:"p"}[z]
            p=G*var[layer+axis+"g"+str(i)+suffix]+L*var[layer+axis+"l"+str(i)+suffix]
            return I+p+(p@p)*half
        return e,(U,U,transverse("y"),transverse("z"))
    @lru_cache(None)
    def face(site,i,j):
        e,U=field(site)
        legs=[U[i],field(src.shift(site,i))[1][j],inv(field(src.shift(site,j))[1][i]),inv(U[j])]
        H=legs[0]@legs[1]@legs[2]@legs[3]
        odd=(H-inv(H))@eta*half
        E=Z.copy()
        weights={}
        for u,a,v,b,c,d,weight in src.terms((i,j)):
            w=s.QQ(int(weight.p),int(weight.q))
            E[u,a]+=w*e[v,b]*odd[c,d]
            E[v,b]+=w*e[u,a]*odd[c,d]
            weights[c,d]=weights.get((c,d),R.zero)+w*e[u,a]*e[v,b]
        flux=Z.copy()
        for l,T in enumerate(gen):
            coef=sum((v*int(src.GEN[l][c,d]*src.ETA[d,d]) for (c,d),v in weights.items()),R.zero)
            flux+=T*(coef if l<3 else -coef)
        P=(H@flux+flux@inv(H))*half
        prefix=I
        mom=[]
        for n,leg in enumerate(legs):
            C=prefix if n<2 else prefix@leg
            mom.append((inv(C)@P@C)*(1 if n<2 else -1))
            prefix=prefix@leg
        return E,mom
    origin=(0,0,0,0)
    E=Z.copy()
    moments=[Z.copy() for _ in range(4)]
    for i,j in src.PAIRS:
        E+=face(origin,i,j)[0]
        for d,start,idx in ((i,origin,0),(j,src.shift(origin,i,-1),1),(i,src.shift(origin,j,-1),2),(j,origin,3)):
            moments[d]+=face(start,i,j)[1][idx]
    rows=list(E.flat)+[np.trace(m@T)*half for m in moments for T in gen]
    return [v.as_expr() for v in rows],field,var
