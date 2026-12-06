"""Exact visitor append court; source fidelity, historical pins, no grade inflation."""
from pathlib import Path
import json,os,sys,subprocess,tempfile,shutil
from neighbor_mine import conn,sha,blob,query
from neighbor_mine_org import validate,current,object_at,participant_bindings
from neighbor_mine_actual import view,source_id,PKG
from neighbor_mine_cic_delta import reconstruct_literal,source_slice
from neighbor_mine_physical import table_digest
b=Path(__file__).resolve().parent;lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock);d=sha((b/'MANIFEST.json').read_bytes())
assert tuple(m['counts']['actual_implementation']['visitor'][k] for k in ('relations','named','local_positive_relations','comparisons','constituent_comparisons','required_relations','reused_required_relations','transformations'))==(11,10,1,18,71,68,3,4)
c=conn(b/'neighbor_mine.sqlite');s=view(c,limit=1)
assert tuple(s[k] for k in ('actual_source_objects','named_sourcefree_witness_participants','source_boundary_only_participants','local_positive_witness_participants','local_positive_only_participants','local_adverse_participants','objects_without_any_relation_grade','parents_with_this_proposed_correspondence','constituents_with_this_proposed_correspondence','required_relation_objects','transformation_total'))==(976,158,4,11,0,11,814,87,263,255,33)
for i,v,parent,keys,j,r in json.loads((b/'visitor_spec_pins.json').read_text()):
    cid='CORRESPONDENCE:R87:VISITOR:'+i;x=current(c,cid,True);assert x['payload']['judgment']==j and x['payload']['remaining']==r
    ps=participant_bindings(c,x['version']);assert ps[0]['asserted_endpoint']['version']==v and all(z['disposition']=='EXACT_PIN_CURRENT' for z in ps)
    assert {'ACTUAL-REL:R87:VISITOR:'+k for k in keys}=={z['asserted_endpoint']['id'] for z in ps if z['role']=='actual_relation_witness'}
    for z in ps:
        ep=z['asserted_endpoint']['id'];assert c.execute('SELECT 1 FROM org_participant p JOIN org_head h ON p.version=h.version WHERE p.endpoint_id=? AND h.object_id=?',(ep,cid)).fetchone()
    if i!=parent:
        rr=[z['asserted_endpoint']['id'] for z in ps if z['role']=='required_relation'];assert len(rr)==1 and current(c,rr[0],True)['payload']['native_statement']
print('89 exact requirement pins (18 parent/71 leaf), 68 new required/3 exact reused identities; complete relational SQL PASS',flush=True)
def allfocus(i):
    ids=set()
    for off in range(0,2000,30):
        page=view(c,i,limit=30,offset=off)['focused_relations_and_correspondence'];ss={x['id'] for x in page};assert not ss&ids;ids|=ss
        if len(page)<30:return ids
    raise AssertionError('pagination unbounded')
for i,k in [('CO-A:CO-A-R16.C03','cold_technique_actual_consumer'),('CO-B:B-CO-R026.05','unseen_material_enabling_to_technique'),('NEIGHBOR-A:NEI-A-R024.C01','unseen_material_enabling_to_technique'),('NEIGHBOR-B:NB-R077.C5','conditional_assistance_afterlife')]:
    assert 'ACTUAL-REL:R87:VISITOR:'+k in allfocus(i);assert 'CORRESPONDENCE:R87:VISITOR:'+i in allfocus('ACTUAL-REL:R87:VISITOR:'+k)
assert 'ACTUAL-REL:R87:VISITOR:unseen_material_enabling_to_technique' in allfocus(source_id(PKG+'practical_powers.py','_qualified_repair_basis'))
assert any(x['id']=='TRANSFORMATION:R87:VISITOR:unseen_material_vs_particular_other' and x['retrieval_qualification'].startswith('DIRECT') for x in view(c,'NEIGHBOR-A:NEI-A-R024.C01',limit=30)['qualified_transformations'])
assert current(c,'CORRESPONDENCE:R87:B13:NEIGHBOR-A:NEI-A-R024.C01',True)['payload']['judgment']=='UNASSESSED_TARGET_RELATION'
assert current(c,'ACTUAL-REL:R87:VISITOR:unseen_material_enabling_to_technique')['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_WITNESS'
for a in ['ACTUAL-REL:R87:OTHER:triadic_later_recruitment_adverse','ACTUAL-REL:R87:REPRO:care_cost_floor_adverse']:assert current(c,a)['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
print('Four-lane forward/reverse and actual source/precise residual; local/remote and B13 independent unassessed retained; two prior adverses PASS',flush=True)
r=json.loads((b/'cic_delta_visitor.json').read_text());changed=set();fields=0
for p in r['partitions']:
    raw=(b/'source'/'CIC_PARTITIONS'/'obligations'/(p[0]+'.json')).read_bytes();j,body,f=reconstruct_literal(raw,p,r);fields+=len(f);assert blob(body)==p[2]
    old={x['id']:x for x in json.loads(raw)['criteria']}
    for x in j['criteria']:
        if x==old[x['id']]:continue
        i='CIC:'+x['id'];v=current(c,i,True);assert v['payload']==x and v['previous_version'];assert object_at(c,i,v['previous_version'],True)['payload']==old[x['id']];assert x['dimensions']==old[x['id']]['dimensions'] and x['criterion_status']==old[x['id']]['criterion_status'];changed.add(i)
assert fields==8 and len(changed)==7
p=json.loads((b/'visitor_population_receipt.json').read_text());assert set(p['advanced_criterion_heads'])==changed and all(x['prior_minus_new']==(7 if k=='org_head' else 0) for k,x in p['conservation'].items());assert p['native_view_digests']=={t:table_digest(c,t) for t in p['native_view_digests']};assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not c.execute('PRAGMA foreign_key_check').fetchall();c.close()
q=query(b,'build','NEIGHBOR-CIC-004.02',expected_manifest_sha256=d);assert q['targeted_current_cic']['scope']['observed_cut']==r['observed_cut'];assert q['source_commit']==r['base_cut'];assert 'g4_b_adversarial_receiving_20261202_b10' in q['targeted_current_cic']['added_fields']
assert query(b,'build','NEIGHBOR-CIC-002.02',expected_manifest_sha256=d)['targeted_current_cic']['scope']['observed_cut']=='df50f8ff39ac8e75dbd041285caf9d2ed0f280d6'
assert source_slice(b,'NEIGHBOR-CIC-004',d)['git_blob']=='71bf9db22868d98a3c36a216730843f49c493bea'
print('Three exact byte-reconstructed source blobs, eight fields and seven current head advances, historical grade and all native views conserved; public source query PASS',flush=True)
assert subprocess.check_output([sys.executable,'-B',str(b/'probe_visitor_mediation.py')])==(b/'visitor_mediation_probe_receipt.json').read_bytes();print('Fresh actual R87 matched visitor-material probe exact repeat PASS',flush=True)
def red(fn,msg):
    try:fn()
    except ValueError as e:assert msg in str(e),(msg,str(e));print('REFUSED',msg,flush=True)
    else:raise AssertionError('accepted '+msg)
with tempfile.TemporaryDirectory() as tmp:
    z=Path(tmp)/'candidate';shutil.copytree(b,z)
    f=z/'cic_delta_visitor.json';raw=f.read_bytes();j=json.loads(raw);j['partitions'][0][4][0][2]['scope']='forged';f.write_text(json.dumps(j));red(lambda:validate(z,lock),'CIC_LITERAL_CURRENT_BLOB');f.write_bytes(raw)
    f=z/'visitor_mediation_probe_receipt.json';raw=f.read_bytes();f.write_bytes(raw+b' ');red(lambda:validate(z,lock),'VISITOR_LOCAL_RECEIPT_HASH');f.write_bytes(raw)
    with conn(z/'neighbor_mine.sqlite',False) as x:
        i='CIC:NEIGHBOR-CIC-004.02';v=current(x,i);x.execute('update org_head set version=? where object_id=?',(v['previous_version'],i))
    red(lambda:validate(z,lock),'ORG_ROUNDTRIP:org_head');shutil.copyfile(b/'neighbor_mine.sqlite',z/'neighbor_mine.sqlite');validate(z,lock);print('Exact restore PASS',flush=True)
print('VISITOR LOCAL DOCUMENTARY + NATIVE ACTUAL PROBE COURT PASS (NOT INDEPENDENT ACCEPTANCE)')
