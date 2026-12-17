from dataclasses import replace
from fractions import Fraction as F
from types import SimpleNamespace
import pytest

import B08_ECONOMY_FIXTURE as fixture
from mastra.test_cycle import study
from mastra.field import Activity, Field
from mastra.rivals import Lens, pursue, Held


def generated(tmp_path,monkeypatch,shift):
    # Alter the generated carrier before issuance. The two worlds have
    # identical starting cell counts. In the second a single exchange
    # inside the discovered group changes its relation to both reports.
    def frame(rows,columns):
        for i,row in enumerate(rows):
            j = i%4
            focal = row[:2]==["1","1"]
            p = j<(3 if focal else 1)
            y = j>0 if shift and focal else p
            row[2:6] = list(map(str,map(int,(y,0,p,j<2))))
        return fixture_pd.DataFrame(rows,columns=columns)
    fixture_pd = fixture.pd
    make = fixture._fixture
    monkeypatch.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
    monkeypatch.setattr(fixture,"_fixture",lambda tag:make(tag+"-CARE-"+str(shift)))
    e = fixture.acquire(tmp_path)
    s = study(e)
    for a,name in zip("XWYPQ",("high demands","little discretion","backs leave",
                              "reported unpaid care","reported service attempt")):
        s.meanings[a] = replace(s.meanings[a],meaning=name,edition="care-1",contrast="")
    s.learn("XWYZ")
    s.learn("XWPQ")
    return e,s


def kwargs(opened):
    field = Field("workplace","test",2,{"relief":int(opened)},[
        Activity("apply",2,("worker","office"),"generated schedule",uses={"relief":1})])
    return dict(panel="XWYZ",target="Y",value="1",predictors="XW",field=field,
                lenses=(Lens("P","respondent","now","care item"),
                        Lens("Q","respondent","last year","service item",
                             (('"0"',"NEVER_ATTEMPTED"),),field.scope,("apply",))),
                offers=("XWYP","XWYQ","YQ","YP","XYQ","WYQ"))


@pytest.mark.parametrize("shift",[False,True])
def test_discriminate_composition(tmp_path,monkeypatch,shift):
    e,s = generated(tmp_path,monkeypatch,shift)
    args = kwargs(False)
    log = []
    def issue(q):
        log.append(q)
        return fixture.issue_followup(e,targets=q)[0]
    before,after = pursue(s,**args,issuer=issue,jobs=1)
    assert before.generator==(("X",'"1"'),("W",'"1"'))
    assert before.rates==(F(3,4),F(1,4))
    p,q = before.challenges
    assert p.conclusion==q.conclusion=="UNRESOLVED"
    assert q.outside_comparison==(('"0"',"NEVER_ATTEMPTED"),)
    assert q.access.state=="BLOCKED_IN_MODEL"
    assert log==[tuple("YP")] and s.calls==1
    assert q.separation.selected==tuple("XWYQ")
    assert len(q.separation.rejected)==3
    p,q = after.challenges
    assert p.conclusion==("RESIDUAL" if shift else "EQUAL_WITHIN")
    assert p.observed is None
    if not shift:
        assert q.conclusion=="RESIDUAL" and after.requested is None
    else:
        assert q.conclusion=="UNRESOLVED" and after.requested==tuple("XWYQ")
        resumed,settled = pursue(s,**args,issuer=issue,jobs=1)
        assert resumed.requested==after.requested
        assert settled.challenges[1].conclusion=="EQUAL_WITHIN"
        assert log==[tuple("YP"),tuple("XWYQ")] and not settled.requested
    print("exchange",shift,"request",log,"after",p.conclusion,q.conclusion,after.requested)


def test_historical_priority_and_held_questions(tmp_path,monkeypatch):
    e,s = generated(tmp_path,monkeypatch,True)
    args = kwargs(True)
    before,after = pursue(s,**args,issuer=lambda q:fixture.issue_followup(e,targets=q)[0],
                          jobs=1)
    assert before.requested==tuple("XWYQ")
    assert before.challenges[1].access.state=="FEASIBLE"
    assert before.rates==(F(3,4),F(1,4))
    p,q = after.challenges
    assert q.conclusion=="EQUAL_WITHIN"
    assert q.observed[1]=={'"1"':(F(1,2),F(1,2))}
    assert q.counts==(('"0"',6,2),('"1"',6,2))
    with pytest.raises(Held,match="institutional correspondence"):
        pursue(s,**{**args,"field":kwargs(False)["field"]})
    s.meanings["P"] = replace(s.meanings["P"],ancestry=("Y",))
    with pytest.raises(ValueError,match="circular"):
        pursue(s,**args)


def test_no_decisive_admission(tmp_path,monkeypatch):
    _,s = generated(tmp_path,monkeypatch,False)
    args = kwargs(True)
    r, = pursue(s,**{**args,"offers":("YQ",)})
    assert not r.requested and not s.calls
    assert [c.conclusion for c in r.challenges]==["NO_SUFFICIENT_OFFER"]*2
    r, = pursue(s,**args,extent_budget=1)
    assert not r.atlas.complete and not r.generator and not r.requested
