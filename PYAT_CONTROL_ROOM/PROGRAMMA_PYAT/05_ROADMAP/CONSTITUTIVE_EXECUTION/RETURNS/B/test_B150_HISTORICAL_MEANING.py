from dataclasses import dataclass,replace
import pytest
from B149_HISTORICAL_SCIENCE import ScienceHold,project
from B150_HISTORICAL_MEANING import Meaning,Correspondence,QualifiedInquiry,qualify,context,assess_qualified
from test_B149_HISTORICAL_SCIENCE import fixture,packet

@dataclass(frozen=True)
class Feature:
    component: str='institution'
    kind: str='gross-use'
    selector: tuple=('practice','resource')
    warrant: str='independent exact feature'

@dataclass(frozen=True)
class Target:
    key: str
    cut: int
    feature: Feature=Feature()

@dataclass(frozen=True)
class Inquiry:
    targets: tuple


def root(same=True,link=True):
    a,b=Target('earlier',0),Target('later',2);i=Inquiry((a,b))
    x=Meaning(a,'hours','Opening gross use','independent unit identity')
    y=Meaning(b,'hours' if same else 'authorization','Later quantity','independent unit identity')
    c=Correspondence(a,b,'explicit comparable dated account scale')
    q=QualifiedInquiry(i,(x,y),(c,) if link else (), 'qualified inquiry')
    return q,(a,b,i,x,y,*q.correspondences,q)


def test_actual_qualifier_preserves_compiled_rival_semantics():
    q,ad=root();p=packet();assert qualify(p,q,admitted=ad)==p
    g,t,o,r=fixture();s=project((g,),t,o,r)
    assert assess_qualified(s,p,q,admitted=ad)['truth_vectors']==((False,True),(True,False))
    assert context(q,admitted=ad)['targets']['earlier']['quantity']=='hours'


def test_same_name_units_do_not_infer_comparability():
    q,ad=root(link=False)
    with pytest.raises(ScienceHold,match='cross-target'):qualify(packet(),q,admitted=ad)
    q,ad=root(same=False,link=False)
    with pytest.raises(ScienceHold,match='incommensurate'):qualify(packet(),q,admitted=ad)
    q,ad=root(same=False,link=True)
    with pytest.raises(ScienceHold,match='incompatible'):qualify(packet(),q,admitted=ad)


def test_independent_heterogeneous_boolean_conjunction_is_lawful():
    q,ad=root(same=False,link=False);p=packet()
    p['concepts'][0]['expr']=['and',['gt',['target','earlier'],['quantity','hours',0]],['eq',['target','later'],['quantity','authorization',1]]]
    plain=qualify(p,q,admitted=ad)
    assert plain['concepts'][0]['expr'][1][-1]==['int',0]
    g,t,o,r=fixture();s=project((g,),t,o,r)
    assert assess_qualified(s,p,q,admitted=ad)['truth_vectors']==((False,True),(True,False))


def test_literal_has_explicit_scale_and_no_bool_as_int():
    q,ad=root();p=packet()
    for literal in (['int',0],['quantity','other',0],['quantity','hours',True]):
        p['concepts'][0]['expr']=['gt',['target','later'],literal]
        with pytest.raises(ScienceHold):qualify(p,q,admitted=ad)
    p['concepts'][0]['expr']=['gt',['target','later'],['quantity','hours',0]]
    assert qualify(p,q,admitted=ad)['concepts'][0]['expr'][-1]==['int',0]


def test_revocation_and_changed_feature_do_not_pass():
    q,ad=root()
    for v in (*q.meanings,*q.correspondences,q,q.inquiry):
        with pytest.raises(ScienceHold):qualify(packet(),q,admitted=tuple(x for x in ad if x!=v))
    m=replace(q.meanings[0],target=replace(q.meanings[0].target,cut=1))
    changed=replace(q,meanings=(m,q.meanings[1]))
    with pytest.raises(ScienceHold):qualify(packet(),changed,admitted=(*ad,m,changed))


def test_nested_arithmetic_needs_all_cross_operands():
    q,ad=root();a,b=q.inquiry.targets;c=Target('third',2)
    i=Inquiry((a,b,c));m=Meaning(c,'hours','Third comparable quantity','qualified')
    link=Correspondence(b,c,'pair only');new=QualifiedInquiry(i,(*q.meanings,m),(*q.correspondences,link),'qualified')
    p=packet();p['concepts'][0]['expr']=['gt',['add',['target','earlier'],['target','later']],['target','third']]
    with pytest.raises(ScienceHold,match='cross-target'):qualify(p,new,admitted=(*ad,c,i,m,link,new))
    last=Correspondence(a,c,'third independent pair');complete=replace(new,correspondences=(*new.correspondences,last))
    assert qualify(p,complete,admitted=(*ad,c,i,m,link,last,complete))==p
