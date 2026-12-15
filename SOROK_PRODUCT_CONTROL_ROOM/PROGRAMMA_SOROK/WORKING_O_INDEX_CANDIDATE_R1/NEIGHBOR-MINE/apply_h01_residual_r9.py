"""Conserving native successor transaction for H01 R9; authenticates detached H34/H33 reciprocal execution."""
import collections,copy,hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import current,object_at,digest,prepare_delta,apply_disposable_delta
from neighbor_mine_physical import table_digest
BASE='b53029b0022197391c4530d104b3f201a0784930905dfd5e5f9fb7386e88a9f5';DB='def585dafdf0ff0a32470538a164565f4e667a55acc96b624a995aba91ee87fd';ROUND='H01_RESIDUAL_R9_20261206'
B=Path(sys.argv[1]);M=B/'MANIFEST.json';D=B/'neighbor_mine.sqlite';O=B/'ORG_MANIFEST.json';I=B/'H01_RESIDUAL_R9_decisions.json';ev=B/'H01_R9_EVIDENCE'
require(sha(M.read_bytes())==BASE and sha(D.read_bytes())==DB,'BASE_MISMATCH');m=json.loads(M.read_text());plan=json.loads(I.read_text());verified={};originals={}
for n,e in m['payloads'].items():
 b=(B/n).read_bytes();require(len(b)==e['bytes'] and sha(b)==e['sha256'],'BASE_PAYLOAD '+n)
for k,s in plan['sources'].items():
 p=ev/s['file'];require(sha(p.read_bytes())==s['sha256'],'ARCHIVE '+k)
 with zipfile.ZipFile(p) as z:
  ns=z.namelist();require(len(ns)==len(set(ns)) and all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in ns) and z.testzip() is None,'ZIP '+k)
  manifest=s['manifest'];j=json.loads(z.read(manifest))
  def verify_source(e,b):require(sha(b)==e['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha'],'GIT_SOURCE '+e['path'])
  if k=='AFFECT':
   entries=j['projection'];require(len(entries)==184 and j['head']==s['cut'] and j['normal_methods']==j['optimized_methods']==23,'H34_HEAD_COUNT')
   for e in entries:verify_source(e,z.read('source/'+e['path']))
   require(j['normal_exit']==j['optimized_exit']==j['compile_exit']==0,'H34_EXECUTION')
   for n in ('r2_normal','r2_opt'):
    require(z.read(n+'.exit').strip()==b'0' and b'Ran 23 tests' in z.read(n+'.log') and z.read(n+'.log').strip().endswith(b'OK'),'H34_LOG')
   count=len(entries)
  else:
   j=j.get('payloads',j.get('files',j))
   for n,e in j.items():
    b=z.read(n);require(sha(b)==(e['sha256'] if isinstance(e,dict) else e),'MANIFEST '+k+' '+n)
    if isinstance(e,dict) and 'bytes' in e:require(len(b)==e['bytes'],'LENGTH')
   count=len(j)
   if k=='OTHER':
    lock=json.loads(z.read('H33_SOURCE_LOCK.json'));require(len(lock)==182,'M2_PROJECTION_COUNT')
    for n,e in lock.items():verify_source({'path':n,'sha':e['git_blob'],'sha256':e['sha256']},z.read('source/'+n))
    for n in ('final-normal','final-opt'):
     log=z.read('M1_DETACHED_PROPOSAL/'+n+'.log');require(b'Ran 4 tests' in log and log.strip().endswith(b'OK'),'M2_DETACHED_LOG')
   if k=='JOIN':
    lock=json.loads(z.read('projection_lock.json'));require(len(lock['paths'])==186,'JOIN_PROJECTION_COUNT')
    def lockrow(b):return {'sha256':sha(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
    with zipfile.ZipFile(ev/plan['sources']['AFFECT']['file']) as ra,zipfile.ZipFile(ev/plan['sources']['OTHER']['file']) as rb:
     ml=json.loads(ra.read('H34_R2_MANIFEST.json'));bl=json.loads(rb.read('H33_SOURCE_LOCK.json'))
     expected={e['path']:{'sha256':e['sha256'],'git_blob':e['sha']} for e in ml['projection']}
     for n in ('SEAM/NEIGHBORMULCH/neighbor_runtime.py','SEAM/NEIGHBORMULCH/tests/test_h33_m2_departure.py'):expected[n]=bl[n]
     for n in ('attention_field.py','runtime.py'):expected['SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'+n]=lockrow(z.read('rebased/'+n))
     expected['SEAM/NEIGHBORMULCH/tests/test_h33_m2_departure_ruhh.py']=lockrow(rb.read('M1_DETACHED_PROPOSAL/test_h33_m2_departure_ruhh.py'))
     require(expected==lock['paths'],'JOIN_EXACT_LOCK')
    for mode in ('normal','opt'):
     require(z.read('r9_'+mode+'.exit').strip()==b'0','JOIN_EXIT');log=z.read('r9_'+mode+'.log');require(b'Ran 6 tests' in log and log.strip().endswith(b'OK') and b'H33 detached R' in log,'JOIN_LOG')
  cfg=plan['contexts'][k]
  if 'proposal' in cfg:originals[k]={'proposal':json.loads(z.read(cfg['proposal'])),'sha256':sha(z.read(cfg['proposal']))}
  if 'preview' in cfg:originals[k]['preview_sha256']=sha(z.read(cfg['preview']))
  if 'native_proposal' in cfg:originals[k]={'native_proposal':json.loads(z.read(cfg['native_proposal'])),'native_proposal_sha256':sha(z.read(cfg['native_proposal']))}
  verified[k]={**s,'archive_members':len(ns),'declared_verified':count,'manifest_sha256':sha(z.read(manifest))}
c=conn(D,False);old_heads=dict(c.execute('select * from org_head'));old_obj=set(c.execute('select * from org_object'));old_ver=set(c.execute('select * from org_version_nm'));old_parts=set(c.execute('select * from org_participant'));transforms={i for i,k in old_obj if k=='transformation'}
source_tables=[n for n, in c.execute("select name from sqlite_master where type='table'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')];source_before={t:table_digest(c,t) for t in source_tables};cas_before={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')}
def direct():return {r[0] for r in c.execute("select distinct p.endpoint_id from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'")}
prior_direct=direct();require(len(prior_direct)==3255 and len(transforms)==272,'BASE_DENOMINATOR');contexts={};rows=[];new_parts=set();new_objects=set();refusals=0
with c:
 c.execute('BEGIN')
 for k,cfg in plan['contexts'].items():
  cid=cfg['id'];require(cid not in old_heads,'CONTEXT_COLLISION');src=verified[k];dest='CO-B:B-CO-R149.03';parts=[];historical=[];orig=originals.get(k,{}).get('proposal')
  if orig:
   dest=orig['existing_receiving_record'];require(current(c,dest)['version']==orig['expected_receiving_version'],'DESTINATION_CONFLICT')
   for q in orig['participants']:
    object_at(c,q['id'],q['expected_version']);v=current(c,q['id'])['version'];p=copy.deepcopy(q);p['binding_mode']='HISTORICAL_EXACT_PIN' if v!=q['expected_version'] else 'CURRENT_EXACT_PIN';parts.append(p)
    if v!=q['expected_version']:historical.append({'id':q['id'],'original':q['expected_version'],'observed':v})
   for v in orig['basis_versions']+orig['ancestor_versions']:require(c.execute('select 1 from org_version where version=?',(v,)).fetchone(),'ORIGINAL_BASIS_MISSING')
  else:
   for i in cfg['basis']:parts.append({'id':i,'expected_version':current(c,i)['version'],'role':'MINE_A_source_qualified_context_basis'})
  # Source proposals remain exact historical versions; append qualified current pins separately.
  native=originals.get(k,{}).get('native_proposal')
  if native:
   for q in native.get('proposals',native.get('records',[])):
    i=q.get('id',q.get('identity'));v=q.get('expected_native_version',q.get('expected_previous_version',q.get('expected_current_version',q.get('expected_version_at_reported_R3',q.get('publisher_reported_version')))));old_native=object_at(c,i,v,True);now=old_heads[i]
    if 'before_payload' in q:require(old_native['payload']==q['before_payload'],'ORIGINAL_BEFORE_PAYLOAD '+i)
    parts.append({'id':i,'expected_version':v,'role':'original_worker_proposed_exact_predecessor','binding_mode':'HISTORICAL_EXACT_PIN' if v!=now else 'CURRENT_EXACT_PIN'})
    if v!=now:historical.append({'id':i,'original':v,'observed':now})
  owner_proposal=cfg.get('historical_owner_proposal')
  if owner_proposal:
   for i,v in owner_proposal['pins'].items():
    object_at(c,i,v,True);now=old_heads[i];parts.append({'id':i,'expected_version':v,'role':'original_owner_proposal_exact_predecessor','binding_mode':'HISTORICAL_EXACT_PIN' if v!=now else 'CURRENT_EXACT_PIN'})
    if v!=now:historical.append({'id':i,'original':v,'observed':now,'source':owner_proposal['receipt']})
  for i in ['TRANSFORMATION:R87:'+r[0] for r in plan['decisions'] if k in r[2]]+[dest]:
   if not any(q['id']==i and q['expected_version']==old_heads[i] for q in parts):parts.append({'id':i,'expected_version':old_heads[i],'role':'existing_transformation_exact_member' if i in transforms else 'existing_receiving_record'})
  payload={'title':cfg['title'],'actual_scope':cfg['actual'],'mulch_group':cfg['mulch_group'],'historical_owner_proposal':owner_proposal,'source_qualification':src,'original_proposal':orig,'original_native_transformation_proposal':native,'original_native_proposal_sha256':originals.get(k,{}).get('native_proposal_sha256'),'original_proposal_sha256':originals.get(k,{}).get('sha256'),'original_preview_sha256':originals.get(k,{}).get('preview_sha256'),'historical_pin_differences':historical,'exact_pins':parts,'scope':'Attributed controlled candidate evidence; not independent acceptance of MINE-A or protected receiving. R8 groups are reciprocal constructional syntheses. H33/M2 owner, AG17 candidate and BG13 independent evidence attributed; MINE-A fresh six tests per mode at detached combined projection, not actual joined causal compound or protected receipt.'};basis=list(dict.fromkeys([q['expected_version'] for q in parts]+(orig['basis_versions'] if orig else [])));ancestry=list(dict.fromkeys((orig['ancestor_versions'] if orig else [])+[q['expected_version'] for q in parts if q['id'].startswith('REL:')])) or basis[:1]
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
  i='TRANSFORMATION:R87:'+suffix;prev=current(c,i,True);require(prev['kind']=='transformation' and prev['version']==old_heads[i]==plan['expected_heads'][suffix],'TRANSFORM_HEAD');old=prev['version'];parts=list(c.execute('select endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(old,)));pins=[contexts[k] if k in contexts else plan['existing_contexts'][k] for k in ks];refs=prev['provenance']+[{'round':ROUND,'base_manifest_sha256':BASE,'previous_version':old,'source_qualified_context_versions':{p['id']:p['version'] for p in pins},'qualification':'MINE-A candidate synthesis of exact archived evidence. Separate cuts not falsely joined, no independent or protected promotion.'}];payload=dict(prev['payload']);before=payload.get('remaining');before_grade=payload.get('functional_adequacy','not_reconciled_in_this_pass');payload.update(remaining=remaining,functional_adequacy=grade,reconciliation_scope='bounded candidate evidence, not general realization or protected discharge',demonstrated_local_scope=actual,reconciliation_round=ROUND,prior_demonstrated_local_scope=prev['payload'].get('demonstrated_local_scope'),prior_reconciliation_round=prev['payload'].get('reconciliation_round'))
  if 'remaining_transformation' in payload:payload['remaining_transformation']=remaining
  parts.extend((p['id'],p['version'],p['id'],'source_qualified_reconciliation_context','EXACT_PROJECTED_VERSION') for p in pins if not any(q[0]==p['id'] and q[1]==p['version'] for q in parts));v=digest([i,'transformation',old,prev['relation_type'],prev['grade'],payload,refs,parts]);vr=(v,i,old,prev['relation_type'],prev['grade'],dump(payload),dump(refs));pr=[(v,n,*q) for n,q in enumerate(parts)];rows.append((i,old,v,vr,pr,{'identity':i,'before':old,'after':v,'historical_grade_unchanged':prev['grade'],'before_functional_adequacy':before_grade,'functional_adequacy':grade,'before_residual':before,'demonstrated_scope':actual,'remaining_residual':remaining,'context_pins':{p['id']:p['version'] for p in pins}}))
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
 receipt={'round':ROUND,'base_manifest':BASE,'base_db':DB,'sources':verified,'contexts':contexts,'recruited_existing_contexts':plan['existing_contexts'],'mulch_groupings':{k:v['mulch_group'] for k,v in plan['contexts'].items()},'records':[r[5] for r in rows],'native_transformations':len(transforms),'distribution':dict(sorted(distribution.items())),'front_identity_membership_not_rebound':fronts,'native_transaction':'Existing RECEIVE provisional previews for contexts; existing CAS successor transaction for actual transformations. Historical proposal pins conserved without silent rebind.','tests':{'context_rollback_idempotence':len(contexts),'context_negative_controls':refusals,'transformation_rollback_idempotence':len(rows),'stale_expected_refused':len(rows),'integrity':'OK_FK0','all_prior_versions_and_participants_conserved':True,'all_source_tables_conserved':len(source_tables),'original_cas_rows_conserved':True,'direct_comparisons_conserved':len(prior_direct)},'counts':{'objects_before':len(old_obj),'objects_after':len(old_obj)+len(new_objects),'versions_before':len(old_ver),'versions_after':len(nv),'participants_before':len(old_parts),'participants_after':len(np)}, 'scope':'R9 reciprocal H34 R2/H33 M2. Actual higher-order affect as object through depth four and AG17 owner-candidate intake, separate actual departure-to-meaning consumer on detached rebased 186-path projection, 6 methods each normal/-O freshly executed. Actual departure causality but not single compound private/affect/relationship/NEIGHBOR life course or owner adoption of detached patch. H34 two hosted runs failure one in progress, M2 two failures at inspected cut. Six owner proposal pins preserved at historical versions, not silently rebound. B32 global tail, B39 principal alias, BG13 motif lifecycle, H17/BG12 standing and actual labor redistribution remain. Prior BG10 narrow independent confirmation retained. Positive ordinary company still missing the specific reciprocal noninstrumental course; no new pleasure score or compulsory formation. No empirical, capable live, real human deployment or protected promotion. HQ_CURRENTNESS_HOLD remains.' };m['h01_residual_r9']=receipt;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'H01_RESIDUAL_R9_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(old_obj)+len(new_objects),versions=len(nv),participants=len(np),h01_residual_r9=receipt);O.write_text(json.dumps(om,ensure_ascii=False,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','H01_RESIDUAL_R9_receipt.json',I.name,'apply_h01_residual_r9.py']+[str(p.relative_to(B)) for p in sorted(ev.glob('*.zip'))]:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':receipt['counts'],'distribution':receipt['distribution'],'manifest':sha(M.read_bytes()),'db':sha(D.read_bytes()),'payloads':len(m['payloads']),'contexts':contexts,'fronts':{k:len(v['revised_members']) for k,v in fronts.items()}}))
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted(['MANIFEST.json']+list(m['payloads'])):
   zi=zipfile.ZipInfo(n,(2026,12,6,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(B/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 print('ZIP',sha(Path(sys.argv[2]).read_bytes()))
