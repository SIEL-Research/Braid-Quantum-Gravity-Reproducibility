"""Test the retained words, terminal velocities, and oriented low-wall charge."""
import json
import sympy as s
from normal_flux import endpoint_index
import source_core as src


def main():
    F,J,R,T,A,B,mu,y=s.symbols("F J R T A B mu y")
    # J=F'. Scale by adding R*F to A; shear by T*J times physical Y.
    first=B+T*J*(A+R*F)
    reverse=B+T*J*A
    delta=s.expand(first-reverse)
    assert delta==R*T*F*J
    # Work is minus the variation of the Gauss coefficient against a pure frame test.
    # Continuum coframe on the lower wall. The three frame tests in W8
    # select the constant, constant and quadratic moments of the cap.
    cap = s.zeros(4)
    du_a, du_b = s.symbols("du_a du_b")
    cap[1,:] = s.Matrix([[mu*A*B*y*y,1-mu*A*B*y*y,du_a*y,du_b*y]])
    cap[2,:] = s.Matrix([[0,0,A,B]])
    low = src.value(cap,src.GEN[1]*src.ETA,(0,3))
    other = src.value(cap,src.GEN[2]*src.ETA,(0,3))
    tests = [s.Poly(other,y).nth(0),s.Poly(low,y).nth(0),s.Poly(low,y).nth(2)]
    assert tests == [A,-B,mu*A*B**2]
    rate=s.diff(low,B)*F*J
    assert s.Poly(rate,y).coeff_monomial(1)==-F*J
    assert s.Poly(rate,y).coeff_monomial(y**2)==2*mu*A*B*F*J
    u=s.symbols("u")
    f=s.Function("f")(u)
    assert s.diff(f*f/2,u)==f*f.diff(u)
    index=endpoint_index()
    phases=list(map(s.Rational,index["vertex_phases"]))
    assert not any(1<v<s.Rational(6,5) for v in phases)
    # Bases of the three coordinate vector fields in (scale, shear, product).
    scale,shear,product=s.symbols("scale shear product")
    coords=[scale,shear,product]
    X=s.Matrix([1,0,0])
    Y=s.Matrix([0,1,scale])
    C=s.Matrix([0,0,1])
    def comm(a,b):return b.jacobian(coords)*a-a.jacobian(coords)*b
    assert comm(X,Y)==C and comm(X,C)==comm(Y,C)==s.zeros(3,1)
    # Low-wall tests on disjoint support read a, -b and mu*a*b^2.
    ra,rb,r2=s.symbols("ra rb r2")
    variables=[A,B,ra,rb,r2]
    theta=s.Matrix([0,0,*tests])
    omega=theta.jacobian(variables)-theta.jacobian(variables).T
    qa=ra+mu*B**2*r2
    qb=rb-2*mu*A*B*r2
    def differential(expr):
        return s.Matrix([expr]).jacobian(variables)
    moment_X=-F*qa
    moment_Y=A*J*qb
    moment_C=F*J*qb
    def lift(da,db,dqa,dqb):
        # Keep the third physical frame angle fixed in this representative.
        return s.Matrix([da,db,dqa-2*mu*B*db*r2,dqb+2*mu*(da*B+A*db)*r2,0])
    lx,ly,lc=lift(F,0,0,0),lift(0,A*J,J*qb,0),lift(0,F*J,0,0)
    for velocity,moment in ((lx,moment_X),(ly,moment_Y),(lc,moment_C)):
        assert (velocity.T*omega-differential(moment)).applyfunc(s.expand)==s.zeros(1,5)
    assert (ly.jacobian(variables)*lx-lx.jacobian(variables)*ly-lc).applyfunc(s.expand)==s.zeros(5,1)
    assert s.expand((differential(moment_X)*ly)[0]+moment_C)==0
    assert s.expand((differential(moment_X)*lc)[0])==s.expand((differential(moment_Y)*lc)[0])==0
    assert s.expand(s.diff(moment_C,r2) + 2*mu*A*B*F*J)==0
    return {"normalized_Hamiltonians":list(map(str,[moment_X,moment_Y,moment_C])),
            "retained_words":index["group_outputs"],"order_difference":str(delta),
            "oriented_Gauss_density":str(low),"bracket_charge_rate":str(rate),
            "parameter_brackets":["[X,Y]=C","[X,C]=0","[Y,C]=0"]}


if __name__=="__main__":
    print(json.dumps(main(),indent=2))
