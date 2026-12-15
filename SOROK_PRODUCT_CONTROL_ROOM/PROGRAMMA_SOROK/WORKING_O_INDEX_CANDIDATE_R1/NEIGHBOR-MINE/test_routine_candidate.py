"""Author documentary append court; exact source inverse, prior history and new pins."""
from pathlib import Path
import json,sys,tempfile,shutil,subprocess
from neighbor_mine import conn,sha,require,blob,query
from neighbor_mine_org import validate,current,object_at,participant_bindings
from neighbor_mine_actual import view,source_id,PKG,NEI
from neighbor_mine_physical import table_digest
from neighbor_mine_cic_delta import reconstruct
b=Path(__file__).resolve().parent;lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock)
assert tuple(m['counts']['actual_implementation']['routine'][k] for k in ('relations','named','comparisons','constituent_comparisons','required_relations','reused_required_relations','transformations'))==(10,10,16,55,39,16,4)
c=conn(b/'neighbor_mine.sqlite');rows=json.loads((b/'routine_spec_pins.json').read_text());summary=view(c,limit=1)
assert (summary['actual_source_objects'],summary['named_sourcefree_witness_participants'],summary['source_boundary_only_participants'],summary['local_adverse_participants'],summary['local_adverse_only_participants'],summary['objects_without_any_relation_grade'])==(976,158,4,11,0,814)
assert (summary['parents_with_this_proposed_correspondence'],summary['constituents_with_this_proposed_correspondence'],summary['required_relation_objects'],summary['transformation_total'])==(87,263,255,33)
for i,v,parent,keys,j,res in rows:
    cid='CORRESPONDENCE:R87:ROUTINE:'+i;x=current(c,cid,True);assert x['payload']['judgment']==j and x['payload']['remaining']==res
    bindings=participant_bindings(c,x['version']);assert bindings[0]['asserted_endpoint']['version']==v and all(z['disposition']=='EXACT_PIN_CURRENT' for z in bindings)
    relids={'ACTUAL-REL:R87:ROUTINE:'+k for k in keys};assert relids=={z['asserted_endpoint']['id'] for z in bindings if z['role']=='actual_relation_witness'}
    for q in relids:assert c.execute('SELECT 1 FROM org_participant p JOIN org_head h ON p.version=h.version WHERE p.endpoint_id=? AND h.object_id=?',(q,cid)).fetchone()
    if i!=parent:
        req=[z['asserted_endpoint']['id'] for z in bindings if z['role']=='required_relation'];assert len(req)==1 and current(c,req[0],True)['payload']['native_statement']
        assert c.execute('SELECT 1 FROM org_participant p JOIN org_head h ON p.version=h.version WHERE p.endpoint_id=? AND h.object_id=?',(req[0],cid)).fetchone()
print('71 exact native pins, 55 leaf relations including 16 exact reused identities, bidirectional SQL PASS')
def allfocus(i):
    ids=set()
    for off in range(0,1500,30):
        page=view(c,i,limit=30,offset=off)['focused_relations_and_correspondence'];s={x['id'] for x in page};assert not s&ids;ids|=s
        if len(page)<30:return ids
    raise AssertionError('pagination unbounded')
for i,k in [('CO-A:CO-A-R26.C01','competing_acquired_time_claims'),('CO-B:B-CO-R025.04','lived_recurrence_admission'),('NEIGHBOR-A:NEI-A-R081.C05','meeting_work_competition'),('NEIGHBOR-B:NB-R109.C3','prospective_routine_revision')]:
    assert 'ACTUAL-REL:R87:ROUTINE:'+k in allfocus(i)
    assert 'CORRESPONDENCE:R87:ROUTINE:'+i in allfocus('ACTUAL-REL:R87:ROUTINE:'+k)
assert 'ACTUAL-REL:R87:ROUTINE:prospective_routine_revision' in allfocus(source_id(PKG+'routine_sources.py','admit_routine_revision'))
assert any(x['id']=='TRANSFORMATION:R87:ROUTINE:competing_time_cost_conservation' and x['retrieval_qualification'].startswith('DIRECT') for x in view(c,'CO-A:CO-A-R26.C01',limit=30)['qualified_transformations'])
for ad in ['ACTUAL-REL:R87:OTHER:triadic_later_recruitment_adverse','ACTUAL-REL:R87:REPRO:care_cost_floor_adverse']:assert current(c,ad)['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
print('Four-lane public focus/reverse, actual owner and residual; two inherited adverses conserved PASS')
d=json.loads((b/'cic_delta_target.json').read_text());total=0;changed=set()
for part in d['partitions']:
    oid,old,new,n,r=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';raw=(b/'source'/rel).read_bytes();j,body,fields=reconstruct(raw,part,d);assert blob(body)==new and len(body)==n
    old_records={x['id']:x for x in json.loads(raw)['criteria']};total+=len(fields)
    for x in j['criteria']:
        if x==old_records[x['id']]:continue
        i='CIC:'+x['id'];v=current(c,i,True);assert v['payload']==x and v['previous_version'];before=object_at(c,i,v['previous_version'],True);assert before['payload']==old_records[x['id']]
        assert v['payload']['criterion_status']==before['payload']['criterion_status'] and v['payload']['dimensions']==before['payload']['dimensions']
        changed.add(i)
assert total==20 and len(changed)==11
rec=json.loads((b/'routine_population_receipt.json').read_text());assert set(rec['advanced_criterion_heads'])==changed and all(x['prior_minus_new']==(11 if k=='org_head' else 0) for k,x in rec['conservation'].items())
assert rec['native_view_digests']=={t:table_digest(c,t) for t in rec['native_view_digests']};assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not c.execute('PRAGMA foreign_key_check').fetchall();c.close()
print('Four exact byte-reconstructed live partition blobs, 20 additions, 11 current criterion heads with historical versions, old native grades and all native views conserved PASS')
q=query(b,'build','NEIGHBOR-CIC-002.02',expected_manifest_sha256=sha((b/'MANIFEST.json').read_bytes()));assert q['targeted_current_cic']['added_fields'] and q['source_commit']==d['base_cut'];assert q['targeted_current_cic']['scope']['observed_cut']==d['observed_cut']
q=query(b,'build','CO-CIC-003.01',expected_manifest_sha256=sha((b/'MANIFEST.json').read_bytes()));assert q['targeted_current_cic']['status']=='NOT_REFRESHED_IN_TARGETED_SLICE'
print('Public native BUILD distinguishes targeted current projection and unrefreshed historical base PASS')
with tempfile.TemporaryDirectory() as t:
    z=Path(t)/'candidate';shutil.copytree(b,z)
    def red(fn,msg):
        try:fn()
        except ValueError as e:assert msg in str(e),(msg,str(e));print('REFUSED',msg)
        else:raise AssertionError('accepted '+msg)
    p=z/'routine_spec_pins.json';raw=p.read_bytes();v=json.loads(raw);v[0][1]='0'*64;p.write_text(json.dumps(v));red(lambda:validate(z,lock),'ROUTINE_NATIVE_VERSION');p.write_bytes(raw)
    p=z/'cic_delta_target.json';raw=p.read_bytes();v=json.loads(raw);v['partitions'][0][4][0][2]=['forged_joint'];p.write_text(json.dumps(v));red(lambda:validate(z,lock),'CIC_DELTA_CURRENT_BLOB');p.write_bytes(raw)
    with conn(z/'neighbor_mine.sqlite',False) as x:
        i='CIC:NEIGHBOR-CIC-002.02';v=current(x,i);x.execute('UPDATE org_head SET version=? WHERE object_id=?',(v['previous_version'],i))
    red(lambda:validate(z,lock),'ORG_ROUNDTRIP:org_head');shutil.copyfile(b/'neighbor_mine.sqlite',z/'neighbor_mine.sqlite');validate(z,lock);print('Restore exact derivation PASS')
print('ROUTINE LOCAL DOCUMENTARY COURT PASS; no independent/new organism execution')
