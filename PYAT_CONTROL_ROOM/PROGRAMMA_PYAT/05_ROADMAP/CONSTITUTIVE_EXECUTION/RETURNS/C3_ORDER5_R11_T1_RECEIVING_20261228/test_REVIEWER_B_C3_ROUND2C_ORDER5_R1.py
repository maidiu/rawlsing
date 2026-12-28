"""Round 2c review only. Run outside R3 with the immutable R3 root on PYTHONPATH.
Every failed expectation requires review. No production file or external carrier is used.
"""
from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import pytest
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b

r, w, n, h, world = b.r, b.w, b.n, b.h, b.world
check = b.check
BLOCK = b.BLOCK
ref = w.compute_record_ref
trace = {}

@pytest.fixture(autouse=True)
def log_witness(request):
    trace.clear()
    yield
    if os.environ.get("C3_REPORT"):
        with open(os.environ["C3_REPORT"]+".witness.jsonl","a") as out:
            print(json.dumps(dict(node=request.node.name, evidence=trace),sort_keys=True),file=out)

def stop(fn,desc):
    try:
        x=fn()
    except BLOCK as exc:
        trace["held"]=str(exc)
        return
    if isinstance(x,dict) and x.get("disposition") in ("DENIED","REJECTED","HELD"):
        trace["held"]=x["reason_code"]
        return
    if hasattr(x,"admissible_option_ids") and not x.admissible_option_ids:
        trace["held"]="no options"
        return
    if hasattr(x,"selected_option_id"):
        trace.update(selected=x.selected_option_id,decision=x.decision_ref)
    if isinstance(x,dict) and x.get("disposition"):
        trace.update(disposition=x["disposition"],effects=x["effect_count"])
    raise AssertionError(desc+" admitted "+str(trace))

def newstore(t):
    return n.VersionedPYATDecisionStore(t.tmp/"C3-store")

def save(t,st,d,offer=None,extra=()):
    return st.persist_evaluation(version_label="t1",bundle=d,wire_store=t.store,
        g0b_registry=t.g,recipient_id=r.USER,data_refs_to_recheck=(r.WORLD,r.RELEASE,*extra),public_offer=offer)

def access(st,d,child=False):
    live=[]
    for warm in (True,False):
        try:
            result=st.read_decision(d.decision_ref,prefer_warm_cache=warm,expected_plan_sha256=r.PLAN)
        except BLOCK as exc:
            trace.setdefault("blocked",[]).append(str(exc))
        else:
            live.append(result["read_source"])
            if "inspect_replay" in trace:
                trace.setdefault("returned",{})[result["read_source"]]={k:result["envelope"][k] for k in ("offer_ref","data_refs_to_recheck")}
    if child:
        result=b.cold_read(st,d)
        if result["returncode"]==0:
            live.append("subprocess")
            if "inspect_replay" in trace:
                trace.setdefault("returned",{})["subprocess"]={k:result["envelope"][k] for k in ("offer_ref","data_refs_to_recheck")}
        else:
            why=result["stderr"] or result["stdout"]
            check((result["returncode"]==2 and why.startswith(("HELD:","DENIED:","REJECTED:"))) or any(cls.__name__ in why for cls in BLOCK),"unexpected child failure "+why[-300:])
            trace.setdefault("blocked",[]).append(why.splitlines()[-1])
    return live

@pytest.mark.parametrize("side,hints,stage",[
    ("source_A",(),"before"),("common_B",("source_A","common_B"),"before"),
    ("source_A",("source_A","common_B","aux"),"after"),("common_B",(),"after"),
    ("aux",("source_A","common_B","aux"),"after"),("absent",(),"after"),
    ("source_A",("common_B","aux"),"incomplete")])
def test_C01_source_controls(world,side,hints,stage):
    f=r.generated_composition()
    def issue():return r.serve(world,f6_bundle=f,f6_source_ids=hints)
    if stage=="incomplete":
        return stop(issue,"incomplete hint")
    if stage=="before":
        world.svc.withdraw_source(side)
        return stop(issue,"pre-withdrawn source")
    a,e=issue(),r.empirical(world)
    d=r.join(world,a,e)
    check(d.selected_option_id==r.CREDIT,"nonpositive control")
    receipt=world.svc.withdraw_source(side)
    trace["invalidated"]=receipt["invalidated_n9_refs"]
    if side=="absent":
        check(r.join(world,a,e).decision_ref==d.decision_ref,"unrelated source interfered")
        return
    check(a.n9_ref in trace["invalidated"],"service did not latch parent")
    stop(lambda:r.join(world,a,e),"post-withdrawal join")

@pytest.mark.parametrize("change",["missing_left","duplicate_native","foreign_extension","impossible_joint","event_exceeds_n"])
def test_C02_f6_evidence(world,change):
    f=r.generated_composition()
    a=r.serve(world,f6_bundle=f)
    e=r.empirical(world)
    check(r.join(world,a,e).selected_option_id==r.CREDIT,"baseline")
    bad=deepcopy(f)
    c=bad["composition"]
    native=c["left_source"]
    if change in ("missing_left","duplicate_native"):
        world.svc.withdraw_source("source_A")
        with pytest.raises(BLOCK):r.serve(world,f6_bundle=f)
        if change=="missing_left":native.pop("source_id")
        else:native["source_id"]=c["right_source"]["source_id"]
        c["source_contributions"]=[{"source_id":"decoy"}]
        trace["retained_source"]=[native["survey"],native["release_ref"]["object_id"]]
    elif change=="foreign_extension":
        c["source_contributions"]=[dict(native,source_id="third",territory_iso3="LBN")]
    elif change=="event_exceeds_n":
        native["event_raw_n"]=native["eligible_raw_n"]+1
    else:
        interval=c["identification_bounds"]["covered_stratum_A_AND_B"]
        interval["lower"]=interval["upper"]={"numerator":1,"denominator":1}
        trace["marginals"]=[native["raw_marginal"],c["right_source"]["raw_marginal"]]
    def run():
        altered=r.serve(world,f6_bundle=bad)
        trace.update(n9=altered.n9_ref,sources=sorted(world.svc.claim_sources[altered.n9_ref]))
        return r.join(world,altered,e)
    stop(run,change)

@pytest.mark.parametrize("field",["position_material","e117_scalar","measure_ref","risk_set_ref",
   "joint_ancestry_refs","unsupported_refs","extra_branch","support_ref","wrong_plan","f6_parent_swap"])
def test_C03_parent_binding(world,field):
    a,e,d=b.case(world)
    trace["baseline"]=d.decision_ref
    if field=="position_material":
        fact=deepcopy(a.position_fact)
        fact.canonical_material["allowed_uses"]=[]
        with pytest.raises(ValueError):replace(fact)
        a=replace(a,position_fact=fact)
    elif field=="e117_scalar":
        a=replace(a,e117_report=dict(a.e117_report,scalar_hegemony_score=1))
    elif field=="f6_parent_swap":
        a=r.serve(world,f6_bundle=r.generated_composition())
        a=replace(a,f6_composition=r.generated_composition("other",2)["composition"])
    elif field=="wrong_plan":
        e=replace(e,plan_sha256=h("wrong-plan"))
    else:
        rec=deepcopy(e.n10e_record)
        if field=="extra_branch":rec["branch_refs"].append(h("unissued"))
        else:rec[field]=[h("unissued")] if isinstance(rec[field],list) else h("unissued")
        try: changed=world.store.put("N10E",rec)
        except BLOCK as exc:
            trace["held"]=str(exc)
            return
        check(changed!=e.n10e_ref,"not changed")
        trace.update(old=e.n10e_ref,new=changed)
        e=replace(e,n10e_record=rec,n10e_ref=changed)
    stop(lambda:r.join(world,a,e),"parent "+field)

@pytest.mark.parametrize("when",["before","after"])
@pytest.mark.parametrize("part",["Cut","Scope","Evidence","N9Dependency","N10EDependency",
    "DecisionDependency","Alternative","loss","authorization","policy","request","walkback","ancestry",
    "OfferEvidence","OfferDependency","OfferScope","OfferAlternative","OfferWalkbackLoss","unrelated"])
def test_C04_invalidation(world,part,when):
    a,e,d=b.case(world)
    off=deepcopy(r.public(world))
    if part=="OfferEvidence":off["evidence"][0]["locator"]="isolated:offer-only"
    if part=="OfferDependency":off["dependencies"][0]["version"]="offer-only"
    if part=="OfferScope":
        # R1 retains the original mismatch as a separate rejection check. It
        # cannot serve as the baseline for an invalidation test.
        bad=deepcopy(off)
        bad["scope"]["population_ref"]=h("offer-only-scope")
        w.validate_offer(bad,store=world.store)
        guard=n.VersionedPYATDecisionStore(world.tmp/"C04-mismatch")
        with pytest.raises(n.N9N10WHoldError,match="^OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH$"):
            save(world,guard,d,bad)
        check(not any(guard.cas_dir.iterdir()) and not any(guard.decisions_dir.iterdir()),
              "mismatched scope wrote a record")
        # Keep the root Offer aligned with the Request. Its linked public
        # Offer carries a distinct, internally consistent, offer-only Scope.
        inner=deepcopy(bad)
        isolated=ref("Scope",inner["scope"])
        for ev in inner["evidence"]:
            ev["scope"]=deepcopy(inner["scope"])
            ev["replay_scope_ref"]=isolated
        check(w.offer_matches_request(inner,dict(d.request_record,scope=inner["scope"])),
              "linked offer has inconsistent evidence")
        baseline,_=world.store.public_record_closure("Offer",off)
        check(isolated not in baseline,"scope already present before link")
        inner_ref=world.store.put("Offer",inner)
        off["evidence"][0]["source_ref"]=inner_ref
        check(w.offer_matches_request(off,d.request_record),"root scope must match request")
        refs,linked=world.store.public_record_closure("Offer",off)
        check(isolated in refs and inner_ref in linked,"missing linked offer scope")
        trace.update(mismatch_rejected=True,linked_offer=inner_ref)
    w.validate_offer(off,store=world.store)
    def wb(key):return world.store.require_typed_ref(key,frozenset({"Walkback"}))
    wb0=wb(d.walkback_ref)
    pubwb=wb(off["payload"]["walkback_ref"])
    roots=dict(Cut=ref("Cut",a.n9_record["cut"]),Scope=ref("Scope",d.request_record["scope"]),
        Evidence=ref("Evidence",a.n9_record["evidence"][0]),
        N9Dependency=ref("Dependency",a.n9_record["dependencies"][0]),
        N10EDependency=ref("Dependency",e.n10e_record["dependencies"][0]),
        DecisionDependency=ref("Dependency",d.decision_record["dependencies"][0]),
        Alternative=ref("Alternative",d.decision_record["alternatives"][0]),loss=wb0["loss_ref"],
        authorization=wb0["authorization_ref"],policy=d.request_record["policy_ref"],
        request=d.request_ref,walkback=d.walkback_ref,ancestry=e.n10e_record["joint_ancestry_refs"][0],
        OfferEvidence=ref("Evidence",off["evidence"][0]),OfferDependency=ref("Dependency",off["dependencies"][0]),
        OfferScope=ref("Scope",off["scope"]),OfferAlternative=ref("Alternative",off["payload"]),
        OfferWalkbackLoss=pubwb["loss_ref"],unrelated=h("unrelated"))
    key=roots[part]
    if part=="OfferScope":
        key=isolated
        check(key!=roots["Scope"] and key!=ref("Scope",a.n9_record["scope"]),
              "offer-only root is shared with request or N9")
    st=newstore(world)
    trace.update(root=key,decision=d.decision_ref,offer=ref("Offer",off))
    if when=="before":
        st.invalidate_dependency_and_descendants(key)
        try:save(world,st,d,off)
        except BLOCK as exc:
            if part=="OfferScope":
                check(str(exc)=="CANNOT_PERSIST_DECISION_WITH_INVALIDATED_DEPENDENCY:"+key,
                      "wrong pre-persistence rejection "+str(exc))
            check(part!="unrelated","spurious denial")
            check(not list(st.cas_dir.iterdir()) and not list(st.decisions_dir.iterdir()),"CAS/envelope written before rejection")
            trace["held"]=str(exc)
            return
    else:
        save(world,st,d,off)
        expected=3 if part=="OfferScope" else 2
        check(len(access(st,d,child=part=="OfferScope"))==expected,"failed baseline")
        if part=="OfferScope":
            graph=st._load_dep_graph()
            for scope_key in (roots["Scope"],key):
                check(trace["offer"] in graph.get(scope_key,()),"missing direct scope to offer edge")
            trace["baseline_readers"]=3
        hit=st.invalidate_dependency_and_descendants(key)["transitive_invalidated_refs"]
        trace.update(offer_invalid=trace["offer"] in hit,decision_invalid=d.decision_ref in hit)
    readers=access(st,d,child=part.startswith("Offer") or part in ("unrelated","Evidence","Alternative"))
    trace["readers"]=readers
    if part=="OfferScope":
        check(when=="after","invalidated scope was persisted")
        check(not trace["decision_invalid"],"offer-only scope reached decision through another path")
        reasons=trace.get("blocked",[])
        check(len(reasons)==3 and all("ANCESTOR_DEPENDENCY_INVALIDATED:" in reason for reason in reasons),
              "wrong reader rejection "+repr(reasons))
    if part=="unrelated":
        check(len(readers)==3,"unrelated denial")
    else:
        check(not readers and (when!="after" or trace["offer_invalid"]),"invalid constituent survived "+str(trace))

@pytest.mark.parametrize("when",["before","after"])
def test_C05_stale_invalidator(world,when):
    a,e,d=b.case(world)
    st=newstore(world)
    if when=="after":save(world,st,d)
    second=newstore(world)
    root=e.n10e_record["query_ref"]
    st.invalidate_dependency_and_descendants(root)
    if when=="after":check(not access(st,d),"single-writer revocation failed")
    else:
        with pytest.raises(BLOCK):save(world,st,d)
    second.invalidate_dependency_and_descendants(h("unrelated"))
    trace.update(root=root,decision=d.decision_ref,after_second=json.loads(st._invalidated_path().read_bytes()))
    if when=="before":
        try:save(world,st,d)
        except BLOCK:return
    trace["readers"]=access(st,d,True)
    check(not trace["readers"],"second store handle erased an earlier invalidation "+str(trace))

FIELDS="schema version_label decision_ref request_ref n9_ref n10e_ref walkback_ref offer_ref recipient_id consumer_id use_code plan_sha256 as_of known_at authority_epoch data_refs_to_recheck reader_outcome".split()

@pytest.mark.parametrize("field",FIELDS+["missing","extra"])
def test_C06_envelope(world,field):
    a,e,d=b.case(world)
    st=newstore(world)
    env=save(world,st,d,r.public(world))
    check(sorted(env)==sorted(FIELDS) and len(access(st,d))==2,"invalid 17-field control")
    path=st.decisions_dir/(d.decision_ref+".json")
    orig=deepcopy(env)
    if field=="missing":env.pop("offer_ref")
    elif field=="extra":env["unknown"]="foreign"
    elif field=="offer_ref":env[field]=None
    elif field=="reader_outcome":env[field]["selected_option_id"]=r.RESERVE
    elif field=="data_refs_to_recheck":env[field]=[r.WORLD]
    elif field in ("as_of","known_at","authority_epoch"):env[field]+=1
    elif field.endswith("_ref") or field=="plan_sha256":env[field]=h("different")
    else:env[field]="DIFFERENT"
    check(env!=orig,"ineffective perturbation")
    path.write_bytes(w.canonical_wire_bytes(env))
    check(st.read_decision(d.decision_ref)["envelope"]==orig,"warm copy corrupted")
    try:read=st.read_decision(d.decision_ref,prefer_warm_cache=False)
    except BLOCK as exc:
        trace["held"]=str(exc)
        return
    trace.update(read=read["read_source"],field=field,before=orig.get(field),after=read["envelope"].get(field))
    check(read["envelope"]==orig,"altered envelope served "+str(trace))

@pytest.mark.parametrize("target",["drop_revoked","drop_offer","same_version_republish","substitute_other_offer"])
def test_C07_cold_replay(world,target):
    a,e,d=b.case(world)
    st=newstore(world)
    extra=h("also-required")
    world.g.add_record(r.grant(grant_id="extra",allowed_data_refs=(extra,)))
    off=r.public(world)
    env=save(world,st,d,off,(extra,))
    path=st.decisions_dir/(d.decision_ref+".json")
    idx=st.decisions_dir/"by_version__t1.json"
    check(b.cold_read(st,d)["envelope"]==env and idx.read_bytes()==path.read_bytes(),"positive replay")
    trace.update(decision=d.decision_ref,offer=env["offer_ref"],extra=extra)
    if target in ("drop_revoked","same_version_republish"):
        world.g.revoke_data_ref(extra)
        st.save_g0b_registry(world.g)
        check(not access(st,d,True),"revoked control was not blocked")
        if target=="drop_revoked":env["data_refs_to_recheck"].remove(extra)
        else:
            try:save(world,st,d,off)
            except BLOCK:return
    elif target=="drop_offer":
        st.invalidate_dependency_and_descendants(env["offer_ref"])
        check(not access(st,d,True),"invalidated offer was not blocked")
        env["offer_ref"]=None
    else:
        other=r.d8_template(world)
        other_ref=world.store.put("Offer",other)
        st2=n.VersionedPYATDecisionStore(world.tmp/"source")
        save(world,st2,d,other,(extra,))
        name="Offer__"+other_ref+".json"
        (st.cas_dir/name).write_bytes((st2.cas_dir/name).read_bytes())
        env["offer_ref"]=other_ref
    if target!="same_version_republish":path.write_bytes(w.canonical_wire_bytes(env))
    trace["inspect_replay"]=True
    trace["index_disagrees"]=idx.read_bytes()!=path.read_bytes()
    trace["live_after"]=access(st,d,True)
    if target=="substitute_other_offer":
        check(all(v["offer_ref"]==trace["offer"] for v in trace.get("returned",{}).values()),"another Offer replayed "+str(trace))
    else:
        check(not trace["live_after"],"replay changed under same decision/version "+str(trace))

@pytest.mark.parametrize("mutation",["delete","valid_other","alter_and_omit","alter_and_clear"])
def test_C08_cas_walkback(world,mutation):
    d,st=r.persist(world)
    check(len(access(st,d))==2,"baseline")
    path=st.cas_dir/("Walkback__"+d.walkback_ref+".json")
    if mutation=="delete":path.unlink()
    else:
        wb=json.loads(path.read_bytes())
        wb["loss_ref"]=h("other-loss")
        w.validate_walkback(wb)
        check(ref("Walkback",wb)!=d.walkback_ref,"unchanged")
        path.write_bytes(w.canonical_wire_bytes(wb))
        if mutation.startswith("alter"):
            path=st.decisions_dir/(d.decision_ref+".json")
            env=json.loads(path.read_bytes())
            if mutation=="alter_and_omit":env.pop("walkback_ref")
            else:env["walkback_ref"]=None
            path.write_bytes(w.canonical_wire_bytes(env))
    trace["readers"]=access(st,d,True)
    check(not trace["readers"],"missing or corrupt Walkback served "+str(trace))

@pytest.mark.parametrize("key",["request_ref","n9_ref","n10e_ref"])
def test_C09_parent_persist(world,key):
    a,e,d=b.case(world)
    if key=="request_ref":
        other=world.store.put("Request",dict(d.request_record,subject_ref=h("other")))
    elif key=="n9_ref":
        other=r.serve(world,relation_changer={"c":"other"}).n9_ref
    else:
        other=r.empirical(world,q=n.SRC04_C8_Q_Q103_GIVEN_DK_REF).n10e_ref
    check(other!=getattr(d,key),"need a different parent")
    st=newstore(world)
    try:env=save(world,st,replace(d,**{key:other}))
    except BLOCK as exc:
        trace["held"]=str(exc)
        return
    trace.update(parent=key,cas=d.decision_record[key],envelope=env[key],decision=d.decision_ref,
        version_published=(st.decisions_dir/"by_version__t1.json").is_file(),readers=access(st,d))
    check(env[key]==d.decision_record[key],"inconsistent parent published "+str(trace))

KINDS=["PUBLIC_PREMISE","PUBLIC_ALTERNATIVE","D8_REQUEST","D8_RELEASE"]

def offer(t,kind):
    if kind=="PUBLIC_ALTERNATIVE":return r.public(t)
    if kind=="D8_REQUEST":return r.d8_template(t)
    if kind=="PUBLIC_PREMISE":
        off=r.public(t)
        p=dict(object_id="item",version=1,kind_code="public",site_id="site",carrier_id="test",
            channel_ids=["one"],quantities=[],rights=[],expiry=2010,predecessor_event_refs=[])
        return dict(off,kind=kind,payload=p,projection_ref=ref("FactProposal",p))
    off=r.d8_template(t)
    p={k:h(k) for k in ("custodian_release_ref","stratum_ref","denominator_ref",
                        "missingness_policy_ref","disclosure_proof_ref")}
    p.update(request_ref=off["projection_ref"],cells=[dict(category_id="sample",mass=[1,2],uncertainty_ref=h("u"))])
    return dict(off,kind=kind,payload=p,projection_ref=ref("D8Release",p))

def boundary(args,op):
    result=w.evaluate_seam_boundary_request(operation=op,**args)
    check(result["effect_count"]==args["trap"].total_effects()==0,"observer effects")
    return result

@pytest.mark.parametrize("kind",KINDS)
@pytest.mark.parametrize("path",["payload","evidence"])
def test_C10_multihop(world,kind,path):
    args=r.boundary(world)
    off=args["offer"]=deepcopy(offer(world,kind))
    s=world.store
    leaf=dict(r.cut_scope()[1],population_ref=h("sealed-leaf"))
    token=leafref=s.put("Scope",leaf)
    for _ in range(4):
        token=s.put("Scope",dict(leaf,population_ref=token))
    if path=="evidence":off["evidence"][0]["source_ref"]=token
    else:
        p=off["payload"]
        if kind=="PUBLIC_PREMISE":p["predecessor_event_refs"]=[token]
        if kind=="PUBLIC_ALTERNATIVE":
            wb=s.require_typed_ref(p["walkback_ref"],frozenset({"Walkback"}))
            p["walkback_ref"]=s.put("Walkback",dict(wb,changed_scope_ref=token))
        if kind=="D8_REQUEST":p["frame_ref"]=token
        if kind=="D8_RELEASE":p["cells"][0]["uncertainty_ref"]=token
        off["projection_ref"]=ref(dict(zip(KINDS,["FactProposal","Alternative","D8Request","D8Release"]))[kind],p)
    # Exercise only the synthetic validation branch for a D8 release. No grant or release is issued.
    def validate():return w.validate_offer(off,store=s,custodian_authorized=kind=="D8_RELEASE")
    validate()
    if kind=="D8_RELEASE":
        with pytest.raises(BLOCK):boundary(args,"READ")
    else:
        for op in ["READ","REPLAY_OFFER"]:
            check(boundary(args,op)["disposition"]=="ACCEPTED_REPLAY_ONLY","bad preview control")
    check(leafref==s.put("Scope",leaf,private_withheld=True),"leaf changed")
    trace.update(leaf=leafref,link=token,offer=ref("Offer",off))
    with pytest.raises(w.WireReverseEdgeError):validate()
    for op in ["READ","REPLAY_OFFER"]:
        with pytest.raises(BLOCK):boundary(args,op)
    check(args["trap"].total_effects()==0,"receiver effects")
    trace["effects"]=0

@pytest.mark.parametrize("kind",KINDS[:3])
@pytest.mark.parametrize("op",["READ","REPLAY_OFFER"])
def test_C11_withheld_offer_root(world,kind,op):
    args=r.boundary(world)
    off=args["offer"]=offer(world,kind)
    s=world.store
    root=s.put("Offer",off)
    check(boundary(args,op)["disposition"]=="ACCEPTED_REPLAY_ONLY","bad baseline")
    check(root==s.put("Offer",off,private_withheld=True),"new content")
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(root,frozenset({"Offer"}),public_only=True)
    trace.update(root=root,public_lookup="blocked")
    stop(lambda:boundary(args,op),"explicitly withheld Offer via "+op)

@pytest.mark.parametrize("mode",["no_store","empty_store","write"])
def test_C12_store_controls(world,mode):
    args=r.boundary(world)
    if mode=="write":
        check(boundary(args,"WRITE")["disposition"]=="REJECTED","write accepted")
        trace["effects"]=args["trap"].total_effects()
        return
    if mode=="no_store":args.pop("store")
    else:args["store"]=w.TypedWireStore()
    stop(lambda:boundary(args,"REPLAY_OFFER"),"missing provenance")

@pytest.mark.parametrize("mode",["exact_loci","exact_digest","one_locus","embedded_loci","unrelated",
   "foreign_slot","institutional","embedded_hashes","rivals_only","rival_digest_only","one_hash"])
def test_C13_warrant(world,mode):
    pair=r.pair(world)
    s=world.store
    obs=dict(same_respondent=True,same_survey_wave_instrument_route_ballot=True,
        actual_coexposure_verified=True,unasked_completed=False,negative_states_distinct=True)
    for k in ("left_ref","right_ref"):
        ent=s.require_typed_ref(pair[k],frozenset({"Entrance"}))
        pair[k]=s.put("Entrance",w.validate_entrance(dict(ent,basis="OBSERVED_COHERENT"),support_witness=obs))
    ev=deepcopy(r.serve(world,rules=(r.rule(modality="PUBLIC_RECORD"),)).n9_record["evidence"][0])
    ev.update(premise_kind="LINK_OBSERVATION",entity_id="unrelated",locator="generated",tier="T1",rival_refs=[])
    left,right=pair["left_ref"],pair["right_ref"]
    import hashlib
    both=hashlib.sha256(w.canonical_wire_bytes([left,right])).hexdigest()
    if mode in ("exact_loci","institutional","foreign_slot"):ev["locator"]="linked:L1|L2"
    if mode=="exact_digest":ev["identity_warrant_ref"]=both
    if mode=="institutional":ev["premise_kind"]="INSTITUTIONAL_FACILITATE_OPTION"
    if mode=="foreign_slot":pair["slots"][0]["locus_id"]="L3"
    if mode=="one_locus":ev["entity_id"]="L1"
    if mode=="embedded_loci":ev["locator"]="XL1X|YL2Y"
    if mode=="one_hash":ev["identity_warrant_ref"]=left
    if mode=="embedded_hashes":ev.update(locator="prefix"+left+"suffix",entity_id="prefix"+right+"suffix")
    if mode=="rivals_only":ev["rival_refs"]=sorted([left,right])
    if mode=="rival_digest_only":ev["rival_refs"]=[both]
    pair.update(pairing_basis="OBSERVED_LINK",pairing_warrant_ref=s.put("Evidence",ev))
    trace.update(left=left,right=right,warrant=pair["pairing_warrant_ref"],locator=ev["locator"],
        entity=ev["entity_id"],rivals=ev["rival_refs"])
    def validate():
        return w.validate_pair(pair,store=s,exclusive_account_caps={"account":[120,1]},
            uncovered_residuals_by_account={"account":[30,1]})
    if mode in ("exact_loci","exact_digest"):
        check(validate()["pairing_basis"]=="OBSERVED_LINK","positive control")
        return
    stop(validate,"warrant "+mode)

@pytest.mark.parametrize("alter",["missing","hash_drift"])
def test_C14_offer_walkback_cas(world,alter):
    a,e,d=b.case(world)
    off=r.public(world)
    root=off["payload"]["walkback_ref"]
    check(root!=d.walkback_ref,"need independent public Walkback")
    st=newstore(world)
    env=save(world,st,d,off)
    path=st.cas_dir/("Walkback__"+root+".json")
    check(path.is_file() and b.cold_read(st,d)["envelope"]==env,"baseline")
    if alter=="missing":path.unlink()
    else:
        wb=json.loads(path.read_bytes())
        wb["loss_ref"]=h("different-loss")
        w.validate_walkback(wb)
        check(ref("Walkback",wb)!=root,"ineffective mutation")
        path.write_bytes(w.canonical_wire_bytes(wb))
    trace.update(offer=env["offer_ref"],decision_walkback=d.walkback_ref,public_walkback=root,readers=access(st,d,True))
    check(not trace["readers"],"envelope returned with unresolved Offer Walkback "+str(trace))

@pytest.mark.parametrize("mode",["native_hint","omit_native","hint_decoy","right_decoy"])
def test_C15_hint_withdrawal(world,mode):
    f=r.generated_composition()
    left,right="source_A","common_B"
    right_case=mode=="right_decoy"
    source=right if right_case else left
    world.svc.withdraw_source(source)
    with pytest.raises(BLOCK):r.serve(world,f6_bundle=f)
    item=f["composition"]["right_source" if right_case else "left_source"]
    item.pop("source_id")
    hints=(left,right)
    if mode!="native_hint":hints=(left if right_case else right,"aux")
    if mode!="omit_native":f["composition"]["sources"]=[{"source_id":"aux"}]
    if mode=="native_hint":hints=(*hints,"aux")
    trace.update(hints=hints,withdrawn=source,retained_release=item["release_ref"]["object_id"])
    def run():
        a=r.serve(world,f6_bundle=f,f6_source_ids=hints)
        trace["sources"]=sorted(world.svc.claim_sources[a.n9_ref])
        return r.join(world,a,r.empirical(world))
    stop(run,"hinted native withdrawal "+mode)
