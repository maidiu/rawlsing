from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
import argparse,json,shutil,sqlite3,tempfile
from pathlib import Path
from neighbor_mine_r2 import validate,query,require,read,sha
p=argparse.ArgumentParser();p.add_argument("bundle",type=Path);p.add_argument("--expected-lock-sha256",required=True);a=p.parse_args()
print("R2_POSITIVE",json.dumps(validate(a.bundle,a.expected_lock_sha256)),flush=True)
with tempfile.TemporaryDirectory() as t:
    root=Path(t)/"bundle";shutil.copytree(a.bundle,root)
    m=read(root/"R2_MANIFEST.json");d=next(d for d in m["files"] if d["namespace"]=="CO-A" and d["role"]=="BASE_PARTITION")
    f=root/"r2_source"/d["cut"]/d["path"];raw=f.read_bytes();f.unlink()
    try:validate(root,a.expected_lock_sha256)
    except FileNotFoundError:print("R2_MISSING_RED")
    else:raise ValueError("MISSING_NOT_REFUSED")
    f.write_bytes(raw);validate(root,a.expected_lock_sha256);print("R2_MISSING_RESTORE")
    db=root/"neighbor_mine.sqlite";before=db.read_bytes()
    with physical_connect(db) as c:c.execute("UPDATE r2_record SET payload='null' WHERE source_id=? AND ordinal=0",(d["id"],))
    try:validate(root,a.expected_lock_sha256)
    except ValueError as e:require(str(e).startswith("R2_RECORD_ROUNDTRIP"),"WRONG_RED");print("R2_ROW_RED",str(e))
    else:raise ValueError("ROW_NOT_REFUSED")
    db.write_bytes(before);validate(root,a.expected_lock_sha256);print("R2_ROW_RESTORE")
    try:validate(root,"0"*64)
    except ValueError as e:require(str(e)=="R2_EXTERNAL_LOCK_MISMATCH","WRONG_STALE");print("R2_LOCK_RED")
    else:raise ValueError("STALE_LOCK_ACCEPTED")
    validate(root,a.expected_lock_sha256);print("R2_LOCK_RESTORE")
    e=read(root/"CO_B_SCOPED_EFFECTIVE_REPLAY.json");target=e["projection"]["parents"][0]["id"]
    q=query(root,"spec",target,"CO-B",5,0,False,sha((root/"MANIFEST.json").read_bytes()));require(q["native_matches"] and q["scoped_effective_matches"],"NO_ACTUAL_EFFECTIVE_QUERY");print("R2_SPEC_QUERY",target)
    q=query(root,"bank","M16","SOROKUDA",5,0,False,sha((root/"MANIFEST.json").read_bytes()));require(q["recorded_owner_links"],"NO_ACTUAL_BANK_QUERY");print("R2_BANK_QUERY",len(q["recorded_owner_links"]))
print("R2_AUTHOR_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE")
