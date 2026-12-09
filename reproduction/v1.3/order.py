"""Compare the two composable paths with the geometric pure-normal diagnostic."""
import json
import sympy as s
from two_clocks import src


def finite_example():
    u,S,T=s.symbols("u S T",real=True)
    first=1+s.exp(T)*(u+S-1)
    reverse=1+s.exp(T)*(u-1)+S
    delta=s.factor(first-reverse)
    assert s.simplify(delta-S*(s.exp(T)-1))==0
    assert first.diff(u)==reverse.diff(u)==s.exp(T)
    mu=s.Symbol("mu",positive=True)
    charge_difference=s.simplify(-2*mu*first.diff(u)*delta)
    assert s.simplify(charge_difference.diff(S,T).subs({S:0,T:0})+2*mu)==0
    # Material clocks read the fixed label u. Phase clocks read the moved U.
    h,g=s.Function("h"),s.Function("g")
    material_first=(u+S*h(u))+T*g(u)
    material_reverse=(u+T*g(u))+S*h(u)
    assert s.expand(material_first-material_reverse)==0
    phase_bracket=h(u)*g(u).diff(u)-g(u)*h(u).diff(u)
    # The phase variation of Q=rho*J includes the varying measure.
    # Here U=u is the identity phase and J=-2*mu*(U-u) at fixed label u.
    t=s.Symbol("t")
    moved=u+t*phase_bracket
    rotation=moved.diff(u)*(-2*mu*(moved-u))
    assert s.simplify(rotation.diff(t).subs(t,0)+2*mu*phase_bracket)==0
    return str(delta),str(charge_difference)


def pure_comparison():
    mu,y,z,u=s.symbols("mu y z u")
    h,g=s.Function("h")(u),s.Function("g")(u)
    D=1-2*mu*y*z
    nh,ng=h*s.sqrt(D),g*s.sqrt(D)
    V=s.Matrix([1,1-4*mu*y*z,0,0])
    n=V/s.sqrt(D)
    W=h*g.diff(u)-g*h.diff(u)
    E=s.Matrix([[1,0,0],[-1,0,0],[0,1,0],[0,0,1]])
    qinv=s.diag(1/D,1,1)
    dN=lambda a:s.Matrix([a.diff(x) for x in (u,y,z)])
    normal=(nh*ng.diff(u)-ng*nh.diff(u))*n[0]*n
    tangential=E*qinv*(ng*dN(nh)-nh*dN(ng))
    assert (normal-W*V).applyfunc(s.simplify)==s.zeros(4,1)
    target=2*D*W*s.Matrix([0,1,0,0])
    assert (normal+tangential-target).applyfunc(s.simplify)==s.zeros(4,1)
    # Distinguish the spatial reparameterization at the low z wall. At y=0
    # as well as on the entire z=0 wall, delta J multiplies YZ=0 in e_x.
    # The e_y^0 tilt is also zero here for b=0.
    sigma,w=s.symbols("sigma w")
    e=src.I.copy()
    e[1,0]=sigma*w
    e[1,1]=1-sigma*w
    v_only=src.value(e,src.GEN[2]*src.ETA,(0,3))
    assert v_only.diff(sigma)==-w
    e[1,1]=1
    coupled=src.value(e,src.GEN[2]*src.ETA,(0,3))
    assert coupled.diff(sigma)==0
    return "2*(1-2*mu*y*z)*(h*g_prime-g*h_prime)*partial_v"


if __name__=="__main__":
    diff,readout=finite_example()
    print(json.dumps({"finite_phase_difference":diff,"finite_high_z_T23_difference":readout,
                      "formal_pure_clock_output_at_seed":pure_comparison()},indent=2))
