"""Actual generated retained and material court. No native source or issuance."""
from types import SimpleNamespace as N
from historical_transfer import condition_history


def test_actual_dated_material_discriminator(tmp_path,monkeypatch):
    from mastra.test_rivals import generated
    from mastra.test_participation import care
    from mastra.participation import investigate,reach
    from mastra.field import Record
    from B08_ECONOMY_FIXTURE import issue_followup
    e,s=generated(tmp_path,monkeypatch,True)
    f,m,roles=care(s,6)
    trail=investigate(s,f,m,roles,minimum=6,offers=("YP",),
                      issuer=lambda axes:issue_followup(e,targets=axes)[0],jobs=1)
    assert trail[-1].conclusion=="IMPOSSIBLE"
    e["path"].unlink()
    r=Record(f.scope,2,tuple(("meet"+str(i),True) for i in range(5)),"generated dated practice")
    parent=reach(s,f,m,{},minimum=0,record=r,admitted=(r,))
    assert parent.conclusion!="IMPOSSIBLE"
    # Explicit modeled profile, not learned from an independent origin panel.
    # The root reach, retained evidence, Field and child reach are actual owners.
    rival=N(predictors=("P","Y"),narrow=m,broad=m,unseen=N(cells=frozenset()))
    root=N(rounds=(N(discovery=N(record=r,rivals=(rival,)),tests=((parent,parent),)),))
    calls=s.calls
    reading=condition_history(s,f,r,root,admitted=(r,),root_snapshot=(s.evidence(),calls))
    yes=[h for h in reading.histories if h.endpoints[0][0].conclusion!="IMPOSSIBLE"]
    no=[h for h in reading.histories if h.endpoints[0][0].conclusion=="IMPOSSIBLE"]
    assert yes and no and s.calls==calls
    assert all("meet5" not in h.prefix.occurred for h in yes)
    assert any("meet5" in h.prefix.occurred for h in no)
    d=next(d for d in reading.discriminants if d.distinction=="POSSIBLE_VS_IMPOSSIBLE")
    assert d.observation_sets and all(all(x&edge for _,_,edge in d.differing_pairs) for x in d.observation_sets)


def test_actual_learned_transfer_reopens_model(tmp_path,monkeypatch):
    from mastra import participation
    from mastra.test_participation import test_learn_and_break_practice_analogies
    from historical_transfer import investigate_history
    actual=participation.investigate_transfer
    seen=[]
    def intercept(*args,**kwargs):
        with monkeypatch.context() as m:
            m.setattr(participation,"investigate_transfer",actual)
            reading=investigate_history(*args,**kwargs)
        seen.append(reading)
        return reading.root.rounds
    monkeypatch.setattr(participation,"investigate_transfer",intercept)
    test_learn_and_break_practice_analogies(tmp_path,monkeypatch)
    r,=seen
    assert r.root.rounds[0].request==("Z","P")
    assert r.executed_reach==0
    assert r.next_operation.startswith("REOPEN_ANALOGY")
