"""SRC04 original country C11 preparation, not a physical rebuild.

The existing MainMac source-read grant is bound exactly as in the successful
physical runner. It is NOT a U43 or retained-preparation grant. An independently
held original-workload/retention provider is mandatory for save/restore.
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
RECEIPTS="25167e0bc8943ea758090b68ea2b669b441e1ef77809e95ded142d9ad77cefed"
COUNTRIES={1:1143,2:1270,3:1300,4:1277,6:1195,7:717,8:435}
RESERVE=8*1024**3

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

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("phase",choices=("preflight","save","restore"))
    a.add_argument("--expected-head",required=True)
    a.add_argument("--config",type=Path,required=True)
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
    a.add_argument("--provider",type=Path)
    a.add_argument("--provider-sha256")
    args=a.parse_args()
    os.umask(0o077)
    repo=Path(__file__).resolve().parents[1]
    require(subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
            ==args.expected_head,"EXACT_CODE_HEAD_REQUIRED")
    require(subprocess.run(["git","-C",str(repo),"diff","--quiet","HEAD","--","rawlsing_next","tools"],
                check=False).returncode==0,"DIRTY_EXECUTABLE_SOURCE")
    sys.path.insert(0,str(repo));sys.path.insert(0,str(args.binding_dir.resolve()))
    from rawlsing_next.pre553_r157_projection_adapter import (
        load_source_config,canonical_config_hash,source_read_request_from_config,
        _assert_current,build_governed_c11_projection,row_native_keys_from_transport)
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader,CountryReceipt,CountryWorkloadSession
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
    def source_current():
        _assert_current(resolver.resolve_current(request),request)
        return True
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
    provider=load_provider(args.provider,args.provider_sha256)
    require(bool(args.workload_purpose),"EXACT_ISSUED_WORKLOAD_PURPOSE_REQUIRED")
    require(args.private_output is not None and args.pin_file is not None,
            "PRIVATE_PREPARATION_AND_SEPARATE_PIN_DESTINATIONS_REQUIRED")
    private_dir(args.private_output)
    private_dir(args.pin_file.parent)
    require(args.private_output.resolve()!=args.pin_file.parent.resolve()
            and not args.pin_file.resolve().is_relative_to(args.private_output.resolve()),
            "INDEPENDENT_PIN_DIRECTORY_REQUIRED")
    require(shutil.disk_usage(args.private_output).free>=RESERVE,"INSUFFICIENT_DISK_RESERVE")
    path,receipt,ordinals=carriers[args.country]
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
