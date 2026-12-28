"""Independent C3 review of the 881-file R10. Synthetic public API witnesses only."""
from copy import deepcopy
from dataclasses import replace
import pytest
import test_REVIEWER_B_C3_R8_CROSSCHECK as x

world, f, r, check = x.world, x.f, x.r, x.check

def rehash(c):
    c["composition_hash"] = x.semantic_hash({k:v for k,v in c.items() if k!="composition_hash"})
    return c

@pytest.mark.parametrize("side",[0,1])
@pytest.mark.parametrize("reporter",["early","late"])
@pytest.mark.parametrize("operation",["first_read","replace","read_twice"])
def test_K01_same_release_first_observation(world,side,reporter,operation):
    # The reporters agree at publication. Only one subsequently signals retirement.
    cat=world.svc.f6_catalog
    p=x.pair()
    c=x.compose(p)
    state={"live":True}
    watched=list(p)
    watched[side]=replace(p[side],is_active=lambda:state["live"])
    order=[("observed",watched),("other",p)]
    if reporter=="late": order.reverse()
    for key,pair in order: x.publish(cat,pair,c,key)
    check(x.read(cat,"other")["composed_joint_bounds"] is not None,"positive read")
    new=x.altered(p) if side==0 else (p[0],x.source("source_B",3,"B","new"))
    replacement=x.compose(new)
    state["live"]=False
    if operation=="replace":
        try:
            pub=x.publish(cat,new,replacement,"other")
        except f.F6CompositionError as exc:
            check("CANNOT_SILENTLY_REPLACE" in str(exc),str(exc))
            return
        raise AssertionError("replacement published on a retired latest edition at version "+str(pub["version"]))
    out=x.read(cat,"other")
    print("reporter",reporter,"side",side,"first",out["state"],out["consumer_decision"])
    if operation=="read_twice":
        state["live"]=True
        out=x.read(cat,"other")
    check(out["composed_joint_bounds"] is None,"retired release yielded active joint bounds")
    check(out["invalidated_by_withdrawn_sources"]==[p[side].source_id],"incorrect retired source")
    check(out["surviving_sources"]=={p[1-side].source_id:p[1-side].summary_dict()},"wrong survivor")

@pytest.mark.parametrize("side",[0,1])
def test_K01_late_retirement_cannot_escape_as_survivor(world,side):
    cat=world.svc.f6_catalog
    p=x.pair()
    c=x.compose(p)
    flags=[True,True]
    a=list(p)
    b=list(p)
    a[side]=replace(p[side],is_active=lambda:flags[0])
    b[1-side]=replace(p[1-side],is_active=lambda:flags[1])
    x.publish(cat,a,c,"early")
    x.publish(cat,b,c,"late")
    flags[:]=[False,False]
    out=x.read(cat,"early")
    check(out["composed_joint_bounds"] is None,"expected loss of support")
    check(not out["surviving_sources"],"retired release returned as surviving evidence")

def extend(p,key):
    c=x.compose(p)
    c[key]=[x.source("source_C",5,"C","extra").summary_dict()]
    return rehash(c)

@pytest.mark.parametrize("key",["sources","source_contributions"])
@pytest.mark.parametrize("when",["before","after","peer","unrelated"])
def test_K02_supplementary_retirement_matches_service(world,key,when):
    p=x.pair()
    cat=world.svc.f6_catalog
    c=extend(p,key)
    a=r.serve(world,f6_bundle=x.wrap(c))
    check("source_C" in world.svc.claim_sources[a.n9_ref],"positive supplemental attribution")
    other=x.compose(p)
    x.publish(cat,p,other,"other")
    if when=="before":
        world.svc.withdraw_source("source_C")
        with pytest.raises(r.HELD): r.serve(world,f6_bundle=x.wrap(c))
        with pytest.raises(f.F6CompositionError): x.publish(cat,p,c)
        return
    pub=x.publish(cat,p,c)
    check(x.read(cat)["composed_joint_bounds"] is not None,"initial positive read")
    if when=="unrelated":
        cat.withdraw_source("unrelated",reason="test")
        x.g.project(world,a)
        check(x.read(cat)["composed_joint_bounds"] is not None,"unrelated withdrawal")
        return
    if when=="peer":
        x.g.peer(world).f6_catalog.withdraw_source("source_C",reason="test")
    else:
        cat.withdraw_source("source_C",reason="test")
    with pytest.raises(r.HELD): x.g.project(world,a)
    check(x.read(cat,"other")["composed_joint_bounds"] is not None,"unrelated field")
    out=x.read(cat)
    print("service",sorted(world.svc.claim_sources[a.n9_ref]),"catalog",pub["source_dependencies"],out["state"])
    check(out["composed_joint_bounds"] is None,"supplement withdrawn but catalog still active")
    check(out["invalidated_by_withdrawn_sources"]==["source_C"],"wrong attribution")

def altered_extra(p,key,case):
    c=extend(p,key)
    row=c[key][0]
    if case=="duplicate_release": row["release_ref"]["content_hash"]=p[0].release_ref.content_hash
    if case=="duplicate_universe": row["source_universe_ref"]["content_hash"]=p[1].source_universe_ref.content_hash
    if case=="duplicate_ancestry":
        c["right_source"]["ancestry_fingerprint"]="shared"
        row["ancestry_fingerprint"]="shared"
    if case=="newline": row["ancestry_fingerprint"]="line1\nline2"
    if case=="carriage": row["ancestry_fingerprint"]="left\rright"
    if case=="bad_token": row["source_id"]=" unwithdrawable "
    if case=="territory": row["territory_iso3"]="LBN"
    if case=="invalid_count": row["event_raw_n"]=12
    if case=="conflicting_alias": c["source_a"]=deepcopy(c["right_source"])
    if case=="mirror": c["source_a"]=deepcopy(c["left_source"])
    return rehash(c)

@pytest.mark.parametrize("key",["source_contributions","sources"])
@pytest.mark.parametrize("case",["duplicate_release","duplicate_universe","bad_token","territory","invalid_count","conflicting_alias","mirror"])
def test_K03_catalog_extended_source_validation(world,key,case):
    p=x.pair()
    c=altered_extra(p,key,case)
    cat=world.svc.f6_catalog
    if case=="mirror":
        r.serve(world,f6_bundle=x.wrap(c))
        x.publish(cat,p,c)
        check(x.read(cat)["composed_joint_bounds"] is not None,"verbatim alias rejected")
        return
    with pytest.raises(r.BLOCK): r.serve(world,f6_bundle=x.wrap(c))
    with pytest.raises(f.F6CompositionError): x.publish(cat,p,c)

@pytest.mark.parametrize("case",["newline","carriage","duplicate_ancestry","valid"])
@pytest.mark.parametrize("entry",["service","catalog"])
def test_K04_supplementary_ancestry(world,case,entry):
    p=x.pair()
    if case=="duplicate_ancestry": p=(p[0],replace(p[1],ancestry_fingerprint="shared"))
    c=altered_extra(p,"sources",case)
    cat=world.svc.f6_catalog
    if case=="valid":
        c["sources"][0]["ancestry_fingerprint"]="valid:distinct"
        rehash(c)
        if entry=="service": r.serve(world,f6_bundle=x.wrap(c))
        else: x.publish(cat,p,c)
        return
    if entry=="service":
        with pytest.raises(r.BLOCK): r.serve(world,f6_bundle=x.wrap(c))
    else:
        with pytest.raises(f.F6CompositionError): x.publish(cat,p,c)

@pytest.mark.parametrize("side",[0,1])
def test_K05_two_distinct_native_releases_cannot_share_a_dependency_key(world,side):
    p=list(x.pair())
    p[side]=replace(p[side],source_id=p[1-side].source_id)
    check(p[0].release_ref.content_hash!=p[1].release_ref.content_hash,"distinct releases required")
    try:
        c=x.compose(p)
    except f.F6CompositionError:
        return
    with pytest.raises(r.BLOCK): r.serve(world,f6_bundle=x.wrap(c))
    try:
        pub=x.publish(world.svc.f6_catalog,p,c)
    except f.F6CompositionError:
        return
    raise AssertionError("distinct sealed native releases aliased in one edition "+repr(pub["source_dependencies"]))

@pytest.mark.parametrize("key",["sources","source_contributions"])
@pytest.mark.parametrize("phase",["early","late","new_release"])
def test_K02_supplementary_release_inactivation(world,key,phase):
    cat=world.svc.f6_catalog
    p=x.pair()
    extra=x.source("source_C",5,"C","extra")
    state={"active":True}
    pair=(replace(extra,is_active=lambda:state["active"]),p[1])
    c=extend(p,key)
    if phase=="late": x.publish(cat,p,c,"supplemented")
    x.publish(cat,pair,x.compose(pair),"native")
    state["active"]=False
    if phase=="early":
        with pytest.raises(f.F6CompositionError): x.publish(cat,p,c,"supplemented")
    elif phase=="late":
        check(x.read(cat,"supplemented")["composed_joint_bounds"] is None,"inactive supplement still serves bounds")
    else:
        c[key]=[x.source("source_C",5,"C","fresh").summary_dict()]
        x.publish(cat,p,rehash(c),"supplemented")
        check(x.read(cat,"supplemented")["composed_joint_bounds"] is not None,"different release poisoned")

@pytest.mark.parametrize("sid",["aux:valid:two","x"*128,"x"*129,"a\nb","../x","HTTPS_ok","in ternal"])
def test_control_token_parity(world,sid):
    try: x.g.w.require_token(sid,"control")
    except r.BLOCK: valid=False
    else: valid=True
    try: f.F6VersionedN9FieldCatalog().withdraw_source(sid,reason="test")
    except f.F6CompositionError: catalog=False
    else: catalog=True
    check(valid==catalog,"token acceptance drift")
