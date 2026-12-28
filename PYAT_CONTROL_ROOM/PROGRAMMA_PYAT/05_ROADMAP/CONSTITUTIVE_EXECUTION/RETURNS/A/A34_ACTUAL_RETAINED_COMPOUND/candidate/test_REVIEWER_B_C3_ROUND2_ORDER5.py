"""C3 R1. Run from the immutable flat tree: python3 -B [-O] -m pytest -p no:cacheprovider -q /path/to/this_file.py
Generated evidence only. No external files, no live rights. Red tests require Carbon adjudication.
All assertions use explicit guards. No runtime patching, monkeypatching or protected data.
"""
import ast
from copy import deepcopy
from dataclasses import replace
import gzip
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
import PYAT_N9_N10W_WORLD_SERVICE as n
import PYAT_SEAM_PROPOSED_WIRE_V1 as w
import PYAT_F7_HISTORICAL_CHANGE as f7
import PYAT_CROSSWAVE_FIELD_HISTORY as hist


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def h(value):
    return hashlib.sha256(value.encode()).hexdigest()


WORLD, PLAN, RELEASE = h("synthetic-world"), h("synthetic-plan"), h("synthetic-release")
CREDIT, RESERVE = "OPT_FORMAL_CREDIT_BUFFER", "OPT_HOUSEHOLD_RESERVE_ABSORPTION"
OP, WHO, USER = "TEST_READ", "C3_CONSUMER", "C3_RECIPIENT"
DENIED, HELD, INVALID = n.N9N10WDeniedError, n.N9N10WHoldError, n.N9N10WValidationError
WIRE = (w.WireValidationError, w.WireHoldError, w.WireReverseEdgeError)
BLOCK = (DENIED, HELD, INVALID) + WIRE


def grant(**kw):
    return replace(n.G0bAuthorityRecord("synthetic_grant", "test_owner", USER, WHO,
        (OP,), (WORLD, RELEASE), 2005, 2012, PLAN, 1, "ALLOW"), **kw)


def registry():
    g = n.G0bAuthorityRegistry(frozenset({"test_owner", USER, WHO}))
    g.add_record(grant())
    return g


def validate(g, **kw):
    args = dict(recipient_id=USER, consumer_id=WHO, operation=OP, data_ref=RELEASE,
                query_time=2006, expected_plan_sha256=PLAN)
    return g.validate_use(**{**args, **kw})


@pytest.mark.parametrize("change", [dict(query_time=2013), dict(query_time=2004),
    dict(consumer_id="elsewhere"), dict(operation="other"), dict(data_ref=h("other")),
    dict(expected_plan_sha256=h("wrong")), dict(requested_epoch=2)])
def test_authority_request_mismatch(change):
    g = registry()
    check(validate(g)["disposition"] == "ALLOWED", "fixture refused")
    with pytest.raises(DENIED):
        validate(g, **change)


@pytest.mark.parametrize("issuer", ["untrusted", USER, WHO])
def test_untrusted_or_self_issued(issuer):
    g = n.G0bAuthorityRegistry(frozenset({"test_owner", USER, WHO}))
    g.add_record(grant(issuer_id=issuer))
    with pytest.raises(DENIED):
        validate(g)


def test_deny_epoch_and_release():
    g = registry()
    g.add_record(grant(grant_id="no", decision="DENY"))
    with pytest.raises(DENIED):
        validate(g)
    g.advance_epoch(2)
    g.add_record(grant(grant_id="new", authority_epoch=2))
    check(validate(g)["disposition"] == "ALLOWED", "old denial vetoed active grant")
    g.revoke_data_ref(RELEASE)
    with pytest.raises(DENIED):
        validate(g)


def cut_scope():
    cut = dict(universe="C3U", branch="BHR", world_root=WORLD, edition="C3E",
               as_of=2006, known_at=2007)
    scope = dict(jurisdiction="BHR", window=dict(area="BHR", from_year=2006, through_year=2010),
                 population_ref=h("population"), grain="HOUSEHOLD_STRATUM", valid_from=2006,
                 valid_to=2010, unit="PROBABILITY")
    return cut, scope


def right(obj, use="GRANTED"):
    return dict(holder_id="locus", object_id=obj, use=use, exclude="UNKNOWN", redirect="DENIED",
                sell="DENIED", retain="UNKNOWN", renew="UNKNOWN", duration=365,
                refusal_consequence_ref=h("refusal"), warrant_ref=h("warrant"))


def rule(**kw):
    return replace(n.N9WorldRuleSpec("rule", "D3", "BHR", 2006, 2010, 2006,
        "MATERIAL_OPPORTUNITY", "FACILITATE_OPTION", CREDIT), **kw)


@pytest.fixture
def world(tmp_path):
    store, g = w.TypedWireStore(), registry()
    svc = n.N9WorldService(external_archive_root=tmp_path/"generated", wire_store=store,
        g0b_registry=g, registered_editions={(WORLD, "C3E"):h("edition")})
    pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    fact = svc.register_issued_position(pos)
    cut, scope = cut_scope()
    args = dict(recipient_id=USER, consumer_id=WHO, use_code=OP, plan_sha256=PLAN,
                position_candidate=fact, position_input_for_replay=pos,
                position_jurisdiction_iso3="BHR", cut=cut, scope=scope, relation_domain="D3",
                relation_changer={"c":"C3"}, reproduction_conditions={"r":"C3"},
                rules=(rule(),), rights_by_object={"credit_line":right("credit_line"),
                "household_reserve":right("household_reserve")}, structural_panel_ids=())
    return NS(svc=svc, g=g, store=store, args=args, tmp=tmp_path)


def serve(b, **kw):
    return b.svc.serve_n9(**{**b.args, **kw})


@pytest.mark.parametrize("change", [
    dict(rules=(rule(effective_from=2007),)), dict(rules=(rule(known_from=2008),)),
    dict(rules=(rule(jurisdiction="LBN"),)), dict(position_jurisdiction_iso3="LBN"),
    dict(rules=(rule(effect_kind="PROHIBIT_OPTION", modality="FORMAL_RULE"),)),
    dict(position_candidate=None), dict(structural_year=2008)])
def test_n9_reject_wrong_cut_position_or_proxy(world, change):
    with pytest.raises(HELD):
        serve(world, **change)


def test_unregistered_position(world):
    svc = n.N9WorldService(external_archive_root=world.tmp, wire_store=world.store,
        g0b_registry=world.g, registered_editions={(WORLD, "C3E"):h("edition")})
    with pytest.raises(HELD):
        svc.serve_n9(**world.args)


class GeneratedCold:
    def __init__(self):
        self.reads = 0

    def _live(self):
        self.reads += 1


def generated_runtime():
    # A transparent synthetic warm cache with coherent generated marginals.
    # Counts do not purport to be SRC04 observations or an independent native oracle.
    good, dk, bad = {"1":24,"4":6}, {"4":2}, {"4":8}
    joint = {"1|1":24,"1|4":6,"4|4":8,"98|4":2}
    unary = {"1":24,"4":16}
    oracle = dict(joint_recorded_counts=joint,q103_given_q101_good=good,
        q103_given_q101_dk_or_ref=dk,q103_given_q101_bad=bad,q101_counts={"1":30,"4":8,"98":2},
        q103_counts=unary,joint_physical_missing_rows=0,q2133_within_joint_strain={})
    return NS(release_ref=NS(content_hash=RELEASE), plan_sha256=PLAN, revocation_box={},
              cold_product=GeneratedCold(), _oracle_cache=oracle, _s04_slice_cache={
              n.SRC04_C8_Q_ECON_JOINT:(joint,40), n.SRC04_C8_Q_Q103_GIVEN_GOOD:(good,30),
              n.SRC04_C8_Q_Q103_GIVEN_DK_REF:(dk,2), n.SRC04_C8_Q_Q103_UNARY:(unary,40)})


def empirical(b, runtime=None, q=n.SRC04_C8_Q_Q103_GIVEN_GOOD, **kw):
    spec = n._ADMITTED_SRC04_QUERY_SPECS[q]
    args = dict(wire_store=b.store, g0b_registry=b.g, recipient_id=USER, consumer_id=WHO,
                use_code=OP, query_hash=q, expected_target_ids=tuple(spec["target_ids"]),
                expected_modifier_ids=tuple(spec["modifier_ids"]),
                expected_conditioner_ids=tuple(spec["conditioner_ids"]))
    return n.serve_n10e_conditional_slice(runtime or generated_runtime(), **{**args,**kw})


def join(b, a, e, **kw):
    args = dict(wire_store=b.store, n9_service=b.svc, n9_bundle=a, n10e_bundle=e,
                subject_ref=h("subject"), expected_roster_ref=None, actual_roster_ref=None,
                requested_axes=(), axis_owner_registry=n.LazyAxisOwnerRegistry({}), consumer_id=WHO,
                use_code=OP, plan_sha256=PLAN, policy_ref=h("policy"), authority_epoch=1)
    return n.evaluate_n10w_world_conditioned_decision(**{**args,**kw})


def test_positive_and_missing_parents(world):
    a, e = serve(world), empirical(world)
    d = join(world, a, e)
    check(d.option_statuses[CREDIT] == "FACILITATED", str(d.option_statuses))
    for pair in ((None,e), (a,None)):
        with pytest.raises(HELD):
            join(world, *pair)


@pytest.mark.parametrize("field", ["target", "modifier", "conditioner", "branch", "ballot", "predicate"])
def test_n10e_identity_before_cached_read(world,field):
    rt = generated_runtime()
    q = n.SRC04_C8_Q_ECON_JOINT if field=="target" else n.SRC04_C8_Q_Q103_GIVEN_GOOD
    e = empirical(world,rt,q)
    change = dict(target=dict(expected_target_ids=tuple(reversed(e.n10e_record["target_ids"]))),
                  modifier=dict(expected_modifier_ids=tuple(reversed(e.n10e_record["modifier_ids"]))),
                  conditioner=dict(expected_conditioner_ids=("q101_in_98_99",)),
                  branch=dict(expected_branch_id="other"),ballot=dict(expected_ballot_id="other"),
                  predicate=dict(expected_condition_predicate_hash=h("other")))
    with pytest.raises((HELD,INVALID)):
        empirical(world, rt, q, **change[field])
    check(rt.cold_product.reads == 1, "read after wrong query identity")


def test_n10e_warm_revocation(world):
    rt = generated_runtime()
    empirical(world,rt)
    world.g.revoke_data_ref(RELEASE)
    with pytest.raises(DENIED):
        empirical(world,rt)
    check(rt.cold_product.reads == 1, "served revoked warm slice")


@pytest.mark.parametrize("case", ["revoked", "current_deny", "consumer", "plan", "epoch"])
def test_c3_01_join_rechecks_rights(world,case):
    a,e = serve(world),empirical(world)
    old = join(world,a,e)
    change = {}
    if case=="revoked":
        world.g.revoke_data_ref(RELEASE)
    elif case=="current_deny":
        world.g.add_record(grant(grant_id="stop", decision="DENY"))
    elif case=="consumer":
        change["consumer_id"] = "unissued_consumer"
    elif case=="plan":
        change["plan_sha256"] = h("different_plan")
    else:
        world.g.advance_epoch(2)
    try:
        new = join(world,a,e,**change)
    except BLOCK:
        return
    check(not new.admissible_option_ids, f"{case}: {new.selected_option_id}, same decision={new.decision_ref==old.decision_ref}")


@pytest.mark.parametrize("case", ["oracle", "branch", "ballot", "release"])
def test_c3_02_join_parent_integrity(world,case):
    a,e = serve(world),empirical(world)
    delta = {"oracle":dict(oracle_reconciled=False),"branch":dict(branch_id="missing_branch"),
             "ballot":dict(ballot_id="wrong_ballot"),
             "release":dict(n10e_record={**e.n10e_record,"release_ref":h("other")})}[case]
    try:
        d = join(world,a,replace(e,**delta))
    except BLOCK:
        return
    check(not d.admissible_option_ids, f"{case}: positive on altered N10E parent, selected={d.selected_option_id}")


def test_c3_03_absent_right(world):
    e = empirical(world)
    r = {"credit_line":right("credit_line")}
    explicit = join(world,serve(world,rights_by_object={**r,"household_reserve":right("household_reserve","UNKNOWN")}),e)
    check(explicit.option_statuses[RESERVE]=="UNRESOLVED", "invalid control")
    absent = join(world,serve(world,rights_by_object=r),e)
    check(absent.option_statuses[RESERVE]=="UNRESOLVED", "omitting unknown right yielded "+absent.option_statuses[RESERVE])


@pytest.mark.parametrize("panel,stem", [(34,"mri"),(35,"mro")])
def test_knomad_units_not_flattened(tmp_path,panel,stem):
    f = tmp_path/"metabolic_circulation_r3"/f"wb_knomad_{stem}_knomad_remittances.csv.gz"
    f.parent.mkdir()
    with gzip.open(f,"wt") as out:
        out.write("REF_AREA,TIME_PERIOD,UNIT_MULT,OBS_VALUE\nBHR,2006,0,7\nBHR,2006,6,7\n")
    s = hist.load_guarded_structural_panel_rows(tmp_path,panel,iso3="BHR",year=2006)
    check(s["scale_status"].startswith("SCALE_UNRESOLVED") and
          [x["UNIT_MULT"] for x in s["rows"]]==["0","6"], "lost scale")


def test_e117_countercomplex_smuggling():
    with pytest.raises(hist.ScalarHegemonyBanError):
        hist.evaluate_e117_seven_dimensions({"countercomplexes":{"x":[{"U_eMp":1}]}})


def test_c3_04_no_panel_no_measurement(world):
    a = serve(world)
    p = a.e117_report["dimensions"]["prevalence"]
    check(p["status"]=="UNRESOLVED" or p["evidence"].get("food_import_share_pct_q") is None,
          "no structural panels admitted, but returned "+str(p))


def test_c3_05_disjoint_domain_not_enforcement(world):
    formal = rule(modality="FORMAL_RULE", effect_kind="PROHIBIT_OPTION")
    other = rule(rule_id="other", domain="D1", modality="ACTUAL_ENFORCEMENT", effect_kind="FACILITATE_OPTION")
    with pytest.raises(HELD):
        serve(world, rules=(formal,))
    try:
        served = serve(world, rules=(formal,other))
    except BLOCK:
        return
    check(not served.n9_ref, "unrelated D1 facilitation cleared D3 formal prohibition guard")


def test_c3_06_f6_missing_mass(world):
    # Remove just the uncovered mass from an otherwise intact generated composition.
    bundle = generated_composition()
    del bundle["composition"]["uncovered_target_mass"]
    try:
        a = serve(world,f6_bundle=bundle,f6_source_ids=("source_A","common_B"))
    except BLOCK:
        return
    check(a.f6_composition is None, "uncovered mass deleted from F6 incorporated in served N9 "+a.n9_ref)


def test_c3_07_withdrawal_laundered_by_equal_record(world):
    one, two = generated_composition(), generated_composition("source_C",2)
    a = serve(world, f6_bundle=one, f6_source_ids=("source_A","common_B"))
    b = serve(world, f6_bundle=two, f6_source_ids=("source_C","common_B"))
    world.svc.withdraw_source("source_A")
    with pytest.raises(HELD):
        serve(world,f6_bundle=one,f6_source_ids=("source_A","common_B"))
    try:
        world.svc.assert_n9_active(a.n9_ref)
    except HELD:
        return
    check(False, "earlier source_A stayed active after withdrawal, shared identity="+str(a.n9_ref==b.n9_ref))


def event(i,iso="BHR",dom="availability",date="2005"):
    return f7.N8SDatedInstitutionalEvent("event"+str(i),dom,iso,iso+str(i),"test_group",i,
        date,date,None,"PERSISTENT","CONTINUING_CONTROLLER","fixture",
        ("before",),("after"+str(i),),("test_record",),"measurement rival","test_only")


def test_temporal_domains_and_t1(world):
    cat = world.svc.f7_catalog
    cat.admit_event(event(1))
    cat.admit_event(event(2,dom="control"))
    t1 = dict(world_time="2006",known_at_cut="2006")
    old = cat.query_as_of(**t1)
    check(old["active_controllers_by_domain"]=={"availability":"BHR1","control":"BHR2"}, "domain erased")
    cat.admit_event(event(3,date="2007"))
    check(cat.query_as_of(**t1)==old, "future admission rewrote t1")


def test_c3_08_f7_same_domain_cross_country(world):
    cat = world.svc.f7_catalog
    cat.admit_event(event(1))
    check(serve(world).f7_as_of_resolution["domain_controller"]=="BHR1","bad initial controller")
    cat.admit_event(event(2,iso="LBN",date="2006"))
    got = serve(world).f7_as_of_resolution
    check(got["domain_controller"]=="BHR1", "BHR availability controlled by "+got["domain_controller"])


@pytest.mark.parametrize("axis", ["identity","valid_time","permission","known_at","use_code","subject_ref"])
def test_f8_protected_axes(world,axis):
    e=empirical(world)
    with pytest.raises(HELD):
        n.evaluate_f8_walkback_for_n10w(wire_store=world.store,subject_ref=h("subject"), n10e=e,
           requested_conditioners=("keep",axis),exact_slice_supported=False,
           requested_walkback_to_conditioners=("keep",),walkback_authorized=True)


def test_f8_lesser_grain_needs_authorization(world):
    with pytest.raises(HELD):
        n.evaluate_f8_walkback_for_n10w(wire_store=world.store, subject_ref=h("subject"),n10e=empirical(world),
            requested_conditioners=("keep","detail"),exact_slice_supported=False,
            requested_walkback_to_conditioners=("keep",),walkback_authorized=False)


def test_lazy_and_unknown_empty(world):
    axes = ("burden_time","bearer","stock","relation_tenure","lineage","route_cuts")
    a,e=serve(world),empirical(world)
    outcomes=[]
    for state in ("UNKNOWN","EMPTY"):
        reg=n.LazyAxisOwnerRegistry({k:n.AxisOwnerStateSpec(k,state,ambiguous=k!="route_cuts") for k in axes})
        d=join(world,a,e,requested_axes=("route_cuts",),axis_owner_registry=reg)
        check(reg.read_counts=={k:int(k=="route_cuts") for k in axes}, "eager optional read")
        with pytest.raises(HELD):
            join(world,a,e,requested_axes=("stock",),axis_owner_registry=reg)
        outcomes.append(d.option_statuses[CREDIT])
    check(outcomes==["UNRESOLVED","FACILITATED"],str(outcomes))


def test_reader_changes_and_narration(world):
    e=empirical(world)
    before=join(world,serve(world),e)
    outcomes=[]
    for state in ("DENIED","UNKNOWN"):
        a=serve(world,rights_by_object={**world.args["rights_by_object"],"credit_line":right("credit_line",state)})
        d=join(world,a,e)
        outcomes.append(d.option_statuses[CREDIT])
        check(d.selected_option_id!=before.selected_option_id, "no operative consequence")
    check(outcomes==["PROHIBITED","UNRESOLVED"],str(outcomes))
    with pytest.raises(INVALID):
        n.verify_operative_reader_difference({"narration":"x"},{"narration":"y"})


def persist(b,refs=(WORLD,RELEASE)):
    d=join(b,serve(b),empirical(b))
    store=n.VersionedPYATDecisionStore(b.tmp/"decisions")
    store.persist_evaluation(version_label="t1",bundle=d,wire_store=b.store,g0b_registry=b.g,
        recipient_id=USER,data_refs_to_recheck=refs)
    return d,store


def test_cold_control_and_revocation(world):
    d,st=persist(world)
    warm=st.read_decision(d.decision_ref)
    cold=n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir,decision_ref=d.decision_ref,expected_plan_sha256=PLAN)
    check(cold["returncode"]==0 and cold["envelope"]==warm["envelope"], str(cold)[:250])
    world.g.revoke_data_ref(RELEASE)
    st.save_g0b_registry(world.g)
    for warm_cache in (True,False):
        with pytest.raises(DENIED):
            st.read_decision(d.decision_ref,prefer_warm_cache=warm_cache)
    cold=n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir,decision_ref=d.decision_ref,expected_plan_sha256=PLAN)
    check(cold["returncode"]==2 and "REVOKED" in cold["stderr"],str(cold)[:250])


def test_c3_09_persist_parent_omission(world):
    try:
        d,st=persist(world,(WORLD,))
        world.g.revoke_data_ref(RELEASE)
        st.save_g0b_registry(world.g)
        got=st.read_decision(d.decision_ref)
    except BLOCK:
        return
    check(False, "partially declared recheck set served revoked release on "+got["read_source"])


def test_c3_10_reader_effect_not_bound(world):
    d,st=persist(world)
    old=st.read_decision(d.decision_ref)
    p=st.decisions_dir/(d.decision_ref+".json")
    env=json.loads(p.read_bytes())
    env["reader_outcome"]["selected_option_id"]=RESERVE
    check(old["envelope"]["reader_outcome"]["selected_option_id"]!=RESERVE, "fixture already chose reserve")
    p.write_bytes(w.canonical_wire_bytes(env))
    cold=n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir,decision_ref=d.decision_ref,expected_plan_sha256=PLAN)
    if cold["returncode"]!=0:
        check(cold["returncode"]==2,"unexpected child failure")
        return
    check(cold["envelope"]["reader_outcome"]==old["envelope"]["reader_outcome"],
          "cold accepted substituted option under identical decision digest="+str(cold["decision_canonical_sha256"]==old["decision_canonical_sha256"]))


def test_c3_11_warm_envelope_alias(world):
    d,st=persist(world)
    got=st.read_decision(d.decision_ref)
    got["envelope"]["reader_outcome"]["selected_option_id"]="synthetic_change"
    reread=st.read_decision(d.decision_ref)
    check(reread["envelope"]["reader_outcome"]["selected_option_id"]==d.selected_option_id,
        "editing a returned nested dict changed later warm read without a new event")


def test_c3_12_transitive_parent_invalidation(world):
    d,st=persist(world)
    # The position is an explicit dependency of N9. No direct edge to the decision.
    ref=world.args["position_candidate"].fact_ref.content_hash
    st.invalidate_dependency_and_descendants(ref)
    try:
        st.read_decision(d.decision_ref)
    except BLOCK:
        return
    check(False, "invalidated position -> N9 -> decision remained readable")


def public(b):
    return n.export_public_seam_offer_from_n9_and_alternative(wire_store=b.store,
        n9_bundle=serve(b),public_alternative_option_id=CREDIT,
        public_alternative_status="FACILITATED",domain="D3")[1]


def boundary(b):
    d=join(b,serve(b),empirical(b))
    offer=public(b)
    grant_=w.PreviewAdmissionGrant("synthetic_preview","test_owner",WHO,1,
        w.compute_record_ref("Scope",offer["scope"]),("READ","REPLAY_OFFER"))
    return dict(request=d.request_record, offer=offer, preview_grant=grant_,
                trap=w.InstrumentedReceiverTrap(),store=b.store)


def test_write_rejected_no_effect(world):
    args=boundary(world)
    read=w.evaluate_seam_boundary_request(operation="READ",**args)
    check(read["disposition"]=="ACCEPTED_REPLAY_ONLY","preview fixture not admitted")
    result=w.evaluate_seam_boundary_request(operation="WRITE",**args)
    check(result["disposition"]=="REJECTED" and result["reason_code"]=="ARCHITECTURE_ADMISSION_CLOSED",str(result))
    check(result==w.evaluate_seam_boundary_request(operation="WRITE",**args),"retry drift")
    check(result["effect_count"]==0 and args["trap"].total_effects()==0,"write had effects")


@pytest.mark.parametrize("mutation",["world_root","jurisdiction"])
def test_c3_13_mismatched_preview_request(world,mutation):
    args=boundary(world)
    request=deepcopy(args["request"])
    if mutation=="world_root":
        request["cut"]["world_root"]=h("wrong_world")
    else:
        request["scope"]["jurisdiction"]="LBN"
        request["scope"]["window"]["area"]="LBN"
    try:
        got=w.evaluate_seam_boundary_request(operation="READ",**{**args,"request":request})
    except WIRE:
        return
    check(got["disposition"]!="ACCEPTED_REPLAY_ONLY",mutation+" mismatch admitted as valid preview")


def test_private_direct_and_indirect(world):
    offer=public(world)
    private=world.store.put("Scope",cut_scope()[1],private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(offer,store=world.store)
    check(private==offer["dependencies"][0]["scope_ref"],"invalid direct test")


def test_c3_14_transitive_withheld_hash(world):
    offer=public(world)
    secret=world.store.put("Scope",{**cut_scope()[1],"population_ref":h("withheld")},private_withheld=True)
    wb=world.store.require_typed_ref(offer["payload"]["walkback_ref"],frozenset({"Walkback"}))
    wb["changed_scope_ref"]=secret
    try:
        indirect=world.store.put("Walkback",wb)
        offer["payload"]["walkback_ref"]=indirect
        offer["projection_ref"]=w.compute_record_ref("Alternative",offer["payload"])
        out=w.validate_offer(offer,store=world.store)
        linked=world.store.require_typed_ref(out["payload"]["walkback_ref"],frozenset({"Walkback"}),public_only=True)
    except WIRE:
        return
    check(linked["changed_scope_ref"]!=secret,"public Offer -> Walkback -> withheld Scope hash reachable")


@pytest.mark.parametrize("bad",[[2,4],[1,0],[False,1],[1,2.0],[0,2],[1,-2]])
def test_malformed_rational(bad):
    with pytest.raises(WIRE):
        w.require_canonical_q(bad,"mass")


@pytest.mark.parametrize("mutation",["extra","mutate","edition","missing_residual","D9"])
def test_root_and_edition(world,mutation):
    offer=public(world)
    if mutation=="extra":
        offer["root_lock"]["new_key"]=h("bad")
    elif mutation=="mutate":
        offer["root_lock"]["contracts_sha256"]=h("bad")
    elif mutation=="edition":
        offer["cut"]["edition"]="INTEGRAL_1"
    elif mutation=="D9":
        offer["kind"]="D9"
    else:
        offer["open_conditions"].pop()
    with pytest.raises(WIRE):
        w.validate_offer(offer,store=world.store)


@pytest.mark.parametrize("leaf",[{"U_EmP":1},{"Subalternity_Score":1},{"HeGeMoNy_InDeX":1},
    {"IMPERIAL_PRESSURE_FLOAT":0},{"authority_claim":"hEgEmOnY"},{"x":"FIELD_SPECIFIC_CAPITAL"},
    {"x":"AC-01_synthetic"},{"x":"H-CE1_Synthetic"},{"forms":{}},{"x":0.5}])
def test_deep_prohibited_values(leaf):
    with pytest.raises(WIRE):
        w.canonical_wire_bytes({"outer":[{"a":[{"inner":leaf}]}]})


def d8_template(b):
    off=public(b)
    req={k:h(k) for k in ("axis_ref","frame_ref","risk_set_spec_ref","route_spec_ref",
                          "measure_ref","coarsening_policy_ref","eligibility_policy_ref")}
    req["unit"]="PROBABILITY"
    off.update(domain="D8",open_conditions=sorted(w.MANDATORY_DOMAIN_OPEN_CONDITIONS["D8"]),
               kind="D8_REQUEST",payload=req,projection_ref=w.compute_record_ref("D8Request",req))
    return off


def test_d8_request_and_release_custody(world):
    off=d8_template(world)
    w.validate_offer(off,store=world.store)
    release={k:h(k) for k in ("custodian_release_ref","stratum_ref","denominator_ref",
                              "missingness_policy_ref","disclosure_proof_ref")}
    release.update(request_ref=off["projection_ref"],cells=[dict(category_id="generated",mass=[3,4],uncertainty_ref=h("u"))])
    off.update(kind="D8_RELEASE",payload=release,projection_ref=w.compute_record_ref("D8Release",release))
    with pytest.raises(WIRE):
        w.validate_offer(off,store=world.store)
    with pytest.raises(WIRE):
        world.store.put("Offer",off)


def test_chamber_controls(world):
    out=w.run_audithook_chamber_isolation_twin_test(allowed_public_offer=public(world),
        twin_a_private_secret={"x":1,"absent":False}, twin_b_private_secret={"x":2,"absent":True},
        candidate_cwd=str(Path(w.__file__).parent))
    check(out["byte_identical_across_protected_swap"] and out["audithook_open_blocked"]
          and out["audithook_import_sqlite3_blocked"],str(out))


def slot(tag,account,amount,locus="L1",status="COMPETING"):
    return dict(id=tag,locus_id=locus,account_id=account,site_id="S",start=0,end=amount,amount=[amount,1],
        unit="MINUTES",exclusivity_id=locus,gate_ref=h("gate"),substitute_refs=[],status=status)


def pair(b):
    def adult(locus):
        witness=dict(feasible_joint_warranted=True,marginal_multiplication_used=False,
                     pairwise_stitching_used=False,unasked_completed=False)
        a=w.validate_entrance(dict(locus_id=locus,basis="MODELED_JOINT",support_ref=h("support"+locus),
            route_ref=h("route"),coexposure_ref=h("co"),availability_ref=h("available"),
            history_refs=[h("story"+locus)],constraint_refs=[h("constraint")]),support_witness=witness)
        return b.store.put("Entrance",a)
    return dict(id="pair",left_ref=adult("L1"),right_ref=adult("L2"),pairing_basis="MODELED_LINK",
        pairing_warrant_ref=h("modeled"),common_refs=[h("common")],binding_refs=[h("binding")],
        slots=[slot("A","account",90),slot("B","account",60),slot("C","other",30,"L2","PROPOSED")],
        link_history_refs=[h("link")],residual_refs=[h("30")])


def test_law13_explicit_account_and_eligible_capacity(world):
    rec=pair(world)
    caps={"account":[120,1],"other":[30,1]}
    w.validate_pair(rec,store=world.store,exclusive_account_caps=caps,uncovered_residuals_by_account={"account":[30,1]})
    for status in ("PROPOSED","COMPETING"):
        rec["slots"][2]["status"]=status
        with pytest.raises(WIRE):
            w.validate_pair(rec,store=world.store,exclusive_account_caps=caps,uncovered_residuals_by_account={"account":[0,1]})
    # Explicitly reassigned capacity, independent of the first locus, closes a 30-minute gap.
    rec["slots"][1]=slot("B","account",30)
    rec["residual_refs"]=[]
    w.validate_pair(rec,store=world.store,exclusive_account_caps=caps,uncovered_residuals_by_account={})


def test_c3_15_pair_cannot_upgrade_model_to_observation(world):
    rec=pair(world)
    rec["pairing_basis"]="OBSERVED_LINK"
    try:
        got=w.validate_pair(rec,store=world.store,exclusive_account_caps={"account":[120,1]},
                            uncovered_residuals_by_account={"account":[30,1]})
    except WIRE:
        return
    check(got["pairing_basis"]!="OBSERVED_LINK","two modeled adults accepted as observed pair with unchanged modeled warrant")


def infant(b,lag=1,channel="nutrition"):
    coupling=b.store.put("Coupling",dict(source_event_ref=h("event"),channel_id=channel,
        interval_ref=h("time"),lag=lag,bound_ref=h("bound"),warrant_ref=h("warrant")))
    return dict(id="ctx",locus_id="L3",clock_ref=h("clock"),
        envelope=[[1,1],[3,2],[2,1],[1,3]],coupling_refs=[coupling],
        need_refs=[],access_refs=[],provision_refs=[],other_refs=[],open_refs=[])


def test_infant_lag_and_context_separation(world):
    first=infant(world)
    stable=w.canonical_wire_bytes(w.validate_initial_context(first,store=world.store))
    for stance in ("a","b"):
        # Different private adult history in the same store, unchanged somatic inputs.
        world.store.put("Scope",{**cut_scope()[1],"population_ref":h(stance)},private_withheld=True)
        check(stable==w.canonical_wire_bytes(w.validate_initial_context(infant(world),store=world.store)),
              "unrelated private record affected infant")
    check(stable!=w.canonical_wire_bytes(infant(world,2)),"actual somatic lag vanished")
    with pytest.raises(WIRE):
        infant(world,-1)
    with pytest.raises(WIRE):
        infant(world,channel="parental_stance")
    with pytest.raises(WIRE):
        w.validate_initial_context({**first,"forms":{"parent":1}},store=world.store)


def test_c3_16_infant_parent_memory(world):
    try:
        ctx=infant(world,channel="parental_memory")
        w.validate_initial_context(ctx,store=world.store)
    except WIRE:
        return
    check(False,"non-somatic parental_memory passed coupling and InitialContext")


def test_c3_17_credit_inhibition_is_operative(world):
    e=empirical(world)
    inhibited=rule(modality="ACTUAL_ENFORCEMENT",effect_kind="INHIBIT_OPTION")
    d=join(world,serve(world,rules=(inhibited,)),e)
    check(d.option_statuses[CREDIT]=="INHIBITED","explicit credit inhibition returned "+d.option_statuses[CREDIT])


def generated_composition(first="source_A",numerator=7):
    from fractions import Fraction
    from PYAT_F6_CROSS_SOURCE_COMPOSITION import F6SourceContribution, compose_f6_heterogeneous_sources
    from rawlsing_next.pre553_s04_observed_research import _read, receive_s04_i03_research
    from rawlsing_next.tests import test_pre553_empirical_query as q
    def one(tag,positive,prop):
        rows=[{"id":tag+str(i),"responses":{"X":int(i<positive)}} for i in range(10)]
        src=q._build_source(tag,rows,question_namespace=tag+"-Q")
        authority=q._query_authority(tag)
        predicate=q._branch_predicate(src,authority,tag="all")
        query=q._query(src,authority,predicate,("X",),tag="u")
        obs=receive_s04_i03_research(query=query,execution=q._run(src,authority,predicate,query))
        m=_read(obs)
        return F6SourceContribution(source_id=tag,survey=tag,proposition_name=prop,
            release_ref=n.ExactRef(**m["release_ref"]),source_universe_ref=n.ExactRef(**m["universe_ref"]),
            target_population="test",territory_iso3="BHR",period="2006",unit="PROBABILITY",
            frame_description="synthetic",eligible_raw_n=10,event_raw_n=positive,correspondence_warrant="generated",
            s04_observation=obs,s04_positive_cell="1")
    c=compose_f6_heterogeneous_sources(one(first,numerator,"A"),one("common_B",6,"B"),
            target_construct="pair",common_target_population="test",common_territory_iso3="BHR",
            common_period="2006",common_unit="PROBABILITY",common_target_warrant="generated",
            covered_subprobability=Fraction(3,4),stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL")
    check(c["uncovered_target_mass"]=={"numerator":1,"denominator":4} and c["identification_bounds"],"bad generated F6")
    return dict(common_territory_iso3="BHR",composition=c)


def test_c3_18_covered_bounds_bind_n9(world):
    one,two=generated_composition(),generated_composition("source_C",2)
    check(one["composition"]["identification_bounds"]!=two["composition"]["identification_bounds"],"control bounds must differ")
    a=serve(world,f6_bundle=one,f6_source_ids=("source_A","common_B"))
    b=serve(world,f6_bundle=two,f6_source_ids=("source_C","common_B"))
    check(a.n9_ref!=b.n9_ref,"different sealed S04 sources and identified bounds gave one N9 ref "+a.n9_ref)


def test_cross_jurisdiction_parent(world):
    a,e=serve(world),empirical(world)
    try:
        d=join(world,a,replace(e, jurisdiction_iso3="LBN"))
    except (HELD,DENIED,INVALID):
        return
    check(not d.admissible_option_ids,"cross-jurisdiction parent admitted")


def test_bound_decision_after_world_withdrawal(world):
    a=serve(world,f6_bundle=generated_composition(),f6_source_ids=("source_A","common_B"))
    e=empirical(world)
    join(world,a,e)
    world.svc.withdraw_source("source_A")
    with pytest.raises(HELD):
        join(world,a,e)


def test_no_private_n10e_parent(world):
    e=empirical(world)
    # N10E contains a private conditional. Explicitly classify it withheld in this store.
    world.store.put("N10E",e.n10e_record,private_withheld=True)
    off=d8_template(world)
    off["payload"]["axis_ref"]=e.n10e_ref
    off["projection_ref"]=w.compute_record_ref("D8Request",off["payload"])
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(off,store=world.store)


def test_same_t1_preserved_on_future_event(world):
    a,e=serve(world),empirical(world)
    before=join(world,a,e)
    world.svc.f7_catalog.admit_event(event(1,date="2009"))
    after=join(world,serve(world),e)
    check(before.decision_ref==after.decision_ref,"t2 changed earlier cut")


def test_forced_assignment_and_invalid_pair_rejected(world):
    rec=pair(world)
    with pytest.raises(WIRE):
        w.validate_pair({**rec,"compulsory_maternal_assignment":True},store=world.store)
    with pytest.raises(WIRE):
        w.validate_pair({**rec,"right_ref":rec["left_ref"]},store=world.store)
    with pytest.raises(WIRE):
        w.validate_pair({**rec,"residual_refs":[]},store=world.store,
                        exclusive_account_caps={"account":[120,1]})


def test_c3_19_law13_mixed_units(world):
    rec=pair(world)
    rec["slots"][1].update(amount=[1,1],unit="HOURS")
    rec["residual_refs"]=[]
    try:
        w.validate_pair(rec,store=world.store,exclusive_account_caps={"account":[120,1]},
                        uncovered_residuals_by_account={})
    except WIRE:
        return
    check(False,"90 MINUTES + 1 HOURS admitted in 120-minute account with no residual")


def test_c3_20_special_97_can_never_be_reported_as_zero_if_observed(world):
    # Generated warm slice only. If the admitted release forbids this support, refusal is equally valid.
    rt=generated_runtime()
    q=n.SRC04_C8_Q_Q103_GIVEN_GOOD
    for qid,old,new in ((q,"1","97"),(n.SRC04_C8_Q_ECON_JOINT,"1|1","1|97"),
                        (n.SRC04_C8_Q_Q103_UNARY,"1","97")):
        counts=rt._s04_slice_cache[qid][0]
        counts[old]-=1
        counts[new]=1
    try:
        e=empirical(world,rt,q)
    except BLOCK:
        return
    check(e.cell_counts["97"]==1,"bad generated slice")
    check(e.negative_state_counts["REAL_ZERO_CODE_97_NOT_CLEAR"]!=0,
          "generated q103 has one 97 while negative-state ledger and unsupported_refs encode zero")


def test_c3_21_version_label_is_immutable(world):
    before,st=persist(world)
    path=st.decisions_dir/"by_version__t1.json"
    old=path.read_bytes()
    later=join(world,serve(world),empirical(world,q=n.SRC04_C8_Q_Q103_GIVEN_DK_REF))
    check(later.decision_ref!=before.decision_ref,"need distinct version")
    try:
        st.persist_evaluation(version_label="t1",bundle=later,wire_store=world.store,
            g0b_registry=world.g,recipient_id=USER,data_refs_to_recheck=(WORLD,RELEASE))
    except BLOCK:
        pass
    check(path.read_bytes()==old,"a second decision rebound t1 to a different decision digest")


def test_no_legacy_couplings_and_pure_order5_sources():
    forbidden={"um_sorok_organism_r3","um_sorok_organism","sorok_owner_dependency","c175_material_world_preview",
        "authored_world_handoff","construct_parent","researchledger","temporal_method_candidate"}
    for f in ("PYAT_C1_CONVERGENCE_GATE","PYAT_N9_N10W_WORLD_SERVICE","PYAT_SEAM_PROPOSED_WIRE_V1"):
        tree=ast.parse(Path(n.__file__).with_name(f+".py").read_bytes())
        for item in ast.walk(tree):
            check(not isinstance(item,(ast.Assert,ast.Div)),f+" assertion or division")
            check(not (isinstance(item,ast.Constant) and type(item.value) is float), f+" float")
            if isinstance(item,(ast.Import,ast.ImportFrom)):
                names=[a.name for a in item.names]+[getattr(item,"module","") or ""]
                check(not any(set(name.lower().split(".")) & forbidden for name in names),f+" coupled import")
            if isinstance(item,ast.Subscript) and isinstance(item.value,ast.Name) and item.value.id=="person":
                check(getattr(item.slice,"value",None)!="forms",f+" forms sidecar")
            if isinstance(item,ast.Call):
                called=getattr(item.func,"id",getattr(item.func,"attr",""))
                check(called.lower() not in forbidden,f+" coupled call")


def test_ordered_conditioner_digest_and_equal_count(world):
    e=empirical(world)
    # The admitted queries have at most one conditioner. Check the wire's ordered two-axis identity separately.
    a=w.validate_n10e({**e.n10e_record,"conditioner_ids":["one","two"]})
    b=w.validate_n10e({**e.n10e_record,"conditioner_ids":["two","one"]})
    check(w.compute_record_ref("N10E",a)!=w.compute_record_ref("N10E",b),"condition order dropped at fixed support")
    alt=generated_runtime()
    with pytest.raises(INVALID):
        empirical(world,alt,expected_conditioner_ids=("equal_count_wrong_condition",))
    check(alt.cold_product.reads==0,"equal-count identity checked too late")


def test_negative_partition_generated(world):
    rt=generated_runtime()
    rt._oracle_cache["q101_counts"].update({"98":1,"99":1,"None":1})
    rt._oracle_cache["joint_physical_missing_rows"]=1
    rows=rt._oracle_cache["joint_recorded_counts"]
    rows.update({"98|4":1,"99|4":1})
    e=empirical(world,rt)
    neg=e.negative_state_counts
    check([neg["REAL_ZERO_CODE_97_NOT_CLEAR"],neg["DK_CODE_98_Q101"],neg["REFUSAL_CODE_99_Q101"],
           neg["PHYSICAL_MISSING_Q101"]]==[0,1,1,1],"collapsed generated response states")


def test_operative_distribution_counterfactual(world):
    a=serve(world)
    x=join(world,a,empirical(world))
    y=join(world,a,empirical(world,q=n.SRC04_C8_Q_Q103_GIVEN_DK_REF))
    check(x.n9_ref==y.n9_ref and x.n10e_ref!=y.n10e_ref,"counterfactual isolation failed")
    check(x.next_discriminating_query!=y.next_discriminating_query and x.option_statuses!=y.option_statuses,
          "empirical branch affected no downstream question")

