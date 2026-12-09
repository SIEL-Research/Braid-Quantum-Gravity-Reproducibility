"""Independent ordered insertions at the two one-edge endpoints, including all polynomial coefficients."""
from fractions import Fraction as F
from math import comb
import json
import sys
import numpy as np
from polarization_stationarity import Source,D,adj,eye,gen,G,H,metric,cells,edges,offset

sites=((2,1,-1,2),(2,2,-1,1))


class Local:
    def __init__(self,layer=2):
        src=Source()
        edge={tuple(r):i for i,r in enumerate(edges)}
        self.records=[]
        self.sites=[(layer,*s[1:]) for s in sites]
        for site in self.sites:
            ed=edge[(*site,2)]
            records=[]
            for m,n,terms,ix,flags in src.faces:
                for k,c in zip(*np.nonzero(ix[:,cells[:,0]<=layer]==ed)):
                    ids=ix[:,c]
                    records.append((m,n,terms,k,flags,src.frame[c],src.wave[16*c:16*c+16].reshape(4,4,2),
                                    src.log[ids],src.wave[offset:].reshape(-1,6,2)[ids],ids))
            self.records.append(records)

    def value(self,a,b,control=False):
        par=np.array([a,b],dtype=object)
        vals=[];negative=0
        for records in self.records:
            J=np.full(6,0,dtype=object)
            for m,n,terms,k,flags,e0,de,l0,dl,ids in records:
                e=e0+de@par
                logs=l0+dl@par
                X=logs[:,1,None,None]*G+logs[:,2,None,None]*H
                links=D*eye+1600*X+X@X
                factors=[adj(v) if inv else v for inv,v in zip(flags,links)]
                coef=0*eye
                for i,j,c,d,w in terms:coef[c,d]+=w*e[m,i]*e[n,j]
                for t,g in enumerate(gen):
                    parts=list(factors)
                    parts[k]=adj(g@links[k]) if flags[k] else g@links[k]
                    direct=parts[0]@parts[1]@parts[2]@parts[3]
                    v=np.sum(coef*((direct-adj(direct))*metric))
                    J[t]-=v
                    if control:
                        # Wrong insertion: substitute the first anchor's link
                        # into the differentiated slot, leaving other legs as is.
                        parts[k]=adj(g@links[0]) if flags[k] else g@links[0]
                        bad=parts[0]@parts[1]@parts[2]@parts[3]
                        negative+=int(v!=np.sum(coef*((bad-adj(bad))*metric)))
            vals.append(np.array([F(2*int(v),64*800**2*D**4) for v in J],dtype=object))
        return vals,negative


def main(layer=2):
    local=Local(layer)
    raw,negative=local.value(1,1,True)
    assert negative>0
    # J has degree <=10, its quadratic Casimir degree <=20.
    table={}
    for a in range(21):
        for b in range(21-a):
            J,_=local.value(a,b)
            table[a,b]=[v[:3]@v[:3]-v[3:]@v[3:] for v in J]
    coefs=[{},{}]
    for i,j in table:
        for k in range(2):
            d=sum((-1)**(i+j-u-v)*comb(i,u)*comb(j,v)*table[u,v][k]
                  for u in range(i+1) for v in range(j+1))
            if d:coefs[k][i,j]=d
    return dict(sites=local.sites,face_slot_counts=list(map(len,local.records)),
                rejected_wrong_anchor_components=negative,degree_bound=20,nodes=len(table),
                newton=[{f'{i},{j}':str(v) for (i,j),v in row.items()} for row in coefs])


def check():
    from sympy import Rational, Matrix, binomial, expand_func, symbols
    a,b = symbols("A B")
    c = Rational(2560001,10240000)
    quad = 3*b*b/25600
    diff = (a*a-a)/2560000
    formulas = [[c-b/80,c-b/80+quad+diff],
                [c+quad+diff,c+3*b/80+quad+(a*a+a)/2560000]]
    result = []
    for i,layer in enumerate((2,3)):
        record = main(layer)
        polynomials = []
        for coefficients in record["newton"]:
            expr = 0
            for ij,value in coefficients.items():
                m,n = map(int,ij.split(","))
                expr += Rational(value)*binomial(a,m)*binomial(b,n)
            polynomials.append(expand_func(expr).expand())
        assert all((x-y).expand()==0 for x,y in zip(polynomials,formulas[i]))
        jac = Matrix(polynomials).jacobian([a,b]).det().subs({a:0,b:0})
        assert jac == -Rational(1 if i==0 else 3,204800000)
        result.append(dict(**record,jacobian=str(jac)))
    return result


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
