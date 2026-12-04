"""Direct compact append court: exact pins, forward/reverse, adverse and restore.
Run on hydrated disposable package; prior immutable candidate remains recoverable.
"""
from pathlib import Path
import json,sys,tempfile,shutil,subprocess
from neighbor_mine import conn,sha,require
from neighbor_mine_org import validate,current,participant_bindings,query
from neighbor_mine_actual import view,source_id,PKG,NEI
from neighbor_mine_physical import table_digest
b=Path(__file__).resolve().parent;lock=sha((b/'r2_source_locks.json').read_bytes());m=validate(b,lock)
assert tuple(m['counts']['actual_implementation']['other'][k] for k in ('relations','named','local_adverse_relations','comparisons','constituent_comparisons','required_relations','reused_required_relations','transformations'))==(15,14,1,15,48,40,8,5)
c=conn(b/'neighbor_mine.sqlite');rows=json.loads((b/'other_spec_pins.json').read_text());summary=view(c,limit=1)
assert (summary['actual_source_objects'],summary['named_sourcefree_witness_participants'],summary['source_boundary_only_participants'],summary['local_adverse_participants'],summary['local_adverse_only_participants'],summary['objects_without_any_relation_grade'])==(976,158,4,11,0,814)
assert (summary['parents_with_this_proposed_correspondence'],summary['constituents_with_this_proposed_correspondence'],summary['required_relation_objects'],summary['transformation_total'])==(87,263,255,33)
for i,v,parent,keys,j,res in rows:
    cid='CORRESPONDENCE:R87:OTHER:'+i;x=current(c,cid,True);assert x['payload']['judgment']==j and x['payload']['remaining']==res
    bindings=participant_bindings(c,x['version']);assert bindings[0]['asserted_endpoint']['version']==v and all(z['disposition']=='EXACT_PIN_CURRENT' for z in bindings)
    relids={'ACTUAL-REL:R87:OTHER:'+k for k in keys};assert relids=={z['asserted_endpoint']['id'] for z in bindings if z['role']=='actual_relation_witness'}
    for q in relids:
        assert c.execute('SELECT 1 FROM org_participant p JOIN org_head h ON p.version=h.version WHERE p.endpoint_id=? AND h.object_id=?',(q,cid)).fetchone()
    if i!=parent:
        req=[z['asserted_endpoint']['id'] for z in bindings if z['role']=='required_relation'];assert len(req)==1 and current(c,req[0],True)['payload']['native_statement']
        assert c.execute('SELECT 1 FROM org_participant p JOIN org_head h ON p.version=h.version WHERE p.endpoint_id=? AND h.object_id=?',(req[0],cid)).fetchone()
print('63 exact effective native pins, 48 leaf relations incl 8 exact prior identity reuse, complete forward/reverse SQL bindings PASS')
# Public bounded page operations; multiple pages can be required after additions.
def allfocus(i):
    ids=set()
    for off in range(0,1200,30):
        page=view(c,i,limit=30,offset=off)['focused_relations_and_correspondence'];s={x['id'] for x in page};assert not s&ids
        ids|=s
        if len(page)<30:return ids
    raise AssertionError('pagination unbounded')
for i,k in [('NEIGHBOR-A:NEI-A-R088.C02','offscreen_structural_care'),('NEIGHBOR-B:NB-R084.C5','triadic_later_recruitment_adverse'),('CO-A:CO-A-R63.C01','shared_pool_cascade'),('CO-B:B-CO-R147.06','existing_parent_continuity')]:
    assert 'ACTUAL-REL:R87:OTHER:'+k in allfocus(i)
    assert 'CORRESPONDENCE:R87:OTHER:'+i in allfocus('ACTUAL-REL:R87:OTHER:'+k)
ad='ACTUAL-REL:R87:OTHER:triadic_later_recruitment_adverse';assert current(c,ad)['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
assert ad in allfocus(source_id(PKG+'constitution.py','compose'))
assert any(x['id']=='TRANSFORMATION:R87:OTHER:triadic_model_to_situated_recruitment' and x['retrieval_qualification'].startswith('DIRECT') for x in view(c,'CO-A:CO-A-R71.C03',limit=30)['qualified_transformations'])
assert current(c,'ACTUAL-REL:R87:REPRO:care_cost_floor_adverse')['grade']=='ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE'
assert current(c,'TRANSFORMATION:R87:REPRO:care_cost_floor_correction',True)['payload']['remaining']
print('Public four-lane direct/reverse and adverse source owner, direct nomination, inherited adverse retained PASS')
rec=json.loads((b/'other_population_receipt.json').read_text());assert all(x['prior_minus_new']==0 for x in rec['conservation'].values())
assert rec['native_view_digests']=={t:table_digest(c,t) for t in rec['native_view_digests']};assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not c.execute('PRAGMA foreign_key_check').fetchall();c.close()
assert json.loads(subprocess.check_output([sys.executable,'-B',str(b/'probe_triadic_afterlife.py')]))==json.loads((b/'triadic_afterlife_probe_receipt.json').read_text());print('Fresh exact R87 triadic matched probe reproduces cold retention and identical next packet')
with tempfile.TemporaryDirectory() as t:
    d=Path(t)/'candidate';shutil.copytree(b,d)
    p=d/'other_spec_pins.json';raw=p.read_bytes();v=json.loads(raw);v[0][1]='0'*64;p.write_text(json.dumps(v))
    def red(fn,msg):
        try:fn()
        except ValueError as e:assert msg in str(e),(msg,str(e));print('REFUSED',msg)
        else:raise AssertionError('accepted '+msg)
    red(lambda:validate(d,lock),'OTHER_NATIVE_VERSION');p.write_bytes(raw)
    p=d/'triadic_afterlife_probe_receipt.json';raw=p.read_bytes();p.write_bytes(raw+b' ');red(lambda:validate(d,lock),'OTHER_PROBE_RECEIPT_HASH');p.write_bytes(raw)
    with conn(d/'neighbor_mine.sqlite',False) as x:x.execute('DELETE FROM org_participant WHERE version=(SELECT version FROM org_head WHERE object_id=?)',(ad,))
    red(lambda:validate(d,lock),'ORG_ROUNDTRIP:org_participant');shutil.copyfile(b/'neighbor_mine.sqlite',d/'neighbor_mine.sqlite');validate(d,lock);print('Restore exact derivation PASS')
print('OTHER LOCAL DOCUMENTARY COURT PASS; no independent or competent receiving')
