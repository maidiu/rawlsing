"""Independent Reviewer B. Every check runs unchanged with Python optimization.
Set PYTHONPATH to the candidate directory. C3_PLAN_BUNDLE_DIR selects the offline plan.
No author or earlier reviewer test module is imported.
"""
from __future__ import annotations
import ast
from collections import Counter, UserDict
from contextlib import contextmanager
import csv
from dataclasses import asdict, fields, is_dataclass, replace
from fractions import Fraction
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import MappingProxyType, SimpleNamespace
from typing import Mapping
import zipfile
import pytest

import PYAT_N9_N10W_WORLD_SERVICE as W
import PYAT_SEAM_PROPOSED_WIRE_V1 as V
from rawlsing_next.pre553_empirical_objects import semantic_hash

ROOT=Path(W.__file__).resolve().parent
PLAN=Path(os.environ.get("C3_PLAN_BUNDLE_DIR",ROOT.parent / "plan10"))
PINS="1f03039e881b516adc1d2ed7e343204cd48441f7180fa712f857e1ac6970664c"
ABI="1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
COURT=Path(__file__).name
def check(value, message):
    if not value:
        raise AssertionError(message)

def eq(actual,expected,message):
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(f"{message} (actual {str(actual)[:145]!r}, expected {str(expected)[:145]!r})")

def plain(x):
    if isinstance(x,Mapping):
        return {k:plain(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):
        return [plain(v) for v in x]
    return x

def dump(x):
    return json.dumps(plain(x),sort_keys=True,separators=(",",":"),allow_nan=False)

def h(x):
    return hashlib.sha256(x if type(x) is bytes else dump(x).encode()).hexdigest()

def snapshot(root):
    return {f.relative_to(root).as_posix():(('link',os.readlink(f)) if f.is_symlink() else
            'directory' if f.is_dir() else h(f.read_bytes())) for f in root.rglob('*')}

def reject(op,description,exceptions=(ValueError,PermissionError,TypeError),reason=None):
    try:
        op()
    except exceptions as exc:
        if reason is not None:
            check(reason in str(exc),f"{description} returned the wrong refusal {exc}")
        return exc
    raise AssertionError(description+" was accepted")

WIRE_ERRORS=(W.N9N10WHoldError,W.N9N10WDeniedError,W.N9N10WValidationError,V.WireValidationError,V.WireHoldError,V.WireReverseEdgeError)
def refused(op,description):
    return reject(op,description,WIRE_ERRORS)

def frozen(obj,trail=""):
    if is_dataclass(obj):
        check(obj.__dataclass_params__.frozen,trail+" is a mutable dataclass")
        for f in fields(obj):
            frozen(getattr(obj,f.name),trail+"."+f.name)
    elif isinstance(obj,Mapping):
        check(type(obj) is MappingProxyType,trail+" exposes a mutable or aliased mapping")
        for k,v in obj.items():
            frozen(v,trail+"["+str(k)+"]")
    elif isinstance(obj,(tuple,frozenset)):
        for i,v in enumerate(obj):
            frozen(v,trail+f"[{i}]")
    else:
        check(not isinstance(obj,(list,set,bytearray)),trail+" exposes mutable sequence")

def contract(value):
    for key in ("payload_json","content_hash"):
        if hasattr(value,key):
            reject(lambda:replace(value,**{key:"{}" if key=="payload_json" else "0"*64}),
                   type(value).__name__+" accepts a conflicting "+key)
    frozen(value,type(value).__name__)

@contextmanager
def trace():
    old=sys.getprofile()
    entries=Counter()
    edges=Counter()
    def collect(frame,event,_arg):
        if event=="call":
            co=frame.f_code
            name=frame.f_globals.get('__name__','')
            if name.startswith(('rawlsing_next.','PYAT_','UNIVERSAL_','__main__')):
                entries[(name,co.co_qualname)]+=1
                if frame.f_back:
                    edges[(frame.f_back.f_code.co_qualname,co.co_qualname)]+=1
    sys.setprofile(collect)
    try:
        yield entries,edges
    finally:
        sys.setprofile(old)
        if os.environ.get('REVIEW_PROFILE'):
            with open(os.environ['REVIEW_PROFILE'],'a',encoding='utf-8') as out:
                out.write(dump({"calls":[[a,b,c] for (a,b),c in sorted(entries.items())],
                                "edges":[[a,b,c] for (a,b),c in sorted(edges.items())]})+"\n")

def ran(calls,*names):
    missing=set(names)-{q.split('.')[-1] for _,q in calls}
    check(not missing,"missing real calls "+str(sorted(missing)))

def clean_actor_state():
    return sorted(n for n in sys.modules if n.split('.')[0] in
            {'authored_world_handoff','relational_context','temporal_method_candidate'}
            or n.startswith('um_sorok_organism'))

def panels(directory):
    """Three test-only empty CSV panels. No observations, permission or empirical claim."""
    from PYAT_CROSSWAVE_FIELD_HISTORY import EXTERNAL_STRUCTURAL_ESTATE_36
    for i,head in ((20,"iso3,year,value"),(34,"UNIT_MULT,REF_AREA,TIME_PERIOD,INDICATOR"),
                   (36,"iso3,year,indicator_id,value")):
        p=directory/EXTERNAL_STRUCTURAL_ESTATE_36[i]["rel_path"]
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            p.write_bytes(gzip.compress((head+"\n").encode(),mtime=0))

def runtime(directory):
    root=h("stratum-lab")
    release=h("private-edition-7")
    plan=h("authority-map")
    recipient,consumer,use="LAB_RECIPIENT","LAB_CONSUMER","MATERIAL_READ"
    grant=W.G0bAuthorityRecord("scope-22","issuer-lab",recipient,consumer,(use,),
           (root,release),2002,2022,plan,1,"ALLOW")
    reg=W.G0bAuthorityRegistry(frozenset({"issuer-lab"}))
    reg.add_record(grant)
    editions={(root,s):h(["edition",s]) for s in ("spring","winter")}
    wire=V.TypedWireStore()
    directory.mkdir(parents=True,exist_ok=True)
    arc=directory/"panels"
    panels(arc)
    svc=W.N9WorldService(external_archive_root=arc,wire_store=wire,g0b_registry=reg,registered_editions=editions)
    pos=W.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR",release_hash=release)
    fact=svc.register_issued_position(pos)
    rule=lambda tag,mod,effect,opt:W.N9WorldRuleSpec(rule_id=tag,domain="D3",jurisdiction="BHR",
        effective_from=2002,effective_to=2022,known_from=2002,modality=mod,effect_kind=effect,target_option_id=opt)
    rules=(rule("access_rule","MATERIAL_OPPORTUNITY","FACILITATE_OPTION","OPT_PUBLIC_CLINIC_RELIEF"),
           rule("reserve_rule","FORMAL_RULE","COST_SHIFT","OPT_FORMAL_CREDIT_BUFFER"))
    rights={"public_clinic":dict(holder_id="STRATUM_HOUSEHOLD_EARNER",object_id="public_clinic",use="GRANTED",
        exclude="DENIED",redirect="DENIED",sell="DENIED",retain="GRANTED",renew="GRANTED",duration=70,
        refusal_consequence_ref=h("hold"),warrant_ref=h("warrant"))}
    store=W.VersionedPYATDecisionStore(directory/"store")
    asm=W.DataDrivenN9WorldAssembler(svc,store)
    return SimpleNamespace(**locals())

def manifest(c,**edits):
    kwargs=dict(world_id="island",world_root=c.root,edition_id="spring",edition_epoch=1,
        jurisdiction_iso3="BHR",as_of=2006,known_at=2008,recipient_id=c.recipient,consumer_id=c.consumer,
        use_code=c.use,plan_sha256=c.plan,selected_release_windows={"source-7":(2002,2022)},
        material_inputs={"service":"open","weights":{"first":[1,3]}},selected_parent_digests={"F5":h("load")},
        constituent_source_ids=("slice-alpha","slice-beta"))
    return W.GeneralWorldAssemblyManifest(**(kwargs|edits))

def assemble(c,man=None,*,prohibited=False,**edits):
    rules=c.rules
    if prohibited:
        rules=(replace(rules[0],modality="ACTUAL_ENFORCEMENT",effect_kind="PROHIBIT_OPTION"),rules[1])
    return c.asm.assemble_and_serve_general_world(man or manifest(c,**edits),position_candidate=c.fact,
        position_input_for_replay=c.pos,rules=rules,rights_by_object=c.rights)["served_bundle"]

def slice_args(c,count=13,prefix=("day","zone")):
    predicate=h({"prefix":prefix})
    query=h(["request",prefix,count])
    data=dump({"scope":prefix,"balance":[count,23-count]}).encode()
    risk={"n":23,"conds":list(prefix)}
    admission=W.QualifiedN10EAdmissionRecord(admission_id="slice-"+query[:12],wave_id="SRC03",
        query_hash=query,risk_set_digest=h(risk),release_hash=c.release,use_code=c.use,grant_id=c.grant.grant_id,
        target_ids=("q103",),conditioner_ids=prefix,modifier_ids=("scale_a",),condition_predicate_hash=predicate,
        consumer_id=c.consumer,recipient_id=c.recipient,product_digest=h(data),active_family_ids=("F4","F8"),
        ballot_id="edition-7-ballot",branch_id="visited")
    def mass(n):
        f=Fraction(n,23)
        return {"count":n,"denominator":23,"mass_q":[f.numerator,f.denominator]}
    return dict(admission_record=admission,slice_cells={"1":count,"4":23-count},slice_denominator=23,
        negative_partition={"DK_98":0},minority_branches={"MAJORITY_GOOD_NATION_GOOD_FAMILY":mass(count),
        "CONTRADICTORY_GOOD_NATION_BAD_FAMILY":mass(23-count)},product_bytes_or_digest=data,
        risk_set_spec=risk,wire_store=c.wire,g0b_registry=c.reg,plan_sha256=c.plan,recipient_id=c.recipient,
        consumer_id=c.consumer,use_code=c.use,query_hash=query,release_hash=c.release,
        expected_target_ids=admission.target_ids,expected_conditioner_ids=prefix,expected_modifier_ids=admission.modifier_ids,
        expected_condition_predicate_hash=predicate,expected_ballot_id=admission.ballot_id,
        expected_branch_id=admission.branch_id,query_time=2006)

def serve(c,*args):
    return W.serve_qualified_noncanary_n10e_slice(**slice_args(c,*args))

def join_args(c,w,e,tag="checkpoint",**changes):
    ax=W.LazyAxisOwnerRegistry({"bearer":W.AxisOwnerStateSpec("bearer","PRESENT","HOUSEHOLD_PRIMARY_EARNER")})
    return dict(decision_store=c.store,wire_store=c.wire,n9_service=c.svc,g0b_registry=c.reg,version_label=tag,
        n9_bundle=w,n10e_bundle=e,subject_ref=h("seat"),expected_roster_ref=h("register"),
        actual_roster_ref=h("register"),requested_axes=("bearer",),axis_owner_registry=ax,
        recipient_id=c.recipient,consumer_id=c.consumer,use_code=c.use,plan_sha256=c.plan,policy_ref=h("policy"),
        authority_epoch=1,n10e_query_time=2006,request_nonce="nonce-"+tag)|changes

def join(c,w,e,tag="checkpoint",**changes):
    return W.join_and_persist_n10w_service_decision(**join_args(c,w,e,tag,**changes))

def reopened(c,ref,warm=False):
    store=c.store if warm else W.VersionedPYATDecisionStore(c.store.store_dir)
    return W.reopen_and_audit_17_key_decision_envelope(store,ref,g0b_registry=c.reg,
        expected_plan_sha256=c.plan,prefer_warm_cache=warm)

def command(*args):
    flag=["-O"] if sys.flags.optimize else []
    return subprocess.run([sys.executable,"-B",*flag,str(Path(W.__file__).resolve()),*map(str,args)],
        cwd=ROOT,capture_output=True,text=True,timeout=80)

def cli(c,ref,editions):
    return command("produce-world","--store-dir",c.store.store_dir,"--n9-ref",ref,"--read-key","service",
        "--editions-json",editions,"--archive-root",c.arc)

def editions_doc(c):
    return [dict(world_root=k,edition_id=v,edition_digest=d) for (k,v),d in sorted(c.editions.items())]

def test_vv06_07_08_09_cold_positive(tmp_path):
    eq(clean_actor_state(),[],"actor-side import before N9")
    with trace() as (calls,edges):
        c=runtime(tmp_path)
        w=assemble(c)
        e=serve(c)
        res=join(c,w,e)
        req=res["decision_ref"]
        check(e.n10e_ref in c.wire._withheld_private_refs,"N10E was not withheld")
        for warm in (True,False):
            read=reopened(c,req,warm)
            check(req in dump(read),"wrong decision on reopen")
        fresh=W.DataDrivenN9WorldAssembler(c.svc,W.VersionedPYATDecisionStore(c.store.store_dir))
        data=fresh.cold_reopen_and_read_world_material(w.n9_ref,"service")
        eq(data["material_value"],"open","canonical material reader")
        eq(data["actor_side_effects"],0,"N9 actor effects")
    ran(calls,"assemble_and_serve_general_world","read_general_world_material_value",
        "bind_general_n9_world_material_view","serve_qualified_noncanary_n10e_slice",
        "verify_qualified_n10e_provider_admission","join_and_persist_n10w_service_decision",
        "evaluate_n10w_world_conditioned_decision","reopen_and_audit_17_key_decision_envelope","read_decision")
    ed=tmp_path/"registry.json"
    ed.write_text(dump(editions_doc(c)))
    out=cli(c,w.n9_ref,ed)
    eq(out.returncode,0,"world CLI "+out.stderr[-320:])
    eq(json.loads(out.stdout)["material_value"],"open","world CLI material")
    out=command("serve-n10w","--store-dir",c.store.store_dir,"--decision-ref",req,"--expected-plan-sha256",c.plan)
    eq(out.returncode,0,"decision CLI "+out.stderr[-320:])
    check(req in out.stdout,"cold serving returned a different decision")
    eq(clean_actor_state(),[],"actor import during N9/N10W")

@pytest.mark.parametrize("raw",['{"a":{"epoch":1,"epoch":2}}','{"a":NaN}','{"a":Infinity}',
    '{"a":-Infinity}','{"a":1e999}','{"a":0.75}',None],ids=["dupe","nan","positive-inf","negative-inf","overflow","decimal","oversize"])
def test_vv11_store_json(tmp_path,raw):
    if raw is None:
        raw='{"a":"'+'x'*(17*1024**2)+'"}'
    p=tmp_path/"index.json"
    p.write_text(raw)
    refused(lambda:W._safe_parse_store_json(p,"INDEX"),"invalid or oversized JSON")

@pytest.mark.parametrize("which",["root","ancestor","dangling","intermediate","child","entry","symlink-json"])
def test_vv11_no_file_aliases(tmp_path,which):
    actual=tmp_path/"actual"
    actual.mkdir()
    alias=tmp_path/"alias"
    alias.symlink_to(actual,target_is_directory=True)
    file=actual/"record"
    file.write_text('{"k":0}')
    inner=actual/"inner"
    inner.mkdir()
    (actual/"side").symlink_to(inner,target_is_directory=True)
    (actual/"lost").symlink_to(actual/"absent")
    (actual/"alias-file").symlink_to(file)
    if which=="child":
        (actual/"cas").symlink_to(inner,target_is_directory=True)
    calls={"root":lambda:W.VersionedPYATDecisionStore(alias),
           "ancestor":lambda:W.VersionedPYATDecisionStore(alias/"next"),
           "dangling":lambda:W._check_no_symlink_chain(actual,"lost"),
           "intermediate":lambda:W._check_no_symlink_chain(actual,"side/record"),
           "child":lambda:W.VersionedPYATDecisionStore(actual),
           "entry":lambda:W._check_no_symlink_chain(actual,"alias-file"),
           "symlink-json":lambda:W._safe_parse_store_json(alias/"record","READ")}
    old=snapshot(actual)
    refused(calls[which],"filesystem alias "+which)
    eq(snapshot(actual),old,"filesystem alias left effects")

@pytest.mark.parametrize("name,bad",[
    ("world_edition_epochs.json",{"root":True}),("dropped_world_releases.json",{"data":False}),
    ("withdrawn_world_sources.json",[9]),("invalidated_refs.json",{"not":"a-list"}),
    ("dependency_graph.json",{"entry":"not-a-list"})])
def test_vv11_store_metadata(tmp_path,name,bad):
    c=runtime(tmp_path)
    (c.store.store_dir/name).write_text(dump(bad))
    def consume():
        ds=W.VersionedPYATDecisionStore(c.store.store_dir)
        a=W.DataDrivenN9WorldAssembler(c.svc,ds)
        a._load_dropped_releases()
        a._sync_persisted_withdrawals()
        ds._load_dep_graph()
    refused(consume,name+" silently discarded or coerced a corrupt value")

def test_vv11_manifest_no_alias(tmp_path):
    c=runtime(tmp_path)
    table={"level":[1,{"scale":[2,3]}]}
    windows={"r":(2002,2022)}
    parents={"F7":h("original")}
    m=manifest(c,material_inputs=table,selected_release_windows=windows,selected_parent_digests=parents)
    table["level"][1]["scale"].clear()
    windows.clear()
    parents["F7"]=h("substituted")
    eq(plain(m.material_inputs),{"level":[1,{"scale":[2,3]}]},"manifest changed through its input")
    eq(list(m.selected_release_windows),["r"],"release roster alias")
    eq(m.selected_parent_digests["F7"],h("original"),"parent mapping alias")
    contract(m)

def test_vv06_edition_cut_regression(tmp_path):
    c=runtime(tmp_path)
    assemble(c)
    before=snapshot(c.store.store_dir)
    refused(lambda:assemble(c,as_of=2006,known_at=2007,edition_epoch=2,edition_id="winter"),
        "higher epoch with a regressing cut")
    eq(snapshot(c.store.store_dir),before,"rollback modified persistent state")

def test_vv06_stale_writer(tmp_path):
    c=runtime(tmp_path)
    stale=runtime(tmp_path)
    assemble(c,edition_epoch=4)
    old=snapshot(c.store.store_dir)
    refused(lambda:assemble(stale,edition_epoch=1),"stale writer regressed an already published edition")
    eq(snapshot(c.store.store_dir),old,"stale writer changed active state")

def test_vv06_explicit_historical_bounds(tmp_path):
    c=runtime(tmp_path)
    n=assemble(c,selected_release_windows={"feed":(2005,2012)})
    c.asm.drop_selected_release("feed",dropped_at_cut=2009)
    def query(**k):
        return c.asm.cold_reopen_and_read_world_material(n.n9_ref,"service",**k)
    refused(query,"live call to dropped release")
    eq(query(mode="HISTORICAL_AS_OF",historical_query_time=2007)["material_value"],"open","historical grant")
    refused(lambda:query(mode="HISTORICAL_AS_OF",historical_query_time=2009),"read at drop")
    refused(lambda:query(mode="HISTORICAL_AS_OF",historical_query_time=2003),"historical read outside release")

@pytest.mark.parametrize("what",["constituents","cut","material","extra","clock-bool"])
def test_vv06_independent_tuple_binding(tmp_path,what):
    c=runtime(tmp_path)
    n=assemble(c)
    path=c.store.store_dir/"general_n9_worlds"/(n.n9_ref+".json")
    obj=json.loads(path.read_bytes())
    if what=="constituents":
        obj["constituent_source_ids"]=["unrelated"]
    elif what=="extra":
        obj["field_not_authorized"]=1
    elif what=="clock-bool":
        obj["edition_epoch"]=True
    else:
        from rawlsing_next.pre553_universal_world_binding import bind_general_n9_world_material_view
        if what=="cut":
            obj["as_of"]=2005
        else:
            obj["material_inputs"]["service"]="relabelled"
        view=bind_general_n9_world_material_view(world_root=c.root,edition_id=obj["edition_id"],
            as_of_cut=obj["as_of"],known_at_cut=obj["known_at"],material_values=obj["material_inputs"],
            selected_release_ids=sorted(obj["selected_release_windows"]),selected_parent_digests=obj["selected_parent_digests"])
        obj["world_view_hash"]=view.content_hash
    obj.pop("envelope_hash")
    obj["envelope_hash"]=h(obj)
    path.write_text(dump(obj))
    refused(lambda:c.asm.cold_reopen_and_read_world_material(n.n9_ref,"service"),
        "rehashing the outer wrapper hid a conflicting "+what)

def test_vv06_withdrawal_cold(tmp_path):
    c=runtime(tmp_path)
    w=assemble(c)
    c.asm.withdraw_world_constituent_source("slice-beta")
    x=runtime(tmp_path)
    refused(lambda:x.asm.cold_reopen_and_read_world_material(w.n9_ref,"service",
            mode="HISTORICAL_AS_OF",historical_query_time=2006),"withdrawn constituent after cold start")

@pytest.mark.parametrize("what",["drop","withdrawal"])
def test_vv06_08_live_join_after_revocation(tmp_path,what):
    c=runtime(tmp_path)
    w=assemble(c)
    e=serve(c)
    other=runtime(tmp_path)
    if what=="drop":
        other.asm.drop_selected_release("source-7",dropped_at_cut=2008)
    else:
        other.asm.withdraw_world_constituent_source("slice-beta")
    old=snapshot(c.store.store_dir)
    refused(lambda:join(c,w,e),"independent revocation lost before join "+what)
    eq(snapshot(c.store.store_dir),old,"revoked join changed state")

@pytest.mark.parametrize("field",["query_hash","risk_set_digest","release_hash","use_code","grant_id",
                                 "conditioner_ids","consumer_id","product_digest"])
def test_vv07_each_determinant(tmp_path,field):
    c=runtime(tmp_path)
    params=slice_args(c)
    adm=params["admission_record"]
    v=getattr(adm,field)
    replacement=("new",) if type(v) is tuple else (h("different") if len(v)==64 else "different")
    params["admission_record"]=replace(adm,**{field:replacement})
    refused(lambda:W.serve_qualified_noncanary_n10e_slice(**params),"changed "+field)
    eq(len(c.wire._issued_n10e),0,"refused admission became active")

def test_vv07_nominal_and_strict(tmp_path):
    c=runtime(tmp_path)
    params=slice_args(c)
    for edits in ({"admission_record":None},{"admission_record":SimpleNamespace(**asdict(params["admission_record"]))},
                  {"slice_denominator":True},{"authority_epoch":True},{"query_time":True},{"revoked":1},
                  {"slice_cells":{"1":True,"4":22}},{"negative_partition":{"NA":False}}):
        refused(lambda:W.serve_qualified_noncanary_n10e_slice(**(params|edits)),"non-nominal private slice")
    eq(c.wire._issued_n10e,set(),"denied slice registered")

@pytest.mark.parametrize("what",["country","clock","support","visibility"])
def test_vv07_08_bound_service_fields(tmp_path,what):
    c=runtime(tmp_path)
    w,e=assemble(c),serve(c)
    kwargs={}
    if what=="country":
        e=replace(e,country_code=72)
    elif what=="clock":
        kwargs["n10e_query_time"]=2007
    elif what=="support":
        e=replace(e,minority_branches={"fabricated":{"count":True,"mass_q":[1,1],"denominator":True}})
    else:
        c.wire._withheld_private_refs.discard(e.n10e_ref)
    old=snapshot(c.store.store_dir)
    refused(lambda:join(c,w,e,**kwargs),"unbound private parent "+what)
    eq(snapshot(c.store.store_dir),old,"denied join altered disk")

@pytest.mark.parametrize("case",["missing_n9","missing_n10e","standin","time","actor","plan","roster","epoch"])
def test_vv08_half_join_atomic(tmp_path,case):
    c=runtime(tmp_path)
    w,e=assemble(c),serve(c)
    kwargs=join_args(c,w,e)
    changes=[{"n9_bundle":None},{"n10e_bundle":None},{"n10e_bundle":dict(e.n10e_record)},
        {"n10e_query_time":3000},{"actor_standin_payload":{}},{"plan_sha256":h("unknown")},
        {"actual_roster_ref":h("other")},{"authority_epoch":False}]
    kwargs.update(changes[["missing_n9","missing_n10e","standin","time","actor","plan","roster","epoch"].index(case)])
    before=snapshot(c.store.store_dir)
    refused(lambda:W.join_and_persist_n10w_service_decision(**kwargs),case)
    eq(snapshot(c.store.store_dir),before,case+" changed on-disk contents")

def test_vv08_receipt_replay_without_caller_set(tmp_path):
    c=runtime(tmp_path)
    w=assemble(c)
    join(c,w,serve(c))
    other=runtime(tmp_path)
    w2=assemble(other)
    e2=serve(other,8,("new",))
    before=snapshot(c.store.store_dir)
    refused(lambda:join(other,w2,e2,"copy",request_nonce="nonce-checkpoint",consumed_request_nonces=set()),
            "same receipt used with a fresh nonce set")
    eq(snapshot(c.store.store_dir),before,"replayed receipt left an index")

def test_vv08_transaction_io_failure(tmp_path,monkeypatch):
    c=runtime(tmp_path)
    w,e=assemble(c),serve(c)
    before=snapshot(c.store.store_dir)
    orig=W._atomic_write
    def fail_once(dst,raw):
        if dst.parent.name=="issuances":
            raise OSError("simulated full storage at issuance")
        return orig(dst,raw)
    monkeypatch.setattr(W,"_atomic_write",fail_once)
    reject(lambda:join(c,w,e),"storage failure not propagated",(OSError,*WIRE_ERRORS))
    after=snapshot(c.store.store_dir)
    eq(sorted(set(after)-set(before)),[],"orphaned writes before failed issuance")
    eq(after,before,"existing file drift during rollback")

def test_vv08_invalid_cli_is_read_only(tmp_path):
    dst=tmp_path/"missing"
    old=snapshot(tmp_path)
    result=command("serve-n10w","--store-dir",dst,"--decision-ref","malformed")
    check(result.returncode!=0,"invalid CLI accepted")
    eq(snapshot(tmp_path),old,"denied serve-n10w created a partial store")

def test_vv06_cli_duplicate_keys(tmp_path):
    c=runtime(tmp_path)
    w=assemble(c)
    p=tmp_path/"editions.json"
    p.write_text(dump(editions_doc(c)).replace('"edition_id":','"edition_id":"ignored","edition_id":',1))
    old=snapshot(c.store.store_dir)
    result=cli(c,w.n9_ref,p)
    check(result.returncode!=0,"duplicate edition key reached live service")
    eq(snapshot(c.store.store_dir),old,"denied produce-world changed the store")

@pytest.mark.parametrize("warm",[True,False])
def test_vv09_all_17_keys(tmp_path,warm):
    c=runtime(tmp_path)
    x=join(c,assemble(c),serve(c))
    ref=x["decision_ref"]
    path=c.store.decisions_dir/(ref+".json")
    saved=path.read_bytes()
    env=json.loads(saved)
    eq(len(env),17,"original envelope dimensions")
    failure=[]
    for what in sorted(env)+["unknown"]:
        altered=dict(env)
        if what=="unknown":
            altered["extra"]=0
        else:
            altered.pop(what)
        path.write_bytes(V.canonical_wire_bytes(altered))
        try:
            reopened(c,ref,warm)
        except WIRE_ERRORS:
            pass
        else:
            failure.append(what)
        finally:
            path.write_bytes(saved)
    eq(failure,[],"changed envelope accepted on "+("warm" if warm else "cold")+" read")

@pytest.mark.parametrize("warm",[True,False])
def test_vv09_parent_cas_and_epoch(tmp_path,warm):
    c=runtime(tmp_path)
    w,e=assemble(c),serve(c)
    ref=join(c,w,e)["decision_ref"]
    for kind,key in (("N9",w.n9_ref),("N10E",e.n10e_ref),("Decision",ref)):
        p=c.store.cas_dir/(kind+"__"+key+".json")
        original=p.read_bytes()
        p.write_bytes(b"{}")
        try:
            refused(lambda:reopened(c,ref,warm),"modified CAS "+kind)
        finally:
            p.write_bytes(original)
    c.reg.advance_epoch(2)
    refused(lambda:reopened(c,ref,warm),"stale G0B registry")

@pytest.mark.parametrize("cause",["release","constituent"])
def test_vv09_replay_rechecks_recalls(tmp_path,cause):
    c=runtime(tmp_path)
    w,e=assemble(c),serve(c)
    ref=join(c,w,e)["decision_ref"]
    if cause=="release":
        c.asm.drop_selected_release("source-7",dropped_at_cut=2008)
    else:
        c.asm.withdraw_world_constituent_source("slice-alpha")
    for warm in (False,True):
        refused(lambda:reopened(c,ref,warm),"recall lost across decision replay "+cause)

# T49. The F1 and closure are separately sealed. The source, receiver and
# intervening channel can be exchanged independently of the scalar measures.
from rawlsing_next import m1_temporal_v554_admission_dedup as M1
from rawlsing_next import m2_v555_atomic_route as M2
from rawlsing_next import m3_v556_higher_order_structural as M3
import UNIVERSAL_STRUCTURAL_EXPLANATION as U04

def temporal(tag):
    def fact(family,material,**flags):
        name=family.lower()
        key="urn:rawlsing:v554:"+name+":sha256:"+M1.semantic_hash(material)
        return {"family":family,"material":material,name+"_id":key,**flags}
    f1=fact("F1",{"target_use":M2.TARGET_USE,"period":tag},state="ELIGIBLE")
    f2=fact("F2",{"observation":tag},disposition="ELIGIBLE")
    b1=fact("B1",dict(f1_id_or_null=f1["f1_id"],allowed_v555_structural_use=True,
              decision_state="ELIGIBLE",sorted_f2_ids=[f2["f2_id"]]),allowed_v555_structural_use=True)
    return M1.M1Evaluation(contract_id=M1.M1_CONTRACT_ID,decision_state=M1.M1DecisionState.ELIGIBLE,
           reason="temporal receipt",governed_use_id=M2.TARGET_USE,required_basis_kind="TEMPORAL",
           support_count=1,canonical_basis_semantic_id=f1["f1_id"],f1=f1,f2=(f2,),b1=b1,
           direct_v557_handoff=None,rejected_or_reference_only_basis_refs=())

def ref(label,kind):
    return dict(kind=kind,object_id=label,content_hash=h([kind,label]))

def route_spec():
    return dict(topology="directed",mediation="shared gate",timed_opportunity=dict(window_start=3,window_end=8),
                burden=[2,5],buffering=[1,8],amplification=Fraction(7,9),deflection=[4,11])

def route_args(tag="morning",src="west",mid="siding",dst="east",kind="STRUCTURAL_CHANNEL"):
    m=temporal(tag)
    body=dict(f1_id=m.f1["f1_id"],f1_content_hash=M1.semantic_hash(m.f1),
              source_structural_position_ref=ref(src,"STRUCTURAL_POS"),structural_channel_ref=ref(mid,kind),
              receiving_structural_position_ref=ref(dst,"STRUCTURAL_POS"),closure_authority_ref=ref("council","CLOSURE_AUTH"))
    req=dict(f1_reference_closure={**body,"closure_content_hash":M1.semantic_hash(body)},
             channel_structural_role_id=M2.CHANNEL_STRUCTURAL_ROLE_ID,receiving_constraint_kind=M2.RECEIVING_CONSTRAINT_KIND,
             producer_allowed_uses=("CONTEXT",),v556_higher_order_semantics_required=True,v557_publication_authority=None)
    for authority in ("authority","rule","shape"):
        base="ROUTE_"+authority.upper()
        req["route_"+authority+"_ref"]=dict(id=getattr(M2,base+"_ID"),version=getattr(M2,base+"_VERSION"),content_hash=h(base))
    return m,req

def route(*args,**kw):
    return M2.bind_v555_seven_field_atomic_route(*route_args(*args),seven_field_spec=route_spec(),**kw)

def test_vv02_order_has_downstream_meaning():
    with trace() as (calls,edges):
        rr=[route("morning",*p) for p in (("west","siding","east"),("east","siding","west"),("west","east","siding"))]
        views=[r.dereference_for_downstream_reader() for r in rr]
    ran(calls,"evaluate_m2_v555_atomic_route","bind_v555_seven_field_atomic_route","dereference_for_downstream_reader")
    eq(len({v["route_applicability_signature"] for v in views}),3,"permutation lost")
    eq(len({v["aggregate_total_q"] for v in views}),1,"total changed")
    for view,expected in zip(views,[("west","siding","east"),("east","siding","west"),("west","east","siding")]):
        eq(tuple(x["binding"]["object_id"] for x in view["ordered_participants"]),expected,"reordered position")
        eq(tuple(x["role"] for x in view["ordered_participants"]),("SOURCE","MEDIATION_LOCUS","RECEIVER"),"lost role")
        eq(view["seven_fields"]["mediation"].split(":")[-1],expected[1],"mediation not bound")
        frozen(view)
    eq(clean_actor_state(),[],"actor loaded by M2")

@pytest.mark.parametrize("bad",("noncomparable","inferred","blank","missing","repeat","repeat-prior","alias","count","kind"))
def test_vv02_undeclared_or_repeated_role(bad):
    m,req=route_args(mid={"blank":" ","alias":"west"}.get(bad,"siding"),
                      kind="STRUCTURAL_POS" if bad=="kind" else "STRUCTURAL_CHANNEL")
    if bad=="missing":
        del req["f1_reference_closure"]["receiving_structural_position_ref"]
    if bad=="count":
        m=replace(m,support_count=True)
    flags=dict(prior_causal_channel_ids={"repeat":("siding",),"repeat-prior":("g1","g1")}.get(bad,()),
               topology_comparable=bad!="noncomparable",inferred_participants_present=bad=="inferred")
    reject(lambda:M2.bind_v555_seven_field_atomic_route(m,req,seven_field_spec=route_spec(),**flags),bad)

@pytest.mark.parametrize("field",M2.V555_SEVEN_FIELDS)
def test_vv02_seven_fields_are_exact_and_complete(field):
    spec=route_spec()
    m,req=route_args()
    op=lambda:M2.bind_v555_seven_field_atomic_route(m,req,seven_field_spec=spec)
    del spec[field]
    reject(op,"omitted "+field)
    bad=([False,True," ",["gate","gate"]] if field in ("topology","mediation") else
         [dict(window_start=x,window_end=3) for x in (True,4,1.5)] if field=="timed_opportunity" else
         [False,0.5,float('nan'),float('inf'),[1,False],[1,0],[-1,2],{"value":[1,2],"mediator":"siding"}])
    for val in bad:
        spec[field]=val
        reject(op,"noncanonical "+field)

def reseal_route(r,**changes):
    current=json.loads(r.payload_json)
    current.update(plain(changes))
    current["route_applicability_signature"]=M1.semantic_hash({k:current[k] for k in
          ("canonical_route_identity_hash","seven_fields","ordered_participants")})
    return replace(r,**changes,route_applicability_signature=current["route_applicability_signature"],
                   payload_json=dump(current),content_hash=M1.semantic_hash(current))

@pytest.mark.parametrize("bad",("route_id","foreign","swap","opportunity","rational","mediation","substitution"))
def test_vv02_rehashed_route_must_match_verified_roster(bad):
    r=route()
    spec=plain(r.seven_fields)
    parts=plain(r.ordered_participants)
    if bad=="substitution":
        bogus=replace(r.m2_evaluation,route=route("later").m2_evaluation.route)
        reject(lambda:replace(r,m2_evaluation=bogus),bad)
        return
    if bad=="foreign":
        parts[-1]["binding"]=ref("unlisted","STRUCTURAL_POS")
    if bad=="swap":
        parts.reverse()
    if bad=="opportunity":
        spec["timed_opportunity"]["window_start"]=True
    if bad=="rational":
        spec["burden"]=[True,5]
    if bad=="mediation":
        spec["mediation"]="shared gate:unlisted"
    reject(lambda:reseal_route(r,route_id="elsewhere" if bad=="route_id" else r.route_id,
                              ordered_participants=tuple(parts),seven_fields=spec),bad)

def test_vv11_route_defensive_copy_and_provenance():
    spec=route_spec()
    r=M2.bind_v555_seven_field_atomic_route(*route_args(),seven_field_spec=UserDict(spec))
    spec["burden"][0]=8
    eq(r.seven_fields["burden"],(2,5),"aliased caller")
    contract(r)

def accounts():
    pairs=(("signal",("stop","go")),("access",("shut","free")))
    def one(name,left,right):
        return U04.StructuralAccount(name,pairs,(U04.Equation("access",("signal",),
                  ((("stop",),left),(("go",),right))),))
    return (one("phase","shut","free"),one("fixed","free","free"),one("parallel","shut","free"))

def alternatives():
    return (U04.ActionScenario("set_stop",(("signal","stop"),),("access",)),)

def profile(rivals=None,obs=None,**kw):
    opts=dict(motif_tag="shared_gate",ordered_role_slots=(("ENTRY","line1"),("EXIT","line2")),
              history_prerequisite_ids=("archive",),causal_edge_credits=("one","two"))
    opts.update(kw)
    return U04.evaluate_structural_motif_and_rival_accounts(rivals or accounts(),obs or {"access":"free"},alternatives(),**opts)

def packet(history=None,motif="relay",routes=None,rivals=None):
    rr=routes or (route(),route("evening","south","latch","north"))
    roles=("INITIATING_CHANNEL","BUFFERING_CHANNEL")
    version="1.0.0"
    schema=dict(schema_id="GATE_STATE",schema_version=version,semantic_class="OBJECTIVE_STRUCTURAL_RESULT",
       root=dict(type="object",semantic_role="OBJECTIVE_STRUCTURAL_RELATION",
                 fields={"status":dict(type="string",semantic_role="OBJECTIVE_STATUS",allowed_values_or_unbounded_marker=("OPEN",))},
                 required=("status",),additional_fields=False))
    binding=dict(binding_id="BINDING",binding_version=version,authorization_state="AUTHORIZED_CURRENT",
          bound_rule_id="REGULATE",bound_rule_version=version,
          result_schema_ref=dict(kind=M3.RESULT_SCHEMA_REF_KIND,object_id="GATE_STATE@"+version,content_hash=M3.semantic_hash(schema)),
          result_semantic_owner_ref=ref("source","SEMANTIC_OWNER"),
          result_semantic_owner_current_selection_ref=ref("selection","OWNER_SELECTION"),
          semantic_jurisdiction=M3.RESULT_JURISDICTION,actor_indexing_mode="NO_ACTOR_INDEX",
          person_state_semantics="FORBIDDEN",result_schema=schema)
    binding["binding_content_hash"]=M3.semantic_hash(dict(binding,contract_id=M3.M3_CONTRACT_ID))
    rc=dict(kind=M3.RESULT_CONTRACT_BINDING_REF_KIND,object_id="BINDING@"+version,content_hash=binding["binding_content_hash"])
    rule=dict(rule_id="REGULATE",rule_version=version,semantic_family="V556_ATTRACTOR_PREREQUISITE",
              participant_roles=list(roles),participant_order_policy="ORDERED",minimum_cardinality=2,
              maximum_cardinality_or_unbounded_marker=2,multiplicity_policy="EXACT_ROLE_OCCURRENCE",
              same_route_reuse_policy="FORBIDDEN",source_composition_policy="NONE_BY_DEFAULT",
              allowed_typed_outcome_states=["DENIED","SUPPORTED","VALID_EMPTY"],producer_allowed_uses=["CONTEXT"],
              result_contract_binding_ref=rc)
    digest=M3.semantic_hash(dict(rule,contract_id=M3.M3_CONTRACT_ID))
    rule.update(authority_id="STATION",authority_version=version,authority_content_hash=h("STATION"),rule_content_hash=digest)
    people=tuple(dict(v555_route_identity_ref=dict(kind=M2.SEMANTIC_FAMILY,object_id=r.route_id,
                   content_hash=M3.semantic_hash(r.m2_evaluation.route)),role=role,ordinal_or_null=i,
                   multiplicity_index=0,source_universe_ref=ref("network","SOURCE_UNIVERSE"))
                 for i,(r,role) in enumerate(zip(rr,roles),1))
    req=dict(higher_order_semantics_required=True,rule_authority=rule,participant_bindings=people,
             source_composition_authority=None,result_contract_binding=binding,
             governed_result=dict(state="SUPPORTED",semantic_payload=dict(status="OPEN")),intended_use="CONTEXT")
    return M3.preserve_v556_prerequisites_and_rivals(rr,req,
             active_rule_keys=(("STATION",version,h("STATION"),"REGULATE",version,digest),),
             active_source_composition_keys=(),active_result_contract_refs=(rc,),motif_tag=motif,
             history_prerequisite_refs=(history or ref("prior_access","POSITIONAL_BARRIER"),),
             rival_accounts=rivals or accounts(),rival_observations={"access":"free"},rival_scenarios=alternatives())

def test_vv03_all_undefeated_rivals_reach_reader():
    ac=accounts()
    with trace() as (calls,edges):
        out=packet(rivals=ac)
        reverse=packet(rivals=ac[::-1])
        view=out.dereference_at_downstream_reader()
    ran(calls,"evaluate_structural_motif_and_rival_accounts","preserve_v556_prerequisites_and_rivals",
        "evaluate_m3_v556_higher_order_structural","begin_rival_prediction","abduce","dereference_at_downstream_reader")
    eq(view["undefeated_rival_account_ids"],tuple(sorted(a.id for a in ac)),"omitted or unordered rival")
    eq(out.content_hash,reverse.content_hash,"rival permutation changes evidence")
    eq(out.ordered_participant_roles,tuple(view["ordered_participant_roles"]),"lost role order")
    frozen(view)

def test_vv03_explicit_falsification_is_bound():
    ac=accounts()
    with trace() as (calls,edges):
        defeated=profile(obs={"signal":"stop","access":"shut"})
        other=profile(obs={"access":"shut"})
    eq(defeated.eliminated_account_ids,(ac[1].id,),"account eliminated without contradiction")
    eq(set(defeated.undefeated_account_ids),{ac[0].id,ac[2].id},"equifinal accounts")
    check(defeated.content_hash!=other.content_hash,"different falsifying observation sets collapsed")
    contract(defeated)

def test_vv03_scope_mismatch_is_not_falsification():
    out=profile(obs={"absent_field":"open"})
    eq(out.eliminated_account_ids,(),"lack of vocabulary is not falsifying evidence")

@pytest.mark.parametrize("label",["trait","disposition","Propensity","attitude","character","actor-owned internal","actor_internal_state","psychological"])
def test_vv03_structural_history_not_person_state(label):
    packet()
    for obj in (ref("shift",label),ref(label,"POSITIONAL_BARRIER")):
        reject(lambda:packet(history=obj),"projection "+label,(ValueError,))
    reject(lambda:profile(motif_tag=label),"personal motif "+label,(ValueError,))

def test_vv03_ordered_route_semantics_survive_m3():
    left=route()
    s=route_spec()
    s["timed_opportunity"]["window_end"]=10
    varied=M2.bind_v555_seven_field_atomic_route(*route_args(),seven_field_spec=s)
    right=route("evening","south","latch","north")
    a,b,c=[packet(routes=rr) for rr in ((left,right),(varied,right),(right,left))]
    eq(a.ordered_participant_roles,b.ordered_participant_roles,"unrelated role drift")
    eq(len({p.dereference_at_downstream_reader()["applicability_digest"] for p in (a,b,c)}),3,
       "seven-field opportunity lost before higher-order dereference")

def test_vv03_shared_mediator_is_not_two_channels():
    reject(lambda:packet(routes=(route(),route("evening","south","siding","north"))),"repeat causal mediator")

def test_vv11_m3_packet_and_evaluation_are_immutable():
    pkt=packet()
    reject(lambda:replace(pkt,cardinality=True),"bool cardinality")
    reject(lambda:profile(max_worlds=True),"bool bound")
    reject(lambda:profile(causal_edge_credits=("q","q")),"repeated edge")
    contract(pkt.rival_profile)
    contract(pkt)

def test_vv11_m3_packet_matches_governed_bindings():
    pkt=packet()
    bogus=replace(pkt.m3_evaluation,canonical_participant_bindings=tuple(reversed(pkt.m3_evaluation.canonical_participant_bindings)))
    reject(lambda:replace(pkt,m3_evaluation=bogus),"governed evaluator contradicts participant packet")

@pytest.mark.parametrize("field,value",[("difference_count",True),("difference_count",-1),("discriminated",1),("left_account_id","unknown")])
def test_vv11_profile_discriminations_recheck_types(field,value):
    p=profile()
    data=json.loads(p.payload_json)
    data["rival_discriminations"][0][field]=value
    payload=U04._u04_canonical_json(data)
    reject(lambda:replace(p,rival_discriminations=tuple(data["rival_discriminations"]),payload_json=payload,
                          content_hash=U04._u04_digest(payload)),"invalid comparison "+field)
# ===========================================================================
# VV-01, VV-04, VV-05, VV-06..VV-12 — Complete Phase V & Plan R10/R11 Coverage
# ===========================================================================
import tempfile as _rvb_tempfile

LOCKED_14_ABI_FILES = (
    "rawlsing_next/_pre553_country_preparation.py",
    "rawlsing_next/pre553_country_numeric_carrier.py",
    "rawlsing_next/pre553_source_backed_c11_facade.py",
    "rawlsing_next/pre553_c11_ingest.py",
    "rawlsing_next/pre553_c11_integrity.py",
    "rawlsing_next/pre553_empirical_authority.py",
    "rawlsing_next/pre553_empirical_objects.py",
    "rawlsing_next/_pre553_c11_execution_view.py",
    "rawlsing_next/pre553_r5_codec.py",
    "rawlsing_next/pre553_physical_decoder.py",
    "rawlsing_next/pre553_c11_repository.py",
    "rawlsing_next/pre553_carrier_execution.py",
    "rawlsing_next/pre553_source_mapping_metadata.py",
    "tools/golddust.py",
)

ORDER5_PURE_5_MODULES = (
    "PYAT_C1_CONVERGENCE_GATE.py",
    "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    "PYAT_F7_HISTORICAL_CHANGE.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
)

UNIVERSAL_6_MODULES = (
    "UNIVERSAL_ALIGNMENT.py",
    "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    "UNIVERSAL_CONCEPT_FORMATION.py",
    "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
    "UNIVERSAL_INQUIRY_ENGINE.py",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
)

ORDER10_16_OWNERS = (
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
    "rawlsing_next/m2_v555_atomic_route.py",
    "rawlsing_next/m3_v556_higher_order_structural.py",
    "rawlsing_next/m4_v557_v558_publication_repository.py",
    "rawlsing_next/m5_runtime_rsc_peer_prior.py",
    "rawlsing_next/objective_non_event_currentness_contract.py",
    "rawlsing_next/pre553_empirical_possibility_provider.py",
    "rawlsing_next/pre553_evidence_world_consumer.py",
    "rawlsing_next/pre553_service_f8_source_scope_binding.py",
    "rawlsing_next/pre553_service_source_applicability.py",
    "rawlsing_next/pre553_universal_empirical_extension.py",
    "rawlsing_next/pre553_universal_world_binding.py",
    "rawlsing_next/prev3_objective_position_v557_v558_publication.py",
    "rawlsing_next/source_backed_positioned_subject_possibility.py",
)

FORBIDDEN_SURVEY_VOCAB = (
    "survey",
    "respondent",
    "questionnaire",
    "barometer",
    "world values",
    "arab",
    "i03",
    "s04",
    "country",
    "wave",
)

COUPLED_BANNED = (
    "_test_only_gss_slice_fixture",
    "authored_world_handoff",
    "c175_material_world_preview",
    "construct_parent",
    "researchledger",
    "sorok_owner_dependency",
    "temporal_method_candidate",
    "um_sorok_organism",
    "um_sorok_organism_r3",
)


def _build_m4_fixture(with_two_hop_dep: bool = False):
    from rawlsing_next.m4_v557_v558_publication_repository import (
        AuthorityRef,
        RepositoryEntry,
        V557DecisionState,
        V557PublicationEntry,
        build_role_authenticated_v558_repository_bundle,
        build_v557_publication_bundle,
        exact_resolution_key,
        govern_v557,
        make_external_resolution_binding,
        make_external_stub,
        make_index_manifest,
        make_producer_locator,
        make_reference_edge,
        make_structural_object,
    )

    auth = AuthorityRef("M4_GOV_AUTH", "1.0.0", h("gov_auth"))
    ref_contract = AuthorityRef("M4_REF_CONTRACT", "1.0.0", h("ref_contract"))

    obj_w = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:wage_relief",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit": "CLINIC_VOUCHER", "tier": 1},
        source_stage="STAGE_M4_RVB",
    )
    obj_s = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:self_buffer",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit": "TAX_DEFERRAL", "tier": 2},
        source_stage="STAGE_M4_RVB",
    )

    extra_objs = []
    if with_two_hop_dep:
        obj_leaf = make_structural_object(
            producer_family="V554",
            semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
            object_id="urn:dep:leaf_hop",
            schema_id="RULE_SCHEMA",
            schema_version="1.0.0",
            typed_state="ELIGIBLE",
            producer_allowed_uses=("CONTEXT",),
            payload={"dep_step": 2},
            source_stage="STAGE_M4_RVB",
        )
        obj_mid = make_structural_object(
            producer_family="V554",
            semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
            object_id="urn:dep:mid_hop",
            schema_id="RULE_SCHEMA",
            schema_version="1.0.0",
            typed_state="ELIGIBLE",
            producer_allowed_uses=("CONTEXT",),
            payload={"dep_step": 1},
            source_stage="STAGE_M4_RVB",
        )
        extra_objs.extend([obj_mid, obj_leaf])

    obj_u = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:universal_floor",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit": "BASE_WATER", "tier": 0},
        source_stage="STAGE_M4_RVB",
    )
    ext_body = {"benefit": "EXT_BODY", "tier": 9}
    ext_stub = make_external_stub(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:ext_missing",
        content_hash=semantic_hash(ext_body),
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        source_stage="STAGE_M4_EXT",
    )
    ext_bind = make_external_resolution_binding(
        ext_stub,
        resolver_authority=AuthorityRef("EXT_RES", "1.0.0", h("ext_res")),
    )

    objs = [obj_w, obj_s, obj_u, ext_stub, *extra_objs]
    pub_entries = []
    repo_entries = []
    entry_by_id = {}
    for idx, o in enumerate(objs, 1):
        gov = govern_v557(
            o,
            decision_state=V557DecisionState.ALLOW_CONTEXT_ONLY,
            v557_allowed_uses=("CONTEXT",),
            authority_ref=auth,
        )
        pub_entries.append(V557PublicationEntry(o, gov))
        loc = make_producer_locator(
            o,
            gov,
            logical_collection_kind="V554_STRUCTURAL_COLLECTION",
            authoritative_build_id=f"BUILD_{idx}",
            authoritative_build_hash=h(f"b_{idx}"),
            producer_contract_id="M1_CONTRACT",
            producer_contract_version="1.0.0",
            producer_contract_hash=h("pc_1"),
        )
        re_ent = RepositoryEntry(o, gov, loc)
        repo_entries.append(re_ent)
        entry_by_id[o.object_id] = re_ent

    edges = []
    if with_two_hop_dep:
        edges.append(
            make_reference_edge(
                entry_by_id["urn:rule:universal_floor"].locator,
                entry_by_id["urn:dep:mid_hop"].locator,
                reference_contract=ref_contract,
                edge_role="DEPENDS_ON",
                requiredness="OPTIONAL",
            )
        )
        edges.append(
            make_reference_edge(
                entry_by_id["urn:dep:mid_hop"].locator,
                entry_by_id["urn:dep:leaf_hop"].locator,
                reference_contract=ref_contract,
                edge_role="DEPENDS_ON",
                requiredness="OPTIONAL",
            )
        )

    pub_bundle = build_v557_publication_bundle(pub_entries)
    idx_manifest = make_index_manifest(repo_entries)
    repo = build_role_authenticated_v558_repository_bundle(
        pub_bundle,
        repo_entries,
        reference_edges=tuple(edges),
        external_bindings=(ext_bind,),
        index_manifest=idx_manifest,
    )
    key_by_oid = {e.obj.object_id: exact_resolution_key(e.locator) for e in repo_entries}
    return repo, key_by_oid


def _build_m5_fixture(with_two_hop_dep: bool = False):
    from rawlsing_next import m4_v557_v558_publication_repository as M4
    from rawlsing_next import m5_runtime_rsc_peer_prior as M5
    from rawlsing_next import objective_non_event_currentness_contract as D05

    repo, keys = _build_m4_fixture(with_two_hop_dep=with_two_hop_dep)
    ku = keys["urn:rule:universal_floor"]
    qu = M4.make_context_query([M4.ContextQueryItem(ku, ("CONTEXT",))])
    res = M4.resolve_v558(repo, qu)
    issuer = M4.AuthorityRef("D05_TRUSTED_ISS", "1.0.0", h("iss"))
    basis = M4.ExactRef("D05_BASIS", "b01", h("b01"))
    wroot = M4.ExactRef("WORLD_ROOT", "wr01", h("wr01"))
    pdecl = M5.make_v3_peer_prior_requirement_declaration(
        transition_owner_authority_ref=M4.AuthorityRef("V3_OWN", "1.0.0", h("v3")),
        transition_class="GATE",
        structural_peer_requirement="REQUIRED",
        empirical_peer_requirement="NOT_USED",
        structural_peer_operation_ref=M4.ExactRef("OP", "op1", h("op1")),
        empirical_read_permission_id=None,
        effective_time_rule_ref=M4.ExactRef("ET", "et1", h("et1")),
        causal_parent_rule_ref=M4.ExactRef("CP", "cp1", h("cp1")),
    )
    iv = D05.make_non_event_availability_interval(
        interval_id="IV_1",
        non_event_kind="NO_REPEAL",
        valid_from_clock=2010,
        valid_to_clock=2016,
        published_at_clock=2010,
        issuer_authority_ref=issuer,
        evidence_basis_ref=basis,
    )
    return M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv


def _build_f8_fixture():
    from rawlsing_next.pre553_empirical_objects import AuthorityRef, ExactRef
    from rawlsing_next import pre553_service_source_applicability as SSA
    from rawlsing_next import pre553_service_f8_source_scope_binding as F8B
    from rawlsing_next import source_backed_positioned_subject_possibility as F8P

    su = ExactRef("SOURCE_UNIVERSE", "urn:su:rvb", h("su"))
    rel1 = ExactRef("RELEASE", "urn:rel:1", h("rel1"))
    rel2 = ExactRef("RELEASE", "urn:rel:2", h("rel2"))
    tgt = ExactRef("TARGET", "urn:tgt:1", h("tgt"))
    cc = ExactRef("CAND_CLASS", "urn:cc:1", h("cc"))
    pop = ExactRef("POP", "urn:pop:1", h("pop"))
    geo = ExactRef("GEO", "urn:geo:1", h("geo"))
    tm = ExactRef("TIME", "urn:tm:1", h("tm"))
    prm = ExactRef("PERM", "urn:prm:1", h("prm"))

    def _mk_app(rel_ref):
        req = SSA.ServiceApplicabilityRequest.build(
            service_id="N10W_SVC",
            service_authority_ref=AuthorityRef("SA", "1.0", h("sa")),
            target_use_ref=tgt,
            population_scope_ref=pop,
            geography_scope_ref=geo,
            effective_time_or_interval_ref=tm,
            candidate_class_ref=cc,
            release_identity_ref=rel_ref,
            target_use_permission_refs=(prm,),
            candidate_source_universe_refs=(su,),
        )
        bind = SSA.CandidateClassBinding(cc, (su,), AuthorityRef("CA", "1.0", h("ca")), pop, geo)
        return SSA.resolve_service_source_applicability(
            req,
            bind,
            (SSA.ApplicabilityAuthorityRecord(su, "ADMITTED", AuthorityRef("AA", "1.0", h("aa"))),),
        )

    app1 = _mk_app(rel1)
    app2 = _mk_app(rel2)
    align1 = SSA.verify_joint_n9_n10e_applicability_alignment(
        app1,
        queried_source_universe_ref=su,
        n9_release_digest=rel1.content_hash,
        n10e_release_digest=rel1.content_hash,
        n9_as_of=2006,
        n10e_query_time=2006,
        n9_known_at=2008,
        n9_purpose_use_code="USE",
        n10e_purpose_use_code="USE",
        n9_recipient_id="REC",
        n10e_recipient_id="REC",
    )
    align2 = SSA.verify_joint_n9_n10e_applicability_alignment(
        app2,
        queried_source_universe_ref=su,
        n9_release_digest=rel2.content_hash,
        n10e_release_digest=rel2.content_hash,
        n9_as_of=2006,
        n10e_query_time=2006,
        n9_known_at=2008,
        n9_purpose_use_code="USE",
        n10e_purpose_use_code="USE",
        n9_recipient_id="REC",
        n10e_recipient_id="REC",
    )
    c_auth = AuthorityRef("COMP", "1.0", h("comp"))
    p_auth = AuthorityRef("PROXY", "1.0", h("proxy"))
    cb1 = F8P.ConditionerBinding("c1", ExactRef("SF", "sf1", h("sf1")), ExactRef("EC", "ec1", h("ec1")), c_auth, su, rel1, "2006")
    cb2 = F8P.ConditionerBinding("c2", ExactRef("SF", "sf2", h("sf2")), ExactRef("EC", "ec2", h("ec2")), c_auth, su, rel1, "2006")
    f8_q = F8P.PositionedSubjectPossibilityQuery("urn:q:1", ExactRef("SUBJ", "s1", h("s1")), tgt, su, rel1, (cb1, cb2), {"kind": "CELL_MASS_VECTOR"})
    f8_rule = F8P.PositionedSubjectPossibilityModelRule(
        AuthorityRef("MOD", "1.0", h("mod")),
        AuthorityRef("WB", "1.0", h("wb")),
        (su,),
        (F8P.SpecificityWalkbackStep("DROP_C2", ("c1",), p_auth, su, rel1, "drop c2"),),
        (p_auth,),
    )
    f8_ev = F8P.PossibilitySliceEvidence(
        ExactRef("EV", "ev1", h("ev1")),
        su,
        rel1,
        tgt,
        ("c1",),
        "SUPPORTED",
        {"cells": {"opt1": 12, "opt2": 6}, "denominator": 24},
        18,
        "PROXY_INTERVAL",
    )
    breq1 = F8B.ServiceApplicabilityF8ScopeBindingRequest(
        "urn:breq:1",
        app1.service_request_set_identity,
        cc,
        "N10W_SVC",
        tgt,
        rel1,
        (prm,),
        F8B.MODE_SINGLE_SOURCE_VALIDATION,
        su,
    )
    return SSA, F8B, F8P, su, rel1, app1, app2, align1, align2, f8_q, f8_rule, f8_ev, breq1


# ---------------------------------------------------------------------------
# Positive Baseline Controls Across VV-01, VV-04..VV-10, VV-12
# ---------------------------------------------------------------------------
def test_vv01_standing_locks_ast_purity_and_domain_free_vocabulary():
    from PYAT_C1_CONVERGENCE_GATE import _abi

    eq(_abi(), ABI, "_abi() pin drifted")
    for rel in LOCKED_14_ABI_FILES:
        check((ROOT / rel).is_file(), f"missing locked carrier/harmonizer file {rel}")
    eq(h((ROOT / "PYAT_OPERATOR_COLD_FF01_WELD.py").read_bytes()),
       "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b",
       "PYAT_OPERATOR_COLD_FF01_WELD.py drifted")
    eq(h((ROOT / "authored_world_handoff.py").read_bytes()),
       "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3",
       "authored_world_handoff.py drifted")
    eq(h((ROOT / "relational_context.py").read_bytes()),
       "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587",
       "relational_context.py drifted")
    eq(h((ROOT / "test_ORDER10_R20_PHASE5_CLOSURE_WORLD_M2_M5_N9_N10E_N10W_AND_F8.py").read_bytes()),
       "e2243f1e9b1b69db9581ff0f550e38179d736b2c604c799ff5423473a991c3df",
       "prior Order 10 author court modified")
    eq(h((ROOT / "test_REVIEWER_B_C3_ORDER9_R18.py").read_bytes()),
       "78ea5064bc58c3ec9f7bcc53c9b229434afaff957a7171fcac65f2242d10cc44",
       "prior Order 9 Reviewer B court modified")

    for rel in ORDER5_PURE_5_MODULES:
        nodes = list(ast.walk(ast.parse((ROOT / rel).read_bytes(), filename=rel)))
        eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"{rel} contains ast.Assert")
        eq(sum(isinstance(n, ast.Div) for n in nodes), 0, f"{rel} contains ast.Div")
        eq(sum(isinstance(n, ast.Constant) and type(n.value) is float for n in nodes), 0, f"{rel} contains float literal")
        imps = [ast.unparse(n).lower() for n in nodes if isinstance(n, (ast.Import, ast.ImportFrom))]
        bad_imps = [s for s in imps if any(b in s for b in COUPLED_BANNED)]
        eq(bad_imps, [], f"{rel} has coupled imports {bad_imps}")

    for rel in ORDER10_16_OWNERS:
        nodes = list(ast.walk(ast.parse((ROOT / rel).read_bytes(), filename=rel)))
        eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"{rel} contains ast.Assert")

    self_nodes = list(ast.walk(ast.parse(Path(__file__).read_bytes(), filename=COURT)))
    eq(sum(isinstance(n, ast.Assert) for n in self_nodes), 0, f"{COURT} contains ast.Assert")

    for rel in UNIVERSAL_6_MODULES:
        raw_low = (ROOT / rel).read_text(encoding="utf-8").lower()
        leaked_toks = [t for t in FORBIDDEN_SURVEY_VOCAB if t in raw_low]
        eq(leaked_toks, [], f"{rel} leaked survey tokens {leaked_toks}")

    eq(clean_actor_state(), [], "closed-actor module loaded during VV-01")


def test_vv04_t50_m4_can006_positive_and_five_distinct_codes():
    from rawlsing_next import m4_v557_v558_publication_repository as M4
    from rawlsing_next import prev3_objective_position_v557_v558_publication as P08

    repo, keys = _build_m4_fixture()
    kw, ks, ku, kx = keys["urn:rule:wage_relief"], keys["urn:rule:self_buffer"], keys["urn:rule:universal_floor"], keys["urn:rule:ext_missing"]

    cw = M4.make_predicate_ownership_contract(
        predicate_id="P_WAGE", target_resolution_key=kw, requires_position_binding=True,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
        required_coordinates={"relation": "WAGE", "tier_band": 1},
    )
    cs = M4.make_predicate_ownership_contract(
        predicate_id="P_SELF", target_resolution_key=ks, requires_position_binding=True,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
        required_coordinates={"relation": "SELF", "tier_band": 1},
    )
    cu = M4.make_predicate_ownership_contract(
        predicate_id="P_UNIV", target_resolution_key=ku, requires_position_binding=False,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
    )

    pw1 = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_W1", coordinates={"relation": "WAGE", "tier_band": 1},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1",
    )
    pw2 = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_W2", coordinates={"relation": "WAGE", "tier_band": 1},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1",
    )
    ps = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_S1", coordinates={"relation": "SELF", "tier_band": 1},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1",
    )
    q3 = M4.make_context_query([M4.ContextQueryItem(k, ("CONTEXT",)) for k in (kw, ks, ku)])

    with trace() as (calls, _):
        cw = M4.make_predicate_ownership_contract(
            predicate_id="P_WAGE", target_resolution_key=kw, requires_position_binding=True,
            allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
            required_coordinates={"relation": "WAGE", "tier_band": 1},
        )
        id_res = M4.resolve_v558(repo, q3)
        rw1 = M4.evaluate_m4_can006_applicability(repo, q3, predicate_contracts=(cw, cs, cu), qualified_position_binding=pw1.as_can006_mapping())
        rw2 = M4.evaluate_m4_can006_applicability(repo, q3, predicate_contracts=(cw, cs, cu), qualified_position_binding=pw2.as_can006_mapping())
        rs1 = M4.evaluate_m4_can006_applicability(repo, q3, predicate_contracts=(cw, cs, cu), qualified_position_binding=ps.as_can006_mapping())
        rempty = M4.evaluate_m4_can006_applicability(repo, M4.make_context_query([]))
    ran(calls, "resolve_v558", "evaluate_m4_can006_applicability", "make_predicate_ownership_contract")

    eq(len(id_res.resolved_entries), 3, "resolve_v558 must stay identity-only")
    eq(set(rw1.applicable_rule_ids), {"urn:rule:wage_relief", "urn:rule:universal_floor"}, "wage selection")
    eq(set(rs1.applicable_rule_ids), {"urn:rule:self_buffer", "urn:rule:universal_floor"}, "self selection")
    eq(rw1.semantic_effect_digest, rw2.semantic_effect_digest, "equivalent position invariance")
    check(rw1.semantic_effect_digest != rs1.semantic_effect_digest, "opposed position semantic change")
    eq(rempty.phase_b_state, "APPLICABILITY_COMPLETE_VALID_EMPTY", "valid empty state")

    qw = M4.make_context_query([M4.ContextQueryItem(kw, ("CONTEXT",))])
    pstale = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_ST", coordinates={"relation": "WAGE", "tier_band": 1},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1", is_location_current=False,
    )
    e1 = reject(lambda: M4.evaluate_m4_can006_applicability(repo, qw, predicate_contracts=(cw,)), "unbound", (M4.M4ApplicabilityContractError,))
    e2 = reject(lambda: M4.evaluate_m4_can006_applicability(repo, qw, predicate_contracts=(cw,), qualified_position_binding=pw1.as_can006_mapping(), requested_domain="BAD_DOM"), "wrong domain", (M4.M4ApplicabilityContractError,))
    e3 = reject(lambda: M4.evaluate_m4_can006_applicability(repo, qw, predicate_contracts=(cw,), qualified_position_binding=pstale.as_can006_mapping()), "stale loc", (M4.M4ApplicabilityContractError,))
    e4 = reject(lambda: M4.evaluate_m4_can006_applicability(repo, M4.make_context_query([M4.ContextQueryItem(kx, ("CONTEXT",))]), external_store={}), "absent body", (M4.M4ApplicabilityContractError,))
    e5 = reject(lambda: M4.evaluate_m4_can006_applicability(repo, M4.make_context_query([M4.ContextQueryItem(kw, ("ACTIVE_CAUSAL",))])), "unauthorized use", (M4.M4ApplicabilityContractError,))
    eq(len({e1.code, e2.code, e3.code, e4.code, e5.code}), 5, "5 distinct M4 failure codes required")


def test_vv05_t51_m5_dual_clock_and_gitless_portability_positive(tmp_path):
    from rawlsing_next import pre553_universal_world_binding as UWB

    M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv = _build_m5_fixture()
    with trace() as (calls, _):
        m5_ok = M5.revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
            repo, qu, res, interval=iv, valid_clock=2012, knowledge_clock=2013,
            trusted_issuer_ids=("D05_TRUSTED_ISS",), peer_requirement=pdecl,
            requested_use="CONTEXT", required_resolution_keys=(ku,), world_or_release_root_ref=wroot,
        )
    ran(calls, "revalidate_m5_rsc_and_peer_prior_at_dual_clocks", "evaluate_dual_clock_non_event_currentness")
    eq(m5_ok.consumer_tracking_state, "CONSUMER_SERVED_CURRENT_DUAL_CLOCK", "current dual clock")

    gitless = tmp_path / "portable_p41" / "sourcefree_world"
    shutil.copytree(UWB._pinned_p41_runtime(), gitless, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
    qual = UWB.qualify_gitless_world_portability_and_r08_adapter(installed_p41_dir=gitless, m5_dual_clock_receipt=m5_ok)
    eq(qual.p41_test_only_preserved, True, "P41 retained status must stay TEST_ONLY")


def test_vv07_t53_n10e_canary_controls_and_extension_positive():
    from rawlsing_next.tests import test_universal_world_binding as uwb_fx
    from rawlsing_next.pre553_empirical_objects import canonicalize
    from rawlsing_next import pre553_empirical_possibility_provider as EPP
    from rawlsing_next import pre553_universal_empirical_extension as UEE

    eq(len(W._ADMITTED_SRC04_QUERY_SPECS), 4, "4 SRC04 canary positive controls must remain intact")
    case = uwb_fx._build_case()
    disp = case["learned"].m1_disposition
    objs = {
        o.ref: o
        for o in (
            case["m01_result"].object_graph.empirical_facts
            + case["m01_result"].object_graph.executed_queries
            + case["m01_result"].object_graph.executed_predicates
        )
    }
    emp_q = objs[disp.empirical_query_spec_refs[0]]
    pred = objs[disp.empirical_predicate_refs[1]]
    cond_b = case["consumer_query"].conditioner_bindings[0]
    wit = uwb_fx.fx.build_witness_for_binding(
        witness_object_id="urn:rvb:r20:t53:pos",
        consumer_query=case["consumer_query"],
        producer_query=emp_q,
        producer_predicate=pred,
        bindings=[cond_b],
        coordinate_value_pairs=[(case["m01"]["qrefs"]["X"], 1)],
        pairing_authority=cond_b.comparability_authority_ref,
        source_universe_ref=case["consumer_query"].source_universe_ref,
        release_ref=case["consumer_query"].release_ref,
    )
    adm = EPP.make_qualified_n10e_slice_admission_contract(
        admission_id="ADM_EXT_RVB",
        query_digest=emp_q.ref.content_hash,
        risk_set_digest=semantic_hash(canonicalize(emp_q.risk_set_ref)),
        release_digest=case["release"].content_hash,
        authorized_use="SLICE_USE",
        grant_digest=h("grant_ext"),
        target_digest=case["consumer_query"].target_ref.content_hash,
        consumer_id="CONS_EXT",
        product_digest=h("prod_ext"),
        active_family_ids=("F1", "F8"),
    )
    contract(adm)
    with trace() as (calls, _):
        pkt = UEE.issue_qualified_noncanary_n10e_extension(
            admission_contract=adm, authorized_use="SLICE_USE", grant_digest=h("grant_ext"),
            consumer_id="CONS_EXT", product_digest=h("prod_ext"), repository=case["repository"],
            empirical_query=emp_q, predicate=pred, authority_registry=case["registry"],
            release_refs=(case["release"],), consumer_query=case["consumer_query"],
            model_rule=case["model_rule"], condition_binding_witness=wit,
        )
    ran(calls, "issue_qualified_noncanary_n10e_extension", "verify_qualified_n10e_provider_admission")
    eq(pkt.active_family_ids, ("F1", "F8"), "extension active families")


def test_vv08_vv09_f8_dual_parent_join_and_walkback_positive():
    SSA, F8B, F8P, su, rel1, app1, app2, align1, align2, f8_q, f8_rule, f8_ev, breq1 = _build_f8_fixture()
    with trace() as (calls, _):
        _, _, gate_rec = F8B.evaluate_n10w_dual_parent_f8_scope_join(
            binding_request=breq1, applicability_receipt=app1, alignment_receipt=align1,
            query=f8_q, rule=f8_rule, evidence=(f8_ev,), currentness_result=None,
        )
        ledger = F8P.evaluate_f8_walkback_losses_and_disagreement(
            query=f8_q, rule=f8_rule, evidence=(f8_ev,),
            disagreement_branches=({"branch_id": "B_MAJ", "stance": "opt1", "support_n": 12},),
        )
    ran(calls, "evaluate_n10w_dual_parent_f8_scope_join", "evaluate_f8_walkback_losses_and_disagreement")
    contract(gate_rec)
    eq(len(ledger.walkback_step_losses), 1, "walkback step recorded")


def test_vv10_public_wire_four_offer_kinds_positive(tmp_path):
    c = runtime(tmp_path)
    c.reg.add_record(replace(c.grant, grant_id="scope-22-d8", allowed_operations=(c.use, "D8_SERVE")))
    w = assemble(c)
    r_alt, _ = W.export_public_seam_offer_from_n9_and_alternative(
        wire_store=c.wire, n9_bundle=w, public_alternative_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        public_alternative_status="FACILITATED", domain="D3",
    )
    fp_pay = {
        "object_id": "OBJ_1", "version": 1, "kind_code": "NOTICE", "site_id": "SITE_1",
        "carrier_id": "CAR_1", "channel_ids": ["CH_1"],
        "quantities": [{"sort_id": "CAP", "unit": "COUNT", "lo": [1, 1], "hi": [2, 1], "lo_closed": True, "hi_closed": True}],
        "rights": [], "expiry": 2022, "predecessor_event_refs": [],
    }
    d8_req_pay = {
        "axis_ref": h("ax"), "frame_ref": h("fr"), "risk_set_spec_ref": h("rs"), "route_spec_ref": h("rt"),
        "unit": "PROBABILITY", "measure_ref": h("ms"), "coarsening_policy_ref": h("cp"), "eligibility_policy_ref": h("ep"),
    }
    d8_rel_pay = {
        "request_ref": h("rq"), "custodian_release_ref": h("cr"), "stratum_ref": h("st"),
        "denominator_ref": h("dn"), "missingness_policy_ref": h("mp"),
        "cells": [{"category_id": "C1", "mass": [1, 2], "uncertainty_ref": h("u1")}],
        "disclosure_proof_ref": h("dp"),
    }
    r_prem, _ = W.export_public_seam_offer_any_kind(wire_store=c.wire, n9_bundle=w, offer_kind="PUBLIC_PREMISE", domain="D3", public_payload=fp_pay)
    r_d8q, _ = W.export_public_seam_offer_any_kind(wire_store=c.wire, n9_bundle=w, offer_kind="D8_REQUEST", domain="D8", public_payload=d8_req_pay)
    r_d8l, _ = W.export_public_seam_offer_any_kind(wire_store=c.wire, n9_bundle=w, offer_kind="D8_RELEASE", domain="D8", public_payload=d8_rel_pay, custodian_authorized=True)
    eq(len({r_alt, r_prem, r_d8q, r_d8l}), 4, "4 distinct Offer refs across all 4 Offer kinds")


def test_vv12_plan_bundle_validator_parity_and_negative_mutations():
    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR") or os.environ.get("REVIEWER_B_PLAN_DIR")
    plan_dir = Path(plan_env) if plan_env else PLAN
    if not plan_dir.is_dir() or not (plan_dir / "validate.py").is_file():
        check((ROOT / "PYAT_N9_N10W_WORLD_SERVICE.py").is_file(), "standalone candidate root check")
        return

    r_sha = subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=plan_dir, capture_output=True, text=True)
    eq(r_sha.returncode, 0, "Plan SHA256SUMS failed: " + r_sha.stderr[-300:])

    for seed, flags in (("5", ["-B"]), ("89", ["-B", "-O"])):
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONDONTWRITEBYTECODE="1")
        rv = subprocess.run([sys.executable, *flags, "validate.py"], cwd=plan_dir, env=env, capture_output=True, text=True)
        eq(rv.returncode, 0, f"Plan validate.py seed={seed} failed: {rv.stderr[-300:]}")

    rn = subprocess.run(["node", "test_ui.js"], cwd=plan_dir, capture_output=True, text=True)
    eq(rn.returncode, 0, "Plan node test_ui.js failed: " + rn.stderr[-300:])

    inner_zip = plan_dir / "PYAT_R11_IMPLEMENTATION_PLAN.zip"
    check(inner_zip.is_file(), "inner PYAT_R11_IMPLEMENTATION_PLAN.zip missing")
    with zipfile.ZipFile(inner_zip) as zf:
        inner_files = [n for n in zf.namelist() if not n.endswith("/")]
        eq(len(inner_files), 12, "inner zip file count")
        for name in inner_files:
            eq((plan_dir / name).read_bytes(), zf.read(name), f"inner/outer byte drift on {name}")

    pj = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))
    meta = pj["metadata"]
    check("r10_order10_r20_pins" in meta, "r10_order10_r20_pins preserved")
    rows = []
    for f in ROOT.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts and ".pytest_cache" not in f.parts and not f.name.endswith((".pyc", ".pyo")):
            rows.append((f.relative_to(ROOT).as_posix(), hashlib.sha256(f.read_bytes()).hexdigest()))
    live_merkle = hashlib.sha256("".join(f"{rel}\t{dig}\n" for rel, dig in sorted(rows)).encode("utf-8")).hexdigest()
    if "r11_order10_r21_pins" in meta:
        eq(live_merkle, meta["r11_order10_r21_pins"]["order10_r21_certified_merkle_sha256"], "R21 live Merkle vs Plan R11 pin")
    else:
        eq(live_merkle, meta["r10_order10_r20_pins"]["order10_r20_candidate_merkle_sha256"], "R20 live Merkle vs Plan R10 pin")

    mutations = [
        ("r10_tasks", lambda m: m["r10_order10_r20_pins"].__setitem__("cumulative_completed_tasks_52_of_75", ["T01"])),
        ("r10_owners", lambda m: m["r10_order10_r20_pins"].__setitem__("order10_r20_reconfigured_owner_modules_16", ["PYAT_N9_N10W_WORLD_SERVICE.py"])),
        ("r10_waves", lambda m: m["r10_order10_r20_pins"].__setitem__("certified_clean_waves_15", ["SRC01"])),
        ("r10_merkle", lambda m: m["r10_order10_r20_pins"].__setitem__("order10_r20_candidate_merkle_sha256", "0" * 64)),
    ]
    if "r11_order10_r21_pins" in meta:
        mutations.append(("r11_merkle", lambda m: m["r11_order10_r21_pins"].__setitem__("order10_r21_certified_merkle_sha256", "0" * 64)))

    for label, mut_fn in mutations:
        with _rvb_tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            for item in plan_dir.iterdir():
                if item.is_file():
                    (tp / item.name).write_bytes(item.read_bytes())
            doc = json.loads((tp / "plan.json").read_text(encoding="utf-8"))
            mut_fn(doc["metadata"])
            (tp / "plan.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
            rm = subprocess.run([sys.executable, "-B", "validate.py"], cwd=tp, capture_output=True, text=True)
            check(rm.returncode != 0, f"validate.py accepted mutated plan ({label})")


# ---------------------------------------------------------------------------
# Targeted Bug-Reproducing Verification Checks (FAIL on R20, PASS on R21)
# ---------------------------------------------------------------------------
def test_rvb06_m4_nested_sequence_matching_and_userdict_immutability():
    from rawlsing_next import m4_v557_v558_publication_repository as M4
    from rawlsing_next import prev3_objective_position_v557_v558_publication as P08

    repo, keys = _build_m4_fixture()
    kw = keys["urn:rule:wage_relief"]
    nested_ud = UserDict({"band": [1, 2]})
    cw = M4.make_predicate_ownership_contract(
        predicate_id="P_WAGE_SEQ", target_resolution_key=kw, requires_position_binding=True,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
        required_coordinates={"relation": "WAGE", "nested": nested_ud},
    )
    pb = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_WAGE_SEQ", coordinates={"relation": "WAGE", "nested": UserDict({"band": [1, 2]})},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1",
    )
    nested_ud["band"].clear()
    nested_ud["injected"] = 99
    check("injected" not in cw.required_coordinates["nested"], "PredicateOwnershipContract aliased nested UserDict")
    contract(cw)
    contract(pb)
    qw = M4.make_context_query([M4.ContextQueryItem(kw, ("CONTEXT",))])
    res = M4.evaluate_m4_can006_applicability(
        repo, qw, predicate_contracts=(cw,), qualified_position_binding=pb.as_can006_mapping()
    )
    eq(res.applicable_rule_ids, ("urn:rule:wage_relief",), "nested sequence/mapping coordinates must match after canonical freeze")


def test_rvb06_m4_unknown_contract_key_and_predicateless_stale_location():
    from rawlsing_next import m4_v557_v558_publication_repository as M4
    from rawlsing_next import prev3_objective_position_v557_v558_publication as P08

    repo, keys = _build_m4_fixture()
    ku = keys["urn:rule:universal_floor"]
    qu = M4.make_context_query([M4.ContextQueryItem(ku, ("CONTEXT",))])

    c_ghost = M4.make_predicate_ownership_contract(
        predicate_id="P_GHOST", target_resolution_key=h("nonexistent_key"), requires_position_binding=False,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
    )
    reject(lambda: M4.evaluate_m4_can006_applicability(repo, qu, predicate_contracts=(c_ghost,)),
           "contract targeting unknown repository key", (M4.M4ApplicabilityContractError,))

    cu = M4.make_predicate_ownership_contract(
        predicate_id="P_UNIV", target_resolution_key=ku, requires_position_binding=False,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
    )
    pstale = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_STALE_U", coordinates={"relation": "WAGE"},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1", is_location_current=False,
    )
    reject(lambda: M4.evaluate_m4_can006_applicability(repo, qu, predicate_contracts=(cu,), qualified_position_binding=pstale.as_can006_mapping()),
           "stale position binding on predicate-less contract", (M4.M4ApplicabilityContractError,))


def test_rvb06_m4_tampered_position_mapping_and_rehashed_contradictory_result():
    from rawlsing_next import m4_v557_v558_publication_repository as M4
    from rawlsing_next import prev3_objective_position_v557_v558_publication as P08

    repo, keys = _build_m4_fixture()
    kw = keys["urn:rule:wage_relief"]
    qw = M4.make_context_query([M4.ContextQueryItem(kw, ("CONTEXT",))])
    cw = M4.make_predicate_ownership_contract(
        predicate_id="P_WAGE", target_resolution_key=kw, requires_position_binding=True,
        allowed_domains=(P08.SOURCE_DOMAIN_USE,), valid_location_ids=("LOC_1",),
        required_coordinates={"relation": "WAGE"},
    )
    pb = P08.bind_qualified_position_for_m4_can006(
        binding_id="B_OK", coordinates={"relation": "WAGE"},
        requested_source_domain_use=P08.SOURCE_DOMAIN_USE, location_id="LOC_1",
    )
    bad_map = dict(pb.as_can006_mapping())
    bad_map["coordinates"] = {"relation": "SELF"}
    reject(lambda: M4.evaluate_m4_can006_applicability(repo, qw, predicate_contracts=(cw,), qualified_position_binding=bad_map),
           "tampered raw position binding mapping", (M4.M4ApplicabilityContractError,))

    good_res = M4.evaluate_m4_can006_applicability(repo, qw, predicate_contracts=(cw,), qualified_position_binding=pb.as_can006_mapping())
    bad_sem = M4.semantic_hash({"phase_b_state": "APPLICABILITY_COMPLETE", "applicable_rule_ids": [], "applicable_rule_payloads": []})
    bad_pay = {
        "schema": "M4_T50_CAN006_PHASE_A_AND_B_APPLICABILITY@1.0.0",
        "phase_a_resolution_state": good_res.phase_a_resolution_state,
        "phase_b_state": "APPLICABILITY_COMPLETE",
        "applicable_rule_ids": [],
        "applicable_rule_payloads": [],
        "excluded_rule_reasons": {},
        "closure_digests_by_key": plain(good_res.closure_digests_by_key),
        "semantic_effect_digest": bad_sem,
        "phase_a_receipt_ref": good_res.phase_a_receipt_ref.as_dict(),
    }
    reject(lambda: M4.CAN006PhaseBApplicabilityResult(
        phase_a_resolution_state=good_res.phase_a_resolution_state,
        phase_b_state="APPLICABILITY_COMPLETE",
        applicable_rule_ids=(),
        applicable_rule_payloads=(),
        excluded_rule_reasons={},
        closure_digests_by_key=good_res.closure_digests_by_key,
        semantic_effect_digest=bad_sem,
        phase_a_receipt_ref=good_res.phase_a_receipt_ref,
        payload_json=dump(bad_pay),
        content_hash=M4.semantic_hash(bad_pay),
    ), "rehashed APPLICABILITY_COMPLETE with empty rules", (M4.M4ApplicabilityContractError,))


def test_rvb07_d05_hyphenated_self_or_test_issuer_rejected():
    M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv = _build_m5_fixture()
    reject(lambda: D05.make_non_event_availability_interval(
        interval_id="IV_BAD", non_event_kind="NO_REPEAL", valid_from_clock=2010, valid_to_clock=2016,
        published_at_clock=2010, issuer_authority_ref=M4.AuthorityRef("AUTH-TEST-ONLY", "1.0.0", h("bad")),
        evidence_basis_ref=basis,
    ), "hyphenated test-only issuer", (D05.NonEventCurrentnessError,))


def test_rvb07_m5_two_hop_transitive_revoked_dependency_rejected():
    M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv = _build_m5_fixture(with_two_hop_dep=True)
    reject(lambda: M5.revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo, qu, res, interval=iv, valid_clock=2012, knowledge_clock=2013,
        trusted_issuer_ids=("D05_TRUSTED_ISS",), peer_requirement=pdecl,
        requested_use="CONTEXT", required_resolution_keys=(ku,), world_or_release_root_ref=wroot,
        revoked_dependency_object_ids=("urn:dep:leaf_hop",),
    ), "2-hop transitive revoked dependency", (M5.M5RuntimeIntegrityError,))


def test_rvb07_m5_rehashed_stale_receipt_claiming_current_rejected():
    M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv = _build_m5_fixture()
    m5_stale = M5.revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo, qu, res, interval=iv, valid_clock=2019, knowledge_clock=2019,
        trusted_issuer_ids=("D05_TRUSTED_ISS",), peer_requirement=pdecl,
        requested_use="CONTEXT", required_resolution_keys=(ku,), world_or_release_root_ref=wroot,
    )
    forged_m5_pay = json.loads(m5_stale.payload_json)
    forged_m5_pay["consumer_tracking_state"] = "CONSUMER_SERVED_CURRENT_DUAL_CLOCK"
    reject(lambda: replace(
        m5_stale,
        consumer_tracking_state="CONSUMER_SERVED_CURRENT_DUAL_CLOCK",
        payload_json=dump(forged_m5_pay),
        content_hash=M5.semantic_hash(forged_m5_pay),
    ), "STALE M5 receipt claiming CURRENT tracking state", (M5.M5RuntimeIntegrityError,))


def test_rvb08_portability_receipt_root_binding_and_invalid_m5_rejection(tmp_path):
    from rawlsing_next import pre553_universal_world_binding as UWB

    M4, M5, D05, repo, ku, qu, res, issuer, basis, wroot, pdecl, iv = _build_m5_fixture()
    m5_ok = M5.revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo, qu, res, interval=iv, valid_clock=2012, knowledge_clock=2013,
        trusted_issuer_ids=("D05_TRUSTED_ISS",), peer_requirement=pdecl,
        requested_use="CONTEXT", required_resolution_keys=(ku,), world_or_release_root_ref=wroot,
    )
    gitless = tmp_path / "portable_p41" / "sourcefree_world"
    shutil.copytree(UWB._pinned_p41_runtime(), gitless, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
    qual = UWB.qualify_gitless_world_portability_and_r08_adapter(installed_p41_dir=gitless, m5_dual_clock_receipt=m5_ok)
    reject(lambda: replace(qual, installed_p41_root=str(tmp_path / "unverified_dir")),
           "mutating installed_p41_root without hash invalidation", (UWB.WorldBindingError,))

    iv_rev = D05.make_non_event_availability_interval(
        interval_id="IV_REV", non_event_kind="NO_REPEAL", valid_from_clock=2010, valid_to_clock=2016,
        published_at_clock=2010, revoked_at_clock_or_null=2011, issuer_authority_ref=issuer, evidence_basis_ref=basis,
    )
    m5_inv = M5.revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo, qu, res, interval=iv_rev, valid_clock=2012, knowledge_clock=2013,
        trusted_issuer_ids=("D05_TRUSTED_ISS",), peer_requirement=pdecl,
        requested_use="CONTEXT", required_resolution_keys=(ku,), world_or_release_root_ref=wroot,
    )
    reject(lambda: UWB.qualify_gitless_world_portability_and_r08_adapter(installed_p41_dir=gitless, m5_dual_clock_receipt=m5_inv),
           "qualifying portable world against INVALID/revoked M5 receipt", (UWB.WorldBindingError,))


def test_rvb08_general_world_view_nested_float_rehash_and_reader_deep_freeze():
    from rawlsing_next import pre553_universal_world_binding as UWB
    from rawlsing_next import pre553_evidence_world_consumer as EWC

    nested_mat = {"tariff": [10, {"tiers": [1, 2]}]}
    view = UWB.bind_general_n9_world_material_view(
        world_root=h("wroot"), edition_id="ED_1", as_of_cut=2006, known_at_cut=2008,
        material_values=UserDict(nested_mat), selected_release_ids=("REL_A",),
        selected_parent_digests={"F5": h("f5")},
    )
    nested_mat["tariff"][1]["tiers"].clear()
    eq(plain(view.material_values), {"tariff": [10, {"tiers": [1, 2]}]}, "GeneralN9WorldMaterialView aliased caller")

    reject(lambda: UWB.bind_general_n9_world_material_view(
        world_root=h("wroot"), edition_id="ED_1", as_of_cut=2006, known_at_cut=2008,
        material_values={"nested": [1.25]}, selected_release_ids=("REL_A",), selected_parent_digests={"F5": h("f5")},
    ), "nested float in GeneralN9WorldMaterialView", (UWB.WorldBindingError,))

    bad_v_pay = json.loads(view.payload_json)
    bad_v_pay["selected_parent_digests"] = {"ILLEGAL_PARENT": "z" * 64}
    reject(lambda: replace(
        view,
        selected_parent_digests={"ILLEGAL_PARENT": "z" * 64},
        payload_json=dump(bad_v_pay),
        content_hash=UWB.semantic_hash(bad_v_pay),
    ), "rehashed GeneralN9WorldMaterialView with illegal parent digest", (UWB.WorldBindingError,))

    read_rec = EWC.read_general_world_material_value(view, "tariff")
    contract(read_rec)


def test_rvb09_n10e_extension_packet_cross_checks_and_deep_immutability():
    from rawlsing_next.tests import test_universal_world_binding as uwb_fx
    from rawlsing_next.pre553_empirical_objects import canonicalize
    from rawlsing_next import pre553_empirical_possibility_provider as EPP
    from rawlsing_next import pre553_universal_empirical_extension as UEE

    case = uwb_fx._build_case()
    disp = case["learned"].m1_disposition
    objs = {
        o.ref: o
        for o in (
            case["m01_result"].object_graph.empirical_facts
            + case["m01_result"].object_graph.executed_queries
            + case["m01_result"].object_graph.executed_predicates
        )
    }
    emp_q = objs[disp.empirical_query_spec_refs[0]]
    pred = objs[disp.empirical_predicate_refs[1]]
    cond_b = case["consumer_query"].conditioner_bindings[0]
    wit = uwb_fx.fx.build_witness_for_binding(
        witness_object_id="urn:rvb:r20:t53:neg",
        consumer_query=case["consumer_query"],
        producer_query=emp_q,
        producer_predicate=pred,
        bindings=[cond_b],
        coordinate_value_pairs=[(case["m01"]["qrefs"]["X"], 1)],
        pairing_authority=cond_b.comparability_authority_ref,
        source_universe_ref=case["consumer_query"].source_universe_ref,
        release_ref=case["consumer_query"].release_ref,
    )
    adm = EPP.make_qualified_n10e_slice_admission_contract(
        admission_id="ADM_EXT_NEG",
        query_digest=emp_q.ref.content_hash,
        risk_set_digest=semantic_hash(canonicalize(emp_q.risk_set_ref)),
        release_digest=case["release"].content_hash,
        authorized_use="SLICE_USE",
        grant_digest=h("grant_ext"),
        target_digest=case["consumer_query"].target_ref.content_hash,
        consumer_id="CONS_EXT",
        product_digest=h("prod_ext"),
        active_family_ids=("F1", "F8"),
    )
    pkt = UEE.issue_qualified_noncanary_n10e_extension(
        admission_contract=adm, authorized_use="SLICE_USE", grant_digest=h("grant_ext"),
        consumer_id="CONS_EXT", product_digest=h("prod_ext"), repository=case["repository"],
        empirical_query=emp_q, predicate=pred, authority_registry=case["registry"],
        release_refs=(case["release"],), consumer_query=case["consumer_query"],
        model_rule=case["model_rule"], condition_binding_witness=wit,
    )
    contract(pkt)

    bad_pay = json.loads(pkt.payload_json)
    bad_pay["active_family_ids"] = ["UNADMITTED_FAM"]
    reject(lambda: replace(
        pkt,
        active_family_ids=("UNADMITTED_FAM",),
        payload_json=dump(bad_pay),
        content_hash=semantic_hash(bad_pay),
    ), "rehashed QualifiedNonCanaryN10ESlicePacket with mismatched active_family_ids", (UEE.ProviderExtensionError,))


def test_rvb10_ssa_non_hex64_release_digest_rejected():
    SSA, F8B, F8P, su, rel1, app1, app2, align1, align2, f8_q, f8_rule, f8_ev, breq1 = _build_f8_fixture()
    reject(lambda: SSA.verify_joint_n9_n10e_applicability_alignment(
        app1, queried_source_universe_ref=su, n9_release_digest="Z" * 64, n10e_release_digest="Z" * 64,
        n9_as_of=2006, n10e_query_time=2006, n9_known_at=2008,
        n9_purpose_use_code="USE", n10e_purpose_use_code="USE", n9_recipient_id="REC", n10e_recipient_id="REC",
    ), "non-hex64 release_digest", (SSA.ServiceSourceApplicabilityError,))


def test_rvb10_f8_spliced_alignment_receipt_rejected():
    SSA, F8B, F8P, su, rel1, app1, app2, align1, align2, f8_q, f8_rule, f8_ev, breq1 = _build_f8_fixture()
    reject(lambda: F8B.evaluate_n10w_dual_parent_f8_scope_join(
        binding_request=breq1, applicability_receipt=app1, alignment_receipt=align2,
        query=f8_q, rule=f8_rule, evidence=(f8_ev,), currentness_result=None,
    ), "mismatched alignment_receipt spliced onto applicability_receipt")


def test_rvb10_f8_walkback_duplicate_branch_userdict_freeze_and_step_suppression():
    SSA, F8B, F8P, su, rel1, app1, app2, align1, align2, f8_q, f8_rule, f8_ev, breq1 = _build_f8_fixture()
    ledger = F8P.evaluate_f8_walkback_losses_and_disagreement(
        query=f8_q, rule=f8_rule, evidence=(f8_ev,),
        disagreement_branches=(UserDict({"branch_id": "B_MAJ", "stance": "opt1", "support_n": 12}),),
    )
    contract(ledger)

    reject(lambda: F8P.evaluate_f8_walkback_losses_and_disagreement(
        query=f8_q, rule=f8_rule, evidence=(f8_ev,),
        disagreement_branches=({"branch_id": "DUP", "stance": "opt1", "support_n": 5}, {"branch_id": "DUP", "stance": "opt2", "support_n": 3}),
    ), "duplicate disagreement branch_id", (F8P.PositionedSubjectPossibilityError,))

    suppressed_pay = json.loads(ledger.payload_json)
    suppressed_pay["walkback_step_losses"] = []
    reject(lambda: replace(
        ledger,
        walkback_step_losses=(),
        payload_json=dump(suppressed_pay),
        content_hash=semantic_hash(suppressed_pay),
    ), "rehashed F8WalkbackLossAndDisagreementLedger suppressing dropped-conditioner steps", (F8P.PositionedSubjectPossibilityError,))


def test_rvb03_wire_serialized_json_private_ref_leak_rejected(tmp_path):
    c = runtime(tmp_path)
    w = assemble(c)
    _, off_alt = W.export_public_seam_offer_from_n9_and_alternative(
        wire_store=c.wire, n9_bundle=w, public_alternative_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        public_alternative_status="FACILITATED", domain="D3",
    )
    fp_pay = {
        "object_id": "OBJ_1", "version": 1, "kind_code": "NOTICE", "site_id": "SITE_1",
        "carrier_id": "CAR_1", "channel_ids": ["CH_1"],
        "quantities": [{"sort_id": "CAP", "unit": "COUNT", "lo": [1, 1], "hi": [2, 1], "lo_closed": True, "hi_closed": True}],
        "rights": [], "expiry": 2022, "predecessor_event_refs": [],
    }
    priv_qty = c.wire.put(
        "Quantity",
        {"sort_id": "PRIV_Q", "unit": "COUNT", "lo": [1, 1], "hi": [1, 1], "lo_closed": True, "hi_closed": True},
        private_withheld=True,
    )
    fp_serial_leak = {**fp_pay, "carrier_id": dump({"hidden_ref": priv_qty})}
    offer_serial_leak = {
        **off_alt,
        "kind": "PUBLIC_PREMISE",
        "projection_ref": V.compute_record_ref("FactProposal", fp_serial_leak),
        "payload": fp_serial_leak,
    }
    refused(lambda: V.verify_no_inline_or_transitive_private_leakage(c.wire, offer_serial_leak),
            "serialized JSON string holding private_withheld ref")


def test_rvb03_wire_two_locus_private_withheld_evidence_warrant_rejected(tmp_path):
    c = runtime(tmp_path)
    w = assemble(c)
    ent_l = c.wire.put("Entrance", {
        "locus_id": "LOC_L", "basis": "OBSERVED_COHERENT", "support_ref": h("sl"), "route_ref": h("rl"),
        "coexposure_ref": h("cl"), "availability_ref": h("al"), "history_refs": [], "constraint_refs": [],
    })
    ent_r = c.wire.put("Entrance", {
        "locus_id": "LOC_R", "basis": "OBSERVED_COHERENT", "support_ref": h("sr"), "route_ref": h("rr"),
        "coexposure_ref": h("cr"), "availability_ref": h("ar"), "history_refs": [], "constraint_refs": [],
    })
    base_ev = dict(w.n9_record["evidence"][0])
    priv_ev = c.wire.put("Evidence", {
        **base_ev, "modality": "PUBLIC_RECORD", "tier": "T1", "premise_kind": "ROSTER",
        "locator": "LINK:LOC_L|LOC_R", "entity_id": "HH_PRIV", "construct_ref": h("unrel"),
    }, private_withheld=True)
    slot = {
        "id": "S1", "locus_id": "LOC_L", "account_id": "A1", "site_id": "ST1", "start": 1, "end": 2,
        "amount": [1, 1], "unit": "HOURS", "exclusivity_id": "EX1", "status": "PROPOSED",
        "gate_ref": h("g1"), "substitute_refs": [],
    }
    refused(lambda: V.verify_two_locus_observed_link_evidence_loci(c.wire, {
        "id": "PAIR_PRIV_WARRANT", "left_ref": ent_l, "right_ref": ent_r, "pairing_basis": "OBSERVED_LINK",
        "pairing_warrant_ref": priv_ev, "common_refs": [h("cm")], "binding_refs": [],
        "slots": [slot], "link_history_refs": [], "residual_refs": [],
    }), "private_withheld Evidence warranting public two-locus Pair")


def test_rvb03_g0b_derived_new_grant_id_widening_window_rejected(tmp_path):
    c = runtime(tmp_path)
    newer_reg = W.G0bAuthorityRegistry(frozenset({"issuer-lab"}), current_epoch=2)
    newer_reg.add_record(c.grant)
    newer_reg.add_record(replace(c.grant, grant_id="derived-wider-child", authority_epoch=2, valid_to=2099))
    refused(lambda: W.verify_g0b_nonexpanding_trust_extension(c.reg, newer_reg),
            "derived child G0B grant widening validity window")
