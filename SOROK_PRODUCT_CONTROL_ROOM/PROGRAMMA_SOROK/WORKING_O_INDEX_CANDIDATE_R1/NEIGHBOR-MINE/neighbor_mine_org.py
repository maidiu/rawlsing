#!/usr/bin/env python3
"""Source-derived organization and versioned proposals. Native source remains the master."""
import argparse,copy,json,shutil,sqlite3,sys
from pathlib import Path
from neighbor_mine import authenticate_query,conn,dump,read,require,sha,blob,verify,GIT_ROOT
from neighbor_mine_r2 import rehash,validate as validate_r2
B03={"cut":"45589034bf85356ad0c8fcc0fa7127aaa927b502","path":GIT_ROOT+"NEIGHBOR-MINE/B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md","blob":"cf0a02de65232f3fd614997dd737e75dc5111504"}
GROUP="GROUP:B03:expressive_act_independent_receptions_optional_reentry"
SCHEMA="NEIGHBOR_MINE_ORGANIZATION_V1"
DDL="""CREATE TABLE org_object(id TEXT PRIMARY KEY,kind TEXT NOT NULL);
CREATE TABLE org_version(version TEXT PRIMARY KEY,object_id TEXT NOT NULL REFERENCES org_object(id),previous_version TEXT REFERENCES org_version(version),relation_type TEXT,grade TEXT NOT NULL,payload TEXT NOT NULL,provenance TEXT NOT NULL,UNIQUE(object_id,version));
CREATE TABLE org_head(object_id TEXT PRIMARY KEY REFERENCES org_object(id),version TEXT NOT NULL UNIQUE,FOREIGN KEY(object_id,version) REFERENCES org_version(object_id,version));
CREATE TABLE org_participant(version TEXT REFERENCES org_version(version),ordinal INTEGER NOT NULL,endpoint_id TEXT REFERENCES org_object(id),endpoint_version TEXT REFERENCES org_version(version),native_reference TEXT NOT NULL,role TEXT NOT NULL,binding_grade TEXT NOT NULL,PRIMARY KEY(version,ordinal));
CREATE UNIQUE INDEX org_successor ON org_version(previous_version) WHERE previous_version IS NOT NULL;
CREATE INDEX org_member ON org_participant(endpoint_id);
CREATE INDEX org_object_versions ON org_version(object_id);
CREATE INDEX org_relation_type ON org_version(relation_type);"""
TABLES=("org_object","org_version","org_head","org_participant")
def digest(x):return sha(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode())
def key(ns,x):return ns+":"+x
def loc(row):return dict(zip(("source_id","ordinal","coordinate","cut","path","blob"),row[:6]))
def raw_records(c,ns,roles,types):
    q="SELECT s.id,r.ordinal,r.coordinate,s.cut,s.path,s.blob,r.payload FROM r2_record r JOIN r2_source s ON r.source_id=s.id WHERE s.namespace=?";args=[ns]
    if roles:q+=" AND s.role IN ("+",".join("?" for _ in roles)+")";args+=roles
    if types:q+=" AND r.record_type IN ("+",".join("?" for _ in types)+")";args+=types
    return [(loc(row),json.loads(row[-1])) for row in c.execute(q+" ORDER BY s.path,r.ordinal",args)]
class Graph:
    def __init__(self):self.objects={};self.versions=[];self.head={};self.members=[]
    def add(self,ident,kind,payload,grade,refs,typ=None,participants=()):
        require(bool(refs) and self.objects.get(ident,kind)==kind,"ORG_ID_OR_PROVENANCE")
        self.objects[ident]=kind;prior=self.head.get(ident)
        parts=[]
        for endpoint,role,pin in participants:
            ei=endpoint if endpoint in self.objects else None;ev=self.head.get(ei) if pin and ei else None
            parts.append((ei,ev,endpoint,role,"EXACT_PROJECTED_VERSION" if ev else "NATIVE_ID_ONLY_HISTORICAL_SCOPE" if ei else "UNRESOLVED_REFERENCE"))
        version=digest([ident,kind,prior,typ,grade,payload,refs,parts])
        self.versions.append((version,ident,prior,typ,grade,dump(payload),dump(refs)));self.head[ident]=version
        self.members.extend((version,i,*part) for i,part in enumerate(parts))
        return version
    def rows(self):return {"org_object":list(self.objects.items()),"org_version":self.versions,"org_head":list(self.head.items()),"org_participant":self.members}
def apply_field(x,a):
    f=a["field"]
    require(f not in ("id","record_type") and f in x and x[f]==a["expected_before"],"CO_B_EXPECTED_BEFORE:"+a["id"])
    x[f]=copy.deepcopy(a["replacement"])
def derive(bundle,c):
    m=read(bundle/"MANIFEST.json");locks=read(bundle/"r2_source_locks.json")
    g=Graph();criteria={};functions={};base={};r075="CO-B:B-CO-R075"
    def cref(path,selector):return {"cut":m["source_commit"],"path":GIT_ROOT+path,"blob":m["source_locks"][path]["git_blob"],"selector":selector}
    def cicref(o,sel):return cref("CIC_PARTITIONS/obligations/"+o+".json",sel)
    for ident,raw in c.execute("SELECT id,payload FROM original_function ORDER BY ordinal"):
        x=json.loads(raw);functions[ident]=x;g.add(key("FUNC",ident),"source_function",x,"NATIVE_REGISTRY_RECORD",[cref("01_SOURCE_OF_TRUTH_REGISTRY.json",ident)])
    for oid,raw in c.execute("SELECT id,payload FROM obligation ORDER BY ordinal"):
        o=json.loads(raw)
        for x in o["criteria"]:
            cid=x["id"];criteria[cid]=(o,x)
            g.add(key("CIC",cid),"source_criterion",x,"NATIVE_CRITERION",[cicref(oid,cid)])
    for ns,roles in [("CO-A",["BASE_PARTITION"]),("CO-B",["BASE_PARTITION"]),("NEIGHBOR-A",["TERMINAL_ROOT"]),("NEIGHBOR-B",["BASE_PARTITION","TERMINAL_ROOT"])]:
        for ref,x in raw_records(c,ns,roles,["CAPABILITY","REQUIREMENT"]):
            ident=key(ns,x["id"]);require(ident not in base,"DUPLICATE_SOURCE_ID:"+ident);base[ident]=(ref,x)
            g.add(ident,"source_"+x["record_type"].lower(),x,"NATIVE_BASE_OR_ROOT_NOT_EFFECTIVE",[ref])
    # Extend actual inherited replay over its seven remaining capability-field operations;
    # also reconstruct the exact R075 ancestry, cross-checking the inherited final parent.
    replay=read(bundle/"CO_B_SCOPED_EFFECTIVE_REPLAY.json")
    parents={key("CO-B",x["id"]):x for x in replay["projection"]["parents"]}
    cap_ids=[i for i,(ref,x) in base.items() if i.startswith("CO-B:") and x["record_type"]=="CAPABILITY"]
    states={i:copy.deepcopy(base[i][1]) for i in cap_ids+[r075]};refs={i:[base[i][0]] for i in states}
    outside=[];r075ids=[];amendments={}
    for path in locks["ordered_amendments"]["CO-B"]:
        for ref,a in raw_records(c,"CO-B",["ORDERED_AMENDMENT"],["FIELD_AMENDMENT","EFFECTIVE_REPLACEMENTS"]):
            if ref["path"]!=path:continue
            if a["record_type"]=="EFFECTIVE_REPLACEMENTS":
                for v in a.get("records",[]):
                    i=key("CO-B",v["id"])
                    if i in states:
                        for f,val in v["fields"].items():require(states[i][f]==val,"CO_B_EFFECTIVE_PROJECTION:"+i+":"+f)
                continue
            i=key("CO-B",a["target_id"]);require(a["id"] not in amendments,"AMENDMENT_ID_COLLISION");amendments[a["id"]]=ref
            if i not in states:continue
            old=g.head[i];apply_field(states[i],a);refs[i].append(ref)
            new=g.add(i,g.objects[i],copy.deepcopy(states[i]),"ORDERED_NATIVE_FIELD_REPLAY_AUTHOR_SCOPE",list(refs[i]))
            # A judgment's identity is the original amendment identity, NOT endpoint+grade.
            g.add("JUDGMENT:CO-B:"+a["id"],"judgment",{"native_amendment":a,"before_version":old,"after_version":new},"NATIVE_ORDERED_AMENDMENT_RECORD",[ref],"native_field_replacement",[(i,"amended_source_identity",False)])
            if i==r075:r075ids.append(a["id"])
            else:outside.append((a["id"],a["target_id"],a["field"]))
    expected=[(a["id"],a["target_id"],a["field"]) for a in replay["unapplied_field_amendments"] if a["target_record_type"]=="CAPABILITY"]
    require(len(expected)==len(replay["unapplied_field_amendments"]) and expected==outside,"CO_B_OUTSIDE_SCOPE_MISMATCH")
    require(states[r075]==parents[r075]["effective_parent"] and r075ids==[a["id"] for a in parents[r075]["applied_amendments"]],"R075_INHERITED_REPLAY_MISMATCH")
    for i in cap_ids:
        if len(refs[i])==1:g.add(i,g.objects[i],states[i],"UNCHANGED_CAPABILITY_AFTER_REPLAY_AUTHOR_SCOPE",refs[i])
    for i,x in parents.items():
        if i==r075:continue
        ref,raw=base[i];require(ref["blob"]==x["base_blob"],"PARENT_BASE_BLOB")
        g.add(i,"source_requirement",x["effective_parent"],"INHERITED_PARENT_REPLAY_AUTHOR_SCOPE",[ref]+[amendments[a["id"]] for a in x["applied_amendments"]])
    # Required navigation and recorded evidence are separate objects; no actual-side match is manufactured.
    for i in cap_ids:
        x=states[i];members=x["constituent_requirement_ids"]
        require(all(key("CO-B",j) in parents for j in members),"CAPABILITY_CONSTITUENT")
        g.add("REL:"+i+":constituents","relation",{"native_members":members,"actual_realization":None},"NATIVE_SPEC_MEMBERSHIP_NOT_REALIZATION",[{"projected_version":g.head[i]}],"native_capability_membership",[(i,"capability",True)]+[(key("CO-B",j),"requirement",True) for j in members])
        for n,d in enumerate(x.get("essential_dependencies",[])):
            g.add("REL:"+i+":dependency:"+str(n),"relation",{"native_dependency":d,"actual_correspondence":None,"qualification":"Scoped related-function navigation; not universal conjunction."},"NATIVE_REQUIRED_RELATION_ACTUAL_UNASSESSED",[{"projected_version":g.head[i]}],"native_scoped_required_relationship",[(i,"capability",True)]+[(key("CO-B",j),"related_requirement",True) for j in d.get("requirement_ids",[])])
    for ns in ("NEIGHBOR-A","NEIGHBOR-B"):
        for ref,x in raw_records(c,ns,["ORDERED_AMENDMENT"],["AB_CORRESPONDENCE"]):
            aa=x.get("a_requirement_ids",x.get("A_requirement_ids",[]));bb=x.get("b_requirement_ids",x.get("B_requirement_ids",[]))
            g.add("CMP:"+ns+":"+x["id"],"comparison",x,"NATIVE_HISTORICAL_COMPARISON_NOT_CURRENT_ADJUDICATION",[ref],"native_ab_correspondence",[(key("NEIGHBOR-A",j),"A_requirement",False) for j in aa]+[(key("NEIGHBOR-B",j),"B_requirement",False) for j in bb])
    # B03 is an existing independent candidate receipt. This is a pinned source adapter, not new semantic authorship.
    text=(bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md").read_text()
    lines=text.splitlines()
    def exact(fragment):
        rows=[(n+1,s) for n,s in enumerate(lines) if fragment in s]
        require(len(rows)==1,"B03_ANCHOR:"+fragment)
        return {**B03,"line":rows[0][0],"exact_text":rows[0][1]}
    group_anchor=exact("Proposal only: grouping expressive act/independent reception/optional reentry")
    movement_anchor=group_anchor
    b03_members=[]
    for fragment,ids in [
      ("- CO-CIC-014.01/.03/.04",["CO-CIC-014.01","CO-CIC-014.03","CO-CIC-014.04"]),
      ("- CO-CIC-029.03/.05",["CO-CIC-029.03","CO-CIC-029.05"]),
      ("- NEIGHBOR-CIC-012.02/.03/.04",["NEIGHBOR-CIC-012.02","NEIGHBOR-CIC-012.03","NEIGHBOR-CIC-012.04"])]:
        ref=exact(fragment)
        for cid in ids:
            require(cid in criteria,"B03_CIC_ID:"+cid);b03_members.append((key("CIC",cid),ref))
    specs=[("CO-A:CO-A-R54","fa8622999a16b512b69e6cb4c2dfa143fa38fd21","line:32"),(r075,"4f40f0eb67efd12acb4c9c3b93f618e2a1f0d4fb","/records/34"),("NEIGHBOR-A:NEI-A-R052","829c68da07c382ed1f24b28d686e17040e772982","/records/75"),("NEIGHBOR-B:NB-R062","2ca15a26f1b5bac6f88630bbff62331a9f330904","line:29")]
    spec_anchor=exact("- Actual R2 source-coordinate rows:")
    for ident,expected_blob,coordinate in specs:
        ref,_=base[ident];require(ref["blob"]==expected_blob and ref["coordinate"]==coordinate and expected_blob in spec_anchor["exact_text"],"B03_SPEC_LOCATOR:"+ident)
        b03_members.append((ident,spec_anchor))
    correction=exact("**Real revision that must survive any grouping:**")
    group_payload={"label":"Expressive act, independent receptions, optional reentry","definition":"B03 proposed joint construction investigation; not a semantic equivalence or a mandatory sequence.","membership_types":["candidate_group_membership"],"trigger":["Remaining effective replay","Actual consumer or implementation evidence change","Consequential construction-front choice"],"unresolved_question":"Distinguish current self-reception from later formation, actual event from renderer exposure, and independent actor/visitor receipt; compare effective source and actual first consumers before synthesis.","prospective_utility":"Joint expressive, sensory and reception construction with optional reentry; preserve lawful nulls and differing thresholds.","receiving_owner":"Existing competent G4/HOME owners; B03 is proposed, not received."}
    g.add(GROUP,"group",group_payload,"B03_PROVISIONAL_GROUP_NOT_SEMANTIC_RECEIVING",[group_anchor,correction])
    for ident,ref in b03_members:
        g.add("MEM:B03:"+ident,"membership",{"reason":ref["exact_text"],"force":"B03 enumerated candidate lead; no equivalent requirement or actual causal claim"},"B03_PROPOSED_MEMBERSHIP",[ref,{"projected_version":g.head[ident]}],"candidate_group_membership",[(GROUP,"group",True),(ident,"member",True)])
    g.add("REL:B03:required_movement","relation",{"native_proposal":movement_anchor["exact_text"],"actual_correspondence":None,"qualification":"Candidate multi-participant causal question; no compulsory sequence or implementation claim."},"B03_PROPOSED_REQUIRED_RELATION_ACTUAL_UNASSESSED",[movement_anchor], "candidate_required_movement",[(GROUP,"group",True)]+[(i,"source_lead",True) for i,_ in b03_members])
    # Discover navigation from actual native records, not lexical matching or causal inference.
    for ident,_ in b03_members:
        if not ident.startswith("CIC:"):continue
        cid=ident[4:];o,x=criteria[cid]
        for f in o["function_refs"]:
            require(f in functions,"FUNCTION_REF_UNKNOWN")
            g.add("NAV:B03:"+cid+":"+f+":cluster","relation",{"basis":"obligation.function_refs","criterion":cid,"scope":"Coarse member-to-function navigation; not dependency"},"COARSE_GROUP_FUNCTION_LEAD",[cicref(o["id"],"function_refs")],"group_function_navigation",[(GROUP,"group",True),(ident,"member",True),(key("FUNC",f),"function",True)])
        for n,e in enumerate(x["evidence"]):
            f=e["original_id"];require(f in functions,"EVIDENCE_FUNCTION_UNKNOWN")
            g.add("NAV:B03:"+cid+":"+str(n)+":direct","relation",{"basis":"criterion.evidence","native_evidence":e,"scope":"Recorded evidence, not current actual consumer proof"},"DIRECT_RECORDED_GROUP_EVIDENCE",[cicref(o["id"],cid+"/evidence/"+str(n))],"group_function_navigation",[(GROUP,"group",True),(ident,"member",True),(key("FUNC",f),"function",True)])
    from neighbor_mine_effective import extend
    neighbor_effective=extend(bundle,c,g,raw_records)
    counts={"neighbor_effective":neighbor_effective,"objects":len(g.objects),"versions":len(g.versions),"participants":len(g.members),"co_b_capabilities":len(cap_ids),"co_b_capability_field_replacements":len(outside),"co_b_parent_records":len(parents),"native_ab_comparisons":sum(k=="comparison" for k in g.objects.values()),"b03_members":len(b03_members),"r075_ordered_amendments":r075ids,"unresolved_native_participant_refs":sum(x[2] is None for x in g.members)}
    return g,counts,outside
def meta(bundle,counts,outside):
    return {"schema":SCHEMA,"source_lock_sha256":sha((bundle/"r2_source_locks.json").read_bytes()),"counts":counts,"capability_amendments":[list(v) for v in outside],"scope":"Derived organization, source-qualified author replay and B03 proposed grouping; no new semantic or protected receiving, actual relation proof, or separate deferred backlog. CO-A effective adapter and CO-B auxiliary scope remain outstanding; NEIGHBOR A/B author replay at pinned source scope."}
def materialize(bundle,b03):
    require(not (bundle/"ORG_MANIFEST.json").exists(),"ORG_ALREADY_MATERIALIZED")
    require(blob(b03.read_bytes())==B03["blob"],"B03_BLOB")
    shutil.copyfile(b03,bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md")
    for n in ("neighbor_mine_org.py","test_neighbor_mine_org.py","neighbor_mine_effective.py","test_neighbor_mine_effective.py"):shutil.copyfile(Path(__file__).with_name(n),bundle/n)
    c=conn(bundle/"neighbor_mine.sqlite",False);g,counts,outside=derive(bundle,c)
    with c:
        c.executescript(DDL)
        for t,rows in g.rows().items():
            if rows:c.executemany("INSERT INTO "+t+" VALUES("+",".join("?" for _ in rows[0])+")",rows)
    c.close();(bundle/"ORG_MANIFEST.json").write_text(json.dumps(meta(bundle,counts,outside),indent=2)+"\n");rehash(bundle)
def validate(bundle,lock):
    require(sha((bundle/"r2_source_locks.json").read_bytes())==lock,"ORG_LOCK")
    require(blob((bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md").read_bytes())==B03["blob"],"B03_BLOB")
    c=conn(bundle/"neighbor_mine.sqlite")
    require(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"ORG_DB_INTEGRITY")
    g,counts,outside=derive(bundle,c)
    for t,rows in g.rows().items():require(set(c.execute("SELECT * FROM "+t))==set(rows) and c.execute("SELECT count(*) FROM "+t).fetchone()[0]==len(rows),"ORG_ROUNDTRIP:"+t)
    result=meta(bundle,counts,outside);require(result==read(bundle/"ORG_MANIFEST.json"),"ORG_META");c.close();return result
def trusted(bundle,expected):
    m=authenticate_query(bundle,expected);require(sha((bundle/"ORG_MANIFEST.json").read_bytes())==m["payloads"]["ORG_MANIFEST.json"]["sha256"],"ORG_METADATA_HASH")
    return conn(bundle/"neighbor_mine.sqlite")
def current(c,i,expand=False):
    row=c.execute("SELECT o.kind,v.version,v.previous_version,v.relation_type,v.grade,v.payload,v.provenance FROM org_object o JOIN org_head h ON h.object_id=o.id JOIN org_version v ON v.version=h.version WHERE o.id=?",(i,)).fetchone()
    require(row is not None,"ORG_ID_NOT_LOCATED_NO_ABSENCE_CLAIM:"+i)
    k,v,p,t,g,data,refs=row;out={"id":i,"kind":k,"version":v,"previous_version":p,"relation_type":t,"grade":g,"provenance":json.loads(refs)}
    if expand:out["payload"]=json.loads(data)
    return out
def resolve(c,i):
    if i is None:return None
    for x in (i,"CIC:"+i,"FUNC:"+i):
        if c.execute("SELECT 1 FROM org_object WHERE id=?",(x,)).fetchone():return x
    raise ValueError("ORG_FOCUS_NOT_LOCATED_NO_ABSENCE_CLAIM:"+i)
def related(c,i,limit,offset):
    return [current(c,r[0]) for r in c.execute("SELECT DISTINCT v.object_id FROM org_participant p JOIN org_version v ON v.version=p.version JOIN org_head h ON h.version=v.version WHERE p.endpoint_id=? ORDER BY v.object_id LIMIT ? OFFSET ?",(i,limit,offset))]
def groups(c,i):
    if i is None:return [x[0] for x in c.execute("SELECT id FROM org_object WHERE kind='group' ORDER BY id")]
    if current(c,i)["kind"]=="group":return [i]
    return [x[0] for x in c.execute("""SELECT DISTINCT g.endpoint_id FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_participant g ON g.version=p.version AND g.role='group' JOIN org_object o ON o.id=g.endpoint_id AND o.kind='group' WHERE p.endpoint_id=? ORDER BY g.endpoint_id""",(i,))]
def opportunity(c,i,lane,limit,offset):
    group=current(c,i,True);members=[]
    for rid,eid in c.execute("""SELECT v.object_id,p.endpoint_id FROM org_head h JOIN org_version v ON v.version=h.version JOIN org_participant g ON g.version=v.version AND g.role='group' JOIN org_participant p ON p.version=v.version AND p.role='member' WHERE g.endpoint_id=? AND v.relation_type IN (SELECT value FROM json_each(?,'$.membership_types')) ORDER BY v.object_id""",(i,dump(group["payload"]))):
        if lane and eid.startswith("CIC:") and not eid.startswith("CIC:"+lane+"-"):continue
        if lane and not eid.startswith("CIC:") and not eid.startswith(lane+"-"):continue
        q=current(c,eid);membership=current(c,rid,True)
        if eid.startswith("CIC:"):
            row=c.execute("SELECT native_status,residual FROM criterion WHERE id=?",(eid[4:],)).fetchone();q["native_status"],q["remaining_boundary"]=row
        members.append({"member":q,"membership":membership})
    return {"opportunity_id":digest(["DEFERRED_MULCH",group["version"],[m["membership"]["version"] for m in members]]),"group":group,"member_count_at_scope":len(members),"members":members[offset:offset+limit],"trigger":group["payload"]["trigger"],"scope":"Source-anchored proposed movement, not new open-task inventory or semantic synthesis; prioritize through substantive review against other residuals."}
def query(bundle,cmd,ident=None,lane=None,limit=5,offset=0,expected=None,focus=None,expand=False):
    require(1<=limit<=30 and offset>=0,"ORG_QUERY_BOUND");c=trusted(bundle,expected);i=resolve(c,focus if cmd=="frontier" else ident)
    data={"scope":"AUTHENTICATED_PINNED_DERIVED_ORGANIZATION_NOT_REALIZATION","focus":i}
    if cmd in ("frontier","impact"):data["deferred_mulch"]=[opportunity(c,g,lane,limit,offset) for g in groups(c,i)[:limit]]
    else:
        data["object"]=current(c,i,expand);data["relationships"]=related(c,i,limit,offset)
        data["groups"]=[current(c,g) for g in groups(c,i)[:limit]]
        data["ancestry"]=[dict(zip(("version","previous_version","grade"),x)) for x in c.execute("SELECT version,previous_version,grade FROM org_version WHERE object_id=? ORDER BY rowid",(i,))]
        data["participants"]=[dict(zip(("endpoint_id","endpoint_version","native_reference","role","binding_grade"),x)) for x in c.execute("SELECT endpoint_id,endpoint_version,native_reference,role,binding_grade FROM org_participant WHERE version=? ORDER BY ordinal",(data["object"]["version"],))]
    if i and i.startswith(("CO-A:","CO-B:","NEIGHBOR-A:","NEIGHBOR-B:")):
        data["historical_comparisons"]=[x for x in related(c,i,limit,offset) if x["kind"]=="comparison"]
    c.close();return data
# Record-level proposal mechanics, isolated from any authoritative source write. Preview is the only public RECEIVE.
def prepare_delta(c,p):
    i=p["identity"];kind=p["kind"];require(i.startswith("PROPOSAL:") and kind in ("group","membership","comparison","relation"),"RECEIVE_PROPOSAL_SCOPE")
    require(p["grade"]=="PROVISIONAL_ORGANIZATION_PROPOSAL","RECEIVE_AUTHORITY_PROMOTION")
    row=c.execute("SELECT version FROM org_head WHERE object_id=?",(i,)).fetchone();old=row[0] if row else None
    require(old==p["expected_version"],"RECEIVE_EXPECTED_BEFORE_CONFLICT")
    basis=p["basis_versions"];ancestry=p["ancestor_versions"]
    require(basis and ancestry and (old is None or old in ancestry),"RECEIVE_ANCESTRY_OR_BASIS_REQUIRED")
    for v in basis+ancestry:require(c.execute("SELECT 1 FROM org_version WHERE version=?",(v,)).fetchone(),"RECEIVE_UNKNOWN_VERSION")
    dest=current(c,p["existing_receiving_record"]);require(dest["kind"].startswith("source_"),"RECEIVE_COMPETENT_EXISTING_RECORD_REQUIRED")
    parts=[]
    for x in p["participants"]:
        q=current(c,x["id"]);require(q["version"]==x["expected_version"],"RECEIVE_PARTICIPANT_VERSION_CONFLICT")
        parts.append((x["id"],q["version"],x["id"],x["role"],"PROVISIONAL_EXACT_VERSION_PROPOSAL"))
    refs=[{"basis_versions":basis,"ancestor_versions":ancestry,"existing_receiving_record":dest["id"]}]
    payload=p["payload"];v=digest([i,kind,old,p["relation_type"],p["grade"],payload,refs,parts])
    return {"identity":i,"kind":kind,"expected_version":old,"version_row":[v,i,old,p["relation_type"],p["grade"],dump(payload),dump(refs)],"participant_rows":[[v,n,*x] for n,x in enumerate(parts)],"receiving_record":dest,"status":"PROPOSED_NOT_RECEIVED"}
def apply_disposable_delta(c,d):
    """Testable append-only logical receiving in a disposable transaction; never callable as a common-source write."""
    i=d["identity"];v=d["version_row"][0];row=c.execute("SELECT version FROM org_head WHERE object_id=?",(i,)).fetchone();old=row[0] if row else None
    if old==v:
        require(list(c.execute("SELECT * FROM org_version WHERE version=?",(v,)).fetchone())==d["version_row"] and [list(x) for x in c.execute("SELECT * FROM org_participant WHERE version=? ORDER BY ordinal",(v,))]==d["participant_rows"],"RECEIVE_IDEMPOTENT_CONTENT_CONFLICT");return "ALREADY_APPLIED"
    require(old==d["expected_version"] and i.startswith("PROPOSAL:") and d["version_row"][4]=="PROVISIONAL_ORGANIZATION_PROPOSAL","RECEIVE_EXPECTED_BEFORE_OR_AUTHORITY")
    if old is None:c.execute("INSERT INTO org_object VALUES(?,?)",(i,d["kind"]))
    c.execute("INSERT INTO org_version VALUES(?,?,?,?,?,?,?)",d["version_row"])
    c.executemany("INSERT INTO org_participant VALUES(?,?,?,?,?,?,?)",d["participant_rows"])
    if old:c.execute("UPDATE org_head SET version=? WHERE object_id=? AND version=?",(v,i,old))
    else:c.execute("INSERT INTO org_head VALUES(?,?)",(i,v))
    return "APPENDED"
def receive_preview(bundle,p,expected):
    c=trusted(bundle,expected);require(p["base_manifest_sha256"]==expected,"RECEIVE_BASE_MISMATCH")
    out=prepare_delta(c,p);c.close();return out
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True)
    q=s.add_parser("materialize");q.add_argument("bundle",type=Path);q.add_argument("b03",type=Path)
    q=s.add_parser("validate");q.add_argument("bundle",type=Path);q.add_argument("--expected-lock-sha256",required=True)
    q=s.add_parser("receive");q.add_argument("bundle",type=Path);q.add_argument("proposal",type=Path);q.add_argument("--expected-package-manifest-sha256",required=True)
    a=p.parse_args()
    if a.cmd=="materialize":materialize(a.bundle.resolve(),a.b03.resolve())
    elif a.cmd=="validate":print(dump(validate(a.bundle.resolve(),a.expected_lock_sha256)))
    else:print(dump(receive_preview(a.bundle.resolve(),read(a.proposal),a.expected_package_manifest_sha256)))
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error) as e:print("REFUSED:",e,file=sys.stderr);sys.exit(1)
