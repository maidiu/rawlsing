from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import Basis,Bound,Event,Held
from C33_BLOCK_LAW import Information
from test_C30_JOINED_READER import Study
from test_C31_HORIZON_PARTICIPATION import fixture,evaluate
from test_C33_HORIZON_BLOCKS import fixture as block_fixture,evaluate as block_read
from test_C36_PROFILE_CONDITIONS import scenario,run


class Complement(Study):
    basis=Basis('one target','period','raw','one hypothetical member',('one member',1))
    def evidence(self):
        e=Event(('A','B'),frozenset({(0,1),(1,0)}))
        return self.basis,dict.fromkeys('AB',(0,1)),(Bound(self.basis,'exclusive profile',e,F(1),F(1)),)


def test_information_distinguishes_policies_not_feasibility_truth():
    s,a,p,g=fixture(news=None,study=Complement(),regime_switch=False)
    offers=(('common',('A',)),('common',('B',)),('common',('A','B')))
    spec=Information(p,offers,0,('office',),'public hypothetical baseline projections')
    r=evaluate(s,a,p,(*g,spec),robust_budget=8,information=spec)
    assert r.conclusion=='ALL_COHORTS' and r.packages==()
    assert r.robust.conclusion=='NO_ONE_POLICY'
    assert {x.offers for x in r.information.minimal}=={(q,) for q in offers}
    for package in r.information.minimal:
        assert len(package.classes)==2 and package.sufficient
        strategies={tuple(k for k,_ in c.result.policy.strategy.branches[0]) for c in package.classes}
        assert {frozenset(x) for x in strategies}=={frozenset(('entry','a')),frozenset(('entry','b'))}
    assert len(r.information.maximal_failures)==1 and not r.information.maximal_failures[0].offers
    assert r.information.grade.startswith('HYPOTHETICAL')


def test_late_unknown_or_unadmitted_information_never_counts_as_known():
    s,a,p,g=fixture(news=None,study=Complement(),regime_switch=False)
    spec=Information(p,(('common',('A',)),),0,('office',),'hypothetical precoordination')
    for bad in (replace(spec,available_at=1),replace(spec,available_at=-1),replace(spec,audiences=()),replace(spec,offers=(('common',('other',)),))):
        with pytest.raises(Held,match='unadmitted or late'):
            evaluate(s,a,p,(*g,bad),robust_budget=8,information=bad)
    with pytest.raises(Held,match='unadmitted or late'):
        evaluate(s,a,p,g,robust_budget=8,information=spec)
    bad=replace(spec,class_budget=1)
    with pytest.raises(Held,match='incomplete policy-information'):
        evaluate(s,a,p,(*g,bad),robust_budget=8,information=bad)


def test_information_cannot_create_staffing_where_a_possible_law_excludes_it():
    f,a,p,g,q,m,cs=scenario(None)
    spec=Information(q,(('common',('left','right')),('common',('A','B','left','right'))),0,('office',),'hypothetical coverage measurement')
    r=run(f,a,q,(*g,q,*m,*cs,spec),m,robust_budget=8,information=spec)
    assert r.conclusion=='DEPENDS_ON_COHORT' and not r.information.minimal
    assert r.information.maximal_failures[0].offers==spec.offers
    assert r.information.maximal_failures[0].classes[-1].result.conclusion=='NO_ONE_POLICY'


def test_empty_package_sufficient_for_already_robust_heterogeneous_policy():
    s,f,p,ad=block_fixture(overlap=F(1,2))
    spec=Information(p,(('work',('A','B')),('care',('B',))),0,('office',),'qualified hypothetical information',class_budget=1)
    r=block_read(s,f,p,(*ad,spec),robust_budget=8,information=spec)
    assert r.empirical.robust.conclusion=='ONE_POLICY_ALL_COHORTS'
    assert tuple(v.offers for v in r.empirical.information.minimal)==((),)
