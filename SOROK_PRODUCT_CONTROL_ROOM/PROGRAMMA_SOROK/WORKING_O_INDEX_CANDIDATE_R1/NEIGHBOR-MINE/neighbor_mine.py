#!/usr/bin/env python3
"""NEIGHBOR-MINE: pinned native CIC -> portable SQLite, not a new source authority."""
import argparse, hashlib, json, os, re, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
ENTRY = "CONSTITUTIVE_IMPLEMENTATION_COVERAGE_R1.json"
FORMAT = "NEIGHBOR_MINE_CIC_WORKING_V1"
GIT_ROOT = "SOROK_PRODUCT_CONTROL_ROOM/PROGRAMMA_SOROK/WORKING_O_INDEX_CANDIDATE_R1/"
def require(ok, reason):
    if not ok:
        raise ValueError(reason)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
def dump(x): return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
def read(p): return json.loads(p.read_bytes())
def run(*args, cwd=None): return subprocess.check_output(args, cwd=cwd)
def path(root, rel):
    require(isinstance(rel, str) and rel and not Path(rel).is_absolute() and ".." not in Path(rel).parts, "UNSAFE_PATH")
    p=root/rel
    require(p.resolve().is_relative_to(root.resolve()), "PATH_ESCAPE")
    return p
def conn(p, readonly=True):
    c=sqlite3.connect(p.resolve().as_uri()+"?mode=ro", uri=True) if readonly else sqlite3.connect(p)
    c.execute("PRAGMA foreign_keys=ON")
    return c
def descriptors(m):
    return [m["metadata"], m["paragraph_routes"], *m["obligations"], *m["refinement_rounds"]]
def native(root, expected_blob):
    raw=(root/ENTRY).read_bytes()
    require(blob(raw)==expected_blob, "MANIFEST_GIT_BLOB_MISMATCH")
    m=json.loads(raw)
    require(m["schema"]=="SOROK_CIC_PHYSICAL_PARTITIONS_V1", "UNSUPPORTED_NATIVE_SCHEMA")
    for d in descriptors(m):
        b=path(root,d["path"]).read_bytes()
        require(len(b)==d["bytes"] and blob(b)==d["blob"], "NATIVE_PARTITION_MISMATCH:"+d["path"])
    logical=run("node",str(root/"load_cic.mjs"),str(root/ENTRY))
    return m,logical,json.loads(logical)
def records(j):
    out=[]
    for oi,o in enumerate(j["obligations"]):
        for ci,c in enumerate(o["criteria"]):
            out.append((c["id"],o["id"],o["lane"],oi,ci,c["criterion_status"],c["acceptance_candidate"],c["remaining_boundary"],dump(c)))
    return out
def evidence(j):
    return [(c["id"],i,dump(e)) for o in j["obligations"] for c in o["criteria"] for i,e in enumerate(c["evidence"])]
def file_payloads(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="MANIFEST.json")
def make_manifest(out, meta):
    d={p:{"bytes":(out/p).stat().st_size,"sha256":sha((out/p).read_bytes())} for p in file_payloads(out)}
    (out/"MANIFEST.json").write_text(json.dumps({**meta,"payloads":d},indent=2)+"\n")
def prepare(root, out, commit, expected_blob, tool_commit):
    require(re.fullmatch("[a-f0-9]{40}",commit) and re.fullmatch("[a-f0-9]{40}",tool_commit),"INVALID_CUT")
    require(run("git","rev-parse","HEAD",cwd=root).decode().strip()==commit,"SOURCE_HEAD_MISMATCH")
    require(run("git","rev-parse",commit+":"+GIT_ROOT+ENTRY,cwd=root).decode().strip()==expected_blob,"SOURCE_MANIFEST_NOT_AT_CUT")
    m,logical,j=native(root,expected_blob)
    require(not out.exists(),"OUTPUT_ALREADY_EXISTS")
    out.mkdir(parents=True); src=out/"source"; src.mkdir()
    # Preserve original source byte streams, not just normalized parsed records.
    names=[ENTRY,*[d["path"] for d in descriptors(m)],"load_cic.mjs","cic_partitions.mjs","LIVE_RECEIVING_LEDGER.json","01_SOURCE_OF_TRUTH_REGISTRY.json","check_cic.py"]
    require(len(set(names))==len(names),"DUPLICATE_SOURCE_PATH")
    locks={}
    for name in names:
        b=path(root,name).read_bytes()
        expected=run("git","rev-parse",commit+":"+GIT_ROOT+name,cwd=root).decode().strip()
        require(blob(b)==expected,"SOURCE_GIT_BLOB_MISMATCH:"+name)
        dst=path(src,name); dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(b)
        locks[name]={"git_blob":expected,"bytes":len(b),"sha256":sha(b)}
    shutil.copyfile(__file__,out/"neighbor_mine.py")
    meta={"format":FORMAT,"source_commit":commit,"tool_commit":tool_commit,"native_manifest_blob":expected_blob,"native_snapshot":m["snapshot"],"source_locks":locks,"logical_sha256":sha(logical),"scope":"COMMON_CIC_PINNED_DOCUMENTARY_NOT_FULL_SPEC_OR_ACTUAL_IMPLEMENTATION","independent_review":"NOT_ISSUED","protected_receiving":"HELD","excluded":["B candidate/overlay","effective HOMESPEC replay","full O-Index/SOROKUDA functional inventory","live code and worker adjudication","relation inference"],"coverage":{"native_clusters":len(j["obligations"]),"native_criteria":len(records(j)),"native_paragraph_routes":len(j["paragraph_routes"]),"native_refinement_rounds":len(j["refinement_rounds"]),"effective_homespec_denominator":None,"actual_function_denominator":None,"required_actual_relation_denominator":None}}
    c=conn(out/"neighbor_mine.sqlite",False)
    with c:
        c.executescript("""CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE source_file(path TEXT PRIMARY KEY,git_blob TEXT NOT NULL,sha256 TEXT NOT NULL,raw BLOB NOT NULL);
CREATE TABLE logical_cic(singleton INTEGER PRIMARY KEY CHECK(singleton=1),raw BLOB NOT NULL);
CREATE TABLE obligation(id TEXT PRIMARY KEY,lane TEXT NOT NULL,ordinal INTEGER UNIQUE NOT NULL,payload TEXT NOT NULL);
CREATE TABLE criterion(id TEXT PRIMARY KEY,obligation TEXT NOT NULL REFERENCES obligation(id),lane TEXT NOT NULL,obligation_ordinal INTEGER NOT NULL,criterion_ordinal INTEGER NOT NULL,native_status TEXT NOT NULL,required TEXT NOT NULL,residual TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(obligation,criterion_ordinal));
CREATE INDEX criterion_lane ON criterion(lane,obligation_ordinal,criterion_ordinal);
CREATE TABLE evidence(criterion TEXT REFERENCES criterion(id),ordinal INTEGER NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(criterion,ordinal));
CREATE TABLE refinement_round(ordinal INTEGER PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE paragraph_route(ordinal INTEGER PRIMARY KEY,payload TEXT NOT NULL);""")
        c.executemany("INSERT INTO meta VALUES(?,?)",[(k,dump(v)) for k,v in meta.items()])
        c.executemany("INSERT INTO source_file VALUES(?,?,?,?)",[(n,l["git_blob"],l["sha256"],(src/n).read_bytes()) for n,l in locks.items()])
        c.execute("INSERT INTO logical_cic VALUES(1,?)",(logical,))
        c.executemany("INSERT INTO obligation VALUES(?,?,?,?)",[(o["id"],o["lane"],i,dump(o)) for i,o in enumerate(j["obligations"])])
        c.executemany("INSERT INTO criterion VALUES(?,?,?,?,?,?,?,?,?)",records(j))
        c.executemany("INSERT INTO evidence VALUES(?,?,?)",evidence(j))
        c.executemany("INSERT INTO refinement_round VALUES(?,?)",[(i,dump(v)) for i,v in enumerate(j["refinement_rounds"])])
        c.executemany("INSERT INTO paragraph_route VALUES(?,?)",[(i,dump(v)) for i,v in enumerate(j["paragraph_routes"])])
    c.close()
    (out/"NEIGHBOR_MINE_START_HERE.md").write_text(
        "# NEIGHBOR-MINE candidate working package\n\nPinned native common CIC, not live authority. Review and protected receiving held. "
        "Run python neighbor_mine.py validate . --expected-source-commit "+commit+" --expected-manifest-blob "+expected_blob+
        "; then python neighbor_mine.py build . CO-CIC-008.01 or python neighbor_mine.py frontier . --lane CO --limit 5. "
        "Use inspect for full exact native record. Do not treat related evidence as full criterion execution. "
        "All source and effective-spec gaps remain scoped. Never edit source through SQLite.\n")
    make_manifest(out,meta)
def verify(out, commit, expected_blob):
    m=read(out/"MANIFEST.json")
    require(m["format"]==FORMAT,"PACKAGE_FORMAT")
    require(m["source_commit"]==commit,"STALE_SOURCE_COMMIT")
    require(m["native_manifest_blob"]==expected_blob,"STALE_NATIVE_MANIFEST")
    require(set(file_payloads(out))==set(m["payloads"]),"PAYLOAD_SET_MISMATCH")
    for name,d in m["payloads"].items():
        b=path(out,name).read_bytes()
        require(len(b)==d["bytes"] and sha(b)==d["sha256"],"PAYLOAD_HASH_MISMATCH:"+name)
    src=out/"source"
    for n,l in m["source_locks"].items():
        b=path(src,n).read_bytes()
        require(len(b)==l["bytes"] and blob(b)==l["git_blob"] and sha(b)==l["sha256"],"SOURCE_LOCK_MISMATCH:"+n)
    nm,logical,j=native(src,expected_blob)
    require(nm["snapshot"]==m["native_snapshot"] and sha(logical)==m["logical_sha256"],"LOGICAL_HASH_MISMATCH")
    c=conn(out/"neighbor_mine.sqlite")
    require(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)],"DB_INTEGRITY")
    require(c.execute("PRAGMA foreign_key_check").fetchall()==[],"DB_FK")
    require(dict(c.execute("SELECT key,value FROM meta"))=={k:dump(v) for k,v in m.items() if k!="payloads"},"DB_META_MISMATCH")
    require(c.execute("SELECT raw FROM logical_cic").fetchall()==[(logical,)],"LOGICAL_ROUNDTRIP")
    require(c.execute("SELECT * FROM source_file ORDER BY path").fetchall()==sorted((n,l["git_blob"],l["sha256"],(src/n).read_bytes()) for n,l in m["source_locks"].items()),"DB_SOURCE_ROUNDTRIP")
    require(c.execute("SELECT * FROM obligation ORDER BY ordinal").fetchall()==[(o["id"],o["lane"],i,dump(o)) for i,o in enumerate(j["obligations"])],"OBLIGATION_ROUNDTRIP")
    require(c.execute("SELECT * FROM criterion ORDER BY obligation_ordinal,criterion_ordinal").fetchall()==records(j),"CRITERION_ROUNDTRIP")
    require(c.execute("SELECT * FROM evidence ORDER BY criterion,ordinal").fetchall()==sorted(evidence(j)),"EVIDENCE_ROUNDTRIP")
    for table,key in [("refinement_round","refinement_rounds"),("paragraph_route","paragraph_routes")]:
        require(c.execute("SELECT * FROM "+table+" ORDER BY ordinal").fetchall()==[(i,dump(v)) for i,v in enumerate(j[key])],"ORDERED_ROUNDTRIP:"+key)
    c.close()
    return {"status":"AUTHOR_EXECUTED_PINNED_DOCUMENTARY_ROUNDTRIP","source_commit":commit,"native_snapshot":nm["snapshot"],"source_files":len(m["source_locks"]),"coverage":m["coverage"],"sqlite":sqlite3.sqlite_version,"python":sys.version.split()[0],"node":run("node","--version").decode().strip(),"independent_review":"NOT_ISSUED"}
def query(out, cmd, ident=None, lane=None, limit=5, offset=0):
    # All results explicitly pinned; callers verify bundle independently before use.
    m=read(out/"MANIFEST.json")
    c=conn(out/"neighbor_mine.sqlite")
    envelope={k:m[k] for k in ("source_commit","native_snapshot","scope","independent_review","protected_receiving")}
    envelope["freshness"]="PINNED_NOT_LIVE; run validate with externally resolved source and manifest blob"
    if cmd=="frontier":
        require(1<=limit<=20 and offset>=0,"QUERY_LIMIT")
        sql="SELECT id,lane,native_status,residual FROM criterion"+(" WHERE lane=?" if lane else "")+" ORDER BY obligation_ordinal,criterion_ordinal LIMIT ? OFFSET ?"
        rows=c.execute(sql,((lane,) if lane else ())+(limit,offset)).fetchall()
        envelope["rows"]=[dict(zip(("id","lane","native_status","remaining_boundary"),r)) for r in rows]
        envelope["order"]="Native order, not priority or new commission"
    else:
        row=c.execute("SELECT c.payload,o.payload FROM criterion c JOIN obligation o ON o.id=c.obligation WHERE c.id=?",(ident,)).fetchone()
        require(row is not None,"ID_NOT_IN_PINNED_CIC; NO_ABSENCE_CLAIM")
        x,o=map(json.loads,row)
        source_path="CIC_PARTITIONS/obligations/"+o["id"]+".json"
        envelope.update({"criterion":ident,"source_path":source_path,"source_blob":m["source_locks"][source_path]["git_blob"]})
        if cmd=="inspect": envelope.update({"native_criterion":x,"native_obligation":{k:v for k,v in o.items() if k!="criteria"}})
        else:
            envelope.update({"required":x["acceptance_candidate"],"native_status":x["criterion_status"],"remaining_boundary":x["remaining_boundary"],"actual_consumer_grade":x["dimensions"]["actual_consumer"],"execution_grade":x["dimensions"]["demonstrated"],"review_grade":x["review_coverage"]["status"],"owner":o["owner"],"falsifier":x["falsifier"],"related_evidence":[{k:e[k] for k in ("pr","original_id","observed_head","relationship_grade","test_scope") if k in e} for e in x["evidence"]],"enrichment_fields":[k for k in x if k not in ("id","acceptance_candidate","criterion_status","remaining_boundary","dimensions","review_coverage","evidence","falsifier")],"qualification":"CIC adjudication as recorded, not freshly verified actual reader; expand inspect for complete original qualifications and historical capital. Candidate BUILD dossier, not engineering commission."})
    c.close(); return envelope
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    b=sub.add_parser("materialize"); b.add_argument("source",type=Path); b.add_argument("out",type=Path); b.add_argument("--source-commit",required=True); b.add_argument("--manifest-blob",required=True); b.add_argument("--tool-commit",required=True)
    v=sub.add_parser("validate"); v.add_argument("out",type=Path); v.add_argument("--expected-source-commit",required=True); v.add_argument("--expected-manifest-blob",required=True)
    for cmd in ("build","inspect","frontier"):
        q=sub.add_parser(cmd); q.add_argument("out",type=Path); q.add_argument("--max-chars",type=int,default=3000)
        if cmd=="frontier": q.add_argument("--lane",choices=["CO","NEIGHBOR"]); q.add_argument("--limit",type=int,default=5); q.add_argument("--offset",type=int,default=0)
        else: q.add_argument("id")
    a=p.parse_args()
    if a.cmd=="materialize": prepare(a.source.resolve(),a.out.resolve(),a.source_commit,a.manifest_blob,a.tool_commit); return
    if a.cmd=="validate": print(dump(verify(a.out.resolve(),a.expected_source_commit,a.expected_manifest_blob))); return
    result=dump(query(a.out.resolve(),a.cmd,getattr(a,"id",None),getattr(a,"lane",None),getattr(a,"limit",5),getattr(a,"offset",0)))
    require(0<a.max_chars<=500000 and len(result)<=a.max_chars,"OUTPUT_BOUND_EXCEEDED; narrow query or explicitly expand")
    print(result)
if __name__=="__main__":
    try: main()
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error,subprocess.CalledProcessError) as e:
        print("REFUSED:",e,file=sys.stderr);sys.exit(1)
