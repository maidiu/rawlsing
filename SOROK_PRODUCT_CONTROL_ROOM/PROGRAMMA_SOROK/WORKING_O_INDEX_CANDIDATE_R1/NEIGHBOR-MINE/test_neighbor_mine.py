#!/usr/bin/env python3
"""Real-package positive/severance/restore; author, not independent review."""
import argparse, json, subprocess, sys, tempfile, shutil
from pathlib import Path
from neighbor_mine import verify, require, read, sha
p=argparse.ArgumentParser()
p.add_argument("package",type=Path);p.add_argument("--source-commit",required=True);p.add_argument("--manifest-blob",required=True)
a=p.parse_args(); source=a.source_commit; blob=a.manifest_blob
def cold(root,commit=source,manifest=blob,expect=True):
    run=subprocess.run([sys.executable,str(root/"neighbor_mine.py"),"validate",str(root),"--expected-source-commit",commit,"--expected-manifest-blob",manifest],capture_output=True,text=True)
    require((run.returncode==0)==expect,"UNEXPECTED_COLD_RESULT:"+run.stderr)
    return (run.stdout if expect else run.stderr).strip()
with tempfile.TemporaryDirectory() as t:
    root=Path(t)/"bundle";shutil.copytree(a.package,root)
    print("COLD_POSITIVE",cold(root))
    m=read(root/"MANIFEST.json")
    rel="source/CIC_PARTITIONS/obligations/CO-CIC-008.json";f=root/rel;original=f.read_bytes()
    f.unlink();print("MISSING_RED",cold(root,expect=False));f.write_bytes(original);print("MISSING_RESTORE",cold(root))
    f.write_bytes(original+b"\n");print("HASH_RED",cold(root,expect=False));f.write_bytes(original);print("HASH_RESTORE",cold(root))
    wrong=("0" if source[0]!="0" else "1")+source[1:]
    print("STALE_RED",cold(root,commit=wrong,expect=False));print("STALE_RESTORE",cold(root))
    # Outer manifest rehash must not conceal native Git byte mismatch.
    f.write_bytes(original+b"\n");old=(root/"MANIFEST.json").read_bytes()
    m["payloads"][rel]={"bytes":f.stat().st_size,"sha256":sha(f.read_bytes())}
    (root/"MANIFEST.json").write_text(json.dumps(m))
    print("REHASHED_CORRUPTION_RED",cold(root,expect=False))
    f.write_bytes(original);(root/"MANIFEST.json").write_bytes(old);print("REHASHED_RESTORE",cold(root))
    # Alter indexed field with outer rehash; logical source roundtrip must still fail.
    import sqlite3
    db=root/"neighbor_mine.sqlite";before=db.read_bytes()
    with sqlite3.connect(db) as c:c.execute("UPDATE criterion SET residual='counterfeit' WHERE id='CO-CIC-008.01'")
    m=read(root/"MANIFEST.json");m["payloads"]["neighbor_mine.sqlite"]={"bytes":db.stat().st_size,"sha256":sha(db.read_bytes())}
    (root/"MANIFEST.json").write_text(json.dumps(m));print("PROJECTED_RECORD_RED",cold(root,expect=False))
    db.write_bytes(before);(root/"MANIFEST.json").write_bytes(old);print("PROJECTED_RECORD_RESTORE",cold(root))
print("AUTHOR_TRANSPORT_PACKAGE_ADVERSARIES_PASS; independent reviewer and external builder not exercised")
