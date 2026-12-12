"""Conserving R46 native successor candidate from exact R45; no selected pointer change."""
import hashlib,json,os,sys,tempfile,zipfile,stat
from pathlib import Path,PurePosixPath
from collections import deque

ARCHIVE="b92560cd0b7608915b8b4f8e99707e008376078eb98584661498310e4b8c9e24"
MANIFEST="5ec267cbdc2bd105c9495f7aa3f78bcb03f525ad8ef2114035120aec43a61f12"
DB="e50592ce8ec971e022b0e1530fec6b21c5db780db62ae777153156646ce6466c"
BOOT="b4470f7c1a2acd794457dd34e7949b2dc1b309a8"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def gitblob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def emit(**data):
    print(json.dumps(data,sort_keys=True,ensure_ascii=True),flush=True)
def refuse(fn,reason):
    try:fn()
    except ValueError as e:
        need(reason in str(e),"WRONG_REFUSAL:"+str(e));return
    raise ValueError("NOT_REFUSED:"+reason)
def authenticate(artifact,bootstrap,tmp):
    need(gitblob(bootstrap)==BOOT,"BOOTSTRAP_BLOB")
    strat=json.loads(bootstrap.read_bytes())
    by={m["id"]:m for m in strat["movements"]}
    need(all(k in by for k in ("RUH-10","RUH-17")),"MOVEMENT_ID")
    candidates=[p for p in artifact.rglob("*.zip") if p.stat().st_size==204706814 and sha(p)==ARCHIVE]
    need(len(candidates)==1,"EXACT_R45_ARCHIVE_NOT_FOUND")
    with zipfile.ZipFile(candidates[0]) as z:
        names=z.namelist()
        need(len(names)==len(set(names)),"DUPLICATE_ZIP_PATH")
        for member in z.infolist():
            p=PurePosixPath(member.filename)
            need(not p.is_absolute() and ".." not in p.parts and "\\" not in member.filename and not stat.S_ISLNK(member.external_attr>>16),"UNSAFE_ZIP_PATH")
        need(z.testzip() is None,"ZIP_CRC")
        z.extractall(tmp)
    roots=[p.parent for p in tmp.rglob("MANIFEST.json") if sha(p)==MANIFEST]
    need(len(roots)==1,"EXACT_MANIFEST")
    root=roots[0]
    manifest=json.loads((root/"MANIFEST.json").read_bytes())
    payloads=manifest["payloads"]
    need(len(payloads)==1341,"PAYLOAD_COUNT")
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name!="MANIFEST.json"}
    # Only root MANIFEST is excluded; nested manifest files, if any, are payloads.
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p!=root/"MANIFEST.json"}
    need(actual==set(payloads),"PAYLOAD_SET")
    for n,d in payloads.items():
        p=root/n
        need(p.stat().st_size==d["bytes"] and sha(p)==d["sha256"],"PAYLOAD:"+n)
    db=root/"neighbor_mine.sqlite"
    need(sha(db)==DB,"DATABASE_HASH")
    sys.path.insert(0,str(root))
    from neighbor_mine_org import trusted,current,participant_bindings,related,prepare_delta,apply_disposable_delta,conn
    c=trusted(root,MANIFEST)
    need(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"DATABASE_INTEGRITY")
    counts={t:c.execute("SELECT count(*) FROM "+t).fetchone()[0] for t in ("org_object","org_version","org_head","org_participant")}
    need(counts["org_object"]==19833 and counts["org_version"]==25139 and counts["org_participant"]==79367,"R45_COUNTS")
    c.close()
    return root,manifest,counts

import copy,collections,shutil,sqlite3,zlib
ROUND="NAHAG_R46_SCOPED_RECOVERY_AFFECT_METHOD_ENDS"
PLAN_BLOB="8bdef7fa723d559d1ea4db21bd08d75c0dfc2c83"
EVIDENCE_BLOB="9aff35dd1eb1b151fd3ec67448b6f447dab67afe"
def build(artifact,bootstrap,out,source):
    with tempfile.TemporaryDirectory() as td:
        root,m,counts=authenticate(artifact,bootstrap,Path(td))
        from neighbor_mine import conn,dump
        from neighbor_mine_org import current,digest,participant_bindings,query
        from neighbor_mine_physical import table_digest
        planfile=source/"NAHAG_R46_decisions.json";ef=source/"NAHAG_R46_named_log_extracts.json"
        need(gitblob(planfile)==PLAN_BLOB and gitblob(ef)==EVIDENCE_BLOB,"RECEIVING_SOURCE_BLOB")
        plan=json.loads(planfile.read_bytes());ev=json.loads(ef.read_bytes())
        need(plan["round"]==ROUND and plan["base_manifest"]==MANIFEST and plan["base_db"]==DB,"PLAN_BASE")
        h=ev["H198"]["lines"];ie=ev["IE95"]["lines"]
        need(ev["H198"]["job"]==150416468805 and sum("H198_RECOVERY" in x and "'performed_rest': True" in x and "0.2895" in x for x in h)==2 and sum("H198_RECOVERY" in x and "'performed_rest': False" in x and "FATIGUE" in x for x in h)==2,"H198_MATCHED_RECEIPT")
        need(sum("test_actual_recovery_then_second_service_and_later_recruitment" in x and x.endswith("ok") for x in h)==2 and sum("test_elapsed_time_without_recovery_preserves_missed_opportunity" in x and x.endswith("ok") for x in h)==2 and any("FAILED (failures=2, errors=9)" in x for x in h),"H198_SCOPE")
        need(ev["IE95"]["job"]==150423564066 and sum("test_actual_recurrent_restorative_affect_through_both_compilers" in x and x.endswith("ok") for x in ie)==2 and sum("IE_C83_RESTORATIVE_AFFECT" in x for x in ie)==2,"IE95_SCOPE")
        for f in (planfile,ef,source/"apply_nahag_r46.py"):
            need(not (root/f.name).exists(),"PAYLOAD_COLLISION");shutil.copyfile(f,root/f.name)
        db=root/"neighbor_mine.sqlite";c=conn(db,False)
        old_heads=dict(c.execute("SELECT * FROM org_head"));old_obj=set(c.execute("SELECT * FROM org_object"));old_v=set(c.execute("SELECT * FROM org_version_nm"));old_p=set(c.execute("SELECT * FROM org_participant"))
        cas={t:set(c.execute("SELECT * FROM "+t)) for t in ("nm_payload","nm_chunk")}
        tables=[n for n, in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name") if n not in ("nm_chunk","nm_payload","meta","org_object","org_version_nm","org_head","org_participant") and not n.startswith("sqlite_")]
        source_before={t:table_digest(c,t) for t in tables}
        def direct():return {r[0] for r in c.execute("SELECT DISTINCT p.endpoint_id FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_version v ON v.version=h.version WHERE p.role='specified_constituent' AND v.relation_type='required_actual_correspondence'")}
        prior_direct=direct();need(len(prior_direct)==3255,"DIRECT_BASE")
        transforms=sorted(i for i,k in old_obj if k=="transformation");need(len(transforms)==272,"TRANSFORMATION_BASE")
        dist=collections.Counter(current(c,i,True)["payload"].get("functional_adequacy") for i in transforms)
        def parts(v):return list(c.execute("SELECT endpoint_id,endpoint_version,native_reference,role,binding_grade FROM org_participant WHERE version=? ORDER BY ordinal",(v,)))
        def row(prev,payload,refs,ps):
            ident=prev["id"];old=prev["version"];v=digest([ident,prev["kind"],old,prev["relation_type"],prev["grade"],payload,refs,ps])
            vr=(v,ident,old,prev["relation_type"],prev["grade"],dump(payload),dump(refs))
            pr=[(v,n,*q) for n,q in enumerate(ps)]
            return (ident,old,v,vr,pr)
        def apply(r,expected=None):
            ident,old,v,vr,pr=r;now=current(c,ident)
            need(expected is None or now["version"]==expected,"STALE_EXPECTED")
            if now["version"]==v:
                need(c.execute("SELECT * FROM org_version WHERE version=?",(v,)).fetchone()==vr and list(c.execute("SELECT * FROM org_participant WHERE version=? ORDER BY ordinal",(v,)))==pr,"IDEMPOTENCE_CONTENT");return "ALREADY_APPLIED"
            need(now["version"]==old,"HEAD_CHANGED")
            c.execute("INSERT INTO org_version VALUES (?,?,?,?,?,?,?)",vr);c.executemany("INSERT INTO org_participant VALUES (?,?,?,?,?,?,?)",pr)
            need(c.execute("UPDATE org_head SET version=? WHERE object_id=? AND version=?",(v,ident,old)).rowcount==1,"HEAD_CAS")
            return "APPLIED"
        rows=[];decisions=[];new={}
        for d in plan["decisions"]:
            ident="TRANSFORMATION:R87:"+d["suffix"];prev=current(c,ident,True)
            need(prev["version"]==d["expected"] and prev["kind"]=="transformation" and prev["payload"].get("functional_adequacy")==d["adequacy"],"EXPECTED_NATIVE_VERSION:"+ident)
            payload=copy.deepcopy(prev["payload"]);old_remaining=payload.get("remaining",payload.get("remaining_transformation",""))
            need(isinstance(old_remaining,str) and old_remaining,"MISSING_RESIDUAL:"+ident)
            payload["remaining"]=d["residual"]+"\nConserved predecessor requirements, subject only to the explicitly bounded H198/IE95 witness:\n"+old_remaining
            if "remaining_transformation" in payload:payload["remaining_transformation"]=payload["remaining"]
            if d.get("positive"):
                payload["demonstrated_local_scope"]=str(payload.get("demonstrated_local_scope",""))+" | R46: "+d["positive"]
            payload["prior_reconciliation_round"]=prev["payload"].get("reconciliation_round")
            payload["reconciliation_round"]=ROUND
            payload["R46_evidence_qualification"]={k:plan["evidence"][k] for k in d["refs"]}
            refs=prev["provenance"]+[{"round":ROUND,"base_manifest_sha256":MANIFEST,"previous_version":prev["version"],"decision_blob":PLAN_BLOB,"named_log_extracts_blob":EVIDENCE_BLOB,"sources":{k:plan["evidence"][k] for k in d["refs"]},"scope":"No grade change; named actual execution distinct from attributed extracted/source proposals."}]
            r=row(prev,payload,refs,parts(prev["version"]));rows.append(r);new[ident]=(r[1],r[2]);decisions.append({"id":ident,"before":r[1],"after":r[2],"grade":prev["grade"],"adequacy":d["adequacy"],"positive":d.get("positive"),"remaining_increment":d["residual"],"evidence":d["refs"]})
        need(len(new)==8,"DECISION_COUNT")
        c.execute("BEGIN")
        for r in rows:
            c.execute("SAVEPOINT preview");need(apply(r,expected=r[1])=="APPLIED","PREVIEW");need(apply(r)=="ALREADY_APPLIED","IDEMPOTENCE");refuse(lambda:apply(r,expected=r[1]),"STALE_EXPECTED");c.execute("ROLLBACK TO preview");c.execute("RELEASE preview");need(current(c,r[0])["version"]==r[1],"ROLLBACK_HEAD")
            need(apply(r,expected=r[1])=="APPLIED","COMMIT_APPEND")
        # Reconcile only explicit current shared composition membership. Historical
        # provenance and nonmember bindings stay untouched; no semantic re-adjudication.
        shared=("shared_construction_relationship","proposed_shared_construction_relationship")
        roles={"existing_transformation_exact_member","existing_transformation","qualified_closing_or_independent_member"}
        edges=[];held=[]
        for ident,old in sorted(old_heads.items()):
            if ident in new:continue
            ps=parts(old);affected=[q for q in ps if q[0] in new and q[1]==new[q[0]][0]]
            if not affected:continue
            prev=current(c,ident,True);typ=prev["relation_type"]
            eligible=[q for q in affected if typ in shared and q[3] in roles and q[4]=="EXACT_PROJECTED_VERSION"]
            if not eligible:
                held.append({"id":ident,"version":old,"roles":[q[3] for q in affected],"scope":"HISTORICAL_OR_OTHER_ROLE_NO_AUTOMATIC_REBIND"});continue
            replacements={q[0]:new[q[0]] for q in eligible}
            nxt=[(q[0],replacements[q[0]][1],*q[2:]) if q in eligible else q for q in ps]
            payload=copy.deepcopy(prev["payload"])
            for k in ("exact_member_versions","member_versions","current_member_versions"):
                if isinstance(payload.get(k),dict):
                    for target,(before,after) in replacements.items():
                        if payload[k].get(target)==before:payload[k][target]=after
            # Preserve asserted earlier evidence fields; explicitly qualify current
            # version pins rather than rewriting historical source/decision provenance.
            payload["R46_current_member_pin_reconciliation"]={k:{"before":v[0],"after":v[1]} for k,v in replacements.items()}
            refs=prev["provenance"]+[{"round":ROUND,"previous_version":old,"current_member_pin_reconciliation":payload["R46_current_member_pin_reconciliation"],"scope":"Same explicit shared membership; no causal, semantic or grade promotion."}]
            r=row(prev,payload,refs,nxt);edges.append({"id":ident,"before":r[1],"after":r[2],"members":payload["R46_current_member_pin_reconciliation"]})
            c.execute("SAVEPOINT preview");need(apply(r,expected=r[1])=="APPLIED","EDGE_PREVIEW");need(apply(r)=="ALREADY_APPLIED","EDGE_IDEMPOTENCE");refuse(lambda:apply(r,expected=r[1]),"STALE_EXPECTED");c.execute("ROLLBACK TO preview");c.execute("RELEASE preview");need(apply(r,expected=r[1])=="APPLIED","EDGE_APPEND")
        nv=set(c.execute("SELECT * FROM org_version_nm"));np=set(c.execute("SELECT * FROM org_participant"));nh=dict(c.execute("SELECT * FROM org_head"))
        need(old_obj==set(c.execute("SELECT * FROM org_object")) and old_v<=nv and old_p<=np,"NATIVE_CONSERVATION")
        need(len(nv)-len(old_v)==8+len(edges),"VERSION_COUNT")
        changed={i for i in old_heads if old_heads[i]!=nh[i]};need(changed==set(new)|{x["id"] for x in edges},"HEAD_CONSERVATION")
        need(all(cas[t]<=set(c.execute("SELECT * FROM "+t)) for t in cas),"CAS_CONSERVATION")
        need(all(table_digest(c,t)==v for t,v in source_before.items()),"SOURCE_TABLE_CONSERVATION")
        need(direct()==prior_direct and collections.Counter(current(c,i,True)["payload"].get("functional_adequacy") for i in transforms)==dist,"COVERAGE_OR_GRADE")
        need(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"SUCCESSOR_INTEGRITY")
        receipt={"round":ROUND,"base_manifest":MANIFEST,"base_db":DB,"plan_blob":PLAN_BLOB,"log_extracts_blob":EVIDENCE_BLOB,"decisions":decisions,"composition_successors":edges,"other_historical_bindings_held":held,"counts":{"objects":len(old_obj),"versions":len(nv),"participants":len(np),"new_versions":len(nv)-len(old_v),"new_participants":len(np)-len(old_p),"transformations":len(transforms),"direct":len(prior_direct),"uncompared":343,"distribution":dict(sorted(dist.items()))},"conservation":{"all_original_versions_participants":True,"all_original_cas_rows":True,"source_tables":len(tables),"wrong_expected_refusals":8+len(edges),"idempotent_repeats":8+len(edges),"savepoint_restore":True,"grade_promotions":0},"scope":plan["scope"],"runtime":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"zlib":zlib.ZLIB_VERSION}}
        m["nahag_r46"]=receipt;c.executemany("INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)",[(k,dump(v)) for k,v in m.items() if k!="payloads"]);c.commit();c.close()
        rp=root/"NAHAG_R46_receipt.json";rp.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        op=root/"ORG_MANIFEST.json";om=json.loads(op.read_bytes());om["counts"].update(objects=len(old_obj),versions=len(nv),participants=len(np),nahag_r46=receipt);op.write_text(json.dumps(om,ensure_ascii=False,indent=2)+"\n")
        for n in ("neighbor_mine.sqlite","ORG_MANIFEST.json",rp.name,planfile.name,ef.name,"apply_nahag_r46.py"):
            f=root/n;m["payloads"][n]={"bytes":f.stat().st_size,"sha256":sha(f)}
        (root/"MANIFEST.json").write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n")
        manifest=sha(root/"MANIFEST.json");db_hash=sha(db)
        # Cold actual existing reader; no new strategy or graph engine. Bound returned
        # payload sizes and verify the selected transformation and source route.
        for d in decisions:
            q=query(root,"build",d["id"],expected=manifest,limit=3,expand=True);need(q["object"]["version"]==d["after"],"COLD_BUILD")
        q=query(root,"impact",decisions[0]["id"],expected=manifest,limit=3);need(q["focus"]==decisions[0]["id"],"COLD_IMPACT")
        q=query(root,"frontier",focus=decisions[5]["id"],expected=manifest,limit=3);need(q["focus"]==decisions[5]["id"],"COLD_FRONTIER")
        need(sha(db)==db_hash,"COLD_DB_CHANGED")
        with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in sorted(["MANIFEST.json"]+list(m["payloads"])):
                zi=zipfile.ZipInfo(n,(2026,12,11,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(root/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        return receipt,{"archive":sha(out),"bytes":out.stat().st_size,"manifest":manifest,"db":db_hash,"db_bytes":db.stat().st_size,"payloads":len(m["payloads"])}
if __name__=="__main__":
    artifact,bootstrap,output,source=map(Path,sys.argv[1:5]);output.mkdir(parents=True,exist_ok=True)
    a=output/"R46_NATIVE.zip";b=output/"R46_VERIFY.zip"
    r,x=build(artifact,bootstrap,a,source);r2,y=build(artifact,bootstrap,b,source)
    need(x==y and r==r2,"NONDETERMINISTIC_SUCCESSOR");b.unlink()
    (output/"R46_receipt.json").write_text(json.dumps({"receipt":r,"publication":x},indent=2,ensure_ascii=False)+"\n")
    emit(stage="R46_NATIVE_CANDIDATE_PASS",publication=x,counts=r["counts"],conservation=r["conservation"],decisions=r["decisions"],edge_count=len(r["composition_successors"]),other_held=len(r["other_historical_bindings_held"]),runtime=r["runtime"])
