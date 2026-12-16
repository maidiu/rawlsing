from dataclasses import replace
import pytest
from mastra.families import match, Held, Inconsistent
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import Candidate, Identity, Menu, compare_rivals
from test_C41_PRACTICE_CHANGE import fixture, joint


def candidate(a,name,profile):
    s=a.snapshot
    axis=next(v for v in s.axes if v.name=='R')
    m=replace(a.model,axes=(('R',axis.ref,axis.reading),),
              links=(Participation('work','p',profile,'independent report-profile hypothesis'),))
    return Candidate(name,m,('explicit local rival',a.record.scope,profile))


def menu(p, alternatives, identities):
    m=Menu(p,alternatives,identities,'bounded rival comparison')
    ad=(p,m,*(a.record for a in p.arms),*(a.model for a in p.arms),
        *identities,*(c for row in alternatives for c in row),
        *(c.model for row in alternatives for c in row))
    return m,ad


def test_same_rule_fails_but_distinct_rule_survives_independent_baseline():
    s,f,p,_=fixture(joint({(0,1,0):2,(0,0,0):2}),joint({(0,1,1):2,(0,0,0):2}))
    a,b=p.arms
    old=candidate(a,'old',match(R=0)); same=candidate(b,'old',match(R=0))
    new=candidate(b,'new',match(R=1))
    identities=(Identity('old','old','SAME','independently warranted rule continuity'),
                Identity('old','new','DISTINCT','independently warranted rule change'))
    m,ad=menu(p,((old,),(same,new)),identities)
    r=compare_rivals(s,f,m,admitted=ad)
    assert r.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert {x.pair for x in r.alternatives}=={('old','new')}
    assert all(x.identity=='DISTINCT' for x in r.alternatives)
    assert r.baseline.arms[0][2]['p'][0]==1
    assert r.baseline.arms[1][2]['q'][0]==0
    # Same textual names do not establish shared identity.
    m,ad=menu(p,((old,),(same,new)),())
    assert compare_rivals(s,f,m,admitted=ad).disposition=='CROSS_DATE_IDENTITY_UNRESOLVED'
    m,ad=menu(p,((old,),(same,)),identities[:1])
    r=compare_rivals(s,f,m,admitted=ad)
    assert r.disposition=='NO_SURVIVING_HYPOTHESIS' and r.baseline


def test_independent_base_practice_constraints_cannot_be_disabled_to_save_rival():
    s,f,p,_=fixture(joint({(0,0,0):4}),joint({(0,1,1):2,(0,0,0):2}))
    a,b=p.arms
    old=candidate(a,'x',match(R=0)); new=candidate(b,'y',match(R=1))
    m,ad=menu(p,((old,),(new,)),())
    with pytest.raises(Inconsistent,match='before rival profiles'):
        compare_rivals(s,f,m,admitted=ad)


def test_even_full_population_projection_can_leave_theories_unidentified():
    counts=joint({(0,1,0):1,(0,1,1):1,(0,0,0):2})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    old=candidate(a,'x',match(R=0))
    after=(candidate(b,'x',match(R=0)),candidate(b,'y',match(R=1)))
    identities=(Identity('x','x','SAME','same hypothesis'),Identity('x','y','DISTINCT','different hypothesis'))
    m,ad=menu(p,((old,),after),identities)
    r=compare_rivals(s,f,m,admitted=ad,offers=((0,('P','A','R')),(1,('P','A','R'))))
    assert {x.identity for x in r.alternatives}=={'SAME','DISTINCT'}
    assert r.disposition=='SAME_RULE_COMPATIBLE'
    assert r.identification=='NO_SUFFICIENT_OFFER' and not r.packages
    assert any(not changed for changed,_ in r.counterexamples)
    with pytest.raises(Held,match='unadmitted or conflicting'):
        compare_rivals(s,f,m,admitted=tuple(x for x in ad if x!=identities[0]))
    bad=replace(after[0],model=replace(after[0].model,links=(Participation('other','q',match(R=0),'different bearer'),)))
    m,ad=menu(p,((old,),(bad,after[1])),identities)
    with pytest.raises(Held,match='participant incidence'):
        compare_rivals(s,f,m,admitted=ad)
