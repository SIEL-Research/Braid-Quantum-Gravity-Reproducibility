"""Diagonal Brinkmann wave: vary all original fields before substitution."""
from functools import lru_cache
import json
import sympy as s
import source_core as c
I,Z,ETA,GEN,PAIRS=c.I,c.Z,c.ETA,c.GEN,c.PAIRS
N2=GEN[1]-GEN[3];N3=GEN[2]-GEN[4]

def evaluate():
    h,lam,x,y=s.symbols('h lambda x2 x3',real=True)
    c2,c3,c0=s.symbols('c2 c3 c0',real=True);coeff=[c2,c3,c0]
    ll=s.Matrix([1,1,0,0]);kk=s.Matrix([1,-1,0,0]);L=ll*kk.T
    assert L*L==Z and N2*N3==N3*N2 and N2**3==N3**3==Z
    def make_field(sub=None):
        @lru_cache(None)
        def field(v):
            xx=x+h*v[2];yy=y+h*v[3]
            a=lam*(xx**2-yy**2)/2+h*lam*(c2*xx+c3*yy)+h*h*lam*c0
            if sub:a=a.subs(sub)
            B=h*lam*(xx*N2-yy*N3)
            assert c.fact(B**3)==Z
            U=I+B+B*B/2
            return I+a*L,[U,U,I,I]
        return field
    field=make_field();rows,faces=c.full_euler(field)
    equations=[]
    for v in rows:
        if v!=0:equations.extend(s.Poly(s.expand(v),h,lam,x,y).coeffs())
    equations=list(dict.fromkeys(s.factor(v) for v in equations if v!=0))
    mat,rhs=s.linear_eq_to_matrix(equations,coeff)
    solutions=s.linsolve((mat,rhs),coeff)
    solution=next(iter(solutions));zero_free={v:0 for v in coeff}
    chosen={v:s.factor(a.subs(zero_free)) for v,a in zip(coeff,solution)}
    assert all(s.factor(eq.subs(chosen))==0 for eq in equations)
    corrected=make_field(chosen);actual,ff=c.full_euler(corrected);assert actual==[0]*40
    e,uu=corrected((0,0,0,0));assert s.factor(e.det())==1
    assert all(c.fact(u* c.li(u))==I for u in uu)
    expected={(0,1):Z,(0,2):-lam*h*h*N2,(0,3):lam*h*h*N3,(1,2):-lam*h*h*N2,(1,3):lam*h*h*N3,(2,3):Z}
    for pr,f in zip(PAIRS,ff):assert c.fact(f['odd']-expected[pr])==Z
    assert any(expected[p]!=Z for p in PAIRS)
    wrong=dict(chosen);wrong[c2]+=1
    bad,badfaces=c.full_euler(make_field(wrong));assert any(v!=0 for v in bad)
    flat=[s.factor(v.subs(lam,0)) for v in actual];assert flat==[0]*40
    assert e.subs(lam,0)==I and all(u.subs(lam,0)==I for u in uu)
    same_vertex_coframe_difference=c.fact(e-e.subs(h,5*h))
    # Exact group-word coarsening on a longitudinal edge: the exponent is constant along that edge.
    assert c.fact(uu[0]**5-uu[0].subs(h,5*h))==Z
    assert c.fact(uu[1]**5-uu[1].subs(h,5*h))==Z
    return {"coframe_coefficients":{str(k):str(v) for k,v in chosen.items()},
            "stationary_rows":len(actual),
            "wrong_coframe_rows":[i for i,v in enumerate(bad) if v!=0],
            "coframe_refinement_difference":str(same_vertex_coframe_difference[0,0])}

if __name__ == "__main__":
    print(json.dumps(evaluate(),indent=2))
