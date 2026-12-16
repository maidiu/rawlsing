from fractions import Fraction as F
from itertools import product
from dataclasses import replace
from B98_QUANTITATIVE_RIVALS import Claim,Rival,query,verify,classify,alternatives
from test_B92_FIXED_DENOMINATOR_FEASIBILITY import build
from test_B88_JOINT_CONTEXT_CONCLUSIONS import fixture


def c(i,relation,threshold=F()): return Claim(((i,F(1)),),relation,threshold)


def test_joint_magnitude_rivals_vs_explicit_completions():
    a,b=fixture(); a.append(((0,1,0,None),2)); p,_=build(a,b)
    cases=tuple(product(*(range(n+1) for n in p.bounds)))
    def exact(w): return tuple(t[0]+sum(a*b for a,b in zip(t[1],w)) for t in p.terms)
    for threshold in (F(-1,2),F(),F(1,4),F(1,2)):
        for rel,op in [('GE',lambda x,y:x>=y),('GT',lambda x,y:x>y),('LE',lambda x,y:x<=y),('LT',lambda x,y:x<y),('EQ',lambda x,y:x==y)]:
            cs=(c(0,rel,threshold),Claim(((0,F(1)),(1,F(-1))),'GE',F(1,3)))
            exp=any(op(v[0],threshold) and v[0]-v[1]>=F(1,3) for v in map(exact,cases))
            q=query(p,cs); assert (q['status']=='FEASIBLE')==exp and verify(p,q)


def test_sign_not_magnitude_and_same_completion():
    a,b=fixture(); p,_=build(a,b)
    r=(Rival('positive',(c(0,'GT'),)),Rival('strong',(c(0,'GE',F(3,4)),)),
       Rival('equality',(Claim(((0,F(1)),(1,F(-1))),'EQ'),)),
       Rival('conflict',(c(0,'GT'),c(1,'LT'))))
    q=classify(p,r); labels={r.name:s for r,s,_,_ in q['classification']}
    assert labels['positive']=='CONTINGENT' and labels['strong']=='IMPOSSIBLE'
    assert labels['conflict']=='IMPOSSIBLE'
    for _,s,y,ns in q['classification']:
        assert verify(p,y) and all(verify(p,n) for n in ns)


def test_exact_boundary_trillion_and_undefined():
    a,b=fixture(); p,_=build([(r,n*10**12) for r,n in a],[(r,n*10**12) for r,n in b]);
    q=query(p,(c(0,'EQ',F(1,8)),)); assert q['status']=='FEASIBLE' and verify(p,q)
    impossible=query(p,(c(0,'EQ',F(1,6)),)); assert impossible['status']=='INFEASIBLE' and verify(p,impossible)
    assert not verify(p,dict(q,values=(F(0),)))
    p,_=build([((0,0,0,None),2)],[((0,0,0,0),1),((0,0,1,1),1)])
    rs=(Rival('zero',(c(0,'EQ'),)),Rival('undefined',(c(0,'UNDEFINED'),)))
    assert [s for _,s,_,_ in classify(p,rs)['classification']]==['IMPOSSIBLE','NECESSARY']
    assert c(0,'UNDEFINED') in alternatives(c(0,'EQ'))


def test_band_and_caps():
    p,_=build(*fixture()); r=Rival('equivalent',(c(0,'GE',F(-1,2)),c(0,'LE',F(1,2))))
    q=classify(p,(r,)); assert q['classification'][0][1]=='NECESSARY'
    assert classify(p,(r,),query_cap=1)['status']=='HELD'
    q=query(p,(c(0,'GT',F(2)),)); assert q['status']=='INFEASIBLE' and verify(p,q)
    assert not verify(p,dict(q,certificate=()))
