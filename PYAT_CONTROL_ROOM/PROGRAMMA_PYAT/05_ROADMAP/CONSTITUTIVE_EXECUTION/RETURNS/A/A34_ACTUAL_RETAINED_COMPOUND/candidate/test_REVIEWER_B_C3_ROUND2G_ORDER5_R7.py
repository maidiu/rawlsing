"""Round-2g independent, synthetic controls and falsifiers. No runtime edits."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
import json, typing
import pytest
import PYAT_F6_CROSS_SOURCE_COMPOSITION as f
import test_REVIEWER_CARBON_C3_ROUND2F_ORDER5_R6 as prior

b, r, n, w, world = prior.b, prior.r, prior.n, prior.w, prior.world

def check(ok, detail):
    if not ok:
        raise AssertionError(detail)

def peer(t):
    return n.N9WorldService(external_archive_root=t.tmp / "peer", wire_store=t.store,
        g0b_registry=t.g, registered_editions={(r.WORLD,"C3E"):r.h("edition")})

def project(t, a):
    return n.export_public_seam_offer_from_n9_and_alternative(
        wire_store=t.store,n9_bundle=a,public_alternative_option_id=r.CREDIT,
        public_alternative_status="FACILITATED",domain="D3")[1]

def source_pair():
    base=r.generated_composition()["composition"]
    def make(key, i):
        src=base[key]
        return f.F6SourceContribution(source_id=src["source_id"],survey="survey"+str(i),
            proposition_name=("A" if i==1 else "B"),release_ref=n.ExactRef(**src["release_ref"]),
            source_universe_ref=n.ExactRef(**src["source_universe_ref"]),target_population="test",
            territory_iso3="BHR",period="2006",unit="PROBABILITY",frame_description="synthetic",
            eligible_raw_n=10,event_raw_n=8-i,correspondence_warrant="generated")
    return make("left_source",1),make("right_source",2)

def compose(pair, constraints=()):
    c=f.compose_f6_heterogeneous_sources(*pair,target_construct="pair",common_target_population="test",
        common_territory_iso3="BHR",common_period="2006",common_unit="PROBABILITY",
        common_target_warrant="generated",covered_subprobability=Q(3,4),
        stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
        additional_constraints=constraints)
    return dict(common_territory_iso3="BHR",composition=c)

def constrained(tag):
    pair=source_pair()
    extra=f.F6AdditionalConstraint(source_id=tag,event_axes=("A","B"),
        event_cells=((1,1),),lower=Q(2,5),upper=Q(2,5),warrant="generated")
    plain=compose(pair)["composition"]["identification_bounds"]["covered_stratum_A_AND_B"]
    bundle=compose(pair,(extra,))
    tight=bundle["composition"]["identification_bounds"]["covered_stratum_A_AND_B"]
    check(tight!=plain, "constraint had no material effect")
    print("bounds",plain,"to",tight,"source",tag)
    return bundle

@pytest.mark.parametrize("tag",["aux_a","aux:a"])
@pytest.mark.parametrize("stage",["before","join","export","persist"])
@pytest.mark.parametrize("issuer",["same","peer"])
def test_G01_constraint_source_revocation(world,tag,stage,issuer):
    # Only change the delimiter inside one legal opaque ID. No hand-edited F6 record.
    check(w.require_token(tag,"source_id")==tag,"invalid synthetic ID")
    try:
        f6=constrained(tag)
    except f.F6CompositionError as exc:
        check(":" in tag and "SOURCE" in str(exc),str(exc))
        return
    p=peer(world) if issuer=="peer" else world.svc
    if stage=="before":
        p.withdraw_source(tag)
        try:
            a=r.serve(world,f6_bundle=f6)
        except r.BLOCK:
            return
        raise AssertionError(f"N9 issued after withdrawal of {tag}, tracked {sorted(world.svc.claim_sources[a.n9_ref])}")
    a=r.serve(world,f6_bundle=f6)
    empirical=r.empirical(world)
    d=r.join(world,a,empirical)
    project(world,a)
    st=n.VersionedPYATDecisionStore(world.tmp/"post")
    result=p.withdraw_source(tag)
    tracking=sorted(world.svc.claim_sources[a.n9_ref])
    print("issued",a.n9_ref,"tracked",tracking,"withdraw",result)
    try:
        if stage=="join":
            r.join(world,a,empirical)
        elif stage=="export":
            project(world,a)
        else:
            prior.save_decision(world,st,d)
            print("read",st.read_decision(d.decision_ref,prefer_warm_cache=False)["read_source"],
                  "cold",b.cold_read(st,d)["returncode"])
    except r.BLOCK:
        check(a.n9_ref in result["invalidated_n9_refs"],"blocked for another reason")
        return
    raise AssertionError(f"{stage} accepted after third-source withdrawal {tag}, tracked {tracking}")

def nested(t):
    args=r.boundary(t)
    offer=args["offer"]
    scope=deepcopy(offer["scope"])
    scope["window"]["area"]="PRIVATE_NESTED_AREA"
    link=t.store.put("Scope",scope)
    offer["evidence"][0]["source_ref"]=link
    return args,scope,link

@pytest.mark.parametrize("mode",["typed","validate","READ","REPLAY_OFFER","persist"])
@pytest.mark.parametrize("level",["parent","inline"])
def test_G02_linked_scope_withheld_child(world,mode,level):
    args,scope,link=nested(world)
    d=r.join(world,r.serve(world),r.empirical(world))
    def attempt(label):
        if mode=="typed":
            return world.store.require_typed_ref(link,frozenset({"Scope"}),public_only=True)["window"]["area"]
        if mode=="validate":
            return w.validate_offer(args["offer"],store=world.store)["kind"]
        if mode=="persist":
            st=n.VersionedPYATDecisionStore(world.tmp/label)
            prior.save_decision(world,st,d,offer=args["offer"])
            return st
        return w.evaluate_seam_boundary_request(operation=mode,**args)["disposition"]
    positive=attempt("positive")
    check(positive,"positive control")
    kind,body=("Scope",scope) if level=="parent" else ("Window",scope["window"])
    ref=world.store.put(kind,body,private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        world.store.require_typed_ref(ref,frozenset({kind}),public_only=True)
    try:
        outcome=attempt("negative")
    except r.BLOCK as exc:
        check("WITHHELD" in str(exc) or "PRIVATE" in str(exc) or "REVERSE_EDGE" in str(exc),str(exc))
        return
    if mode=="persist":
        persisted=json.loads((outcome.cas_dir/("Scope__"+link+".json")).read_bytes())["window"]
        check(persisted==scope["window"],"did not locate the embedded Window")
        outcome=(persisted,outcome.read_decision(d.decision_ref,prefer_warm_cache=False)["read_source"],
                 b.cold_read(outcome,d)["returncode"])
    raise AssertionError(f"{mode} admitted {kind} {ref} under Scope {link}: {outcome}")

def test_G03_annotation_resolution():
    ann=typing.get_type_hints(w.TypedWireStore.register_n9_sources)
    check("sources" in ann,"missing sources parameter")

def test_G01_constraint_id_and_warrant_preserve_field_boundaries():
    pair=source_pair()
    def make(tag,text):
        x=f.F6AdditionalConstraint(source_id=tag,event_axes=("A","B"),event_cells=((1,1),),
            lower=Q(2,5),upper=Q(2,5),warrant=text)
        return compose(pair,(x,))["composition"]
    baseline=make("aux","a:generated")
    try:
        distinct=make("aux:a","generated")
    except f.F6CompositionError as exc:
        check("SOURCE" in str(exc),str(exc))
        return
    check(baseline != distinct,
          f"Distinct source/warrant pairs encoded identically as {baseline['additional_assumptions'][-1]} "
          f"with composition_hash={baseline['composition_hash']}")

def offer_for(t,kind):
    if kind=="PUBLIC_PREMISE":
        return prior.build_public_premise_offer(r.public(t),[r.right("credit_terms","UNKNOWN")])
    if kind=="PUBLIC_ALTERNATIVE":
        return r.public(t)
    off=r.d8_template(t)
    if kind=="D8_REQUEST":
        return off
    payload={k:r.h(k) for k in ("custodian_release_ref","stratum_ref","denominator_ref",
                        "missingness_policy_ref","disclosure_proof_ref")}
    payload.update(request_ref=off["projection_ref"],cells=[dict(category_id="sample",mass=[1,2],uncertainty_ref=r.h("u"))])
    return dict(off,kind=kind,payload=payload,projection_ref=w.compute_record_ref("D8Release",payload))

@pytest.mark.parametrize("kind",["PUBLIC_PREMISE","PUBLIC_ALTERNATIVE","D8_REQUEST","D8_RELEASE"])
@pytest.mark.parametrize("depth",[0,3])
def test_G02_scope_window_across_offer_kinds(world,kind,depth):
    # Synthetic D8 validator only. No authority or production release.
    off=offer_for(world,kind)
    s=world.store
    window=off["scope"]["window"]
    if depth:
        window=dict(window,area="LINKED_PRIVATE_AREA")
        target=s.put("Scope",dict(off["scope"],window=window))
        for i in range(depth-1):
            target=s.put("Scope",dict(off["scope"],population_ref=target))
        off["evidence"][0]["source_ref"]=target
    def validate():
        return w.validate_offer(off,store=s,custodian_authorized=(kind=="D8_RELEASE"))
    check(validate()["kind"]==kind,"bad positive control")
    ref=s.put("Window",window,private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(ref,frozenset({"Window"}),public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        validate()

@pytest.mark.parametrize("kind",["Evidence","Cut","Window","Dependency"])
def test_G02_typed_public_read_after_inline_withholding(world,kind):
    off=r.public(world)
    s=world.store
    ref=s.put("Offer",off)
    def typed_public():
        return s.require_typed_ref(ref,frozenset({"Offer"}),public_only=True)
    check(typed_public()==off,"public read control")
    child={"Evidence":off["evidence"][0],"Cut":off["cut"],"Window":off["scope"]["window"],
           "Dependency":off["dependencies"][0]}[kind]
    hidden=s.put(kind,child,private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(off,store=s)
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(hidden,frozenset({kind}),public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        typed_public()

@pytest.mark.parametrize("bad",[" ", "  origin", "origin\t", "\n", "\u00a0origin", "origin\u2003", None, 0])
def test_F03_producer_consumer_parity(world,bad):
    pair=source_pair()
    with pytest.raises(f.F6CompositionError,match="F6_INVALID_ANCESTRY_FINGERPRINT"):
        replace(pair[0],ancestry_fingerprint=bad)
    good=compose(pair)
    r.serve(world,f6_bundle=good)
    changed=deepcopy(good["composition"])
    changed["left_source"]["ancestry_fingerprint"]=bad
    with pytest.raises(r.HELD, match="N9_F6_INVALID_ANCESTRY_FINGERPRINT"):
        r.serve(world,f6_bundle=dict(good,composition=prior.rehash_f6(changed)))

def test_F03_distinct_ancestry_and_duplicate():
    left,right=source_pair()
    left=replace(left,ancestry_fingerprint="a")
    check(compose((left,replace(right,ancestry_fingerprint="b")))["composition"]["identification_bounds"],"positive")
    with pytest.raises(f.F6CompositionError,match="DUPLICATE_SOURCE_ANCESTRY"):
        compose((left,replace(right,ancestry_fingerprint="a")))

@pytest.mark.parametrize("actor",["service","store"])
def test_F01_peer_withdrawal_controls_both_directions(world,actor):
    svc=peer(world)
    x=r.serve(world,f6_bundle=r.generated_composition())
    y=r.serve(world,f6_bundle=r.generated_composition("other_A",4))
    check(project(world,x) and project(world,y),"active claim control")
    if actor=="service":
        receipt=svc.withdraw_source("source_A")
        invalid,kept=receipt["invalidated_n9_refs"],receipt["preserved_unrelated_n9_refs"]
    else:
        invalid,kept=world.store.withdraw_source_claims("source_A")
    check(x.n9_ref in invalid and y.n9_ref in kept,"wrong withdrawal receipt")
    with pytest.raises(r.HELD):
        project(world,x)
    with pytest.raises(r.HELD):
        peer(world).assert_n9_active(x.n9_ref)
    check(project(world,y),"unrelated contribution blocked")
    world.svc.withdraw_source("common_B")
    with pytest.raises(r.HELD):
        project(world,y)
