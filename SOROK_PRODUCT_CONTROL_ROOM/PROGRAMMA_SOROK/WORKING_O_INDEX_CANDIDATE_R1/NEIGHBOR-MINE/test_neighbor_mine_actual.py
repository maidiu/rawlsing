from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
import argparse,sqlite3,tempfile,shutil,json
from pathlib import Path
from neighbor_mine import require,sha
from neighbor_mine_org import validate,query,conn,current,participant_bindings
from neighbor_mine_actual import view,source_id,PKG
p=argparse.ArgumentParser();p.add_argument("bundle",type=Path);p.add_argument("--expected-lock-sha256",required=True);a=p.parse_args();root=a.bundle.resolve()
m=validate(root,a.expected_lock_sha256);n=m["counts"]["actual_implementation"];D=sha((root/"MANIFEST.json").read_bytes())
# Historical visitor-complete scope, plus exact later generative increment
# (generative_population_receipt.json blob ec060f7f9a58ad3357f6bcd19e985e8def5e3efd).
# Preserve the original baseline as a subtraction witness, rather than accepting
# a missing optional-stage build or redefining a larger current estate as R87.
g=n["generative"]
require(all(g[k]==v for k,v in {"relations":7,"named":0,"local_positive_relations":4,"source_boundaries":3,"local_adverse_relations":0,"comparisons":10,"constituent_comparisons":49,"explicit_unassessed_or_non_equivalent":16,"required_relations":49,"reused_required_relations":0,"states":0,"transformations":4}.items()),"ACTUAL_GENERATIVE_EXACT_SCOPE")
require(n["implementation_modules"]==77 and n["source_files"]==85 and n["actual_relation_witnesses"]-g["relations"]==82 and n["specified_parent_comparisons"]-g["comparisons"]==106 and n["specified_constituent_comparisons"]-g["constituent_comparisons"]==297 and n["required_relation_objects"]-g["required_relations"]==255 and n["actual_state_objects"]==4 and n["derived_proposed_transformations"]-g["transformations"]==33,"ACTUAL_DECLARED_SCOPE")
# Full restored historical slice: 89/116/346/304/37; no current universal claim.
c=conn(root/"neighbor_mine.sqlite");q=view(c);require(q["parents_with_this_proposed_correspondence"]==97 and q["constituents_with_this_proposed_correspondence"]==312 and q["objects_without_this_slice_witness"]>0,"ACTUAL_UNASSESSED_CONSERVATION");print("ACTUAL_R87_SCOPE",json.dumps({k:v for k,v in n.items() if k not in ("scope","execution")}),"SOURCE_OBJECTS",q["actual_source_objects"],"NO_NAMED_WITNESS",q["objects_without_this_slice_witness"],"BOUNDARY_ONLY",q["source_boundary_only_participants"],"NO_EITHER_RELATION",q["objects_without_either_relation_grade"])
for i in ("CO-A:CO-A-R54","CO-B:B-CO-R075","NEIGHBOR-A:NEI-A-R052","NEIGHBOR-B:NB-R062"):
    ident="CORRESPONDENCE:R87:B05:"+i;v=current(c,ident,True);require(v["payload"]["adequacy"]=="PARTIAL_BOUNDED_NOT_FULLY_ADJUDICATED","ACTUAL_FALSE_PROMOTION")
    pins=participant_bindings(c,v["version"]);require(pins[0]["asserted_endpoint"]["id"]==i and all(x["disposition"]=="EXACT_PIN_CURRENT" for x in pins),"ACTUAL_EXACT_PARTICIPANTS")
    require(view(c,i)["qualified_transformations"],"ACTUAL_SPEC_TO_TRANSFORMATION")
actual=source_id(PKG+"expectation_afterlife.py","own_vocal_reception")
v=view(c,actual,limit=20);require(any(x["id"].startswith("CORRESPONDENCE:R87:") for x in v["focused_relations_and_correspondence"]) and v["qualified_transformations"],"ACTUAL_REVERSE_TO_SPEC_AND_TRANSFORMATION")
for i in ("CO-A:CO-A-R12","CO-A:CO-A-R19","CO-A:CO-A-R112","CO-B:B-CO-R022","NEIGHBOR-A:NEI-A-R102","NEIGHBOR-B:NB-R139","NEIGHBOR-B:NB-R032"):
    v=current(c,"CORRESPONDENCE:R87:B06:"+i,True);require(v["payload"]["adequacy"]=="PARTIAL_BOUNDED_NOT_FULLY_ADJUDICATED" and view(c,i,limit=20)["qualified_transformations"],"B06_SCOPED_CORRESPONDENCE")
route=source_id(PKG+"routine_sources.py","routine_exercise_receipt")
rv=view(c,route,limit=20);require(any(x["id"]=="CORRESPONDENCE:R87:B06:NEIGHBOR-B:NB-R032" for x in rv["focused_relations_and_correspondence"]) and any(x["id"]=="TRANSFORMATION:R87:B06:project_free_ordinary_source" for x in rv["qualified_transformations"]),"B06_REVERSE_ROUTE")
require(current(c,"ACTUAL-REL:R87:B06:recurrent_project_admission_boundary")["grade"]=="ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY","B06_ROUTE_NOT_EXECUTION_INFLATION")
print("B06_BOTH_DIRECTIONS_AND_ROUTE_BOUNDARY_PASS")
require(q["named_sourcefree_witness_participants"]+q["source_boundary_only_participants"]+q["objects_without_either_relation_grade"]==q["actual_source_objects"],"B07_COVERAGE_PARTITION")
r="REQUIRED-REL:R87:B07:CO-B:B-CO-R121.04"
v=current(c,r,True);require(v["kind"]=="required_relation" and v["payload"]["native_statement"],"B07_NATIVE_REQUIRED_RELATION")
v=view(c,"CO-B:B-CO-R121.04",limit=20)
require(any(x["id"]=="ACTUAL-REL:R87:B07:feeding_materially_reproduces_power" for x in v["focused_relations_and_correspondence"]),"B07_LEAF_TO_ACTUAL")
require(any(x["id"]=="TRANSFORMATION:R87:B07:join_legitimacy_to_objective_reproduction" for x in v["qualified_transformations"]),"B07_LEAF_TO_RESIDUAL")
v=view(c,source_id(PKG+"food_power_reproduction.py","received_enacted_food_power"),limit=30)
require(any(x["id"]=="ACTUAL-REL:R87:B07:enacted_power_to_personal_receipt" for x in v["focused_relations_and_correspondence"]) and any(x["id"]=="ACTUAL-REL:R87:B07:received_power_to_revised_care_and_reentry" for x in v["focused_relations_and_correspondence"]),"B07_REVERSE_ACTUAL")
v=view(c,"ACTUAL-STATE:R87:B07:personal_power_receipt",limit=30)
require(any(x["id"]=="ACTUAL-REL:R87:B07:received_power_to_revised_care_and_reentry" for x in v["focused_relations_and_correspondence"]),"B07_STATE_REVERSE")
require(current(c,"ACTUAL-REL:R87:B07:absent_source_authority_boundary")["grade"]=="ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY","B07_NO_ABSENCE_PROMOTION")
print("B07_STATE_REQUIRED_RELATION_LEAF_AND_REVERSE_PASS")
print("ACTUAL_BOTH_DIRECTIONS_PASS")
q=query(root,"build",actual,expected=D,expand=True);require(q["object"]["payload"]["call_sites_grade"]=="STATIC_SYNTAX_ONLY_NOT_RESOLVED_OR_EXECUTED","ACTUAL_STATIC_NOT_CAUSAL")
c.close()
def red(fn,msg):
    try:fn()
    except ValueError as e:require(msg in str(e),"ACTUAL_WRONG_RED:"+str(e));print("ACTUAL_RED",msg)
    else:raise ValueError("ACTUAL_RED_ACCEPTED:"+msg)
with tempfile.TemporaryDirectory() as t:
    b=Path(t)/"bundle";shutil.copytree(root,b);db=b/"neighbor_mine.sqlite"
    f=b/"actual_source"/(PKG+"expectation_afterlife.py");raw=f.read_bytes();f.write_bytes(raw+b"\n# corruption")
    red(lambda:validate(b,a.expected_lock_sha256),"ACTUAL_SOURCE_BYTES");f.write_bytes(raw);validate(b,a.expected_lock_sha256)
    old=db.read_bytes()
    with physical_connect(db) as d:d.execute("DELETE FROM org_participant WHERE version=(SELECT version FROM org_head WHERE object_id='ACTUAL-REL:R87:own_vocal_evidence')")
    red(lambda:validate(b,a.expected_lock_sha256),"ORG_ROUNDTRIP:org_participant");red(lambda:query(b,"build",actual,expected=D),"QUERY_DB_HASH_MISMATCH")
    db.write_bytes(old);validate(b,a.expected_lock_sha256)
print("ACTUAL_R87_AUTHOR_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE")
