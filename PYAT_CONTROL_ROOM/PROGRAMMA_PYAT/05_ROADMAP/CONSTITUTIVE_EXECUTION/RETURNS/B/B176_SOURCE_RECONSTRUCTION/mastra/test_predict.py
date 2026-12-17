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


def test_sparse_certification_far_beyond_a_joint():
    from time import perf_counter
    from mastra.families import Basis,Bound,Event,Held
    from mastra.inquiry import Study,Reading
    from mastra.predict import family_boundary
    import pytest
    names = tuple(f"v{i:02}" for i in range(32))
    basis = Basis("generated","wave","count","common",("frame",1000000))
    class Chain(Study):
        def evidence(self):
            return basis,dict.fromkeys(names,(0,1)),tuple(Bound(basis,a,
                Event((a,b),frozenset(((0,0),(1,1)))),1,1) for a,b in zip(names,names[1:]))+(
                Bound(basis,"balanced",Event((names[0],),frozenset([(0,)])),F(1,2),F(1,2)),)
    s = Chain(None,None,{a:a for a in names},
              {a:Reading(a,(a,),"1",frozenset(),"",frozenset()) for a in names},())
    start = perf_counter()
    result = family_boundary(s,names[:1],names[1:],offers=(),budget=1024,cell_budget=512)
    print("sparse",result.seed_cells,result.seed_rows,result.tested,perf_counter()-start)
    assert result.seed_cells==126 and result.seed_rows==2
    assert set(result.sufficient)=={(k,) for k in names[1:]} and result.insufficient==((),)
    with pytest.raises(Held,match="incomplete candidate"):
        family_boundary(s,names[:1],names[1:],offers=(),budget=1)


def test_unary_and_pair_blindness(tmp_path,monkeypatch):
    from types import SimpleNamespace
    import B08_ECONOMY_FIXTURE as fixture
    from mastra.test_cycle import study
    from mastra.predict import learn_boundary,determinants
    from mastra.rivals import _receive
    import pytest
    from mastra.families import Held

    pd = fixture.pd
    def parity(rows,columns):
        for row in rows:
            row[4] = str(int(row[0])^int(row[2]))
        return pd.DataFrame(rows,columns=columns)
    monkeypatch.setattr(fixture,"pd",SimpleNamespace(DataFrame=parity))
    e = fixture.acquire(tmp_path)
    s = study(e)
    s.learn("XWY")
    s.learn("XWP")
    def issue(axes):
        return fixture.issue_followup(e,targets=axes)[0]
    _receive(s,tuple("YP"),issue)
    before,after = learn_boundary(s,"Y","XP",offers=("YP","XY","XP","XYP"),
                                  issuer=issue,jobs=1)
    assert before.sufficient is before.insufficient is None
    assert before.separation.selected==tuple("XYP")
    assert len(before.separation.conflict)==2 and len(before.separation.rejected)==3
    assert after.sufficient==(tuple("XP"),) and set(after.insufficient)=={("X",),("P",)}
    observed = determinants(s.panels[tuple("XYP")].receipt,(1,),(0,2))
    assert observed.sufficient==(((0,2),0),) and set(observed.insufficient)=={((0,),8),((2,),8)}
    e["path"].unlink()
    reverse, = learn_boundary(s,"P","Y",offers=(),context=(("X",'"0"'),))
    assert reverse.sufficient==(("Y",),) and reverse.insufficient==((),)
    relaxed, = learn_boundary(s,"Y","XP",offers=(),tolerance=F(1,2))
    assert relaxed.sufficient==((),) and not relaxed.insufficient and s.calls==2
    with pytest.raises(Held,match="outside retained"):
        learn_boundary(s,"P","Y",offers=(),context=(("X",'"other"'),))


def test_shared_separator_requires_two_places():
    from mastra.families import Basis,Bound,match
    from mastra.predict import _pair_challenge
    basis = Basis("generated","wave","count","same",("frame",4))
    domains = dict.fromkeys("ABC",(0,1))
    def pair(n):
        p = F(n,4)
        return _pair_challenge(domains,basis,(Bound(basis,"register",match(B=1),p,p),),
                               ("C",),(("B",1),),64)
    # Either C value is possible in the rare stratum, but two different
    # profiles cannot both occupy its only place.
    assert not pair(1)(("A",))
    assert pair(2)(("A",))


def test_perfect_fit_can_leave_the_rule_unidentified(tmp_path,monkeypatch):
    from types import SimpleNamespace
    import B08_ECONOMY_FIXTURE as fixture
    from mastra.test_cycle import study
    from mastra.predict import family_boundary,learn_rule,shared_rules
    pd = fixture.pd
    def rare(rows,columns):
        for i,row in enumerate(rows):
            row[0],row[2],row[4] = str(int(i<2)),str(i%2),str(1-i%2)
        return pd.DataFrame(rows,columns=columns)
    monkeypatch.setattr(fixture,"pd",SimpleNamespace(DataFrame=rare))
    e = fixture.acquire(tmp_path)
    s = study(e)
    s.learn("XY")
    s.learn("XP")
    where = (("X",'"1"'),)
    modal = family_boundary(s,"Y","P",context=where,offers=())
    assert modal.sufficient==(("P",),) and modal.insufficient==((),)
    assert not shared_rules(s,"Y","P",context=where,offers=("YP",)).minimal
    (before,job),(after,end) = learn_rule(s,"Y","P",context=where,offers=("YP","XYP"),
        jobs=1,issuer=lambda q:fixture.issue_followup(e,targets=q)[0])
    assert before.minimal==((("P",),(tuple("XYP"),)),)
    assert job==tuple("XYP") and s.calls==1 and end is None
    assert s.project("XP")["answer"].ref!=s.panels[tuple("XP")].receipt.ref
    assert s._read("XP")["answer"].ref==s.panels[tuple("XP")].receipt.ref
    assert after.minimal==((("P",),()),)
    assert any(a[0][1]==b[0][1] and a[0][0]!=b[0][0] for _,(a,b) in before.conflicts)
    # The actual orientation comes from the returned measurement.
    from mastra.predict import cells
    assert {(p,y) for (x,y,p),n in cells(s.panels[job].receipt) if n and x=='"1"'}=={
        ('"1"','"0"'),('"0"','"1"')}
