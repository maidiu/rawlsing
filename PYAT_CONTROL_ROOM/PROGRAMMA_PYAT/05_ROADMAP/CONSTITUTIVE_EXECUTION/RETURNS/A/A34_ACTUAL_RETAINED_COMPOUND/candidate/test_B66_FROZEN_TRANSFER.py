from itertools import product
from B66_FROZEN_TRANSFER import freeze,evaluate
import pytest


def make():
    rs=[((a,b,a^b,k),10) for a,b,k in product(range(2),range(2),range(4))]
    return freeze('train',rs,('A','B','C','K'),('A','B','C'),(),('K',),{**{a:range(2) for a in 'ABC'},'K':range(4)},
                  event_order=3,event_budget=20,nominations=8,order=0,scope_budget=0,partition_budget=3,forest_budget=3)


def mapping(): return {a:(a.lower(),(('zero',0),('one',1))) for a in 'ABC'}


def target(flip=0):
    label=('zero','one')
    return [((label[a],label[b],label[a^b^flip]),100) for a,b in product(range(2),repeat=2)]


def test_frozen_external_adverse_and_no_reselection():
    f,r=make(); assert len(f.hypotheses)==8 and not r['held']
    good=evaluate(f,'other',target(),('a','b','c'),mapping())
    bad=evaluate(f,'adverse',target(1),('a','b','c'),mapping())
    assert all(v[-1]=='REPLICATED_DIRECTION' for v in good['results'])
    assert all(v[-1]=='REVERSED_DIRECTION' for v in bad['results'])
    assert tuple(v[0] for v in good['results'])==tuple(v[0] for v in bad['results'])==f.hypotheses
    assert all(v[1][-1]<v[1][-2] for v in good['results'])


def test_requires_explicit_mapping_and_distinct_label():
    f,_=make()
    with pytest.raises(ValueError,match='distinct'): evaluate(f,'train',target(),('a','b','c'),mapping())
    m=mapping(); del m['C']
    with pytest.raises(ValueError,match='mapping'): evaluate(f,'other',target(),('a','b','c'),m)
    m=mapping(); m['C']=('c',(('zero',0),('one',0)))
    with pytest.raises(ValueError,match='bijective'): evaluate(f,'other',target(),('a','b','c'),m)


def test_unknown_state_refused_and_empty_not_replication():
    f,_=make()
    with pytest.raises(ValueError,match='unmapped'): evaluate(f,'other',[(('zero','zero','unknown'),1)],('a','b','c'),mapping())
    out=evaluate(f,'empty',[],('a','b','c'),mapping())
    assert out['cases']==0 and all(v[-1]=='NO_TARGET_SUPPORT' for v in out['results'])


def test_digest_is_stable_and_content_sensitive():
    from B66_FROZEN_TRANSFER import _digest
    a=('A',); d=(('A',(0,1)),)
    assert _digest(a,d,[((0,),2),((1,),1)])==_digest(a,d,[((1,),1),((0,),1),((0,),1)])
    assert _digest(a,d,[((0,),2)])!=_digest(a,d,[((0,),3)])


def test_bool_does_not_alias_integer_mapping():
    f,_=make(); m={a:(a.lower(),((0,0),(1,1))) for a in 'ABC'}
    with pytest.raises(ValueError,match='integer/string'):
        evaluate(f,'other',[((True,0,1),2)],('a','b','c'),m)
