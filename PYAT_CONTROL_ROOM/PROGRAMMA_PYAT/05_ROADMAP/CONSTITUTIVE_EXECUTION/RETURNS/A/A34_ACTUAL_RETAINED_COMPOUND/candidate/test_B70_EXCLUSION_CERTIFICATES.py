from itertools import product
from B69_CONCLUSION_FEASIBILITY import prepare,query
from test_B69_CONCLUSION_FEASIBILITY import fixture
from B70_EXCLUSION_CERTIFICATES import prove,verify


def test_trillion_exact_certificate_and_mutations():
    p,_=prepare(*fixture(10**12),eligible_n=10**12)
    c=((0,'REPLICATE',None),(1,'REPLICATE',None)); r=prove(p,c)
    assert r['status']=='INFEASIBLE'
    t=r['certificate']; assert verify(p,c,t)
    assert not verify(p,c,t[:-1]) and not verify(p,c,t+(('CLOSE',0),))
    assert not verify(p,((0,'REPLICATE',None),),t)
    assert not verify(p,c,(('CLOSE',0),))


def test_all_small_conclusions():
    for n in range(1,5):
        p,_=prepare(*fixture(n),eligible_n=n)
        for a,b in product(('REPLICATE','REVERSE','ZERO','UNDEFINED'),repeat=2):
            c=((0,a,None),(1,b,None)); r=prove(p,c)
            assert r['status']==query(p,c)['status']
            if r['status']=='INFEASIBLE': assert verify(p,c,r['certificate'])
            else: assert sum(r['witness'])==n


def test_caps_and_invalid_certificate():
    p,_=prepare(*fixture(10**12),eligible_n=10**12)
    c=((0,'REPLICATE',None),(1,'REPLICATE',None))
    r=prove(p,c); assert prove(p,c,step_cap=1)['status']=='HELD'
    assert not verify(p,c,r['certificate'],step_cap=1)
    assert not verify(p,c,(('LOW',0,0,10**12),))
    assert not verify(p,c,(('SPLIT',0,10**12),))
