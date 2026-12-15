from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import match,Held
from C35_TARGET_FAMILY import TargetFamily
from C36_PROFILE_CONDITIONS import Condition,restrict
from C31_HORIZON_PARTICIPATION import describe,secure
from test_C31_HORIZON_PARTICIPATION import fixture as horizon_fixture
from test_C35_TARGET_FAMILY import fixture as coverage_fixture


def scenario(overlap,*,news=1,membership=True):
    s,p=coverage_fixture(overlap)
    family=TargetFamily(s,p,admitted=(p,))
    _,arms,policy,ad=horizon_fixture(news=news,study=family)
    restrictions=[]; extra=[]
    for j in arms:
        cs=tuple(Condition(j.field.scope,act,'p',source.name,source.snapshot,match(x=1),membership,
                           'explicit hypothetical source profile')
                 for act,source in zip(('a','b'),p.sources))
        extra.extend(cs)
        restrictions.append(restrict(family,j,cs,admitted=(*ad,p,*cs)))
    prospective=replace(policy,arms=tuple(describe(j,m) for j,m in zip(arms,restrictions)))
    return family,arms,policy,(*ad,p),prospective,tuple(restrictions),tuple(extra)


def run(f,arms,p,ad,models=None,**kw):
    return secure(f,arms,p,{'service':(('a',),('b',))},minimum=1,admitted=ad,
                  offers=(('A','B'),('left','right'),('A','B','left','right')),
                  prospective=models,**kw)


def test_source_membership_not_attribute_co_possession_and_historical_policy():
    for overlap,want,profile_want in [(F(0),'DEPENDS_ON_COHORT','IMPOSSIBLE'),
                                      (F(1,4),'ALL_COHORTS','ALL_COHORTS'),
                                      (None,'DEPENDS_ON_COHORT','DEPENDS_ON_COHORT')]:
        f,a,p,g,q,m,cs=scenario(overlap)
        original=run(f,a,p,g)
        conditioned=run(f,a,q,(*g,q,*m,*cs),m)
        assert original.conclusion==want and conditioned.conclusion==profile_want
        assert original.history==conditioned.history and original.material==conditioned.material
        assert all(j.correspondence.links==n.links[:len(j.correspondence.links)] for j,n in zip(a,m))
        if overlap is None:
            assert conditioned.packages==((('left','right'),),(('A','B','left','right'),))
    f,a,p,g,q,m,cs=scenario(F(1,4),news=3)
    r=run(f,a,q,(*g,q,*m,*cs),m)
    assert r.material.guaranteed_same==0 and r.conclusion=='IMPOSSIBLE'


def test_profile_cannot_rewrite_scientific_hypothesis_or_self_admit():
    f,a,p,g,q,m,cs=scenario(None)
    with pytest.raises(Held,match='unbound matched'):
        run(f,a,q,(*g,q,*cs),m)
    bad=replace(m[0],links=m[0].links[1:])
    models=(bad,m[1]); wrong=replace(q,arms=tuple(describe(j,n) for j,n in zip(a,models)))
    with pytest.raises(Held,match='changed historical'):
        run(f,a,wrong,(*g,wrong,*models,*cs),models)
    with pytest.raises(Held,match='unadmitted or nonprospective'):
        restrict(f,a[0],(cs[0],),admitted=g)
