"""Read the fixed output index and test the signed refined wall observable."""
from pathlib import Path
import json
import sympy as s
import source_core as src


def endpoint_index():
    records = json.loads(Path(__file__).with_name("retained_paths.json").read_text())
    assert [len(records[key]) for key in ("spatial", "temporal", "mixed")] == [1080,216,108]
    assert len({r["source_field"] for r in records["root_coframe"]}) == 16
    phases = set()
    for group in ("spatial", "temporal", "mixed"):
        for word in records[group]:
            last = None
            for t,x,y,z,axis,sign in word:
                start = (t,x,y,z)
                end = src.shift(start,axis)
                entry,leave = (start,end) if sign==1 else (end,start)
                assert sign in (-1,1) and (last is None or last==entry)
                phases.update(s.Rational(v[0]+v[1],5) for v in (entry,leave))
                last = leave
    assert not any(s.Rational(9,5)<u<2 for u in phases)
    return {"group_outputs":sum(len(records[k]) for k in ("spatial","temporal","mixed")),
            "root_coframe_components":16, "vertex_phases":list(map(str,sorted(phases)))}


def rectangle():
    G,L=src.GEN[1]-src.GEN[3],src.GEN[2]-src.GEN[4]
    assert G*L==L*G
    z0,z1,m,f,eps=s.symbols("z0 z1 m f eps")
    def transport(c,z):
        generator=z*G+L
        assert (generator**3).applyfunc(s.expand)==src.Z
        return src.I+c*generator+c**2*(generator**2)/2
    low,high=(transport(m-eps*f,z) for z in (z0,z1))
    H=(low*src.li(high)).applyfunc(s.expand)
    odd=(H-src.li(H))/2
    assert (odd-(z0-z1)*(m-eps*f)*G).applyfunc(s.expand)==src.Z
    obs=src.pair(odd,src.GEN[1])/(z0-z1)
    assert s.cancel(obs.diff(eps))==-f
    # Restore intermediate vertex frames on all four oriented legs. Flipping
    # the inverse-leg order is detected even though the bare links commute.
    def rotation(t):
        c=(1-t*t)/(1+t*t)
        sn=2*t/(1+t*t)
        U=src.I.copy()
        U[2,2]=U[3,3]=c
        U[2,3],U[3,2]=sn,-sn
        return U
    frames=[src.I]+[rotation(s.Rational(1,i)) for i in (3,5,7)]
    g0,g1,g2,g3=frames
    ref={m:s.Rational(1,43),eps:s.Rational(1,101),f:1,z0:s.Rational(1,5),z1:s.Rational(3,5)}
    links=[g0*low.subs(ref)*src.li(g1),g1*src.li(g2),
           g3*high.subs(ref)*src.li(g2),g0*src.li(g3)]
    a,b,c,d=links
    assert a*b*src.li(c)*src.li(d)==H.subs(ref)
    assert a*b*src.li(d)*src.li(c)!=H.subs(ref)
    return str(s.cancel(obs))


def finite_rate():
    # Fixed N; J is constant on the test patch, while the full compact
    # profile may transition outside it. Compute the first fundamental form
    # directly at the cut and differentiate its xz determinant in the normal.
    u,y,z,mu,J,chi=s.symbols("u y z mu J chi",real=True)
    coords=(u,y,z)
    embed=s.Matrix([u,2-u+2*J*y*z,y,z])
    E=embed.jacobian(coords)
    g=s.diag(0,0,1,1)
    g[0,0],g[0,1],g[1,0]=-2*mu*y*z,-s.Rational(1,2),-s.Rational(1,2)
    w=s.Matrix([1,1-4*mu*y*z,J*z,J*y])
    assert (E.T*g*w).applyfunc(s.expand)==s.zeros(3,1)
    ds=1-2*mu*y*z
    speed=chi*s.sqrt(ds)/s.sqrt(-(w.T*g*w)[0])
    grad=w.jacobian(coords)
    dg=w[2]*g.diff(y)+w[3]*g.diff(z)
    dq=(grad.T*g*E+E.T*g*grad+E.T*dg*E).extract([0,2],[0,2])
    q=(E.T*g*E).extract([0,2],[0,2])
    area=s.sqrt(q.det().expand())
    rate=speed*(q.adjugate()*dq).trace()/(2*area)
    rate=s.factor(rate.subs(y,1))
    assert s.simplify(area.subs(y,1)**2 - (1-2*mu*z-J**2))==0
    assert s.simplify(area.subs(J,-J)-area)==0
    assert s.simplify(rate+rate.subs(J,-J))==0
    assert s.simplify(rate.diff(J).subs(J,0)-chi*mu*(1-z*z)/s.sqrt(1-2*mu*z))==0
    return str(rate)

if __name__=="__main__":
    print(json.dumps({"fixed_map":endpoint_index(),"fine_rooted_readout":rectangle(),
                      "signed_area_velocity":finite_rate()},indent=2))
