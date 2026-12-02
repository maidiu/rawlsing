from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
"""Local documentary qualification; no organism execution or independent receipt."""
from pathlib import Path
import json,sqlite3,tempfile,shutil
from neighbor_mine_org import validate,participant_bindings,current,query
from neighbor_mine_actual import view,source_id,PKG
from neighbor_mine_r2 import rehash
from neighbor_mine import sha
b=Path(__file__).resolve().parent; lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock)
c=physical_connect(b/'neighbor_mine.sqlite');p=json.loads((b/'wage_spec_pins.json').read_text());q=view(c,limit=30)
assert len(p)==40 and q['parents_with_this_proposed_correspondence']==40 and q['constituents_with_this_proposed_correspondence']==103
assert q['named_sourcefree_witness_participants']==83 and q['source_boundary_only_participants']==10 and q['objects_without_either_relation_grade']==883
for i,v,parent,keys,j,r in p:
 ident='CORRESPONDENCE:R87:WAGE:'+i;vrow=current(c,ident,True);assert vrow['payload']['judgment']==j
 pins=participant_bindings(c,vrow['version']);assert pins[0]['asserted_endpoint']['version']==v and all(x['disposition']=='EXACT_PIN_CURRENT' for x in pins)
 actual=view(c,i,limit=30)['focused_relations_and_correspondence'];assert {'ACTUAL-REL:R87:WAGE:'+k for k in keys} <= {x['id'] for x in actual}
 if i!=parent:
  rr='REQUIRED-REL:R87:WAGE:'+i;assert current(c,rr,True)['payload']['native_statement']
  assert ident in {x['id'] for x in view(c,rr,limit=30)['focused_relations_and_correspondence']}
print('40 EXACT NATIVE PINS, 32 REQUIRED RELATION QUERIES, NO FALSE PARENT PROMOTION PASS')
for i in ['CO-B:B-CO-R121.04','CO-A:CO-A-R26.C02']:
 rows=view(c,i,limit=30)['qualified_transformations'];direct=[x for x in rows if x['retrieval_qualification'].startswith('DIRECT')];assert len(direct)==1 and len(rows)>1
 print('DIRECT VS SHARED',i,direct[0]['id'],len(rows)-1,'adjacent')
assert view(c,limit=2,offset=2)['qualified_transformations']==q['qualified_transformations'][2:4]
assert sum(view(c,lane=l)['specified_parent_count'] for l in ('CO','NEIGHBOR'))==612
assert sum(view(c,lane=l)['specified_constituent_count'] for l in ('CO','NEIGHBOR'))==3598
print('TRANSFORMATION PAGINATION AND LANE COUNTS PASS')
for k in ('coarse_wage','coarse_to_relief'):assert current(c,'ACTUAL-REL:R87:WAGE:'+k)['grade']=='ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY'
for k in ('contract','paid_output','financed_suspension','wage_food','funded_relief','unfinished_work','recurrent_work_orientation','relief_reconstitution'):assert current(c,'ACTUAL-REL:R87:WAGE:'+k)['grade']=='ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS'
rev=view(c,source_id(PKG+'labor_dependency.py','draw_worker_relief'),limit=30)
assert 'ACTUAL-REL:R87:WAGE:funded_relief' in {x['id'] for x in rev['focused_relations_and_correspondence']}
assert 'CORRESPONDENCE:R87:WAGE:CO-B:B-CO-R024.01a' in {x['id'] for x in rev['focused_relations_and_correspondence']}
assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not c.execute('PRAGMA foreign_key_check').fetchall();c.close()
print('REVERSE ACTUAL QUERY, EVIDENCE GRADES, SQLITE INTEGRITY PASS')
# Negative mutation on disposable package; exact native lock mismatch and dropped participant.
with tempfile.TemporaryDirectory() as t:
 d=Path(t)/'candidate';shutil.copytree(b,d);pins=d/'wage_spec_pins.json';rows=json.loads(pins.read_text());rows[0][1]='0'*64;pins.write_text(json.dumps(rows))
 try:validate(d,lock)
 except ValueError as e:assert 'WAGE_NATIVE_VERSION' in str(e);print('NEGATIVE WRONG NATIVE VERSION REJECTED')
 else:raise AssertionError('wrong native pin accepted')
 shutil.copyfile(b/'wage_spec_pins.json',pins)
 with physical_connect(d/'neighbor_mine.sqlite') as x:x.execute("DELETE FROM org_participant WHERE version=(SELECT version FROM org_head WHERE object_id='ACTUAL-REL:R87:WAGE:funded_relief')")
 try:validate(d,lock)
 except ValueError as e:assert 'ORG_ROUNDTRIP:org_participant' in str(e);print('NEGATIVE SEVERED CAUSAL PARTICIPANT REJECTED')
 else:raise AssertionError('severed participant accepted')
print('LOCAL DOCUMENTARY WAGE COURT PASS; INDEPENDENT RECEIVING HELD')
