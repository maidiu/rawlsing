from dataclasses import replace
from fractions import Fraction as F
from json import loads
import pytest
from B08_ECONOMY_FIXTURE import issue_followup
from rawlsing_next.tests.test_pre553_learned_world_composition import _contract,_ref
from rawlsing_next.pre553_empirical_objects import semantic_hash,canonical_json,exact_ref
from mastra.inquiry import Study
from mastra.direct import OWNER,CONTRACT,CEILING,Held,recover,receive
from mastra.test_referrals import reports,account
from mastra.referrals import Search,confront


def test_observed_local_reentry(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,True)
    f,a = account(s)
    search = Search(tuple("XWYZ"),s.positions,tuple(s.meanings[k] for k in s.positions),
                    "generated conditional tolerance")
    a = replace(a,tolerance=F(1,4),search=search)
    trail = confront(s,[(f,a)],offers=("YP","XWYP"),jobs=2,
                     issuer=lambda q:issue_followup(e,targets=q)[0])
    local, = [b for b in trail[-1].tests[0].branches if b.conclusion=="CONTRADICTED"]
    pos = local.account.position
    e["path"].unlink()
    original = recover(s,f,a,pos)
    body = loads(original.material)
    assert body["explanation"]["counts"]==[3,1,1]
    assert original.ingress.subject_ref.content_hash==semantic_hash(body)
    contract = _contract(route="DIRECT_PRODUCER",producer_owner_ref=OWNER,
                         producer_contract_ref=CONTRACT,
                         direct_producer_route_authority_ref=_ref("DirectRouteAuthority","report"),
                         direct_consumer_acceptance_ref=_ref("ConsumerAcceptance","report"))
    def read(binding=contract,field=f,claim=a,expected=original):
        return receive(s,field,claim,pos,contract=binding,expected=expected).receipt
    for missing in ("direct_producer_route_authority_ref","direct_consumer_acceptance_ref"):
        denied = read(replace(contract,**{missing:None}))
        assert denied.terminal_state=="BLOCKED" and not any(denied.side_effects.values())
    assert read(replace(contract,lifecycle_actions=("REGISTER",))).terminal_state=="BLOCKED"
    r = read()
    assert r.terminal_state=="CONTRADICTED" and r.semantic_ceiling==CEILING
    assert not any(r.side_effects.values()) and r.m1_disposition_ref is r.m2_release_ref is None
    assert read(claim=replace(a,markers=a.markers[::-1])).ref==r.ref
    assert r.conserved_state_material["direct_subject_ref"]==original.ingress.subject_ref.as_dict()
    changed = replace(a,tolerance=F(1,3))
    with pytest.raises(Held,match="claim changed"):
        read(claim=changed)
    new = recover(s,f,changed,pos)
    assert new.ingress.typed_state=="NOT_CONTRADICTED"
    assert loads(new.material)["replay"]["observation"]==body["replay"]["observation"]
    other,_ = account(s,as_of=4)
    with pytest.raises(Held,match="claim changed"):
        read(field=other,claim=replace(a,scope=other.scope))
    old = s.meanings["P"]
    s.meanings["P"] = replace(old,edition="new edition")
    with pytest.raises(Held,match="interpretation changed"):
        read()
    s.meanings["P"] = old
    assert read().ref==r.ref and s.calls==2
    # A new study carries no previous decisions, intermediate job or solver
    # state. Reuse the already opened generated retained products.
    pin = exact_ref(loads(canonical_json(original.ingress.subject_ref)))
    fresh = Study(s.cold,s.basis_ref,s.refs,s.meanings,s.positions)
    fresh.acquired.append(s.acquired[-1])
    fresh.learn("XWYZ")
    fresh.learn("XWYP")
    replay = receive(fresh,f,a,pos,expected=pin,contract=contract).receipt
    assert replay.ref==r.ref and fresh.calls==0
    with pytest.raises(Held,match="claim changed"):
        receive(fresh,f,a,pos,expected=new.ingress.subject_ref,contract=contract)
    del s.panels[tuple("XWYP")]
    with pytest.raises(Held,match="observed local test"):
        read()
