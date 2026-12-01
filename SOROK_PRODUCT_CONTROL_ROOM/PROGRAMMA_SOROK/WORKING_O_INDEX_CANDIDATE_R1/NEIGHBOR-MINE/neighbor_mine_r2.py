#!/usr/bin/env python3
"""R2: exact native source acquisition and scoped interrogation. No new authority."""
import argparse,json,shutil,sqlite3,subprocess,sys
from pathlib import Path
from neighbor_mine import require,blob,sha,dump,read,conn,make_manifest,path,authenticate_query
FORMAT="NEIGHBOR_MINE_R2_SOURCE_PROJECTION_V1"
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args])
def src(bundle,d):return path(bundle/"r2_source",d["cut"]+"/"+d["path"])
def rows(raw,rel):
    if rel.endswith(".jsonl"):
        for i,line in enumerate(raw.splitlines(),1):
            if line.strip():yield "line:"+str(i),json.loads(line)
    elif rel.endswith(".json"):
        j=json.loads(raw)
        if isinstance(j,dict):
            for k,v in j.items():
                key="/"+k.replace("~","~0").replace("/","~1")
                if isinstance(v,list):
                    if not v:yield key,v
                    for i,x in enumerate(v):yield key+"/"+str(i),x
                else:yield key,v
        elif isinstance(j,list):
            for i,x in enumerate(j):yield "/"+str(i),x
        else:yield "",j
    elif rel.endswith(".md"):
        for i,line in enumerate(raw.decode("utf-8").splitlines(),1):yield "line:"+str(i),line
def records(d,raw):
    for o,(coord,v) in enumerate(rows(raw,d["path"])):
        i=v.get("id") if isinstance(v,dict) else None
        t=(v.get("record_type") or v.get("artifact_type")) if isinstance(v,dict) else None
        yield (d["id"],o,coord,i if isinstance(i,str) else None,t,dump(v))
def bank_links(d,raw):
    if d["role"]!="BANK_RECORDS":return
    for o,(coord,v) in enumerate(rows(raw,d["path"])):
        if isinstance(v,dict):
            for pos,f in enumerate(v.get("function",{}).get("owner_ids",[])):
                yield (d["id"],o,pos,f,v["function"].get("owner_link_grade"))
def replay(bundle):
    return json.loads(subprocess.check_output(["node",str(bundle/"replay_co_b_local.mjs"),str(bundle)]))
def eff_rows(e):
    for category in ["parents","source_coverage"]:
        for x in e["projection"][category]:
            yield ("CO-B",category,x["id"],x["base_blob"],dump(x))
def coverage(c):
    return {"sources":c.execute("SELECT namespace,count(*),sum(length(raw)) FROM r2_source GROUP BY namespace ORDER BY namespace").fetchall(),"native_projected_rows":c.execute("SELECT s.namespace,s.role,count(*) FROM r2_record r JOIN r2_source s ON s.id=r.source_id GROUP BY 1,2 ORDER BY 1,2").fetchall(),"bank_records":c.execute("SELECT count(*) FROM r2_record r JOIN r2_source s ON s.id=r.source_id WHERE s.role='BANK_RECORDS'").fetchone()[0],"bank_owner_links":c.execute("SELECT count(*) FROM r2_bank_link").fetchone()[0],"co_b_effective":c.execute("SELECT category,count(*) FROM r2_effective GROUP BY category ORDER BY category").fetchall()}
def rehash(bundle):
    m=read(bundle/"MANIFEST.json");m.pop("payloads");make_manifest(bundle,m)
def create(bundle,checkout,lockfile):
    require(not (bundle/"R2_MANIFEST.json").exists(),"R2_ALREADY_MATERIALIZED")
    lock=read(lockfile)
    require(lock["schema"]=="NEIGHBOR_MINE_R2_SOURCE_LOCK_V1","LOCK_SCHEMA")
    for label,cut in lock["cuts"].items():
        require(git(checkout/label,"rev-parse","HEAD").decode().strip()==cut,"CHECKOUT_CUT_MISMATCH:"+label)
    locked=[]
    for d in lock["files"]:
        repo=checkout/d["cut"]; commit=lock["cuts"][d["cut"]]
        require(git(repo,"rev-parse",commit+":"+d["path"]).decode().strip()==d["blob"],"GIT_SOURCE_LOCATOR_MISMATCH:"+d["id"])
        raw=git(repo,"show",commit+":"+d["path"])
        require(blob(raw)==d["blob"],"GIT_RAW_MISMATCH:"+d["id"])
        dst=src(bundle,d);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
        locked.append({**d,"bytes":len(raw),"sha256":sha(raw)})
    shutil.copyfile(lockfile,bundle/"r2_source_locks.json")
    for name in ["neighbor_mine_r2.py","replay_co_b_local.mjs","test_neighbor_mine_r2.py"]:
        shutil.copyfile(Path(__file__).with_name(name),bundle/name)
    e=replay(bundle)
    (bundle/"CO_B_SCOPED_EFFECTIVE_REPLAY.json").write_text(dump(e)+"\n")
    c=conn(bundle/"neighbor_mine.sqlite",False)
    with c:
        c.executescript("""CREATE TABLE r2_source(id TEXT PRIMARY KEY,namespace TEXT NOT NULL,cut TEXT NOT NULL,path TEXT NOT NULL,blob TEXT NOT NULL,role TEXT NOT NULL,sha256 TEXT NOT NULL,raw BLOB NOT NULL);
CREATE TABLE r2_record(source_id TEXT REFERENCES r2_source(id),ordinal INTEGER NOT NULL,coordinate TEXT NOT NULL,native_id TEXT,record_type TEXT,payload TEXT NOT NULL,PRIMARY KEY(source_id,ordinal),UNIQUE(source_id,coordinate));
CREATE INDEX r2_native_id ON r2_record(native_id);
CREATE INDEX r2_type ON r2_record(record_type);
CREATE TABLE r2_bank_link(source_id TEXT NOT NULL,ordinal INTEGER NOT NULL,position INTEGER NOT NULL,owner_id TEXT NOT NULL,grade TEXT,PRIMARY KEY(source_id,ordinal,position),FOREIGN KEY(source_id,ordinal) REFERENCES r2_record(source_id,ordinal));
CREATE INDEX r2_owner ON r2_bank_link(owner_id);
CREATE TABLE r2_effective(namespace TEXT NOT NULL,category TEXT NOT NULL,native_id TEXT NOT NULL,base_blob TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(namespace,category,native_id));""")
        for d in locked:
            raw=src(bundle,d).read_bytes()
            c.execute("INSERT INTO r2_source VALUES(?,?,?,?,?,?,?,?)",(d["id"],d["namespace"],lock["cuts"][d["cut"]],d["path"],d["blob"],d["role"],d["sha256"],raw))
            c.executemany("INSERT INTO r2_record VALUES(?,?,?,?,?,?)",records(d,raw))
            c.executemany("INSERT INTO r2_bank_link VALUES(?,?,?,?,?)",bank_links(d,raw))
        c.executemany("INSERT INTO r2_effective VALUES(?,?,?,?,?)",eff_rows(e))
    counts=coverage(c);c.close()
    meta={"schema":FORMAT,"lock_sha256":sha(lockfile.read_bytes()),"files":locked,"counts":counts,"effective_replay_scope":e["scope"],"source_authority":"PINNED_CANDIDATE_NATIVE_RECORDS_NOT_NEW_AUTHORITY","unresolved":["CO-A ordered effective replay not implemented","NEIGHBOR-A ordered effective replay not implemented","NEIGHBOR-B ordered effective replay not implemented","CO-B scoped parent/linked coverage replay only; auxiliary and non-parent scope limitations recorded","No actual runtime consumer or full required/actual relation adjudication"]}
    (bundle/"R2_MANIFEST.json").write_text(json.dumps(meta,indent=2)+"\n");rehash(bundle)
def validate(bundle,expected_lock):
    m=read(bundle/"R2_MANIFEST.json");lockfile=bundle/"r2_source_locks.json"
    require(m["schema"]==FORMAT and sha(lockfile.read_bytes())==expected_lock==m["lock_sha256"],"R2_EXTERNAL_LOCK_MISMATCH")
    lock=read(lockfile);require([{k:v for k,v in d.items() if k not in ("bytes","sha256")} for d in m["files"]]==lock["files"],"R2_SOURCE_LIST_MISMATCH")
    c=conn(bundle/"neighbor_mine.sqlite")
    require(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"R2_DB_INTEGRITY")
    require(c.execute("SELECT count(*) FROM r2_source").fetchone()[0]==len(m["files"]),"R2_SOURCE_COUNT")
    for d in m["files"]:
        raw=src(bundle,d).read_bytes()
        require(len(raw)==d["bytes"] and sha(raw)==d["sha256"] and blob(raw)==d["blob"],"R2_SOURCE_BYTES:"+d["id"])
        require(c.execute("SELECT * FROM r2_source WHERE id=?",(d["id"],)).fetchone()==(d["id"],d["namespace"],lock["cuts"][d["cut"]],d["path"],d["blob"],d["role"],d["sha256"],raw),"R2_DB_SOURCE:"+d["id"])
        require(c.execute("SELECT * FROM r2_record WHERE source_id=? ORDER BY ordinal",(d["id"],)).fetchall()==list(records(d,raw)),"R2_RECORD_ROUNDTRIP:"+d["id"])
        require(c.execute("SELECT * FROM r2_bank_link WHERE source_id=? ORDER BY ordinal,position",(d["id"],)).fetchall()==list(bank_links(d,raw)),"R2_LINK_ROUNDTRIP:"+d["id"])
    e=replay(bundle)
    require(e==read(bundle/"CO_B_SCOPED_EFFECTIVE_REPLAY.json"),"R2_EFFECTIVE_REPLAY_MISMATCH")
    require(c.execute("SELECT * FROM r2_effective ORDER BY namespace,category,native_id").fetchall()==sorted(eff_rows(e),key=lambda x:x[:3]),"R2_EFFECTIVE_ROWS")
    counts=coverage(c);require(json.loads(dump(counts))==m["counts"],"R2_COVERAGE");c.close()
    return {"status":"AUTHOR_R2_NATIVE_SOURCE_AND_CO_B_SCOPED_REPLAY_ROUNDTRIP","counts":counts,"scope":e["scope"]}
def query(bundle,cmd,ident,namespace,limit,offset,expand,expected_manifest_sha256=None):
    authenticated=authenticate_query(bundle,expected_manifest_sha256)
    require(sha((bundle/"R2_MANIFEST.json").read_bytes())==authenticated["payloads"]["R2_MANIFEST.json"]["sha256"],"R2_QUERY_META_HASH")
    require(1<=limit<=30 and offset>=0,"QUERY_BOUND")
    m=read(bundle/"R2_MANIFEST.json");c=conn(bundle/"neighbor_mine.sqlite")
    out={"source_lock_sha256":m["lock_sha256"],"scope":"PINNED_NATIVE_SOURCE_NAVIGATION_NOT_SEMANTIC_ADJUDICATION","unresolved":m["unresolved"]}
    if "ORG_MANIFEST.json" in authenticated["payloads"]:
        require(sha((bundle/"ORG_MANIFEST.json").read_bytes())==authenticated["payloads"]["ORG_MANIFEST.json"]["sha256"],"ORG_METADATA_HASH")
        counts=read(bundle/"ORG_MANIFEST.json")["counts"];resolved=set(counts.get("neighbor_effective",{}))
        if counts.get("co_a_effective",{}).get("requirements")==164:resolved.add("CO-A")
        if counts.get("co_b_auxiliary",{}).get("auxiliary_records")==20 and counts["co_b_auxiliary"].get("source_coverage_records")==556:resolved.add("CO-B")
        out["effective_replay_scope"]=sorted(resolved)
        out["unresolved"]=[v for v in out["unresolved"] if not any(v.startswith(ns+" ordered effective replay") for ns in resolved) and not ("CO-B" in resolved and v.startswith("CO-B scoped parent/linked coverage"))]
    if cmd=="spec":
        q="SELECT s.namespace,s.cut,s.path,s.blob,s.role,r.coordinate,r.native_id,r.record_type,r.payload FROM r2_record r JOIN r2_source s ON r.source_id=s.id WHERE r.native_id=? AND s.namespace=? ORDER BY s.path,r.ordinal LIMIT ? OFFSET ?"
        data=c.execute(q,(ident,namespace,limit,offset)).fetchall()
        out["native_matches"]=[{**dict(zip(["namespace","cut","path","blob","role","coordinate","id","type"],v[:-1])),"payload":json.loads(v[-1]) if expand else None} for v in data]
        eff=c.execute("SELECT category,base_blob,payload FROM r2_effective WHERE namespace=? AND native_id=?",(namespace,ident)).fetchall()
        out["scoped_effective_matches"]=[{"category":k,"base_blob":b,"record":json.loads(p) if expand else None} for k,b,p in eff]
        if namespace=="CO-B" and c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='org_head'").fetchone():
            cap=c.execute("SELECT v.version,v.grade,v.payload,v.provenance FROM org_head h JOIN org_object o ON o.id=h.object_id JOIN org_version v ON v.version=h.version WHERE o.kind='source_capability' AND o.id=?",(namespace+":"+ident,)).fetchone()
            if cap:out["scoped_effective_matches"].append({"category":"capability","version":cap[0],"grade":cap[1],"record":json.loads(cap[2]) if expand else None,"provenance":json.loads(cap[3])})
        if namespace in ("NEIGHBOR-A","NEIGHBOR-B","CO-A","CO-B") and c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='org_head'").fetchone():
            for effective in c.execute("SELECT o.kind,v.version,v.grade,v.payload,v.provenance FROM org_head h JOIN org_object o ON o.id=h.object_id JOIN org_version v ON v.version=h.version WHERE o.id IN (?,?) AND v.grade IN ('ORDERED_NEIGHBOR_NATIVE_REPLAY_AUTHOR_SCOPE','ORDERED_CO_A_NATIVE_REPLAY_AUTHOR_SCOPE','ORDERED_CO_B_AUXILIARY_REPLAY_AUTHOR_SCOPE','INHERITED_PARENT_REPLAY_AUTHOR_SCOPE') ORDER BY o.id",(namespace+":"+ident,namespace+":WITNESS:"+ident)):
                if effective[0]=="source_requirement" and namespace=="CO-B":continue # existing inherited parent lookup already returned above
                out["scoped_effective_matches"].append({"category":effective[0],"version":effective[1],"grade":effective[2],"record":json.loads(effective[3]) if expand else None,"provenance":json.loads(effective[4])})
        out["qualification"]="No match means not located, not absence. Pinned effective replay scopes derived from authenticated organization metadata; native review/actual causal/authority remain separate."
    elif cmd=="bank":
        q="SELECT s.cut,s.path,s.blob,r.coordinate,r.native_id,r.record_type,r.payload,l.grade FROM r2_bank_link l JOIN r2_record r ON l.source_id=r.source_id AND l.ordinal=r.ordinal JOIN r2_source s ON s.id=r.source_id WHERE l.owner_id=? ORDER BY s.path,r.ordinal,l.position LIMIT ? OFFSET ?"
        data=c.execute(q,(ident,limit,offset)).fetchall()
        out["recorded_owner_links"]=[{**dict(zip(["cut","path","blob","coordinate","id","type"],v[:6])),"title":json.loads(v[6]).get("title"),"grade":v[7],"payload":json.loads(v[6]) if expand else None} for v in data]
        out["qualification"]="Exact recorded owner links, not actual consumer or parity proof."
    c.close();return out
def main():
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest="cmd",required=True)
    x=sp.add_parser("acquire");x.add_argument("bundle",type=Path);x.add_argument("checkout",type=Path);x.add_argument("lockfile",type=Path)
    x=sp.add_parser("validate");x.add_argument("bundle",type=Path);x.add_argument("--expected-lock-sha256",required=True)
    for cmd in ["spec","bank"]:
        x=sp.add_parser(cmd);x.add_argument("bundle",type=Path);x.add_argument("id");x.add_argument("--namespace",default="CO-B");x.add_argument("--limit",type=int,default=5);x.add_argument("--offset",type=int,default=0);x.add_argument("--expected-package-manifest-sha256",required=True);x.add_argument("--expand",action="store_true");x.add_argument("--max-chars",type=int,default=3000)
    a=p.parse_args()
    if a.cmd=="acquire":create(a.bundle.resolve(),a.checkout.resolve(),a.lockfile.resolve());return
    if a.cmd=="validate":print(dump(validate(a.bundle.resolve(),a.expected_lock_sha256)));return
    v=dump(query(a.bundle.resolve(),a.cmd,a.id,a.namespace,a.limit,a.offset,a.expand,a.expected_package_manifest_sha256))
    require(len(v)<=a.max_chars and 0<a.max_chars<=500000,"OUTPUT_BOUND");print(v)
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error,subprocess.CalledProcessError) as e:
        print("REFUSED:",e,file=sys.stderr);sys.exit(1)
