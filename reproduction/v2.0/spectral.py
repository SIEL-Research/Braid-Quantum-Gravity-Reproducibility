"""Contract (56) by index and find the three event lines without a line ansatz."""
from itertools import product
import sympy as s
from model import crossing


def evaluate(srcdata, operators, selection):
    answers={}
    for row in srcdata['sectors']:
        R=s.Matrix(crossing(srcdata['row_to_column'],row['negative_rows']))
        # Independent indexed contraction for (56), no use of model.parent or its eigenvectors.
        j=[0,3,2,1,4]
        def rotate(A):
            return s.Matrix(25,25,lambda n,m:A[5*(n%5)+j[m%5],5*j[n//5]+m//5])
        C=rotate(R)
        z=s.Matrix(25,1,lambda n,m:int(n%5==j[n//5]))
        P=z*z.T
        H=6*C+3*R*C-3*R*C*C+3*rotate(R*C)-25*P-6*C*P*C+12*P*C+12*C*P
        F=(H*H-10*H+12*s.eye(25))/12
        HR=H*R
        L=s.Matrix(5,5,lambda a,b:sum(F[5*j[a]+i,5*j[l]+k]*HR[5*l+k,5*b+i] for l,i,k in product(range(5),repeat=3)))
        m=str(row['mask'])
        old=operators[int(m)]
        assert H==s.Matrix(old['H']) and L==s.Matrix(old['L'])
        eig=[(L-t*s.eye(5)).nullspace()[0].normalized() for t in (-4,-5,-7)]
        V=s.Matrix.hstack(*eig)
        P0=eig[0]*eig[0].T
        assert P0==s.diag(0,0,0,0,1)
        K=s.kronecker_product(V,V)
        q=K.T*R*K
        assert R*K==K*q
        M=s.Matrix(3,3,lambda a,b:q[3*b+a,3*a+b])
        assert all(q[3*b+a,3*a+b]**2==1 for a,b in product(range(3),repeat=2))
        strict=all(M[0,i]==M[i,0]==1 for i in range(3))
        assert M==M.T and M.diagonal()==s.ones(1,3)
        assert (M.rank()>1)==(M[0,1]*M[0,2]*M[1,2]==-1)
        # Receiver Gram and extraction of the three event edges.
        def edge(a,b):return eig[a]*eig[b].T+eig[b]*eig[a].T
        X,Y=edge(0,1),edge(0,2)
        Z=X*Y+Y*X
        assert Z==edge(1,2)
        O=[P0,X,Y,Z]
        assert s.Matrix(4,4,lambda i,j:(O[i]*O[j]).trace())==s.diag(1,2,2,2)
        answers[m]=dict(phases=[int(M[i,j]) for i,j in [(0,1),(0,2),(1,2)]],rank=M.rank(),strict=strict,
                      conditions_met=bool(strict and M.rank()>1),columns=str(V))
    assert [int(m) for m,row in answers.items() if row['conditions_met']]==selection['all']
    return answers
