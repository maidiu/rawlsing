"""Independent verification of the ten Order 12 owners.

The identical file runs against the original R24 tree and in the R25 tree.
C3_PLAN_BUNDLE_DIR points to the supplied offline plan (R14 or its R15 update).
No earlier test is imported. Test data are local and carry no real-world authority.
"""
from __future__ import annotations

import ast
from collections import Counter, UserDict
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import fields, is_dataclass, replace
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import zipfile

import pytest

import PYAT_FORGE_TRANCHE as F
import PYAT_GSS_MULTIWAVE_WORKLOADS as G
import PYAT_N9_N10W_WORLD_SERVICE as W
import PYAT_OD_HARMONIZER_COMPILER as H
import PYAT_PRODUCTION_OPERATOR as O
import PYAT_SEAM_PROPOSED_WIRE_V1 as V
import PYAT_WAVE_R157_ADAPTER as A
import mastra.adjudication as J
import mastra.custody as C
from rawlsing_next import pre553_distinct_cold_i03_batch as B
from PYAT_C1_CONVERGENCE_GATE import _abi
from PYAT_CROSSWAVE_FIELD_HISTORY import EXTERNAL_STRUCTURAL_ESTATE_36

ROOT = Path(O.__file__).resolve().parent
PLAN = Path(os.environ["C3_PLAN_BUNDLE_DIR"]) if os.environ.get("C3_PLAN_BUNDLE_DIR") else None
COURT = Path(__file__).name
ORIGINAL = "cfbdce67d2c7830bb3709ed1b874456037c38cfc6d4143ef00f8e257e8bd5286"
ABI = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
WELD = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
OWNERS = ('PYAT_FORGE_TRANCHE.py',
 'PYAT_GSS_MULTIWAVE_WORKLOADS.py',
 'PYAT_N9_N10W_WORLD_SERVICE.py',
 'PYAT_OD_HARMONIZER_COMPILER.py',
 'PYAT_PRODUCTION_OPERATOR.py',
 'PYAT_SEAM_PROPOSED_WIRE_V1.py',
 'PYAT_WAVE_R157_ADAPTER.py',
 'mastra/adjudication.py',
 'mastra/custody.py',
 'rawlsing_next/pre553_distinct_cold_i03_batch.py')
LOCKS = {'PYAT_OPERATOR_COLD_FF01_WELD.py': 'deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b',
 'authored_world_handoff.py': '43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3',
 'rawlsing_next/_pre553_c11_execution_view.py': '58c2e6aa3d2f4456611f6b1e0fe8836cd1c94441644b7f926af31b6e75e7315f',
 'rawlsing_next/_pre553_country_preparation.py': '1066f74f902245296780eb32d0811c52e6187790564ef550dbc77ca3c65280be',
 'rawlsing_next/pre553_c11_ingest.py': '2227ae4c9542289767b808eaa716843fef7174675f42f63894c4022d159d1b70',
 'rawlsing_next/pre553_c11_integrity.py': 'af511be987568ccf4c46c37c146093d047667f1cfee4c5d9cfe3af2e2a7ad571',
 'rawlsing_next/pre553_c11_repository.py': '344e45278737acd43f7c997feeac92989c330e6937108d69ae29386e0500fa84',
 'rawlsing_next/pre553_carrier_execution.py': '9e773e4936b0208d29e3f5a7ef4419f23829b34f9e99946b3c66af4e55b5eb6c',
 'rawlsing_next/pre553_country_numeric_carrier.py': 'ecb3a0caeb39df47fedc5a157bbe34086536c5ce84a292a67f8f574910bd1ead',
 'rawlsing_next/pre553_empirical_authority.py': '17221cba49e86fdeb861c62e1fbfdd9fe69d3f08f55d0bb5498f676ad8273506',
 'rawlsing_next/pre553_empirical_objects.py': 'bf10b0fb4671736fb1befa841463c175c83d480e64d652a83585e1d6fdd34672',
 'rawlsing_next/pre553_physical_decoder.py': '2b58bf9608c02c762b4dc896905e14118d8ed206c46dc7bd748c3a86c5215661',
 'rawlsing_next/pre553_r5_codec.py': 'fc3aaec95d1ea6b396afb7484e5b58a242a878f9a003b47a30d7f35d48eaa9ae',
 'rawlsing_next/pre553_source_backed_c11_facade.py': '1b046497e6038f2cea0e16e1c307d1e6c0c8f8e5e19b29ba6fbbbba1a1f9255e',
 'rawlsing_next/pre553_source_mapping_metadata.py': 'e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1',
 'relational_context.py': 'be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587',
 'tools/golddust.py': 'bc44bcbe5908b2f40e0f0bb10155bcaa194b4bb638d5362a671f44e9d460d61f'}
UNCHANGED = '60ee4b7cf62f43a8f819dfdb9b643615559d67c8a50574f44fb8af61dc7e53a9'
PURE = ("PYAT_C1_CONVERGENCE_GATE.py", "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
        "PYAT_F7_HISTORICAL_CHANGE.py", "PYAT_N9_N10W_WORLD_SERVICE.py", "PYAT_SEAM_PROPOSED_WIRE_V1.py")
CLOSED = ("authored_world_handoff", "relational_context", "um_sorok_organism", "temporal_method_candidate")
CLEAN = tuple("SRC%02d" % i for i in (1, 2, 3, 7, 8, 9, 10, 16, 17, 21, 22, 23, 24, 25, 26))
FAIL = (ValueError, TypeError, PermissionError, A.WaveR157AdapterError, J.Held, C.CustodyChanged)

def check(truth, note):
    if not truth:
        raise AssertionError(note)

def eq(actual, expected, note):
    if type(actual) is not type(expected) or actual != expected:
        raise AssertionError(f"{note}. Got {str(actual)[:160]!r}, expected {str(expected)[:160]!r}")

def reject(fn, note, errors=FAIL, reason=None):
    try:
        fn()
    except errors as exc:
        if reason is not None:
            check(reason in str(exc), f"{note} failed for an unrelated reason {exc}")
        return exc
    raise AssertionError(note + " was accepted")

def raw(x):
    if is_dataclass(x):
        return {f.name:raw(getattr(x, f.name)) for f in fields(x)}
    if isinstance(x, Mapping):
        return {k:raw(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [raw(v) for v in x]
    return x

def encode(x):
    return json.dumps(raw(x), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()

def sha(b):
    return hashlib.sha256(b if type(b) is bytes else encode(b)).hexdigest()

def disk(root):
    return {str(p.relative_to(root)):("link", os.readlink(p)) if p.is_symlink() else
            "directory" if p.is_dir() else sha(p.read_bytes()) for p in root.rglob("*")}

def tree(root):
    return {n:d for n,d in disk(root).items() if d!="directory" and not n.endswith((".pyc",".pyo"))
            and {"__pycache__", ".pytest_cache"}.isdisjoint(Path(n).parts)}

def merkle(entries):
    return sha("".join(k+"\t"+v+"\n" for k,v in sorted(entries.items())).encode())

def immutable(x, where="root"):
    if is_dataclass(x):
        check(x.__dataclass_params__.frozen, where + " mutable record")
        for f in fields(x):
            immutable(getattr(x, f.name), where+"."+f.name)
    elif isinstance(x, Mapping):
        eq(type(x), MappingProxyType, where+" mutable map")
        for k,v in x.items():
            immutable(v, where+str(k))
    elif type(x) in (tuple, frozenset):
        for item in x:
            immutable(item, where+"[]")
    else:
        check(not isinstance(x, (list, set, bytearray, float)), where+" mutable or inexact value")

def integrity(obj):
    immutable(obj, type(obj).__name__)
    for field, mismatch in (("content_hash", "b"*64), ("payload_json", "{}")):
        if hasattr(obj, field):
            reject(lambda: replace(obj, **{field:mismatch}), type(obj).__name__+" inconsistent "+field)

def reseal(obj, **changes):
    payload=json.loads(obj.payload_json)
    for key, value in changes.items():
        check(key in payload, "control requires an explicit payload field "+key)
        payload[key] = raw(value)
    data=encode(payload)
    return replace(obj, **changes, payload_json=data.decode(), content_hash=sha(data))

def no_actor():
    eq(sorted(m for m in sys.modules if m.startswith(CLOSED)), [], "closed actor module import")

@contextmanager
def observe(*required):
    owners={n[:-3].replace("/",".") for n in OWNERS}
    old=sys.getprofile()
    counts=Counter()
    def watch(frame, event, arg):
        if event=="call":
            module=frame.f_globals.get("__name__")
            if module in owners or (module in ("rawlsing_next.pre553_s04_i05_reception",
                    "rawlsing_next.pre553_s04_field_forge_v3_bridge","rawlsing_next.pre553_analytical_composition",
                    "rawlsing_next.pre553_s04_ff01_consumer","UNIVERSAL_INQUIRY_ENGINE")
                    and frame.f_code.co_name in ("issue_v551j_joint_packet","join_v552j_independent_legs",
                    "read_v552j_at_v553_first_consumer","receive_v551j_at_ff01","inquiry_record")):
                counts[module+"."+frame.f_code.co_qualname]+=1
    sys.setprofile(watch)
    try:
        yield counts
    finally:
        sys.setprofile(old)
        if os.environ.get("REVIEW_PROFILE"):
            with open(os.environ["REVIEW_PROFILE"], "ab") as out:
                out.write(encode(counts)+b"\n")
    absent=set(required)-{k.rsplit(".",1)[-1] for k in counts}
    check(not absent, "missing execution "+str(sorted(absent)))
    no_actor()

def test_vv01_exact_locks_and_no_owner_drift():
    entries=tree(ROOT)
    eq(_abi(), ABI, "carrier ABI")
    eq(len(LOCKS),17,"locked files")
    eq({k:entries[k] for k in LOCKS}, LOCKS, "byte locks")
    rest={k:v for k,v in entries.items() if k not in OWNERS and k!=COURT}
    eq(len(rest), 887, "unchanged complement")
    eq(merkle(rest), UNCHANGED, "unrelated edit or earlier test drift")
    no_actor()

def test_vv01_syntax_vocabulary_and_boundaries():
    forbidden=(*CLOSED, "_test_only_gss_slice_fixture", "c175_material_world_preview", "construct_parent",
               "researchledger", "sorok_owner_dependency")
    for name in sorted(set((*PURE,*OWNERS,COURT))):
        p=Path(__file__) if name==COURT else ROOT/name
        for node in ast.walk(ast.parse(p.read_bytes(), filename=name)):
            check(not isinstance(node, ast.Assert), name+" disabled under -O")
            if name in PURE:
                check(not isinstance(node,ast.Div) and not (isinstance(node,ast.Constant) and type(node.value) is float),
                      name+" inexact expression")
                if isinstance(node,(ast.Import,ast.ImportFrom,ast.Call)):
                    expr=ast.unparse(node.func if isinstance(node,ast.Call) else node).casefold()
                    check(all(token not in expr for token in forbidden), name+" forbidden coupling")
    for stem in ("ALIGNMENT","TRAJECTORY_STRUCTURE","CONCEPT_FORMATION","RELATIONAL_ONTOLOGY_COMPOSITION",
                 "INQUIRY_ENGINE","STRUCTURAL_EXPLANATION"):
        s=(ROOT/("UNIVERSAL_"+stem+".py")).read_text().casefold()
        for token in ("survey","respondent","questionnaire","barometer","world values","arab","i03","s04","country","wave"):
            check(token not in s, stem+" contains "+token)

# VV-02. The ledger values are from the supplied plan. Construct independently
# selected rows with an actual edition change for each reported discrepancy.
def ledger():
    counts={4:(340,21),22:(365,24),24:(91,0),26:(510,5),33:(104,38),34:(414,89),35:(3126,314),36:(681,495)}
    return [dict(id="SRC%02d"%i, reported_stale_memberships=counts.get(i,(0,0))[0],
                 reported_stale_comparisons=counts.get(i,(0,0))[1]) for i in range(1,37)]

def relation(key,src="SRC04",edition="new"):
    return dict(row_id=key, source_id=src, edition_id=edition, known_source_editions=["old","new"],
                relation_effect_id="effect-"+key,valid_on_selected_wave=True)

def registrar(root, *, stale=False):
    p=root/"immutable.db"
    if not p.exists():
        p.write_bytes(b"read only baseline\x00\x01")
    return dict(staging_dir=root/"stage", baseline_db_path=p, snapshot_id="review-01",
                survey_selection=UserDict(SRC04="new"),
                membership_rows=[relation("member",edition="old" if stale else "new")],
                comparison_rows=[relation("comparison")], wave_stale_ledger_rows=ledger(),
                rebind_resolutions={"member":dict(classification="REVIEWED_REBIND", review_authority_ref=sha("review"))}
                                   if stale else {})

def repair(args):
    return H.repair_selected_edition_registrar_joins(**args)

def test_vv02_all_6617_selected_edition_discrepancies_and_reversible_bytes(tmp_path):
    args=registrar(tmp_path)
    srcs=[w["id"] for w in ledger()]
    args["survey_selection"]=MappingProxyType(dict.fromkeys(srcs,"new"))
    for r in ledger():
        for kind,name in (("membership","memberships"),("comparison","comparisons")):
            for n in range(r["reported_stale_"+name]):
                key=f"{kind}-{r['id']}-{n}"
                args[kind+"_rows"].append(relation(key,r["id"],"old"))
                args["rebind_resolutions"][key]={"classification":"REVIEWED_REBIND","review_authority_ref":sha([key,"new"])}
    original=args["baseline_db_path"].read_bytes()
    with observe("repair_selected_edition_registrar_joins"):
        result=repair(args)
    eq((result.reconciled_stale_memberships,result.reconciled_stale_comparisons),(5631,986),"baseline")
    eq(result.classification_counts["REVIEWED_REBIND"],6617,"row coverage")
    eq(len(result.preserved_relation_effects),6619,"selected effects")
    ptr=args["staging_dir"]/"ACTIVE_HARMONIZER_POINTER.json"
    eq(sha(ptr.read_bytes()),result.pointer_sha256,"pointer identity")
    info=json.loads(ptr.read_bytes())
    snap=args["staging_dir"]/info["active_snapshot_file"]
    eq(sha(snap.read_bytes()),result.staged_snapshot_sha256,"snapshot identity")
    eq(Path(info["rollback_immutable_baseline_file"]).read_bytes(),original,"rollback")
    eq(args["baseline_db_path"].read_bytes(),original,"baseline")
    check(info["reversible"] is True and all(r["edition_id"]=="new" for r in json.loads(snap.read_bytes())["active_rows"]),
          "stale active edition")

@pytest.mark.parametrize("bad",["verify","unreviewed","valid-held","unknown-target","dropped-ledger-row","boolean-zero",
                                "wrong-target","duplicate-row","unbound-review","orphan-effect"])
def test_vv02_anti_join_refuses_invalid_scope_before_any_write(tmp_path,bad):
    args=registrar(tmp_path,stale=True)
    item=args["membership_rows"][0]
    res=args["rebind_resolutions"]["member"]
    if bad=="verify":
        args["verify_clean_only"]=True
    if bad=="unreviewed":
        args["rebind_resolutions"]={}
    if bad=="valid-held":
        res["classification"]="HELD"
    if bad=="unknown-target":
        item["known_source_editions"]=["old"]
    if bad=="dropped-ledger-row":
        args["wave_stale_ledger_rows"].pop(0)
    if bad=="boolean-zero":
        args["wave_stale_ledger_rows"][0]["reported_stale_memberships"]=False
    if bad=="wrong-target":
        res["target_edition_or_null"]="elsewhere"
    if bad=="duplicate-row":
        args["membership_rows"].append(dict(item))
    if bad=="unbound-review":
        args["rebind_resolutions"]["absent"]=dict(res)
    if bad=="orphan-effect":
        args["comparison_rows"][0]["edition_id"]="old"
        res.update(classification="SUPERSEDED",replacement_effect_preserved=False)
        args["rebind_resolutions"]["comparison"]=dict(res)
    before=disk(tmp_path)
    reject(lambda:repair(args),bad)
    eq(disk(tmp_path),before,"rejected registrar transaction changed disk")

@pytest.mark.parametrize("bad",["snapshot","pointer","component","dangling","escape","overwrite","baseline-link"])
def test_vv02_staging_custody_and_immutable_baseline(tmp_path,bad):
    args=registrar(tmp_path)
    stage=args["staging_dir"]
    stage.mkdir()
    ptr=stage/"ACTIVE_HARMONIZER_POINTER.json"
    snap=stage/"review-01.snapshot.json"
    if bad in ("snapshot","pointer"):
        args["baseline_db_path"]=snap if bad=="snapshot" else ptr
        args["baseline_db_path"].write_bytes(b"immutable")
    if bad=="component":
        (tmp_path/"redirect").symlink_to(stage,target_is_directory=True)
        args["staging_dir"]=tmp_path/"redirect"
    if bad=="dangling":
        ptr.symlink_to(tmp_path/"missing")
    if bad=="escape":
        args["snapshot_id"]="../sibling"
    if bad=="overwrite":
        repair(args)
        args["comparison_rows"][0]["relation_effect_id"]="changed"
    if bad=="baseline-link":
        (tmp_path/"linked.db").symlink_to(args["baseline_db_path"])
        args["baseline_db_path"]=tmp_path/"linked.db"
    before=disk(tmp_path)
    reject(lambda:repair(args),bad)
    eq(disk(tmp_path),before,"custody failure modified files")

def test_vv02_pointer_write_failure_rolls_back(tmp_path,monkeypatch):
    args=registrar(tmp_path)
    repair(args)
    args["snapshot_id"]="review-02"
    real=os.replace
    def fail(src,dst,*a,**kw):
        if Path(dst).name=="ACTIVE_HARMONIZER_POINTER.json":
            raise OSError("simulated write failure")
        return real(src,dst,*a,**kw)
    monkeypatch.setattr(os,"replace",fail)
    before=disk(tmp_path)
    reject(lambda:repair(args),"publication after failed pointer",FAIL+(OSError,))
    eq(disk(tmp_path),before,"orphaned snapshot after failed pointer")

def test_vv01_registrar_receipts_validate_their_derivations(tmp_path):
    args=registrar(tmp_path,stale=True)
    snap=repair(args)
    integrity(snap)
    row=snap.discrepancies[0]
    reject(lambda:replace(row,is_orphaned=1),"integer orphan flag")
    reject(lambda:replace(row,review_authority_ref=None),"missing rebind review")
    reject(lambda:replace(snap,preserved_relation_effects="abc"),"string effects")
    reject(lambda:replace(snap,classification_counts=UserDict(dict(snap.classification_counts,CONSERVED=True))),"bool count")
    reject(lambda:reseal(snap,preserved_relation_effects=("invented",)),"rehashed effect substitution")

def qualification(tmp_path):
    dag={"seed":["left","right"],"left":["end"],"right":["end"],"end":[],"independent":[]}
    packs=[dict(pack_id="p-"+dom,domain=dom,variables=[UserDict(var_id=dom+"-1",od_qualification="OBSERVED_PRACTICE")],
                source_to_use_comparison_fresh=True,semantic_regression_detected=False,reviewer_signed=True)
           for dom in H.T11_MANDATORY_SIX_DOMAINS]
    return dict(harmonizer_owner_id="review desk",separate_reviewer_id="second reader",t09_snapshot=repair(registrar(tmp_path)),
                domain_packs=packs,product_dag_edges=UserDict(dag),product_digests_before={k:sha([k,1]) for k in dag},
                product_digests_after={k:sha([k,1 if k=="independent" else 2]) for k in dag},changed_root_products=["seed"],
                remediation_tracks_status=UserDict(dict.fromkeys(H.T11_MANDATORY_SIX_REM_TRACKS,"RECONCILED_CLOSED")),
                certified_waves=CLEAN)

def qualify(args):
    return H.requalify_candidate_estate_and_extend_domain_mappings(**args)

def test_vv02_exact_six_domain_diamond_and_cut(tmp_path):
    a=qualification(tmp_path)
    first=a["domain_packs"][0]
    first["variables"]=[dict(var_id=str(i),od_qualification="OBSERVED") for i in range(180)]
    with observe("requalify_candidate_estate_and_extend_domain_mappings"):
        scoped=qualify(a)
    eq(scoped.recomputed_changed_descendants,("end","left","right","seed"),"diamond traversal")
    eq(scoped.unaffected_product_ids,("independent",),"unaffected bytes")
    eq(len(scoped.pending_t10_waves),7,"scoped hold")
    eq(len(scoped.domains_covered),6,"six domains")
    eq(len(scoped.remediation_tracks_status),6,"remediation coverage")
    integrity(scoped)
    for pack in scoped.packs:
        integrity(pack)
    reject(lambda:replace(scoped.packs[0],variable_count=True),"bool variable_count")
    reject(lambda:replace(scoped,packs=b"bad"),"bytes pack list")
    a["certified_waves"]=H.T11_CANDIDATE_22_WAVES
    reject(lambda:qualify(a),"missing full-cut digest")
    a["separate_cut_acceptance_digest"]=sha("independent 22")
    full=qualify(a)
    eq(full.twenty_two_wave_cut_disposition,"ACCEPTED_22_WAVE_CUT","independent full acceptance")
    a["remediation_tracks_status"].clear()
    eq(len(full.remediation_tracks_status),6,"caller mutation escaped")
    integrity(full)

@pytest.mark.parametrize("bad",["target","self","stale","partial","cycle","different","unchanged","unsigned","no-freshness",
    "violation-int","duplicate","oversize","bad-semantics","missing-track","duplicate-wave","open-track","wrong-review","nan"])
def test_vv02_estate_refuses_partial_or_inconsistent_review(tmp_path,bad):
    a=qualification(tmp_path)
    pack=a["domain_packs"][0]
    if bad=="target":
        a["membership_count_target_only"]=True
    if bad=="self":
        a["separate_reviewer_id"]="REVIEW-desk"
    if bad=="stale":
        pack["source_to_use_comparison_fresh"]=False
    if bad=="partial":
        a["domain_packs"].pop()
    if bad=="cycle":
        a["product_dag_edges"]["end"].append("seed")
    if bad=="different":
        a["product_digests_after"]["independent"]=sha("drift")
    if bad=="unchanged":
        a["product_digests_after"]["right"]=a["product_digests_before"]["right"]
    if bad=="unsigned":
        del pack["reviewer_signed"]
    if bad=="no-freshness":
        del pack["source_to_use_comparison_fresh"]
    if bad=="violation-int":
        pack["variables"][0]["rule8_violation"]=1
    if bad=="duplicate":
        pack["variables"]*=2
    if bad=="oversize":
        pack["variables"]=[dict(var_id=str(j),od_qualification="activity") for j in range(181)]
    if bad=="bad-semantics":
        pack["variables"][0]["od_qualification"]="attitude inheritance"
    if bad=="nan":
        pack["variables"][0]["amount"]=float("nan")
    if bad=="missing-track":
        a["remediation_tracks_status"].popitem()
    if bad=="duplicate-wave":
        a["certified_waves"]+=CLEAN[:1]
    if bad in ("open-track","wrong-review"):
        a["certified_waves"]=H.T11_CANDIDATE_22_WAVES
        a["separate_cut_acceptance_digest"]=sha("independent acceptance")
        if bad=="open-track":
            a["remediation_tracks_status"]["REM-01"]="SCOPED_ACTIVE_HOLD_PENDING_T10"
        else:
            a["separate_cut_acceptance_digest"]=a["t09_snapshot"].content_hash
    reject(lambda:qualify(a),bad)

def test_vv02_changed_output_proof_is_bound(tmp_path):
    a=qualification(tmp_path)
    out=qualify(a)
    a["product_digests_after"]["end"]=sha("different artifact")
    alt=qualify(a)
    check(out.content_hash!=alt.content_hash,"different product outputs have identical requalification receipt")

def test_vv01_resealed_estate_cannot_duplicate_partitions(tmp_path):
    out=qualify(qualification(tmp_path))
    reject(lambda:reseal(out,certified_waves=out.certified_waves+out.certified_waves[:1]),"duplicate certification")

# VV-03. Do not use the order of the input mapping as recovery order.
def cohorts(count=14):
    out=UserDict()
    ordered=[w for fam in ("EVS","LITS","SOUTH_ASIA","FIABC") for w in A.T12_FAMILY_WAVES[fam]]
    for n,w in reversed(list(enumerate(ordered))):
        record=dict(disposition="DEFERRED_EXPLICIT",family_order_reviewed=True,
                    unit_grain="SEPARATED_HOUSEHOLD_AND_PERSON",encoding_verified="LATIN1_PREIMAGE_CONSERVED",
                    rare_categorical_preserved=True,g01_c4r2a_negatives_preserved=True)
        if n<count:
            record.update(disposition="RECOVERED_SCOPED",wave_clock=1991+n,
                          authority_issuer="independent board",release_decision_digest=sha([w,"release"]),
                          t05_t11_stage_digests=UserDict({f"T{i:02}":sha([w,i]) for i in range(5,12)}))
            if w in A.T12_FAMILY_WAVES["FIABC"]:
                record["fiabc_preimage_digest"]=sha(["preimage",w])
        out[w]=record
    return out

def resolve(specs,**kw):
    return A.resolve_deferred_and_frozen_cohorts(cohort_specs=specs,**kw)

def test_vv03_recovered_order_explicit_holds_and_per_wave_receipts():
    specs=cohorts(9)
    specs["SRC30"]["disposition"]="UNAVAILABLE_EXPLICIT"
    with observe("resolve_deferred_and_frozen_cohorts"):
        result=resolve(specs)
    eq(result.denominator_35_preserved,35,"original waves")
    eq(result.deferred_14_accounted,14,"frozen coverage")
    eq(len(result.explicit_deferred_or_unavailable_waves),5,"unrecovered waves")
    eq(tuple(dict.fromkeys(s.cohort_family for s in result.steps)),("EVS","LITS","SOUTH_ASIA","FIABC"),"order")
    eq(len({v for s in result.steps for v in s.t05_t11_stage_digests.values()}),9*7,"wave-stage identity")
    specs["SRC18"]["t05_t11_stage_digests"].clear()
    eq(len(result.steps[0].t05_t11_stage_digests),7,"mutable caller alias")
    for s in result.steps:
        integrity(s)
    integrity(result)
    reject(lambda:replace(result,denominator_35_preserved=True),"bool denominator")
    reject(lambda:replace(result.steps[0],wave_clock=True),"bool clock")
    reject(lambda:replace(result.steps[0],t05_t11_stage_digests="T05"),"bare digest sequence")
    reject(lambda:replace(result,recovery_order_enforced=b"EVS"),"bare family sequence")

@pytest.mark.parametrize("bad",["automatic_thaw","pooled_clock","remove_deferred_from_denominator","missing-wave","stage",
     "partial-pool","cross-pool","pooled-release","pooled-stage","within-stage","forged","normalized-forgery",
     "fiabc-order","implicit-order","partial-order","preimage","negatives","grain","rare","encoding","unconfirmed","bool"])
def test_vv03_recovery_has_no_sibling_credit_or_implicit_thaw(bad):
    a=cohorts()
    one=a["SRC18"]
    flags={}
    if bad in ("automatic_thaw","pooled_clock","remove_deferred_from_denominator"):
        flags[bad]=True
    if bad=="missing-wave":
        a.pop("SRC32")
    if bad=="stage":
        del one["t05_t11_stage_digests"]["T07"]
    if bad in ("partial-pool","cross-pool"):
        a["SRC20" if bad=="partial-pool" else "SRC14"]["wave_clock"]=one["wave_clock"]
    if bad=="pooled-release":
        a["SRC14"]["release_decision_digest"]=one["release_decision_digest"]
    if bad=="pooled-stage":
        a["SRC19"]["t05_t11_stage_digests"]["T07"]=one["t05_t11_stage_digests"]["T07"]
    if bad=="within-stage":
        one["t05_t11_stage_digests"]["T06"]=one["t05_t11_stage_digests"]["T05"]
    if bad in ("forged","normalized-forgery"):
        one["authority_issuer"]="SYNTHETIC" if bad=="forged" else "Test-Only"
    if bad in ("fiabc-order","implicit-order","partial-order"):
        pending=cohorts(0)
        for wid in ("SRC11","SRC12","SRC13") if bad!="partial-order" else ("SRC20",):
            a[wid]=pending[wid]
            a[wid]["family_order_reviewed"]=False
            if bad=="implicit-order":
                del a[wid]["family_order_reviewed"]
    if bad=="preimage":
        del a["SRC28"]["fiabc_preimage_digest"]
    if bad=="negatives":
        one["g01_c4r2a_negatives_preserved"]=False
    if bad=="grain":
        one["household_person_conflated"]=True
    if bad=="rare":
        one["rare_categorical_preserved"]=False
    if bad=="encoding":
        a["SRC29"]["latin1_corrupted"]=True
    if bad=="unconfirmed":
        del one["g01_c4r2a_negatives_preserved"]
    if bad=="bool":
        one["household_person_conflated"]=1
    reject(lambda:resolve(a,**flags),bad)

def test_vv01_cohort_direct_constructor_rechecks_conditional_fields():
    result=resolve(cohorts())
    reject(lambda:replace(result.steps[0],fiabc_preimage_digest=[]),"mutable non-FIABC evidence")
    reject(lambda:replace(result.steps[-1],t05_t11_stage_digests=dict.fromkeys(A.T12_REQUIRED_T05_T11_STAGE_KEYS,sha(0))),
           "one digest repeated for seven stages")

def admin(**changes):
    kw=dict(wave_id="SRC01",survey_year=2016,questionnaire_page_locators=["PAGE:BALLOT_A:003","PAGE:BALLOT_A:004"],
            ballot_id="BALLOT_A",administration_mode="PHONE_CATI",unit_grain="HOUSEHOLD",
            raw_latin1_bytes=bytes(range(256)),rare_category_counts=UserDict({"r1":1,"r8":7}))
    kw.update(changes)
    return G.resolve_deferred_gss_pages_and_administration(**kw)

def test_vv03_gss_preimage_and_rare_category_separation():
    with observe("resolve_deferred_gss_pages_and_administration"):
        counts=UserDict({"r1":1,"r8":7})
        x=admin(rare_category_counts=counts)
        y=admin(unit_grain="PERSON")
        z=admin(administration_mode="IN_PERSON_CAPI")
    counts.clear()
    eq(dict(x.rare_category_counts),{"r1":1,"r8":7},"rare categories")
    eq(x.latin1_preimage_sha256,sha(bytes(range(256))),"Latin-1 preimage")
    eq(len({x.content_hash,y.content_hash,z.content_hash}),3,"grain and administration")
    integrity(x)
    reject(lambda:replace(x,survey_year=True),"bool year")
    reject(lambda:replace(x,rare_category_counts={"rare":True}),"bool count")

@pytest.mark.parametrize("bad",["empty","blank","different","duplicated","bare","bytes","pooled","unasked","grain",
                                "badcount","inf","preimage","unknown","no-page"])
def test_vv03_gss_administration_and_page_authority(bad):
    locs={"empty":["PAGE:"],"blank":["PAGE:  "],"different":["PAGE:BALLOT_B:003"],
          "duplicated":["PAGE:1","PAGE:1"],"bare":"PAGE:1","bytes":b"PAGE:1","unknown":["ARTICLE:1"],
          "no-page":["PAGE:BALLOT_A:"]}
    flags={"pooled":{"pooled_across_administrations":True},"unasked":{"unasked_ballot_completed":True},
           "grain":{"unit_grain":"POOLED"},"badcount":{"rare_category_counts":{"only":0}},
           "inf":{"rare_category_counts":{"only":float("inf")}},"preimage":{"raw_latin1_bytes":"à"}}
    reject(lambda:admin(**({"questionnaire_page_locators":locs[bad]} if bad in locs else flags[bad])),bad)

def test_vv04_worker_rss_units_match_native_getrusage(monkeypatch):
    from types import SimpleNamespace
    value=32*1024**2 if sys.platform=="darwin" else 32*1024
    monkeypatch.setattr(A.resource,"getrusage",lambda who:SimpleNamespace(ru_maxrss=value))
    eq(A._rss_bytes(),32*1024**2,"native high water RSS conversion")

# VV-04. The cap is a claim limit, not a reason to discard an observation.
def samples(group="s",peak=256):
    return tuple(B.SingleHostOperatingCostSample(
        tier_operation_count=n,distinct_query_keys=[f"{group}-{n}-{i}" for i in range(n)],
        batch_answers_digest=sha([group,n]),independent_cold_control_digest=sha([group,n]),
        cache_state="COLD_UNWARMED",physical_read_count=n,elapsed_ns=n*70,cpu_ns=10*n,synchronized_tree_rss_bytes=peak)
        for n in (1,10,100))

def costing(**changes):
    kw=dict(host_id="independent bench",respondent_count=100000,slot_count=1300,repeated_run_count=2,
            construction_ns=350,cold_reopen_ns=200,warm_reopen_ns=100,tier_samples=samples(),verification_ns=70,
            temp_disk_bytes=123,retained_disk_bytes=16250000,io_bytes_read=1400000,io_bytes_written=16250123,
            physical_reads_cold=112,physical_reads_warm=0,cpu_ns=5000,peak_process_tree_rss_bytes=512,
            child_processes_included_in_rss=True,cold_cache_prewarmed=False)
    kw.update(changes)
    return O.measure_single_host_operating_cost(**kw)

def test_vv04_parity_digest_binds_keys_and_each_independent_answer():
    a=samples()
    b=samples("second")
    with observe("verify_distinct_cold_vs_independent_control_parity","measure_single_host_operating_cost"):
        direct=B.verify_distinct_cold_vs_independent_control_parity(tier_samples=a)
        x=costing(tier_samples=a)
        y=costing(tier_samples=b)
    eq(x.parity_digest,direct["parity_digest"],"parity owner")
    check(x.content_hash!=y.content_hash,"distinct observations collapsed into timing-only receipt")
    changed=list(a)
    changed[1]=replace(changed[1],distinct_query_keys=b[1].distinct_query_keys)
    check(costing(tier_samples=changed).parity_digest!=x.parity_digest,"operation keys invisible to parity")
    changed[1]=replace(a[1],batch_answers_digest=b[1].batch_answers_digest,
                       independent_cold_control_digest=b[1].independent_cold_control_digest)
    check(costing(tier_samples=changed).parity_digest!=x.parity_digest,"answers invisible to parity")

def test_vv04_exact_six_gib_threshold_including_child_peak():
    cap=6*1024**3
    exact=costing(peak_process_tree_rss_bytes=cap)
    eq(exact.profiling_triggered,False,"cap is inclusive")
    for record in (costing(peak_process_tree_rss_bytes=cap+1),costing(tier_samples=samples(peak=cap+1))):
        eq(record.scale_claim_status,"SCALE_CLAIM_HELD_CAP_EXCEEDED_PROFILING_REQUIRED","excess RSS")
        eq(record.profiling_triggered,True,"profile high RSS")
        integrity(record)
        reject(lambda:replace(record,profiling_triggered=1),"profiling bool")
    for s in samples():
        integrity(s)
        reject(lambda:replace(s,distinct_query_keys=b"Q"),"bare bytes")
        reject(lambda:replace(s,cpu_ns=False),"bool CPU")
        reject(lambda:replace(s,independent_cold_control_digest=sha("other")),"unmatched control")

@pytest.mark.parametrize("case",["tiny","slots","repeat","prewarmed","omit-child","tier","bool","inf","identical",
                                "tier-reads","total-reads","warm","same-again","numeric-alias"])
def test_vv04_no_unwitnessed_operating_cost(case):
    opts={"tiny":{"respondent_count":99999},"slots":{"slot_count":1301},"repeat":{"repeated_run_count":1},
          "prewarmed":{"cold_cache_prewarmed":True},"omit-child":{"child_processes_included_in_rss":False},
          "tier":{"tier_samples":samples()[1:]},"bool":{"respondent_count":True},"inf":{"warm_reopen_ns":float("inf")},
          "total-reads":{"physical_reads_cold":1},"numeric-alias":{"repeated_run_count":2.0}}
    def attempt():
        if case in opts:
            return costing(**opts[case])
        runs=list(samples())
        if case=="identical":
            runs[-1]=replace(runs[-1],distinct_query_keys=("same",)*100)
        if case=="tier-reads":
            runs[-1]=replace(runs[-1],physical_read_count=1)
        if case=="warm":
            runs[0]=replace(runs[0],cache_state="WARM_REOPEN")
        if case=="same-again":
            runs[0]=replace(runs[0],distinct_query_keys=runs[-1].distinct_query_keys[:1])
        return costing(tier_samples=runs)
    reject(attempt,case)

def test_vv01_cost_receipt_rechecks_resealed_tier(tmp_path):
    result=costing()
    reject(lambda:reseal(result,tier_100_ns=1),"tier timing disagrees with measured parity")

def test_vv04_live_child_accounted_before_wait():
    # This participant is alive for both RSS samples. An exited-child high
    # water statistic cannot observe its allocation.
    before=O._o12_sync_tree_rss_bytes()
    cmd=[sys.executable,"-B","-c","import sys; buf=b'x'*(48*1024**2); print(len(buf),flush=True); sys.stdin.readline()"]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as child:
        try:
            eq(int(child.stdout.readline()),48*1024**2,"child allocation")
            during=O._o12_sync_tree_rss_bytes()
        finally:
            child.communicate("\n",timeout=20)
    check(during-before>=32*1024**2,f"live child omitted from RSS ({before}, {during})")

def test_vv04_native_probe_repeats_matched_reads_and_accounts_for_io(tmp_path):
    with observe("run_native_100k_600slot_streaming_cost_probe","verify_distinct_cold_vs_independent_control_parity",
                 "measure_single_host_operating_cost") as observed:
        result=O.run_native_100k_600slot_streaming_cost_probe(tmp_path,host_id="bounded local process")
    eq((result.respondent_count,result.slot_count),(100000,600),"native dimensions")
    eq(result.retained_disk_bytes,7500000,"bitplane bytes")
    eq(result.repeated_run_count,2,"repetition count")
    check(result.physical_reads_cold >= 2*(1+111+111),"repeated measured and control reads omitted")
    check(result.io_bytes_read >= (result.physical_reads_cold+result.physical_reads_warm)*12500,
          "unaccounted reads")
    check(result.io_bytes_written >= result.retained_disk_bytes+result.temp_disk_bytes,"temporary writes omitted")
    eq(result.cold_cache_prewarmed,False,"cold cache")
    check(result.warm_reopen_ns>0 and result.cold_reopen_ns>0,"separate cold and warm")
    check(sum(n for k,n in observed.items() if k.endswith("SingleHostOperatingCostSample.__post_init__"))>=6,
          "claimed repetitions not independently measured")
    integrity(result)
    if os.environ.get("REVIEW_PROFILE"):
        Path(os.environ["REVIEW_PROFILE"]).with_suffix(".benchmark.json").write_bytes(encode(result))

@pytest.mark.parametrize("name",["t17_100k_bitplane.bin","t17_temp_build.idx"])
def test_vv04_native_probe_no_output_symlink_write(tmp_path,name):
    other=tmp_path/"other"
    other.write_bytes(b"retain")
    (tmp_path/name).symlink_to(other)
    before=disk(tmp_path)
    reject(lambda:O.run_native_100k_600slot_streaming_cost_probe(tmp_path),"linked benchmark output")
    eq(disk(tmp_path),before,"linked path touched")

# VV-05. A branch receipt is one selected dependency. Reusing its digest
# for another partition or stage must fail even after a cold CLI restart.
PROFILE=O.WHOLE_MACHINE_CANONICAL_PROFILE_10
GATE=PROFILE[-1]

def part(i, with_evidence=False):
    src=f"SRC{i:02d}"
    p=dict(partition_id=f"P{i}",source_id=src,partition_key=f"section-{i}",generation_epoch=7,
           grant_sha256=sha(["grant",i]),dependency_digests=[sha(["input",i])],
           max_rss_bytes=2*1024**3,max_disk_bytes=4*1024**2)
    if with_evidence:
        bodies={}
        for branch in PROFILE[:-1]:
            row={key:p[key] for key in ("partition_id","source_id","partition_key","generation_epoch","grant_sha256")}
            row.update(branch=branch,result_sha256=sha(["test-only decision",branch,i]))
            bodies[branch]=row
            p["dependency_digests"].append(sha(row))
        p["branch_receipts"]=bodies
    return p

def estate(n=2, qualified=False, **kw):
    args=dict(run_id="check",generation_epoch=7,selected_sources=[f"SRC{i:02d}" for i in range(1,n+1)],
              requested_branches=PROFILE,partition_specs=[UserDict(part(i,qualified)) for i in range(1,n+1)],
              max_queue_size=6,cross_closed_sorok_gate=False)
    args.update(kw)
    return O.EstateOrchestrationManifest(**args)

def execute(m,root,**kw):
    return O.run_estate_to_sorok_gate(m,checkpoint_dir=root,**kw)

def op_cli(path,root,*opts):
    args=[sys.executable,"-B"]+(["-O"] if not __debug__ else [])
    return subprocess.run([*args,str(ROOT/"PYAT_PRODUCTION_OPERATOR.py"),"run-estate-to-sorok-gate","--manifest-json",
                          str(path),"--checkpoint-dir",str(root),*opts],text=True,capture_output=True,cwd=ROOT,timeout=90)

def test_vv05_cli_checkpoint_resume_and_incremental_equivalence(tmp_path):
    m=estate(qualified=True)
    config=tmp_path/"manifest.json"
    config.write_bytes(encode(m))
    stage=tmp_path/"restarted"
    with observe("build_bounded_forge_partition_queue","run_estate_to_sorok_gate"):
        dry=execute(m,tmp_path/"dry",dry_run=True)
        check(dry.dry_run and not dry.completed_partition_ids,"dry run performed work")
        eq(dry.branch_terminal_dispositions[PROFILE[0]]["status"],"PENDING","dry disposition")
        first=execute(m,stage,interrupt_after_partitions=1)
        clean=execute(m,tmp_path/"clean")
    eq(first.completed_partition_ids,("P1",),"interruption")
    eq(first.pending_partition_ids,("P2",),"pending")
    reject(lambda:execute(m,stage),"retry without resume")
    cli=op_cli(config,stage,"--resume")
    eq(cli.returncode,0,"CLI resume "+cli.stderr[-250:])
    cold=json.loads(cli.stdout)
    eq(cold["partition_receipts_merkle"],clean.partition_receipts_merkle,"clean vs resumed partitions")
    eq(cold["branch_terminal_dispositions"],raw(clean.branch_terminal_dispositions),"terminal dispositions")
    eq(cold["reexecuted_completed_partitions"],0,"duplicate work")
    eq(cold["architecture_admission"],"CLOSED","architecture drift")
    eq(cold["branch_terminal_dispositions"][GATE]["status"],"HELD","terminal gate")
    for key in PROFILE[:-1]:
        eq(cold["branch_terminal_dispositions"][key]["status"],"COMPLETED","witnessed stage "+key)
    enlarged=estate(3,True)
    resumed=execute(enlarged,stage,resume=True)
    all3=execute(enlarged,tmp_path/"all3")
    eq(resumed.partition_receipts_merkle,all3.partition_receipts_merkle,"incremental addition")
    eq(resumed.completed_partition_ids,("P1","P2","P3"),"incremental queue")
    for obj in (dry,first,clean,resumed):
        integrity(obj)
    reject(lambda:replace(clean,reexecuted_completed_partitions=False),"bool reexecution count")
    reject(lambda:replace(clean,completed_partition_ids="P1"),"bare partition ids")

def test_vv05_no_blanket_completion_without_stage_receipts(tmp_path):
    result=execute(estate(),tmp_path,branch_policy_overrides={PROFILE[1]:{"status":"DENIED","reason":"review withheld"}})
    eq(result.branch_terminal_dispositions[PROFILE[1]]["status"],"DENIED","denial")
    for key in PROFILE:
        row=result.branch_terminal_dispositions[key]
        check(row["status"] in ("HELD","DENIED") and row["reason"].strip(),"claimed verified branch without a stage receipt "+key)

def test_vv05_partition_receipt_uses_resource_and_grant_inputs(tmp_path):
    m=estate()
    out=execute(m,tmp_path/"origin")
    for k,v in (("max_rss_bytes",32000000),("max_disk_bytes",2400000),("grant_sha256",sha("another"))):
        other=estate(partition_specs=[dict(part(1),**{k:v}),part(2)])
        check(execute(other,tmp_path/k).partition_receipts_merkle!=out.partition_receipts_merkle,"unbound "+k)

@pytest.mark.parametrize("bad",["grant","dependency","budget","key","source","branch","epoch","policy","pending","shrink",
                                "foreign-branch","lost-entry","entry-hash","extra","duplicate","run","gate","boolean"])
def test_vv05_resume_revalidates_all_saved_and_pending_bindings(tmp_path,bad):
    root=tmp_path/"run"
    m=estate()
    execute(m,root,interrupt_after_partitions=1)
    checkpoint=root/"check.checkpoint.json"
    doc=json.loads(checkpoint.read_bytes())
    row=doc["completed_receipts"]["P1"]
    opts={}
    if bad in ("grant","dependency","budget","key","source","pending"):
        pk=part(1)
        other=part(2)
        if bad=="grant":
            pk["grant_sha256"]=sha("new")
        if bad=="dependency":
            pk["dependency_digests"]=[sha("new")]
        if bad=="budget":
            pk["max_rss_bytes"]=128
        if bad=="key":
            pk["partition_key"]="different"
        if bad=="source":
            pk["source_id"]="SRC02"
        if bad=="pending":
            other["grant_sha256"]=sha("swapped")
        m=estate(partition_specs=[pk,other])
    elif bad=="branch":
        m=estate(requested_branches=PROFILE[1:])
    elif bad=="epoch":
        m=estate(generation_epoch=8,partition_specs=[dict(part(i),generation_epoch=8) for i in (1,2)])
    elif bad=="policy":
        opts["branch_policy_overrides"]={PROFILE[0]:dict(status="DENIED",reason="withheld")}
    elif bad=="shrink":
        m=estate(1)
    else:
        if bad=="foreign-branch":
            row["branches"]["BYPASS"]=dict(status="COMPLETED",reason="forged")
        if bad=="lost-entry":
            del doc["completed_receipts"]["P1"]
        if bad=="entry-hash":
            row["partition_receipt_sha256"]=sha("replacement")
        if bad=="extra":
            doc["completed_receipts"]["not-requested"]=dict(row)
        if bad=="run":
            doc["run_id"]="foreign"
        if bad=="gate":
            row["branches"][GATE]["status"]="COMPLETED"
        if bad=="boolean":
            row["generation_epoch"]=True
        data=encode(doc)
        if bad=="duplicate":
            data=b'{"generation_epoch":0,'+data[1:]
        checkpoint.write_bytes(data)
    pre=disk(root)
    reject(lambda:execute(m,root,resume=True,**opts),"unverified resume "+bad)
    eq(disk(root),pre,"rejected resume rewrote checkpoint")

@pytest.mark.parametrize("bad",["selected","mixed","unselected","path","omit","cross","order","author","capacity","alias",
                                "nested","duplicate-input","bare","receipt","borrowed","nan","repeated-source"])
def test_vv05_queue_refuses_unauthorized_work(tmp_path,bad):
    a,b=part(1,True),part(2,True)
    args=dict(partition_specs=[a,b])
    opts={}
    if bad=="selected":
        args["selected_sources"]="SRC01"
    if bad=="mixed":
        a["generation_epoch"]=6
    if bad=="unselected":
        b["source_id"]="SRC23"
    if bad=="path":
        args["run_id"]="../escape"
    if bad=="omit":
        args["requested_branches"]=PROFILE[:-1]
    if bad=="cross":
        args["cross_closed_sorok_gate"]=True
    if bad=="order":
        args["requested_branches"]=(GATE,PROFILE[0])
    if bad=="author":
        opts["all_wave_semantic_authoring"]=True
    if bad=="capacity":
        args["max_queue_size"]=1
    if bad=="alias":
        b.update(source_id=a["source_id"],partition_key=a["partition_key"])
        a.pop("branch_receipts")
        b.pop("branch_receipts")
    if bad=="nested":
        a["foreign"]={"flag":[]}
    if bad=="duplicate-input":
        a["dependency_digests"]*=2
    if bad=="bare":
        b["dependency_digests"]=sha("bare")
    if bad=="receipt":
        b["branch_receipts"][PROFILE[0]]["result_sha256"]=sha("unbound")
    if bad=="borrowed":
        b["branch_receipts"][PROFILE[0]]=a["branch_receipts"][PROFILE[0]]
        b["dependency_digests"][1]=a["dependency_digests"][1]
    if bad=="nan":
        b["max_disk_bytes"]=float("nan")
    if bad=="repeated-source":
        args["selected_sources"]=["SRC01","SRC01","SRC02"]
    reject(lambda:execute(estate(**args),tmp_path/"run",**opts),bad)

@pytest.mark.parametrize("bad",["duplicate-field","string","checkpoint-output","symlink","extra","bypass"])
def test_vv05_cli_rejects_ambiguous_instructions_before_work(tmp_path,bad):
    path=tmp_path/"manifest.json"
    root=tmp_path/"state"
    opts=[]
    obj=raw(estate())
    if bad=="string":
        obj["all_wave_semantic_authoring"]=0
    if bad=="extra":
        obj["architecture_admission"]="OPEN"
    if bad=="bypass":
        obj["requested_branches"]=list(PROFILE[:-1])
    if bad=="checkpoint-output":
        opts=["--output-json",str(root/"check.checkpoint.json")]
    if bad=="symlink":
        p=tmp_path/"real"
        p.write_bytes(encode(obj))
        path.symlink_to(p)
    else:
        data=encode(obj)
        path.write_bytes(b'{"run_id":"ignored",'+data[1:] if bad=="duplicate-field" else data)
    pre=disk(tmp_path)
    result=op_cli(path,root,*opts)
    check(result.returncode!=0,"CLI accepted "+bad)
    eq(disk(tmp_path),pre,"invalid manifest left partial state")

def test_vv01_forge_and_manifest_do_not_alias_the_caller():
    entry=part(1,True)
    m=estate(1,partition_specs=[MappingProxyType(entry)])
    q=F.build_bounded_forge_partition_queue(selected_sources=m.selected_sources,partition_specs=m.partition_specs,
                                            expected_generation_epoch=m.generation_epoch)
    integrity(q[0])
    reject(lambda:replace(q[0],generation_epoch=True),"boolean epoch",(RuntimeError,ValueError))
    original=encode(m)
    entry["dependency_digests"].append(sha(4))
    entry["branch_receipts"].clear()
    eq(encode(m),original,"manifest mutated via caller")
    integrity(m)

def test_vv01_partition_stage_receipt_must_validate_direct_construction():
    reject(lambda:O.PartitionStageCheckpointReceipt(partition_id="A",source_id="SRC01",generation_epoch=True,
           branch_statuses={GATE:{"status":"COMPLETED","reason":""}},partition_receipt_sha256=sha("forged")),
           "unchecked checkpoint construction")

def test_vv01_terminal_receipt_cannot_drop_gate_on_reseal(tmp_path):
    r=execute(estate(),tmp_path)
    flags=raw(r.branch_terminal_dispositions)
    del flags[GATE]
    reject(lambda:reseal(r,branch_terminal_dispositions=flags),"rehashed missing terminal gate")

# VV-06. Only empty, synthetic archive headers. No source observations.
def headers(directory):
    for i, cols in ((20,"iso3,year,value"),(34,"UNIT_MULT,REF_AREA,TIME_PERIOD,INDICATOR"),
                    (36,"iso3,year,indicator_id,value")):
        path=directory/EXTERNAL_STRUCTURAL_ESTATE_36[i]["rel_path"]
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(gzip.compress((cols+"\n").encode(),mtime=0))
    return directory

@pytest.fixture(scope="module")
def twins(tmp_path_factory):
    root=tmp_path_factory.mktemp("joint")
    proof={}
    original=V.verify_end_to_end_reader_offer_value_isolation
    def capture(store,**kw):
        out=original(store,**kw)
        proof.update(store=store,args=kw,isolation=out)
        return out
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(V,"verify_end_to_end_reader_offer_value_isolation",capture)
        with observe("prove_end_to_end_causal_effects_and_isolation","execute_joint_sensitive_n9_n10w_twin_experiment",
                     "verify_end_to_end_reader_offer_value_isolation","reopen_and_audit_17_key_decision_envelope",
                     "invalidate_dependency_and_descendants") as calls:
            receipt=O.prove_end_to_end_causal_effects_and_isolation(work_dir=root/"run",external_archive_root=headers(root/"headers"))
    return root/"run",receipt,proof,calls

def test_vv06_replayed_reader_value_controls_all_four_offers(twins):
    root,r,proof,calls=twins
    integrity(r)
    eq(r.baseline_reader_value["status"],"FACILITATED","baseline prediction")
    eq(r.parity_twin_reader_value["status"],"COSTLY","twin prediction")
    check(r.equivalent_invariant and r.unrelated_invariant and r.cold_replay_verified and r.dependency_removal_refused
          and r.actor_modules_isolated,"incomplete twin isolation")
    refs=[]
    for name in ("baseline","parity_twin","equivalent","unrelated"):
        paths=list((root/"t61_world"/("arm_"+name)/"store"/"decisions").glob("*.json"))
        paths=[p for p in paths if len(p.stem)==64]
        eq(len(paths),1,"decision count")
        env=json.loads(paths[0].read_bytes())
        eq(set(env),set(W.ENVELOPE_17_REQUIRED_KEYS),"cold envelope")
        refs.append(env["decision_ref"])
        v=r.parity_twin_reader_value if name=="parity_twin" else r.baseline_reader_value
        eq(env["reader_outcome"]["option_statuses"][v["option_id"]],v["status"],
           "Offer value was not observed in the corresponding cold reader output")
    eq(refs[0],refs[2],"equivalent decision drift")
    eq(refs[0],refs[3],"unrelated decision drift")
    check(refs[0]!=refs[1],"unchanged decision under joint change")
    no_actor()

def test_vv06_actual_joint_ff_and_inquiry_reached(twins):
    root,r,proof,calls=twins
    for func in ("issue_v551j_joint_packet","join_v552j_independent_legs","read_v552j_at_v553_first_consumer",
                 "receive_v551j_at_ff01","inquiry_record"):
        check(sum(v for k,v in calls.items() if k.endswith("."+func))>=2,"missing actual producer or reader "+func)

def test_vv06_reader_rejects_future_expired_hash_only_and_matched_outcomes(twins):
    _,r,p,_=twins
    iso=V.verify_end_to_end_reader_offer_value_isolation
    orig=p["args"]
    def verify(**kw):
        return iso(p["store"],**{**orig,**kw})
    base=raw(orig["baseline_offer"])
    reject(lambda:verify(parity_twin_offer=base),"unchanged value")
    variation=raw(base)
    variation["evidence"]=list(reversed(variation["evidence"]))
    variation["payload"]["change_refs"]=[sha("different reason")]
    variation["projection_ref"]=V.compute_record_ref("Alternative",variation["payload"])
    reject(lambda:verify(parity_twin_offer=variation),"hash-only change")
    reject(lambda:verify(query_known_at_clock=2005),"clock reversal")
    reject(lambda:verify(query_as_of_clock=2005),"future offer")
    end=base["scope"]["valid_to"]
    reject(lambda:verify(query_as_of_clock=end+1,query_known_at_clock=end+1),"expired offer")
    reject(lambda:verify(query_as_of_clock=True),"bool clock")
    reject(lambda:verify(used_matched_survey_outcomes_as_input=True),"matched input")

def test_vv06_reader_rejects_change_of_subject_as_parity(twins):
    _,r,p,_=twins
    kw=dict(p["args"])
    replacement=raw(kw["parity_twin_offer"])
    replacement["payload"]["option_id"]="OPT_HOUSEHOLD_RESERVE_ABSORPTION"
    replacement["projection_ref"]=V.compute_record_ref("Alternative",replacement["payload"])
    kw["parity_twin_offer"]=replacement
    reject(lambda:V.verify_end_to_end_reader_offer_value_isolation(p["store"],**kw),"unrelated option as causal twin")

def test_vv01_causal_receipt_rejects_resealed_metadata_only_or_nested_difference(twins):
    _,r,p,_=twins
    baseline=dict(r.baseline_reader_value)
    twin=dict(baseline,option_id="other")
    reject(lambda:reseal(r,parity_twin_reader_value=twin),"changed option without changed status")
    reject(lambda:reseal(r,baseline_reader_value={**baseline,"hidden":[]}),"unbound nested reader data")
    reject(lambda:replace(r,actor_modules_isolated=1),"actor bool")
    reject(lambda:replace(r,canonical_branches_exercised="stages"),"bare canonical profile")

@pytest.mark.parametrize("case",["survey","future","flag","expired","hash","name"])
def test_vv06_invalid_twin_requests_do_not_stage_work(tmp_path,case):
    kw={"survey":{"used_matched_survey_outcomes_as_input":True},"future":{"query_as_of_clock":2011,"query_known_at_clock":2010},
        "flag":{"used_matched_survey_outcomes_as_input":0},"expired":{"query_as_of_clock":2023,"query_known_at_clock":2023},
        "hash":{"hash_only_without_value_change":True},"name":{"experiment_id":"../outside"}}[case]
    ext=headers(tmp_path/"headers")
    before=disk(tmp_path)
    reject(lambda:O.prove_end_to_end_causal_effects_and_isolation(work_dir=tmp_path/"trial",external_archive_root=ext,**kw),case)
    eq(disk(tmp_path),before,"refused experiment staged a successful checkpoint")

# VV-07. The identifiers here exercise a contract and confer no external authority.
NODES=tuple("EXTERNAL_HELD_NODE_%02d" % i for i in range(1,18))
WAVES=tuple("SRC%02d" % i for i in range(1,36))
CELL="SRC04::F1__S1_CUSTODY"
OTHER="SRC04::"+O.N11_54_CELL_SLOTS[1]

def scope_ledger(**kw):
    if PLAN is None:
        counts={"PP26":27,"A":16,"GAP":51,"Component":62,"Seam":82,"Parity":150}
        rows=[dict(group=g,key=f"{g}-{i}",primary="T62",gate="Independent")
              for g in counts for i in range(1,counts[g]+1)]
    else:
        rows=json.loads((PLAN/"plan.json").read_text())["coverage"]
    return O.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows,**kw)

@pytest.fixture(scope="module")
def matrix_inputs(twins):
    return dict(scope_ledger=scope_ledger(),t17_receipt=costing(),t61_receipt=twins[1],external_17_node_ids=NODES)

def matrix(inputs,overrides=None,**kw):
    return O.assemble_f1_f8_evidence_matrix(**{**inputs,**kw},cell_evidence_overrides=overrides)

ROLES=("computation_digest","independent_control_digest","first_reader_effect_digest","adverse_test_digest")

def cell_input(key,perf,**kw):
    sid,slot=key.split("::")
    return {**{role:sha(["synthetic control",key,role]) for role in ROLES},
            "evidence_source_id":sid,"evidence_slot_id":slot,"disposition":"MEASURED",
            "grant_digest":sha(["test grant",sid]),"as_of_clock":2020,"known_at_clock":2021,
            "performance_receipt_ref":perf.content_hash,"review_ref":sha(["test review",sid]),**kw}

@pytest.fixture(scope="module")
def scoped(matrix_inputs):
    return matrix(matrix_inputs)

@pytest.fixture(scope="module")
def full_inputs(matrix_inputs):
    return dict(matrix_inputs,scope_ledger=scope_ledger(certified_clean_waves=WAVES,deferred_waves=()))

@pytest.fixture(scope="module")
def all_proofs(full_inputs):
    return {c.cell_key:cell_input(c.cell_key,full_inputs["t17_receipt"]) for c in full_inputs["scope_ledger"].original35_cells}

def test_vv07_ledger_counts_and_locks(scoped):
    r=scoped
    integrity(r)
    eq((r.original35_measured_count,r.original35_refused_count,r.original35_deferred_count,
        r.original35_unresolved_count,r.original35_not_applicable_count),(810,0,756,324,0),"scope counts")
    eq(r.first_unresolved_or_deferred_cell_key,CELL,"first gap")
    eq(r.matrix_submission_state,"HOLD_REPORT_SCOPED_INCOMPLETE_MATRIX","hold report")
    eq((r.external_17_nodes_count,r.abi_lock_sha256,r.frozen_weld_sha256,r.architecture_admission),
       (17,ABI,WELD,"CLOSED"),"locks")
    eq(dict(r.family_measured_counts),{f:90 for f in O.N11_NINE_FAMILIES},"family partition")
    eq(sum(r.src36_disposition_counts.values()),54,"supplement")
    eq(r.measured_waves,CLEAN,"inherited certified waves")
    for k,v in (("abi_lock_sha256","1"*64),("frozen_weld_sha256","2"*64),("external_17_nodes_count",16),
                ("original35_refused_count",False),("architecture_admission","OPEN"),("measured_waves","SRC01")):
        reject(lambda:replace(r,**{k:v}),"matrix "+k)

def test_vv07_complete_cell_preimages_without_fabricated_evidence(scoped):
    check(hasattr(scoped,"cells"),"matrix omits the 1,944 auditable cell preimages")
    eq(tuple(c.cell_key for c in scoped.cells),tuple(s+"::"+slot for s in WAVES+("SRC36",)
        for slot in O.N11_54_CELL_SLOTS),"exact sorted key roster")
    inherited=[c for c in scoped.cells if c.disposition=="INHERITED_CERTIFIED"]
    eq(len(inherited),810,"prior scope must be distinct from new measurements")
    check(all(c.computation_digest is None and c.as_of_clock is None and c.known_at_clock is None and
              c.inherited_scope_ref for c in inherited),"scope is insufficient to invent measurement or clocks")
    reject(lambda:replace(scoped,cells=scoped.cells[1:]),"cell omission")
    reject(lambda:replace(scoped,cells=(scoped.cells[1],)+scoped.cells[1:]),"sibling duplicate")

def test_vv07_scope_labels_alone_cannot_fill_1080_missing_cells(full_inputs):
    m=matrix(full_inputs)
    eq(m.original35_measured_count,810,"claim of extra waves without evidence")
    eq(m.matrix_submission_state,"HOLD_REPORT_SCOPED_INCOMPLETE_MATRIX","false full matrix")

def test_vv07_all_granted_synthetic_cells_and_lateral_changes(full_inputs,all_proofs):
    r=matrix(full_inputs,UserDict(all_proofs))
    eq((r.original35_measured_count,r.measured_waves,r.first_unresolved_or_deferred_cell_key,
        r.matrix_submission_state),(1890,WAVES,None,"COMPLETE_READY_FOR_FULL_N11"),"fully witnessed control")
    eq(dict(r.family_measured_counts),{f:210 for f in O.N11_NINE_FAMILIES},"full family totals")
    changed={**all_proofs,CELL:dict(all_proofs[CELL],adverse_test_digest=sha("different adverse"))}
    check(matrix(full_inputs,changed).cells_merkle!=r.cells_merkle,"adverse receipt not committed")

@pytest.mark.parametrize("field",["grant_digest","review_ref","independent_control_digest","as_of_clock","known_at_clock",
                                  "first_reader_effect_digest","adverse_test_digest","computation_digest","performance_receipt_ref",
                                  "evidence_source_id","evidence_slot_id"])
def test_vv07_required_evidence_and_identity(matrix_inputs,field):
    ov=cell_input(CELL,matrix_inputs["t17_receipt"])
    del ov[field]
    reject(lambda:matrix(matrix_inputs,{CELL:ov}),"missing measured "+field)

@pytest.mark.parametrize("invalid",[
    {"evidence_source_id":"SRC01"},{"evidence_slot_id":OTHER.split("::")[1]},{"known_at_clock":False},
    {"as_of_clock":-1},{"known_at_clock":2019},{"as_of_clock":float("nan")},
    {"performance_receipt_ref":"3"*64},{"sibling_override":True}])
def test_vv07_mixed_measurement_rejected(matrix_inputs,invalid):
    ov=cell_input(CELL,matrix_inputs["t17_receipt"],**invalid)
    reject(lambda:matrix(matrix_inputs,{CELL:ov}),"unbound cell "+str(invalid))

def test_vv07_alias_control_and_deferred_promotion(matrix_inputs):
    ov=cell_input(CELL,matrix_inputs["t17_receipt"])
    reject(lambda:matrix(matrix_inputs,{CELL:dict(ov,independent_control_digest=ov["computation_digest"])}),
           "control equals computation")
    deferred=next(c.cell_key for c in matrix_inputs["scope_ledger"].original35_cells if c.decision=="BLOCKED")
    reject(lambda:matrix(matrix_inputs,{deferred:cell_input(deferred,matrix_inputs["t17_receipt"])}),"deferred wave overwrite")

@pytest.mark.parametrize("role",ROLES)
def test_vv07_reused_sibling_proof(matrix_inputs,role):
    a,b=[cell_input(k,matrix_inputs["t17_receipt"]) for k in (CELL,OTHER)]
    b[role]=a[role]
    reject(lambda:matrix(matrix_inputs,{CELL:a,OTHER:b}),"sibling proof "+role)

def test_vv07_nodes_and_rehash(matrix_inputs,scoped):
    for ids in (NODES[:-1],NODES[:-1]+NODES[:1],"abcdefghijklmnopq",b"abcdefghijklmnopq"):
        reject(lambda:matrix(matrix_inputs,external_17_node_ids=ids),"external roster")
    reject(lambda:matrix(matrix_inputs,blanket_green_flag=True),"blanket approval")
    reject(lambda:matrix(matrix_inputs,{"SRC00::F1__S1_CUSTODY":{}}),"unknown key")
    changed=matrix(matrix_inputs,external_17_node_ids=NODES[:-1]+("replacement",))
    check(changed.content_hash!=scoped.content_hash,"external node substitution invisible")

@pytest.mark.parametrize("field,bad",[
    ("measured_waves",CLEAN[:1]*15),("first_unresolved_or_deferred_cell_key","SRC00::missing"),
    ("matrix_submission_state","COMPLETE_READY_FOR_FULL_N11"),("cells_merkle","4"*64),
    ("src36_disposition_counts",{"unknown":54}),("family_measured_counts",{"unknown":810})])
def test_vv07_resealed_aggregates(scoped,field,bad):
    reject(lambda:reseal(scoped,**{field:bad}),"invented aggregate "+field)

@pytest.mark.parametrize("bad",[{"as_of_clock":False},{"known_at_clock":float("nan")},{"known_at_clock":2018},
                                {"source_id":"SRC00","cell_key":"SRC00::F1__S1_CUSTODY"}])
def test_vv07_nonmeasured_direct_construction(bad):
    absent={k:None for k in ROLES+("grant_digest","performance_receipt_ref","review_ref","as_of_clock","known_at_clock")}
    obj=O.F1F8EvidenceMatrixCell(CELL,"SRC04",CELL.split("::")[1],"REFUSED",**absent)
    integrity(obj)
    reject(lambda:replace(obj,**bad),"non-measured cell with invalid field")

def test_vv07_overcap_receipt_cannot_support_measurement(matrix_inputs):
    receipt=costing(peak_process_tree_rss_bytes=6*1024**3+1)
    reject(lambda:matrix(matrix_inputs,{CELL:cell_input(CELL,receipt)},t17_receipt=receipt),"held T17 witness")

# VV-08. N11 and N12 are distinct judgments. These are synthetic receipt preimages.
def judge(mat,**kw):
    inputs=dict(candidate_merkle_sha256=ORIGINAL,author_principal_id="Case_Author",
            adjudicator_principal_id="Other_Reviewer",f1_f8_matrix_receipt=mat,requested_acceptance_mode="SCOPED",
            source_authority_digest=sha("source"),science_authority_digest=sha("science"),
            external_17_evidence_digest=sha({"ext17":NODES}),independent_replay_digest=sha("replayed"),
            n11_expiry_clock=2030)
    return J.adjudicate_independent_n11_decision(**{**inputs,**kw})

def wake(n11,**kw):
    inputs=dict(n11_receipt=n11,n12_owner_principal_id="Separate_Owner",current_clock=2030,
        requested_action="WAKE",requested_waves_scope=("SRC01","SRC03"),permitted_products=("F1","F8"),
        approved_next_consumer="CONSUMER_EVAL_E3",owner_authorization_digest=sha("scope owner"))
    return J.decide_separate_n12_wake_or_defer(**{**inputs,**kw})

def test_vv08_n11_exact_tree_and_scope(scoped):
    before=tree(ROOT)
    ready=judge(scoped,candidate_merkle_sha256=merkle(before))
    missing=judge(scoped,requested_acceptance_mode="FULL_UNSCOPED")
    eq((ready.decision,ready.accepted_waves_scope,ready.accepted_cell_count,ready.judged_tree_mutated),
        ("N11_SCOPED_ACCEPTANCE",CLEAN,810,False),"scoped acceptance")
    eq(ready.candidate_merkle_sha256,merkle(before),"judged identity")
    eq((missing.decision,missing.first_missing_witness,missing.accepted_waves_scope,missing.accepted_cell_count),
        ("N11_NOT_READY",CELL,(),0),"no full acceptance")
    integrity(ready)
    integrity(missing)
    eq(tree(ROOT),before,"N11 mutated the judged tree")

@pytest.mark.parametrize("field,value",[
    ("source_authority_digest",None),("science_authority_digest",None),("original_source_hold_active",True),
    ("preserved_negatives_verified",False),("external_17_evidence_digest",sha("other nodes")),
    ("external_17_evidence_digest",None),("independent_replay_digest",None)])
def test_vv08_missing_n11_inputs(scoped,field,value):
    r=judge(scoped,**{field:value})
    eq((r.decision,r.accepted_cell_count,r.accepted_waves_scope),("N11_NOT_READY",0,()),field)
    check(type(r.first_missing_witness) is str and r.first_missing_witness.strip(),"missing first witness "+field)
    eq(wake(r).decision,"N12_DEFER","N11 blocked")

@pytest.mark.parametrize("field,val",[
    ("adjudicator_principal_id","case-author"),("adjudicator_principal_id","CASE   AUTHOR"),
    ("unjustified_exceptions_count",1),("unjustified_exceptions_count",False),
    ("n11_expiry_clock",True),("n11_expiry_clock",float("nan")),("original_source_hold_active",1),
    ("preserved_negatives_verified",1),("science_authority_digest","malformed")])
def test_vv08_invalid_n11_inputs(scoped,field,val):
    reject(lambda:judge(scoped,**{field:val}),"N11 "+field)

def test_vv08_standin_cannot_issue_full_acceptance(scoped):
    fake=SimpleNamespace(content_hash=scoped.content_hash,original35_measured_count=1890,
        original35_unresolved_count=0,original35_deferred_count=0,original35_refused_count=0,
        measured_waves=WAVES,first_unresolved_or_deferred_cell_key=None)
    reject(lambda:judge(fake,requested_acceptance_mode="FULL_UNSCOPED"),"matrix-shaped stand-in")

def test_vv08_no_unwitnessed_full_acceptance_and_full_control(full_inputs,all_proofs):
    positive=judge(matrix(full_inputs,all_proofs),requested_acceptance_mode="FULL_UNSCOPED")
    eq((positive.decision,positive.accepted_waves_scope,positive.accepted_cell_count,positive.first_missing_witness),
       ("N11_FULL_ACCEPTANCE",WAVES,1890,None),"full synthetic control")
    partial=dict(all_proofs)
    del partial[CELL]
    n=judge(matrix(full_inputs,partial),requested_acceptance_mode="FULL_UNSCOPED")
    eq((n.decision,n.first_missing_witness),("N11_NOT_READY",CELL),"one missing mandatory witness")
    eq(wake(n).decision,"N12_DEFER","partial wake")

def test_vv08_partial_wave_not_accepted(matrix_inputs):
    r=judge(matrix(matrix_inputs,{CELL:cell_input(CELL,matrix_inputs["t17_receipt"])}))
    eq((r.accepted_waves_scope,r.accepted_cell_count),(CLEAN,810),"scoped count includes orphan cell")

@pytest.mark.parametrize("role",["source_authority_digest","science_authority_digest"])
def test_vv08_authorities_in_decision_digest(scoped,role):
    a=judge(scoped)
    b=judge(scoped,**{role:sha("another "+role)})
    check(a.content_hash!=b.content_hash,"decision dropped "+role)

@pytest.mark.parametrize("change",[{"accepted_cell_count":1},{"accepted_waves_scope":CLEAN[:1]*15},
    {"matrix_content_hash":"e"*64},{"accepted_waves_scope":WAVES[:15]},{"first_missing_witness":None}])
def test_vv08_decision_reconstruction(scoped,change):
    reject(lambda:reseal(judge(scoped),**change),"post-init N11 reclassification")

def test_vv08_expiry_and_explicit_defer(scoped):
    n=judge(scoped)
    accepted=wake(n)
    eq((accepted.decision,accepted.approved_waves_scope,accepted.permitted_products,accepted.approved_next_consumer,
        accepted.architecture_admission,accepted.other_gates_changed),
       ("N12_WAKE_SCOPED",("SRC01","SRC03"),("F1","F8"),"CONSUMER_EVAL_E3","CLOSED",False),"inclusive expiry")
    integrity(accepted)
    for deferred in (wake(n,current_clock=2031),wake(n,requested_action="DEFER"),
                     wake(judge(scoped,requested_acceptance_mode="FULL_UNSCOPED"))):
        eq((deferred.decision,deferred.approved_waves_scope,deferred.permitted_products,deferred.approved_next_consumer,
            deferred.architecture_admission,deferred.other_gates_changed),("N12_DEFER",(),(),None,"CLOSED",False),"no grants")
        check(bool(deferred.defer_reason_or_null),"unexplained deferral")
        integrity(deferred)

@pytest.mark.parametrize("field,value",[
    ("requested_waves_scope",("SRC01","SRC04")),("requested_waves_scope",("SRC01","SRC01")),
    ("requested_waves_scope","SRC01"),("requested_waves_scope",b"SRC01"),("permitted_products",("F1","F1")),
    ("permitted_products","F1"),("permitted_products",()),("approved_next_consumer",None),
    ("owner_authorization_digest",None),("n12_owner_principal_id","case author"),
    ("n12_owner_principal_id","case__author"),("current_clock",False),("attempt_open_architecture_admission",True),
    ("auto_activate_from_n11_or_tests_or_offer",True),("auto_activate_from_n11_or_tests_or_offer",0)])
def test_vv08_wake_requires_explicit_permission(scoped,field,value):
    reject(lambda:wake(judge(scoped),**{field:value}),"N12 "+field)

@pytest.mark.parametrize("change",[
    {"approved_waves_scope":("SRC04",)},{"approved_waves_scope":("SRC01","SRC01")},{"current_clock":2031},
    {"n11_decision_hash":"0"*64},{"n12_owner_principal_id":"Case_Author"},{"permitted_products":("F8","F8")},
    {"other_gates_changed":0},{"architecture_admission":"OPEN"}])
def test_vv08_resealed_wake(scoped,change):
    reject(lambda:reseal(wake(judge(scoped)),**change),"N12 gate or scope mutation")

# VV-09. All receiving exercises use fresh pytest directories.
HEADS=tuple(sha(["test head",i]) for i in range(4))

def initial_pair(root):
    j,m=root/"CURRENT_PROGRESS.json",root/"CURRENT_PROGRESS.md"
    data=encode(dict(schema="PYAT_CURRENT_PROGRESS@1.0.0",current_head_sha256=HEADS[0]))
    j.write_bytes(data)
    m.write_text("# CURRENT PROGRESS\n\n- HEAD_SHA256: "+HEADS[0]+"\n- JSON_PAIR_SHA256: "+sha(data)+"\n")
    return j,m

def receive(root,start=0,end=1,**changes):
    args=dict(progress_dir=root,expected_previous_head_sha256=HEADS[start],proposed_new_head_sha256=HEADS[end],
        author_principal_id="Case_Author",receiving_maintainer_id="Independent_Receiver",
        receiving_write_authority_digest=sha("write"),independent_review_receipt_digest=sha("review"),
        approved_scope_waves=CLEAN,scientific_status="REVIEWED_FOR_TEST",release_status="HELD")
    return O.record_competent_receiving_or_durable_hold(**{**args,**changes})

def unchanged_pair(root,**kw):
    before=disk(root)
    r=receive(root,**kw)
    eq(disk(root),before,"hold must preserve both original byte strings")
    eq((r.disposition,r.files_updated,r.actor_status,r.release_status,r.new_head_sha256),
       ("HQ_CURRENTNESS_HOLD",False,"CLOSED","HQ_CURRENTNESS_HOLD",r.previous_head_sha256),"durable hold")
    check(r.hold_reason_or_null,"specific hold reason required")
    integrity(r)
    return r

@pytest.mark.parametrize("change",[
    {"is_draft_or_author_run":True},{"independent_review_receipt_digest":None},{"receiving_maintainer_id":None},
    {"receiving_write_authority_digest":None},{"receiving_maintainer_id":"case-author"},
    {"receiving_maintainer_id":"CASE   AUTHOR"},{"expected_previous_head_sha256":HEADS[3]}])
def test_vv09_pair_holds(tmp_path,change):
    initial_pair(tmp_path)
    r=unchanged_pair(tmp_path,**change)
    eq(r.previous_head_sha256,HEADS[0],"actual incumbent head")

@pytest.mark.parametrize("mutation",["stale","wrong-then-correct","previous-only","suffix","actor","duplicate-json","truncated"])
def test_vv09_mismatched_pair(tmp_path,mutation):
    j,m=initial_pair(tmp_path)
    text=m.read_text()
    if mutation=="stale":
        text=text.replace(sha(j.read_bytes()),sha("stale"))
    elif mutation=="wrong-then-correct":
        text+="- HEAD_SHA256: "+HEADS[2]+"\n"
    elif mutation=="previous-only":
        text=text.replace("HEAD_SHA256","PREVIOUS_HEAD_SHA256")
    elif mutation=="suffix":
        text=text.replace(HEADS[0],HEADS[0]+"f")
    elif mutation=="actor":
        text+="- ACTOR_STATUS: OPEN\n"
    else:
        old=sha(j.read_bytes())
        j.write_bytes(j.read_bytes().replace(b"{",b'{"current_head_sha256":"bad",') if mutation=="duplicate-json" else b"{")
        text=text.replace(old,sha(j.read_bytes()))
    m.write_text(text)
    unchanged_pair(tmp_path)

@pytest.mark.parametrize("change",[
    {"approved_scope_waves":"SRC01"},{"approved_scope_waves":b"SRC01"},{"approved_scope_waves":("SRC01","SRC01")},
    {"approved_scope_waves":("SRC40",)},{"is_draft_or_author_run":0},{"scientific_status":"held\n- ACTOR_STATUS: OPEN"},
    {"release_status":"yes\n- HEAD_SHA256: "+HEADS[2]},{"receiving_write_authority_digest":float("nan")}])
def test_vv09_bad_progress_arguments(tmp_path,change):
    initial_pair(tmp_path)
    before=disk(tmp_path)
    reject(lambda:receive(tmp_path,**change),"bad progress request")
    eq(disk(tmp_path),before,"progress rejected after write")

@pytest.mark.parametrize("member",["CURRENT_PROGRESS.json","CURRENT_PROGRESS.md"])
def test_vv09_pair_symlinks(tmp_path,member):
    initial_pair(tmp_path)
    p=tmp_path/member
    p.rename(tmp_path/"real")
    p.symlink_to(tmp_path/"real")
    before=disk(tmp_path)
    reject(lambda:receive(tmp_path),"linked progress entry")
    eq(disk(tmp_path),before,"link mutation")
    p.unlink()
    p.symlink_to(tmp_path/"absent")
    reject(lambda:receive(tmp_path),"dangling progress entry")

def test_vv09_sequential_review(tmp_path):
    j,m=initial_pair(tmp_path)
    for k in (0,1):
        r=receive(tmp_path,k,k+1,independent_review_receipt_digest=sha(k))
        integrity(r)
        doc=json.loads(j.read_bytes())
        eq((r.disposition,r.files_updated,r.previous_head_sha256,r.new_head_sha256),
           ("COMPETENT_RECEIVING_CAS_COMMITTED",True,HEADS[k],HEADS[k+1]),"committed")
        eq((doc["current_head_sha256"],doc["previous_head_sha256"],doc["actor_status"],doc["independent_review_receipt_digest"]),
           (HEADS[k+1],HEADS[k],"CLOSED",sha(k)),"JSON judgment")
        eq((r.json_file_sha256,r.markdown_file_sha256),(sha(j.read_bytes()),sha(m.read_bytes())),"committed pair hashes")
        check("- JSON_PAIR_SHA256: "+sha(j.read_bytes()) in m.read_text().splitlines(),"Markdown pair link")
        eq(unchanged_pair(tmp_path,start=k,end=3).hold_reason_or_null,"LIVE_HEAD_CHANGED_CAS_CONFLICT","lost CAS")

def test_vv09_resealed_progress_hold(tmp_path):
    initial_pair(tmp_path)
    h=unchanged_pair(tmp_path,is_draft_or_author_run=True)
    reject(lambda:reseal(h,new_head_sha256=HEADS[3]),"head advancement on hold")
    reject(lambda:reseal(h,release_status="ISSUED"),"release on hold")

def test_vv09_pair_transaction_rollback(tmp_path,monkeypatch):
    _,md=initial_pair(tmp_path)
    before=disk(tmp_path)
    writer=O._o12_atomic_write
    attempts=[]
    def fault(path,data):
        if path==md and not attempts:
            attempts.append(path)
            raise OSError("second member fault")
        writer(path,data)
    monkeypatch.setattr(O,"_o12_atomic_write",fault)
    reject(lambda:receive(tmp_path),"second write interruption",(OSError,),"second member fault")
    eq(disk(tmp_path),before,"failed transaction left partial pair")
    eq(receive(tmp_path).files_updated,True,"subsequent retry after rollback")

def test_vv09_competing_receivers_one_winner(tmp_path,monkeypatch):
    j,m=initial_pair(tmp_path)
    writer=O._o12_atomic_write
    stage,go=threading.Event(),threading.Event()
    def pause(path,data):
        if path==j and not stage.is_set():
            stage.set()
            check(go.wait(8),"second receiver never started")
        writer(path,data)
    monkeypatch.setattr(O,"_o12_atomic_write",pause)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(receive,tmp_path,0,1)
        check(stage.wait(5),"first receiver never reached its commit")
        b=pool.submit(receive,tmp_path,0,2)
        try:
            b.result(timeout=0.4)
        except TimeoutError:
            pass
        finally:
            go.set()
        results=[a.result(),b.result()]
    eq(sum(r.files_updated for r in results),1,"two CAS winners from one incumbent")
    eq(sha(j.read_bytes()),next(r.json_file_sha256 for r in results if r.files_updated),"winner persisted")
    check("- JSON_PAIR_SHA256: "+sha(j.read_bytes()) in m.read_text().splitlines(),"concurrent tear")

def campaign(**kw):
    src=("SRC01","SRC03")
    grants=UserDict({s:sha(["grant",s]) for s in src})
    spec=dict(campaign_id="TEST_E3",campaign_owner_id="Case_Owner",independent_reviewer_id="Reviewer",
              eligible_sources=src,comparisons_digest=sha("comparisons"),grants_by_source=grants,
              exact_partitions_by_source=UserDict({"SRC01":["A"],"SRC03":["B","C"]}),
              mine_field_gates=["GATE_G0B","GATE_B0_BLIND","GATE_VETO_CUT"],
              wave_harmonizer_receipts={s:sha(["harm",s]) for s in src},
              c11_release_digests={s:sha(["C11",s]) for s in src},pyat_readers=["READER_N10W"],
              exclusions=["SRC04"],c12_hold_active=True,lits_route_required=True,
              h_ce4_lits_evidence_digest=sha("LiTS only"),right_to_supply_d8=False,confers_n11_acceptance=False)
    return C.EmpiricalEvaluationCampaignSpec(**{**spec,**kw})

def dispose(spec,clean=CLEAN,**kw):
    return C.define_empirical_evaluation_campaign_e3(spec=spec,reviewed_clean_sources=clean,**kw)

def held_campaign(r):
    eq((r.b1_status,r.verified_source_keys,r.c12_hold_active,r.confers_n11_acceptance),
        ("B1_HELD",(),True,False),"campaign must stay held")
    check(type(r.hold_reason_or_null) is str and r.hold_reason_or_null.strip(),"missing campaign reason")

SOURCE_MAPS=("exact_partitions_by_source","grants_by_source","wave_harmonizer_receipts","c11_release_digests")

def test_vv09_campaign_scope_and_separation():
    parts=UserDict({"SRC01":["A"],"SRC03":["B","C"]})
    s=campaign(exact_partitions_by_source=MappingProxyType(parts))
    parts["SRC03"].append("D")
    eq(s.exact_partitions_by_source["SRC03"],("B","C"),"nested partition alias")
    integrity(s)
    r=dispose(s)
    integrity(r)
    eq((r.b1_status,r.verified_source_keys,r.h_ce4_lits_separated_from_d8_supply,r.confers_n11_acceptance,
        r.c12_hold_active),("B1_SCOPE_DISPOSED_READY",("SRC01","SRC03"),True,False,True),"scope only")
    held_campaign(dispose(campaign(eligible_sources=())))
    held_campaign(dispose(campaign(exclusions=("SRC03",))))
    held_campaign(dispose(campaign(h_ce4_lits_evidence_digest=None)))
    held_campaign(dispose(s,("SRC01",)))
    eq(dispose(campaign(lits_route_required=False,h_ce4_lits_evidence_digest=None)).b1_status,
       "B1_SCOPE_DISPOSED_READY","inapplicable route")
    held_campaign(dispose(s,()))

@pytest.mark.parametrize("name",SOURCE_MAPS)
@pytest.mark.parametrize("mode",["missing","excess"])
def test_vv09_exact_campaign_keys(name,mode):
    s=campaign()
    entries=dict(getattr(s,name))
    if mode=="missing":
        del entries["SRC01"]
    else:
        entries["SRC02"]=("OTHER",) if name=="exact_partitions_by_source" else sha("extra")
    held_campaign(dispose(replace(s,**{name:UserDict(entries)})))

@pytest.mark.parametrize("name",SOURCE_MAPS+("comparisons_digest","independent_reviewer_id","h_ce4_lits_evidence_digest"))
def test_vv09_campaign_commits_inputs(name):
    s=campaign()
    if name in SOURCE_MAPS:
        v=dict(getattr(s,name))
        v["SRC03"]=("B","D") if name=="exact_partitions_by_source" else sha("different")
    else:
        v="Reviewer_2" if name=="independent_reviewer_id" else sha("different input")
    check(dispose(s).content_hash!=dispose(replace(s,**{name:v})).content_hash,"receipt dropped "+name)

@pytest.mark.parametrize("changes",[
    {"right_to_supply_d8":True},{"confers_n11_acceptance":True},{"c12_hold_active":False},{"lits_route_required":1},
    {"eligible_sources":"SRC01"},{"exclusions":b"SRC03"},{"eligible_sources":["SRC01","SRC01"]},
    {"exact_partitions_by_source":{"SRC01":["A","A"]}},{"exact_partitions_by_source":{"SRC01":b"A"}},
    {"independent_reviewer_id":"case-owner"},{"independent_reviewer_id":"Case  Owner"},
    {"wave_harmonizer_receipts":{"SRC01":float("nan")}},{"eligible_sources":["SRC00"]}])
def test_vv09_campaign_rejects_ambiguous_spec(changes):
    reject(lambda:campaign(**changes),"campaign flags, keys or ownership")

def test_vv09_refuse_rights_and_resealed_campaign():
    s=campaign()
    for f in ("confer_d8_supply_right_from_lits","confer_n11_acceptance_from_scoped_campaign"):
        reject(lambda:dispose(s,**{f:True}),"scope escalated to "+f)
        reject(lambda:dispose(s,**{f:0}),"coerced consent "+f)
    r=dispose(s)
    reject(lambda:reseal(r,verified_source_keys=("SRC33",)),"invented eligible sources")
    reject(lambda:reseal(r,confers_n11_acceptance=True),"direct N11 escalation")

def test_vv09_interrupted_rollback_replays_only_same_review(tmp_path,monkeypatch):
    j,m=initial_pair(tmp_path)
    before=disk(tmp_path)
    writer=O._o12_atomic_write
    calls=[]
    def power_loss(path,data):
        if path.name in before:
            calls.append(path)
        if len(calls)>1:
            raise OSError("interrupted write and rollback")
        writer(path,data)
    with monkeypatch.context() as mp:
        mp.setattr(O,"_o12_atomic_write",power_loss)
        reject(lambda:receive(tmp_path),"writer interruption",(OSError,),"interrupted write")
    eq(sha(m.read_bytes()),before[m.name],"published marker must still be the old one")
    unchanged_pair(tmp_path,is_draft_or_author_run=True)
    unchanged_pair(tmp_path,receiving_write_authority_digest=None)
    r=receive(tmp_path)
    eq((r.files_updated,r.new_head_sha256),(True,HEADS[1]),"original reviewed retry must finish")
    eq(set(disk(tmp_path)),set(before),"temporary journal left behind")
    eq((r.json_file_sha256,r.markdown_file_sha256),(sha(j.read_bytes()),sha(m.read_bytes())),"replayed hashes")

def test_vv09_plan_pins_and_offline_mirrors():
    if PLAN is None or not (PLAN/"plan.json").is_file():
        eq((len(OWNERS),len(PROFILE)),(10,10),"standalone candidate owner and profile cardinality")
        return
    sums=dict(line.split("  ",1)[::-1] for line in (PLAN/"SHA256SUMS").read_text().splitlines())
    eq(len(sums),13,"twelve plan files and inner archive")
    eq({n:sha((PLAN/n).read_bytes()) for n in sums},sums,"plan SHA256SUMS")
    inner="PYAT_R11_IMPLEMENTATION_PLAN.zip"
    with zipfile.ZipFile(PLAN/inner) as arc:
        eq(sorted(arc.namelist()),sorted(set(sums)-{inner}),"inner roster")
        for name in arc.namelist():
            eq(arc.read(name),(PLAN/name).read_bytes(),"inner parity "+name)
    doc=json.loads((PLAN/"plan.json").read_text())
    meta=doc["metadata"]
    r=meta["r14_order12_r24_pins"]
    eq(sha(r),"52ae2fe56494e2e84b0f2d7e55ac6247741161ed7f01ba78f493e650f65a4545","all R14 pins")
    earlier={k:v for k,v in meta.items() if k.startswith("r") and k.endswith("_pins") and not k.startswith("r15_")}
    eq(sha(earlier),"eaa457761ba30dfeb5de431537c5bd0af22d8348cede1e83ac79758797f7c0b6","R2 through R14 pins")
    if "r15_order12_r25_pins" not in meta:
        eq(sums[inner],"4c74633a83080196e390a9f4486db5d4b346ddc3ff33c7072c3f8aa69520677f","R14 inner ZIP")
    else:
        r15=meta["r15_order12_r25_pins"]
        eq((r15["incoming_order12_r24_candidate_merkle_sha256"],r15["repaired_order12_r25_candidate_file_count"],
            tuple(r15["repaired_canonical_owner_modules_10"]),tuple(r15["certified_clean_waves_15"])),
           (ORIGINAL,898,OWNERS,CLEAN),"R25 repair identity and scope")
        check(r15["order12_r25_certified_merkle_sha256"]!=ORIGINAL,"R25 Merkle must differ from R24")
    eq((r["order12_r24_candidate_merkle_sha256"],r["order12_r24_candidate_file_count"],
        tuple(r["order12_r24_reconfigured_owner_modules_10"]),tuple(r["certified_clean_waves_15"])),
       (ORIGINAL,897,OWNERS,CLEAN),"R24 identity and scope")
    eq((meta["receiving_status"],meta["architecture"],meta["A124"]),
       ("HQ_CURRENTNESS_HOLD","CLOSED","NONE_PROVEN"),"standing gates")
    tasks={x["id"]:x for x in doc["tasks"]}
    eq((len(tasks),len(doc["coverage"]),len(doc["waves"])),(75,854,36),"complete plan")
    eq(sorted(k for k,t in tasks.items() if t["gate"]=="Closed"),["T66","T72","T73","T75"],"reservations")
    eq(sorted(set(tasks)-set(r["cumulative_completed_tasks_70_of_75"])),["T10","T66","T72","T73","T75"],"open")
    eq(len(PROFILE),10,"canonical profile cardinality")
    for k in ("T60","T61"):
        check("WHOLE_MACHINE_CANONICAL_PROFILE=["+", ".join(PROFILE)+"]" in tasks[k]["positive"],k+" canonical profile")
    for key in ("tasks","waves","coverage"):
        with (PLAN/(key+".csv")).open(encoding="utf-8-sig",newline="") as src:
            rows=list(csv.DictReader(src))
        expected=[{k:" ".join(v) if isinstance(v,list) else str(v) for k,v in row.items()} for row in doc[key]]
        eq(rows,expected,key+" CSV")
    html=(PLAN/"IMPLEMENTATION_PLAN.html").read_text()
    eq(json.loads(html.split('id="store">')[1].split("</script>")[0]),doc,"HTML store")
    md=(PLAN/"IMPLEMENTATION_PLAN.md").read_text()
    for k in r["order12_r24_executed_tasks_11"]:
        check("### "+k+" " in md,"plan entry "+k)

def test_vv04_upper_bound_mask_timings_and_evidence(tmp_path):
    """Exercise 1,300 columns and an odd tail. Independently read each named slot."""
    r=O.run_native_100k_600slot_streaming_cost_probe(tmp_path,host_id="bounded upper limit",respondent_count=100003,slot_count=1300)
    width=12501
    plane=(tmp_path/"t17_100k_bitplane.bin").read_bytes()
    eq(len(plane),width*1300,"nonmultiple-of-eight byte width")
    check(all((plane[i]&248)==0 for i in range(width-1,len(plane),width)),"tail padding exposed as respondents")
    eq((r.io_bytes_read,r.io_bytes_written),(448*width,len(plane)+r.temp_disk_bytes),"full calibration accounting")
    meta=json.loads(r.payload_json)
    check(meta.get("cold_read_method") in ("F_NOCACHE","POSIX_FADV_DONTNEED"),"missing cache policy")
    eq(meta.get("physical_read_unit"),"UNBUFFERED_FILE_READ","no device-read inference")
    eq(len(r.measured_runs),2,"retained repetitions")
    for tier in r.tier_samples:
        n=tier.tier_operation_count
        eq(meta["throughput_by_tier"][str(n)],{"operations":2*n,"elapsed_ns":tier.elapsed_ns},"throughput across runs")
        counts=[]
        for key in tier.distinct_query_keys:
            i=int(key.rsplit("_",1)[-1])
            counts.append((key,bin(int.from_bytes(plane[i*width:(i+1)*width],"big")).count("1")))
        eq(tier.batch_answers_digest,sha(counts),"independent slot answers")
    integrity(r)
    reject(lambda:reseal(r,slot_count=1299),"impossible native retained size")
    if os.environ.get("REVIEW_PROFILE"):
        Path(os.environ["REVIEW_PROFILE"]).with_suffix(".upper.json").write_bytes(encode(r))

def test_vv04_no_native_cold_claim_without_cache_control(tmp_path,monkeypatch):
    import fcntl
    monkeypatch.delattr(fcntl,"F_NOCACHE",raising=False)
    monkeypatch.delattr(os,"posix_fadvise",raising=False)
    reject(lambda:O.run_native_100k_600slot_streaming_cost_probe(tmp_path),"native cold claim without cache policy")
    eq(disk(tmp_path),{},"unsupported cache control before construction")

def test_vv05_manifest_order_not_json_map_order(tmp_path):
    m=estate(n=3,partition_specs=[part(3),part(1),part(2)])
    expected=execute(m,tmp_path/"clean")
    first=execute(m,tmp_path/"paused",interrupt_after_partitions=2)
    check(first.interrupted,"interruption control")
    resumed=execute(m,tmp_path/"paused",resume=True)
    eq(raw(resumed.branch_terminal_dispositions),raw(expected.branch_terminal_dispositions),"changed first hold after sorted checkpoint")
    eq(resumed.partition_receipts_merkle,expected.partition_receipts_merkle,"receipt order at resume")

@pytest.mark.parametrize("mode",["dry","interrupted"])
def test_vv05_pending_work_bound_even_before_publication(tmp_path,mode):
    opts={"dry_run":True} if mode=="dry" else {"interrupt_after_partitions":1}
    a=execute(estate(),tmp_path/"a",**opts)
    b=execute(estate(partition_specs=[part(1),dict(part(2),grant_sha256=sha("other grant"))]),tmp_path/"b",**opts)
    check(a.content_hash!=b.content_hash,"pending partition grant disappeared from "+mode+" receipt")

@pytest.mark.parametrize("change",["completed","branches","merkle","extra"])
def test_vv05_terminal_rechecks_partition_receipts(tmp_path,change):
    r=execute(estate(),tmp_path)
    if change=="completed":
        bad={"completed_partition_ids":("unknown1","unknown2")}
    elif change=="merkle":
        bad={"partition_receipts_merkle":"1"*64}
    else:
        rows=raw(r.branch_terminal_dispositions)
        if change=="branches":
            del rows[PROFILE[0]]
        else:
            rows[PROFILE[0]]["reason"]="changed after judgment"
        bad={"branch_terminal_dispositions":rows}
    reject(lambda:reseal(r,**bad),"changed terminal "+change)

@pytest.mark.parametrize("change",["digest","reader","experiment"])
def test_vv06_replay_preimages_cannot_be_replaced(twins,change):
    _,r,_,_=twins
    if change=="reader":
        wrong=dict(baseline_reader_value=dict(r.baseline_reader_value,option_id="wrong"),
                   parity_twin_reader_value=dict(r.parity_twin_reader_value,option_id="wrong"))
    elif change=="experiment":
        wrong=dict(experiment_id="different-experiment")
    else:
        wrong=dict(twin_isolation_digest=sha("different isolation receipt"))
    reject(lambda:reseal(r,**wrong),"causal replay disconnected from "+change)
