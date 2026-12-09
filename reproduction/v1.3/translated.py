"""Decision: transverse shapes carried by the same triangular links and original wall."""
import json
from functools import lru_cache

import sympy as s

from pathlib import Path
from affine_stencil import source_rows, src


def direct_comparison(field, variables, rows):
    values={v.as_expr():s.Rational(i*i+2,3*i+19) for i,v in enumerate(variables.values())}
    b0,b1,b2,ell=s.symbols("b0 b1 b2 l1")
    values[ell]=values[b2]-values[b1]
    @lru_cache(None)
    def raw(site):
        co,links=field(site)
        def convert(a):
            return s.Matrix([[v.as_expr().xreplace(values) for v in line] for line in a])
        return convert(co),tuple(convert(a) for a in links)
    native,faces=src.full_euler(raw)
    assert native==[v.xreplace(values) for v in rows]
    e,links=raw((0,0,0,0))
    after=src.li(raw((0,0,0,1))[1][0])
    def read(m):
        return src.value(e,(m-src.li(m))*src.ETA/2,(0,3))
    moment=[src.pair(faces[2]["momenta"][1],t) for t in src.GEN]
    assert [read(links[0]*t*after) for t in src.GEN]==moment
    assert [read(t*links[0]*after) for t in src.GEN]!=moment
    # Affine interpolation of the backward site would erase the obstruction.
    wrong=rows[16].subs(ell,b2-b1).subs(b0,2*b1-b2)
    assert wrong==0 or s.expand(wrong)==0
    assert native[16]!=0


def transfer(rows):
    b,B,c,C,k,K,j,q,rho,y=s.symbols("b B c C k K j q rho y")
    old_path=Path(__file__).with_name("layer_coefficients.json")
    old_values=json.loads(old_path.read_text())["shear_coefficients"]
    source_symbols=dict(zip(("c","C","j1","q1","k","K","rho"),(b,B,j,q,k,K,rho)))
    old={n:s.sympify(v,locals=source_symbols) for n,v in old_values.items()}
    sy=-b*j*c*k*rho + C*K-C*q+c*j+(c-C)*k
    sz=-j*c*k*rho
    rules={}
    for i in range(4):
        Y=y+i-1
        for name,value in {
            "b":b*Y+c,"B":B*Y+C,"l":b,"L":B,"d":(b-B)*Y+c-C,
            "f":j*(2*b*Y+c),"F":q*(2*B*Y+C),"n":j*Y,"N":q*Y,
            "v":old["vyy"]*Y**2/2+(old["vy"]+sy)*Y,
            "s":old["vyz"]*Y+old["vz"]+sz,"m":old["vzz"],
        }.items():
            rules[s.Symbol(name+str(i))]=value
    # At arbitrary z, replace both interface offsets by their values at that z.
    # The geometry is checked separately below by translating the polynomial origins.
    z=s.Symbol("z")
    for i in range(4):
        Y=y+i-1
        for name,delta in {"b":z,"B":z,"f":j*z,"F":q*z,
                           "v":z*(old["vyz"]*Y+old["vz"]+sz)+z*z*old["vzz"]/2,
                           "s":z*old["vzz"]}.items():
            rules[s.Symbol(name+str(i))]+=delta
    assert all(s.expand(row.xreplace(rules))==0 for row in rows)
    return {"extra_V_y":str(sy),"extra_V_z":str(sz)}


def charges():
    y,b,c,J,rho,V,d=s.symbols("y b c J rho V d")
    e=src.I.copy()
    e[1,:]=s.Matrix([[rho-1+V,1-V,0,d]])
    e[2,:]=s.Matrix([[J*(1+2*b*y+c),-J*(1+2*b*y+c),1,b]])
    high=-src.value(e,src.GEN[5]*src.ETA,(0,3))
    assert s.expand(high-rho*J*(1+2*b*y+c))==0
    low=src.value(e,src.GEN[4]*src.ETA,(0,3))
    assert s.expand(low-1+rho+V)==0
    u,mu=s.symbols("u mu")
    U,n,r,t,du,dr,dt=[s.Function(v)(u) for v in ("U","n","r","t","dU","dr","dt")]
    rho=U.diff(u)
    J=-2*mu*(U-u)
    Q=J*(rho+n)
    dQ=-2*mu*(rho+n)*du+J*du.diff(u)
    theta=(1-rho)*dr+Q*dt
    d_pair=theta-r*du.diff(u)+t*dQ
    A=r-J*t
    momentum=2*mu*(rho+n)*t-A.diff(u)
    assert s.simplify(theta-d_pair-momentum*du-(A*du).diff(u))==0
    h,g=s.Function("h")(U),s.Function("g")(U)
    W=h*g.diff(U)-g*h.diff(U)
    def variation(expr,label):
        return expr.diff(U)*label+expr.diff(rho)*label.diff(u)
    assert s.simplify(variation(variation(Q,g),h)-variation(variation(Q,h),g)-variation(Q,W))==0
    e[3,:]=s.Matrix([[J*y,-J*y,0,1]])
    for gen in (src.GEN[1]-src.GEN[3],src.GEN[2]-src.GEN[4]):
        assert s.expand(src.value(e,gen*src.ETA,(0,1)))==0
    S,T=s.symbols("S T")
    forward=1+s.exp(T)*(u+S-1)
    reverse=1+s.exp(T)*(u-1)+S
    def read_phase(phase):
        return -2*mu*(phase-u)*(phase.diff(u)+n)
    delta=s.factor(read_phase(forward)-read_phase(reverse))
    assert s.simplify(delta+2*mu*(s.exp(T)+n)*S*(s.exp(T)-1))==0
    return {"upper_T23_density":str(high.factor()),"finite_upper_density_difference":str(delta),"identity_phase_response":"-2*mu*(1+c)*W",
            "fixed_shape_density_clock_charge":"2*mu*(rho+n)*r_t-(r_c-J*r_t)'"}


if __name__=="__main__":
    rows,field,variables=source_rows()
    b0,b1,b2,k,rho=s.symbols("b0 b1 b2 k rho")
    residual=-k*rho*(b2-2*b1+b0)/2
    ell=s.Symbol("l1")
    assert s.expand(rows[0]-k*(b2-b1-ell))==0
    assert s.expand(rows[16]-k*rho*((b2-b0)/2-ell))==0
    assert s.expand(rows[16].subs(ell,b2-b1)-residual)==0
    assert s.expand(rows[22]+rows[16])==0
    direct_comparison(field,variables,rows)
    print(json.dumps({"coframe_slope":"b2-b1","edge_slope":"(b2-b0)/2","forward_T01":str(residual),"affine_transfer":transfer(rows),
                      "wall":charges()},indent=2))
