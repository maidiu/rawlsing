#!/usr/bin/env python3
"""NEIGHBOR-MINE: pinned native CIC -> portable SQLite, not a new source authority."""
import argparse, hashlib, json, os, re, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
ENTRY = "CONSTITUTIVE_IMPLEMENTATION_COVERAGE_R1.json"
FORMAT = "NEIGHBOR_MINE_CIC_WORKING_V2"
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
    from neighbor_mine_physical import register
    return register(c,p.resolve().parent)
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
def route_rows(j):
    routes=j["paragraph_routes"]
    require(isinstance(routes,dict),"ROUTE_MAP_SCHEMA")
    require({lane:len(rows) for lane,rows in routes.items()}==j["counts"]["active_source_blocks"],"ROUTE_NATIVE_DENOMINATOR")
    return [(li,i,lane,v["source_anchor"],dump(v)) for li,(lane,rows) in enumerate(routes.items()) for i,v in enumerate(rows)]
def registry_rows(reg):
    return [(x["id"],i,dump(x)) for i,x in enumerate(reg["rows"])]
def ledger_rows(led):
    return [(x["pr"],i,x["head_sha"],dump(x)) for i,x in enumerate(led["records"])]
def link_rows(led):
    return [(x["pr"],v["original_id"],i,dump(v)) for x in led["records"] for i,v in enumerate(x.get("functional_relationships",[]))]
def derived_coverage(j,reg,led):
    return {"native_clusters":len(j["obligations"]),"native_criteria":len(records(j)),"native_paragraph_routes":len(route_rows(j)),"native_route_counts_by_lane":{lane:len(rows) for lane,rows in j["paragraph_routes"].items()},"original_registry_rows":len(registry_rows(reg)),"ledger_pr_records":len(ledger_rows(led)),"ledger_scoped_function_links":len(link_rows(led)),"native_refinement_rounds":len(j["refinement_rounds"]),"effective_homespec_denominator":None,"actual_function_denominator":None,"required_actual_relation_denominator":None}
def authenticate_query(out, expected_manifest_sha256):
    require(isinstance(expected_manifest_sha256,str) and re.fullmatch("[a-f0-9]{64}",expected_manifest_sha256),"EXTERNAL_PACKAGE_MANIFEST_REQUIRED")
    raw=(out/"MANIFEST.json").read_bytes()
    require(sha(raw)==expected_manifest_sha256,"EXTERNAL_PACKAGE_MANIFEST_MISMATCH")
    m=json.loads(raw)
    require(m["independent_review"]=="NOT_ISSUED" and m["protected_receiving"]=="HELD","PACKAGE_AUTHORITY_PROMOTION")
    db=out/"neighbor_mine.sqlite"
    require(not any(Path(str(db)+suffix).exists() for suffix in ("-wal","-shm","-journal")),"DATABASE_SIDECAR_PRESENT")
    require(sha(db.read_bytes())==m["payloads"]["neighbor_mine.sqlite"]["sha256"],"QUERY_DB_HASH_MISMATCH")
    return m
def file_payloads(root):
    detached=set(read(root/"MANIFEST.json").get("physical_economy",{}).get("archive_paths",{})) if (root/"MANIFEST.json").exists() else set()
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="MANIFEST.json" and p.relative_to(root).as_posix() not in detached)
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
    shutil.copyfile(Path(__file__).with_name("test_neighbor_mine.py"),out/"test_neighbor_mine.py")
    # Cold readers and tests import the physical connector even for plain SQLite.
    shutil.copyfile(Path(__file__).with_name("neighbor_mine_physical.py"),out/"neighbor_mine_physical.py")
    reg=read(src/"01_SOURCE_OF_TRUTH_REGISTRY.json");led=read(src/"LIVE_RECEIVING_LEDGER.json")
    meta={"format":FORMAT,"source_commit":commit,"tool_commit":tool_commit,"native_manifest_blob":expected_blob,"native_snapshot":m["snapshot"],"source_locks":locks,"logical_sha256":sha(logical),"scope":"COMMON_CIC_PINNED_DOCUMENTARY_NOT_FULL_SPEC_OR_ACTUAL_IMPLEMENTATION","independent_review":"NOT_ISSUED","protected_receiving":"HELD","excluded":["B candidate/overlay","effective HOMESPEC replay","full O-Index/SOROKUDA functional inventory","live code and worker adjudication","relation inference"],"coverage":{"native_clusters":len(j["obligations"]),"native_criteria":len(records(j)),"native_paragraph_routes":len(route_rows(j)),"native_route_counts_by_lane":{lane:len(rows) for lane,rows in j["paragraph_routes"].items()},"original_registry_rows":len(registry_rows(reg)),"ledger_pr_records":len(ledger_rows(led)),"ledger_scoped_function_links":len(link_rows(led)),"native_refinement_rounds":len(j["refinement_rounds"]),"effective_homespec_denominator":None,"actual_function_denominator":None,"required_actual_relation_denominator":None}}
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
CREATE TABLE paragraph_route(lane_ordinal INTEGER NOT NULL,route_ordinal INTEGER NOT NULL,lane TEXT NOT NULL,source_anchor TEXT UNIQUE NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(lane_ordinal,route_ordinal));
CREATE INDEX paragraph_route_lane ON paragraph_route(lane,route_ordinal);
CREATE TABLE original_function(id TEXT PRIMARY KEY,ordinal INTEGER UNIQUE NOT NULL,payload TEXT NOT NULL);
CREATE TABLE ledger_pr(pr INTEGER PRIMARY KEY,ordinal INTEGER UNIQUE NOT NULL,head_sha TEXT NOT NULL,payload TEXT NOT NULL);
CREATE TABLE functional_link(pr INTEGER NOT NULL REFERENCES ledger_pr(pr),original_id TEXT NOT NULL REFERENCES original_function(id),ordinal INTEGER NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(pr,original_id),UNIQUE(pr,ordinal));
CREATE INDEX functional_link_id ON functional_link(original_id,pr);""")
        c.executemany("INSERT INTO meta VALUES(?,?)",[(k,dump(v)) for k,v in meta.items()])
        c.executemany("INSERT INTO source_file VALUES(?,?,?,?)",[(n,l["git_blob"],l["sha256"],(src/n).read_bytes()) for n,l in locks.items()])
        c.execute("INSERT INTO logical_cic VALUES(1,?)",(logical,))
        c.executemany("INSERT INTO obligation VALUES(?,?,?,?)",[(o["id"],o["lane"],i,dump(o)) for i,o in enumerate(j["obligations"])])
        c.executemany("INSERT INTO criterion VALUES(?,?,?,?,?,?,?,?,?)",records(j))
        c.executemany("INSERT INTO evidence VALUES(?,?,?)",evidence(j))
        c.executemany("INSERT INTO refinement_round VALUES(?,?)",[(i,dump(v)) for i,v in enumerate(j["refinement_rounds"])])
        c.executemany("INSERT INTO paragraph_route VALUES(?,?,?,?,?)",route_rows(j))
        c.executemany("INSERT INTO original_function VALUES(?,?,?)",registry_rows(reg))
        c.executemany("INSERT INTO ledger_pr VALUES(?,?,?,?)",ledger_rows(led))
        c.executemany("INSERT INTO functional_link VALUES(?,?,?,?)",link_rows(led))
    c.close()
    (out/"NEIGHBOR_MINE_START_HERE.md").write_text(
        "# NEIGHBOR-MINE candidate working package\n\nPinned native common CIC, not live authority. Review and protected receiving held. "
        "Run python neighbor_mine.py validate . --expected-source-commit "+commit+" --expected-manifest-blob "+expected_blob+
        "; then use build/inspect/frontier/impact with --expected-package-manifest-sha256 from the external verified package receipt. Do not derive this trust anchor from an untrusted package. "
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
    for n,d in m.get("physical_economy",{}).get("archive_paths",{}).items():
        b=path(out,n).read_bytes()
        require(len(b)==d["bytes"] and sha(b)==d["sha256"],"DETACHED_SOURCE_HASH:"+n)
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
    require(c.execute("SELECT * FROM refinement_round ORDER BY ordinal").fetchall()==[(i,dump(v)) for i,v in enumerate(j["refinement_rounds"])],"ROUND_ROUNDTRIP")
    require(c.execute("SELECT * FROM paragraph_route ORDER BY lane_ordinal,route_ordinal").fetchall()==route_rows(j),"ROUTE_ROUNDTRIP")
    reg=read(src/"01_SOURCE_OF_TRUTH_REGISTRY.json");led=read(src/"LIVE_RECEIVING_LEDGER.json")
    require(c.execute("SELECT * FROM original_function ORDER BY ordinal").fetchall()==registry_rows(reg),"REGISTRY_ROUNDTRIP")
    require(c.execute("SELECT * FROM ledger_pr ORDER BY ordinal").fetchall()==ledger_rows(led),"LEDGER_ROUNDTRIP")
    require(c.execute("SELECT * FROM functional_link ORDER BY pr,ordinal").fetchall()==sorted(link_rows(led),key=lambda x:(x[0],x[2])),"LINK_ROUNDTRIP")
    require(m["coverage"]==derived_coverage(j,reg,led),"DERIVED_COVERAGE_MISMATCH")
    require(m["independent_review"]=="NOT_ISSUED" and m["protected_receiving"]=="HELD","PACKAGE_AUTHORITY_PROMOTION")
    require(m["scope"]=="COMMON_CIC_PINNED_DOCUMENTARY_NOT_FULL_SPEC_OR_ACTUAL_IMPLEMENTATION" and m["excluded"]==["B candidate/overlay","effective HOMESPEC replay","full O-Index/SOROKUDA functional inventory","live code and worker adjudication","relation inference"],"PACKAGE_SCOPE_PROMOTION")
    c.close()
    return {"status":"AUTHOR_EXECUTED_PINNED_DOCUMENTARY_ROUNDTRIP","source_commit":commit,"native_snapshot":nm["snapshot"],"source_files":len(m["source_locks"]),"coverage":m["coverage"],"sqlite":sqlite3.sqlite_version,"python":sys.version.split()[0],"node":run("node","--version").decode().strip(),"independent_review":"NOT_ISSUED"}
def detailed_build(c, x, o):
    j=json.loads(c.execute("SELECT raw FROM logical_cic").fetchone()[0])
    out={"native_home_locator":j["homes"][o["lane"]],"home_range":o["home_range"],
         "original_function_refs":o["function_refs"],"native_dimensions":x["dimensions"],"native_review_coverage":x["review_coverage"],
         "recorded_receiving_links":[],"recorded_refinement_scopes":[]}
    for e in x["evidence"]:
        pr=e["pr"];oid=e["original_id"]
        row=c.execute("SELECT p.payload,l.payload FROM ledger_pr p JOIN functional_link l ON l.pr=p.pr WHERE p.pr=? AND l.original_id=?",(pr,oid)).fetchone()
        if row is None:
            out["recorded_receiving_links"].append({"pr":pr,"original_id":oid,"status":"UNRESOLVED_EXACT_LEDGER_JOIN"});continue
        p,l=map(json.loads,row)
        out["recorded_receiving_links"].append({"pr":pr,"original_id":oid,"criterion_head":e["observed_head"],"ledger_head":p["head_sha"],
          "join_status":"PINNED_ID_AND_HEAD_MATCH_NOT_EQUIVALENCE" if p["head_sha"]==e["observed_head"] else "HEAD_MISMATCH_HOLD",
          **{target:p[key] for key,target in (("first_consumer","recorded_first_consumer"),("test","recorded_test"),("review","recorded_review"),("authorities","recorded_authorities"),("exact_source_bodies","exact_source_bodies")) if key in p},
          "absent_native_fields":[key for key in ("first_consumer","test","review","authorities","exact_source_bodies") if key not in p],
          "missing_field_disposition":"ABSENT_NATIVE_FIELD_NOT_NEW_ABSENCE_CLAIM","scoped_function_relationship":l})
    for k,v in x.items():
        if not isinstance(v,dict) or not isinstance(v.get("joints"),list) or not isinstance(v.get("round"),str):continue
        matches=[r for r in j["refinement_rounds"] if r["id"]==v["round"]]
        scopes=[s for r in matches for s in r.get("scopes",[]) if isinstance(s,dict) and s.get("key") in v["joints"] and (x["id"] in s.get("ids",[]) or x["id"] in s.get("routes",[]))]
        unresolved=[key for key in v["joints"] if not any(s.get("key")==key for s in scopes)]
        out["recorded_refinement_scopes"].append({"field":k,"native_locator":v,"matched_scopes":scopes,"unresolved_joints":unresolved,"grade":"EXPLICIT_NATIVE_MEMBERSHIP_NOT_NEW_CAUSAL_ADJUDICATION" if not unresolved else "UNRESOLVED_NATIVE_MEMBERSHIP_HOLD"})
    return out
def query(out, cmd, ident=None, lane=None, limit=5, offset=0, detail=False, expected_commit=None, expected_blob=None, expected_manifest_sha256=None):
    m=authenticate_query(out,expected_manifest_sha256)
    require((expected_commit is None)==(expected_blob is None),"EXPECTED_LOCK_PAIR_REQUIRED")
    if expected_commit is not None:
        require(m["source_commit"]==expected_commit,"STALE_SOURCE_COMMIT")
        require(m["native_manifest_blob"]==expected_blob,"STALE_NATIVE_MANIFEST")
    db=out/"neighbor_mine.sqlite"
    require(sha(db.read_bytes())==m["payloads"]["neighbor_mine.sqlite"]["sha256"],"QUERY_DB_HASH_MISMATCH")
    c=conn(db)
    require(dict(c.execute("SELECT key,value FROM meta"))=={k:dump(v) for k,v in m.items() if k!="payloads"},"QUERY_DB_META_MISMATCH")
    envelope={k:m[k] for k in ("source_commit","native_snapshot","scope","independent_review","protected_receiving")}
    envelope["freshness"]="AUTHENTICATED_PINNED_PACKAGE_NOT_LIVE; external manifest digest supplied; current source locks and review separately qualified"
    if cmd=="impact":
        require(1<=limit<=20 and offset>=0,"QUERY_LIMIT")
        original=c.execute("SELECT payload FROM original_function WHERE id=?",(ident,)).fetchone()
        require(original is not None,"ID_NOT_IN_PINNED_ORIGINAL_REGISTRY; NO_ABSENCE_CLAIM")
        o=json.loads(original[0])
        envelope["original_function"]={k:o[k] for k in ("id","title","status","owner","first_consumer_required","next_evidence")}
        links=c.execute("SELECT pr,payload FROM functional_link WHERE original_id=? ORDER BY pr LIMIT ? OFFSET ?",(ident,limit,offset)).fetchall()
        envelope["recorded_links_total"]=c.execute("SELECT count(*) FROM functional_link WHERE original_id=?",(ident,)).fetchone()[0]
        envelope["links"]=[{"pr":pr,"grade":v["grade"],"contribution":v["scoped_contribution"],"remaining_boundary":v["remaining_boundary"]} for pr,p in links for v in [json.loads(p)]]
        rows=c.execute("SELECT id,payload FROM criterion ORDER BY obligation_ordinal,criterion_ordinal").fetchall()
        envelope["criterion_evidence_memberships"]=[{"criterion":cid,"matching_prs":[e["pr"] for e in x["evidence"] if e["original_id"]==ident]} for cid,p in rows for x in [json.loads(p)] if any(e["original_id"]==ident for e in x["evidence"])]
        direct={v["criterion"] for v in envelope["criterion_evidence_memberships"]}
        candidates=[{"criterion":cid,"obligation":oid,"source":"obligation.function_refs","grade":"CLUSTER_SCOPE_CANDIDATE_NOT_CAUSAL_DEPENDENCY"} for cid,oid,p in c.execute("SELECT c.id,o.id,o.payload FROM criterion c JOIN obligation o ON o.id=c.obligation ORDER BY c.obligation_ordinal,c.criterion_ordinal") if ident in json.loads(p)["function_refs"] and cid not in direct]
        envelope["additional_cluster_scope_total"]=len(candidates)
        envelope["additional_cluster_scope_candidates"]=candidates[offset:offset+limit]
        envelope["qualification"]="Direct recorded identity/evidence links and separate coarse cluster nominations; neither is exhaustive actual dependency or causal impact."
    elif cmd=="frontier":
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
        if cmd=="build" and detail: envelope["detail"]=detailed_build(c,x,o)
        # Native source remains historical; expose exact targeted current source version separately.
        if m.get("targeted_cic_delta") and c.execute("SELECT 1 FROM sqlite_master WHERE name='org_head'").fetchone():
            from neighbor_mine_org import current
            q=current(c,"CIC:"+ident,True)
            if q["grade"]=="NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION":
                envelope["targeted_current_cic"]={"version":q["version"],"previous_version":q["previous_version"],"provenance":q["provenance"],"added_fields":{k:v for k,v in q["payload"].items() if k not in x},"scope":next((scope for scope in (m.get("a28_cic_delta",{}),m.get("b22_cic_delta",{}),m.get("a27_cic_delta",{}),m.get("b21_cic_delta",{}),m.get("a26_cic_delta",{}),m.get("a25_cic_delta",{}),m.get("a24_cic_delta",{}),m.get("a23_cic_delta",{}),m.get("a22_cic_delta",{}),m.get("reciprocal_cic_delta",{}),m["targeted_cic_delta"].get("visitor_extension",{}),m["targeted_cic_delta"]) if q["provenance"][0].get("cut")==scope.get("cut",scope.get("observed_cut"))),{"qualification":"Use exact criterion provenance; no matching scoped refresh metadata"}),"qualification":"Exact reconstructed current criterion at targeted observed cut; original native grades unchanged. Round body available at pinned source locator, not a fresh semantic receiving."}
            else:envelope["targeted_current_cic"]={"status":"NOT_REFRESHED_IN_TARGETED_SLICE","scope":m["targeted_cic_delta"]}
    c.close(); return envelope
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    b=sub.add_parser("materialize"); b.add_argument("source",type=Path); b.add_argument("out",type=Path); b.add_argument("--source-commit",required=True); b.add_argument("--manifest-blob",required=True); b.add_argument("--tool-commit",required=True)
    v=sub.add_parser("validate"); v.add_argument("out",type=Path); v.add_argument("--expected-source-commit",required=True); v.add_argument("--expected-manifest-blob",required=True)
    for cmd in ("build","inspect","frontier","impact"):
        q=sub.add_parser(cmd); q.add_argument("out",type=Path); q.add_argument("--max-chars",type=int,default=3000)
        q.add_argument("--expected-source-commit");q.add_argument("--expected-manifest-blob");q.add_argument("--expected-package-manifest-sha256",required=True);q.add_argument("--organization",action="store_true");q.add_argument("--org-focus");q.add_argument("--org-limit",type=int,default=5);q.add_argument("--org-offset",type=int,default=0);q.add_argument("--actual",action="store_true");q.add_argument("--shared-context",action="store_true",help="include explicitly qualified shared construction context with --actual")
        if cmd in ("frontier","impact"):
            q.add_argument("--limit",type=int,default=5);q.add_argument("--offset",type=int,default=0)
            if cmd=="frontier":q.add_argument("--lane",choices=["CO","NEIGHBOR"])
            else:q.add_argument("id")
        else:
            q.add_argument("id")
            if cmd=="build":q.add_argument("--detail",action="store_true")
    a=p.parse_args()
    if a.cmd=="materialize": prepare(a.source.resolve(),a.out.resolve(),a.source_commit,a.manifest_blob,a.tool_commit); return
    if a.cmd=="validate": print(dump(verify(a.out.resolve(),a.expected_source_commit,a.expected_manifest_blob))); return
    require(not a.shared_context or a.actual,"SHARED_CONTEXT_REQUIRES_ACTUAL")
    ident=getattr(a,"id",None)
    if a.organization and ident and ((a.cmd in ("build","inspect") and ":" in ident) or (a.cmd=="impact" and ident.startswith(("ACTUAL:","ACTUAL-REL:","ACTUAL-STATE:","REQUIRED-REL:","CORRESPONDENCE:R87:","TRANSFORMATION:R87:","REL:R87:")))):
        from neighbor_mine_org import query as org_query
        require((a.expected_source_commit is None)==(a.expected_manifest_blob is None),"EXPECTED_LOCK_PAIR_REQUIRED")
        if a.expected_source_commit is not None:
            m=authenticate_query(a.out.resolve(),a.expected_package_manifest_sha256)
            require(m["source_commit"]==a.expected_source_commit and m["native_manifest_blob"]==a.expected_manifest_blob,"STALE_SOURCE_LOCK")
        response=org_query(a.out.resolve(),a.cmd,ident,limit=a.org_limit,offset=a.org_offset,expected=a.expected_package_manifest_sha256,expand=True)
    else:
        response=query(a.out.resolve(),a.cmd,ident,getattr(a,"lane",None),getattr(a,"limit",5),getattr(a,"offset",0),getattr(a,"detail",False),a.expected_source_commit,a.expected_manifest_blob,a.expected_package_manifest_sha256)
        if a.organization:
            from neighbor_mine_org import query as org_query
            response["organization"]=org_query(a.out.resolve(),a.cmd,ident,getattr(a,"lane",None),a.org_limit,a.org_offset,a.expected_package_manifest_sha256,a.org_focus,False)
    if a.actual:
        from neighbor_mine_org import trusted,resolve
        from neighbor_mine_actual import view
        db=trusted(a.out.resolve(),a.expected_package_manifest_sha256)
        require((a.out.resolve()/"actual_source_lock.json").exists(),"ACTUAL_SCOPE_NOT_MATERIALIZED")
        focus=resolve(db,a.org_focus if a.cmd=="frontier" else ident)
        response["actual_correspondence"]=view(db,focus,a.org_limit,a.org_offset,getattr(a,"lane",None),include_shared_context=a.shared_context)
        db.close()
    result=dump(response)
    require(0<a.max_chars<=500000 and len(result)<=a.max_chars,"OUTPUT_BOUND_EXCEEDED; narrow query or explicitly expand")
    print(result)
if __name__=="__main__":
    try: main()
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error,subprocess.CalledProcessError) as e:
        print("REFUSED:",e,file=sys.stderr);sys.exit(1)
