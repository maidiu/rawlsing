"""Actual retained owner discovery feeding C42, preserving adverse hypotheses."""
import pytest
from C41_PRACTICE_CHANGE import learned_candidates
from mastra.families import Held
from mastra.participation import PracticeDiscovery
import test_B31_actual_retained_transfer as prior


def test_actual_retained_learning_candidate_conservation(tmp_path,monkeypatch):
    actual=prior.investigate_history
    acquired=[]
    def receive(*args,**kw):
        out=actual(*args,**kw)
        acquired.append((args,out))
        return out
    monkeypatch.setattr(prior,'investigate_history',receive)
    prior.test_actual_cold_retained_refinement_and_history(tmp_path,monkeypatch)
    ((source,study,field,analogy,record),out),=acquired
    before,after=out.root.rounds
    for round in (before,after):
        discovery=round.discovery
        assert type(discovery) is PracticeDiscovery
        candidates=learned_candidates(discovery)
        assert len(set(candidates))==len(candidates)
        assert len(candidates)==sum(1+(r.broad!=r.narrow) for r in discovery.rivals)
        for i,r in enumerate(discovery.rivals):
            strict=next(c for c in candidates if c.name==f'{i}:observed')
            assert strict.model==r.narrow and strict.origin[:-1]==(
                analogy,record,discovery.min_excluded,r.predictors,r.counts,r.unseen,r.conclusion)
            if r.broad!=r.narrow:
                broad=next(c for c in candidates if c.name==f'{i}:unseen-extension')
                assert broad.model==r.broad and broad.origin[:-1]==strict.origin[:-1]
        assert source.calls==study.calls==0
    i=next(i for i,r in enumerate(before.discovery.rivals) if r.predictors==tuple('XWZ'))
    assert any(c.name==f'{i}:unseen-extension' for c in learned_candidates(before.discovery))
    assert before.tests[i][1].conclusion=='DEPENDS_ON_COHORT'
    # Same previously surviving rule stays inspectable after actual retained
    # XW observation refutes it; the adapter may not silently discard it.
    assert all(r.conclusion=='CONTRADICTED' for r in after.discovery.rivals)
    assert all(c.origin[-2]=='CONTRADICTED' for c in learned_candidates(after.discovery))
    with pytest.raises(Held,match='actual owner practice discovery'):
        learned_candidates({'rivals':after.discovery.rivals})
