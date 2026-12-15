from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
import argparse,copy,json,sqlite3,shutil,tempfile
from pathlib import Path
from neighbor_mine import require,sha
from neighbor_mine_org import GROUP,validate,query,conn,current,prepare_delta,apply_disposable_delta,receive_preview,apply_field
p=argparse.ArgumentParser();p.add_argument("bundle",type=Path);p.add_argument("--expected-lock-sha256",required=True);a=p.parse_args();root=a.bundle.resolve()
m=validate(root,a.expected_lock_sha256);n=m["counts"];digest=sha((root/"MANIFEST.json").read_bytes())
require(n["co_b_capabilities"]==38 and n["co_b_capability_field_replacements"]==7 and n["native_ab_comparisons"]==95 and n["b03_members"]==12,"ACTUAL_SCOPE")
require(n["r075_ordered_amendments"]==["B-D02-P022","B-D04-P023"],"R075_ANCESTRY")
print("ORG_POSITIVE",json.dumps(m))
for i in ("CO-CIC-014.04","NEIGHBOR-CIC-012.04"):
    q=query(root,"build",i,expected=digest);require(any(x["id"]==GROUP for x in q["groups"]),"CROSS_HOME_GROUP")
q=query(root,"frontier",expected=digest,focus=GROUP,limit=20);require(q["deferred_mulch"][0]["member_count_at_scope"]==12,"MULCH_SCOPE")
q=query(root,"impact","N08",expected=digest,limit=20);require(q["deferred_mulch"][0]["group"]["id"]==GROUP,"IMPACT_SCOPE")
q=query(root,"build","CO-B:B-CO-R075",expected=digest,expand=True);require(len(q["ancestry"])==3,"R075_HISTORY")
require("no separate later operation" in q["object"]["payload"]["minimum_genuine_realization"].lower() or "later" in q["object"]["payload"]["minimum_genuine_realization"].lower(),"R075_EFFECTIVE_THRESHOLD")
print("ORG_CROSS_HOME_DEFERRED_AND_IMPACT_PASS",q["object"]["version"])
c=conn(root/"neighbor_mine.sqlite");group=current(c,GROUP);source=current(c,"CO-B:B-CO-R075");j1=current(c,"JUDGMENT:CO-B:B-D02-P022");j2=current(c,"JUDGMENT:CO-B:B-D04-P023")
require(j1["grade"]==j2["grade"] and j1["id"]!=j2["id"],"DISTINCT_SAME_GRADE_JUDGMENTS")
# Actual same endpoint and grade: distinct native judgments coexist, not merged into an edge.
for j in (j1,j2):require(c.execute("SELECT endpoint_id FROM org_participant WHERE version=?",(j["version"],)).fetchone()[0]==source["id"],"SAME_ENDPOINT")
c.close()
def refused(fn,word):
    try:fn()
    except ValueError as e:require(word in str(e),"WRONG_RED:"+str(e));print("ORG_RED",word)
    else:raise ValueError("NOT_REFUSED:"+word)
proposal={"base_manifest_sha256":digest,"identity":"PROPOSAL:B03:TEST_ONLY_RECEIPT_DIFFERENTIATION","kind":"group","expected_version":None,"relation_type":None,"grade":"PROVISIONAL_ORGANIZATION_PROPOSAL","basis_versions":[j1["version"],j2["version"],source["version"]],"ancestor_versions":[group["version"]],"existing_receiving_record":source["id"],"payload":{"label":"TEST ONLY receipt vs later formation","membership_types":["candidate_group_membership"],"trigger":["effective reconstruction"],"qualification":"Disposable receiving fixture, not a new semantic determination."},"participants":[{"id":source["id"],"expected_version":source["version"],"role":"source_lead"}]}
delta=receive_preview(root,proposal,digest)
require(delta["status"]=="PROPOSED_NOT_RECEIVED","RECEIVE_PREVIEW")
promoted=copy.deepcopy(proposal);promoted["grade"]="PROTECTED_RECEIVED";refused(lambda:receive_preview(root,promoted,digest),"RECEIVE_AUTHORITY_PROMOTION")
with tempfile.TemporaryDirectory() as td:
    b=Path(td)/"bundle";shutil.copytree(root,b);db=b/"neighbor_mine.sqlite";old=db.read_bytes()
    c=conn(db,False);c.execute("BEGIN")
    require(apply_disposable_delta(c,delta,expected_base_manifest_sha256=digest)=="APPENDED","RECEIVE_APPEND")
    require(apply_disposable_delta(c,delta,expected_base_manifest_sha256=digest)=="ALREADY_APPLIED","RECEIVE_IDEMPOTENT")
    second=copy.deepcopy(proposal);second["expected_version"]=delta["version_row"][0];second["ancestor_versions"].append(second["expected_version"]);second["payload"]["label"]="TEST ONLY differentiated threshold"
    d2=prepare_delta(c,second);require(apply_disposable_delta(c,d2,expected_base_manifest_sha256=digest)=="APPENDED","RECEIVE_REVISION")
    require(current(c,second["identity"])["previous_version"]==delta["version_row"][0] and c.execute("SELECT count(*) FROM org_version WHERE object_id=?",(second["identity"],)).fetchone()[0]==2,"RECEIVE_ANCESTRY")
    refused(lambda:apply_disposable_delta(c,delta,expected_base_manifest_sha256=digest),"RECEIVE_EXPECTED_BEFORE_OR_AUTHORITY")
    c.rollback();c.close();require(db.read_bytes()==old,"RECEIVE_ROLLBACK_BYTES");validate(b,a.expected_lock_sha256);print("ORG_RECEIVE_APPEND_IDEMPOTENCE_CONFLICT_ANCESTRY_RESTORE_PASS")
    with physical_connect(db) as c:c.execute("DELETE FROM org_participant WHERE rowid=(SELECT min(rowid) FROM org_participant)")
    refused(lambda:validate(b,a.expected_lock_sha256),"ORG_ROUNDTRIP:org_participant")
    refused(lambda:query(b,"frontier",expected=digest,focus=GROUP),"QUERY_DB_HASH_MISMATCH")
    db.write_bytes(old);validate(b,a.expected_lock_sha256);print("ORG_SEVERANCE_RESTORE_PASS")
print("ORG_AUTHOR_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE")
