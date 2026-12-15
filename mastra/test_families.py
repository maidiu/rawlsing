from itertools import combinations, product
import pytest
from mastra.families import Basis, Bound, Event, F, Held, Inconsistent, identify, match

B = Basis("generated", "wave", "raw", "same cohort", ("members-a", 4))
P = Basis("population", "period", "proportion", "declared common target")
D = dict.fromkeys("abc", (0, 1))


def test_equal_pairs_incompatible_cycle_and_decision():
    pairs = tuple(combinations(D, 2))
    bs = [Bound(B, "joint", match(**dict(zip(k, v))), F(1,4), F(1,4))
          for k in pairs for v in product((0,1), repeat=2)]
    q = identify(D, B, bs, match(c=1), match(a=1,b=1))
    assert (q.lower, q.upper, q.may_be_undefined) == (0, 1, False)
    assert q.decide(F(1,2)) == "DISCRIMINATING_EVIDENCE_NEEDED"
    assert len(q.witnesses[0][1]) == 4
    assert q.witnesses[0] != q.witnesses[1]
    anti = [Bound(B, "pair", Event(k, frozenset([(1,0),(0,1)])), 1, 1) for k in pairs]
    with pytest.raises(Inconsistent):
        identify(D, B, anti, match(a=1))


def test_uncertainty_and_empty():
    bs = [Bound(P,"left",match(a=1),F(7,10),F(7,10)),
          Bound(P,"right",match(b=1),F(3,5),F(3,5))]
    q = identify(D,P,bs,match(b=1),match(a=1))
    assert (q.lower,q.upper) == (F(3,7),F(6,7))
    assert q.decide(F(2,5)) == "ROBUST_YES"
    assert identify(D,P,bs,match(b=1),match(c=1)).may_be_undefined
    zero = identify(D,P,[Bound(P,"never",match(c=1),0,0)],match(b=1),match(c=1))
    assert zero.upper is None and zero.may_be_undefined
    with pytest.raises(ValueError):
        identify(D,B,bs,match(a=1))
    with pytest.raises(Inconsistent):
        identify(D,B,[Bound(B,"half case",match(c=1),F(1,8),F(1,8))],match(c=1))


def test_sparse_chain_and_unsearched():
    domains = {f"x{i}": (0,1) for i in range(40)}
    same = frozenset([(0,0),(1,1)])
    bs = [Bound(P,str(i),Event((f"x{i}", f"x{i+1}"),same),1,1) for i in range(39)]
    bs.append(Bound(P,"start",match(x0=1),F(1,5),F(2,5)))
    q = identify(domains,P,bs,match(x39=1),match(x0=1))
    assert q.cells < 320 and q.lower == q.upper == 1
    with pytest.raises(Held):
        identify(domains,P,bs,match(**dict.fromkeys(domains,1)))


def test_observation_completion_preserves_typed_silence_and_excluded_cases():
    from rawlsing_next.tests.test_pre553_asked_eligible_raw_distribution import _case, _run
    from rawlsing_next.pre553_s04_observed_research import (
        receive_s04_i03_research, receive_s04_observation_scope)
    from mastra.inquiry import completion
    source,qa,pred,q = _case()
    ex = _run(source,qa,pred,q)
    k = receive_s04_i03_research(query=q,execution=ex)
    scope = receive_s04_observation_scope(query=q,execution=ex,knowledge=k)
    unknown = [{"typed_response_state":s} for s in ("MISSING","REFUSAL","DK","SOURCE_SPECIFIC_SPECIAL")]
    result = completion(scope,positive=["1"],negative=["0"],unresolved=unknown,warrant="binary scenario")
    assert result["eligible"]==6 and result["among_resolved"]==F(1,2)
    assert result["completion"]==(F(1,6),F(5,6))
    with pytest.raises(Held):
        completion(scope,positive=["1"],negative=["0"],unresolved=unknown[:-1],warrant="incomplete")


def test_identical_pairs_cannot_discriminate_three_way_parity():
    from mastra.families import separate
    pairs = tuple(combinations(D, 2))
    bs = [Bound(B, "joint", match(**dict(zip(k, v))), F(1,4), F(1,4))
          for k in pairs for v in product((0,1), repeat=2)]
    def even(t):
        return t[0,0,0] > 0
    result = separate(D,B,bs,"abc",even,(*pairs,"abc"))
    assert result.selected == tuple("abc")
    assert len(result.rejected)==3
    for axes,shared,(x,y) in result.rejected:
        assert ((0,0,0) in x) != ((0,0,0) in y)
        assert set(shared.values())=={1} and len(shared)==4
    assert separate(D,B,bs,"abc",even,pairs).selected is None
    assert separate(D,B,bs,"abc",lambda t:sum(t.values())==4,pairs).selected==()
    with pytest.raises(Inconsistent):
        separate(D,B,bs+[Bound(B,"never",match(a=0),0,0)],"abc",even,())


def test_boundary_can_be_approachable_but_unusable():
    from mastra.families import supported_range
    # Enforcing the support of a previous branch rules out exactly zero,
    # yet every positive rational epsilon remains feasible.
    r = supported_range(D,P,[],match(a=1),match(),[match(a=1)])
    assert (r.lower,r.upper)==(0,1)
    assert r.witnesses[0] is None and r.witnesses[1] is not None
    with pytest.raises(Inconsistent):
        supported_range(D,P,[Bound(P,"absent",match(a=1),0,0)],match(b=1),
                        match(),[match(a=1)])


def test_joint_margins():
    from mastra.families import separate_each
    pairs = tuple(combinations(D,2))
    def decisions(t):
        yield sum(n for (a,b,c),n in t.items() if a==b)+sum(n for (a,b,c),n in t.items() if b==c)
        yield t[0,0,0]
    additive,triple = separate_each(D,B,[],tuple(D),decisions,pairs,package_budget=32)
    assert additive.packages==((pairs[0],pairs[2]),)
    assert triple.selected is None
    edge,((x,u),(y,v)) = triple.rejected[-1]
    assert not edge and u==v and x.get((0,0,0),0)!=y.get((0,0,0),0)
    with pytest.raises(Held,match="incomplete"):
        separate_each(D,B,[],tuple(D),decisions,pairs,package_budget=1)


def test_two_stage():
    from mastra.families import two_stage
    single = Basis("generated","wave","raw","one",("same",1))
    def select(t):
        yield sum(v for (a,b,c),v in t.items() if (b if a else c))
    def check(first,seconds):
        return two_stage(D,single,[],[(tuple(D),select)],first,seconds)
    assert not check("a",("b","c")).obstruction
    for f,opts in (("a",("b",)),("a",("c",)),("b",("a","c"))):
        answer,conflicts = check(f,opts).obstruction
        assert len(conflicts)==len(opts)
        for q,common,(x,),(y,) in conflicts:
            assert next(select(x))!=next(select(y))
            for t in (x,y):
                row, = t
                assert answer=={(row["abc".index(f)],):1}
                assert common=={(row["abc".index(q[0])],):1}
