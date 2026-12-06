from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
import argparse,copy,json,sqlite3,shutil,tempfile
from pathlib import Path
from neighbor_mine import require,sha,read
from neighbor_mine_org import validate,query,conn,GROUP,current
from neighbor_mine_effective import apply_requirement
p=argparse.ArgumentParser();p.add_argument("bundle",type=Path);p.add_argument("--expected-lock-sha256",required=True);a=p.parse_args();root=a.bundle.resolve()
m=validate(root,a.expected_lock_sha256);counts=m["counts"]["neighbor_effective"];digest=sha((root/"MANIFEST.json").read_bytes())
expected={"NEIGHBOR-A":(105,23,81,112,33,21,183,558,547,None),"NEIGHBOR-B":(149,33,223,316,18,41,91,746,744,742)}
keys=("requirements","capabilities","requirement_amendments","field_replacements","statement_replacements","appended_constituents","source_claim_additions","constituent_records","full_scope_references","unique_adjudicable_identities")
for ns,values in expected.items():require(tuple(counts[ns][k] for k in keys)==values,"NEI_EXACT_DENOMINATORS:"+ns)
print("NEI_EFFECTIVE_POSITIVE",json.dumps(counts))
for ident in ("NEIGHBOR-A:NEI-A-R052","NEIGHBOR-B:NB-R062","NEIGHBOR-B:NB-R013","NEIGHBOR-B:NB-R063","NEIGHBOR-B:NB-R036"):
    q=query(root,"build",ident,expected=digest,expand=True);require(q["object"]["grade"]=="ORDERED_NEIGHBOR_NATIVE_REPLAY_AUTHOR_SCOPE" and len(q["ancestry"])>=2,"NEI_EFFECTIVE_BUILD")
    print("NEI_EFFECTIVE_BUILD",ident,q["object"]["version"],len(q["ancestry"]))
q=query(root,"frontier",expected=digest,focus=GROUP,limit=20);members=q["deferred_mulch"][0]["members"]
for x in members:
    if x["member"]["id"].startswith("NEIGHBOR-"):
        require(x["membership"]["previous_version"] is not None and x["member"]["grade"]=="ORDERED_NEIGHBOR_NATIVE_REPLAY_AUTHOR_SCOPE","NEI_DEFERRED_REENTRY")
print("NEI_DEFERRED_REENTRY",q["deferred_mulch"][0]["opportunity_id"])
def refused(fn,word):
    try:fn()
    except ValueError as e:require(word in str(e),"WRONG_RED:"+str(e));print("NEI_RED",word)
    else:raise ValueError("NEI_NOT_REFUSED:"+word)
c=conn(root/"neighbor_mine.sqlite")
from neighbor_mine_org import raw_records
from collections import Counter
for ns in expected:
    ref,m=next((ref,x) for ref,x in raw_records(c,ns,["ORDERED_AMENDMENT"],["REQUIREMENT_AMENDMENT"]) if x["replace_fields"])
    r=next(x for ref,x in raw_records(c,ns,["BASE_PARTITION","TERMINAL_ROOT"],["REQUIREMENT"]) if x["id"]==m["requirement_id"])
    bad=copy.deepcopy(m);k=next(iter(bad["replace_fields"]))
    if ns=="NEIGHBOR-A":bad["replace_fields"][k]["predecessor"]="counterfeit before"
    else:bad["prior_fields"][k]="counterfeit before"
    refused(lambda:apply_requirement(ns,copy.deepcopy(r),bad,{},Counter()),"NEI_EXPECTED_BEFORE:")
c.close()
with tempfile.TemporaryDirectory() as td:
    b=Path(td)/"bundle";shutil.copytree(root,b);db=b/"neighbor_mine.sqlite";old=db.read_bytes()
    with physical_connect(db) as c:
        c.execute("UPDATE org_version SET payload='null' WHERE version=(SELECT version FROM org_head WHERE object_id='NEIGHBOR-A:NEI-A-R052')")
    refused(lambda:validate(b,a.expected_lock_sha256),"ORG_ROUNDTRIP:org_version")
    refused(lambda:query(b,"build","NEIGHBOR-A:NEI-A-R052",expected=digest),"QUERY_DB_HASH_MISMATCH")
    db.write_bytes(old);validate(b,a.expected_lock_sha256);print("NEI_REPLAY_RESTORE_PASS")
print("NEI_EFFECTIVE_AUTHOR_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE")
