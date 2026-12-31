"""FORGE orchestration of existing independently issued country operations.

No numerical engine, source or science decision. The FIELD-AUTHORITY archive
is a selection/dependency resource, not an executable catalog. Each recipe
must have an exact admitted workload and a separate current result-use grant.
"""
from hashlib import sha256
import json
from pathlib import Path
import shutil
from time import monotonic,process_time
from zipfile import ZipFile
from rawlsing_next.pre553_empirical_objects import exact_ref,canonical_json
from rawlsing_next.pre553_issued_workload import admit
from rawlsing_next.pre553_saved_durable_delivery import (
    publish_executed_original_country,read_country_s04_selected,read_country_i05_roles_selected)
from PYAT_COUNTRY_ISSUED_PACKET import _read_pinned,MAX_RECORD_BYTES

FA_ARCHIVE="bf90c1433c8c95a102abc7e39e19c2020ac414294242a8aad0bf3602387a1033"
FA_TRANCHE="ff7dbaab68e3d56aac7e3a4c6f5bbdf0f5da487f6adcaa41db0a64ed63c49e17"
RESERVE=8*1024**3

def private_dir(path):
    p=Path(path);p.mkdir(parents=True,exist_ok=True);return p

def save_new(path,value):
    p=Path(path);private_dir(p.parent)
    if p.exists():raise RuntimeError("REFUSE_OVERWRITE_EXISTING_RECEIPT")
    raw=json.dumps(value,indent=2,sort_keys=True,default=str)+"\n"
    p.write_text(raw);p.chmod(0o600);return p

def require(ok,code):
    if not ok:raise RuntimeError(code)

def recipes_from_archive(path):
    require(path is not None and path.stat().st_size<1024*1024,"EXACT_FA_ARCHIVE_REQUIRED")
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==FA_ARCHIVE,"FA_ARCHIVE_PIN_MISMATCH")
    import io
    with ZipFile(io.BytesIO(raw)) as z:
        manifest=json.loads(z.read("MANIFEST.json"))
        names=[x["name"] for x in manifest["payloads"]]
        require(len(names)==len(set(names)) and len(names)==13
                and set(z.namelist())==set(names)|{"MANIFEST.json"},"FA_MANIFEST_CENSUS_DRIFT")
        for x in manifest["payloads"]:
            data=z.read(x["name"])
            require(len(data)==x["bytes"] and sha256(data).hexdigest()==x["sha256"],
                    "FA_MANIFEST_PAYLOAD_DRIFT")
        data=z.read("ARABBAR1_FORGE_TRANCHE.json")
    require(sha256(data).hexdigest()==FA_TRANCHE,"FA_TRANCHE_PIN_MISMATCH")
    doc=json.loads(data)
    require(doc["grade"]=="EXPLORATORY_SOURCE_STATIC_ENGINEERING_INPUT_NOT_ISSUED",
            "FA_RECIPE_IS_NOT_ISSUANCE")
    recipes={}
    for tranche in doc["tranches"]:
        for recipe in tranche["recipes"]:
            require(recipe["id"] not in recipes,"DUPLICATE_FA_RECIPE")
            recipes[recipe["id"]]=recipe
    return recipes

def bind_recipe(recipe,workload):
    """Compare actual admitted query targets to FA physical field handles.
    No mapping from numeric labels to native domain IDs is guessed.
    Discovery grammar and special/missing/risk semantics remain issuer-owned.
    """
    require(recipe["operation"]!="held_candidate","FA_HELD_RECIPE_NOT_EXECUTABLE")
    slots={}
    for slot in workload.projection.response_slots:
        slots.setdefault(slot.slot.name.casefold(),set()).add(exact_ref(slot.question_binding.native_question_ref).key)
    expected=[]
    for field in recipe["axes"]:
        found=slots.get(field.casefold(),set())
        require(len(found)==1,"FA_FIELD_NATIVE_BINDING_HELD:"+field)
        expected.append(next(iter(found)))
    require(len(expected)==len(set(expected)),"FA_TARGET_BINDING_AMBIGUOUS")
    targets=set(expected)
    exact=[]
    for req in workload.requests:
        query=workload.catalog.resolve_query_exact(req.query_ref)
        keys=tuple(exact_ref(x).key for x in query.target_refs)
        require(set(keys)<=targets and len(keys)==len(set(keys)),
                "ISSUED_QUERY_OUTSIDE_FA_RECIPE")
        require(query.requested_output_grain["measure_kind"]=="RAW","FA_RAW_RECIPE_MEASURE_DRIFT")
        if set(keys)==targets:exact.append(req.query_ref)
    require(bool(exact),"FA_EXACT_JOINT_OR_DISTRIBUTION_NOT_ISSUED")
    require(not workload.discoveries or "discovery" in recipe,"FA_DISCOVERY_NOT_SELECTED")
    return tuple(exact)

def issuance_request(recipes,projection,receipt,identity,*,country,host,purpose,recipe_ids=()):
    """Actual exact native field/risk request material, not a grant or query.

    Inspect only the already constructed projection, not SAV or event bodies.
    One pass over the routing section establishes the available scope census.
    Do not reinterpret UNKNOWN as eligible or synthesize a recorded risk.
    """
    from collections import Counter
    from rawlsing_next.pre553_issued_workload import material
    ids=tuple(recipe_ids) or tuple(recipes)
    require(len(ids)==len(set(ids)) and set(ids)<=set(recipes),"EXACT_FA_RECIPE_SELECTION_REQUIRED")
    names={name.casefold() for rid in ids for name in recipes[rid]["axes"]}
    fields={};route_to_names={}
    for slot in projection.response_slots:
        name=slot.slot.name.casefold()
        if name not in names:continue
        require(name not in fields,"AMBIGUOUS_FA_PHYSICAL_FIELD:"+name)
        q=slot.question_binding
        native=exact_ref(q.native_question_ref)
        fields[name]={"physical_slot":material(slot.slot),"native_question_ref":native.as_dict(),
                      "question_binding_ref":q.ref.as_dict(),
                      "value_rules":[{"physical_key":v.physical_key,"response_state":v.response_state}
                                     for v in slot.values],
                      "routing_census":[]}
        for ref in (native.key,q.ref.key):
            route_to_names.setdefault(ref,set()).add(name)
    counters={name:Counter() for name in fields}
    for row in projection.routing:
        for name in route_to_names.get(exact_ref(row.question_or_target_ref).key,()):
            key=(exact_ref(row.risk_set_ref).key,row.routing_state,row.applicability_state)
            counters[name][key]+=1
    for name,census in counters.items():
        fields[name]["routing_census"]=[{"risk_ref_key":k[0],"routing_state":k[1],
                    "applicability_state":k[2],"incidences":n} for k,n in sorted(census.items())]
    return {"schema":"PYAT_FORGE_ISSUER_REQUEST_NOT_A_DECISION@1",
            "tranche_sha256":FA_TRANCHE,"country":country,"host":host,"purpose":purpose,
            "source_sha256":receipt.source_sha256,"physical_sha256":receipt.sha256,
            "country_key":receipt.country_key,"projection_identity":projection.cache_identity,
            "release_identity":identity.as_dict(),
            "native_universe_refs":[u.ref.as_dict() for u in projection.universes],
            "field_bindings":fields,"recipes":[{"recipe":recipes[rid],
                "missing_native_fields":[n for n in recipes[rid]["axes"] if n.casefold() not in fields],
                "status":"HELD_SOURCE_STATIC_RECIPE" if recipes[rid]["operation"]=="held_candidate"
                          else "REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED"} for rid in ids],
            "limits":["NO_AUTHORITY_MINTED","NO_ORIGINAL_QUERY_EXECUTED","NO_ROW_VALUES",
                      "UNKNOWN_NOT_ELIGIBLE","NO_SPECIAL_CODE_COLLAPSE","NO_CROSS_COUNTRY_POOLING"]}


def result_use_requests(recipes,cases,recipe_ids,*,receipt,identity,host,purpose,root_dir):
    """Exact material for the competent result-use owner, not its decision."""
    from rawlsing_next.pre553_saved_durable_delivery import _country_binding
    require(len(recipe_ids)==len(cases) and len(set(recipe_ids))==len(recipe_ids),
            "EXACT_RECIPE_PACKET_ASSIGNMENT_REQUIRED")
    result=[]
    for rid,(workload,resolver,wave) in zip(recipe_ids,cases):
        recipe=recipes[rid]
        bind_recipe(recipe,workload)
        record=admit(workload,resolver,host=host,purpose=purpose,allow_test_only=False,expected_wave=wave)
        result.append({"binding":{"country":_country_binding(record,workload,identity.release_ref,receipt),
             "result_store_root":str(Path(root_dir).resolve()),
             "recipe":{"tranche_sha256":FA_TRANCHE,"recipe_id":rid,"recipe_sha256":recipe["recipe_sha256"]}},
             "requested_operations":["LOCAL_RESULT_RETAIN","LOCAL_RESULT_SERVE"],
             "status":"REQUEST_ONLY__NO_RESULT_USE_DECISION"})
    return result


class PinnedResultUse:
    """Independently pinned local owner record, same custody model as R4.
    This object never creates a decision. Withdrawal/replacement fails closed.
    """
    def __init__(self,path,pin):
        self.path=Path(path);self.pin=pin
    def __call__(self,binding,action):
        doc=json.loads(_read_pinned(self.path,self.pin,MAX_RECORD_BYTES))
        return (type(doc) is dict and set(doc)=={"schema","binding","operations",
                  "currentness","issuer","user_decision_ref","limits"}
                and doc["schema"]=="PYAT_ORIGINAL_COUNTRY_RESULT_USE@1"
                and canonical_json(doc["binding"])==canonical_json(binding)
                and type(doc["operations"]) is list and action in doc["operations"]
                and set(doc["operations"])<={"LOCAL_RESULT_RETAIN","LOCAL_RESULT_SERVE"}
                and doc["currentness"]=="CURRENT_GRANTED"
                and doc["issuer"]=="HUMAN_USER_VIA_EXISTING_PYAT_HQ"
                and type(doc["user_decision_ref"]) is str and bool(doc["user_decision_ref"].strip())
                and doc["limits"]=={"export":"DENY","source_access":"DENY"})

def run_forge(args,*,path,receipt,preparation,pin,identity,cases,host,purpose,
              source_current,retention_current,investigate_prepared=None):
    if investigate_prepared is None:
        from PYAT_R13_COUNTRY_ADAPTER import investigate_prepared
    require(args.forge_plan is not None and args.product_root is not None,"EXACT_FORGE_PLAN_AND_ROOT_REQUIRED")
    recipes=recipes_from_archive(args.field_authority_archive)
    plan=json.loads(_read_pinned(args.forge_plan,args.forge_plan_sha256,MAX_RECORD_BYTES))
    require(type(plan) is list and len(plan)==len(cases),"FORGE_PLAN_PACKET_CENSUS_DRIFT")
    private_dir(args.product_root)
    require(shutil.disk_usage(args.product_root).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
    bindings=[]
    for item,(w,rr,wave) in zip(plan,cases):
        required={"recipe_id","result_use_path","result_use_sha256","retained","receipt_path"}
        require(type(item) is dict and required<=set(item)<=required|{"discovery_reads"},
                "EXACT_FORGE_PLAN_ROW_REQUIRED")
        recipe=recipes[item["recipe_id"]]
        query_refs=bind_recipe(recipe,w)
        record=admit(w,rr,host=host,purpose=purpose,allow_test_only=False,expected_wave=wave)
        rb={"tranche_sha256":FA_TRANCHE,"recipe_id":recipe["id"],"recipe_sha256":recipe["recipe_sha256"]}
        use=PinnedResultUse(item["result_use_path"],item["result_use_sha256"])
        from rawlsing_next.pre553_saved_durable_delivery import _country_binding
        binding={"country":_country_binding(record,w,identity.release_ref,receipt),
                 "result_store_root":str(args.product_root.resolve()),"recipe":rb}
        action="LOCAL_RESULT_SERVE" if item["retained"] is not None else "LOCAL_RESULT_RETAIN"
        require(use(binding,action),"HOLD_ORIGINAL_RESULT_USE_NOT_CURRENT")
        if item["retained"] is None:
            require(not Path(item["receipt_path"]).exists(),"FORGE_RECEIPT_EXISTS_NO_OVERWRITE")
        bindings.append((item,rb,use,query_refs))
    ids=[row[1]["recipe_id"] for row in bindings]
    require(len(ids)==len(set(ids)),"DUPLICATE_RECIPE_IN_COUNTRY_RUN")
    start=monotonic();cpu=process_time()
    counts={"executed":0,"reused":0}
    def before(index,w,rr):
        item,rb,use,refs=bindings[index]
        saved=item["retained"]
        if saved is None:return False
        require(type(saved) is dict and set(saved)=={"closure_path","root_identity"},"EXACT_RETAINED_ROOT_REQUIRED")
        require(Path(saved["closure_path"]).resolve().parent.parent==args.product_root.resolve(),
                "RETAINED_ROOT_OUTSIDE_AUTHORIZED_STORE")
        t=monotonic()
        selected=read_country_s04_selected(saved["closure_path"],expected_root=saved["root_identity"],
            expected_release_ref=identity.release_ref,country_receipt=receipt,workload=w,resolver=rr,
            host=host,purpose=purpose,requests=tuple((ref,None) for ref in refs),
            original_delivery_current=use,recipe_binding=rb)
        for d in item.get("discovery_reads",()):
            require(type(d) is dict and set(d)=={"discovery_authority_ref","requests"},
                    "EXACT_I05_ROLE_PLAN_REQUIRED")
            retained=read_country_i05_roles_selected(saved["closure_path"],expected_root=saved["root_identity"],
                expected_release_ref=identity.release_ref,country_receipt=receipt,workload=w,resolver=rr,
                host=host,purpose=purpose,discovery_authority_ref=exact_ref(d["discovery_authority_ref"]),
                requests=tuple((exact_ref(x["candidate_receipt_ref"]),x["query_role"]) for x in d["requests"]),
                original_delivery_current=use,recipe_binding=rb)
            print(json.dumps({"phase":"FORGE_SELECTED_I05_ROLES","recipe":rb["recipe_id"],
                "root_identity":retained.root_identity,"roles":len(retained.reads),
                "blobs_read":retained.blobs_read,"native_units_reexecuted":0}),flush=True)
        counts["reused"]+=1
        print(json.dumps({"phase":"FORGE_SELECTED_RETAINED_READ","recipe":rb["recipe_id"],
             "country":args.country,"root_identity":selected.root_identity,
             "selected_queries":len(refs),"blobs_read":selected.blobs_read,
             "seconds":monotonic()-t,"native_units_reexecuted":0}),flush=True)
        return True
    def after(index,w,rr,executed,seconds):
        item,rb,use,refs=bindings[index]
        require(source_current() is True and retention_current() is True,"SOURCE_OR_PREPARATION_CUSTODY_CHANGED")
        require(shutil.disk_usage(args.product_root).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
        pub=publish_executed_original_country(executed,w,rr,host=host,purpose=purpose,
            country_receipt=receipt,root_dir=args.product_root,recipe_binding=rb,
            original_delivery_current=use)
        record={"recipe":rb,"country":args.country,"release_identity":identity.as_dict(),
                "decision_ref":w.decision_ref.as_dict(),"envelope_sha256":executed.result.envelope_sha256,
                "native_seconds":seconds,"publication_seconds":pub.publication_seconds,
                "publication":pub.receipt.as_dict(),"s2e_census":pub.batch_census,
                "discovery_role_inputs":[{"discovery_authority_ref":d.discovery_authority_ref.as_dict(),
                   "candidate_receipt_refs":[x.ref.as_dict() for x in d.receipts]}
                   for d in (executed.result.outputs_by_unit[u.unit_hash]
                     for u in executed.result.manifest.units if u.job_kind=="DISCOVERY"
                     and u.unit_hash in executed.result.outputs_by_unit)],
                "requested_projections":"S04_NATIVE_JOINT_RETAINED__EXACT_DOMAIN_SELECTION_SEPARATELY_REQUIRED"}
        save_new(Path(item["receipt_path"]),record)
        counts["executed"]+=1
        print(json.dumps({"phase":"FORGE_NATIVE_PRODUCT_RETAINED","recipe":rb["recipe_id"],
             "country":args.country,"root_identity":pub.receipt.root_identity,
             "native_seconds":seconds,"publication_seconds":pub.publication_seconds,
             "cas_new_bytes":pub.receipt.cas_new_bytes,"manifest_bytes":pub.receipt.manifest_bytes,
             "peak_scratch_bytes":pub.receipt.peak_scratch_bytes,
             "units":len(executed.result.receipts)}),flush=True)
    investigate_prepared(path,receipt,preparation,pin,identity,cases,host=host,purpose=purpose,
        source_current=source_current,retention_current=retention_current,on_result=lambda *_:None,
        before_case=before,on_case=after)
    print(json.dumps({"phase":"FORGE_COUNTRY_TERMINAL","country":args.country,
          **counts,"unselected_or_held_recipes":sorted(set(recipes)-set(ids)),
          "wall_seconds":monotonic()-start,"cpu_seconds":process_time()-cpu}),flush=True)


# ===========================================================================
# Order 12 (R24) T60 — Bounded Partition Queue & Generation/Source Confinement
# ===========================================================================
from collections.abc import Mapping as _FT60Mapping, Sequence as _FT60Sequence
from dataclasses import dataclass as _ft60_dataclass
import hashlib as _ft60_hl


def _ft60_tok(v, label: str) -> str:
    require(type(v) is str and bool(v.strip()) and v == v.strip(), f"T60_FORGE_INVALID_TOKEN:{label}")
    return v


def _ft60_hex64(v, label: str) -> str:
    require(
        type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v),
        f"T60_FORGE_INVALID_HEX64:{label}",
    )
    return v


@_ft60_dataclass(frozen=True)
class BoundedPartitionQueueEntry:
    partition_id: str
    source_id: str
    partition_key: str
    generation_epoch: int
    grant_sha256: str
    dependency_digests: tuple[str, ...]
    max_rss_bytes: int
    max_disk_bytes: int

    def __post_init__(self) -> None:
        _ft60_tok(self.partition_id, "partition_id")
        _ft60_tok(self.source_id, "source_id")
        _ft60_tok(self.partition_key, "partition_key")
        require(type(self.generation_epoch) is int and self.generation_epoch >= 1, "T60_FORGE_EPOCH_INT_REQUIRED")
        _ft60_hex64(self.grant_sha256, "grant_sha256")
        require(
            not isinstance(self.dependency_digests, (str, bytes)) and isinstance(self.dependency_digests, _FT60Sequence) and len(self.dependency_digests) > 0,
            "T60_FORGE_DEPENDENCIES_REQUIRED",
        )
        deps = tuple(_ft60_hex64(d, "dependency_digest") for d in self.dependency_digests)
        require(len(deps) == len(set(deps)), "T60_FORGE_DUPLICATE_DEPENDENCY")
        object.__setattr__(self, "dependency_digests", deps)
        require(type(self.max_rss_bytes) is int and 1 <= self.max_rss_bytes <= 6 * (1024 ** 3), "T60_FORGE_RSS_BUDGET_OUT_OF_BOUNDS")
        require(type(self.max_disk_bytes) is int and self.max_disk_bytes >= 1024, "T60_FORGE_DISK_BUDGET_OUT_OF_BOUNDS")


def build_bounded_forge_partition_queue(
    *,
    selected_sources: _FT60Sequence[str],
    partition_specs: _FT60Sequence[_FT60Mapping],
    expected_generation_epoch: int,
    max_queue_size: int = 64,
    all_wave_semantic_authoring: bool = False,
) -> tuple[BoundedPartitionQueueEntry, ...]:
    """T60: Build a bounded partition queue enforcing selected-source confinement, uniform generation_epoch, and no all-wave semantic authoring."""
    require(type(all_wave_semantic_authoring) is bool, "T60_FORGE_BOOL_REQUIRED")
    require(not all_wave_semantic_authoring, "T60_ALL_WAVE_SEMANTIC_AUTHORING_FORBIDDEN")
    require(type(expected_generation_epoch) is int and expected_generation_epoch >= 1, "T60_EXPECTED_EPOCH_INT_REQUIRED")
    require(type(max_queue_size) is int and 1 <= max_queue_size <= 256, "T60_MAX_QUEUE_SIZE_OUT_OF_BOUNDS")
    require(
        not isinstance(selected_sources, (str, bytes)) and isinstance(selected_sources, _FT60Sequence) and len(selected_sources) > 0,
        "T60_SELECTED_SOURCES_SEQUENCE_REQUIRED",
    )
    sel_set = {_ft60_tok(s, "selected_source") for s in selected_sources}
    require(len(sel_set) == len(selected_sources), "T60_DUPLICATE_SELECTED_SOURCE")
    require(
        not isinstance(partition_specs, (str, bytes)) and isinstance(partition_specs, _FT60Sequence) and len(partition_specs) > 0,
        "T60_PARTITION_SPECS_SEQUENCE_REQUIRED",
    )
    require(len(partition_specs) <= max_queue_size, "T60_PARTITION_QUEUE_CAP_EXCEEDED")

    entries = []
    seen_pids = set()
    seen_coordinates = set()
    allowed = {"partition_id", "source_id", "partition_key", "generation_epoch", "grant_sha256",
               "dependency_digests", "max_rss_bytes", "max_disk_bytes", "branch_receipts"}
    for sp in partition_specs:
        require(isinstance(sp, _FT60Mapping), "T60_PARTITION_SPEC_MAPPING_REQUIRED")
        require(set(sp) <= allowed, "T60_UNKNOWN_PARTITION_INPUT")
        pid = _ft60_tok(sp.get("partition_id"), "partition_id")
        require(pid not in seen_pids, f"T60_DUPLICATE_PARTITION_ID:{pid}")
        seen_pids.add(pid)
        sid = _ft60_tok(sp.get("source_id"), "source_id")
        require(sid in sel_set, f"T60_UNSELECTED_SOURCE_READ_FORBIDDEN:{sid}")
        ge = sp.get("generation_epoch")
        require(type(ge) is int and ge == expected_generation_epoch, f"T60_MIXED_GENERATION_EPOCH_FORBIDDEN:{pid}")
        ent = BoundedPartitionQueueEntry(
            partition_id=pid,
            source_id=sid,
            partition_key=_ft60_tok(sp.get("partition_key"), "partition_key"),
            generation_epoch=ge,
            grant_sha256=_ft60_hex64(sp.get("grant_sha256"), "grant_sha256"),
            dependency_digests=sp.get("dependency_digests", ()),
            max_rss_bytes=sp.get("max_rss_bytes", 2 * (1024 ** 3)),
            max_disk_bytes=sp.get("max_disk_bytes", 1024 ** 3),
        )
        coord = (ent.source_id, ent.partition_key)
        require(coord not in seen_coordinates, "T60_DUPLICATE_SOURCE_PARTITION")
        seen_coordinates.add(coord)
        entries.append(ent)
    return tuple(entries)
