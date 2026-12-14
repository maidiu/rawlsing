from fractions import Fraction as F
from rawlsing_next.tests.test_pre553_s04_general_joint_algebra import _ready
from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
from mastra.predict import partition, forecast, exceptions


def test_loo_and_minority():
    p = partition([(("a",0),3),(("b",0),1)],0,(1,),2)
    assert p.loss == (3*2*F(2,5)**2+2*F(4,5)**2)/4
    assert p.counts[(0,)]["b"] == 1


def test_interleaved_parity_and_search_limit():
    *_, w = _ready()
    a = w.query(S04Projection((0,1,2),{}))
    p = forecast(a,2,(0,1),budget=2)
    assert p.remaining_by_order == {1:1,2:0}
    assert p.best.predictors == (0,1)
    assert p.gain > 0
    # Each observed branch occurs just once. The prior-only prediction
    # beats a misleading LOO base here. Never mistake that for replication.
    assert all(sum(c.values())==1 for c in p.best.counts.values())
    assert not list(exceptions(a,p))
