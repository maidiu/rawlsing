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
                          "fixture affirmative" if k not in "XW" else "",frozenset([canonical_json("0")]))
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
        # Even a point-identified agreement rate is no observed cloud.
        outcome = trail[2][1]
        assert outcome.rate == F(1,2) and outcome.disposition=="FRACTURE"
        assert s.calls == 2
    e["path"].unlink()
    assert s.investigate(q).receipt.ref==result.receipt.ref
    old = len(s.numerical)
    s.meanings["P"] = replace(s.meanings["P"],edition="test-2",negative=s.meanings["P"].positive,positive=frozenset([canonical_json("0")]))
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


@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_terminal(tmp_path,mode):
    from mastra.recipient import serve, c6, Situated, circulation, refine
    from mastra.test_field import town
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    from rawlsing_next.pre553_empirical_objects import exact_ref
    e = acquire(tmp_path,mode)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    trail,_ = s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding = trail[0][1]
    e["path"].unlink()
    authority = _authority("MASTRA-TEST-ONLY")
    opened = town(clinic=False)
    closed = town(clinic=False,renewal=False)
    ref = exact_ref(finding.receipt.material()["source_query_ref"])
    parent = Situated("parent",opened.scope,ref,"test correspondence",("0","0"),("shift","return"))
    other = replace(parent,role="possible neighbour",position=("1","0"),activities=("meeting",))
    _,(p,o) = serve(s,finding,authority,opened,[parent,other])
    _,(blocked,still) = serve(s,finding,authority,closed,
                               [replace(x,history_scope=closed.scope) for x in (parent,other)])
    sl=exact_ref(p["empirical_slice"]["projection_ref"])
    def check(prefix,proposed,world=opened):
        return refine(s,finding,world,replace(parent,history_scope=world.scope),
                      slice_ref=sl,prefix=prefix,proposed=proposed)
    positive=tuple(p["alternatives"][0]["motif"])
    opposite=(positive[0],str(1-int(positive[1])))
    assert check((),positive)["usable_in_model"]
    assert not check((),positive,closed)["usable_in_model"]
    assert check((),opposite)["empirical_state"]=="OBSERVED_ZERO"
    assert check(positive[:1],positive[1:])["source_full_case_law"]==((positive[1:],F(1)),)
    assert check(opposite,None)["empirical_state"]=="NO_OBSERVED_PREFIX"
    assert check((),("0","unknown"))["empirical_state"]=="OUTSIDE_RESPONSE_DOMAIN"
    with pytest.raises(Held):
        refine(s,finding,opened,other,slice_ref=sl)
    channels=[replace(parent,activities=("shift",)),
              replace(other,activities=("other_shift",))]
    before=circulation(s,finding,opened,channels)
    after=circulation(s,finding,opened,channels,withdrawn=("parish",))
    assert before["observation"]==after["observation"]
    for motif,row in before["motifs"].items():
        if row["total"]:
            assert row["positive_positions"]==4 and row["prevalence"]==F(1,2)
            assert row["capacity"]==(1,1)
            assert after["motifs"][motif]["capacity"]==(0,0)
        else:
            assert row["capacity"] is None
    with pytest.raises(Held):
        circulation(s,finding,closed,channels)
    assert p["alternatives"]==blocked["alternatives"] and o["alternatives"]==still["alternatives"]
    assert p["reachable_alternatives"] and not blocked["reachable_alternatives"]
    assert still["reachable_alternatives"] and o["contact_probability"] is None
    assert sum(x["raw_count"] for x in p["alternatives"])==4
    assert all((x["motif"][0]==x["motif"][1])==(mode=="ALIGNED") for x in p["alternatives"])
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        m = c6(s,finding,parent.position,entrance=entrance,seed=19,slot="test",
               min_disclosure_cell_n=2).material()
        values = [c["candidate_state"] for c in m["hypothetical_joint_configuration"]]
        assert (values[2]==values[3])==(mode=="ALIGNED")
        assert m["actor_state_transition"] is None and m["world_or_actor_issuer"] is None
    assert s.calls == 1
    with pytest.raises(Held):
        serve(s,finding,authority,opened,[replace(parent,history_scope=())])
    fresh = s.acquired[0]
    fresh._resolver.record = replace(fresh._resolver.record,currentness="REVOKED")
    with pytest.raises(ValueError):
        serve(s,finding,authority,opened,[parent])


def test_nonbasis_definition_and_unclassified_role(tmp_path,monkeypatch):
    import B08_ECONOMY_FIXTURE as fixture
    e=acquire(tmp_path,"ALIGNED")
    s=study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    original=s.meanings["P"]
    s.meanings["P"]=replace(original,negative=frozenset())
    with pytest.raises(Held,match="unclassified"):
        s.investigate(s.propose()[0])
    s.meanings["P"]=original
    prior=fixture._query
    def revised(*args,**kwargs):
        q=prior(*args,**kwargs)
        topo=dict(q.target_arity_and_topology)
        components=list(topo["components"])
        components[-1]=dict(components[-1],target_domain_replay_ref=fixture._ref("TARGET_DOMAIN","P-v2"))
        topo["components"]=components
        return type(q)(typed_state=q.typed_state,authority_snapshot_refs=q.authority_snapshot_refs,
                       dependency_refs=q.dependency_refs,producer_replay_locator_or_reference_root=
                       q.producer_replay_locator_or_reference_root,
                       **{**q.semantic_fields,"target_arity_and_topology":topo})
    monkeypatch.setattr(fixture,"_query",revised)
    with pytest.raises(Held,match="shared component definition changed: P"):
        s.investigate(s.propose()[0],issuer=lambda axes:issue_followup(e,targets=axes)[0])
    assert not s.acquired and not s.findings and len(s.panels)==2
