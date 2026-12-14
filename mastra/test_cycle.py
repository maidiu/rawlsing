from dataclasses import replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.inquiry import Study, Reading, Held
from mastra.families import Range
from rawlsing_next.pre553_empirical_objects import canonical_json


def study(e):
    # Synthetic contrast for this experiment only. No general inference from
    # numerically equal codes of different items.
    meanings = {k:Reading(name,(k,),"test-1",frozenset([canonical_json("1")]),
                          "fixture affirmative" if k not in "XW" else "")
                for k,name in zip("XWYZPQAB",("resources","credentials","priority",
                "membership","property","redistribution","authority","obedience"))}
    return Study(e["cold"],e["menu"]["entitlement"]["question"].query_ref,
                 e["refs"],meanings,("X","W"))


@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_cycle(tmp_path, mode):
    e = acquire(tmp_path,mode)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    with pytest.raises(Held):
        s.learn("XWAB")
    q,*others = s.propose()
    assert len(others)==3
    assert q.axes == tuple("XWYP")
    bounds = s.investigate(q)
    assert (bounds.lower,bounds.upper)==(0,1)
    def issue(axes):
        return issue_followup(e,targets=axes)[0]
    trail, pending = s.explore(issuer=issue,budget=3 if mode=="OPPOSED" else 2,
                               observed_fractures=True)
    assert len(pending)==2
    result = trail[0][1]
    assert result.rate == (1 if mode=="ALIGNED" else 0)
    assert result.next_pair == (("Z","Q") if mode=="ALIGNED" else ("Y","Q"))
    assert result.diagnostics.material()["nodes"]
    second = next(p for p in others if p.axes[-2:]==result.next_pair)
    assert trail[1][0]==second
    outcome = trail[1][1]
    if mode=="ALIGNED":
        assert isinstance(outcome,Range) and outcome.lower==outcome.upper==0
        assert s.calls == 1
    else:
        assert isinstance(outcome, Range) and outcome.lower==outcome.upper==F(1,2)
        assert s.calls == 1
        # Even a point-identified agreement rate is no observed cloud.
        outcome = trail[2][1]
        assert outcome.rate == F(1,2) and outcome.disposition=="FRACTURE"
        assert s.calls == 2
    e["path"].unlink()
    assert s.investigate(q).receipt.ref==result.receipt.ref
    old = len(s.numerical)
    s.meanings["P"] = replace(s.meanings["P"],edition="test-2",positive=frozenset([canonical_json("0")]))
    with pytest.raises(Held):
        s.investigate(q)
    changed = s.investigate(next(x for x in s.propose() if x.axes==q.axes))
    assert changed.rate==1-result.rate and changed.receipt.ref==result.receipt.ref
    assert len(s.numerical) == old
    print(mode,q.axes,result.disposition,result.next_pair,s.calls,
          "cached forecasts",old,"semantic revision",changed.disposition)


def test_incomplete_and_ancestry(tmp_path):
    e = acquire(tmp_path,"MISSING")
    s = study(e)
    s.learn("XWYZ")
    with pytest.raises(Held):
        s.learn("XWPQ")
    s.meanings["Y"] = replace(s.meanings["Y"],ancestry=("X",))
    with pytest.raises(ValueError):
        s.learn("XWYZ")
