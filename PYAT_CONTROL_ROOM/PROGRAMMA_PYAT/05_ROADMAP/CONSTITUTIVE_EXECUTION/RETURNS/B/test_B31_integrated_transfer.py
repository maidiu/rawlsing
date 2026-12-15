"""Actual finite MASTRA transfer+history integration with generated count adapter.
Retained projection adapter has no I03/cold-custody implementation; no fresh jobs.
"""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from types import SimpleNamespace as N
import pytest
from mastra.families import Basis, Bound, match
from mastra.field import Activity, Field, Record
from mastra.participation import PracticeAnalogy
from mastra_transfer_reader import transfer_and_project
from historical_transfer import investigate_history


class Study:
    names=('A','B','C')
    basis=Basis('generated receiving','wave','count','fixture',('members',4))
    refs={k:k for k in names}
    meanings={k:N(positive={1}) for k in names}
    def __init__(self,retain=True):
        self.calls=0; self.acquired=[]; self.retain=retain; self.learned=[]
        self.panels={(k,):None for k in self.names}
    def _roles(self,axes):
        assert axes and set(axes)<=set(self.names) and len(set(axes))==len(axes)
    def evidence(self):
        bounds=tuple(Bound(self.basis,'generated unary',match(**{k:1}),F(1,2),F(1,2)) for k in self.names)
        if ('A','B') in self.panels:
            bounds+=tuple(Bound(self.basis,'generated retained anti-aligned AB',match(A=a,B=b),F(int(a!=b),2),F(int(a!=b),2)) for a,b in product((0,1),repeat=2))
        return self.basis,dict.fromkeys(self.names,(0,1)),bounds
    def project(self,q):
        assert q==('A','B')
        return {'answer':'generated retained AB' if self.retain else None,'route':'NO_SINGLE_RETAINED_JOINT'}
    def learn(self,q):
        assert self.retain and q==('A','B') and q not in self.panels
        self.learned.append(q); self.panels[q]=None


def fixture(retain=True):
    s=Study(retain)
    panel=(*s.names,'Y')
    raw=[]
    for row in product((0,1),repeat=4):
        p,y=row[:3],row[-1]
        raw.append((row,int((p==(0,0,0) and y==1) or (p not in ((0,0,0),(1,1,1)) and y==0))))
    receipt=N(ref='origin generated count table',raw=tuple(raw))
    meanings={k:N(positive={1}) for k in panel}
    origin=N(panels={panel:N(receipt=receipt)},meanings=meanings,
             _roles=lambda a:None,_read=lambda a:{'answer':receipt},_partition=lambda a,d:None)
    f=Field('district','edition',1,{},tuple(Activity(k,0,(k,),'generated practice') for k in 'abcd'))
    r=Record(f.scope,0,tuple((k,True) for k in 'abc'),'generated independently dated practice')
    a=PracticeAnalogy(panel,receipt.ref,tuple(meanings[k] for k in panel),'Y',
          tuple((k,k,s.refs[k],s.meanings[k]) for k in s.names),s.basis,f.scope,
          tuple((k,k) for k in 'abcd'),'explicit hypothetical analogy')
    return origin,s,f,a,r


def arguments(record):
    return dict(admitted=(record,),min_excluded=1,offers=(('A','B'),),refinement_budget=4)


def test_actual_retained_insufficient_offer_defeats_nonminimal_rival_and_history():
    origin,s,f,a,r=fixture()
    kw=arguments(r)
    result=investigate_history(origin,s,f,a,r,**kw)
    before,after=result.root.rounds
    assert before.request==('A','B') and after.request is None
    assert before.discovery.refinement_status==after.discovery.refinement_status=='EXHAUSTED'
    assert before.discovery.refinements_visited==(('A','B'),('A','C'),('B','C'),('A','B','C'))
    j=next(i for i,x in enumerate(before.discovery.rivals) if x.predictors==('A','B','C'))
    assert before.discovery.rivals[j].conclusion=='REQUIRES_UNSEEN_PROFILE'
    assert before.tests[j][0].conclusion=='IMPOSSIBLE'
    assert before.tests[j][1].conclusion=='DEPENDS_ON_COHORT' and not before.tests[j][1].packages
    assert all(b.conclusion=='IMPOSSIBLE' for _,b in after.tests)
    assert len(result.histories)==2 and result.executed_reach==0
    assert result.next_operation.startswith('REOPEN_ANALOGY')
    assert s.calls==0 and s.learned==[('A','B')]
    assert all(e.grade=='INHERITED_ROOT_IMPOSSIBILITY' for h in result.histories for pair in h.endpoints for e in pair)


def test_actual_partial_frontier_does_not_reopen_premises_or_spend_job():
    origin,s,f,a,r=fixture()
    kw=arguments(r); kw['refinement_budget']=1
    out=investigate_history(origin,s,f,a,r,**kw)
    assert len(out.root.rounds)==1 and out.root.rounds[0].discovery.refinement_status=='PARTIAL'
    assert out.root.next_operation==out.next_operation=='CONTINUE_BOUNDED_PROFILE_REFINEMENT'
    assert not s.learned and s.calls==0


def test_actual_independent_record_and_retained_route_are_distinct():
    origin,s,f,a,r=fixture(retain=False)
    kw=arguments(r)
    root=transfer_and_project(origin,s,f,a,r,**kw)
    assert len(root.rounds)==1 and root.next_operation=='RETAIN_UNRESOLVED_LAWS__NO_AVAILABLE_MEASUREMENT_SELECTED'
    # Only a material record changes: 2 recorded and 2 explicitly absent.
    changed=replace(r,decisions=(('a',True),('b',True),('c',False),('d',False)))
    kw=arguments(changed)
    out=investigate_history(origin,s,f,a,changed,**kw)
    assert out.root.rounds[-1].discovery.refinement_status=='NOT_TRIGGERED'
    assert all(x['strict']=='ALL_COHORTS' for x in out.root.rivals)
    assert len(out.histories)==1 and out.executed_reach==3 and s.calls==0
