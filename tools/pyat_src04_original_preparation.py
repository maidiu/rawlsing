"""SRC04 original country C11 preparation, not a physical rebuild.

The exact existing SRC04 source/C11 construction grant authorizes runtime
I02, NOT persistent preparation (LOCAL_RUNTIME_ONLY) or new I03/I05.
construct runs I02 without a workload; prepare/reopen use an independently
issued, exact local retention decision, not a workload provider.
Legacy save/restore remains available for independently issued investigations.
Never publish private artifacts, grant files, response records or pin preimages.
"""
from __future__ import annotations
import argparse, dataclasses, hashlib, importlib.util, json, os
from pathlib import Path
import shutil, subprocess, sys, time

SOURCE="2a48ba4b2f23d022a2dfe4b8a0cc685febbd82579b5434f9ecd96ed4c1243d18"
CONFIG="5e107de4baf43f11a2a3e739e05481d8008de6f90951e86a170fb4d804ef3ff5"
CANONICAL_CONFIG="28630f26b491dcbce411667e3ad285ea42b40abf2d0176056a8a15d1ecad768d"
CODEBOOK="2feaf9af9a01766e0c9a307dd79166ba13f771a9a52e445dbde5f365b7646cde"
# Independently reviewed original runtime config, not metadata-only v2.
QUALIFIED_RUNTIME="ba886d87763fdeb4d91df784b9672d6604081c9eaf81fd9ef6b3d334d4a387e0"
QUALIFIED_RESPONSE_SLOTS=frozenset(range(3,182))-{27,158}
QUALIFIED_COORDINATE_SLOTS=frozenset((1,2,158))
RECEIPTS="25167e0bc8943ea758090b68ea2b669b441e1ef77809e95ded142d9ad77cefed"
COUNTRIES={1:1143,2:1270,3:1300,4:1277,6:1195,7:717,8:435}
RESERVE=8*1024**3
GRANT="d8f13c67af276175266168e9af1a91e28fd543fcecadc1e79112a9854b4a8139"
ADAPTER_BLOB="4481bb9fb23b6a615cfac25d54bccdcb51dbecca"
CONSTRUCTION_PURPOSE="FULL_SRC04_ORIGINAL_C11_CONSTRUCTION"
CONSTRUCTION_CONSUMER="EXISTING_PRE553_SOURCE_BACKED_C11"
CONSTRUCTION_SCOPE={"SOURCE_NATIVE_RESPONSE_INCIDENCE","NO_SEMANTIC_ADOPTION",
                    "SRC04","FULL_SRC04_C11_CONSTRUCTION"}
RUNTIME_LIMITS={"export":"DENY","rowwise_response_artifacts":"DENY",
                "retention":"LOCAL_RUNTIME_ONLY","source_bytes_in_git":"DENY"}

def construction_decision(decision,request):
    require(request.host=="USER_LOCAL_MAC" and request.purpose==CONSTRUCTION_PURPOSE
            and request.consumer_use==CONSTRUCTION_CONSUMER
            and set(request.semantic_use_scope)==CONSTRUCTION_SCOPE
            and dict(decision.retention_export_limits)==RUNTIME_LIMITS,
            "EXACT_HISTORICAL_SRC04_RUNTIME_CONSTRUCTION_SCOPE_REQUIRED")
    return True

def retention_binding(request,decision,receipt,projection_id,preparation,pin_file):
    # Pure expected material, NOT an issuer. The actual independent owner
    # must issue/pin its decision including these exact values and user ruling.
    return {"schema":"PYAT_SRC04_LOCAL_I02_PREPARATION_RETENTION@1",
            "source_id":"SRC04","source_sha256":SOURCE,"config_canonical_sha256":CANONICAL_CONFIG,
            "source_decision_ref":decision.decision_ref.as_dict(),"host":request.host,
            "purpose":CONSTRUCTION_PURPOSE,"country_key":receipt.country_key,
            "physical_sha256":receipt.sha256,"projection_identity":projection_id,
            "preparation_path":str(preparation.resolve()),"pin_path":str(pin_file.resolve()),
            "operations":["LOCAL_I02_PREPARE","LOCAL_I02_REOPEN"],
            "currentness":"CURRENT_GRANTED","revocation":"NONE_RECORDED",
            "limits":{"export":"DENY","response_bodies":"DENY","new_investigation":"DENY",
                      "retention":"LOCAL_PREPARATION_HEADERS_AND_PIN_ONLY"}}

def check_retention(path,expected_sha,expected_binding):
    require(path is not None and expected_sha is not None,
            "HOLD_LOCAL_I02_RETENTION_DECISION_NOT_ISSUED")
    record=checked_json(path,expected_sha)
    require(type(record) is dict and set(record)==set(expected_binding)|{"issuer","user_decision_ref"}
            and all(record[k]==v for k,v in expected_binding.items())
            and record["issuer"]=="HUMAN_USER_VIA_EXISTING_PYAT_HQ"
            and type(record["user_decision_ref"]) is str and bool(record["user_decision_ref"].strip()),
            "LOCAL_I02_RETENTION_DECISION_SCOPE_OR_CURRENTNESS_MISMATCH")
    return True

def require(ok,code):
    if not ok:raise RuntimeError(code)

def digest(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def checked_json(path,expected):
    data=path.read_bytes()
    require(hashlib.sha256(data).hexdigest()==expected,"INDEPENDENT_FILE_PIN_MISMATCH")
    return json.loads(data)

def private_dir(path):
    path.mkdir(mode=0o700,parents=True,exist_ok=True)
    info=path.stat()
    require(path.is_dir() and not path.is_symlink() and info.st_uid==os.getuid()
            and not info.st_mode&0o077,"PRIVATE_OPERATOR_DIRECTORY_REQUIRED")

def save_new(path,value):
    # Atomic, no replacement. A failed process must never publish a partial pin.
    import tempfile
    private_dir(path.parent)
    fd,tmp=tempfile.mkstemp(prefix=".src04-",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf8") as f:
            json.dump(value,f,sort_keys=True,allow_nan=False)
            f.write("\n");f.flush();os.fsync(f.fileno())
        os.link(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)

def load_provider(path,expected):
    require(path is not None and expected is not None,"HOLD_MISSING_INDEPENDENT_ORIGINAL_WORKLOAD_RETENTION_PROVIDER")
    require(digest(path)==expected,"INDEPENDENT_PROVIDER_SHA_MISMATCH")
    spec=importlib.util.spec_from_file_location("src04_independent_provider",path)
    require(spec is not None and spec.loader is not None,"PROVIDER_IMPORT_REFUSED")
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    require(callable(getattr(mod,"bind_country",None)),"PROVIDER_BIND_COUNTRY_REQUIRED")
    return mod

def source_local_slice(document, selected_response, selected_coordinate):
    """Recover accepted October SRC04 full_runner._slice_config.

    Historical source 303a57851785557fff8229e29a5554717168cbd1,
    campaign_src04_completion/release/full_runner.py:556-576.
    Withhold unissued canonical material, not source-native observations.
    Preserve physical slots, authority snapshots and typed routing.
    """
    from copy import deepcopy
    doc=deepcopy(document)
    doc["response_slots"]=[s for s in doc["response_slots"]
                           if s["slot"]["ordinal"] in selected_response]
    doc["coordinate_slots"]=[s for s in doc["coordinate_slots"]
                             if s["slot"]["ordinal"] in selected_coordinate]
    require({s["slot"]["ordinal"] for s in doc["response_slots"]}==selected_response
            and {s["slot"]["ordinal"] for s in doc["coordinate_slots"]}==selected_coordinate,
            "QUALIFIED_SOURCE_LOCAL_SLOT_SELECTION_MISMATCH")
    qids={s["question_id"] for s in doc["response_slots"]}
    doc["questions"]=[s for s in doc["questions"] if s["question_id"] in qids]
    doc["routing"]=[s for s in doc["routing"] if s["question_id"] in qids]
    doc["supported_scope"]["supported_question_ids"]=[
        x for x in doc["supported_scope"]["supported_question_ids"] if x in qids]
    withheld=0
    for section in doc["response_slots"]:
        for value in section["values"]:
            if value.get("canonical_value") is not None or value.get("transform_authority_ref") is not None:
                withheld+=1
            value["canonical_value"]=None
            value["transform_authority_ref"]=None
            value["extra_authority_refs"]=[]
    for question in doc["questions"]:
        if "typed_absence_state" not in question["canonical_question_ref_or_typed_absence"]:
            withheld+=1
        question["canonical_question_ref_or_typed_absence"]={
            "typed_absence_state":"NOT_AUTHORIZED","detail":None}
    require(not doc["weight_slots"] and all(
        s.get("canonical_coordinate_ref") is None
        and all(v.get("canonical_value") is None for v in s.get("values",()))
        for s in doc["coordinate_slots"]), "UNQUALIFIED_COORDINATE_OR_WEIGHT_MATERIAL")
    return doc,withheld

def qualified_source_local_config(path):
    from rawlsing_next.pre553_r157_projection_adapter import (
        SourceConfig,load_source_config,canonical_config_hash)
    require(path.is_file(),"HOLD_EXACT_HISTORICAL_SRC04_RUNTIME_CONFIG_NOT_FOUND")
    cfg=load_source_config(path)
    require(canonical_config_hash(cfg)==QUALIFIED_RUNTIME
            and cfg.source_id=="SRC04" and cfg.identity_class=="ORIGINAL_SOURCE"
            and cfg.active_source_sha256==SOURCE and cfg.active_row_count==7337,
            "HOLD_HISTORICAL_SRC04_RUNTIME_CONFIG_PIN_MISMATCH")
    require(len(cfg.document["physical_slots"])==181
            and len(cfg.document["response_slots"])==178
            and len(cfg.document["coordinate_slots"])==3
            and any(s["slot"]=={"ordinal":27,"name":"q217"}
                    for s in cfg.document["response_slots"]),
            "HISTORICAL_SRC04_RUNTIME_SCOPE_MISMATCH")
    doc,withheld=source_local_slice(cfg.to_dict(),QUALIFIED_RESPONSE_SLOTS,
                                   QUALIFIED_COORDINATE_SLOTS)
    return SourceConfig(doc),withheld

def held_preparation_identity(old,pin,*,country,receipt,pin_sha):
    """Bind actual construction receipt to independent pin before I03/I05."""
    from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity
    from rawlsing_next.pre553_empirical_objects import canonical_json
    from rawlsing_next._pre553_country_preparation import _abi
    require(type(old) is dict and old.get("phase")=="I02_PREPARE_EXECUTED__NO_INVESTIGATION"
            and old.get("investigation_executed") is False
            and old.get("country")==country
            and old.get("physical_sha256")==receipt.sha256
            and old.get("physical_bytes")==receipt.bytes
            and old.get("preparation_sha256")==pin.artifact_sha256
            and old.get("preparation_bytes")==pin.artifact_bytes
            and old.get("pin_sha256")==pin_sha
            and pin.owner_abi==_abi(),"HELD_PREPARATION_RECEIPT_OR_ABI_MISMATCH")
    identity=ReleaseIdentity.from_dict(old["release_identity"])
    require(identity.as_dict()==old["release_identity"]
            and identity.source_artifact_ref is not None
            and identity.source_artifact_ref.content_hash==receipt.source_sha256
            and pin.release_identity==canonical_json({
                "release":identity.release_ref.as_dict(),"replay":identity.replay_ref.as_dict(),
                "source":identity.source_artifact_ref.as_dict(),
                "source_manifest":identity.source_release_manifest_hash,
                "semantic_release":identity.semantic_release_hash}),
            "HELD_PREPARATION_RELEASE_OR_REPLAY_MISMATCH")
    return identity

def investigate_prepared(path,receipt,preparation,pin,identity,cases,*,
                         host,purpose,source_current,retention_current,on_result,
                         before_case=None,on_case=None):
    """One live repository; independently admit each distinct native workload.

    I02 authenticates the old sidecar and exact release before the first unit.
    No second preparation, cached permission, output publication or new grant.
    """
    from rawlsing_next.pre553_country_numeric_carrier import CountryWorkloadSession
    require(bool(cases) and callable(on_result),"ISSUED_INVESTIGATION_REQUIRED")
    wave=cases[0][2]
    require(all(w==wave for _,_,w in cases),"ISSUED_WAVE_DRIFT")
    with CountryWorkloadSession(path,receipt,require_current=source_current,
            preparation_path=preparation,preparation_pin=pin,
            original_wave=wave,require_preparation_retention=retention_current,
            omit_preparation_group_plane=True,omit_preparation_occurrence_plane=True) as session:
        for index,(workload,resolver,_) in enumerate(cases):
            if before_case is not None and before_case(index,workload,resolver):
                continue
            t=time.monotonic()
            executed=session.execute(workload,resolver,host=host,purpose=purpose)
            require(executed.release_identity==identity and session.preparation_pin==pin,
                    "INVESTIGATIVE_RESTORE_IDENTITY_DRIFT")
            require(retention_current() is True and source_current() is True,
                    "INVESTIGATIVE_CUSTODY_CHANGED")
            seconds=time.monotonic()-t
            if on_case is not None:on_case(index,workload,resolver,executed,seconds)
            on_result(executed,seconds)
            del executed

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("phase",choices=("preflight","project","construct","retention-binding","prepare","reopen","save","restore","investigate","forge","forge-request"))
    a.add_argument("--expected-head",required=True)
    a.add_argument("--config",type=Path,required=True)
    a.add_argument("--qualified-runtime-config",type=Path,
        default=Path.home()/"Library/Application Support/Rawlsing/campaign-src04-full/runtime/SRC04.full.runtime.config.json",
        help="Exact independently reviewed historical local runtime configuration; never publish its contents")
    a.add_argument("--codebook",type=Path,required=True)
    a.add_argument("--binding-dir",type=Path,required=True)
    a.add_argument("--physical-root",type=Path,required=True,
                   help="Existing attempt-03 containing country_receipts.json and private/countries")
    a.add_argument("--country",type=int,choices=sorted(COUNTRIES),default=8)
    a.add_argument("--private-output",type=Path)
    a.add_argument("--pin-file",type=Path)
    a.add_argument("--pin-sha256")
    a.add_argument("--save-receipt-sha256",help="Independently held save receipt hash for cold parity")
    a.add_argument("--workload-purpose",help="Exact independently issued U43 purpose, distinct from source-read purpose")
    a.add_argument("--retention-decision",type=Path)
    a.add_argument("--retention-decision-sha256")
    a.add_argument("--provider",type=Path)
    a.add_argument("--provider-sha256")
    a.add_argument("--issued-packet",type=Path,action="append",default=[])
    a.add_argument("--issued-packet-sha256",action="append",default=[])
    a.add_argument("--issued-decision",type=Path,action="append",default=[])
    a.add_argument("--issued-decision-sha256",action="append",default=[])
    a.add_argument("--forge-plan",type=Path)
    a.add_argument("--forge-plan-sha256")
    a.add_argument("--field-authority-archive",type=Path)
    a.add_argument("--product-root",type=Path)
    a.add_argument("--issuer-request-output",type=Path)
    a.add_argument("--recipe-id",action="append",default=[])
    args=a.parse_args()
    os.umask(0o077)
    repo=Path(__file__).resolve().parents[1]
    require(subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
            ==args.expected_head,"EXACT_CODE_HEAD_REQUIRED")
    require(subprocess.run(["git","-C",str(repo),"diff","--quiet","HEAD","--","rawlsing_next","tools"],
                check=False).returncode==0,"DIRTY_EXECUTABLE_SOURCE")
    # Pin the exact independently reviewed historical binding implementation
    # and grant before importing any local adapter code.
    bd=args.binding_dir.resolve()
    adapter_bytes=(bd/"existing_grant_binding.py").read_bytes()
    git_blob=hashlib.sha1(b"blob "+str(len(adapter_bytes)).encode()+b"\0"+adapter_bytes).hexdigest()
    require(git_blob==ADAPTER_BLOB,"EXACT_HISTORICAL_GRANT_ADAPTER_REQUIRED")
    require(digest(bd/"fixtures/SRC04_FULL_SOURCE_GRANT.json")==GRANT,"EXACT_HISTORICAL_GRANT_REQUIRED")
    sys.path.insert(0,str(repo));sys.path.insert(0,str(bd))
    from rawlsing_next.pre553_r157_projection_adapter import (
        load_source_config,canonical_config_hash,source_read_request_from_config,
        _assert_current,build_governed_c11_projection,row_native_keys_from_transport)
    from rawlsing_next.pre553_country_numeric_carrier import (
        CountryReader,CountryReceipt,CountryWorkloadSession,prepare_country_release)
    from rawlsing_next.pre553_source_backed_c11_facade import ExactPhysicalCellStream
    from rawlsing_next.pre553_r5_codec import R5TypedValueCodec
    from rawlsing_next.pre553_issued_workload import NativeWorkload,OriginalWaveIdentity,admit
    from rawlsing_next._pre553_country_preparation import CountryPreparationPin
    from existing_grant_binding import ConfigBinding,ExternalTrust,ExistingGrantResolver,bind_existing_grant
    require(digest(args.config)==CONFIG,"SRC04_SELECTED_CONFIG_HASH_MISMATCH")
    require(digest(args.codebook)==CODEBOOK,"SRC04_CODEBOOK_HASH_MISMATCH")
    cfg=load_source_config(args.config)
    require(canonical_config_hash(cfg)==CANONICAL_CONFIG,"SRC04_CANONICAL_CONFIG_MISMATCH")
    require(cfg.document["identity"]["source_id"]=="SRC04"
            and cfg.document["binding"]["identity_class"]=="ORIGINAL_SOURCE","ORIGINAL_SRC04_CONFIG_REQUIRED")
    bd=args.binding_dir
    raw=json.loads((bd/"fixtures/SRC04_CONFIG_BINDING.json").read_text())
    binding=ConfigBinding(**{k:v for k,v in raw.items() if k!="metadata_freeze_refs"},
                          metadata_freeze_refs=tuple(raw["metadata_freeze_refs"]))
    tr=json.loads((bd/"TRUST_POLICY.json").read_text())
    trust=ExternalTrust(**{k:tr[k] for k in ("grant_sha256","grant_path","config_file_sha256",
                  "config_canonical_sha256","config_binding_sha256")})
    grant=bd/"fixtures/SRC04_FULL_SOURCE_GRANT.json"
    bound=bind_existing_grant(grant_path=grant,config=binding,trust=trust)
    resolver=ExistingGrantResolver(grant,trust,bound.request)
    request=source_read_request_from_config(cfg,host=bound.request.host,purpose=bound.request.purpose,
          consumer_use=bound.request.consumer_use,semantic_use_scope=bound.request.semantic_use_scope)
    require(request==bound.request and request.source_sha256==SOURCE
            and bound.status=="REQUEST_ONLY_ALLOWED","EXACT_EXISTING_SRC04_GRANT_REQUIRED")
    original_decision=resolver.resolve_current(request)
    _assert_current(original_decision,request)
    construction_decision(original_decision,request)
    def source_current():
        decision=resolver.resolve_current(request)
        _assert_current(decision,request)
        require(decision==original_decision,"SOURCE_CONSTRUCTION_DECISION_DRIFT")
        return construction_decision(decision,request)
    source_current()
    rows=checked_json(args.physical_root/"country_receipts.json",RECEIPTS)["receipts"]
    codec=R5TypedValueCodec()
    carriers={}
    all_ordinals=set()
    key_slot=cfg.document["respondents"].get("source_native_key_slot")
    keys_cells=[]
    started=time.monotonic()
    for item in rows:
        receipt=CountryReceipt(**item["receipt"])
        code=codec.decode(json.loads(receipt.country_key))
        require(type(code) in (float,int) and int(code)==code and int(code) in COUNTRIES,
                "UNEXPECTED_COUNTRY_CODE")
        code=int(code)
        require(code not in carriers and receipt.source_sha256==SOURCE and receipt.source_rows==7337
                and receipt.country_rows==COUNTRIES[code] and receipt.country_variable=="country",
                "COUNTRY_RECEIPT_SCOPE_MISMATCH")
        path=args.physical_root/"private/countries"/Path(item["path"]).name
        with CountryReader(path,receipt,require_current=source_current) as reader:
            ordinals=tuple(reader.row_ordinals())
            require(len(reader.variables)==181 and len(ordinals)==receipt.country_rows
                    and not all_ordinals.intersection(ordinals),"COUNTRY_CENSUS_MISMATCH")
            all_ordinals.update(ordinals)
            # Only the configured native identity column, never a full matrix.
            if key_slot is not None and args.phase!="preflight":
                require(reader.variables[key_slot["ordinal"]]==key_slot["name"],"NATIVE_KEY_SLOT_MISMATCH")
                for cols in reader.iter_columns(key_slot["name"]):
                    keys_cells.extend(cols[key_slot["name"]].cells(key_slot["ordinal"],key_slot["name"]))
        carriers[code]=(path,receipt,ordinals)
    require(set(carriers)==set(COUNTRIES) and all_ordinals==set(range(1,7338)),
            "INCOMPLETE_OR_OVERLAPPING_ORIGINAL_ROSTER")
    print(json.dumps({"phase":"PHYSICAL_AUTHENTICATED","source":"SRC04","countries":7,
          "rows":len(all_ordinals),"physical_bytes":sum(x[1].bytes for x in carriers.values()),
          "seconds":time.monotonic()-started}),flush=True)
    if args.phase=="preflight":
        print("PREFLIGHT_ONLY__NO_C11_PREPARATION_OR_SCIENCE_CLAIM",flush=True)
        return
    path,receipt,ordinals=carriers[args.country]
    # Base configuration still binds the source grant; use the independently
    # qualified historical runtime configuration for source-local projection.
    cfg,withheld=qualified_source_local_config(args.qualified_runtime_config)
    require(cfg.document["respondents"].get("source_native_key_slot")==key_slot,
            "QUALIFIED_RUNTIME_NATIVE_KEY_SCOPE_MISMATCH")
    print(json.dumps({"phase":"HISTORICALLY_QUALIFIED_SOURCE_LOCAL_BINDING_SELECTED",
        "runtime_config_canonical_sha256":QUALIFIED_RUNTIME,
        "selected_config_canonical_sha256":canonical_config_hash(cfg),
        "response_slots":177,"coordinate_slots":3,"held_response_slot":"q217",
        "held_physical_slot_retained":True,"canonical_material_withheld":withheld,
        "new_authority_issued":False}),flush=True)
    native_keys=None
    if key_slot is not None:
        stream=ExactPhysicalCellStream(SOURCE,7337,lambda:iter(keys_cells))
        native_keys=row_native_keys_from_transport(cfg,stream=stream)
    t=time.monotonic()
    projection=build_governed_c11_projection(cfg,source_sha256=SOURCE,row_count=7337,
          row_native_keys=native_keys,packed_routing=True,country_row_ordinals=ordinals)
    del keys_cells,native_keys
    projection_id=projection.cache_identity
    print(json.dumps({"phase":"COUNTRY_PROJECTION_ASSEMBLED","country":args.country,
          "respondents":len(projection.respondents),"response_slots":len(projection.response_slots),
          "routing_incidences":len(projection.routing),"projection_identity":projection_id,
          "seconds":time.monotonic()-t}),flush=True)
    if args.phase=="project":
        print("PROJECT_ONLY__NO_I02_RELEASE_OR_SCIENCE_CLAIM",flush=True)
        return
    if args.phase=="construct":
        # Existing public compact I02 path: source grant expressly authorizes
        # construction, but NOT durable rowwise artifacts or new inquiry.
        t=time.monotonic();cpu=time.process_time()
        with CountryReader(path,receipt,require_current=source_current) as reader:
            repo,release=reader.native_repository(projection,current_authorities=projection.authority_snapshots)
            identity=reader._certified_identity
            require(identity is not None and repo.resolve_release_exact(identity.release_ref) is release,
                    "NO_EXACT_I02_RELEASE")
            reader.verify_full()
            source_current()
            print(json.dumps({"phase":"I02_CONSTRUCT_EXECUTED__LOCAL_RUNTIME_ONLY",
                "country":args.country,"code_head":args.expected_head,
                "physical_sha256":receipt.sha256,"physical_bytes":receipt.bytes,
                "release_identity":identity.as_dict(),"public_object_count":len(release.public_objects),
                "replay_closure_count":len(release.replay_manifest.closure_refs),
                "seconds":time.monotonic()-t,"cpu_seconds":time.process_time()-cpu,
                "preparation_saved":False,"investigation_executed":False}),flush=True)
        return
    require(args.private_output is not None and args.pin_file is not None,
            "PRIVATE_PREPARATION_AND_SEPARATE_PIN_DESTINATIONS_REQUIRED")
    preparation=args.private_output/f"SRC04-country-{args.country}.headers.gz"
    require(args.private_output.resolve()!=args.pin_file.parent.resolve()
            and not args.pin_file.resolve().is_relative_to(args.private_output.resolve()),
            "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
    if args.phase in ("retention-binding","prepare","reopen"):
        expected=retention_binding(request,original_decision,receipt,projection_id,preparation,args.pin_file)
        if args.phase=="retention-binding":
            # No grant, no data artifact, no self-authorization.
            print(json.dumps({"phase":"UNISSUED_RETENTION_BINDING_REQUEST","binding":expected}),flush=True)
            return
        def retention_current():
            source_current()
            return check_retention(args.retention_decision,args.retention_decision_sha256,expected)
        retention_current()
        private_dir(args.private_output);private_dir(args.pin_file.parent)
        require(shutil.disk_usage(args.private_output).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
        pin=None
        if args.phase=="prepare":
            require(not preparation.exists() and not args.pin_file.exists()
                    and not (args.private_output/"prepare.receipt.json").exists(),
                    "UNRECEIPTED_OR_ALREADY_EXISTING_PREPARATION__NO_OVERWRITE")
        else:
            require(args.pin_sha256 is not None and args.save_receipt_sha256 is not None,
                    "INDEPENDENT_HELD_PIN_AND_SAVE_RECEIPT_SHA_REQUIRED")
            old=checked_json(args.private_output/"prepare.receipt.json",args.save_receipt_sha256)
            pin=CountryPreparationPin(**checked_json(args.pin_file,args.pin_sha256))
        t=time.monotonic();cpu=time.process_time()
        identity,produced=prepare_country_release(path,receipt,projection,
            require_source_current=source_current,require_preparation_current=retention_current,
            preparation_path=preparation,preparation_pin=pin)
        retention_current()
        if args.phase=="prepare":
            save_new(args.pin_file,dataclasses.asdict(produced))
        else:
            require(produced==pin and old["release_identity"]==identity.as_dict()
                    and old["physical_sha256"]==receipt.sha256
                    and old["preparation_sha256"]==produced.artifact_sha256,
                    "FRESH_PROCESS_EXACT_I02_PARITY_FAILURE")
        summary={"phase":"I02_"+args.phase.upper()+"_EXECUTED__NO_INVESTIGATION",
                 "country":args.country,"code_head":args.expected_head,
                 "physical_sha256":receipt.sha256,"physical_bytes":receipt.bytes,
                 "preparation_bytes":produced.artifact_bytes,"preparation_sha256":produced.artifact_sha256,
                 "pin_sha256":digest(args.pin_file),"pin_bytes":args.pin_file.stat().st_size,
                 "routing_proof_present":produced.routing_proof is not None,
                 "release_identity":identity.as_dict(),"seconds":time.monotonic()-t,
                 "cpu_seconds":time.process_time()-cpu,"investigation_executed":False}
        retention_current()
        target=args.private_output/f"{args.phase}.receipt.json"
        save_new(target,summary)
        print(json.dumps({**summary,"receipt_sha256":digest(target)}),flush=True)
        return
    if args.phase in ("investigate","forge","forge-request"):
        from tools.pyat_country_issued_packet import load_packet
        require(bool(args.workload_purpose),"EXACT_ISSUED_WORKLOAD_PURPOSE_REQUIRED")
        require(args.pin_sha256 is not None and args.save_receipt_sha256 is not None,
                "INDEPENDENT_HELD_PIN_AND_PREPARE_RECEIPT_SHA_REQUIRED")
        require(not args.provider and not args.provider_sha256,
                "DATA_ONLY_INVESTIGATION_REQUIRES_ISSUED_PACKETS_NOT_PROVIDER")
        n=len(args.issued_packet)
        require((n>0 or args.phase=="forge-request")
                and n==len(args.issued_packet_sha256)==len(args.issued_decision)
                ==len(args.issued_decision_sha256),
                "HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED")
        private_dir(args.private_output);private_dir(args.pin_file.parent)
        old=checked_json(args.private_output/"prepare.receipt.json",args.save_receipt_sha256)
        pin=CountryPreparationPin(**checked_json(args.pin_file,args.pin_sha256))
        identity=held_preparation_identity(old,pin,country=args.country,
                                            receipt=receipt,pin_sha=args.pin_sha256)
        require(preparation.is_file(),"PINNED_PREPARATION_MISSING")
        expected=retention_binding(request,original_decision,receipt,projection_id,preparation,args.pin_file)
        def retention_current():
            source_current()
            return check_retention(args.retention_decision,args.retention_decision_sha256,expected)
        retention_current()
        if args.phase=="forge-request":
            from tools.pyat_forge_tranche import recipes_from_archive,issuance_request,result_use_requests
            require(args.issuer_request_output is not None,"PRIVATE_ISSUER_REQUEST_DESTINATION_REQUIRED")
            recipes=recipes_from_archive(args.field_authority_archive)
            dossier=issuance_request(recipes,projection,receipt,identity,country=args.country,
                host=request.host,purpose=args.workload_purpose,recipe_ids=args.recipe_id)
            if n:
                require(args.product_root is not None,"EXACT_RESULT_STORE_ROOT_REQUIRED")
                loaded=tuple(load_packet(p,ps,d,ds,projection=projection,physical_receipt=receipt,
                    release_identity=identity,host=request.host,purpose=args.workload_purpose)
                    for p,ps,d,ds in zip(args.issued_packet,args.issued_packet_sha256,
                                         args.issued_decision,args.issued_decision_sha256))
                dossier["result_use_requests"]=result_use_requests(recipes,loaded,args.recipe_id,
                    receipt=receipt,identity=identity,host=request.host,purpose=args.workload_purpose,
                    root_dir=args.product_root)
            retention_current()
            save_new(args.issuer_request_output,dossier)
            print(json.dumps({"phase":"FORGE_ISSUER_REQUEST_ONLY","country":args.country,
                 "request_sha256":digest(args.issuer_request_output),"authority_issued":False,
                 "query_executed":False}),flush=True)
            return
        cases=tuple(load_packet(p,ps,d,ds,projection=projection,physical_receipt=receipt,
                    release_identity=identity,host=request.host,purpose=args.workload_purpose)
                    for p,ps,d,ds in zip(args.issued_packet,args.issued_packet_sha256,
                                         args.issued_decision,args.issued_decision_sha256))
        require(all(w.atlas_id=="SRC04" for _,_,w in cases),"EXACT_SRC04_WAVE_REQUIRED")
        def report(executed,seconds):
            result=executed.result
            # U43 already checks S2E output conservation.
            print(json.dumps({"phase":"ORIGINAL_PREPARED_NATIVE_BATCH_EXECUTED__RUNTIME_ONLY",
                "country":args.country,"code_head":args.expected_head,
                "release_identity":executed.release_identity.as_dict(),
                "decision_ref":result.decision_ref.as_dict(),
                "envelope_sha256":result.envelope_sha256,
                "unit_count":len(result.receipts),"output_ref_count":len(result.output_refs),
                "full_coverage":result.summary.full_coverage,"seconds":seconds,
                "empirical_output_persisted":False,"respondent_values_emitted":False}),flush=True)
        if args.phase=="forge":
            from tools.pyat_forge_tranche import run_forge
            run_forge(args,path=path,receipt=receipt,preparation=preparation,pin=pin,identity=identity,
                cases=cases,host=request.host,purpose=args.workload_purpose,
                source_current=source_current,retention_current=retention_current)
        else:
            investigate_prepared(path,receipt,preparation,pin,identity,cases,host=request.host,
                                purpose=args.workload_purpose,source_current=source_current,
                                retention_current=retention_current,on_result=report)
        return
    provider=load_provider(args.provider,args.provider_sha256)
    require(bool(args.workload_purpose),"EXACT_ISSUED_WORKLOAD_PURPOSE_REQUIRED")
    private_dir(args.private_output);private_dir(args.pin_file.parent)
    require(shutil.disk_usage(args.private_output).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
    # The provider is an independently trusted local adapter to the actual
    # competent issuer. It must not construct a decision from this workload.
    # Returned retention callback checks original C11 sidecar + pin retention
    # on this host, purpose, exact receipt, projection and private destination.
    packet=provider.bind_country(config=cfg,projection=projection,receipt=receipt,
          source_read_request=request,source_read_resolver=resolver,
          workload_host=request.host,workload_purpose=args.workload_purpose,
          preparation_dir=args.private_output.resolve(),pin_path=args.pin_file.resolve())
    require(type(packet) is tuple and len(packet)==4,"ORIGINAL_PROVIDER_PACKET_REQUIRED")
    workload,workload_resolver,wave,retention_current=packet
    require(type(workload) is NativeWorkload and type(wave) is OriginalWaveIdentity
            and wave.atlas_id=="SRC04" and callable(retention_current),
            "EXACT_ORIGINAL_WORKLOAD_AND_RETENTION_REQUIRED")
    require(workload.projection.cache_identity==projection_id,
            "ISSUED_PROJECTION_DIFFERS_FROM_EXACT_COUNTRY_CONFIG")
    # Use the actual authorized workload, not a rebuilt/self-issued envelope.
    record=admit(workload,workload_resolver,host=request.host,purpose=args.workload_purpose,
                 allow_test_only=False,expected_wave=wave)
    require(record.scope=="ORIGINAL_SOURCE_GRANTED" and retention_current() is True,
            "HOLD_ORIGINAL_C11_PREPARATION_RETENTION_NOT_CURRENT")
    preparation=args.private_output/f"SRC04-country-{args.country}.headers.gz"
    pin=None
    if args.phase=="save":
        require(not preparation.exists() and not args.pin_file.exists(),
                "UNRECEIPTED_OR_ALREADY_EXISTING_PREPARATION__NO_OVERWRITE")
    else:
        require(args.pin_sha256 is not None and args.save_receipt_sha256 is not None,
                "INDEPENDENT_HELD_PIN_AND_SAVE_RECEIPT_SHA_REQUIRED")
        old=checked_json(args.private_output/"save.receipt.json",args.save_receipt_sha256)
        pin=CountryPreparationPin(**checked_json(args.pin_file,args.pin_sha256))
        require(preparation.is_file(),"PINNED_PREPARATION_MISSING")
    t=time.monotonic()
    with CountryWorkloadSession(path,receipt,require_current=source_current,
            preparation_path=preparation,preparation_pin=pin,
            omit_preparation_group_plane=True,omit_preparation_occurrence_plane=True,
            original_wave=wave,require_preparation_retention=retention_current) as session:
        execution=session.execute(workload,workload_resolver,host=request.host,purpose=args.workload_purpose)
        proof=execution.result.exact_s2e_output_census(runtime_catalog=workload.catalog)
        produced=session.preparation_pin
        require(type(produced) is CountryPreparationPin,"NO_ACTUAL_PREPARATION_PIN")
        require(retention_current() is True and source_current(),"RETENTION_CHANGED")
        admit(workload,workload_resolver,host=request.host,purpose=args.workload_purpose,
              allow_test_only=False,expected_wave=wave)
        if args.phase=="save":save_new(args.pin_file,dataclasses.asdict(produced))
        else:require(produced==pin,"RESTORED_PRODUCER_PIN_DRIFT")
        # The private exact evidence includes output identities, never raw
        # respondent values. No S2-F publication is requested here.
        summary={"phase":"C11_PREPARATION_"+args.phase.upper()+"_EXECUTED",
          "source":"SRC04","country":args.country,"code_head":args.expected_head,
          "physical_sha256":receipt.sha256,"physical_bytes":receipt.bytes,
          "preparation_bytes":produced.artifact_bytes,"preparation_sha256":produced.artifact_sha256,
          "pin_sha256":digest(args.pin_file),"pin_bytes":args.pin_file.stat().st_size,
          "routing_proof_present":produced.routing_proof is not None,
          "release_identity":execution.release_identity.as_dict(),
          "output_census":proof.as_dict(),"seconds":time.monotonic()-t}
        if args.phase=="restore":
            require(old["release_identity"]==summary["release_identity"]
                    and old["output_census"]==summary["output_census"]
                    and old["physical_sha256"]==summary["physical_sha256"]
                    and old["preparation_sha256"]==summary["preparation_sha256"],
                    "FRESH_PROCESS_EXACT_PARITY_FAILURE")
        save_receipt=args.private_output/f"{args.phase}.receipt.json"
        save_new(save_receipt,summary)
        print(json.dumps({**{k:v for k,v in summary.items() if k not in ("output_census","release_identity")},
                          "receipt_sha256":digest(save_receipt)}),flush=True)

if __name__=="__main__":
    main()
