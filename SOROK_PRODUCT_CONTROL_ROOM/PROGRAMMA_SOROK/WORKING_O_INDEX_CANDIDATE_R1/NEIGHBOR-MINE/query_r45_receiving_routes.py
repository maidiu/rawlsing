"""Finite R45 actual receiving route discovery; no source/DB mutation."""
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
    # Exact current records, not fuzzy auto-adjudication. Keep output finite.
    terms=("rest","fatigue","bodily","recovery","ordinary_noninstrumental","historical_expression","affect","routine","method","generativity","contingent","temporal","indirect_efficacy","relation_object_higher_order")
    ids=[x[0] for x in c.execute("SELECT id FROM org_object WHERE kind='transformation' ORDER BY id")]
    emit(stage="TRANSFORMATION_NAVIGATION",ids=[i for i in ids if any(t in i.lower() for t in terms)])
    groups={"bodily_recovery":("rest","fatigue","bodily","recovery"),"plural_affect":("affect","generativity","relation_object_higher_order"),"method":("method","routine"),"new_ends":("ordinary_noninstrumental","historical_expression","indirect_efficacy")}
    for group,keys in groups.items():
        for ident in [i for i in ids if any(t in i.lower() for t in keys)]:
            r=current(c,ident,True);p=r["payload"];parts=participant_bindings(c,r["version"])
            emit(stage="NATIVE_RECORD",group=group,id=ident,version=r["version"],grade=r["grade"],adequacy=p.get("functional_adequacy"),remaining=str(p.get("remaining",p.get("remaining_transformation","")))[:1900],demonstrated=str(p.get("demonstrated_local_scope",""))[:1200],source_pins=[{"id":x["native_reference"],"role":x["role"],"version":x["asserted_endpoint"]["version"] if x["asserted_endpoint"] else None,"disposition":x["disposition"]} for x in parts if x["role"] in ("correspondence_basis","source_criterion","specified_native_constituent_scope","source_qualified_reconciliation_context")][:5])
    # Inspect existing archived historical input availability separately from native validity.
    wanted=["routine_spec_pins.json","routine_residuals.json","b13_receive_lock.json","NEIGHBOR_MINE_B13_EVIDENCE.zip","visitor_spec_pins.json","visitor_residuals.json","probe_visitor_mediation.py","visitor_mediation_probe_receipt.json","generative_spec_pins.json","generative_residuals.json","probe_generative_afterlife.py","generative_probe_receipt.json"]
    emit(stage="FRESH_INPUT_AVAILABILITY",exact_members={n:payloads.get(n) for n in wanted},b13_named_members=[n for n in payloads if "b13" in n.lower()][:30])
    c.close();need(sha(db)==DB,"READ_ONLY_DB_CHANGED")
    emit(stage="READ_ONLY_PASS",db=DB)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:run(Path(sys.argv[1]),Path(sys.argv[2]),Path(td))
