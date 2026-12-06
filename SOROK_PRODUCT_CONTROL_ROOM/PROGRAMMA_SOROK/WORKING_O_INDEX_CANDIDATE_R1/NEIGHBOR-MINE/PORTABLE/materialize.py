#!/usr/bin/env python3
"""Reassemble the two exact already-published archives. No network, no Library, no model."""
import hashlib, json, sqlite3, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parent
def sha(b): return hashlib.sha256(b).hexdigest()
def check(test, label):
    if not test: raise RuntimeError(label)
def gitblob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def names(z):
    ns=z.namelist()
    check(len(ns)==len(set(ns)),"duplicate archive members")
    for n in ns:
        p=PurePosixPath(n)
        check(not p.is_absolute() and ".." not in p.parts and "\\" not in n and n==p.as_posix() and not n.endswith("/"),"unsafe archive member")
    return set(ns)
def main():
    dst=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/"out"
    dst.mkdir(parents=True,exist_ok=True)
    index=json.loads((ROOT/"PACKAGE.json").read_bytes())
    current,source=index["files"]
    check([f["label"] for f in (current,source)]==["current","source"],"package labels")
    for f in (current,source):
        out=dst/f["filename"]; h=hashlib.sha256(); size=0
        with out.open("wb") as w:
            for part in f["parts"]:
                b=(ROOT/part["path"]).read_bytes()
                check(len(b)==part["bytes"] and gitblob(b)==part["git_blob"],"Git part identity "+part["path"])
                w.write(b);h.update(b);size+=len(b)
        check(size==f["bytes"] and h.hexdigest()==f["sha256"],"outer archive identity")
    package=dst/current["filename"]; detached=dst/source["filename"]; work=dst/"bundle"
    with zipfile.ZipFile(package) as z:
        ns=names(z); mbytes=z.read("MANIFEST.json")
        check(sha(mbytes)==current["manifest_sha256"],"manifest identity")
        m=json.loads(mbytes); payload=m["payloads"]
        check(len(payload)==current["payloads"] and ns==set(payload)|{"MANIFEST.json"},"exact manifest member set")
        check(z.testzip() is None,"package CRC")
        for n,p in payload.items():
            b=z.read(n);check(len(b)==p["bytes"] and sha(b)==p["sha256"],"payload "+n)
        check(sha(z.read("neighbor_mine.sqlite"))==current["db_sha256"],"DB bytes")
        z.extractall(work)
    with zipfile.ZipFile(detached) as z:
        ns=names(z); ix=z.read("INDEX.json");check(sha(ix)==source["index_sha256"],"detached index")
        records=json.loads(ix)["paths"];check(records==m["physical_economy"]["archive_paths"],"detached source correspondence")
        check(ns=={"INDEX.json"}|{"blobs/"+p["sha256"] for p in records.values()},"detached exact member set")
        check(z.testzip() is None,"source CRC")
        for p in records.values():
            b=z.read("blobs/"+p["sha256"]);check(len(b)==p["bytes"] and sha(b)==p["sha256"],"detached payload")
    with sqlite3.connect("file:"+str(work/"neighbor_mine.sqlite")+"?mode=ro",uri=True) as c:
        check(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)],"database integrity")
        check(not c.execute("PRAGMA foreign_key_check").fetchall(),"database foreign keys")
    print("GITHUB_NATIVE_TRANSPORT_OK",current["sha256"],source["sha256"],current["payloads"],"payloads, database integrity OK")
    # The existing native query is the actual consumer, not a new database.
    q=[sys.executable,"-B",str(work/"neighbor_mine.py"),"frontier",str(work),"--organization","--actual","--shared-context","--org-focus","REL:R87:B76:constructional_reentry","--org-limit","4","--limit","1","--expected-package-manifest-sha256",current["manifest_sha256"],"--max-chars","500000"]
    with (dst/"native_frontier_receipt.json").open("wb") as f:
        subprocess.run(q,check=True,stdout=f)
    print("NATIVE_FRONTIER_QUERY_OK")
if __name__=="__main__":main()
