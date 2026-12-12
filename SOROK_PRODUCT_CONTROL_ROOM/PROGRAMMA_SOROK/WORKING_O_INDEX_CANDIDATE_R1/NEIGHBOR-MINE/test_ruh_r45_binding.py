"""Finite R3.2 strategy binding court on authenticated R45; no source/DB publication."""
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
def run(artifact,bootstrap,tmp):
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
    emit(stage="AUTHENTICATED_R45",archive=ARCHIVE,manifest=MANIFEST,db=DB,counts=counts)
    # The same B35 route was independently named by both HARMONIZERS; do not
    # substitute a nearby transformation merely to produce a green result.
    suffix="MINE_B35:ordinary_noninstrumental_activity_and_open_ends"
    matches=c.execute("SELECT id FROM org_object WHERE kind='transformation' AND (id=? OR id LIKE ?) ORDER BY id",(suffix,"%:"+suffix)).fetchall()
    if len(matches)!=1:
        emit(stage="BINDING_HELD",reason="B35_EXACT_ID_NOT_UNIQUE",matches=[x[0] for x in matches]);c.close();return
    target=matches[0][0];t=current(c,target)
    emit(stage="EXACT_NATIVE_BASIS",id=target,version=t["version"],grade=t["grade"],previous=t["previous_version"],movements=["RUH-10","RUH-17"])
    # Follow explicit current outgoing version pins only to find an existing
    # competent source record. No arbitrary source chosen and no inferred causality.
    queue=deque([(target,[])]);seen=set();dest=None
    while queue:
        ident,path=queue.popleft()
        if ident in seen:continue
        seen.add(ident)
        q=current(c,ident)
        if q["kind"].startswith("source_") and path:
            dest=(q,path);break
        if len(path)>=4:continue
        for eid,ev,role in c.execute("SELECT endpoint_id,endpoint_version,role FROM org_participant WHERE version=? AND endpoint_id IS NOT NULL AND endpoint_version IS NOT NULL ORDER BY ordinal",(q["version"],)):
            ep=current(c,eid)
            if ep["version"]==ev:queue.append((eid,path+[[ident,q["version"],role,eid,ev]]))
    if dest is None:
        emit(stage="RECEIVE_HELD",reason="NO_EXACT_CURRENT_OUTGOING_SOURCE_RECORD",basis=target,version=t["version"]);c.close();return
    source,path=dest
    emit(stage="RECEIVING_SOURCE_ROUTE",id=source["id"],version=source["version"],path=path,qualification="EXPLICIT_NAVIGATION_NOT_CAUSAL_AUTHORITY")
    c.close()
    # Same native package on a disposable transaction. No archive or source
    # change: rollback and exact byte identity are mandatory.
    c=conn(db,False);c.execute("BEGIN")
    ident="PROPOSAL:RUH:R3.2:B35:10_17"
    proposal={"base_manifest_sha256":MANIFEST,"identity":ident,"kind":"relation","expected_version":None,"relation_type":"proposed_strategic_native_basis","grade":"PROVISIONAL_ORGANIZATION_PROPOSAL","basis_versions":[t["version"],source["version"]],"ancestor_versions":[t["version"]],"existing_receiving_record":source["id"],"expected_receiving_version":source["version"],"payload":{"bootstrap_blob":BOOT,"movements":["RUH-10","RUH-17"],"basis":target,"scope":"Candidate navigation only; same-site acquired practice versus new object/possible end; generic end remains lawful without prior course; no grade change or hard dependency.","source_comments":[7640408365,7640413781,7640501482]},"participants":[{"id":target,"expected_version":t["version"],"role":"native_basis"},{"id":source["id"],"expected_version":source["version"],"role":"existing_source_record"}]}
    try:
        d=prepare_delta(c,proposal)
        refuse(lambda:apply_disposable_delta(c,d,expected_base_manifest_sha256="0"*64),"RECEIVE_BASE_MISMATCH")
        need(apply_disposable_delta(c,d,expected_base_manifest_sha256=MANIFEST)=="APPENDED","APPEND")
        need(apply_disposable_delta(c,d,expected_base_manifest_sha256=MANIFEST)=="ALREADY_APPLIED","IDEMPOTENCE")
        forward=participant_bindings(c,current(c,ident)["version"])
        need(any(x["native_reference"]==target and x["disposition"]=="EXACT_PIN_CURRENT" for x in forward),"FORWARD_PIN")
        reverse=c.execute("SELECT DISTINCT v.object_id FROM org_participant p JOIN org_version v ON v.version=p.version JOIN org_head h ON h.version=v.version WHERE p.endpoint_id=? AND p.endpoint_version=? AND v.object_id=?",(target,t["version"],ident)).fetchall()
        need(reverse==[(ident,)],"REVERSE_PIN")
        # Existing BUILD related() uses this same incoming current-head join.
        # Do not pretend the specialized reverse IMPACT reader knows this new role.
        wrong=json.loads(json.dumps(proposal));wrong["identity"]+=":WRONG";wrong["participants"][0]["expected_version"]=t["previous_version"] or source["version"]
        refuse(lambda:prepare_delta(c,wrong),"RECEIVE_PARTICIPANT_VERSION_CONFLICT")
        conflict=json.loads(json.dumps(proposal));conflict["payload"]["scope"]="conflicting proposal"
        refuse(lambda:prepare_delta(c,conflict),"RECEIVE_EXPECTED_BEFORE_CONFLICT")
        emit(stage="DISPOSABLE_BIDIRECTIONAL_PASS",proposal=ident,version=current(c,ident)["version"],basis=target,basis_version=t["version"],forward=True,reverse_current_head_join=True,wrong_base_refused=True,stale_or_wrong_pin_refused=True,idempotence=True,conflict_refused=True,qualification="PROVISIONAL_NATIVE_PROPOSAL_ONLY; SPECIALIZED_IMPACT_NOT_EXTENDED; NO STRATEGY_ADOPTION")
    finally:
        c.rollback();c.close()
    need(sha(db)==DB,"ROLLBACK_DATABASE_BYTES")
    emit(stage="ROLLBACK_PASS",db=DB,source_unchanged=True,grade_unchanged=True)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:run(Path(sys.argv[1]),Path(sys.argv[2]),Path(td))
