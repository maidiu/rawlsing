"""Nonauthor C26/C28/C29 actual finite Field/reach/challenge integration.
Generated finite Study adapter; no retained I03 or real actor assignment.
"""
from fractions import Fraction as F
from dataclasses import replace
from mastra.families import Basis, Bound, match, Held
from mastra.field import Record
from mastra.participation import Correspondence,Participation,reach,challenge_links
from C26_INTERPENETRATION import _fixture
from C28_JOINED_PARTICIPATION import materialize as join
from C29_HYPOTHESIS_IDENTITY import materialize,explain,Equivalence,hypothesis
import pytest

class Study:
    refs={'A':'generated A','B':'generated B'}
    meanings={'A':'generated reading A','B':'generated reading B'}
    basis=Basis('generated','period','count','fixture',('four members',4))
    calls=0
    def __init__(self,mode='margins'): self.mode=mode
    def _roles(self,axes): assert set(axes)<=self.refs.keys() and len(set(axes))==len(axes)
    def evidence(self):
        b=self.basis
        if self.mode=='margins':
            bs=tuple(Bound(b,'generated margin',match(**{k:1}),F(1,2),F(1,2)) for k in 'AB')
        elif self.mode=='disjoint':
            bs=tuple(Bound(b,'generated joint',match(A=a,B=c),F(1,2) if a!=c else F(0),F(1,2) if a!=c else F(0)) for a in (0,1) for c in (0,1))
        else:
            bs=(Bound(b,'generated no A',match(A=1),F(0),F(0)),)
        return b,dict.fromkeys('AB',(0,1)),bs


def models(s, same=False):
    a,b,c,admitted=_fixture(actual=True)
    def m(f,k,r,axis):
        return Correspondence(s.basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),
            (Participation(k,r,match(**{axis:1}),'same literal local theory'),),'model')
    x,y=m(a,'training','p','A'),m(b,'course','person','A' if same else 'B')
    return (a,b),c,(x,y),(*admitted,x,y)


def test_actual_join_uses_single_shared_bearer_and_empirical_law():
    s=Study(); (a,b),c,(x,y),admitted=models(s)
    assert reach(s,a,x,{'goal':(('training',),)},minimum=1).conclusion=='ALL_COHORTS'
    assert reach(s,b,y,{'goal':(('course',),)},minimum=1).conclusion=='ALL_COHORTS'
    h=join(s,(a,b),c,(x,y),admitted=admitted)
    q=reach(s,h.field,h.correspondence,{'one goal':(('study',),)},minimum=1,offers=(('A',),('B',),('A','B')))
    assert q.conclusion=='DEPENDS_ON_COHORT' and q.possible[2]=={'p':(1,1)}
    assert q.packages==((('A','B'),),) and q.excluded.get((1,1),0)==0
    assert reach(s,h.field,h.correspondence,{'one goal':(('study',),)},minimum=1,withdrawn=('director',)).conclusion=='IMPOSSIBLE'
    assert s.calls==0


def test_actual_cross_field_revision_discriminants_not_independent_laws():
    s=Study('disjoint'); fields,c,ms,admitted=models(s)
    h=materialize(s,fields,c,ms,admitted=admitted)
    r=Record(h.joined.field.scope,1,(('study',True),),'independent generated completed study')
    ch=challenge_links(s,h.joined.field,h.correspondence,r,admitted=(r,))
    assert len(ch.assumptions)==2 and len(ch.conflicts)==1 and set(ch.conflicts[0])==set(ch.assumptions)
    assert len(ch.revisions)==2 and all(len(drop)==1 for drop,_ in ch.revisions)
    assert set(ch.discriminants())=={(g,) for g in ch.assumptions}
    result=explain(ch,h)
    assert len(result['observational_packages'])==2
    for decoded,w in result['revisions']:
        dropped,origins=decoded[0]
        assert len(origins)==1 and len(w[2])==1
        assert w[2]['p']==((0,1) if dropped[1].axes==('A',) else (1,0))
    assert s.calls==0
    with pytest.raises(Held,match='unbound practice record'):
        challenge_links(s,h.joined.field,h.correspondence,r,admitted=())


def test_actual_hypothesis_identity_requires_admission_and_keeps_origins():
    s=Study('none'); fields,c,ms,admitted=models(s,same=True)
    h=materialize(s,fields,c,ms,admitted=admitted)
    r=Record(h.joined.field.scope,1,(('study',True),),'independent generated completed study')
    ch=challenge_links(s,h.joined.field,h.correspondence,r,admitted=(r,))
    assert len(ch.assumptions)==2 and {tuple(x) for x in ch.conflicts}=={(g,) for g in ch.assumptions}
    assert len(ch.revisions)==1 and set(ch.revisions[0][0])==set(ch.assumptions)
    e=Equivalence('shared conditional theory',tuple(hypothesis(l) for l in h.joined.plan.links),'explicit generated warrant')
    with pytest.raises(ValueError,match='unadmitted'):
        materialize(s,fields,c,ms,admitted=admitted,equivalences=(e,))
    h2=materialize(s,fields,c,ms,admitted=(*admitted,e),equivalences=(e,))
    assert h2.joined.field.scope==h.joined.field.scope
    ch2=challenge_links(s,h2.joined.field,h2.correspondence,r,admitted=(r,))
    assert len(ch2.assumptions)==len(ch2.conflicts)==len(ch2.revisions)==1
    assert len(ch2.revisions[0][0])==1
    assert len(explain(ch2,h2)['revisions'][0][0][0][1])==2
    with pytest.raises(ValueError,match='different field or hypothesis set'):
        explain(ch,h2)
