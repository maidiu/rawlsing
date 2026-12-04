from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
"""Local documentary court + reproducible local R87 adverse, no organism edit."""
from pathlib import Path
import json,sqlite3,subprocess,sys,tempfile,shutil
from neighbor_mine_org import validate,participant_bindings,current,query
from neighbor_mine_actual import view,source_id,PKG
from neighbor_mine import sha,require
b=Path(__file__).resolve().parent;lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock)
new=m['counts']['actual_implementation']['reproduction'];assert (new['relations'],new['named'],new['source_boundaries'],new['local_adverse_relations'],new['comparisons'],new['constituent_comparisons'],new['required_relations'],new['reused_required_relations'],new['transformations'])==(13,10,2,1,17,62,58,4,5)
c=physical_connect(b/'neighbor_mine.sqlite');p=json.loads((b/'reproduction_spec_pins.json').read_text());q=view(c,limit=30)
assert q['parents_with_this_proposed_correspondence']==87 and q['constituents_with_this_proposed_correspondence']==263
assert q['named_sourcefree_witness_participants']==158 and q['source_boundary_only_participants']==4 and q['local_adverse_participants']==11 and q['objects_without_any_relation_grade']==814
assert q['required_relation_objects']==255 and q['transformation_total']==33
# View has bounded result collections. Iterate actual pages, never infer absence from first page.
def allfocus(i):
    ids=set();off=0
    while True:
        rows=view(c,i,limit=30,offset=off)['focused_relations_and_correspondence']
        if not rows:return ids
        assert not (ids & {x['id'] for x in rows}),('duplicate focus page',i,off)
        ids|={x['id'] for x in rows};off+=30
        assert off<=600,('runaway',i)
for i,v,parent,keys,j,res in p:
    ident='CORRESPONDENCE:R87:REPRO:'+i;vr=current(c,ident,True);assert vr['payload']['judgment']==j and vr['payload']['remaining']==res
    pins=participant_bindings(c,vr['version']);assert pins[0]['asserted_endpoint']['version']==v and all(x['disposition']=='EXACT_PIN_CURRENT' for x in pins)
    assert {'ACTUAL-REL:R87:REPRO:'+k for k in keys}<=allfocus(i)
    if i!=parent:
        req=[x['asserted_endpoint']['id'] for x in pins if x['role']=='required_relation'];assert len(req)==1
        assert current(c,req[0],True)['payload']['native_statement'];assert ident in allfocus(req[0])
print('79 exact effective pins (17 parent/62 constituent); 58 new required identities, 4 conserved reuse; bounded forward/reverse queries PASS')
ad='ACTUAL-REL:R87:REPRO:care_cost_floor_adverse';v=current(c,ad,True);assert v['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
for x in ('aggregate_care_receipt','time_budget_and_joint_claims'):assert current(c,'ACTUAL-REL:R87:REPRO:'+x)['grade']=='ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY'
assert ad in allfocus(source_id(PKG+'historical_social_reproduction.py','_care'))
assert 'CORRESPONDENCE:R87:REPRO:CO-A:CO-A-R26.C01' in allfocus(ad)
tr=view(c,'CO-A:CO-A-R26.C01',limit=30)['qualified_transformations'];assert any(x['id']=='TRANSFORMATION:R87:REPRO:care_cost_floor_correction' and x['retrieval_qualification'].startswith('DIRECT') for x in tr)
assert current(c,'TRANSFORMATION:R87:WAGE:time_care_displacement',True)['payload']['remaining']
print('Adverse grade separate; old wage residual conserved; exact new direct correction and reverse owner query PASS')
assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not c.execute('PRAGMA foreign_key_check').fetchall();c.close()
# Actual probe exact readback and re-execution; no code modification. Independent evidence not implied.
out=subprocess.check_output([sys.executable,'-B',str(b/'probe_reproductive_care_floor.py')]);assert json.loads(out)==json.loads((b/'reproduction_floor_probe_receipt.json').read_text());print('Exact R87 public background adverse reproduced: .007 / .02 / .0; all three chains valid')
with tempfile.TemporaryDirectory() as t:
 d=Path(t)/'bundle';shutil.copytree(b,d);p=d/'reproduction_floor_probe_receipt.json';orig=p.read_bytes();p.write_bytes(orig+b' ')
 try:validate(d,lock)
 except ValueError as e:assert 'REPRO_ADVERSE_RECEIPT_HASH' in str(e);print('Adverse receipt mutation refused')
 else:raise AssertionError('adverse tamper accepted')
 p.write_bytes(orig)
 with physical_connect(d/'neighbor_mine.sqlite') as x:x.execute("DELETE FROM org_participant WHERE version=(SELECT version FROM org_head WHERE object_id='ACTUAL-REL:R87:REPRO:workload_to_address')")
 try:validate(d,lock)
 except ValueError as e:assert 'ORG_ROUNDTRIP:org_participant' in str(e);print('Severed actual causal participant refused')
 else:raise AssertionError('severed participant accepted')
 shutil.copyfile(b/'neighbor_mine.sqlite',d/'neighbor_mine.sqlite');validate(d,lock);print('Restore exact derivation PASS')
print('LOCAL DOCUMENTARY REPRODUCTION COURT PASS; owner correction and independent receiving held')
