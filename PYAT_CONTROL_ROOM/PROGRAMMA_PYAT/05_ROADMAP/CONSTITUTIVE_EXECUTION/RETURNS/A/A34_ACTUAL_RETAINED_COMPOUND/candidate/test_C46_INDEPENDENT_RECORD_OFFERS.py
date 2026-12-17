"""Actual bounded comparison and owner allocation with independent query offers."""
from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import MaterialOffer, ParticipantOffer, Identity, compare_rivals
from test_C41_PRACTICE_CHANGE import fixture, joint
from test_C42_RIVAL_CHANGE import candidate, menu


def test_independent_local_profile_offer_can_discriminate_complete_population():
    counts=joint({(0,1,0):1,(0,1,1):1,(0,0,0):2})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    old=candidate(a,'x',match(R=0))
    after=(candidate(b,'x',match(R=0)),candidate(b,'y',match(R=1)))
    ids=(Identity('x','x','SAME','same hypothesis'),Identity('x','y','DISTINCT','different hypothesis'))
    m,ad=menu(p,((old,),after),ids)
    pop=((0,('P','A','R')),(1,('P','A','R')))
    assert compare_rivals(s,f,m,admitted=ad,offers=pop).identification=='NO_SUFFICIENT_OFFER'
    probe=ParticipantOffer(1,'p',('R',),'independent prospective local record access, test only')
    r=compare_rivals(s,f,m,admitted=(*ad,probe),offers=(*pop,probe))
    assert r.identification=='SUFFICIENT_OFFERS' and r.packages==((probe,),)
    assert {x.identity for x in r.alternatives}=={'SAME','DISTINCT'}
    assert r.disposition=='SAME_RULE_COMPATIBLE' # no observed answer acquired
    with pytest.raises(Held,match='unadmitted independent record offer'):
        compare_rivals(s,f,m,admitted=ad,offers=(probe,))
    wrong=replace(probe,bearer='not a bound participant')
    with pytest.raises(Held,match='unbound local participant offer'):
        compare_rivals(s,f,m,admitted=(*ad,wrong),offers=(wrong,))


def test_material_record_offer_distinguishes_required_alternative_histories():
    counts=joint({(0,1,0):1,(0,1,1):1,(0,0,0):2})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    # Work at tick 2 requires a material input supplied by one of two
    # mutually exclusive earlier practices of the same modeled bearer.
    g=Field('site','after-probe',2,{'input':0},(
        Activity('old-route',1,('p',),'old material route',yields={'input':1},excludes=('new-route',)),
        Activity('new-route',1,('p',),'new material route',yields={'input':1}),
        Activity('work',2,('p',),'recorded outcome',requires={'input':1})))
    rec=Record(g.scope,2,(('work',True),),'independent record')
    model=replace(b.model,scope=g.scope,axes=tuple((k,s[1].refs[k],s[1].meanings[k]) for k in ('A','R')),
        links=(Participation('work','p',match(A=1),'independent work correspondence'),
               Participation('old-route','p',match(R=0),'independent old-route correspondence'),
               Participation('new-route','p',match(R=1),'independent new-route correspondence')))
    b=replace(b,record=rec,model=model); p=replace(p,arms=(a,b)); f=(f[0],g)
    old=candidate(a,'x',match(R=0)); after=(candidate(b,'x',match(R=0)),candidate(b,'y',match(R=1)))
    ids=(Identity('x','x','SAME','same hypothesis'),Identity('x','y','DISTINCT','different hypothesis'))
    m,ad=menu(p,((old,),after),ids)
    probe=MaterialOffer(1,('old-route',),'independent prospective access to dated activity record')
    r=compare_rivals(s,f,m,admitted=(*ad,probe),offers=(probe,))
    assert r.packages==((probe,),) and {x.identity for x in r.alternatives}=={'SAME','DISTINCT'}
    assert r.identification=='SUFFICIENT_OFFERS'
    bad=replace(probe,activities=('not recorded activity',))
    with pytest.raises(Held,match='unbound dated material offer'):
        compare_rivals(s,f,m,admitted=(*ad,bad),offers=(bad,))
