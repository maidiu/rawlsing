from itertools import product
from fractions import Fraction as F
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B68_JOINT_FALSIFICATION import joint
from B69_CONCLUSION_FEASIBILITY import prepare,query


def fixture(n):
    hs=tuple(Hypothesis((),(('A',v),),('PARTITION',(('A',),),()),F(4,5),F(1,2),1,10,8,3,3) for v in (0,1))
    f=Frozen('source','digest',(('A',(0,1)),),hs)
    return f,'target',[((None,),n)],('a',),{'A':('a',((0,0),(1,1)))}


def test_trillion_case_joint_contradiction_and_witness():
    p,_=prepare(*fixture(10**12),eligible_n=10**12)
    r=query(p,((0,'REPLICATE',None),(1,'REPLICATE',None)))
    assert r['status']=='INFEASIBLE' and r['nodes']<=3
    r=query(p,((0,'REPLICATE','FULL'),(1,'REVERSE','PROPER')))
    assert r['status']=='FEASIBLE' and sum(r['witness'][0])==10**12


def test_matches_b68_exhaustive_conclusion_vectors():
    for n in range(1,7):
        args=fixture(n); p,_=prepare(*args,eligible_n=n); full=joint(*args,eligible_n=n)
        actual={k for k,_ in full['conclusions']}
        for d,w in product(product(('REPLICATE','REVERSE','ZERO','UNDEFINED'),repeat=2),product(('FULL','PROPER','TIE','UNDEFINED'),repeat=2)):
            r=query(p,tuple((i,d[i],w[i]) for i in range(2)))
            assert r['status']==('FEASIBLE' if (d,w) in actual else 'INFEASIBLE')


def test_undefined_conditional_and_zero_frame():
    h=Hypothesis((('A',1),),(('B',1),),('PARTITION',(('B',),),()),F(3,4),F(1,2),1,4,3,3,3)
    f=Frozen('source','digest',(('A',(0,1)),('B',(0,1))),(h,)); m={a:(a.lower(),((0,0),(1,1))) for a in 'AB'}
    p,_=prepare(f,'target',[((None,None),2)],('a','b'),m,eligible_n=2)
    assert query(p,((0,'UNDEFINED','UNDEFINED'),))['status']=='FEASIBLE'
    assert query(p,((0,'UNDEFINED','FULL'),))['status']=='INFEASIBLE'
    p,_=prepare(f,'target',[],('a','b'),m,eligible_n=0)
    assert query(p,((0,'REPLICATE',None),))['status']=='INFEASIBLE'
    assert query(p,((0,'UNDEFINED',None),))['status']=='FEASIBLE'


def test_caps_are_not_exclusion():
    p,meta=prepare(*fixture(10),eligible_n=10,signature_cap=1)
    assert p is None and meta['hold']=='SIGNATURE_CAP'
    p,_=prepare(*fixture(10),eligible_n=10)
    assert query(p,((0,'REPLICATE',None),),work_cap=1)['status']=='HELD'
    assert query(p,((0,'REPLICATE',None),),variable_cap=1)['status']=='HELD'


def test_mixed_contexts_match_joint_enumeration():
    hs=(Hypothesis((('A',1),),(('B',1),),('PARTITION',(('B',),),()),F(1,4),F(2,3),-1,10,2,3,3),
        Hypothesis((('B',0),),(('A',0),),('PARTITION',(('A',),),()),F(3,4),F(1,3),1,10,7,3,3))
    f=Frozen('source','digest',(('A',(0,1)),('B',(0,1))),hs); m={a:(a.lower(),((0,0),(1,1))) for a in 'AB'}
    for rows in [[((None,None),3)],[((0,None),1),((None,1),2)],[((None,0),2),((1,1),1)]]:
        args=f,'target',rows,('a','b'),m
        p,_=prepare(*args,eligible_n=3); actual={k for k,_ in joint(*args,eligible_n=3)['conclusions']}
        for d,w in product(product(('REPLICATE','REVERSE','ZERO','UNDEFINED'),repeat=2),product(('FULL','PROPER','TIE','UNDEFINED'),repeat=2)):
            r=query(p,tuple((i,d[i],w[i]) for i in range(2)))
            assert r['status']==('FEASIBLE' if (d,w) in actual else 'INFEASIBLE')
