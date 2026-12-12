#!/usr/bin/env python3
"""Replay exact R46 candidate from the authenticated R45 transport. No selection."""
import hashlib,json,sqlite3,subprocess,sys,zipfile,zlib
from pathlib import Path
root=Path(__file__).resolve().parent
j=json.loads((root/"REPLAY.json").read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def gitblob(p):
    b=p.read_bytes();return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def main():
    base,out=map(Path,sys.argv[1:3])
    need(not out.exists(),"OUTPUT_EXISTS")
    need(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION)==j["runtime"],"R46_RUNTIME")
    for n,pin in j["inputs"].items():need(gitblob(root/n)==pin,"INPUT:"+n)
    p=base/"NEIGHBOR_MINE_SELECTED.zip";need(sha(p)==j["predecessor"]["archive_sha256"],"R45_PREDECESSOR")
    subprocess.run([sys.executable,"-B",str(root/"apply_nahag_r46.py"),str(base),str(root/"RUH_ROADMAP.json"),str(out),str(root)],check=True)
    r=json.loads((out/"R46_receipt.json").read_bytes());a=out/"R46_NATIVE.zip";o=j["output"]
    need(a.stat().st_size==o["bytes"] and sha(a)==o["archive_sha256"],"R46_ARCHIVE")
    with zipfile.ZipFile(a) as z:
        m=z.read("MANIFEST.json");need(hashlib.sha256(m).hexdigest()==o["manifest_sha256"],"R46_MANIFEST")
        ps=json.loads(m)["payloads"];need(len(ps)==o["payloads"] and set(z.namelist())==set(ps)|{"MANIFEST.json"} and len(z.namelist())==len(ps)+1,"R46_MEMBER_SET")
        for n,v in ps.items():
            b=z.read(n);need(len(b)==v["bytes"] and hashlib.sha256(b).hexdigest()==v["sha256"],"R46_MEMBER:"+n)
        need(hashlib.sha256(z.read("neighbor_mine.sqlite")).hexdigest()==o["db_sha256"],"R46_DB")
    need(r["publication"]["archive"]==o["archive_sha256"],"RECEIPT")
    print("R46_DURABLE_CANDIDATE_REPLAY_PASS",json.dumps(o,sort_keys=True))
if __name__=="__main__":main()
