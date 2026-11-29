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
    publish_executed_original_country,read_country_s04_selected)
from tools.pyat_country_issued_packet import _read_pinned,MAX_RECORD_BYTES

FA_ARCHIVE="bf90c1433c8c95a102abc7e39e19c2020ac414294242a8aad0bf3602387a1033"
FA_TRANCHE="ff7dbaab68e3d56aac7e3a4c6f5bbdf0f5da487f6adcaa41db0a64ed63c49e17"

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
        slots.setdefault(slot.slot.name.casefold(),set()).add(slot.question_binding.native_question_ref.key)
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
              source_current,retention_current):
    from tools.pyat_src04_original_preparation import investigate_prepared,private_dir,save_new,RESERVE
    require(args.forge_plan is not None and args.product_root is not None,"EXACT_FORGE_PLAN_AND_ROOT_REQUIRED")
    recipes=recipes_from_archive(args.field_authority_archive)
    plan=json.loads(_read_pinned(args.forge_plan,args.forge_plan_sha256,MAX_RECORD_BYTES))
    require(type(plan) is list and len(plan)==len(cases),"FORGE_PLAN_PACKET_CENSUS_DRIFT")
    private_dir(args.product_root)
    require(shutil.disk_usage(args.product_root).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
    bindings=[]
    for item,(w,rr,wave) in zip(plan,cases):
        require(type(item) is dict and set(item)=={"recipe_id","result_use_path","result_use_sha256",
                "retained","receipt_path"},"EXACT_FORGE_PLAN_ROW_REQUIRED")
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
