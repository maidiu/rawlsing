"""Supplemental R8 falsification. Synthetic queries, public APIs and scratch state only."""
from copy import deepcopy
from fractions import Fraction as F
import pytest
from rawlsing_next.pre553_s04_observed_research import _read, receive_s04_i03_research
from rawlsing_next.tests import test_pre553_empirical_query as q
import test_REVIEWER_B_C3_ROUND2G_ORDER5_R7 as g
from rawlsing_next.pre553_empirical_objects import semantic_hash
r,b,f,n,world,check = g.r,g.b,g.f,g.n,g.world,g.check
KEY="whole_target_A_AND_B_including_uncovered_mass"

def source(label, positive, prop, version):
    # Generate observations through the same S04 API as the inherited synthetic controls.
    tag=label+"_"+version
    rows=[{"id":tag+str(i),"responses":{"X":int(i<positive)}} for i in range(10)]
    src=q._build_source(tag,rows,question_namespace=tag+"-Q")
    auth=q._query_authority(tag)
    pred=q._branch_predicate(src,auth,tag="all")
    query=q._query(src,auth,pred,("X",),tag="u")
    observation=receive_s04_i03_research(query=query,execution=q._run(src,auth,pred,query))
    m=_read(observation)
    return f.F6SourceContribution(source_id=label,survey=label,proposition_name=prop,
        release_ref=n.ExactRef(**m["release_ref"]),source_universe_ref=n.ExactRef(**m["universe_ref"]),
        target_population="test",territory_iso3="BHR",period="2006",unit="PROBABILITY",
        frame_description="synthetic",eligible_raw_n=10,event_raw_n=positive,correspondence_warrant="generated",
        s04_observation=observation,s04_positive_cell="1")

def pair():
    return source("source_A",7,"A","one"),source("source_B",6,"B","one")

def compose(p,aux=False):
    extra=()
    if aux:
        extra=(f.F6AdditionalConstraint(source_id="aux:a",event_axes=("A","B"),event_cells=((1,1),),
                       lower=F(2,5),upper=F(2,5),warrant="joint:control"),)
    c=f.compose_f6_heterogeneous_sources(*p,target_construct="pair",common_target_population="test",
        common_territory_iso3="BHR",common_period="2006",common_unit="PROBABILITY",
        common_target_warrant="generated",additional_constraints=extra)
    check(c["evidence_seal_grade"]=="S04_CRYPTOGRAPHICALLY_SEALED","default production guard not reached")
    return c

def publish(cat,p,c,key="field"):
    return cat.publish_composed_field(field_id=key,left=p[0],right=p[1],composed_bundle=c,clock_as_of="2006")

def read(cat,key="field"):
    return cat.read_for_n9_consumer(key)

def altered(p):
    return source("source_A",1,"A","two"),p[1]

@pytest.mark.parametrize("route",["detached_copy","input","publication","consumer"])
def test_I01_edition_snapshot_isolation(world,route):
    cat=world.svc.f6_catalog
    p=pair()
    comp=compose(p)
    returned=publish(cat,p,comp)
    response=read(cat)
    base=deepcopy(response)
    check(base["consumer_decision"]=="ROBUST_YES_ABOVE_THRESHOLD","positive threshold")
    replacement=compose(altered(p))["identification_bounds"][KEY]
    target={"detached_copy":deepcopy(response)["composed_joint_bounds"],
            "input":comp["identification_bounds"][KEY],"publication":returned["identification_bounds"][KEY],
            "consumer":response["composed_joint_bounds"]}[route]
    try:
        target.update(deepcopy(replacement))
    except (AttributeError,TypeError):
        pass
    try:
        after=read(cat)
    except f.F6CompositionError:
        check(route!="detached_copy","unrelated mutation invalidated catalog")
        return
    print("route",route,"old",base["composed_joint_bounds"],base["consumer_decision"],base["n9_edition_hash"],
          "new",after["composed_joint_bounds"],after["consumer_decision"],after["n9_edition_hash"])
    check(after==base,"Editing an external dictionary changed an already-issued edition without publication")

@pytest.mark.parametrize("route",["matched","other_release","other_side"])
def test_I02_catalog_source_release_binding(world,route):
    cat=world.svc.f6_catalog
    p=pair()
    c=compose(p)
    incoming={"matched":p,"other_release":altered(p),
              "other_side":(p[0],source("source_B",1,"B","two"))}[route]
    correct=compose(incoming)
    publish(cat,incoming,correct,"control")
    control=read(cat,"control")
    if route!="matched":
        check(control["consumer_decision"]=="ROBUST_NO_BELOW_THRESHOLD","new data control")
        check(correct["composition_hash"]!=c["composition_hash"],"fixture collision")
    try:
        rec=publish(cat,incoming,c,"trial")
        actual=read(cat,"trial")
    except f.F6CompositionError:
        check(route!="matched","correct publication unexpectedly rejected")
        return
    check(rec["release_dependencies"]==[x.release_ref.as_dict() for x in incoming],"release refs")
    print("release claims",rec["release_dependencies"],"composition refs",[c[k]["release_ref"] for k in ("left_source","right_source")],
          "expected",control["consumer_decision"],"actual",actual["consumer_decision"])
    check(route=="matched" and actual["consumer_decision"]==control["consumer_decision"],
          "catalog attributed an earlier composition to a different sealed release")

def wrap(c):return {"common_territory_iso3":"BHR","composition":c}

@pytest.mark.parametrize("route",["intact","remove_one","empty","omit_all","rename"])
@pytest.mark.parametrize("entry",["catalog","service"])
def test_I03_contracted_bounds_require_provenance(world,route,entry):
    p=pair()
    base=compose(p)
    c=compose(p,True)
    check(c["identification_bounds"][KEY]!=base["identification_bounds"][KEY],"irrelevant constraint")
    cat=world.svc.f6_catalog
    publish(cat,p,base,"unconstrained")
    publish(cat,p,c,"control")
    old_decision=cat.read_for_n9_consumer("unconstrained",joint_decision_threshold=F(7,20))["consumer_decision"]
    check(old_decision=="DISCRIMINATING_JOINT_EVIDENCE_NEEDED","base threshold")
    check(cat.read_for_n9_consumer("control",joint_decision_threshold=F(7,20))["consumer_decision"]=="ROBUST_YES_ABOVE_THRESHOLD","tight threshold")
    world.svc.withdraw_source("aux:a")
    check(read(cat,"control")["composed_joint_bounds"] is None,"positive withdrawal")
    changed=deepcopy(c)
    if route=="remove_one":
        changed["additional_assumptions"]=deepcopy(base["additional_assumptions"])
    elif route=="empty":
        changed["additional_assumptions"]=[]
    elif route=="omit_all":
        del changed["additional_assumptions"]
    elif route=="rename":
        changed["additional_assumptions"][-1]["source_id"]="unrelated"
    changed["composition_hash"]=semantic_hash({k:v for k,v in changed.items() if k!="composition_hash"})
    check(changed["identification_bounds"]==c["identification_bounds"],"bounds mutated")
    print("route",route,"entry",entry,"base",base["identification_bounds"][KEY],"narrowed",changed["identification_bounds"][KEY])
    if entry=="catalog":
        try:
            rec=publish(cat,p,changed)
            result=cat.read_for_n9_consumer("field",joint_decision_threshold=F(7,20))
            print("without constraint",old_decision,"resubmitted",result["consumer_decision"])
        except f.F6CompositionError:
            return
        check(result["composed_joint_bounds"] is None,
              "withdrawn bounds published with dependencies "+repr(rec["source_dependencies"]))
    else:
        try:
            issued=r.serve(world,f6_bundle=wrap(changed))
        except r.BLOCK:
            return
        print("issued",issued.n9_ref,sorted(world.svc.claim_sources[issued.n9_ref]))
        joined=r.join(world,issued,r.empirical(world))
        projected=g.project(world,issued)
        raise AssertionError(f"withdrawn bounds survived service, join and projection {joined.selected_option_id} {projected['kind']}")

@pytest.mark.parametrize("authority",["service","catalog"])
@pytest.mark.parametrize("operation",["join","project","persist","serve"])
def test_I04_withdrawal_scope_probe(world,authority,operation):
    p=pair()
    c=compose(p,True)
    cat=world.svc.f6_catalog
    publish(cat,p,c)
    a=r.serve(world,f6_bundle=wrap(c))
    emp=r.empirical(world)
    dec=r.join(world,a,emp)
    g.project(world,a)
    if authority=="catalog":
        cat.withdraw_source("aux:a",reason="probe")
    else:
        world.svc.withdraw_source("aux:a")
    check(read(cat)["composed_joint_bounds"] is None,"missing field withdrawal")
    try:
        if operation=="join":
            r.join(world,a,emp)
        elif operation=="project":
            g.project(world,a)
        elif operation=="serve":
            r.serve(world,f6_bundle=wrap(c))
        else:
            st=n.VersionedPYATDecisionStore(world.tmp/"after")
            g.prior.save_decision(world,st,dec)
            print("cold",b.cold_read(st,dec)["returncode"])
    except r.BLOCK:
        return
    raise AssertionError(f"catalog invalidated but {operation} still available after {authority} withdrawal")

@pytest.mark.parametrize("which",["same_release","different_release"])
def test_I02_survivor_keeps_its_original_release(world,which):
    # Each publication uses matching sealed observations. No bundle is edited.
    cat=world.svc.f6_catalog
    first=pair()
    second=first if which=="same_release" else altered(first)
    initial=publish(cat,first,compose(first),"first")
    try:
        publish(cat,second,compose(second),"second")
    except f.F6CompositionError:
        check(which=="different_release","matching control blocked")
        return
    cat.withdraw_source(first[1].source_id,reason="withdraw other side")
    data=read(cat,"first")
    check(data["composed_joint_bounds"] is None,"first field remained live")
    surviving=data["surviving_sources"][first[0].source_id]
    print("first release",initial["release_dependencies"][0],"returned survivor",surviving["release_ref"])
    check(surviving["release_ref"]==initial["release_dependencies"][0],
          "publishing a second field substituted the first field's surviving source")

@pytest.mark.parametrize("depth",[1,4,12])
def test_control_late_hold_and_no_partial_writes(world,depth):
    # Build an independent link chain, withhold only its inline leaf after initial admission.
    w=g.w
    args=r.boundary(world)
    off=args["offer"]
    sc=deepcopy(off["scope"])
    sc["window"]["area"]="late_private_leaf"
    ref=world.store.put("Scope",sc)
    for _ in range(depth-1):
        ref=world.store.put("Scope",dict(off["scope"],population_ref=ref))
    off["evidence"][0]["source_ref"]=ref
    offref=world.store.put("Offer",off)
    check(world.store.require_typed_ref(offref,frozenset({"Offer"}),public_only=True)==off,"positive lookup")
    for op in ["READ","REPLAY_OFFER"]:
        check(w.evaluate_seam_boundary_request(operation=op,**args)["disposition"]=="ACCEPTED_REPLAY_ONLY","baseline")
    world.store.put("Window",sc["window"],private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        world.store.require_typed_ref(offref,frozenset({"Offer"}),public_only=True)
    for op in ["READ","REPLAY_OFFER"]:
        with pytest.raises(w.WireReverseEdgeError):
            w.evaluate_seam_boundary_request(operation=op,**args)
    _,_,d=b.case(world)
    st=n.VersionedPYATDecisionStore(world.tmp/"privacy")
    with pytest.raises(w.WireReverseEdgeError):
        g.prior.save_decision(world,st,d,offer=off)
    check(not list(st.cas_dir.iterdir()) and not list(st.decisions_dir.iterdir()),"partial write")
