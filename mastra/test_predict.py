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


def test_modal_boundary_reuses_exact_counts():
    from mastra.predict import determinants
    *_, w = _ready()
    a = w.query(S04Projection((0,1,2),{}))
    memo = {}
    def run(n,tol=F(0)):
        return determinants(a,(2,),(0,1),budget=n,tolerance=tol,numerical=memo)
    first = run(1)
    assert first.unfinished is not None and first.new_counts==1
    done = run(4)
    assert done.unfinished is None and done.sufficient==(((0,1),0),)
    assert set(done.insufficient)=={((0,),2),((1,),2)}
    assert run(0).new_counts==0 and run(0).unfinished is None
    relaxed = run(4,F(1,2))
    assert relaxed.sufficient==(((),2),) and relaxed.insufficient==()
    assert relaxed.new_counts<=1
    joint = determinants(a,(1,2),(0,),numerical=memo)
    assert joint.sufficient==() and joint.insufficient==(((0,),2),)
    assert joint.new_counts==1
