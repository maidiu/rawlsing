from dataclasses import replace
from fractions import Fraction as F
from types import SimpleNamespace

import pytest
import B08_ECONOMY_FIXTURE as fixture
from mastra.test_cycle import study
from mastra.formation import discover_breaks, Held


def town(path, monkeypatch, other=True, breach=True):
    # Y and Z jointly change in one position. Swapping two P values
    # preserves *both* initially acquired panels, including P,Q together.
    pd = fixture.pd
    def frame(rows,columns):
        for i,row in enumerate(rows):
            j = i%4
            focal = row[:2]==["1","1"]
            y = j<2
            z = y and not (breach and focal and j==1)
            p = j==(1 if other else 3)
            row[2:6] = [str(int(v)) for v in (y,z,p,j==0)]
        return pd.DataFrame(rows,columns=columns)
    with monkeypatch.context() as m:
        m.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
        original = fixture._fixture
        m.setattr(fixture,"_fixture",lambda tag:original(f"{tag}-town-{other}-{breach}"))
        e = fixture.acquire(path)
    s = study(e)
    for k,name in zip("XWYZPQ",("shift work","outlying district","gave instruction",
                             "attended official course","attended circle","library card")):
        s.meanings[k] = replace(s.meanings[k],meaning=name,edition="term-1",contrast="")
    s.learn("XWYZ")
    s.learn("XWPQ")
    return e,s


def test_discover(tmp_path,monkeypatch):
    e,s = town(tmp_path,monkeypatch)
    r = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = r.breaks
    assert (b.outcome,b.markers)==("Y",("Z",))
    assert b.root.exception_rate==F(1,8) and b.root.reverse==1
    assert b.local.exception_rate==F(1,2)
    assert [p.exception_rate for p in b.parents]==[F(1,4)]*2
    assert r.atlas.complete and r.considered==2 and r.unvisited==0
    limited = discover_breaks(s,"XWYZ",tolerance=F(1,4),budget=1,extent_budget=3)
    assert not limited.breaks and limited.unvisited==1 and not limited.atlas.complete
    assert not discover_breaks(s,"XWYZ",tolerance=F(1,2)).breaks
