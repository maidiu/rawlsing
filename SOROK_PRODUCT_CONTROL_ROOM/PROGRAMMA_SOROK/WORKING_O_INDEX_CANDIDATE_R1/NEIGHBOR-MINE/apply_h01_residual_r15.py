"""Conserving native successor transaction for H01 R14; authenticates compound native evidence, exact owner unions, and independent material selection."""
import collections,copy,hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import current,object_at,digest,prepare_delta,apply_disposable_delta
from neighbor_mine_physical import table_digest
BASE='398114766263b87c1db382f298cc3f8e9fcdb1b9a7b5244475c7c9d12d9649bb';DB='8472f71a460b4bcf0a998aa0a199fad2ea1f3182d4f875f2edc6776e98524b9c';ROUND='H01_RESIDUAL_R15_20261207'
B=Path(sys.argv[1]);M=B/'MANIFEST.json';D=B/'neighbor_mine.sqlite';O=B/'ORG_MANIFEST.json';I=B/'H01_RESIDUAL_R15_decisions.json';ev=B/'H01_R15_EVIDENCE'
require(sha(M.read_bytes())==BASE and sha(D.read_bytes())==DB,'BASE_MISMATCH');m=json.loads(M.read_text());plan=json.loads(I.read_text());verified={};originals={}
for n,e in m['payloads'].items():
 b=(B/n).read_bytes();require(len(b)==e['bytes'] and sha(b)==e['sha256'],'BASE_PAYLOAD '+n)
def git_blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read_source(k,n):
 with zipfile.ZipFile(ev/plan['sources'][k]['file']) as z:return z.read(n)
locks={};proposal_docs={}
for k,src in plan['sources'].items():
 p=ev/src['file'];require(sha(p.read_bytes())==src['sha256'],'ARCHIVE '+k)
 with zipfile.ZipFile(p) as z:
  ns=z.namelist();require(len(ns)==len(set(ns)) and all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in ns) and z.testzip() is None,'ZIP '+k)
  raw=z.read(src['manifest']);items=json.loads(raw);count=len(items);require(count==37,'EVIDENCE_COUNT')
  for n,e in items.items():
   b=z.read(n);require(len(b)==e['bytes'] and sha(b)==e['sha256'],'MANIFEST '+n)
  verified[k]={**src,'archive_members':len(ns),'declared_verified':count,'manifest_sha256':sha(raw)}
# Authenticate exact selected owner projection, using the actual R14 archived source bytes, never current mutable branch text.
prior=B/'H01_R14_EVIDENCE';m1file=prior/'H48_M1_return.zip';m2file=prior/'H49_M2_return.zip';agfile=prior/'HARMONIZER_A_AG27_VULNERABLE_LIVELIHOOD_20261207.zip'
for p,h in [(m1file,'c393be1173db7d3c91fada675b328cf22a4bf65d51901774bffac8602d3be1b6'),(m2file,'f289de3c5a8137b60d8f3f75b1f7d86e0ba7277e05ae3ef46ee05fcbc56d87ab'),(agfile,'18cbd9b8e59db2d79a0d99d069b350d52f905aaa68104a60c009557e3fc527db')]:require(sha(p.read_bytes())==h,'PRIOR_SOURCE')
with zipfile.ZipFile(m1file) as a,zipfile.ZipFile(m2file) as b,zipfile.ZipFile(agfile) as ag:
 m1={e['path']:e for e in json.loads(a.read('H48_MANIFEST.json'))['projection']};m2={e['path']:e for e in json.loads(b.read('H49_SOURCE_LOCK.json'))};p={e['path']:e for e in json.loads(ag.read('H48_SOURCE_LOCK.json'))};h48=json.loads(ag.read('projection_h48.json'));delta={k for k,e in m2.items() if k not in p or e['git_blob']!=p[k]['git_blob']};lock=json.loads(read_source('EXEC','R15_join_lock.json'));require(len(delta)==6 and sorted(delta)==lock['h49_delta'] and len(h48)==251 and len(lock['paths'])==253 and sha(ag.read('projection_h48.json'))==lock['h48_join_projection_sha256'],'JOIN_SCOPE')
 expected={**h48,**{k:{'sha256':m2[k]['sha256'],'gitblob':m2[k]['git_blob']} for k in delta}};require(expected==lock['paths'],'JOIN_LOCK')
 for k,e in expected.items():
  z=a if k in m1 and m1[k]['sha']==e['gitblob'] else b;raw=z.read('source/'+k);require(sha(raw)==e['sha256'] and git_blob(raw)==e['gitblob'],'JOIN_SOURCE '+k)
 for name in ('probe','probe_relation','probe_child'):
  require(read_source('EXEC','r15_'+name+'.py')==ag.read(name+'.py'),'ORIGINAL_PROBE')
  old={'probe':'h48_probe_normal.rows','probe_relation':'h48_probe_relation_normal.rows','probe_child':'h48_child_normal.rows'}[name]
  get=lambda r:[json.loads(x[7:]) for x in r.decode().splitlines() if x.startswith('RESULT ')]
  normal=get(read_source('EXEC','r15_'+name+'_normal.log'));opt=get(read_source('EXEC','r15_'+name+'_opt.log'));require(normal==opt==get(ag.read(old)) and len(normal)=={'probe':7,'probe_relation':6,'probe_child':6}[name],'EXACT_AG27_ROWS '+name)
 require(read_source('EXEC','r15_H47_attributed_consumer.patch')==ag.read('H47_attributed_consumer.patch'),'ORIGINAL_PATCH')
 rpath='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/runtime.py';require(sha(ag.read('after/'+rpath))=='fff2a452cb1ed777eb87cd660afaa7b30ff1d6110d7509bf125f5e5159444090','ATTRIBUTED_PATCH_AFTER')
for name,n in [('probe',1),('probe_relation',1),('probe_child',1),('family',1),('targeted',17)]:
 for mode in ('normal','opt'):
  log=read_source('EXEC','r15_'+name+'_'+mode+'.log');require(read_source('EXEC','r15_'+name+'_'+mode+'.exit').strip()==b'0' and ('Ran '+str(n)+' test').encode() in log and log.strip().endswith(b'OK'),'FRESH_LOG '+name+' '+mode)
for mode in ('normal','opt'):
 log=read_source('EXEC','r15join_'+mode+'.log');require(b'Ran 6 tests' in log and log.strip().endswith(b'OK'),'JOINED_COURT')
normal=get(read_source('EXEC','r15_family_normal.log'));opt=get(read_source('EXEC','r15_family_opt.log'));require(normal==opt and len(normal)==6 and {x['mode'] for x in normal}=={'retained','new','abstain','forged','no_encounter','wrong_site'},'FAMILY_ROWS')
log=read_source('EXEC','r15_unpatched.log');require(b'FAILED (failures=7)' in log and log.count(b"AssertionError: 'BLOCKED' != 'PERFORMED'")==7,'UNPATCHED_ADVERSE_PRESERVED')
for k,n in plan['proposal_docs'].items():
 raw=read_source(k,n);proposal_docs[k]={'member':n,'sha256':sha(raw),'document':json.loads(raw)}
c=conn(D,False);old_heads=dict(c.execute('select * from org_head'));old_obj=set(c.execute('select * from org_object'));old_ver=set(c.execute('select * from org_version_nm'));old_parts=set(c.execute('select * from org_participant'));transforms={i for i,k in old_obj if k=='transformation'}
proposal_pins={};proposal_checks=collections.Counter();proposal_ref_by_identity=collections.defaultdict(list)
def pin_record(k,q):
 i=q['identity'];v=q.get('expected_current_version',q.get('expected_previous_version'));require(isinstance(v,str) and len(v)==64,'PROPOSAL_VERSION '+k);r=object_at(c,i,v,True)
 require(r['kind']=='transformation','PROPOSAL_KIND');before=q.get('before_payload',q.get('old_payload'))
 if before is not None:require(r['payload']==before,'BEFORE_PAYLOAD '+k+' '+i)
 if 'historical_grade_unchanged' in q:require(r['grade']==q['historical_grade_unchanged'],'ORIGINAL_GRADE '+k)
 if 'unchanged_grade' in q:require(r['grade']==q['unchanged_grade'],'ORIGINAL_GRADE '+k)
 if 'grade_unchanged' in q:require(q['grade_unchanged'] is True and current(c,i)['grade']==r['grade'],'ORIGINAL_GRADE '+k)
 if 'before_participant_pins' in q:
  expected=q['before_participant_pins'];raw=list(c.execute('select version,ordinal,endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(v,)))
  if expected and 'endpoint_id' in expected[0]:parts=[dict(zip(('version','ordinal','endpoint_id','endpoint_version','native_reference','role','binding_grade'),row)) for row in raw]
  else:parts=[dict(zip(('id','version','native_reference','role','binding_grade'),row[2:])) for row in raw]
  require(parts==expected,'PARTICIPANT_PINS '+k+' '+i);proposal_checks[k+'_participant_pins']+=len(parts)
 proposal_pins.setdefault(k,[]).append((i,v));proposal_checks[k]+=1;proposal_ref_by_identity[i].append({'source':k,'member':proposal_docs[k]['member'],'document_sha256':proposal_docs[k]['sha256'],'expected_version':v})
for k,pd in proposal_docs.items():
 d=pd['document'];rs=d.get('records',d.get('proposals',[]))
 if k=='BG17R1':rs=d['payload']['native_version_revision_requests']
 for q in rs:pin_record(k,q)
require(not proposal_docs,'NO_NEW_WORKER_PROPOSAL')
revised_ids={'TRANSFORMATION:R87:'+r[0] for r in plan['decisions']};proposal_not_revised=[]
source_tables=[n for n, in c.execute("select name from sqlite_master where type='table'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')];source_before={t:table_digest(c,t) for t in source_tables};cas_before={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')}
def direct():return {r[0] for r in c.execute("select distinct p.endpoint_id from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'")}
prior_direct=direct();require(len(prior_direct)==3255 and len(transforms)==272,'BASE_DENOMINATOR');contexts={};rows=[];new_parts=set();new_objects=set();refusals=0
with c:
 c.execute('BEGIN')
 for k,cfg in plan['contexts'].items():
  cid=cfg['id'];require(cid not in old_heads,'CONTEXT_COLLISION');src={k:verified[k] for k in cfg['source_keys']};dest='CO-B:B-CO-R149.03';parts=[];historical=[]
  members={'TRANSFORMATION:R87:'+r[0] for r in plan['decisions'] if k in r[2]}
  for i in cfg['basis']:parts.append({'id':i,'expected_version':current(c,i)['version'],'role':'MINE_A_source_qualified_context_basis'})
  # Exact original proposals and all source archives remain independently accessible by hash. Bind their original version rather than re-pinning silently.
  refs_by_source={}
  for source in cfg['source_keys']:
   if source in proposal_docs:
    pd=proposal_docs[source];refs_by_source[source]={'member':pd['member'],'sha256':pd['sha256'],'records_verified':proposal_checks[source]}
    for i,v in proposal_pins[source]:
     if i not in members and not (source=='MS45' and k=='CULTURE'):continue
     now=old_heads[i]
     if not any(q['id']==i and q['expected_version']==v for q in parts):parts.append({'id':i,'expected_version':v,'role':'original_worker_proposed_exact_predecessor','binding_mode':'HISTORICAL_EXACT_PIN' if v!=now else 'CURRENT_EXACT_PIN'})
     if v!=now:historical.append({'id':i,'original':v,'observed':now,'source':source})
  for i in sorted(members)+[dest]:
   if not any(q['id']==i and q['expected_version']==old_heads[i] for q in parts):parts.append({'id':i,'expected_version':old_heads[i],'role':'existing_transformation_exact_member' if i in transforms else 'existing_receiving_record'})
  payload={'title':cfg['title'],'actual_scope':cfg['actual'],'mulch_group':cfg['mulch_group'],'source_qualification':src,'original_proposal_documents':refs_by_source,'historical_pin_differences':historical,'exact_pins':parts,'scope':'R15 source-qualified constructional candidate: preserve exact original historical proposal bodies and predecessors, no serial stale application. Old adverse and current fresh successor contrasts kept distinct; actual owner intake and separate detached candidate evidence. No protected promotion.'};basis=list(dict.fromkeys([q['expected_version'] for q in parts]));ancestry=list(dict.fromkeys([q['expected_version'] for q in parts if q['id'].startswith('REL:')])) or basis[:1]
  p={'identity':'PROPOSAL:MINE_A:'+cid.removeprefix('REL:R87:'),'kind':'relation','expected_version':None,'relation_type':'proposed_shared_construction_relationship','grade':'PROVISIONAL_ORGANIZATION_PROPOSAL','basis_versions':basis,'ancestor_versions':ancestry,'existing_receiving_record':dest,'expected_receiving_version':current(c,dest)['version'],'base_manifest_sha256':BASE,'participants':parts,'payload':payload};d=prepare_delta(c,p)
  c.execute('SAVEPOINT context_test');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=BASE)=='APPENDED','PREVIEW_APPEND');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=BASE)=='ALREADY_APPLIED','PREVIEW_IDEMPOTENCE');c.execute('ROLLBACK TO context_test');c.execute('RELEASE context_test');require(not c.execute('select 1 from org_object where id=?',(p['identity'],)).fetchone(),'PREVIEW_ROLLBACK')
  for what in ['grade','pin','dest']:
   bad=copy.deepcopy(p)
   if what=='grade':bad['grade']='PROTECTED_RECEIVED'
   if what=='pin':bad['participants'][0]['expected_version']='0'*64;bad['participants'][0]['binding_mode']='CURRENT_EXACT_PIN'
   if what=='dest':bad['expected_receiving_version']='0'*64
   try:prepare_delta(c,bad)
   except (ValueError,KeyError):refusals+=1
   else:raise ValueError('BAD_CONTEXT_ACCEPTED '+what)
  refs=[{'round':ROUND,'source':src,'base_manifest':BASE,'native_preview_version':d['version_row'][0]}];typ=p['relation_type'];grade='SOURCE_QUALIFIED_CONSTRUCTION_CONTEXT_RECEIVED_NOT_PROTECTED';part=[(q['id'],q['expected_version'],q['id'],q['role'],'HISTORICAL_EXACT_PIN' if q.get('binding_mode')=='HISTORICAL_EXACT_PIN' else 'EXACT_PROJECTED_VERSION') for q in parts];v=digest([cid,'relation',None,typ,grade,payload,refs,part]);vr=(v,cid,None,typ,grade,dump(payload),dump(refs));pr=[(v,n,*q) for n,q in enumerate(part)]
  c.execute('insert into org_object values (?,?)',(cid,'relation'));c.execute('insert into org_version values (?,?,?,?,?,?,?)',vr);c.executemany('insert into org_participant values (?,?,?,?,?,?,?)',pr);c.execute('insert into org_head values (?,?)',(cid,v));new_objects.add((cid,'relation'));new_parts.update(pr);contexts[k]={'id':cid,'version':v,'preview':d['version_row'][0],'participants':len(part),'original_historical_pin_differences':historical}
 for k,entry in plan['existing_contexts'].items():
  require(current(c,entry['id'])['version']==entry['version'],'INHERITED_CONTEXT_MISMATCH '+k)
 for suffix,grade,ks,actual,remaining in plan['decisions']:
  i='TRANSFORMATION:R87:'+suffix;prev=current(c,i,True);require(prev['kind']=='transformation' and prev['version']==old_heads[i]==plan['expected_heads'][suffix],'TRANSFORM_HEAD');old=prev['version'];parts=list(c.execute('select endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(old,)));pins=[contexts[k] if k in contexts else plan['existing_contexts'][k] for k in ks];refs=prev['provenance']+[{'round':ROUND,'base_manifest_sha256':BASE,'previous_version':old,'source_qualified_context_versions':{p['id']:p['version'] for p in pins},'original_proposal_refs':proposal_ref_by_identity[i],'qualification':'MINE-A candidate synthesis of exact archived evidence. Separate cuts not falsely joined, no independent or protected promotion.'}];payload=dict(prev['payload']);before=payload.get('remaining');before_grade=payload.get('functional_adequacy','not_reconciled_in_this_pass');payload.update(remaining=remaining,functional_adequacy=grade,reconciliation_scope='bounded candidate evidence, not general realization or protected discharge',demonstrated_local_scope=actual,reconciliation_round=ROUND,prior_demonstrated_local_scope=prev['payload'].get('demonstrated_local_scope'),prior_reconciliation_round=prev['payload'].get('reconciliation_round'))
  if 'remaining_transformation' in payload:payload['remaining_transformation']=remaining
  parts.extend((p['id'],p['version'],p['id'],'source_qualified_reconciliation_context','EXACT_PROJECTED_VERSION') for p in pins if not any(q[0]==p['id'] and q[1]==p['version'] for q in parts));v=digest([i,'transformation',old,prev['relation_type'],prev['grade'],payload,refs,parts]);vr=(v,i,old,prev['relation_type'],prev['grade'],dump(payload),dump(refs));pr=[(v,n,*q) for n,q in enumerate(parts)];rows.append((i,old,v,vr,pr,{'identity':i,'before':old,'after':v,'historical_grade_unchanged':prev['grade'],'before_functional_adequacy':before_grade,'functional_adequacy':grade,'before_residual':before,'demonstrated_scope':actual,'remaining_residual':remaining,'context_pins':{p['id']:p['version'] for p in pins},'original_proposal_refs':proposal_ref_by_identity[i]}))
 def apply(r,expected=None):
  i,old,v,vr,pr,_=r;now=current(c,i);require(now['kind']=='transformation','KIND');require(expected is None or expected==now['version'],'STALE_EXPECTED')
  if now['version']==v:
   require(c.execute('select * from org_version where version=?',(v,)).fetchone()==vr and list(c.execute('select * from org_participant where version=? order by ordinal',(v,)))==pr,'IDEMPOTENCE_CONTENT');return 'ALREADY_APPLIED'
  require(now['version']==old,'HEAD_CHANGED');c.execute('insert into org_version values (?,?,?,?,?,?,?)',vr);c.executemany('insert into org_participant values (?,?,?,?,?,?,?)',pr);require(c.execute('update org_head set version=? where object_id=? and version=?',(v,i,old)).rowcount==1,'HEAD_CAS');return 'APPLIED'
 c.execute('SAVEPOINT revisions')
 for r in rows:require(apply(r)=='APPLIED','REHEARSAL');require(apply(r)=='ALREADY_APPLIED','IDEMPOTENCE')
 c.execute('ROLLBACK TO revisions');c.execute('RELEASE revisions');require(dict(c.execute('select * from org_head'))==old_heads|{q['id']:q['version'] for q in contexts.values()},'ROLLBACK')
 for r in rows:
  try:apply(r,'0'*64)
  except ValueError as e:require('STALE_EXPECTED' in str(e),'WRONG_REFUSAL')
  else:raise ValueError('STALE_ACCEPTED')
  require(apply(r)=='APPLIED','APPLY');new_parts.update(r[4]);require(object_at(c,r[0],r[1],True)['version']==r[1],'PREDECESSOR_LOST')
 expected_heads=old_heads|{q['id']:q['version'] for q in contexts.values()}|{r[0]:r[2] for r in rows};require(dict(c.execute('select * from org_head'))==expected_heads,'HEAD_CONSERVATION');require(set(c.execute('select * from org_object'))==old_obj|new_objects,'OBJECT_CONSERVATION');nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));require(old_ver<=nv and len(nv)-len(old_ver)==len(rows)+len(contexts),'VERSION_CONSERVATION');require(np==old_parts|new_parts,'PART_CONSERVATION');require(all(cas_before[t]<=set(c.execute('select * from '+t)) for t in cas_before),'CAS_CONSERVATION');require(source_before=={t:table_digest(c,t) for t in source_tables},'SOURCE_CONSERVATION');require(direct()==prior_direct,'DIRECT_CONSERVATION');require(c.execute('pragma integrity_check').fetchone()==('ok',) and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 distribution=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy','not_reconciled_in_this_pass') for i in transforms);fronts={}
 for i,k in sorted(old_obj):
  if i.startswith('REL:R87:G4_A62_FRONT:') and i.endswith(':FULL_CONTEXT'):
   p=current(c,i,True)['payload'];members=set(p.get('exact_member_versions',{}));fronts[i]={'title':p.get('title'),'original_identity_memberships':len(members),'revised_members':sorted(members & {r[0] for r in rows}),'cumulative_distribution':dict(collections.Counter(current(c,t,True)['payload'].get('functional_adequacy','not_reconciled_in_this_pass') for t in sorted(members&transforms)))}
 receipt={'round':ROUND,'base_manifest':BASE,'base_db':DB,'sources':verified,'contexts':contexts,'recruited_existing_contexts':plan['existing_contexts'],'mulch_groupings':{k:v['mulch_group'] for k,v in plan['contexts'].items()},'records':[r[5] for r in rows],'native_transformations':len(transforms),'distribution':dict(sorted(distribution.items())),'front_identity_membership_not_rebound':fronts,'native_transaction':'Existing RECEIVE provisional previews for contexts; existing CAS successor transaction for actual transformations. Historical proposal pins conserved without silent rebind.','tests':{'context_rollback_idempotence':len(contexts),'context_negative_controls':refusals,'transformation_rollback_idempotence':len(rows),'stale_expected_refused':len(rows),'integrity':'OK_FK0','all_prior_versions_and_participants_conserved':True,'all_source_tables_conserved':len(source_tables),'original_cas_rows_conserved':True,'direct_comparisons_conserved':len(prior_direct),'exact_original_proposal_checks':dict(proposal_checks),'original_proposals_not_revised_this_round':proposal_not_revised},'counts':{'objects_before':len(old_obj),'objects_after':len(old_obj)+len(new_objects),'versions_before':len(old_ver),'versions_after':len(nv),'participants_before':len(old_parts),'participants_after':len(np)}, 'scope':plan['scope']};m['h01_residual_r15']=receipt;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'H01_RESIDUAL_R15_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(old_obj)+len(new_objects),versions=len(nv),participants=len(np),h01_residual_r15=receipt);O.write_text(json.dumps(om,ensure_ascii=False,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','H01_RESIDUAL_R15_receipt.json',I.name,'apply_h01_residual_r15.py']+[str(p.relative_to(B)) for p in sorted(ev.glob('*.zip'))]:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':receipt['counts'],'distribution':receipt['distribution'],'manifest':sha(M.read_bytes()),'db':sha(D.read_bytes()),'payloads':len(m['payloads']),'contexts':contexts,'fronts':{k:len(v['revised_members']) for k,v in fronts.items()}}))
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted(['MANIFEST.json']+list(m['payloads'])):
   zi=zipfile.ZipInfo(n,(2026,12,7,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(B/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 print('ZIP',sha(Path(sys.argv[2]).read_bytes()))
