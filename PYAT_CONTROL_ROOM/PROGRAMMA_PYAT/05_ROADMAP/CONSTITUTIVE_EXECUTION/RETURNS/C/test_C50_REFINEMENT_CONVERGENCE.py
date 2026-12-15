"""B45's exact frontier contract through C49's revision/continuation reader.
Actual owner discovery and assignment with a controlled retained-panel boundary.
"""
from dataclasses import replace
from itertools import product
from types import SimpleNamespace
import pytest
from mastra.families import Held, match
from mastra.participation import Participation, PracticeAnalogy
from C41_PRACTICE_CHANGE import (DiscoverySpec, Menu, prepare_learned, read_learned,
    IndependentAnswer, ParticipantOffer, revise_learned, project_learned_courses, Continuation)
from test_C41_PRACTICE_CHANGE import fixture, joint
from test_C43_LEARNED_REENTRY import Meaning


def test_partial_refinement_cannot_become_a_definitive_revision_or_course(monkeypatch):
    import mastra.predict as predict
    monkeypatch.setattr(predict,'cells',lambda receipt:receipt.rows,raising=False)
    counts=joint({(1,1,1):4})
    s,f,p,ad=fixture(counts,counts)
    # All modeled slots have the same profile, including the independent
    # recorded alternative activity. No contradictory baseline is required.
    arms=tuple(replace(a,model=replace(a.model,links=tuple(
        replace(l,profile=match(A=1)) for l in a.model.links))) for a in p.arms)
    p=replace(p,arms=arms);ad=(p,*(a.record for a in arms),*(a.model for a in arms))
    names=('position','practice','reported','outcome')
    meaning={k:Meaning(frozenset({1})) for k in names}
    positive={(0,0,0,1):8,(1,1,0,0):2,(1,0,1,0):2,(0,1,1,0):2}
    receipt=SimpleNamespace(ref='controlled-origin',rows=tuple((c,positive.get(c,0)) for c in product((0,1),repeat=4)))
    origin=SimpleNamespace(meanings=meaning,panels={names:SimpleNamespace(receipt=receipt)},
        _roles=lambda axes:None,_partition=lambda k,v:None,_read=lambda axes:{'answer':receipt})
    specs=[]
    for a,study,field in zip(p.arms,s,f):
        analogy=PracticeAnalogy(names,receipt.ref,tuple(meaning[k] for k in names),'outcome',
            tuple((k,d,study.refs[d],study.meanings[d]) for k,d in zip(names,'PAR')),
            study.basis,field.scope,(('work','p'),),'hypothetical local transfer')
        spec=DiscoverySpec(analogy,1,1);specs.append(spec);ad=(*ad,analogy,spec)
    partial,ds=prepare_learned((origin,origin),s,f,p,specs,admitted=ad)
    assert partial.disposition=='REFINEMENT_FRONTIER_PARTIAL'
    assert all(d.refinement_status=='PARTIAL' for d in ds)
    assert all(r.conclusion=='CONTRADICTED' for d in ds for r in d.rivals)
    m=Menu(p,partial.candidates,(),'partial menu')
    ad=(*ad,partial,m)
    with pytest.raises(Held,match='independent learned menu admission'):
        read_learned((origin,origin),s,f,partial,m,admitted=ad)
    probe=ParticipantOffer(1,'p',('R',),'independent local offer')
    answer=IndependentAnswer(p,probe,'ACTIVE_PROFILE',(1,),'test:local','test-only answer')
    with pytest.raises(Held,match='independent learned menu admission'):
        revise_learned((origin,origin),s,f,partial,m,admitted=(*ad,probe,answer),new_answers=(answer,))
    c=Continuation(p,p.arms[1].model,('work',),(),'same modeled profile','test-only course')
    with pytest.raises(Held,match='independent learned menu admission'):
        project_learned_courses((origin,origin),s,f,partial,m,(c,),admitted=(*ad,c))
    wide=tuple(replace(x,refinement_budget=4) for x in specs)
    full,ds=prepare_learned((origin,origin),s,f,p,wide,admitted=(*ad,*wide))
    assert full.disposition=='CANDIDATES_FOR_EXTERNAL_ADMISSION'
    assert all(d.refinement_status=='EXHAUSTED' and d.refinement_next is None for d in ds)
    assert all(any(r.predictors==names[:3] and r.conclusion=='REQUIRES_UNSEEN_PROFILE' for r in d.rivals) for d in ds)
    assert full.frontiers!=partial.frontiers
