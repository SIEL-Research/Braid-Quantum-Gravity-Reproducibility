"""Full Palatini face derivatives before restriction to a coframe family."""
import sympy as s
from itertools import permutations,combinations
from functools import lru_cache
import ast
I=s.eye(4); Z=s.zeros(4); ETA=s.diag(-1,1,1,1)
PAIRS=list(combinations(range(4),2))
GEN=[]
for i in range(1,4):
 g=s.zeros(4);g[0,i]=g[i,0]=1;GEN.append(g)
for i,j in combinations(range(1,4),2):
 g=s.zeros(4);g[i,j]=1;g[j,i]=-1;GEN.append(g)
def eps(p):return (-1)**sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))
def li(U):return ETA*U.T*ETA
def pair(a,b):return s.trace(a*b)/2
def fact(M):return M.applyfunc(s.factor)
def expnil(a):
 assert a**3==Z
 return I+a+a*a/2
@lru_cache(None)
def terms(pr):
 out=[]
 for mu,nu,rho,sigma in permutations(range(4)):
  if tuple(sorted((rho,sigma)))!=pr:continue
  for a,b,c,d in permutations(range(4)):
   out.append((mu,a,nu,b,c,d,s.Rational((1 if rho<sigma else -1)*eps((mu,nu,rho,sigma))*eps((a,b,c,d)),8)))
 return out
def value(e,raised,pr):
 return s.expand(sum(q*e[mu,a]*e[nu,b]*raised[c,d] for mu,a,nu,b,c,d,q in terms(pr)))
def flux(e,pr):
 out=s.zeros(4)
 for G in GEN:out+=value(e,G*ETA,pr)/pair(G,G)*G
 return out

def face(e,legs,pr):
 H=I
 for g in legs:H=H*g
 H=H.applyfunc(s.expand); hi=li(H); odd=(H-hi)/2; raised=odd*ETA
 force=s.zeros(4)
 for mu,a,nu,b,c,d,q in terms(pr):
  v=q*raised[c,d]
  if v:
   force[mu,a]+=v*e[nu,b]; force[nu,b]+=v*e[mu,a]
 pi=flux(e,pr); B=(H*pi+pi*hi)/2; prefix=I; mom=[]
 for k,g in enumerate(legs):
  C=prefix if k<2 else prefix*g
  M=li(C)*B*C
  mom.append(M if k<2 else -M);prefix=prefix*g
 return dict(holonomy=H,odd=odd,coframe=fact(force),momenta=[fact(x) for x in mom],value=s.factor(pair(pi,odd)))
def shift(v,d,sg=1):return tuple(a+(sg if i==d else 0) for i,a in enumerate(v))
def full_euler(field):
 origin=(0,0,0,0)
 @lru_cache(None)
 def cellface(v,mu,nu):
  e,U=field(v);_,Um=field(shift(v,mu));_,Un=field(shift(v,nu))
  return face(e,[U[mu],Um[nu],li(Un[mu]),li(U[nu])],(mu,nu))
 force=s.zeros(4);mom=[s.zeros(4) for _ in range(4)];faces=[]
 for mu,nu in PAIRS:
  f=cellface(origin,mu,nu);force+=f['coframe'];faces.append(f)
  for d,v,k in [(mu,origin,0),(nu,shift(origin,mu,-1),1),(mu,shift(origin,nu,-1),2),(nu,origin,3)]:mom[d]+=cellface(v,mu,nu)['momenta'][k]
 rows=[s.factor(v) for v in force]+[s.factor(pair(M,G)) for M in mom for G in GEN]
 return rows,faces

def parse(expr):
 node=ast.parse(expr,mode='eval')
 allowed=(ast.Expression,ast.BinOp,ast.Name,ast.Constant,ast.UnaryOp,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.USub,ast.UAdd,ast.Load)
 assert all(isinstance(n,allowed) for n in ast.walk(node))
 names={n.id:s.Symbol(n.id) for n in ast.walk(node) if isinstance(n,ast.Name)}
 return s.sympify(expr,locals=names)
def ser(obj):
 if isinstance(obj,s.MatrixBase):return [[str(v) for v in row] for row in obj.tolist()]
 if isinstance(obj,(tuple,list)):return [ser(v) for v in obj]
 if isinstance(obj,dict):return {str(k):ser(v) for k,v in obj.items()}
 return str(obj)
