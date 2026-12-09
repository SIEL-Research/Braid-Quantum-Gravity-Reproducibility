"""Two transverse polarizations in the original six oriented plaquettes."""
from functools import lru_cache
import json
import sympy as s
import numpy as np
from sympy.polys.rings import ring
import source_core as src

def build():
    names="y z k a b A B aa bb p v r w l g gm gp ap bp".split()
    names += [n+suffix for suffix in ("m","p") for n in ("P","V","R","W","L")]
    R,*ss=ring(names,s.QQ)
    vals=dict(zip(names,ss))
    y,z,k,a,b,A,B,aa,bb,p,v,r,w,l,g,gm,gp,ap,bp=ss[:19]
    half=s.QQ(1,2)
    def matrix(mat):
        return np.array([[R(int(x)) for x in line] for line in mat.tolist()],dtype=object)
    I,Z,eta=map(matrix,(src.I,src.Z,src.ETA))
    gen=[matrix(T) for T in src.GEN]
    G,L=gen[1]-gen[3],gen[2]-gen[4]
    def inv(mat):
        return eta@mat.T@eta
    @lru_cache(None)
    def fields(site):
        phase=site[0]+site[1]
        new,sh,old,prev=((A,B,aa,bb),(a,b,A,B),(ap,bp,a,b))[phase+1]
        Y,H=y+site[2],z+site[3]
        e=I.copy()
        if phase:
            suffix="m" if phase<0 else "p"
            P,V0,R0,W0,L0=(vals[n+suffix] for n in ("P","V","R","W","L"))
        else:
            P,V0,R0,W0,L0=p,v,r,w,l
        V=P*Y*Y*half+V0*Y*H+R0*H*H*half+W0*Y+L0*H
        for i in (0,1):
            e[i,0]+=V
            e[i,1]-=V
            e[i,2]=(new-old)*Y
            e[i,3]=(sh-prev)*Y
        e[2,2],e[2,3]=new,sh
        j=k*(new-1)
        gy=(gm,g,gp)[phase+1]
        e[2,0]=j*H+gy*Y
        e[3,0]=j*Y
        e[2,1],e[3,1]=-e[2,0],-e[3,0]
        alg=G*(k*(H+sh*Y))+L*(k*new*Y)
        U=I+alg+(alg@alg)*half
        return e,(U,U,I,I)
    @lru_cache(None)
    def face(site,i,j):
        e,U=fields(site)
        legs=[U[i],fields(src.shift(site,i))[1][j],inv(fields(src.shift(site,j))[1][i]),inv(U[j])]
        H=legs[0]@legs[1]@legs[2]@legs[3]
        odd=(H-inv(H))@eta*half
        E=Z.copy()
        weights={}
        for u,A0,v0,B0,c,d,q in src.terms((i,j)):
            q=s.QQ(int(q.p),int(q.q))
            E[u,A0]+=q*e[v0,B0]*odd[c,d]
            E[v0,B0]+=q*e[u,A0]*odd[c,d]
            weights[c,d]=weights.get((c,d),R.zero)+q*e[u,A0]*e[v0,B0]
        responses=[]
        for n,T in enumerate(gen):
            comp=sum((value*int(src.GEN[n][c,d]*src.ETA[d,d]) for (c,d),value in weights.items()),R.zero)
            responses.append(comp)
        flux=Z.copy()
        for n,T in enumerate(gen):
            flux+=T*(responses[n] if n<3 else -responses[n])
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
    moment=[Z.copy() for _ in range(4)]
    for i,j in src.PAIRS:
        E+=face(origin,i,j)[0]
        for direction,start,n in ((i,origin,0),(j,src.shift(origin,i,-1),1),(i,src.shift(origin,j,-1),2),(j,origin,3)):
            moment[direction]+=face(start,i,j)[1][n]
    rows=list(E.flat)+[np.trace(m@T)*half for m in moment for T in gen]
    return [q.as_expr() for q in rows],vals,fields,face


def main():
    rows,variables,fields,face=build()
    y,z,k,a,b,A,B,p,v,r,w,l,g,gm=s.symbols("y z k a b A B p v r w l g gm")
    polynomials=[s.Poly(row,y,z) for row in (rows[17],rows[18])]
    eq=[row.coeff_monomial(term) for row in polynomials for term in (y,z,1)]
    unknown=(p,v,r,w,l,g)
    mat,rhs=s.linear_eq_to_matrix(eq,unknown)
    determinant=s.factor(mat.det())
    solution, = s.linsolve((mat,rhs),unknown)
    sol={u:s.factor(val) for u,val in zip(unknown,solution)}
    assert sol[g]==2*b*k*(a-1)
    sol={u:s.factor(val.subs(gm,2*B*k*(A-1))) for u,val in sol.items()}
    rules={**sol,gm:2*B*k*(A-1)}
    assert len(rows)==40 and all(s.factor(row.subs(rules,simultaneous=True))==0 for row in rows)
    # Continuum limits retain the actual current and previous interval averages.
    h,mu,ay,by=s.symbols("h mu ay by",positive=True)
    samples={A:a-h*ay,B:b-h*by,k:h*h*mu}
    smooth=[s.factor(s.limit(sol[u].subs(samples)/h**power,h,0)) for u,power in
            ((p,2),(v,2),(r,2),(w,1),(l,1),(g,1))]
    assert smooth==[2*a*b*mu,a*mu,0,0,0,0]
    # Evaluate original (unreduced) equations at distinct coefficients per layer.
    vals={u.as_expr():s.Rational(i+1,23+i) for i,u in enumerate(variables.values())}
    def direct(site,bad_tilt=False):
        e,U=fields(site)
        def conv(M): return s.Matrix([[q.as_expr().xreplace(vals) for q in rr] for rr in M])
        e=conv(e)
        if bad_tilt:
            e[0,2]=e[1,2]=0
        return e,[conv(m) for m in U]
    raw,faces=src.full_euler(direct)
    assert raw==[row.xreplace(vals) for row in rows]
    # A second independent current/previous/next evaluation checks insertion order.
    e,U=direct((0,0,0,0))
    tail=src.li(direct((0,0,0,1))[1][0])
    def deriv(dH): return src.value(e,(dH-src.li(dH))*src.ETA/2,(0,3))
    true=[deriv(U[0]*T*tail) for T in src.GEN]
    assert true==[src.pair(faces[2]["momenta"][1],T) for T in src.GEN]
    assert true!=[deriv(T*U[0]*tail) for T in src.GEN]
    assert raw!=src.full_euler(lambda site:direct(site,True))[0]
    px=face((0,0,0,0),0,1)[1][1]
    px=s.Matrix([[q.as_expr() for q in rr] for rr in px])
    assert all(s.expand(src.pair(px,T))==0 for T in (src.GEN[1]-src.GEN[3],src.GEN[2]-src.GEN[4]))
    # z=0. e_x^1=1-mu*a*b*y^2, e_y^3=b in the smooth pulled-back coframe.
    cap=s.zeros(4)
    cap[1,:]=s.Matrix([[mu*a*b*y*y,1-mu*a*b*y*y,ay*y,by*y]])
    cap[2,:]=s.Matrix([[0,0,a,b]])
    low=s.factor(src.value(cap,src.GEN[1]*src.ETA,(0,3)))
    assert s.expand(low+b*(1-mu*a*b*y*y))==0
    assert s.expand(src.value(cap,src.GEN[2]*src.ETA,(0,3))-a*(1-mu*a*b*y*y))==0
    return {"determinant":str(determinant),"finite_update":{str(u):str(q) for u,q in sol.items()},
            "smooth_limits":list(map(str,smooth)),"low_z_T02":str(low),
            "nonidentically_zero_rows_before_update":[i for i,q in enumerate(rows) if q!=0]}

if __name__=="__main__":
    print(json.dumps(main(),indent=2))
