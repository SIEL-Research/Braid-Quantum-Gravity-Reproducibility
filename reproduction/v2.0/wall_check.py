"""Local coordinate and frame tests (T3), with K denoting the derivative of F."""
import sympy as s
from model import wall


def evaluate():
    # Exact wall kinematics. Independent symbols for all longitudinal corrections.
    V,P,B0,c,h,a,b=s.symbols('V P B0 c h a b')
    E=s.Matrix([[1+V,-V,P,B0],[V,1-V,P,B0],[c,-c,a,b],[h,-h,0,1]])
    eta=s.diag(-1,1,1,1)
    g=(E*eta*E.T).applyfunc(s.expand)
    Q=wall(g)
    assert (wall(Q)-g).applyfunc(s.cancel)==s.zeros(4)
    assert s.expand(E.det())==a
    assert Q.shape==(4,4) and g[2,3]==b and g[2,2]==a*a+b*b
    # Vertical T03 frame test leaves the metric invariant. W8 pairs it with stretch.
    T=s.zeros(4);T[0,3]=T[3,0]=1
    assert T*eta+eta*T.T==s.zeros(4)
    vertical=(E*T)*eta*E.T+E*eta*(E*T).T
    assert vertical.applyfunc(s.expand)==s.zeros(4)
    # W8 at fixed r2, including the frame component. Evaluate the skew form.
    ra,rb,r2,mu=s.symbols("ra rb r2 mu")
    mom=s.Matrix([a,-b,mu*a*b**2])
    jac=mom.jacobian([a,b])
    assert jac.T*s.Matrix([1,0,0])==s.Matrix([1,0])
    assert jac[:2,:].det()==-1
    S,t,F0,K=s.symbols('S T F K')
    delta=s.expand((g[2,3]+t*(a+S*F0)*K)-(g[2,3]+t*a*K))
    assert delta==S*t*F0*K
    return dict(E=str(E),g=str(g),domain=str(g[0,0])+' < 0, a>0',detE=str(s.expand(E.det())),order=str(delta),metric_inverse_residual=str((wall(Q)-g).applyfunc(s.cancel)),frame_metric_response=str(vertical.applyfunc(s.expand)),work_coefficients=str(jac))
