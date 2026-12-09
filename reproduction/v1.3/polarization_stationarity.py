"""Unrestricted Euler derivatives of the ordered lattice action at finite pp amplitude."""
from itertools import combinations,permutations
import json
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent
with np.load(BASE / "polarization_grid.npz", allow_pickle=False) as geometry:
    cells, edges, internal, incoming = (geometry[k] for k in ("cells","edges","internal","incoming"))
offset = 16 * len(cells)


def wave_directions():
    records = json.loads((BASE / "polarization_profiles.json").read_text())
    profiles = {(r["kind"],r["phase"]):np.array(r["AB"], dtype=int) for r in records}
    zero = np.zeros(2,dtype=int)
    frame = np.zeros((len(cells),4,4,2),dtype=int)
    logs = np.zeros((len(edges),6,2),dtype=int)
    for i,(t,x,y,z) in enumerate(cells):
        cross,diag,linear = [profiles.get((key,t+x),zero) for key in "abc"]
        value = 2*y*z*cross + (y*y-z*z)*diag + 10*(y-z)*linear
        frame[i,:2,0] = value
        frame[i,:2,1] = -value
    for i,(t,x,y,z,axis) in enumerate(edges):
        if axis < 2:
            cross,diag = [profiles.get((key,t+x),zero) for key in "lk"]
            logs[i,1] = 2*(z*cross+y*diag)
            logs[i,2] = 2*(y*cross-z*diag)
            logs[i,3:5] = -logs[i,1:3]
    return np.vstack((frame.reshape(-1,2),logs.reshape(-1,2))).astype(object)
eye=np.eye(4,dtype=int).astype(object)
metric=np.array([-1,1,1,1],dtype=object)
pairs=list(combinations(range(4),2))
gen=[]
for a,b in pairs:
    g=0*eye
    g[a,b],g[b,a]=1,1 if a==0 else -1
    gen.append(g)
G,H=gen[1]-gen[3],gen[2]-gen[4]
D=2*800**2


def adj(value):
    return value.swapaxes(-1,-2)*metric[:,None]*metric[None,:]


def parity(indices):
    return (-1)**sum(i>j for k,i in enumerate(indices) for j in indices[k+1:])


class Source:
    def __init__(self):
        self.wave = wave_directions()
        self.frame=np.tile(800*eye,(len(cells),1,1))
        for i,(_,_,y,z) in enumerate(cells):
            self.frame[i,:2,0]+=int(y*z)
            self.frame[i,:2,1]-=int(y*z)
        self.log=np.zeros((len(edges),6),dtype=object)
        for i,(_,_,y,z,d) in enumerate(edges):
            if d<2:self.log[i,1:5]=(int(z),int(y),-int(z),-int(y))
        self.faces=[]
        lookup={tuple(r):i for i,r in enumerate(edges)}
        shifts=np.eye(4,dtype=int)
        for mu,nu in pairs:
            m,n=sorted(set(range(4))-{mu,nu})
            terms=[(a,b,c,d,4*parity((m,n,mu,nu))*parity((a,b,c,d)))
                   for a,b,c,d in permutations(range(4))]
            for back in (False,True):
                words=[]
                for v in cells:
                    if back:
                        s=v-shifts[mu]-shifts[nu]
                        legs=((v-shifts[mu],mu),(s,nu),(s,mu),(v-shifts[nu],nu))
                    else:
                        legs=((v,mu),(v+shifts[mu],nu),(v+shifts[nu],mu),(v,nu))
                    words.append([lookup[(*p,d)] for p,d in legs])
                self.faces.append((m,n,terms,np.array(words).T,(back,back,not back,not back)))

    def gradient(self,a,b,direct=False,two_cuts=False):
        delta=self.wave@np.array([a,b],dtype=object)
        e=self.frame+delta[:offset].reshape(-1,4,4)
        log=self.log+delta[offset:].reshape(-1,6)
        assert not np.any(log[:,0]) and not np.any(log[:,5])
        assert np.array_equal(log[:,1:3],-log[:,3:5])
        X=log[:,1,None,None]*G+log[:,2,None,None]*H
        link=D*eye+1600*X+X@X
        frame_force=np.zeros_like(e)
        moment=np.zeros((3 if two_cuts else 2,len(edges),6),dtype=object)
        slabs=(cells[:,0]>2).astype(int)
        if two_cuts:slabs+=(cells[:,0]>3).astype(int)
        for m,n,terms,indices,flags in self.faces:
            f=[adj(link[k]) if inv else link[k] for k,inv in zip(indices,flags)]
            pre=[eye]
            for value in f:pre.append(pre[-1]@value)
            post=[eye]
            for value in reversed(f):post.insert(0,value@post[0])
            raised=(pre[4]-adj(pre[4]))*metric
            coef=np.zeros_like(e)
            for i,j,c,d,w in terms:
                t=w*raised[:,c,d]
                frame_force[:,m,i]+=t*e[:,n,j]
                frame_force[:,n,j]+=t*e[:,m,i]
                coef[:,c,d]+=w*e[:,m,i]*e[:,n,j]
            co=metric[:,None]*coef.swapaxes(-1,-2)
            co=co-adj(co)
            for k,(edge,inv) in enumerate(zip(indices,flags)):
                # Trace cyclicity retains the actual ordered prefix and suffix.
                # Forward insertion g U; inverse insertion -U^-1 g.
                matrix=-(post[k+1]@co@pre[k+1]) if inv else post[k]@co@pre[k]
                for g,(i,j) in enumerate(pairs):
                    values=matrix[:,j,i]+(1 if i==0 else -1)*matrix[:,i,j]
                    if direct:
                        insert=gen[g]@link[edge]
                        product=pre[k]@(adj(insert) if inv else insert)@post[k+1]
                        explicit=((product-adj(product))*metric*coef).sum(axis=(1,2))
                        assert np.array_equal(values,explicit)
                    np.add.at(moment[:,:,g],(slabs,edge),values)
        return frame_force,moment


def certify():
    src = Source()
    frame_rows = internal[internal < offset]
    link_rows = internal[internal >= offset] - offset
    fixed = incoming - offset
    assert not np.any(src.wave[incoming]) and not np.any(src.wave[:16])
    nodes = 0
    for b in range(11):
        for a in range(11-b):
            force, moment = src.gradient(a,b,direct=(a==1 and b==1))
            initial = moment[0].ravel()[fixed]
            if nodes == 0:
                baseline = initial.copy()
            assert not np.any(force.ravel()[frame_rows]), (a,b,"coframe")
            assert not np.any(moment.sum(axis=0).ravel()[link_rows]), (a,b,"link")
            assert np.array_equal(initial,baseline), (a,b,"incoming")
            nodes += 1
    return dict(degree_bound=10,nodes=nodes,coframe_rows=len(frame_rows),
                link_rows=len(link_rows),incoming_momenta=len(fixed))


if __name__ == "__main__":
    print(json.dumps(certify(), indent=2))
