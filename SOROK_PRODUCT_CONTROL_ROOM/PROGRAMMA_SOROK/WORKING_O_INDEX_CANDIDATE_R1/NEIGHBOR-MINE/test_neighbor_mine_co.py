from neighbor_mine_physical import register as physical_register
import sqlite3 as _physical_sqlite
from pathlib import Path as _PhysicalPath
def physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)
import argparse,json,copy,sqlite3,tempfile,shutil
from pathlib import Path
from neighbor_mine import require,sha,read
from neighbor_mine_org import validate,query,conn,current,object_at,GROUP
from neighbor_mine_r2 import query as spec
from neighbor_mine_co import named_before
p=argparse.ArgumentParser();p.add_argument('bundle',type=Path);p.add_argument('--expected-lock-sha256',required=True);a=p.parse_args();root=a.bundle.resolve();D=sha((root/'MANIFEST.json').read_bytes());m=validate(root,a.expected_lock_sha256);A=m['counts']['co_a_effective'];B=m['counts']['co_b_auxiliary'];print('CO_EFFECTIVE_SCOPE',json.dumps({k:v for k,v in A.items() if k!='read_projection_differences'}),json.dumps(B))
require(A['requirements']==164 and A['capabilities']==32 and A['constituent_records']==1095 and A['adjudicable_leaf_refs']==1051 and A['read_projection_records']==90 and A['source_claim_records']==1791,'CO_A_SCOPE')
require(B['source_coverage_records']==556 and B['auxiliary_records']==20 and B['COMPOSITION_ROUTE_AMENDMENT']==11 and B['SCOPED_WITNESS_AMENDMENT']==6 and B['constituent_records']==1199 and B['overlay_source_correspondences']==202,'CO_B_SCOPE')
diffs=[(x['phase'],x['requirement_id'],y['field']) for x in A['read_projection_differences'] if x['phase']!='A08F' for y in x['fields']];require(set(diffs)=={('A09D1R1',i,k) for i in ('CO-A-R19','CO-A-R29') for k in ('composition_units','conditional_design_proposals')},'CO_A_READ_DEFAULT_SCOPE')
c=conn(root/'neighbor_mine.sqlite');
for rid in ('CO-A-R19','CO-A-R29'):
    x=current(c,'READ:CO-A:A09D1R1:'+rid,True);require(x['payload']['native_projection']['composition_units']==[] and x['payload']['native_projection']['conditional_design_proposals']==[],'CO_A_READ_DEFAULT_CONSERVATION')
x=current(c,'READ:CO-A:A09D2R1:CO-A-R12',True);require(not x['payload']['differences'] and 'CO-A-R12.C07' not in x['payload']['native_projection']['minimum_circuit']['always_binding_boundary_ids'],'CO_A_R12_EXPLICIT_CIRCUIT')
print('CO_A_4_READ_DEFAULTS_AND_R12_EXPLICIT_THRESHOLD_PASS')
for ident in ('CO-A-R54','CO-A-R12','CO-A-C03','CO-A-V20.A08','A-HOME-L0720'):
    q=spec(root,'spec',ident,'CO-A',5,0,True,D);require(q['scoped_effective_matches'] and q['effective_replay_scope']==['CO-A','CO-B','NEIGHBOR-A','NEIGHBOR-B'] and len(q['unresolved'])==1,'CO_A_SPEC_SCOPE:'+ident)
for ident in ('B-D02-CR01','B-CO-R154.12','H-L0030'):
    q=spec(root,'spec',ident,'CO-B',5,0,True,D);require(q['scoped_effective_matches'] and len(q['unresolved'])==1,'CO_B_SPEC_SCOPE:'+ident)
q=spec(root,'spec','B-CO-R154.12','CO-B',5,0,True,D);require({x['category'] for x in q['scoped_effective_matches']} >= {'source_constituent','source_scoped_condition_witness'},'CO_B_WITNESS_KIND_DISTINCTION')
for ns,ident in [('NEIGHBOR-A','NEI-A-R052'),('NEIGHBOR-B','NB-R062')]:require(len(spec(root,'spec',ident,ns,5,0,False,D)['unresolved'])==1,'GLOBAL_SCOPE_STALE')
q=query(root,'frontier',expected=D,focus=GROUP,limit=20);co=next(x for x in q['deferred_mulch'][0]['members'] if x['member']['id']=='CO-A:CO-A-R54');require(co['member_binding']['disposition']=='HISTORICAL_PIN_DIVERGED_REVIEW_REQUIRED' and co['member']['version']!=co['member_binding']['current_endpoint']['version'],'CO_A_DEFERRED_NO_SILENT_REBIND')
print('CO_A_B03_HISTORICAL_BINDING_AND_NEW_SOURCE_PASS',q['deferred_mulch'][0]['opportunity_id'])
c.close()
def refuses(fn,word):
    try:fn()
    except ValueError as e:require(word in str(e),'WRONG_RED:'+str(e));print('CO_RED_REFUSED',word)
    else:raise ValueError('CO_RED_ACCEPTED:'+word)
refuses(lambda:named_before({'x':'authentic'},{'x':'counterfeit'},'TEST'),'CO_EXPECTED_BEFORE:')
with tempfile.TemporaryDirectory() as t:
    b=Path(t)/'bundle';shutil.copytree(root,b);db=b/'neighbor_mine.sqlite';old=db.read_bytes()
    with physical_connect(db) as x:x.execute("UPDATE org_version SET payload='null' WHERE version=(SELECT version FROM org_head WHERE object_id='CO-A:CO-A-R54')")
    refuses(lambda:validate(b,a.expected_lock_sha256),'ORG_ROUNDTRIP:org_version');refuses(lambda:spec(b,'spec','CO-A-R54','CO-A',5,0,False,D),'QUERY_DB_HASH_MISMATCH');db.write_bytes(old);validate(b,a.expected_lock_sha256)
print('CO_AUTHOR_REPLAY_COURT_PASS_NOT_INDEPENDENT_ACCEPTANCE')
