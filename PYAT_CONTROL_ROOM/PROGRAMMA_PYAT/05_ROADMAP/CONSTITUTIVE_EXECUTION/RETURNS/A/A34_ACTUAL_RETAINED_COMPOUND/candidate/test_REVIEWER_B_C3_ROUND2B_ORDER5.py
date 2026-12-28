"""Independent C3 Round 2b. Run from flat R2 via python3 -B [-O] -m pytest -p no:cacheprovider -q /path/to/this_module.py.
Uses the unmodified R1 fixture module shipped in R2. Synthetic inputs and temporary files only.
Tests check consequences and scoped refusals. Synthetic grants only. No real respondents or runtime edits.
"""
from copy import deepcopy
from dataclasses import replace
import json
import pytest

import test_REVIEWER_B_C3_ROUND2_ORDER5 as r

world = r.world
n, w, h = r.n, r.w, r.h
BLOCK = r.BLOCK


def check(ok, why):
    if not ok:
        raise AssertionError(why)


def expect_hold(fn, message):
    try:
        result=fn()
    except BLOCK:
        return
    if hasattr(result, "admissible_option_ids") and not result.admissible_option_ids:
        return
    if isinstance(result,dict) and result.get("disposition") in {"HELD","DENIED","REJECTED"}:
        return
    answer=getattr(result,"selected_option_id",None)
    if isinstance(result,dict):
        answer=result.get("disposition",result.get("read_source"))
    raise AssertionError(message+("" if answer is None else " -> "+str(answer)))


def case(b):
    a,e=r.serve(b),r.empirical(b)
    d=r.join(b,a,e)
    check(d.selected_option_id==r.CREDIT,"bad positive control")
    return a,e,d


@pytest.mark.parametrize("change",["right","rule_domain","rule_time","negative_count","minority","denom",
                 "predicate","consumer","plan","refusal_epoch","release_revoked","branch","ballot"])
def test_repaired_parent_guards(world,change):
    a,e,_=case(world)
    kw={}
    if change=="right":
        a=replace(a,rights_by_object={"credit_line":r.right("credit_line","DENIED")})
    if change=="rule_domain":
        a=replace(a,active_rules=(r.rule(domain="D2"),))
    if change=="rule_time":
        a=replace(a,active_rules=(r.rule(known_from=2008),))
    if change=="negative_count":
        e=replace(e,negative_state_counts={**e.negative_state_counts,"DK_CODE_98_Q101":777})
    if change=="minority":
        e=replace(e,minority_branches={})
    if change=="denom":
        e=replace(e,denominator_count=e.denominator_count+1)
    if change=="predicate":
        e=replace(e,condition_predicate_hash=h("wrong"))
    if change=="consumer":
        kw["consumer_id"]="other"
    if change=="plan":
        kw["plan_sha256"]=h("other")
    if change=="refusal_epoch":
        world.g.advance_epoch(2)
        world.g.add_record(r.grant(authority_epoch=2,decision="DENY"))
        kw["authority_epoch"]=2
    if change=="release_revoked":
        world.g.revoke_data_ref(r.RELEASE)
    if change=="branch":
        e=replace(e,branch_id="other")
    if change=="ballot":
        e=replace(e,ballot_id="other")
    expect_hold(lambda:r.join(world,a,e,**kw),"parent drift admitted "+change)


def test_b01_enforcement_requirement_in_parent_identity(world):
    a,e,_=case(world)
    changed=replace(a.active_rules[0],requires_actual_enforcement=True)
    with pytest.raises(r.HELD):
        r.serve(world,rules=(changed,))
    expect_hold(lambda:r.join(world,replace(a,active_rules=(changed,)),e),
                "fresh N9 requires an enforcement witness but retained N9 accepts same rule without it")


def test_b02_e117_unresolved_count_is_bound(world):
    a,e,d=case(world)
    report=deepcopy(a.e117_report)
    report["unresolved_count"]+=1
    try:
        after=r.join(world,replace(a,e117_report=report),e)
    except BLOCK:
        return
    check(after.decision_ref==d.decision_ref,
          "changed E117 count changed decision under same N9 and N10E refs: "+str((d.decision_ref,after.decision_ref)))


@pytest.mark.parametrize("key",["target_ids","conditioner_ids","modifier_ids","query_ref"])
def test_b03_unissued_query_coordinates(world,key):
    a,e,_=case(world)
    rec=deepcopy(e.n10e_record)
    rec[key]={"target_ids":["q101"],"conditioner_ids":["q101_in_98_99"],
              "modifier_ids":["MEASURE_RAW","STATES_SUBSTANTIVE_ONLY","SUBGROUP_COEXPOSED"],"query_ref":h("unknown-query")}[key]
    # The formal record and its digest agree, but the original question does not.
    try:
        ref=world.store.put("N10E",rec)
        changed=replace(e,n10e_record=rec,n10e_ref=ref)
    except BLOCK:
        return
    check(ref!=e.n10e_ref,"mutation did not change record")
    expect_hold(lambda:r.join(world,a,changed),"unissued "+key+" with unchanged support")


@pytest.mark.parametrize("effect",["INHIBIT_OPTION","PROHIBIT_OPTION","FACILITATE_OPTION"])
def test_exact_enforcement_and_unmatched_controls(world,effect):
    formal=r.rule(modality="FORMAL_RULE",effect_kind=effect)
    enforce=replace(formal,rule_id="act",modality="ACTUAL_ENFORCEMENT")
    for wrong in [replace(enforce,domain="D2"),replace(enforce,target_option_id=r.RESERVE),
                  replace(enforce,effect_kind="OTHER"),replace(enforce,known_from=2008)]:
        with pytest.raises(BLOCK):
            r.serve(world,rules=(formal,wrong))
    ok=r.serve(world,rules=(formal,enforce))
    got=r.join(world,ok,r.empirical(world))
    check(got.option_statuses[r.CREDIT]=={"INHIBIT_OPTION":"INHIBITED","PROHIBIT_OPTION":"PROHIBITED",
          "FACILITATE_OPTION":"FACILITATED"}[effect],"supported rule lost its effect")


def test_b04_hypothetical_does_not_satisfy_formal(world):
    formal=r.rule(modality="FORMAL_RULE",effect_kind="INHIBIT_OPTION")
    proxy=replace(formal,rule_id="hyp",modality="HYPOTHETICAL_SCENARIO")
    with pytest.raises(r.HELD):
        r.serve(world,rules=(formal,proxy))


def test_b05_f6_native_source_keys_survive_omitted_hint(world):
    f=r.generated_composition()
    check(f["composition"]["left_source"]["source_id"]=="source_A","missing source control")
    world.svc.withdraw_source("source_A")
    with pytest.raises(r.HELD):
        r.serve(world,f6_bundle=f,f6_source_ids=("source_A","common_B"))
    expect_hold(lambda:r.serve(world,f6_bundle=f),
        "withdrawn left_source re-entered N9 when optional duplicate source list was omitted")


def test_b06_f6_withdrawal_before_join(world):
    f=r.generated_composition()
    a=r.serve(world,f6_bundle=f)
    e=r.empirical(world)
    before=r.join(world,a,e)
    check(before.admissible_option_ids,"no positive control")
    world.svc.withdraw_source("common_B")
    expect_hold(lambda:r.join(world,a,e),"withdrawn right_source retained in a cached N9")


@pytest.mark.parametrize("which",["territory","state","bounds"])
def test_b07_f6_inner_scope_and_bounds(world,which):
    f=r.generated_composition()
    r.serve(world,f6_bundle=f)
    bad=deepcopy(f)
    c=bad["composition"]
    if which=="territory":
        c["requested_common_target"]["territory_iso3"]="LBN"
    elif which=="state":
        c["state"]="HELD_UNMAPPED_COORDINATES"
    else:
        bound=c["identification_bounds"]["whole_target_B_GIVEN_A_including_uncovered_mass"]
        bound["lower"],bound["upper"]=bound["upper"],bound["lower"]
        check(bound["lower"]!=bound["upper"],"degenerate fixture")
    try:
        a=r.serve(world,f6_bundle=bad)
    except BLOCK:
        return
    check(a.f6_composition is None,"N9 incorporated inconsistent F6 "+which+" with conserved coverage")


@pytest.mark.parametrize("a,b",[(2,3),(1,4),(0,3)])
def test_f6_inconsistent_coverage_refused(world,a,b):
    f=r.generated_composition()
    f["composition"]["uncovered_target_mass"]={"numerator":a,"denominator":b}
    if (a,b)==(1,4):
        check(r.serve(world,f6_bundle=f).f6_composition is not None,"legitimate mass refused")
    else:
        with pytest.raises(BLOCK):
            r.serve(world,f6_bundle=f)


def test_f7_two_countries_two_domains_and_two_times(world):
    cat=world.svc.f7_catalog
    cat.admit_event(r.event(1))
    cat.admit_event(r.event(2,iso="LBN"))
    cat.admit_event(r.event(3,dom="burden"))
    t1=dict(world_time="2006",known_at_cut="2006",territory_iso3="BHR")
    now=cat.query_as_of(**t1)
    check(now["active_controllers_by_domain"]=={"availability":"BHR1","burden":"BHR3"},"scope mixed")
    cat.admit_event(replace(r.event(4,date="2006"),known_at_time="2007"))
    check(cat.query_as_of(**t1)==now,"retrospective knowledge leak")
    check(cat.query_as_of(**{**t1,"known_at_cut":"2007"})["active_controllers_by_domain"]["availability"]=="BHR4","missing later evidence")
    check(cat.query_as_of(**{**t1,"territory_iso3":"LBN"})["active_controllers_by_domain"]=={"availability":"LBN2"},"lost LBN")


def cold_read(st,d):
    return n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir,decision_ref=d.decision_ref,
                                                expected_plan_sha256=r.PLAN)


def open_readers(st,d):
    live=[]
    for warm in (True,False):
        try:
            val=st.read_decision(d.decision_ref,prefer_warm_cache=warm)
        except BLOCK:
            continue
        live.append(val["read_source"])
    if cold_read(st,d)["returncode"]==0:
        live.append("child")
    return live


@pytest.mark.parametrize("key",["active_rule","component","support","risk_set","branch","measure","uncertainty",
                               "position","query","release","n9","n10e","unrelated"])
def test_b08_persisted_parent_closure(world,key):
    a,e,base=case(world)
    d,st=r.persist(world)
    check(d.decision_ref==base.decision_ref,"nonrepeatable fixture")
    rec=e.n10e_record
    roots={"active_rule":a.n9_record["rule_refs"][0],"component":a.n9_record["components"][0],
           "support":rec["support_ref"],"risk_set":rec["risk_set_ref"],"branch":rec["branch_refs"][0],
           "measure":rec["measure_ref"],"uncertainty":rec["uncertainty_ref"],
           "position":a.n9_record["position_ref"],"query":rec["query_ref"],"release":r.RELEASE,
           "n9":a.n9_ref,"n10e":e.n10e_ref,"unrelated":h("no_dependency")}
    check(roots["active_rule"] in d.decision_record["alternatives"][0]["condition_refs"],"wrong rule")
    check(roots["branch"]==d.decision_record["alternatives"][0]["branch_ref"],"wrong branch")
    st.read_decision(d.decision_ref)
    invalid=st.invalidate_dependency_and_descendants(roots[key])
    revoked=d.decision_ref in invalid["transitive_invalidated_refs"]
    live=open_readers(st,d)
    if key=="unrelated":
        check(not revoked and len(live)==3,"unrelated invalidation poisoned decision")
    else:
        check(revoked and not live,f"{key} invalidated, decision revoked={revoked}, still served by {live}")


@pytest.mark.parametrize("field,value",[("known_at",2005),("as_of",2008),("consumer_id","OTHER_READER")])
def test_b09_cold_envelope_request_consistency(world,field,value):
    d,st=r.persist(world)
    path=st.decisions_dir.joinpath(d.decision_ref+".json")
    env=json.loads(path.read_bytes())
    original=env[field]
    check(original!=value,"unchanged fixture")
    env[field]=value
    path.write_bytes(w.canonical_wire_bytes(env))
    answer=cold_read(st,d)
    check(answer["returncode"]!=0 or answer["envelope"][field]==original,
          f"cold read returned altered {field}={value} under unchanged decision")


@pytest.mark.parametrize("omit",[False,True])
def test_b10_decision_requires_walkback_even_if_envelope_omits(world,omit):
    d,st=r.persist(world)
    check(d.decision_record["alternatives"][0]["walkback_ref"]==d.walkback_ref,"missing positive walkback")
    path=st.cas_dir.joinpath(f"Walkback__{d.walkback_ref}.json")
    wb=json.loads(path.read_bytes())
    wb["loss_ref"]=h("different_loss")
    path.write_bytes(w.canonical_wire_bytes(wb))
    if omit:
        path=st.decisions_dir.joinpath(d.decision_ref+".json")
        env=json.loads(path.read_bytes())
        env.pop("walkback_ref")
        path.write_bytes(w.canonical_wire_bytes(env))
    answer=cold_read(st,d)
    check(answer["returncode"]!=0,"corrupt required Walkback reopens when envelope pointer is omitted")


def test_b11_invalidation_before_edges_registered(world):
    a,e,d=case(world)
    st=n.VersionedPYATDecisionStore(world.tmp.joinpath("decisions"))
    root=e.n10e_record["query_ref"]
    st.invalidate_dependency_and_descendants(root)
    try:
        st.persist_evaluation(version_label="t1",bundle=d,wire_store=world.store,g0b_registry=world.g,
            recipient_id=r.USER,data_refs_to_recheck=(r.WORLD,r.RELEASE))
    except BLOCK:
        return
    live=open_readers(st,d)
    check(not live,"stale query persisted after invalidation and served by "+str(live))


def chain(b):
    args=r.boundary(b)
    off=args["offer"]
    private={**r.cut_scope()[1],"population_ref":h("sealed")}
    leaf=b.store.put("Scope",private)
    mid=b.store.put("Scope",{**r.cut_scope()[1],"population_ref":leaf})
    wb=b.store.require_typed_ref(off["payload"]["walkback_ref"],frozenset({"Walkback"}))
    link=b.store.put("Walkback",{**wb,"changed_scope_ref":mid})
    off["payload"]["walkback_ref"]=link
    off["projection_ref"]=w.compute_record_ref("Alternative",off["payload"])
    w.validate_offer(off,store=b.store)
    check(leaf==b.store.put("Scope",private,private_withheld=True),"classification changed content ID")
    return args,link


@pytest.mark.parametrize("via",["offer","typed","boundary","without_store"])
def test_b12_late_withholding_three_hops(world,via):
    args,link=chain(world)
    if via=="offer":
        fn=lambda:w.validate_offer(args["offer"],store=world.store)
    elif via=="typed":
        fn=lambda:world.store.require_typed_ref(link,frozenset({"Walkback"}),public_only=True)
    else:
        if via=="without_store":
            args.pop("store")
        fn=lambda:w.evaluate_seam_boundary_request(operation="READ",**args)
    expect_hold(fn,"fresh public admission despite withheld hash three hops down "+via)
    check(args["trap"].total_effects()==0,"receiver effects")


@pytest.mark.parametrize("amounts",[
    (("HOURS",[3,2]),("DAYS",[1,24])),
    (("DAYS",[1,16]),("MINUTES",[60,1])),
    (("MINUTES",[90,1]),("HOURS",[1,1]))])
def test_mixed_units_exact_account(world,amounts):
    pair=r.pair(world)
    for sl,(unit,amount) in zip(pair["slots"],amounts):
        sl.update(unit=unit,amount=amount)
    def call(shortfall):
        return w.validate_pair(pair,store=world.store,exclusive_account_caps={"account":[120,1],"other":[30,1]},
                               uncovered_residuals_by_account={"account":shortfall})
    call([30,1])
    for bad in ([0,1],[29,1],[31,1],[1,2]):
        expect_hold(lambda:call(bad),"wrong residual allowed "+str(bad))


def test_b13_observed_link_with_unrelated_public_evidence(world):
    pair=r.pair(world)
    witness=dict(same_respondent=True,same_survey_wave_instrument_route_ballot=True,
                 actual_coexposure_verified=True,unasked_completed=False,negative_states_distinct=True)
    for key in ("left_ref","right_ref"):
        ent=world.store.require_typed_ref(pair[key],frozenset({"Entrance"}))
        observed=w.validate_entrance({**ent,"basis":"OBSERVED_COHERENT"},support_witness=witness)
        pair[key]=world.store.put("Entrance",observed)
    credit=r.serve(world,rules=(r.rule(modality="PUBLIC_RECORD"),)).n9_record["evidence"][0]
    check(credit["modality"]=="PUBLIC_RECORD","irrelevant credit fixture missing")
    check(all(pair[k] not in str(credit) for k in ("left_ref","right_ref")),"warrant fixture references pair")
    pair.update(pairing_basis="OBSERVED_LINK",pairing_warrant_ref=world.store.put("Evidence",credit))
    expect_hold(lambda:w.validate_pair(pair,store=world.store,exclusive_account_caps={"account":[120,1]},
                 uncovered_residuals_by_account={"account":[30,1]}),"credit rule alone warrants two-locus observation")


def test_closed_write_and_read_control(world):
    args=r.boundary(world)
    read=w.evaluate_seam_boundary_request(operation="READ",**args)
    check(read["disposition"]=="ACCEPTED_REPLAY_ONLY","preview control failed")
    denied=w.evaluate_seam_boundary_request(operation="WRITE",**args)
    check(denied["disposition"]=="REJECTED" and denied["effect_count"]==args["trap"].total_effects()==0,
          "closed admission had effects")

