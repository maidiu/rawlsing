"""Finite actual Field/reach + B24 historical inquiry, synthetic Study only."""
from dataclasses import replace
from types import SimpleNamespace as N
import pytest
from mastra.families import Basis,Held,match
from mastra.field import Activity,Field,Record
from mastra.participation import Participation,Correspondence,reach
from historical_transfer import condition_history
from historical_transfer_old import condition_history as original

class Study:
    calls=0
    refs={'X':'generated X','Y':'generated Y'}
    meanings={'X':'generated capacity X','Y':'generated capacity Y'}
    basis=Basis('generated','wave','counts','fixture',('one member',1))
    def evidence(self): return self.basis,{'X':(0,1),'Y':(0,1)},()
    def _roles(self,axes): assert set(axes)<=self.refs.keys() and len(set(axes))==len(axes)


def fixture(extra=()):
    s=Study()
    f=Field('district','edition',1,{'stock':0},(
        Activity('recorded',0,('other',),'generated dated event'),
        Activity('c',0,('r',),'X route',yields={'stock':1},excludes=('d',)),
        Activity('d',0,('r',),'Y route',yields={'stock':1}),
        Activity('later',1,('other',),'obligation',requires={'stock':1})),committed=('later',))
    r=Record(f.scope,0,(('recorded',True),*extra),'independent generated dated record')
    m=Correspondence(s.basis,f.scope,tuple((a,s.refs[a],s.meanings[a]) for a in ('X','Y')),
        (Participation('c','r',match(X=1),'explicit modeled X link'),
         Participation('d','r',match(Y=1),'explicit modeled Y link')),'explicit generated premise')
    parent=reach(s,f,m,{},minimum=0,offers=(('X',),('Y',)),record=r,admitted=(r,))
    assert parent.conclusion=='DEPENDS_ON_COHORT'
    rival=N(predictors=('X','Y'),narrow=m,broad=m,unseen=N(cells=frozenset()))
    root=N(rounds=(N(discovery=N(record=r,rivals=(rival,)),tests=((parent,parent),)),))
    return s,f,r,root


def test_actual_equal_history_grades_different_empirical_packages():
    s,f,r,root=fixture(); kw=dict(admitted=(r,),root_snapshot=(s.evidence(),s.calls))
    old=original(s,f,r,root,**kw)
    assert len(old.histories)==2 and not old.discriminants
    assert old.next_operation=='NO_HISTORY_DISCRIMINANT_AT_THIS_SCOPE'
    assert all(not h.endpoints[0][0].witness.packages for h in old.histories)
    x=condition_history(s,f,r,root,**kw,empirical_offers=(('X',),('Y',)))
    assert x.next_operation=='OFFER_HISTORY_CONDITIONED_EMPIRICAL_MEASUREMENT'
    assert x.executed_reach==2 and not x.discriminants and len(x.conditional_inquiries)==2
    by_scope={scope:(p,kind,w) for scope,p,kind,w in x.conditional_inquiries}
    for h in x.histories:
        p,kind,w=by_scope[h.scope]
        assert p==('X','Y') and kind=='strict' and w is h.endpoints[0][0].witness
        assert w.conclusion=='DEPENDS_ON_COHORT' and w.counterexamples
        want='X' if 'c' in h.prefix.occurred else 'Y'
        assert w.packages==(((want,),),)
    assert s.calls==0
    held=condition_history(s,f,r,root,**kw,empirical_offers=(('X',),))
    assert sorted(len(w.packages) for _,_,_,w in held.conditional_inquiries)==[0,1]


def test_actual_dated_record_selects_a_history_not_an_empirical_law():
    s,f,r,root=fixture((('c',True),)); kw=dict(admitted=(r,),root_snapshot=(s.evidence(),s.calls))
    x=condition_history(s,f,r,root,**kw,empirical_offers=(('X',),('Y',)))
    assert len(x.histories)==1 and x.histories[0].prefix.occurred==frozenset({'recorded','c'})
    assert x.conditional_inquiries[0][3].packages==((('X',),),)
    assert x.conditional_inquiries[0][3].conclusion=='DEPENDS_ON_COHORT'
    held=condition_history(s,f,r,root,**kw,empirical_offers=(('Y',),))
    assert held.next_operation=='RETAIN_UNRESOLVED_HISTORY_CONDITIONED_LAWS'
    assert not held.conditional_inquiries[0][3].packages
    with pytest.raises(Held,match='stale root evidence'):
        condition_history(s,f,r,root,admitted=(r,),root_snapshot=(s.evidence(),s.calls+1))


def test_actual_incomplete_history_or_schedule_budget_refuses():
    s,f,r,root=fixture(); kw=dict(admitted=(r,),root_snapshot=(s.evidence(),s.calls))
    with pytest.raises(Held,match='incomplete history expansion'):
        condition_history(s,f,r,root,**kw,world_budget=1,empirical_offers=(('X',),('Y',)))
    with pytest.raises(Held,match='historical transfer test budget'):
        condition_history(s,f,r,root,**kw,max_tests=1,empirical_offers=(('X',),('Y',)))
