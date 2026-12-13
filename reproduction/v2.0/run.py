"""Reconstruct (T1), scan the event modes (T2), and enumerate (T4) branches."""
from itertools import product
import numpy as np
import sympy as s
from model import I, J, p, k, crossing, parent, classify, record


def evaluate(source, original):
    rows=[]; events={}; operators={}
    for data,old in zip(source['sectors'],original,strict=True):
        m=data['mask']
        assert m==old['sector']
        R=crossing(source['row_to_column'],data['negative_rows'])
        T=np.trace(R.reshape(5,5,5,5),axis1=1,axis2=3)
        assert np.array_equal(4*I-T.T@T,3*np.outer(p,p))
        pi=[R@k(np.outer(z,p),I)@R.T for z in I]
        pj=[R@k(I,np.outer(z,p))@R.T for z in I]
        assert np.array_equal(np.stack([x@y@k(p,p) for x in pi for y in pj],1),R)
        H,L=parent(R)
        assert s.Matrix(L).eigenvals()=={a:1 for a in [-7,-5,-4,-1,7]}
        A,B=k(R,I),k(I,R)
        assert np.array_equal(A@B@A,B@A@B)
        assert np.array_equal(R@R,np.eye(25))
        psi=k(J.ravel(),p)
        histories=((A,A,B),(B,A,A))
        baseline=[record(gs,psi) for gs in histories]
        assert [z['prob'] for z in baseline]==old['final_return_with_record']
        assert [z['parts'][0]['tail'] for z in baseline]==[old['left'][0],old['right'][0]]
        events[m]=dict(H=H.tolist(),L=L.tolist(),base=baseline)
        operators[m]=(R,A,B,psi)
        for r,t in product((-1,1),repeat=2):
            u,v=I[0]+r*I[2],I[1]+t*I[3]
            q=classify(R,L,u,v)
            if q['closed']:
                signs=[]
                for x in [p,u,v]:
                    line=[]
                    for y in [p,u,v]:
                        z=R@k(x,y)
                        sign=int(k(y,x)@z)//int(z@z)
                        assert abs(sign)==1 and np.array_equal(z,sign*k(y,x))
                        line.append(sign)
                    signs.append(line)
                q.update(signs=signs,entangles=s.Matrix(signs).rank()>1)
                assert q['eligible']==(q['strict'] and q['match'] and q['entangles'])
            rows.append(dict(s=m,r=r,t=t,**q))
    def select(*omit):
        return sorted({z['s'] for z in rows if z['closed'] and all(z[key] for key in ('strict','entangles','match') if key not in omit)})
    decisions={name:select(*omit) for name,omit in [('all',()),('without_strict',('strict',)),('without_match',('match',)),('without_entangling',('entangles',)),('strict_only',('entangles','match'))]}
    probes={}
    for z in rows:
        if not z['eligible']: continue
        m=z['s']
        R,A,B,psi=operators[m]
        u,v=I[0]+z['r']*I[2],I[1]+z['t']*I[3]
        proj2=2*np.outer(p,p)+np.outer(u,u)+np.outer(v,v)
        cup4=proj2@J@proj2.T
        assert (cup4**2).sum()==16*3
        G=[np.eye(125,dtype=np.int64),A,B,A@B,B@A,A@B@A]
        assert len({g.tobytes() for g in G})==6
        for name,x,group,obs in [('selected',psi,None,True),('projected',k(cup4.ravel(),p),None,True),('generated',psi,G,True),('no_mark',psi,None,False),('generated_no_mark',psi,G,False)]:
            res=[record(gs,x,group,obs) for gs in ((A,A,B),(B,A,A))]
            probes[name]=res
    return dict(operators=events,receiver=rows,selection=decisions,histories=probes)
