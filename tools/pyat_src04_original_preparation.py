"""GOLDDUST retained-country C11 preparation, with historical SRC04 entrance.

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

def load_provider(path,expected,*,entrypoint="bind_country"):
    require(path is not None and expected is not None,"HOLD_MISSING_INDEPENDENT_ORIGINAL_WORKLOAD_RETENTION_PROVIDER")
    # Authenticate and execute the SAME source bytes. SourceFileLoader may
    # otherwise execute a timestamp-valid stale .pyc even when source hash
    # matches the independently held pin (or reread a replaced source file).
    raw=Path(path).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==expected,"INDEPENDENT_PROVIDER_SHA_MISMATCH")
    spec=importlib.util.spec_from_file_location("src04_independent_provider",path)
    require(spec is not None and spec.loader is not None,"PROVIDER_IMPORT_REFUSED")
    code=compile(raw,str(path),"exec",dont_inherit=True)
    mod=importlib.util.module_from_spec(spec)
    previous=sys.modules.get(spec.name)
    sys.modules[spec.name]=mod
    try:
        exec(code,mod.__dict__)
        require(callable(getattr(mod,entrypoint,None)),"REQUIRED_PROVIDER_ENTRYPOINT_MISSING")
    except BaseException:
        if previous is None:
            sys.modules.pop(spec.name,None)
        else:
            sys.modules[spec.name]=previous
        raise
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
    if 'received_od' in doc['evidence']:
        from rawlsing_next.pre553_source_mapping_metadata import canonical_sha256, verify_received_od_projection
        plan=doc['evidence']['received_od']
        doc['evidence']['received_od_slice']={'plan_sha256':canonical_sha256(plan),
            **{k: sorted(s['slot']['name'] for s in doc[k+'_slots']) for k in ('response','coordinate','weight')}}
        verify_received_od_projection(doc)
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

def authenticate_carrier_roster(config, carriers, *, partition_variable, source_current,
                                collect_native_keys=True, expected_census=None):
    """Shared R3 retained-carrier entrance. All geometry is bound input data.

    carriers: exact (Path, CountryReceipt) pairs obtained from a pinned index.
    Authority is independently checked by the caller and throughout each read.
    No country semantics, source-native identity or missing rows are inferred.
    """
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader, CountryReceipt
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    source_sha=config.active_source_sha256
    source_rows=config.active_row_count
    physical={x["ordinal"]:x["name"] for x in config.document["physical_slots"]}
    require(len(physical)==len(config.document["physical_slots"]),
            "DUPLICATE_PHYSICAL_SLOT_ORDINAL")
    slot=config.document["respondents"].get("source_native_key_slot")
    require(partition_variable in physical.values(),"PARTITION_NOT_IN_PHYSICAL_SOURCE")
    roster=set()
    indexed={}
    cells=[]
    metadata_digest=None
    def live():
        require(source_current() is True,"SOURCE_NOT_CURRENT")
        return True
    for path,receipt in carriers:
        require(type(receipt) is CountryReceipt and receipt.country_key not in indexed
                and receipt.source_sha256==source_sha and receipt.source_rows==source_rows
                and receipt.country_variable==partition_variable and receipt.country_rows>0,
                "COUNTRY_RECEIPT_SCOPE_MISMATCH")
        if expected_census is not None:
            require(expected_census.get(receipt.country_key)==receipt.country_rows,
                    "INDEPENDENT_COUNTRY_CENSUS_MISMATCH")
        if metadata_digest is None:
            metadata_digest=receipt.metadata_digest
        require(receipt.metadata_digest==metadata_digest,"COUNTRY_SOURCE_METADATA_DIGEST_MISMATCH")
        with CountryReader(path,receipt,require_current=live) as reader:
            ordinals=tuple(reader.row_ordinals())
            require(reader.variables==physical,"COUNTRY_PHYSICAL_INVENTORY_MISMATCH")
            require(len(ordinals)==receipt.country_rows
                    and tuple(sorted(set(ordinals)))==ordinals
                    and not roster.intersection(ordinals),"COUNTRY_CENSUS_MISMATCH")
            roster.update(ordinals)
            if collect_native_keys and slot is not None:
                ordinal,name=slot["ordinal"],slot["name"]
                require(reader.variables[ordinal]==name,"NATIVE_KEY_SLOT_MISMATCH")
                for cols in reader.iter_columns(name):
                    cells.extend(cols[name].cells(ordinal,name))
        indexed[receipt.country_key]=(path,receipt,ordinals)
    require(roster==set(range(1,source_rows+1)) and
            (expected_census is None or set(indexed)==set(expected_census)),
            "INCOMPLETE_OR_OVERLAPPING_ORIGINAL_ROSTER")
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    return indexed,cells


def _retained_native_keys(config,key_cells,*,source_current):
    from rawlsing_next.pre553_r157_projection_adapter import row_native_keys_from_transport
    from rawlsing_next.pre553_source_backed_c11_facade import ExactPhysicalCellStream
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    keys=None
    if config.document["respondents"].get("source_native_key_slot") is not None:
        stream=ExactPhysicalCellStream(config.active_source_sha256,
                    config.active_row_count,lambda:iter(key_cells))
        keys=row_native_keys_from_transport(config,stream=stream)
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    return keys


def _project_retained_country_with_keys(config,selected,keys,*,source_current):
    from rawlsing_next.pre553_r157_projection_adapter import build_governed_c11_projection
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    path,receipt,ordinals=selected
    projection=build_governed_c11_projection(config,source_sha256=config.active_source_sha256,
        row_count=config.active_row_count,row_native_keys=keys,packed_routing=True,
        country_row_ordinals=ordinals)
    require(tuple(x.row_ordinal for x in projection.row_bindings)==ordinals
            and len(projection.respondents)==receipt.country_rows,
            "COUNTRY_PROJECTION_ROW_BINDING_MISMATCH")
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    return projection


def project_retained_country(config,selected,key_cells,*,source_current):
    keys=_retained_native_keys(config,key_cells,source_current=source_current)
    return _project_retained_country_with_keys(config,selected,keys,source_current=source_current)

def execute_country_phase(args, *, source_id, path, receipt, projection, source_current,
                          retention_binding_factory=None, retention_current=None):
    """One R3 logical construction/preparation/reopen body for bound source profiles."""
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader, prepare_country_release
    from rawlsing_next._pre553_country_preparation import CountryPreparationPin
    require(args.phase in ("project","construct","retention-binding","prepare","reopen"),"UNSUPPORTED_COUNTRY_PHASE")
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    if args.phase=="project":
        print("PROJECT_ONLY__NO_I02_RELEASE_OR_SCIENCE_CLAIM",flush=True)
        return
    if args.phase=="construct":
        # Existing public compact I02 path: source grant expressly authorizes
        # construction, but NOT durable rowwise artifacts or new inquiry.
        t=time.monotonic();cpu=time.process_time()
        def live():
            require(source_current() is True,"SOURCE_NOT_CURRENT")
            return True
        with CountryReader(path,receipt,require_current=live) as reader:
            repo,release=reader.native_repository(projection,current_authorities=projection.authority_snapshots)
            identity=reader._certified_identity
            require(identity is not None and repo.resolve_release_exact(identity.release_ref) is release,
                    "NO_EXACT_I02_RELEASE")
            reader.verify_full()
            live()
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
    preparation=args.private_output/f"{source_id}-country-{args.country}.headers.gz"
    require(args.private_output.resolve()!=args.pin_file.parent.resolve()
            and not args.pin_file.resolve().is_relative_to(args.private_output.resolve()),
            "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
    if args.phase in ("retention-binding","prepare","reopen"):
        if retention_binding_factory is not None:
            expected=retention_binding_factory(preparation,args.pin_file)
            if args.phase=="retention-binding":
                print(json.dumps({"phase":"UNISSUED_RETENTION_BINDING_REQUEST","binding":expected}),flush=True)
                return
            def retention_current():
                source_current()
                return check_retention(args.retention_decision,args.retention_decision_sha256,expected)
        require(args.phase!="retention-binding" and callable(retention_current),
                "INDEPENDENT_RETENTION_AUTHORITY_REQUIRED")
        require(retention_current() is True,"RETENTION_NOT_CURRENT")
        private_dir(args.private_output);private_dir(args.pin_file.parent)
        require(min(shutil.disk_usage(args.private_output).free,shutil.disk_usage(args.pin_file.parent).free)>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
        pin=None
        # Only an independently pinned batch plan may explicitly reuse
        # completed material. A new/single diagnostic still refuses overwrite.
        reuse_prepared=args.phase=="prepare" and getattr(args,"reuse_prepared",False)
        reopen_receipt_sha=getattr(args,"reopen_receipt_sha256",None)
        reuse_reopened=args.phase=="reopen" and reopen_receipt_sha is not None
        old_reopen=None
        if args.phase=="prepare" and not reuse_prepared:
            require(not preparation.exists() and not args.pin_file.exists()
                    and not (args.private_output/"prepare.receipt.json").exists(),
                    "UNRECEIPTED_OR_ALREADY_EXISTING_PREPARATION__NO_OVERWRITE")
        else:
            if args.phase=="reopen":
                if reuse_reopened:
                    old_reopen=checked_json(args.private_output/"reopen.receipt.json",reopen_receipt_sha)
                    require(type(old_reopen) is dict and old_reopen.get("phase")=="I02_REOPEN_EXECUTED__NO_INVESTIGATION",
                            "RETAINED_REOPEN_RECEIPT_SCHEMA_MISMATCH")
                else:
                    require(not (args.private_output/"reopen.receipt.json").exists(),"REOPEN_RECEIPT_ALREADY_EXISTS")
            require(args.pin_sha256 is not None and args.save_receipt_sha256 is not None,
                    "INDEPENDENT_HELD_PIN_AND_SAVE_RECEIPT_SHA_REQUIRED")
            old=checked_json(args.private_output/"prepare.receipt.json",args.save_receipt_sha256)
            pin=CountryPreparationPin(**checked_json(args.pin_file,args.pin_sha256))
            require(old.get("phase")=="I02_PREPARE_EXECUTED__NO_INVESTIGATION"
                    and old.get("country")==args.country
                    and old.get("physical_sha256")==receipt.sha256
                    and old.get("physical_bytes")==receipt.bytes
                    and old.get("pin_sha256")==args.pin_sha256
                    and old.get("pin_bytes")==args.pin_file.stat().st_size
                    and old.get("preparation_sha256")==pin.artifact_sha256
                    and old.get("preparation_bytes")==pin.artifact_bytes,
                    "PREPARATION_RECEIPT_PIN_BINDING_MISMATCH")
            if reuse_reopened:
                require(all(old_reopen.get(k)==old.get(k) for k in (
                    "country","physical_sha256","physical_bytes","preparation_sha256","preparation_bytes",
                    "pin_sha256","pin_bytes","routing_proof_present","release_identity"))
                    and old_reopen.get("investigation_executed") is False,
                    "RETAINED_REOPEN_RECEIPT_BINDING_MISMATCH")
        t=time.monotonic();cpu=time.process_time()
        identity,produced=prepare_country_release(path,receipt,projection,
            require_source_current=source_current,require_preparation_current=retention_current,
            preparation_path=preparation,preparation_pin=pin)
        require(retention_current() is True,"RETENTION_NOT_CURRENT")
        if args.phase=="prepare" and not reuse_prepared:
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
        require(retention_current() is True,"RETENTION_NOT_CURRENT")
        target=args.private_output/f"{args.phase}.receipt.json"
        if reuse_prepared or reuse_reopened:
            # The incumbent cold owner has just authenticated the same
            # physical/projection/ABI/sidecar closure. Never replace old proof.
            held=args.save_receipt_sha256 if reuse_prepared else reopen_receipt_sha
            require(digest(target)==held and digest(args.pin_file)==args.pin_sha256
                    and digest(args.private_output/"prepare.receipt.json")==args.save_receipt_sha256,
                    "RETAINED_CUSTODY_DRIFT_AFTER_REVALIDATION")
            if reuse_reopened:
                require(all(old_reopen.get(k)==summary[k] for k in (
                    "country","physical_sha256","physical_bytes","preparation_sha256","preparation_bytes",
                    "pin_sha256","pin_bytes","routing_proof_present","release_identity","investigation_executed")),
                    "RETAINED_REOPEN_EXACT_PARITY_FAILURE")
            summary["phase"]=("I02_PREPARE_REUSED__COLD_VERIFIED__NO_INVESTIGATION" if reuse_prepared
                else "I02_REOPEN_REEXECUTED__RETAINED_RECEIPT_CONSERVED__NO_INVESTIGATION")
            print(json.dumps({**summary,"retained_receipt_sha256":held,"new_receipt_written":False}),flush=True)
        else:
            save_new(target,summary)
            print(json.dumps({**summary,"receipt_sha256":digest(target)}),flush=True)
        return


def run_wvs_profile(args, repo):
    """Recover exact WVS v4 mapping and existing receipts; never issue permission."""
    from tools import pyat_src35_wvs7_local_c11 as wvs
    require(args.phase in ("preflight","project","construct","prepare","reopen"),
            "WVS_CONSTRUCTION_ONLY")
    require(all(x is not None for x in (args.source,args.decision,args.decision_sha256,
            args.mapping_derivation,args.physical_receipts_sha256,args.qualified_runtime_config)),
            "EXPLICIT_WVS_SOURCE_MAPPING_DECISION_AND_RECEIPT_PINS_REQUIRED")
    policy=dataclasses.replace(wvs.WVS7_POLICY,source_path=str(args.source),
        config_path=str(args.config),config_successor_path=str(args.qualified_runtime_config),
        mapping_derivation_path=str(args.mapping_derivation),decision_path=str(args.decision),
        codebook_path=str(args.codebook),default_private_output=str(args.physical_root),
        expected_head=args.expected_head,countries=(args.country,))
    paths=wvs.RunnerPaths.from_root(args.physical_root)
    ctx=wvs._load_context(policy,paths)
    def source_current():
        ctx.resolver.require_current()
        require(ctx.resolver.decision_sha256==args.decision_sha256,"EXTERNAL_WVS_DECISION_PIN_MISMATCH")
        return True
    def retention_current():
        source_current()
        ctx.resolver.require_preparation_current()
        require(ctx.resolver.decision_sha256==args.decision_sha256,"EXTERNAL_WVS_DECISION_PIN_MISMATCH")
        return True
    source_current()
    entries=wvs._receipt_entries(paths,policy,expected_sha256=args.physical_receipts_sha256)
    wvs._assert_no_unreceipted_artifacts(paths,entries)
    selected_keys=wvs._selected_keys(ctx,entries)
    require(len(selected_keys)==1,"EXACT_ONE_COUNTRY_REQUIRED")
    carriers,cells=authenticate_carrier_roster(ctx.config,
        ((paths.root/e["path"],e["receipt"]) for e in entries.values()),
        partition_variable=policy.country_variable,source_current=source_current,
        collect_native_keys=args.phase!="preflight")
    path,receipt,ordinals=carriers[selected_keys[0]]
    print(json.dumps({"phase":"PHYSICAL_PREFLIGHT","source":policy.source_id,
        "countries":len(carriers),"rows":sum(x[1].country_rows for x in carriers.values()),
        "original_source_decoded":False}),flush=True)
    if args.phase=="preflight":
        return
    projection=project_retained_country(ctx.config,carriers[selected_keys[0]],cells,
                                        source_current=source_current)
    del cells
    if args.phase in ("prepare","reopen"):
        require(args.private_output is not None and args.pin_file is not None,
                "EXPLICIT_NEW_WVS_PREPARATION_AND_CUSTODY_REQUIRED")
        for target in (args.private_output,args.pin_file):
            require(not target.resolve().is_relative_to(paths.root.resolve()) and
                    not target.resolve().is_relative_to(repo.resolve()),
                    "WVS_PREPARATION_MUST_BE_OUTSIDE_EXISTING_ESTATE_AND_REPOSITORY")
    return execute_country_phase(args,source_id=policy.source_id,
        path=path,receipt=receipt,projection=projection,
        source_current=source_current,retention_current=retention_current)


# Addition to tools/pyat_src04_original_preparation.py.
# Existing externally pinned profile and source-current provider remain the
# authority boundary. This helper does not issue any permission.
_EFFECTIVE_OD_PROFILE_KEYS = frozenset({
    'effective_od_path','effective_od_file_sha256',
    'effective_od_parent_path','effective_od_parent_file_sha256',
})


def verify_bound_effective_od(profile, config):
    """One wave-level check before native projection, not per respondent.

    Historical profiles remain usable at their historical grade. A profile
    with S3 inheritance or explicitly declared effective-OD inputs cannot
    silently fall back to legacy semantic construction. Physical preflight
    is unaffected by the caller's existing phase gate.
    """
    from rawlsing_next.pre553_source_mapping_metadata import (
        canonical_sha256, verify_effective_od_local_binding, verify_received_od_projection)
    doc=config.document
    markers={x['kind'] for x in doc['evidence']['pinned_inputs']}
    inherited=any('inherited_OD_references' in q.get('item_evidence',{}).get('source_native_documentary',{})
                  for q in doc['questions'])
    declared=set(profile)&_EFFECTIVE_OD_PROFILE_KEYS
    if not (declared or inherited or doc['evidence'].get('received_od') is not None or markers & {'GOLDENMOP_S1_R3_RECEIPT','RECEIVED_OD_EFFECTIVE_READER','RECEIVED_OD_COMPILED_PLAN'}):
        return None  # existing historical scope, no new H1/H2 accreditation
    require(declared==_EFFECTIVE_OD_PROFILE_KEYS,'BOUND_EFFECTIVE_OD_REQUIRED')
    # Both byte pins belong to the profile already independently selected and
    # bound by the incumbent construction provider. The caller's current
    # profile/config selection remains required; these hashes are not grants.
    for key in ('effective_od_path','effective_od_parent_path'):
        path=Path(profile[key])
        require(path.is_absolute() and path.is_file() and not path.is_symlink(),
                'BOUND_EFFECTIVE_OD_INPUT_PATH_REQUIRED')
    extraction=checked_json(Path(profile['effective_od_path']), profile['effective_od_file_sha256'])
    parent=checked_json(Path(profile['effective_od_parent_path']),profile['effective_od_parent_file_sha256'])
    verify_received_od_projection(doc)
    require(doc['evidence']['received_od']['input_sha256']==profile['effective_od_file_sha256'],'BOUND_EFFECTIVE_OD_COMPILED_INPUT_MISMATCH')
    return verify_effective_od_local_binding(doc, extraction,
        expected_extraction_sha256=canonical_sha256(extraction),
        expected_config_sha256=profile['qualified_config_canonical_sha256'],
        expected_source_sha256=config.active_source_sha256,
        parent_document=parent,expected_parent_sha256=canonical_sha256(parent))


def load_bound_profile(path,expected):
    """Load the data-only construction inputs, never a source permission."""
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig,canonical_config_hash
    from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt
    require(path is not None and expected is not None,"INDEPENDENT_PROFILE_PIN_REQUIRED")
    profile=checked_json(path,expected)
    required={"schema","source_id","qualified_config_path","qualified_config_file_sha256",
              "qualified_config_canonical_sha256","receipt_index_path","receipt_index_sha256",
              "carrier_directory","partition_variable"}
    require(type(profile) is dict and set(profile) in (required, required | _EFFECTIVE_OD_PROFILE_KEYS) and
            profile["schema"]=="GOLDDUST_BOUND_SOURCE_INPUTS@1",
            "BOUND_SOURCE_PROFILE_SCHEMA_MISMATCH")
    for field in profile:
        require(type(profile[field]) is str and bool(profile[field].strip()),
                "BOUND_PROFILE_FIELD_MISSING")
    config_path=Path(profile["qualified_config_path"])
    receipt_path=Path(profile["receipt_index_path"])
    # Do not hash one configuration read then parse another.
    config=SourceConfig(checked_json(config_path,profile["qualified_config_file_sha256"]),path=config_path)
    require(Path(profile["source_id"]).name==profile["source_id"]
            and profile["source_id"] not in (".","..")
            and "/" not in profile["source_id"] and "\\" not in profile["source_id"],
            "BOUND_SOURCE_ID_NOT_SAFE_FILENAME_TOKEN")
    require(config.source_id==profile["source_id"] and config.identity_class=="ORIGINAL_SOURCE"
            and canonical_config_hash(config)==profile["qualified_config_canonical_sha256"],
            "BOUND_CONFIG_CANONICAL_OR_SOURCE_MISMATCH")
    rows=checked_json(receipt_path,profile["receipt_index_sha256"])
    require(type(rows) is dict and type(rows.get("receipts")) is list,
            "BOUND_RECEIPT_INDEX_SCHEMA_MISMATCH")
    root=Path(profile["carrier_directory"]).resolve()
    require(root.is_dir(),"BOUND_CARRIER_DIRECTORY_REQUIRED")
    pairs=[]
    filenames=set()
    for item in rows["receipts"]:
        require(type(item) is dict and set(item)=={"path","receipt"},
                "BOUND_RECEIPT_ENTRY_SCHEMA_MISMATCH")
        name=Path(item["path"]).name
        target=root/name
        require(name and name not in filenames and target.is_file() and
                not target.is_symlink() and target.resolve().parent==root,
                "BOUND_CARRIER_PATH_MISMATCH")
        filenames.add(name)
        pairs.append((target,CountryReceipt(**item["receipt"])))
    return profile,config,pairs


def load_bound_partition_plan(args):
    """Independently pinned invocation inputs, not an issuer or status register.

    A prepare/reopen plan may select one or many exact retained partitions.
    Each partition owns its distinct preparation directory and independent
    pin destination. Reopen requires independently held per-partition digests.
    Completed partitions may be explicitly reused only with independently
    held preparation pins/receipts and actual cold verification. An existing
    reopen receipt additionally needs its independently held digest.
    No automatic reuse or discovery of unreceipted output.
    """
    require(args.partition_plan is not None and args.partition_plan_sha256 is not None
            and args.partition_key is None,"EXACT_PARTITION_PLAN_PIN_REQUIRED")
    require(args.phase in ("prepare","reopen"),"BOUND_PLAN_PREPARE_REOPEN_ONLY")
    require(all(getattr(args,name) is None for name in
                ("private_output","pin_file","pin_sha256","save_receipt_sha256")),
            "AMBIGUOUS_SINGLE_AND_BATCH_CUSTODY")
    plan=checked_json(args.partition_plan,args.partition_plan_sha256)
    require(type(plan) is dict and set(plan)=={"schema","profile_sha256","phase","partitions"}
            and plan["schema"]=="GOLDDUST_BOUND_PARTITION_PLAN@1"
            and plan["profile_sha256"]==args.profile_sha256 and plan["phase"]==args.phase
            and type(plan["partitions"]) is list and bool(plan["partitions"]),
            "BOUND_PARTITION_PLAN_SCOPE_MISMATCH")
    fields={"partition_key","private_output","pin_file","pin_sha256","save_receipt_sha256"}
    keys=set()
    outputs=[]
    pins=[]
    entries=[]
    def sha(value):
        return type(value) is str and len(value)==64 and all(x in "0123456789abcdef" for x in value)
    for item in plan["partitions"]:
        require(type(item) is dict and (set(item)==fields
                    or (args.phase=="reopen" and set(item)==fields|{"reopen_receipt_sha256"}))
                and all(type(item[x]) is str and bool(item[x]) for x in
                        ("partition_key","private_output","pin_file")),
                "BOUND_PARTITION_PLAN_ENTRY_MISMATCH")
        key=item["partition_key"]
        output=Path(item["private_output"])
        pin=Path(item["pin_file"])
        require(key not in keys and output.is_absolute() and pin.is_absolute(),
                "DUPLICATE_OR_INVALID_BOUND_PARTITION_PLAN_ENTRY")
        keys.add(key)
        if args.phase=="reopen":
            require(sha(item["pin_sha256"]) and sha(item["save_receipt_sha256"]),
                    "INDEPENDENT_HELD_PIN_AND_SAVE_RECEIPT_SHA_REQUIRED")
        else:
            require((item["pin_sha256"] is None and item["save_receipt_sha256"] is None)
                    or (sha(item["pin_sha256"]) and sha(item["save_receipt_sha256"])),
                    "EXACT_PAIRED_RETAINED_PREPARATION_PINS_REQUIRED")
        if "reopen_receipt_sha256" in item:
            require(sha(item["reopen_receipt_sha256"]),"EXACT_RETAINED_REOPEN_RECEIPT_PIN_REQUIRED")
        resolved_output=output.resolve();resolved_pin=pin.resolve()
        require(all(not resolved_pin.is_relative_to(other)
                    and not other.is_relative_to(resolved_pin) for other in pins)
                and all(not resolved_output.is_relative_to(other)
                        and not other.is_relative_to(resolved_output) for other in outputs),
                "OVERLAPPING_BOUND_PARTITION_CUSTODY")
        outputs.append(resolved_output);pins.append(resolved_pin)
        entries.append(argparse.Namespace(**(vars(args)|item|
                    {"private_output":output,"pin_file":pin,
                     "reuse_prepared":args.phase=="prepare" and item["pin_sha256"] is not None})))
    require(all(not pin.is_relative_to(output) and not output.is_relative_to(pin)
                for pin in pins for output in outputs),
            "OVERLAPPING_BOUND_PARTITION_CUSTODY")
    return entries



def inspect_bound_inputs(profile_path, profile_sha256, plan_path, plan_sha256, *, phase="prepare"):
    """Actual incumbent parsers, metadata-only whole-wave preparation check.

    Does not authenticate physical bytes, read respondent cells, execute a
    provider, authorize retention or select an operational closure.
    """
    profile, config, pairs = load_bound_profile(Path(profile_path), profile_sha256)
    verify_bound_effective_od(profile,config)
    args=argparse.Namespace(phase=phase,profile_file=Path(profile_path),
        profile_sha256=profile_sha256,partition_plan=Path(plan_path),
        partition_plan_sha256=plan_sha256,partition_key=None,private_output=None,
        pin_file=None,pin_sha256=None,save_receipt_sha256=None)
    entries=load_bound_partition_plan(args)
    receipts={receipt.country_key:receipt for _,receipt in pairs}
    require(len(receipts)==len(pairs) and {e.partition_key for e in entries}==set(receipts),
            "WHOLE_WAVE_PLAN_DOES_NOT_COVER_RECEIPT_INDEX")
    require(all(r.source_sha256==config.active_source_sha256
                and r.source_rows==config.active_row_count
                and r.country_variable==profile["partition_variable"] for r in receipts.values())
            and sum(r.country_rows for r in receipts.values())==config.active_row_count,
            "BOUND_RECEIPT_INDEX_DECLARED_SCOPE_MISMATCH")
    require(len({r.metadata_digest for r in receipts.values()})==1,
            "COUNTRY_SOURCE_METADATA_DIGEST_MISMATCH")
    # Check protected input aliases even before an authority adapter is selected.
    protected=(Path(profile["carrier_directory"]).resolve(),
               Path(profile["qualified_config_path"]).resolve(),
               Path(profile["receipt_index_path"]).resolve(),Path(profile_path).resolve(),
               Path(plan_path).resolve(),Path(__file__).resolve().parents[1])
    protected += tuple(Path(profile[k]).resolve() for k in ('effective_od_path','effective_od_parent_path') if k in profile)
    for e in entries:
        for target in (e.private_output,e.pin_file):
            q=target.resolve()
            require(not target.is_symlink() and all(not q.is_relative_to(p)
                        and not p.is_relative_to(q) for p in protected),
                    "PRIVATE_PREPARATION_MUST_NOT_REPLACE_EXISTING_INPUTS")
        require(e.private_output.resolve()!=e.pin_file.parent.resolve(),
                "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
    return {"product":"GOLDDUST","status":"BOUND_INPUT_METADATA_CONFORMS",
            "source_id":config.source_id,"source_sha256":config.active_source_sha256,
            "config_canonical_sha256":profile["qualified_config_canonical_sha256"],
            "profile_sha256":profile_sha256,"partition_plan_sha256":plan_sha256,
            "phase":phase,"partitions":len(entries),"rows":config.active_row_count,
            "physical_slots":len(config.document["physical_slots"]),
            "response_slots":len(config.document["response_slots"]),
            "coordinate_slots":len(config.document["coordinate_slots"]),
            "weight_slots":len(config.document["weight_slots"]),
            "source_bodies_read":False,"physical_bytes_authenticated":False,
            "authority_current":False,"production_certified":False}



def materialize_owner_plan(root,kind,document,*,current_owner):
    """Owner-selected deterministic private input metadata, never a grant/pin issuer."""
    require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    require(kind in ("profile","prepare","reopen"),"INVALID_DERIVED_OWNER_PLAN_KIND")
    root=Path(root)
    repo=Path(__file__).resolve().parents[1]
    require(root.is_absolute() and not root.resolve().is_relative_to(repo)
            and not repo.is_relative_to(root.resolve()),"OWNER_PLAN_DIRECTORY_MUST_BE_PRIVATE")
    private_dir(root)
    # save_new uses this exact serializer; repeat invocation reuses immutable bytes.
    raw=(json.dumps(document,sort_keys=True,allow_nan=False)+"\n").encode("utf8")
    sha=hashlib.sha256(raw).hexdigest()
    path=root/f"{kind}-{sha}.json"
    if not path.exists():
        try:
            save_new(path,document)
        except FileExistsError:
            pass  # concurrent publication of identical content, checked below
    require(not path.is_symlink() and path.is_file()
            and path.read_bytes()==raw,"DERIVED_OWNER_PLAN_BYTES_DRIFT")
    require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    return path,sha


def resolve_owner_bound_phase(*, selection, current_owner, held_sha256,
                              materialize_derived, profile_path=None, profile_sha256=None,
                              prepare_plan_path=None, prepare_plan_sha256=None,
                              physical_plan_path=None, physical_plan_sha256=None,
                              preparation_root=None, pin_root=None):
    """Common phase-plan assembly for the EXISTING selected owner provider.

    Call only inside the independently pinned provider's
    resolve_golddust_phase entrypoint. The owner supplies:
      current_owner() -> exact True for the current selected scope;
      held_sha256(path) -> independently held digest, or None;
      materialize_derived(kind, document) -> (absolute private Path, exact SHA).
    The latter publishes only DERIVED input metadata under owner custody,
    never source/retention permission or a producer pin. Native authentication
    remains mandatory. No local digest is promoted to independently held status.
    Neither callback is an authority implementation supplied by this helper.

    Retained mode reuses the existing pinned profile and initial prepare plan,
    including their exact destinations. Fresh physical mode reuses the pinned
    physical plan and derives the profile/partition destinations only after
    the independent owner has held the physical receipt-index digest.
    """
    def live():
        require(callable(current_owner) and current_owner() is True,
                "GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    def held(path):
        live()
        value=held_sha256(path)
        require(value is None or (type(value) is str and len(value)==64
                    and all(c in "0123456789abcdef" for c in value)),
                "INVALID_INDEPENDENT_CUSTODY_DIGEST")
        if value is not None:
            require(path.is_file() and not path.is_symlink() and digest(path)==value,
                    "INDEPENDENT_CUSTODY_FILE_PIN_MISMATCH")
        return value
    def derived(kind,doc):
        live()
        path,sha=materialize_derived(kind,doc)
        path=Path(path)
        require(path.is_absolute() and not path.is_symlink()
                and checked_json(path,sha)==doc,"DERIVED_OWNER_PLAN_PIN_MISMATCH")
        # No derived plan may be put into existing source or native artifact roots.
        live()
        return str(path),sha
    live()
    closure=selection["closure"]
    identity=closure["bound_identity"]
    phases=closure["phases"]
    require(closure.get("execution_protocol")=="GOLDDUST_PHASED_OWNER_DISPATCH@1",
            "GOLDDUST_PHASED_PROTOCOL_NOT_SELECTED")
    require(callable(held_sha256) and callable(materialize_derived),
            "INDEPENDENT_CUSTODY_CALLBACKS_REQUIRED")
    fresh=physical_plan_path is not None
    if fresh:
        require(profile_path is None and prepare_plan_path is None
                and "build-physical" in phases and preparation_root is not None
                and pin_root is not None,"AMBIGUOUS_FRESH_AND_RETAINED_OWNER_INPUTS")
        pp=Path(physical_plan_path)
        physical=checked_json(pp,physical_plan_sha256)
        require(pp.is_absolute() and physical.get("schema")=="GOLDDUST_BOUND_PHYSICAL_INPUTS@1"
                and all(physical.get(k)==v for k,v in identity.items()),
                "OWNER_PHYSICAL_PLAN_SELECTION_MISMATCH")
        index=Path(physical["receipt_directory"])/"country_receipts.json"
        index_pin=held(index)
        if index_pin is None:
            # Only the existing native builder can authenticate/resume a
            # partial physical estate. It requires a separately pinned
            # retained-index input and fresh receipt directory.
            require(not index.exists(),"PHYSICAL_INDEX_AWAITING_INDEPENDENT_CUSTODY")
            return {"phase":"build-physical","inputs":{"physical_plan":str(pp),
                     "physical_plan_sha256":physical_plan_sha256},"holds":[]}
        profile={k:physical[k] for k in ("source_id","qualified_config_path",
                    "qualified_config_file_sha256","qualified_config_canonical_sha256",
                    "partition_variable","carrier_directory")}
        profile.update(schema="GOLDDUST_BOUND_SOURCE_INPUTS@1",receipt_index_path=str(index),
                       receipt_index_sha256=index_pin)
        # Evidence is selected in the independently pinned physical input,
        # never reconstructed from the candidate config's own declarations.
        od_keys=set(physical)&_EFFECTIVE_OD_PROFILE_KEYS
        require(not od_keys or od_keys==_EFFECTIVE_OD_PROFILE_KEYS,'BOUND_EFFECTIVE_OD_REQUIRED')
        profile.update({k:physical[k] for k in od_keys})
        profile_path,profile_sha256=derived("profile",profile)
        profile,config,pairs=load_bound_profile(Path(profile_path),profile_sha256)
        verify_bound_effective_od(profile,config)
        outroot,pinroot=Path(preparation_root),Path(pin_root)
        require(outroot.is_absolute() and pinroot.is_absolute()
                and not outroot.resolve().is_relative_to(pinroot.resolve())
                and not pinroot.resolve().is_relative_to(outroot.resolve()),
                "INDEPENDENT_PREPARATION_ROOTS_REQUIRED")
        destinations=[{"partition_key":r.country_key,
                       "private_output":str(outroot/hashlib.sha256(r.country_key.encode("utf8")).hexdigest()),
                       "pin_file":str(pinroot/(hashlib.sha256(r.country_key.encode("utf8")).hexdigest()+".json"))}
                      for _,r in pairs]
    else:
        require(profile_path is not None and prepare_plan_path is not None,
                "OWNER_RETAINED_PROFILE_AND_PREPARE_PLAN_REQUIRED")
        profile,config,pairs=load_bound_profile(Path(profile_path),profile_sha256)
        # The exact initial prepared-wave plan is conserved, not replaced by
        # a new destination convention. Check its full roster and custody.
        inspect_bound_inputs(profile_path,profile_sha256,prepare_plan_path,prepare_plan_sha256)
        original=checked_json(Path(prepare_plan_path),prepare_plan_sha256)
        destinations=[{k:e[k] for k in ("partition_key","private_output","pin_file")}
                      for e in original["partitions"]]
    require(all(profile.get(k)==v for k,v in identity.items()),"OWNER_PROFILE_SELECTION_MISMATCH")
    entries=[]
    for e in destinations:
        out,pin=Path(e["private_output"]),Path(e["pin_file"])
        key=e["partition_key"]
        country=hashlib.sha256(key.encode("utf8")).hexdigest()
        header=out/f"{profile['source_id']}-country-{country}.headers.gz"
        receipt=out/"prepare.receipt.json"
        reopen=out/"reopen.receipt.json"
        psha,rsha=held(pin),held(receipt)
        if psha is None and rsha is None:
            require(not any(p.exists() or p.is_symlink() for p in (header,pin,receipt,reopen)),
                    "UNRECEIPTED_PREPARATION_AWAITING_OWNER_CUSTODY")
            entries.append(e|{"pin_sha256":None,"save_receipt_sha256":None})
            continue
        require(psha is not None and rsha is not None and header.is_file()
                and not header.is_symlink(),"INCOMPLETE_INDEPENDENT_PREPARATION_CUSTODY")
        # The native cold owner checks the full release/ABI/physical binding.
        # Here we only choose a phase from independent receipt presence.
        entry=e|{"pin_sha256":psha,"save_receipt_sha256":rsha}
        osha=held(reopen)
        require(osha is not None or not (reopen.exists() or reopen.is_symlink()),
                "UNRECEIPTED_REOPEN_AWAITING_OWNER_CUSTODY")
        if osha is not None:
            entry["reopen_receipt_sha256"]=osha
        entries.append(entry)
    phase="reopen" if all(e["pin_sha256"] is not None for e in entries) else "prepare"
    require(phase in phases,"OWNER_NEXT_PHASE_OUTSIDE_SELECTION")
    # A prepare recovery plan preserves old preparation pins; reopen receipt
    # pins only belong to reopen, not the prepare-plan schema.
    if phase=="prepare":
        require(not any("reopen_receipt_sha256" in e for e in entries),
                "OWNER_MIXED_PREPARE_AND_REOPEN_LIFECYCLE_REQUIRES_RECONCILIATION")
    doc={"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1","profile_sha256":profile_sha256,
         "phase":phase,"partitions":entries}
    plan_path,plan_sha=derived(phase,doc)
    inspect_bound_inputs(profile_path,profile_sha256,plan_path,plan_sha,phase=phase)
    live()
    return {"phase":phase,"inputs":{"profile_file":str(profile_path),"profile_sha256":profile_sha256,
                "partition_plan":plan_path,"partition_plan_sha256":plan_sha},"holds":[]}



def _owner_digest_record(root,path,*,current_owner):
    require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    root,path=Path(root),Path(path)
    repo=Path(__file__).resolve().parents[1]
    require(root.is_absolute() and path.is_absolute() and not path.is_symlink()
            and not root.resolve().is_relative_to(repo) and not repo.is_relative_to(root.resolve())
            and not path.resolve().is_relative_to(root.resolve())
            and not root.resolve().is_relative_to(path.resolve()),
            "INDEPENDENT_OWNER_DIGEST_CUSTODY_REQUIRED")
    private_dir(root)
    return root/(hashlib.sha256(str(path).encode("utf8")).hexdigest()+".sha256")


def read_owner_held_digest(root,path,*,current_owner):
    """Read an owner-held digest, never substitute a digest of the target."""
    record=_owner_digest_record(root,path,current_owner=current_owner)
    if not record.exists():
        require(not record.is_symlink(),"OWNER_DIGEST_RECORD_SYMLINK_REFUSED")
        return None
    require(record.is_file() and not record.is_symlink()
            and record.stat().st_uid==os.getuid() and not record.stat().st_mode&0o077,
            "PRIVATE_OWNER_DIGEST_RECORD_REQUIRED")
    raw=record.read_text(encoding="utf8")
    sha=raw[:64]
    require(raw==sha+"  "+str(Path(path))+"\n" and len(sha)==64
            and all(c in "0123456789abcdef" for c in sha),"OWNER_DIGEST_RECORD_BINDING_MISMATCH")
    require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    return sha


def hold_owner_digest(root,path,sha,*,current_owner):
    """Immutable private SHA256 receipt; only an independently selected custodian calls."""
    path=Path(path)
    record=_owner_digest_record(root,path,current_owner=current_owner)
    require(type(sha) is str and len(sha)==64 and all(c in "0123456789abcdef" for c in sha)
            and path.is_file() and not path.is_symlink() and digest(path)==sha,
            "OWNER_INTAKE_FILE_PIN_MISMATCH")
    old=read_owner_held_digest(root,path,current_owner=current_owner)
    if old is not None:
        require(old==sha,"OWNER_HELD_DIGEST_REPLACEMENT_REFUSED")
        return sha
    # Same immutable no-replacement publication used by incumbent save_new.
    import tempfile
    fd,tmp=tempfile.mkstemp(prefix=".owner-pin-",dir=record.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf8") as f:
            f.write(sha+"  "+str(path)+"\n");f.flush();os.fsync(f.fileno())
        require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
        try:os.link(tmp,record)
        except FileExistsError:pass
    finally:
        Path(tmp).unlink(missing_ok=True)
    require(read_owner_held_digest(root,path,current_owner=current_owner)==sha,
            "OWNER_HELD_DIGEST_REPLACEMENT_REFUSED")
    return sha


def receive_owner_completed_phase(*,selection,phase,inputs,observed,current_owner,hold_digest):
    """Receive completed native phase receipts under a PRESELECTED owner custodian.

    Not an issuer, nor an adoption of arbitrary files. The universal operator
    invokes the exact selected provider in a distinct process only after a
    successful native worker return. The owner adapter still authenticates its
    current scope and explicitly supplies the independent hold operation.
    Header bodies are not scanned a second time here: their pinned digest and
    extent are checked by the native cold owner on reopening.
    """
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig,canonical_config_hash
    from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt
    from rawlsing_next._pre553_country_preparation import CountryPreparationPin
    closure=selection["closure"]
    require(closure.get("automatic_receipt_intake") is True
            and phase in closure["phases"] and current_owner() is True,
            "OWNER_AUTOMATIC_RECEIPT_INTAKE_NOT_SELECTED_OR_CURRENT")
    require(type(observed) is dict and bool(observed),"NATIVE_COMPLETED_PHASE_OBSERVATIONS_REQUIRED")
    expected={}
    def observe(path):
        require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
        path=Path(path)
        sha=observed.get(str(path))
        require(type(sha) is str and path.is_absolute() and path.is_file()
                and not path.is_symlink() and digest(path)==sha,
                "OWNER_PHASE_OBSERVED_PIN_MISMATCH")
        expected[str(path)]=sha
        return checked_json(path,sha),sha
    if phase=="build-physical":
        physical=checked_json(Path(inputs["physical_plan"]),inputs["physical_plan_sha256"])
        require(all(physical.get(k)==v for k,v in closure["bound_identity"].items()),
                "OWNER_PHYSICAL_PLAN_SELECTION_MISMATCH")
        cp=Path(physical["qualified_config_path"])
        cfg=SourceConfig(checked_json(cp,physical["qualified_config_file_sha256"]),path=cp)
        require(canonical_config_hash(cfg)==physical["qualified_config_canonical_sha256"],
                "OWNER_PHYSICAL_CONFIG_PIN_MISMATCH")
        index=Path(physical["receipt_directory"])/"country_receipts.json"
        doc,_=observe(index)
        rows=doc["receipts"]
        seen=set();total=0
        for row in rows:
            r=CountryReceipt(**row["receipt"])
            name="country-"+hashlib.sha256(r.country_key.encode("ascii")).hexdigest()+".sqlite"
            p=Path(physical["carrier_directory"])/name
            require(r.country_key not in seen and Path(row["path"]).name==name
                    and r.source_sha256==cfg.active_source_sha256 and r.source_rows==cfg.active_row_count
                    and r.country_variable==physical["partition_variable"]
                    and p.is_file() and not p.is_symlink() and p.stat().st_size==r.bytes,
                    "OWNER_PHYSICAL_RECEIPT_SCOPE_MISMATCH")
            seen.add(r.country_key);total+=r.country_rows
        require(total==cfg.active_row_count and bool(seen),"OWNER_PHYSICAL_RECEIPT_ROSTER_INCOMPLETE")
    else:
        require(phase in ("prepare","reopen"),"OWNER_PHASE_NOT_SUPPORTED")
        profile,cfg,pairs=load_bound_profile(Path(inputs["profile_file"]),inputs["profile_sha256"])
        require(all(profile.get(k)==v for k,v in closure["bound_identity"].items()),
                "OWNER_PROFILE_SELECTION_MISMATCH")
        inspect_bound_inputs(inputs["profile_file"],inputs["profile_sha256"],
                             inputs["partition_plan"],inputs["partition_plan_sha256"],phase=phase)
        plan=checked_json(Path(inputs["partition_plan"]),inputs["partition_plan_sha256"])
        receipts={r.country_key:r for _,r in pairs}
        for e in plan["partitions"]:
            key=e["partition_key"];physical=receipts[key]
            out=Path(e["private_output"]);pinpath=Path(e["pin_file"])
            pdoc,psha=observe(pinpath)
            pin=CountryPreparationPin(**pdoc)
            old,rsha=observe(out/"prepare.receipt.json")
            country=hashlib.sha256(key.encode("utf8")).hexdigest()
            header=out/f"{cfg.source_id}-country-{country}.headers.gz"
            require(old.get("phase")=="I02_PREPARE_EXECUTED__NO_INVESTIGATION"
                    and old.get("country")==country and old.get("physical_sha256")==physical.sha256
                    and old.get("physical_bytes")==physical.bytes and old.get("pin_sha256")==psha
                    and old.get("pin_bytes")==pinpath.stat().st_size
                    and old.get("preparation_sha256")==pin.artifact_sha256
                    and old.get("preparation_bytes")==pin.artifact_bytes
                    and old.get("investigation_executed") is False
                    and header.is_file() and not header.is_symlink()
                    and header.stat().st_size==pin.artifact_bytes,
                    "OWNER_COMPLETED_PREPARATION_RECEIPT_BINDING_MISMATCH")
            if e["pin_sha256"] is not None:
                require((psha,rsha)==(e["pin_sha256"],e["save_receipt_sha256"]),
                        "OWNER_RETAINED_PREPARATION_PIN_DRIFT")
            else:
                require(old.get("code_head")==closure["implementation_sha"],
                        "OWNER_NEW_PREPARATION_HEAD_MISMATCH")
            if phase=="reopen":
                new,nsha=observe(out/"reopen.receipt.json")
                require(new.get("phase")=="I02_REOPEN_EXECUTED__NO_INVESTIGATION"
                        and all(new.get(k)==old.get(k) for k in ("country","physical_sha256",
                        "physical_bytes","preparation_sha256","preparation_bytes","pin_sha256",
                        "pin_bytes","routing_proof_present","release_identity","investigation_executed")),
                        "OWNER_COMPLETED_REOPEN_RECEIPT_BINDING_MISMATCH")
                if e.get("reopen_receipt_sha256") is not None:
                    require(nsha==e["reopen_receipt_sha256"],"OWNER_RETAINED_REOPEN_PIN_DRIFT")
                else:
                    require(new.get("code_head")==closure["implementation_sha"],
                            "OWNER_NEW_REOPEN_HEAD_MISMATCH")
    require(expected==observed,"OWNER_PHASE_OBSERVATION_ROSTER_MISMATCH")
    # First validate every receipt; then hold only the exact observed roster.
    # The actual custodian owns its private storage and currentness.
    for path,sha in sorted(expected.items()):
        require(current_owner() is True and hold_digest(Path(path),sha)==sha,
                "INDEPENDENT_OWNER_DIGEST_INTAKE_REFUSED")
    require(current_owner() is True,"GOLDDUST_OWNER_CUSTODY_NOT_CURRENT")
    return {"received":len(expected),"phase":phase,"holds":[]}


def validate_bound_custody(entries,profile,repo,args):
    """Reject structural custody conflicts for ALL plan entries before reads/writes.

    Not a transaction across partitions: live authority and resource failures
    can still interrupt a plan after independently receipted completions.
    """
    if args.phase not in ("prepare","reopen"):
        return
    protected=(repo.resolve(),Path(profile["carrier_directory"]).resolve(),
               Path(profile["qualified_config_path"]).resolve(),
               Path(profile["receipt_index_path"]).resolve(),
               args.profile_file.resolve(),args.construction_provider.resolve())
    protected += tuple(Path(profile[k]).resolve() for k in ('effective_od_path','effective_od_parent_path') if k in profile)
    if getattr(args,"partition_plan",None) is not None:
        protected+= (args.partition_plan.resolve(),)
    for entry in entries:
        require(entry.private_output is not None and entry.pin_file is not None,
                "INDEPENDENT_PREPARATION_RETENTION_REQUIRED")
        output=entry.private_output.resolve()
        pin=entry.pin_file.resolve()
        require(output!=pin.parent and not pin.is_relative_to(output)
                and not output.is_relative_to(pin),
                "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
        for target in (output,pin):
            require(all(not target.is_relative_to(root) and not root.is_relative_to(target)
                        for root in protected),
                    "PRIVATE_PREPARATION_MUST_NOT_REPLACE_EXISTING_INPUTS")
        require(not entry.private_output.is_symlink() and not entry.pin_file.is_symlink(),
                "BOUND_CUSTODY_SYMLINK_REFUSED")


def run_bound_profile(args,repo):
    """One retained-carrier dispatcher for a single partition or pinned wave plan.

    The independently pinned construction authority adapter is a trust boundary,
    not a profile compiler or issuer. It must bind the actual profile/config
    identity and return independently current source and preparation checks.
    One adapter can service any number of waves sharing an authority contract.
    """
    require(args.phase in ("preflight","project","construct","prepare","reopen"),
            "BOUND_PROFILE_CONSTRUCTION_ONLY")
    plan_path=getattr(args,"partition_plan",None)
    plan_sha=getattr(args,"partition_plan_sha256",None)
    require((plan_path is None)==(plan_sha is None),"EXACT_PARTITION_PLAN_PIN_REQUIRED")
    if getattr(args,"require_whole_wave",False):
        require(plan_path is not None and args.phase in ("prepare","reopen"),
                "WHOLE_WAVE_REQUIRES_PINNED_BATCH_PLAN")
    if plan_path is None:
        require(args.partition_key is not None,"EXACT_TYPED_PARTITION_KEY_REQUIRED")
        entries=[args]
    else:
        entries=load_bound_partition_plan(args)
    profile,config,pairs=load_bound_profile(args.profile_file,args.profile_sha256)
    require(args.construction_provider is not None and args.construction_provider_sha256 is not None,
            "INDEPENDENT_CONSTRUCTION_PROVIDER_REQUIRED")
    validate_bound_custody(entries,profile,repo,args)
    provider=load_provider(args.construction_provider,args.construction_provider_sha256,
                           entrypoint="bind_construction")
    source_current,bind_retention=provider.bind_construction(profile=profile,
        profile_sha256=args.profile_sha256,config=config)
    require(callable(source_current) and source_current() is True,
            "BOUND_SOURCE_AUTHORITY_NOT_CURRENT")
    if args.phase!="preflight":
        verify_bound_effective_od(profile,config)
    carriers,cells=authenticate_carrier_roster(config,pairs,
        partition_variable=profile["partition_variable"],source_current=source_current,
        collect_native_keys=args.phase!="preflight")
    require(all(entry.partition_key in carriers for entry in entries),
            "EXACT_TYPED_PARTITION_NOT_RECEIPTED")
    if getattr(args,"require_whole_wave",False):
        require({entry.partition_key for entry in entries}==set(carriers),
                "WHOLE_WAVE_PLAN_DOES_NOT_COVER_AUTHENTICATED_ROSTER")
    if args.phase=="preflight":
        print(json.dumps({"phase":"PHYSICAL_AUTHENTICATED","source":config.source_id,
            "countries":len(carriers),"rows":sum(x[1].country_rows for x in carriers.values()),
            "original_source_decoded":False}),flush=True)
        return
    # Authenticate the wave and construct its exact native-key witness map once
    # per invocation, not once per country. Each I02 release is still produced
    # and disposed by the same single-country owner; no full-wave graph.
    keys=_retained_native_keys(config,cells,source_current=source_current)
    del cells
    for entry in entries:
        selected=carriers[entry.partition_key]
        path,receipt,_=selected
        entry.country=hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
        # Recheck the current entry after potentially lengthy earlier partitions.
        validate_bound_custody((entry,),profile,repo,args)
        projection=_project_retained_country_with_keys(config,selected,keys,
                                                       source_current=source_current)
        retention_current=None
        if entry.phase in ("prepare","reopen"):
            require(callable(bind_retention),"INDEPENDENT_PREPARATION_RETENTION_REQUIRED")
            preparation=entry.private_output/f"{config.source_id}-country-{entry.country}.headers.gz"
            retention_current=bind_retention(receipt=receipt,projection=projection,
                preparation_path=preparation.resolve(),pin_path=entry.pin_file.resolve())
            require(callable(retention_current) and retention_current() is True,
                    "BOUND_PREPARATION_RETENTION_NOT_CURRENT")
        execute_country_phase(entry,source_id=config.source_id,path=path,receipt=receipt,
            projection=projection,source_current=source_current,retention_current=retention_current)
        del projection,retention_current
    require(source_current() is True,"SOURCE_NOT_CURRENT")
    if plan_path is not None:
        print(json.dumps({"phase":"I02_BOUND_PLAN_"+args.phase.upper()+"_EXECUTED",
            "source":config.source_id,"partition_count":len(entries),
            "rows":sum(carriers[entry.partition_key][1].country_rows for entry in entries),
            "profile_sha256":args.profile_sha256,"partition_plan_sha256":plan_sha,
            "new_receipts":sum(not (getattr(entry,"reuse_prepared",False)
                or getattr(entry,"reopen_receipt_sha256",None) is not None) for entry in entries),
            "retained_receipts_revalidated":sum(bool(getattr(entry,"reuse_prepared",False)
                or getattr(entry,"reopen_receipt_sha256",None) is not None) for entry in entries),
            "investigation_executed":False}),flush=True)


def run_bound_physical(args,repo):
    """Pinned input plan -> incumbent admitted decoder -> retained carrier index.

    The provider is an independent owner adapter, not an issuer. It binds the
    exact plan to a current request/resolver and physical retention callback.
    No survey-specific decoder, carrier, mapping, or authority is introduced.
    """
    from rawlsing_next.pre553_r157_projection_adapter import (
        SourceConfig, canonical_config_hash, source_read_request_from_config,
        reader_configuration_from_config, decode_with_source_read_permission, _assert_current)
    from rawlsing_next.pre553_country_numeric_carrier import (
        CountryReceipt, build_country_set, country_census)
    require(args.physical_plan is not None and args.physical_plan_sha256 is not None,
            "INDEPENDENT_PHYSICAL_PLAN_PIN_REQUIRED")
    require(args.construction_provider is not None and args.construction_provider_sha256 is not None,
            "INDEPENDENT_PHYSICAL_PROVIDER_REQUIRED")
    require(all(getattr(args,k,None) is None for k in
        ("profile_file","profile_sha256","partition_key","partition_plan","partition_plan_sha256",
         "private_output","pin_file","pin_sha256","save_receipt_sha256")),
        "AMBIGUOUS_PHYSICAL_AND_LOGICAL_INPUTS")
    plan=checked_json(args.physical_plan,args.physical_plan_sha256)
    fields={"schema","source_id","source_path","qualified_config_path","qualified_config_file_sha256",
            "qualified_config_canonical_sha256","partition_variable","carrier_directory",
            "receipt_directory","retained_index_path","retained_index_sha256"}
    require(type(plan) is dict and set(plan) in (fields, fields | _EFFECTIVE_OD_PROFILE_KEYS)
            and plan["schema"]=="GOLDDUST_BOUND_PHYSICAL_INPUTS@1",
            "BOUND_PHYSICAL_PLAN_SCHEMA_MISMATCH")
    require(all(type(plan[k]) is str and bool(plan[k].strip())
                for k in set(plan)-{"retained_index_path","retained_index_sha256"}),
            "BOUND_PHYSICAL_PLAN_FIELD_MISSING")
    require((plan["retained_index_path"] is None)==(plan["retained_index_sha256"] is None),
            "INDEPENDENT_RETAINED_INDEX_PIN_REQUIRED")
    for k in ("source_path","qualified_config_path","carrier_directory","receipt_directory"):
        require(Path(plan[k]).is_absolute(),"BOUND_PHYSICAL_ABSOLUTE_PATH_REQUIRED")
    config_path=Path(plan["qualified_config_path"])
    config=SourceConfig(checked_json(config_path,plan["qualified_config_file_sha256"]),path=config_path)
    require(config.identity_class=="ORIGINAL_SOURCE" and config.source_id==plan["source_id"]
            and canonical_config_hash(config)==plan["qualified_config_canonical_sha256"],
            "BOUND_PHYSICAL_CONFIG_SCOPE_MISMATCH")
    inventory={s["ordinal"]:s["name"] for s in config.document["physical_slots"]}
    require(plan["partition_variable"] in inventory.values(),"PARTITION_NOT_IN_PHYSICAL_SOURCE")
    provider=load_provider(args.construction_provider,args.construction_provider_sha256,
                           entrypoint="bind_physical")
    request,resolver,retention_current=provider.bind_physical(
        plan=plan,plan_sha256=args.physical_plan_sha256,config=config)
    require(request==source_read_request_from_config(config,host=request.host,
        purpose=request.purpose,consumer_use=request.consumer_use,
        semantic_use_scope=request.semantic_use_scope,metadata_freeze_refs=request.metadata_freeze_refs,
        custody_locator_binding=request.custody_locator_binding),"BOUND_PHYSICAL_REQUEST_MISMATCH")
    decision=resolver.resolve_current(request)
    _assert_current(decision,request)
    def live():
        require(callable(retention_current) and retention_current() is True,
                "BOUND_PHYSICAL_RETENTION_NOT_CURRENT")
        current=resolver.resolve_current(request)
        _assert_current(current,request)
        require(current==decision,"BOUND_PHYSICAL_SOURCE_DECISION_DRIFT")
        return True
    live()
    source=Path(plan["source_path"])
    root=Path(plan["carrier_directory"])
    custody=Path(plan["receipt_directory"])
    protected=[repo.resolve(),source.resolve(),config_path.resolve(),
               args.physical_plan.resolve(),args.construction_provider.resolve()]
    for k in ('effective_od_path','effective_od_parent_path'):
        if k in plan:
            require(Path(plan[k]).is_absolute(),"BOUND_PHYSICAL_ABSOLUTE_PATH_REQUIRED")
            protected.append(Path(plan[k]).resolve())
    retained_path=None
    if plan["retained_index_path"] is not None:
        retained_path=Path(plan["retained_index_path"])
        require(retained_path.is_absolute(),"BOUND_PHYSICAL_ABSOLUTE_PATH_REQUIRED")
        protected.append(retained_path.resolve())
    def separate(a,b):
        return not a.is_relative_to(b) and not b.is_relative_to(a)
    require(separate(root.resolve(),custody.resolve())
            and all(separate(out.resolve(),p) for out in (root,custody) for p in protected),
            "BOUND_PHYSICAL_OUTPUT_ALIASES_INPUT")
    require(not root.is_symlink() and not custody.is_symlink(),
            "BOUND_PHYSICAL_CUSTODY_SYMLINK_REFUSED")
    private_dir(root);private_dir(custody)
    require(not any(custody.iterdir()),"BOUND_PHYSICAL_FRESH_RECEIPT_DIRECTORY_REQUIRED")
    require(min(shutil.disk_usage(root).free,shutil.disk_usage(custody).free)>=RESERVE,
            "INSUFFICIENT_DISK_RESERVE")
    entries={}
    if retained_path is not None:
        old=checked_json(retained_path,plan["retained_index_sha256"])
        require(type(old) is dict and type(old.get("receipts")) is list,
                "BOUND_RECEIPT_INDEX_SCHEMA_MISMATCH")
        for item in old["receipts"]:
            require(type(item) is dict and set(item)=={"path","receipt"},
                    "BOUND_RECEIPT_ENTRY_SCHEMA_MISMATCH")
            receipt=CountryReceipt(**item["receipt"])
            name="country-"+hashlib.sha256(receipt.country_key.encode("ascii")).hexdigest()+".sqlite"
            require(Path(item["path"]).name==name and receipt.country_key not in entries
                    and receipt.source_sha256==config.active_source_sha256
                    and receipt.source_rows==config.active_row_count
                    and receipt.country_variable==plan["partition_variable"],
                    "BOUND_RETAINED_RECEIPT_SCOPE_MISMATCH")
            entries[receipt.country_key]={"path":name,"receipt":dataclasses.asdict(receipt)}
    expected_names={item["path"] for item in entries.values()}
    require({p.name for p in root.iterdir()}==expected_names
            and all(p.is_file() and not p.is_symlink() for p in root.iterdir()),
            "BOUND_PHYSICAL_UNRECEIPTED_OR_MISSING_CARRIER")
    initial_count=len(entries)
    started=time.monotonic();cpu=time.process_time()
    def index_document():
        return {"receipts":[entries[k] for k in sorted(entries)]}
    def progress(state):
        live()
        require(shutil.disk_usage(custody).free>=RESERVE,"INSUFFICIENT_RECEIPT_DISK_RESERVE")
        print(json.dumps({"phase":"PHYSICAL_PROGRESS","state":state}),flush=True)
    with decode_with_source_read_permission(source_path=source,request=request,resolver=resolver,
            reader=reader_configuration_from_config(config)) as incidence:
        live()
        require(incidence.source_sha256==config.active_source_sha256
                and incidence.row_count==config.active_row_count
                and {v.ordinal:v.name for v in incidence.variables}==inventory,
                "BOUND_DECODED_SOURCE_GEOMETRY_MISMATCH")
        census=country_census(incidence,country_variable=plan["partition_variable"],require_current=live)
        if census["held"]:
            live()
            save_new(custody/"held_partition.receipt.json",{
                "phase":"HELD_UNPARTITIONED_SOURCE_ROWS","source_sha256":config.active_source_sha256,
                "source_rows":incidence.row_count,"held":census["held"]})
            require(False,"HELD_UNPARTITIONED_SOURCE_ROWS")
        # ISOLATED NATIVE ECONOMIC COURT ONLY: emulate 256 MiB / 64 writers
        # using exactly one fresh Andorra writer. No whole-wave default change.
        from rawlsing_next.pre553_r5_codec import R5TypedValueCodec
        missing_keys=set(census["observed"])-set(entries)
        require(plan["source_id"]=="SRC35" and plan["partition_variable"]=="B_COUNTRY"
                and incidence.source_sha256=="2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d"
                and incidence.row_count==97220 and len(incidence.variables)==613
                and len(entries)==65 and len(census["observed"])==66
                and set(entries)<=set(census["observed"]) and len(missing_keys)==1,
                "ANDORRA_COURT_REQUIRES_65_RETAINED_COUNTRIES_AND_ONE_FRESH")
        missing_key=next(iter(missing_keys))
        missing_value=R5TypedValueCodec().decode(json.loads(missing_key))
        require(type(missing_value) in (int,float) and missing_value==20
                and census["observed"][missing_key]==1004,
                "ANDORRA_COURT_ONLY_EXACT_COUNTRY20")
        retained=tuple(CountryReceipt(**item["receipt"]) for item in entries.values())
        for path,receipt in build_country_set(incidence,country_variable=plan["partition_variable"],
                root=root,require_current=live,retained_receipts=retained,
                max_open_countries=64,pending_bytes=4*1024*1024,min_free_bytes=RESERVE,
                on_progress=progress):
            live()
            item={"path":path.name,"receipt":dataclasses.asdict(receipt)}
            old=entries.get(receipt.country_key)
            if old is not None:
                require(old==item,"BOUND_RETAINED_RECEIPT_DRIFT")
            else:
                entries[receipt.country_key]=item
                save_new(custody/f"country_receipts.{len(entries):06d}.json",index_document())
        live()
        incidence.verify_source_identity()
    require(set(entries)==set(census["observed"])
            and all(entries[k]["receipt"]["country_rows"]==n for k,n in census["observed"].items()),
            "BOUND_PHYSICAL_ROSTER_INCOMPLETE")
    pairs=[(root/item["path"],CountryReceipt(**item["receipt"])) for item in entries.values()]
    authenticate_carrier_roster(config,pairs,partition_variable=plan["partition_variable"],
                                source_current=live,collect_native_keys=False)
    live()
    index=custody/"country_receipts.json"
    save_new(index,index_document())
    print(json.dumps({"phase":"BOUND_PHYSICAL_BUILD_EXECUTED","source":config.source_id,
        "source_rows":config.active_row_count,"countries":len(entries),
        "reused_countries":initial_count,"physical_bytes":sum(r.bytes for _,r in pairs),
        "receipt_index_sha256":digest(index),"seconds":time.monotonic()-started,
        "cpu_seconds":time.process_time()-cpu,"investigation_executed":False}),flush=True)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("phase",choices=("preflight","project","construct","retention-binding","prepare","reopen","save","restore","build-physical"))
    a.add_argument("--expected-head",required=True)
    a.add_argument("--config",type=Path)
    a.add_argument("--qualified-runtime-config",type=Path,
        default=Path.home()/"Library/Application Support/Rawlsing/campaign-src04-full/runtime/SRC04.full.runtime.config.json",
        help="Exact independently reviewed historical local runtime configuration; never publish its contents")
    a.add_argument("--codebook",type=Path)
    a.add_argument("--binding-dir",type=Path)
    a.add_argument("--profile",choices=("SRC04","SRC35"),default="SRC04")
    a.add_argument("--physical-plan",type=Path,help="Pinned original-source physical build inputs and custody")
    a.add_argument("--physical-plan-sha256")
    a.add_argument("--profile-file",type=Path,help="Independently pinned data-only source inputs")
    a.add_argument("--profile-sha256")
    a.add_argument("--partition-key",help="Exact typed country_key from independently held receipt")
    a.add_argument("--partition-plan",type=Path,help="Pinned per-partition prepare/reopen custody inputs")
    a.add_argument("--partition-plan-sha256")
    a.add_argument("--require-whole-wave",action="store_true",
                   help="Refuse a preparation/reopen plan omitting any authenticated partition")
    a.add_argument("--construction-provider",type=Path)
    a.add_argument("--construction-provider-sha256")
    a.add_argument("--source",type=Path)
    a.add_argument("--decision",type=Path)
    a.add_argument("--decision-sha256")
    a.add_argument("--mapping-derivation",type=Path)
    a.add_argument("--physical-receipts-sha256")
    a.add_argument("--physical-root",type=Path,
                   help="Existing attempt-03 containing country_receipts.json and private/countries")
    a.add_argument("--country",type=int,default=8)
    a.add_argument("--private-output",type=Path)
    a.add_argument("--pin-file",type=Path)
    a.add_argument("--pin-sha256")
    a.add_argument("--save-receipt-sha256",help="Independently held save receipt hash for cold parity")
    a.add_argument("--workload-purpose",help="Exact independently issued U43 purpose, distinct from source-read purpose")
    a.add_argument("--retention-decision",type=Path)
    a.add_argument("--retention-decision-sha256")
    a.add_argument("--provider",type=Path)
    a.add_argument("--provider-sha256")
    args=a.parse_args()
    os.umask(0o077)
    repo=Path(__file__).resolve().parents[1]
    require(subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
            ==args.expected_head,"EXACT_CODE_HEAD_REQUIRED")
    require(subprocess.run(["git","-C",str(repo),"diff","--quiet","HEAD","--","rawlsing_next","tools"],
                check=False).returncode==0,"DIRTY_EXECUTABLE_SOURCE")
    require(not args.require_whole_wave or (args.profile_file is not None
            and args.partition_plan is not None and args.phase in ("prepare","reopen")),
            "WHOLE_WAVE_REQUIRES_PINNED_BATCH_PLAN")
    if args.phase=="build-physical":
        sys.path.insert(0,str(repo))
        return run_bound_physical(args,repo)
    require(args.physical_plan is None and args.physical_plan_sha256 is None,
            "PHYSICAL_PLAN_REQUIRES_BUILD_PHYSICAL_PHASE")
    if args.profile_file is not None:
        sys.path.insert(0,str(repo))
        return run_bound_profile(args,repo)
    require(args.partition_plan is None and args.partition_plan_sha256 is None,
            "BOUND_PARTITION_PLAN_REQUIRES_BOUND_PROFILE")
    require(args.config is not None and args.codebook is not None and
            args.physical_root is not None,"LEGACY_PROFILE_INPUTS_REQUIRED")
    if args.profile=="SRC35":
        sys.path.insert(0,str(repo))
        return run_wvs_profile(args,repo)
    require(args.binding_dir is not None and args.country in COUNTRIES,"EXACT_SRC04_BINDING_AND_COUNTRY_REQUIRED")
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
    started=time.monotonic()
    key_slot=cfg.document["respondents"].get("source_native_key_slot")
    expected_census={}
    selected_key=None
    pairs=[]
    for item in rows:
        receipt=CountryReceipt(**item["receipt"])
        code=codec.decode(json.loads(receipt.country_key))
        require(type(code) in (float,int) and int(code)==code and int(code) in COUNTRIES,
                "UNEXPECTED_COUNTRY_CODE")
        require(receipt.country_key not in expected_census,
                "DUPLICATE_COUNTRY_RECEIPT")
        expected_census[receipt.country_key]=COUNTRIES[int(code)]
        if int(code)==args.country:
            require(selected_key is None,"DUPLICATE_SELECTED_COUNTRY")
            selected_key=receipt.country_key
        pairs.append((args.physical_root/"private/countries"/Path(item["path"]).name,receipt))
    require(len(expected_census)==len(COUNTRIES) and selected_key is not None,
            "EXACT_HISTORICAL_COUNTRY_CENSUS_REQUIRED")
    carriers,keys_cells=authenticate_carrier_roster(cfg,pairs,partition_variable="country",
        source_current=source_current,collect_native_keys=args.phase!="preflight",
        expected_census=expected_census)
    print(json.dumps({"phase":"PHYSICAL_AUTHENTICATED","source":"SRC04","countries":len(carriers),
          "rows":sum(x[1].country_rows for x in carriers.values()),
          "physical_bytes":sum(x[1].bytes for x in carriers.values()),
          "seconds":time.monotonic()-started}),flush=True)
    if args.phase=="preflight":
        print("PREFLIGHT_ONLY__NO_C11_PREPARATION_OR_SCIENCE_CLAIM",flush=True)
        return
    path,receipt,ordinals=carriers[selected_key]
    cfg,withheld=qualified_source_local_config(args.qualified_runtime_config)
    require(cfg.document["respondents"].get("source_native_key_slot")==key_slot,
            "QUALIFIED_RUNTIME_NATIVE_KEY_SCOPE_MISMATCH")
    print(json.dumps({"phase":"HISTORICALLY_QUALIFIED_SOURCE_LOCAL_BINDING_SELECTED",
        "runtime_config_canonical_sha256":QUALIFIED_RUNTIME,
        "selected_config_canonical_sha256":canonical_config_hash(cfg),
        "response_slots":177,"coordinate_slots":3,"held_response_slot":"q217",
        "held_physical_slot_retained":True,"canonical_material_withheld":withheld,
        "new_authority_issued":False}),flush=True)
    t=time.monotonic()
    projection=project_retained_country(cfg,carriers[selected_key],keys_cells,
                                        source_current=source_current)
    del keys_cells
    projection_id=projection.cache_identity
    print(json.dumps({"phase":"COUNTRY_PROJECTION_ASSEMBLED","country":args.country,
          "respondents":len(projection.respondents),"response_slots":len(projection.response_slots),
          "routing_incidences":len(projection.routing),"projection_identity":projection_id,
          "seconds":time.monotonic()-t}),flush=True)
    if args.phase in ("project","construct","retention-binding","prepare","reopen"):
        return execute_country_phase(args,source_id="SRC04",path=path,receipt=receipt,
            projection=projection,source_current=source_current,
            retention_binding_factory=lambda preparation,pin_file: retention_binding(
                request,original_decision,receipt,projection_id,preparation,pin_file))
    require(args.private_output is not None and args.pin_file is not None,
            "PRIVATE_PREPARATION_AND_SEPARATE_PIN_DESTINATIONS_REQUIRED")
    preparation=args.private_output/f"SRC04-country-{args.country}.headers.gz"
    require(args.private_output.resolve()!=args.pin_file.parent.resolve()
            and not args.pin_file.resolve().is_relative_to(args.private_output.resolve()),
            "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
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
