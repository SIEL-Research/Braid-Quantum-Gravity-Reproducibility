"""Eliminate the transverse null-rotation links with their actual offset equations."""
from functools import lru_cache
import json

import sympy as s

from transverse_stencil import source_rows, src


def equal(a,b):
    assert s.expand(a-b)==0


def elimination(rows):
    var=s.Symbol
    rho,k=s.symbols("rho k")
    def curl(channel,suffix,up):
        return (var("nowy"+channel+"1"+suffix)+var("nowz"+channel+"2"+suffix)
                -var("nowy"+channel+"1"+up)-var("nowz"+channel+"1"+suffix))
    for channel,coframe,edge,sign in (("g",3,30,1),("l",2,29,-1)):
        here=curl(channel,"","p")
        back=curl(channel,"m","")
        equal(rows[coframe],sign*rho*here)
        equal(rows[edge],-sign*rho*(var("nowz"+channel+"1m")+(here+back)/2))
    # On shell both z links vanish. Both y links then have zero forward z difference.
    symbol_set=set().union(*(r.free_symbols for r in rows))
    on_shell={}
    for v in symbol_set:
        if v.name.startswith(("now","next","prev")):
            if "zg" in v.name or "zl" in v.name:
                on_shell[v]=0
            elif v.name.endswith(("p","m")):
                on_shell[v]=var(v.name[:-1])
    coframe,time,transverse=[rows[i].xreplace(on_shell) for i in (0,16,36)]
    slope,slope_back=var("l1"),var("l0")
    prior={var(name+"1"):var(name+"0") for name in ("b","l","nowyg","nextyg")}
    prior[var("b2")]=var("b1")
    back=coframe.xreplace(prior)
    equal(coframe,k*(var("b2")-var("b1")-slope)-(var("nextyg1")-var("nowyg1")))
    equal(time+transverse-rho*(coframe+back)/2,k*rho*(slope_back-slope)/2)
    # Reusing the present coframe at the backward vertex changes the equation.
    assert s.expand(time+transverse-rho*coframe-k*rho*(slope_back-slope)/2)!=0
    return {"eliminated_z_generators":["G","L"],"remaining_metric_identity":"k*rho*(ell_minus-ell)/2"}


def source_order(rows,field,variables):
    values={v.as_expr():s.Rational(i*i+2,3*i+19) for i,v in enumerate(variables.values())}
    @lru_cache(None)
    def raw(site):
        co,links=field(site)
        def convert(a):
            return s.Matrix([[v.as_expr().xreplace(values) for v in line] for line in a])
        return convert(co),tuple(convert(a) for a in links)
    native,faces=src.full_euler(raw)
    assert native==[v.xreplace(values) for v in rows]
    origin=(0,0,0,0)
    e,U=raw(origin)
    plus_t,plus_z=raw(src.shift(origin,0))[1],raw(src.shift(origin,3))[1]
    tail=plus_t[3]*src.li(plus_z[0])*src.li(U[3])
    def response(word):
        return src.value(e,(word-src.li(word))*src.ETA/2,(0,3))
    moments=[src.pair(faces[2]["momenta"][1],T) for T in src.GEN]
    assert moments==[response(U[0]*T*tail) for T in src.GEN]
    assert moments!=[response(T*U[0]*tail) for T in src.GEN]


def frame_witness():
    G,L=src.GEN[1]-src.GEN[3],src.GEN[2]-src.GEN[4]
    k=s.Rational(1,19)
    def angle(site):
        return (site[0]+site[1]+1)*(site[2]+2)**2/s.Integer(13)
    def frame(site):
        return src.expnil(angle(site)*G)
    @lru_cache(None)
    def dressed(site):
        y,z=site[2]+2,site[3]+1
        V=k*y*z
        e=src.I.copy()
        for axis in (0,1):
            e[axis,0]+=V
            e[axis,1]-=V
        u=src.expnil(k*(z*G+y*L))
        M=frame(site)
        return e*M.T,tuple(M*a*src.li(frame(src.shift(site,i))) for i,a in enumerate((u,u,src.I,src.I)))
    rows,_=src.full_euler(dressed)
    assert rows==[0]*40
    offsets=[]
    for y in (-1,0,1):
        site=(0,0,y,0)
        e,links=dressed(site)
        assert (e*src.ETA*e.T)[2,3]==0
        offset=(angle(site)-angle(src.shift(site,0)))/k
        offsets.append(offset)
        assert links[0]==src.expnil(k*((1+offset)*G+(y+2)*L))
    second=offsets[2]-2*offsets[1]+offsets[0]
    assert second!=0
    sigma,rho,V,d,b,F=s.symbols("sigma rho V d b F")
    M=src.expnil(sigma*G)
    T=src.GEN[5]
    assert src.li(M)*T*M==T-sigma*L
    e=src.I.copy()
    e[1,:]=s.Matrix([[rho-1+V,1-V,0,d]])
    e[2,:]=s.Matrix([[F,-F,1,b]])
    high=-src.value(e*M.T,T*src.ETA,(0,3))
    equal(high,rho*(F+sigma))
    return {"raw_B_second_difference":str(second),"q_yz":0,
            "fixed_upper_T23_density":str(high.factor()),"fixed_material_frame_clock_correction":"rho*sigma_bar*W_prime"}


if __name__=="__main__":
    rows,field,variables=source_rows()
    source_order(rows,field,variables)
    print(json.dumps({"elimination":elimination(rows),"frame_example":frame_witness()},indent=2))
