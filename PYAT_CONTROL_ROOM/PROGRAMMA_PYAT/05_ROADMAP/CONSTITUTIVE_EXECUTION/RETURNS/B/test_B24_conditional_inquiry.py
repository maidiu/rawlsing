"""Exact A25 contract with controlled finite reach doubles; no native solver."""
from types import SimpleNamespace as N, ModuleType
import sys
import pytest
from test_historical_transfer import setup
from historical_transfer import investigate_history


def test_same_coarse_status_distinct_empirical_questions(setup,monkeypatch):
    s,f,record,root,part,calls,read=setup
    # Complementary finite support: histories 0/1 partition the laws and
    # history 2 has a different separator. No history-only grade separates.
    laws=((0,0),(0,1),(1,0),(1,1))
    possible=(lambda x:x[0]==0,lambda x:x[0]==1,lambda x:x[1]==1)
    assert all(any(p(x) for p in possible) for x in laws)
    assert all(any(p(x) for x in laws) and any(not p(x) for x in laws) for p in possible)
    def reach(study,w,model,demands,*,minimum,record,admitted,budget,offers=()):
        i=int(w.scope[-1]); calls.append((w.scope,offers))
        q=('X',) if i<2 else ('Y',)
        assert record.scope==w.scope==model.scope and record in admitted
        return N(conclusion='DEPENDS_ON_COHORT',packages=((q,),) if q in offers else (),
                 counterexamples=tuple((x,possible[i](x)) for x in laws))
    monkeypatch.setattr(part,'reach',reach)
    r=read(empirical_offers=(('X',),('Y',),('X',)))
    assert not r.discriminants and r.executed_reach==3
    assert r.next_operation=='OFFER_HISTORY_CONDITIONED_EMPIRICAL_MEASUREMENT'
    assert [x[3].packages for x in r.conditional_inquiries]==[((('X',),),),((('X',),),),((('Y',),),)]
    assert all(h.endpoints[0][0].witness is q[3] and h.scope==q[0]
               for h,q in zip(r.histories,r.conditional_inquiries))
    assert all(x[1]==(('X',),('Y',)) for x in calls)
    assert s.calls==0
    held=read(empirical_offers=(('Z',),))
    assert held.next_operation=='RETAIN_UNRESOLVED_HISTORY_CONDITIONED_LAWS'
    assert all(not x[3].packages for x in held.conditional_inquiries)


def test_partial_refinement_precedes_premise_reopening(setup):
    s,f,record,root,part,calls,read=setup
    root.rounds[0].tests=((N(conclusion='IMPOSSIBLE'),)*2,)*2
    root.rounds[0].discovery.refinement_status='PARTIAL'
    r=read()
    assert r.next_operation=='CONTINUE_BOUNDED_PROFILE_REFINEMENT'
    assert not r.conditional_inquiries and not calls
    root.rounds[0].discovery.refinement_status='EXHAUSTED'
    assert read().next_operation.startswith('REOPEN_ANALOGY')


def test_investigate_forwards_refinement_and_offers_once(setup,monkeypatch):
    s,f,record,root,part,calls,read=setup
    mod=ModuleType('mastra_transfer_reader')
    seen=[]
    def transfer(*a,**kw):
        seen.append(kw)
        return root
    mod.transfer_and_project=transfer
    monkeypatch.setitem(sys.modules,'mastra_transfer_reader',mod)
    original=part.reach
    def reach(*args,offers=(),**kwargs):
        assert offers==( ('X',), )
        return original(*args,**kwargs)
    monkeypatch.setattr(part,'reach',reach)
    r=investigate_history(None,s,f,None,record,admitted=(record,),min_excluded=1,
                          offers=(iter('X'),),refinement_budget=2)
    assert seen[0]['offers']==(('X',),) and seen[0]['refinement_budget']==2
    assert r.root is root and r.executed_reach==3
    with pytest.raises(ValueError,match='nonnegative'):
        investigate_history(None,s,f,None,record,admitted=(record,),min_excluded=1,
                            offers=(),refinement_budget=-1)
