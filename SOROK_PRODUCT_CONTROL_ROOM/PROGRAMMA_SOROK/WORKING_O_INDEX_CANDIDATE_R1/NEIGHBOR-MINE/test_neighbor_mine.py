from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
#!/usr/bin/env python3
"""Real-package positive/severance/restore; author, not independent review."""
import argparse, json, subprocess, sys, tempfile, shutil
from pathlib import Path
from neighbor_mine import verify, require, read, sha, query as actual_query, blob as git_blob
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
    trusted=sha((root/"MANIFEST.json").read_bytes())
    def query(*args,**kwargs):return actual_query(*args,**kwargs,expected_manifest_sha256=trusted)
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
    with physical_connect(db) as c:c.execute("UPDATE criterion SET residual='counterfeit' WHERE id='CO-CIC-008.01'")
    m=read(root/"MANIFEST.json");m["payloads"]["neighbor_mine.sqlite"]={"bytes":db.stat().st_size,"sha256":sha(db.read_bytes())}
    (root/"MANIFEST.json").write_text(json.dumps(m));print("PROJECTED_RECORD_RED",cold(root,expect=False))
    db.write_bytes(before);(root/"MANIFEST.json").write_bytes(old);print("PROJECTED_RECORD_RESTORE",cold(root))
    with physical_connect(db) as c:
        v=json.loads(c.execute("SELECT payload FROM criterion WHERE id='CO-CIC-008.01'").fetchone()[0]);v["acceptance_candidate"]="counterfeit"
        c.execute("UPDATE criterion SET payload=? WHERE id='CO-CIC-008.01'",(json.dumps(v),))
    m=read(root/"MANIFEST.json");m["payloads"]["neighbor_mine.sqlite"]={"bytes":db.stat().st_size,"sha256":sha(db.read_bytes())};(root/"MANIFEST.json").write_text(json.dumps(m))
    try:query(root,"build","CO-CIC-008.01",expected_commit=source,expected_blob=blob)
    except ValueError as e:require(str(e)=="EXTERNAL_PACKAGE_MANIFEST_MISMATCH","B02_WRONG_QUERY_RED");print("B02_QUERY_AUTH_RED")
    else:raise ValueError("B02_QUERY_ACCEPTED_COUNTERFEIT")
    db.write_bytes(before);(root/"MANIFEST.json").write_bytes(old);print("B02_QUERY_RESTORE",query(root,"build","CO-CIC-008.01")["required"])
    for k,val in [("coverage",{"native_criteria":999,"effective_homespec_denominator":0}),("independent_review","INDEPENDENTLY_REVIEWED")]:
        m=read(root/"MANIFEST.json");m[k]=val
        with physical_connect(db) as c:c.execute("UPDATE meta SET value=? WHERE key=?",(json.dumps(val,ensure_ascii=False,separators=(",",":")),k))
        m["payloads"]["neighbor_mine.sqlite"]={"bytes":db.stat().st_size,"sha256":sha(db.read_bytes())};(root/"MANIFEST.json").write_text(json.dumps(m))
        err=cold(root,expect=False);require(("DERIVED_COVERAGE_MISMATCH" if k=="coverage" else "PACKAGE_AUTHORITY_PROMOTION") in err,"B02_WRONG_META_RED:"+err);print("B02_META_RED",err)
        db.write_bytes(before);(root/"MANIFEST.json").write_bytes(old);print("B02_META_RESTORE",cold(root))
    positive=verify(root,source,blob)
    routes=read(root/"source/CIC_PARTITIONS/paragraph_routes.json")
    require(positive["coverage"]["native_paragraph_routes"]==sum(map(len,routes.values())),"ROUTE_COUNT")
    with physical_connect(db) as c:
        for lane,rows in routes.items():
            require(c.execute("SELECT source_anchor FROM paragraph_route WHERE lane=? ORDER BY route_ordinal",(lane,)).fetchall()==[(v["source_anchor"],) for v in rows],"ROUTE_ANCHORS")
    print("ROUTE_MAP_POSITIVE",positive["coverage"]["native_route_counts_by_lane"])
    with physical_connect(db) as c:c.execute("DELETE FROM paragraph_route WHERE source_anchor='CO-L0004'")
    m=read(root/"MANIFEST.json");m["payloads"]["neighbor_mine.sqlite"]={"bytes":db.stat().st_size,"sha256":sha(db.read_bytes())}
    (root/"MANIFEST.json").write_text(json.dumps(m));print("ROUTE_SEVERANCE_RED",cold(root,expect=False))
    db.write_bytes(before);(root/"MANIFEST.json").write_bytes(old);print("ROUTE_RESTORE",cold(root))
    for oid,cid,mut in [
      ("CO-CIC-008","CO-CIC-008.01","Every performed activity that produces an unforeseen object establishes that object as the actor's original intention."),
      ("NEIGHBOR-CIC-005","NEIGHBOR-CIC-005.03","Visitor framing may authorize retroactive common-root completion regardless of conflicting branch-local history.")]:
        f=root/"source/CIC_PARTITIONS/obligations"/(oid+".json"); original=f.read_bytes()
        native=root/"source/CONSTITUTIVE_IMPLEMENTATION_COVERAGE_R1.json"; nb=native.read_bytes()
        x=next(v for v in json.loads(original)["criteria"] if v["id"]==cid)
        actual=query(root,"build",cid,detail=True,expected_commit=source,expected_blob=blob)
        require(actual["required"]==x["acceptance_candidate"] and actual["remaining_boundary"]==x["remaining_boundary"] and actual["native_status"]==x["criterion_status"] and actual["detail"]["native_dimensions"]==x["dimensions"],"B01_BUILD_CONSERVATION")
        js=r"""
import fs from 'node:fs';import {pathToFileURL} from 'node:url';
const [root,oid,cid,mut]=process.argv.slice(1);
const {planCicEdit,ENTRY}=await import(pathToFileURL(root+'/cic_partitions.mjs'));
const m=JSON.parse(fs.readFileSync(root+'/'+ENTRY,'utf8')),d=m.obligations.find(x=>x.id===oid);
const v=JSON.parse(fs.readFileSync(root+'/'+d.path,'utf8')),c=v.criteria.find(x=>x.id===cid);c.acceptance_candidate=mut;
const next=planCicEdit(m,{expected_snapshot:m.snapshot,replacements:[{kind:'obligations',id:oid,expected_blob:d.blob,value:v}]});
for(const [p,t] of Object.entries(next.files))fs.writeFileSync(root+'/'+p,t);
console.log(next.manifest.snapshot);
"""
        cp=subprocess.check_output(["node","--input-type=module","-e",js,str(root/"source"),oid,cid,mut],text=True).strip()
        require(cp!=read(root/"MANIFEST.json")["native_snapshot"],"B01_VERSION_NOT_CHANGED")
        m=read(root/"MANIFEST.json")
        for rel in [f.relative_to(root).as_posix(),native.relative_to(root).as_posix()]:
            data=(root/rel).read_bytes()
            m["payloads"][rel]={"bytes":len(data),"sha256":sha(data)}
            m["source_locks"][rel.removeprefix("source/")]={"bytes":len(data),"sha256":sha(data),"git_blob":git_blob(data)}
        (root/"MANIFEST.json").write_text(json.dumps(m))
        print("B01_VALID_REHASH_RED",cid,cp,cold(root,expect=False))
        f.write_bytes(original);native.write_bytes(nb);(root/"MANIFEST.json").write_bytes(old)
        print("B01_RESTORE",cid,cold(root))
        require(query(root,"build",cid,detail=True,expected_commit=source,expected_blob=blob)==actual,"B01_BUILD_RESTORE")
    try: query(root,"build","CO-CIC-008.01",expected_commit=wrong,expected_blob=blob)
    except ValueError as e: require(str(e)=="STALE_SOURCE_COMMIT","WRONG_QUERY_FAILURE");print("QUERY_STALE_RED",str(e))
    else: raise ValueError("STALE_QUERY_ACCEPTED")
    print("QUERY_RESTORE",query(root,"build","CO-CIC-008.01",expected_commit=source,expected_blob=blob)["required"])
    print("IMPACT_M16",query(root,"impact","M16",limit=1)["recorded_links_total"])
    with physical_connect(db) as c: native=json.loads(c.execute("SELECT raw FROM logical_cic").fetchone()[0])
    total=0;joints=0;missing=0
    for ob in native["obligations"]:
        for x in ob["criteria"]:
            q=query(root,"build",x["id"],detail=True)
            require(q["required"]==x["acceptance_candidate"],"B02_WIDE_BUILD_PROPOSITION")
            total+=1
            for loc in q["detail"]["recorded_refinement_scopes"]:
                require(not loc["unresolved_joints"],"B02_JOINT_UNRESOLVED:"+x["id"])
                joints+=len(loc["native_locator"]["joints"])
            missing+=sum(len(e.get("absent_native_fields",[])) for e in q["detail"]["recorded_receiving_links"])
    print("B02_WIDE_BUILD",total,"JOINT_MEMBERSHIPS",joints,"NATIVE_ABSENCES",missing)
    require(total==positive["coverage"]["native_criteria"],"B02_WIDE_COUNT")
    print("B02_IMPACT_COARSE",query(root,"impact","M16",limit=3)["additional_cluster_scope_total"])
print("AUTHOR_TRANSPORT_PACKAGE_ADVERSARIES_PASS; independent reviewer and external builder not exercised")
