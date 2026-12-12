"""Sole-writer native successor transaction, not a protected adoption or organism run."""
import collections, json, sys, sqlite3, zlib, zipfile, pathlib, hashlib, shutil
from pathlib import Path
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import current,object_at,digest,prepare_delta
from neighbor_mine_physical import table_digest
BASE='82af1afbbf3eb898d8caa725ab21f9161d1e487938addfe3d18c463774eb24c3'
DB='ad9d27b9e6d367c6132c2543ba60a243a5df1e2a04b4b2c32bb6cef3d6e1403f'
ROUND='H01_RESIDUAL_R1_20261206'
B=Path(sys.argv[1]); M=B/'MANIFEST.json'; D=B/'neighbor_mine.sqlite'; O=B/'ORG_MANIFEST.json'; I=B/'H01_RESIDUAL_R1_decisions.json'
require(sha(M.read_bytes())==BASE and sha(D.read_bytes())==DB,'BASE_MISMATCH')
m=json.loads(M.read_text()); c=conn(D,False)
old_heads=dict(c.execute('select * from org_head')); old_obj=set(c.execute('select * from org_object')); old_ver=set(c.execute('select * from org_version_nm')); old_parts=set(c.execute('select * from org_participant'))
source_tables=[n for n, in c.execute("select name from sqlite_master where type='table'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')]
source_before={t:table_digest(c,t) for t in source_tables}
cas_before={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')}
rows=[]
for suffix,grade,contexts,actual,remaining in json.loads(I.read_text()):
 i='TRANSFORMATION:R87:'+suffix; prev=current(c,i,True); require(prev['kind']=='transformation','KIND')
 pins=[current(c,'REL:R87:'+x) for x in contexts]; require(all(p['kind']=='relation' for p in pins),'CONTEXT_KIND')
 old=prev['version']; parts=[tuple(x) for x in c.execute('select endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(old,))]
 require(all(p['version'] for p in pins),'PIN')
 refs=prev['provenance']+[{'round':ROUND,'base_manifest_sha256':BASE,'previous_version':old,'source_qualified_context_versions':{p['id']:p['version'] for p in pins},'qualification':'MINE-A author synthesis of inherited exact-pinned author and independent contexts; no new organism execution or independent adoption'}]
 payload=dict(prev['payload']); previous_remaining=payload.get('remaining'); payload['remaining']=remaining
 if 'remaining_transformation' in payload:payload['remaining_transformation']=remaining
 payload['functional_adequacy']=grade;payload['reconciliation_scope']='bounded candidate evidence, not general realization or protected discharge';payload['demonstrated_local_scope']=actual;payload['reconciliation_round']=ROUND
 parts.extend((p['id'],p['version'],p['id'],'source_qualified_reconciliation_context','EXACT_PROJECTED_VERSION') for p in pins)
 v=digest([i,'transformation',old,prev['relation_type'],prev['grade'],payload,refs,parts]); vr=(v,i,old,prev['relation_type'],prev['grade'],dump(payload),dump(refs)); pr=[(v,n,*x) for n,x in enumerate(parts)]
 rows.append((i,old,v,vr,pr,{'identity':i,'before':old,'after':v,'historical_grade_unchanged':prev['grade'],'functional_adequacy':grade,'before_residual':previous_remaining,'demonstrated_scope':actual,'remaining_residual':remaining,'context_pins':{p['id']:p['version'] for p in pins}}))
def apply(r,expected=None):
 i,old,v,vr,pr,_=r; now=current(c,i); require(now['kind']=='transformation','KIND'); require(expected is None or expected==now['version'],'STALE_EXPECTED')
 if now['version']==v:
  require(c.execute('select * from org_version where version=?',(v,)).fetchone()==vr and list(c.execute('select * from org_participant where version=? order by ordinal',(v,)))==pr,'IDEMPOTENCE_CONTENT');return 'ALREADY_APPLIED'
 require(now['version']==old,'HEAD_CHANGED'); c.execute('insert into org_version values (?,?,?,?,?,?,?)',vr);c.executemany('insert into org_participant values (?,?,?,?,?,?,?)',pr);require(c.execute('update org_head set version=? where object_id=? and version=?',(v,i,old)).rowcount==1,'HEAD_CAS');return 'APPLIED'
try:prepare_delta(c,{'identity':rows[0][0],'kind':'transformation'})
except ValueError as e:require('RECEIVE_PROPOSAL_SCOPE' in str(e),'UNEXPECTED_REFUSAL'); public_refusal=str(e)
else:raise ValueError('PUBLIC_RECEIVE_UNEXPECTED_ACCEPT')
with c:
 c.execute('savepoint rehearsal');
 for r in rows:require(apply(r)=='APPLIED','REHEARSAL');require(apply(r)=='ALREADY_APPLIED','IDEMPOTENCE')
 c.execute('rollback to rehearsal');c.execute('release rehearsal');require(dict(c.execute('select * from org_head'))==old_heads,'ROLLBACK')
 for r in rows:
  try:apply(r,'0'*64)
  except ValueError as e:require('STALE_EXPECTED' in str(e),'WRONG_REFUSAL')
  else:raise ValueError('STALE_ACCEPTED')
  require(apply(r)=='APPLIED','APPLY')
 expected_heads=old_heads|{r[0]:r[2] for r in rows};require(dict(c.execute('select * from org_head'))==expected_heads,'HEAD_CONSERVATION'); require(set(c.execute('select * from org_object'))==old_obj,'OBJECT_CONSERVATION')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));require(old_ver<=nv and len(nv)-len(old_ver)==len(rows),'VERSION_CONSERVATION');require(np==old_parts|{p for r in rows for p in r[4]},'PART_CONSERVATION')
 require(all(cas_before[t]<=set(c.execute('select * from '+t)) for t in cas_before),'CAS_CONSERVATION');require(source_before=={t:table_digest(c,t) for t in source_tables},'SOURCE_CONSERVATION')
 require(c.execute('pragma integrity_check').fetchone()==('ok',) and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 transform_ids={i for i,k in old_obj if k=='transformation'}; distribution=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy','not_reconciled_in_this_pass') for i in transform_ids)
 fronts={}
 for i,k in sorted(old_obj):
  if i.startswith('REL:R87:G4_A62_FRONT:') and i.endswith(':FULL_CONTEXT'):
   p=current(c,i,True)['payload']; members=set(p.get('exact_member_versions',{})); fronts[i]={'title':p.get('title'),'original_identity_memberships':len(members),'revised_members':sorted(members & {r[0] for r in rows})}
 receipt={'round':ROUND,'base_manifest':BASE,'base_db':DB,'records':[r[5] for r in rows],'native_transformations':len(transform_ids),'distribution':dict(sorted(distribution.items())),'front_identity_membership_not_rebound':fronts,'public_receive_refusal':public_refusal,'native_transaction':'existing CAS view, exact predecessor head compare-and-set, no schema change','tests':{'rehearsal_rollback':len(rows),'idempotence':len(rows),'stale_expected_refused':len(rows),'integrity':'OK_FK0','all_prior_versions_and_participants_conserved':True,'all_source_tables_conserved':len(source_tables),'original_cas_rows_conserved':True},'counts':{'objects':len(old_obj),'versions_before':len(old_ver),'versions_after':len(nv),'participants_before':len(old_parts),'participants_after':len(np)},'scope':'No protected adoption, no new organism execution, no global discharge; exact historical pins deliberately retained. HQ_CURRENTNESS_HOLD for full owner/review/SOROKUDA/paired convergence.'}
 m['h01_residual_r1']=receipt;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'H01_RESIDUAL_R1_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(versions=len(nv),participants=len(np),h01_residual_r1=receipt);O.write_text(json.dumps(om,ensure_ascii=False,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','H01_RESIDUAL_R1_receipt.json',I.name,'apply_h01_residual_r1.py']:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':receipt['counts'],'distribution':receipt['distribution'],'manifest':sha(M.read_bytes()),'db':sha(D.read_bytes()),'fronts':{k:len(v['revised_members']) for k,v in fronts.items()}}))
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted(['MANIFEST.json']+list(m['payloads'])):
   zi=zipfile.ZipInfo(n,(2026,12,6,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(B/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 print('ZIP',sha(Path(sys.argv[2]).read_bytes()))
