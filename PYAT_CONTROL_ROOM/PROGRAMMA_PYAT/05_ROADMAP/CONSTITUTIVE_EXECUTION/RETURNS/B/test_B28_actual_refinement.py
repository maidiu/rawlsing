"""Actual finite participation/challenge solver with generated source/Study adapters.
No retained I03 or actual source/actor assignment is implied.
"""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from types import SimpleNamespace as N
from mastra.families import Basis,Bound,Held,match
from mastra.field import Activity,Field,Record
from mastra.participation import PracticeAnalogy,discover_profiles
from mastra.participation_original import discover_profiles as original
import pytest


def fixture(width, receiving=(1,1,0), n=1, attendees=1):
    names=tuple('ABC'[:width]); panel=names+('Y',)
    raw=[]
    for row in product((0,1),repeat=width+1):
        pair,y=row[:2],row[-1]
        count=int((pair==(0,0) and y==1) or (pair in ((0,1),(1,0)) and y==0))
        raw.append((row,count))
    receipt=N(ref='source-cell-fixture',raw=tuple(raw))
    meanings={k:N(positive={1}) for k in panel}
    source=N(panels={panel:N(receipt=receipt)},meanings=meanings,
             _roles=lambda axes:None,_read=lambda axes:{'answer':receipt},
             _partition=lambda name,states:None)
    basis=Basis('receiving generated','wave','raw','fixture',('members',n))
    domains=dict.fromkeys(names,(0,1))
    bounds=tuple(Bound(basis,'generated receiving margin',match(**{k:v}),F(1),F(1))
                 for k,v in zip(names,receiving))
    study=N(evidence=lambda:(basis,domains,bounds),_roles=lambda axes:None,
            refs=dict(zip(names,names)),meanings=meanings)
    participants=tuple(('meet'+str(i),'r'+str(i)) for i in range(attendees))
    f=Field('district','edition',2,{},tuple(Activity(k,1,(r,),'generated rule') for k,r in participants))
    record=Record(f.scope,1,tuple((k,True) for k,_ in participants),'independent generated attendance')
    a=PracticeAnalogy(panel,receipt.ref,tuple(meanings[k] for k in panel),'Y',
                      tuple((k,k,k,meanings[k]) for k in names),basis,f.scope,participants,'explicit analogical premise')
    return source,study,f,a,record


def test_actual_nonminimal_unseen_and_causal_record():
    args=fixture(2); record=args[-1]
    old=original(*args,admitted=(record,),min_excluded=1)
    base=discover_profiles(*args,admitted=(record,),min_excluded=1)
    assert {r.predictors:r.conclusion for r in old.rivals}=={('A',):'CONTRADICTED',('B',):'CONTRADICTED'}
    assert {r.predictors:r.conclusion for r in base.rivals}=={r.predictors:r.conclusion for r in old.rivals}
    x=discover_profiles(*args,admitted=(record,),min_excluded=1,refinement_budget=1)
    assert x.refinement_status=='EXHAUSTED' and x.refinements_visited==(('A','B'),)
    joint=x.rivals[-1]
    assert joint.counts==(1,0,2) and joint.unseen.cells==frozenset({(1,1)})
    assert joint.conclusion=='REQUIRES_UNSEEN_PROFILE'
    assert joint.narrow_test.conflicts and not joint.broad_test.conflicts
    _, witness=joint.broad_test.revisions[0]
    assert witness[0]=={(1,1):1} and witness[2]=={'r0':(1,1)}
    # Change only the independent dated practice record: no performed role to staff.
    omitted=replace(record,decisions=(('meet0',False),))
    inactive=discover_profiles(*args[:-1],omitted,admitted=(omitted,),min_excluded=1,refinement_budget=1)
    assert inactive.refinement_status=='NOT_TRIGGERED'
    assert all(r.conclusion=='COMPATIBLE' for r in inactive.rivals)


def test_actual_bounded_frontier_and_count_conservation():
    args=fixture(3); r=args[-1]
    x=discover_profiles(*args,admitted=(r,),min_excluded=1,refinement_budget=1)
    assert x.refinement_status=='PARTIAL' and x.refinement_next==('A','C')
    y=discover_profiles(*args,admitted=(r,),min_excluded=1,refinement_budget=4)
    assert y.refinement_status=='EXHAUSTED'
    assert y.refinements_visited==(('A','B'),('A','C'),('B','C'),('A','B','C'))
    assert len(set(x.predictors for x in y.rivals))==len(y.rivals)
    assert all(x.counts[0]==2 and sum(x.counts[1:])==4 for x in y.rivals)
    assert all(x.conclusion in {'CONTRADICTED','REQUIRES_UNSEEN_PROFILE'} for x in y.rivals)


def test_actual_finite_capacity_and_authority_refuse():
    args=fixture(2,n=1,attendees=2); r=args[-1]
    with pytest.raises(Held,match='distinct recorded participants'):
        discover_profiles(*args,admitted=(r,),min_excluded=1,refinement_budget=1)
    args=fixture(2,n=2,attendees=2); r=args[-1]
    x=discover_profiles(*args,admitted=(r,),min_excluded=1,refinement_budget=1)
    assert x.rivals[-1].conclusion=='REQUIRES_UNSEEN_PROFILE'
    _, witness=x.rivals[-1].broad_test.revisions[0]
    assert witness[0]=={(1,1):2} and set(witness[2])=={'r0','r1'}
    with pytest.raises(Held,match='unbound practice record'):
        discover_profiles(*args,admitted=(),min_excluded=1,refinement_budget=1)
