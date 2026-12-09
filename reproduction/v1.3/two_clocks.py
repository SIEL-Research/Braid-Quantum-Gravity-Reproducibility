"""Original cap readouts and the joint two-clock variation on the pp-wave sector."""
import json
import sympy as s

import source_core as src


def cap_readouts():
    rho,mu,b,bu,J,Ju,y=s.symbols("rho mu b bu J Ju y")
    h=(mu*rho+Ju)*b+J*bu
    e=src.I.copy()
    e[1,:]=s.Matrix([[rho-1+h*y*y,1-h*y*y,0,bu*y]])
    e[2,:]=s.Matrix([[2*J*b*y,-2*J*b*y,1,b]])
    boost,rotation=[src.value(e,T*src.ETA,(0,3)) for T in (src.GEN[1],src.GEN[4])]
    expected=(mu*rho+Ju)*b**2-J*b*bu
    assert s.expand(boost+b-expected*y*y)==0
    assert s.expand(rotation+rho-1+h*y*y)==0
    assert s.simplify(expected.subs(Ju,-2*mu*(rho-1))-(mu*(2-rho)*b**2-J*b*bu))==0

    # Compare the actual second leg of a curved t,z source word with direct insertion.
    G,L=src.GEN[1]-src.GEN[3],src.GEN[2]-src.GEN[4]
    U=src.expnil(s.Rational(2,17)*G+s.Rational(1,13)*L)
    after=src.li(src.expnil(s.Rational(3,17)*G+s.Rational(1,13)*L))
    sample=e.subs({rho:s.Rational(7,6),mu:s.Rational(1,32),b:s.Rational(2,9),
                   bu:s.Rational(4,7),J:s.Rational(-2,33),Ju:s.Rational(-1,96),y:s.Rational(1,3)})
    face=src.face(sample,[U,src.I,after,src.I],(0,3))
    def read(dH):return src.value(sample,(dH-src.li(dH))*src.ETA/2,(0,3))
    assert [read(U*T*after) for T in src.GEN]==[src.pair(face["momenta"][1],T) for T in src.GEN]
    assert any(read(U*T*after)!=read(T*U*after) for T in src.GEN)
    # On the high wall the oriented Gauss term is the negative of the interior face term.
    high=e.copy()
    high[2,0]=J*(1+2*b*y)
    high[2,1]=-high[2,0]
    # Keep the otherwise unneeded wave-dependent part of e_x arbitrary.
    off=s.Symbol("off")
    high[1,0]+=off
    high[1,1]-=off
    high_rotation=-src.value(high,src.GEN[5]*src.ETA,(0,3))
    assert s.expand(high_rotation-rho*J*(1+2*b*y))==0
    return {"high_T23":str(high_rotation.factor()),"T02":str(boost.factor()),"T13":str(rotation.factor())}


def potential():
    u,mu=s.symbols("u mu")
    U,b,rb,r,c,dU,db,drb,dr,dc=[s.Function(n)(u) for n in
                              ("U","b","rb","r2","rc","dU","db","drb","dr2","drc")]
    rho=U.diff(u)
    x=U-u
    P=mu*(2-rho)*b*b+2*mu*x*b*b.diff(u)
    dP=mu*(-dU.diff(u)*b*b+2*(2-rho)*b*db)+2*mu*(dU*b*b.diff(u)+x*(b*db).diff(u))
    rt=s.Function("rt")(u)
    drt=s.Function("drt")(u)
    J=-2*mu*x
    theta=-b*drb+P*dr+(1-rho)*dc+rho*J*drt
    d_pair=-db*rb-b*drb+dP*r+P*dr-dU.diff(u)*c+(1-rho)*dc
    d_pair+=(dU.diff(u)*J-2*mu*rho*dU)*rt+rho*J*drt
    q=rb+2*mu*(2*rho-3)*b*r+2*mu*x*b*r.diff(u)
    p=q/rho
    A=c+mu*r*b*b-p*b-J*rt
    k=-2*mu*r*b*b.diff(u)+2*mu*rho*rt-A.diff(u)
    dm=rho*db+b*dU.diff(u)
    # Integration by parts sign is fixed by this total derivative identity.
    edge=A*dU-2*mu*x*b*r*db
    assert s.simplify(theta-d_pair-p*dm-k*dU-edge.diff(u))==0
    return {"primitive":"kappa*integral(p*delta(m)+k*delta(U))","m":"U_prime*b"}


def algebra():
    u=s.symbols("u")
    U,p,k=[s.Function(n)(u) for n in ("U","p","k")]
    h,g,f,j=[s.Function(n) for n in ("h","g","f","j")]
    rho=U.diff(u)
    F=k*h(U)+p*rho*f(U)
    G=k*g(U)+p*rho*j(U)
    def eu(L):
        return s.diff(L,U)-s.diff(s.diff(L,rho),u)
    bracket=s.expand(eu(F)*g(U)-h(U)*eu(G))
    # Neither generator depends on m, so the m,p contribution is zero.
    t=g(U)*h(U).diff(U)-h(U)*g(U).diff(U)
    d=(g(U)*f(U)).diff(U)-(h(U)*j(U)).diff(U)
    desired=k*t+p*rho*d
    boundary=(p*(h(U)*j(U)-g(U)*f(U))).diff(u)
    assert s.simplify(bracket-desired-boundary)==0
    assert s.simplify(eu(F)-(k*h(U).diff(U)-p.diff(u)*f(U)))==0
    eta=s.Function("eta")(U)
    other=(U-1)*eta
    assert s.expand(eta*other.diff(U)-other*eta.diff(U)-eta**2)==0
    return {"geometric_clock_commutator":"h*g'-g*h'",
            "Poisson_labels":["g*h'-h*g'","(g*f)'-(h*j)'"],
            "example_geometric_output":"eta**2"}


if __name__=="__main__":
    print(json.dumps({"wall":cap_readouts(),"potential":potential(),"algebra":algebra()},indent=2))
