"""Conserving native successor transaction for H01 R12; authenticates compound native evidence, exact owner unions, and independent material selection."""
import collections,copy,hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import current,object_at,digest,prepare_delta,apply_disposable_delta
from neighbor_mine_physical import table_digest
BASE='de20b86b78f1245c9b865756a7152fad73e6bdb9cd0e34b232c3a36253cc489d';DB='0dd628bf0213f87252a68f9ca1344226dac2591bf04edfce9c9e9d79e208df1d';ROUND='H01_RESIDUAL_R12_20261206'
B=Path(sys.argv[1]);M=B/'MANIFEST.json';D=B/'neighbor_mine.sqlite';O=B/'ORG_MANIFEST.json';I=B/'H01_RESIDUAL_R12_decisions.json';ev=B/'H01_R12_EVIDENCE'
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
  manifest=src['manifest'];raw=z.read(manifest);j=json.loads(raw)
  if k=='H41':
   require(j['head']==src['cut'] and j['m2']=='22a1d41ba76f229e4662386ad60b1589b6db6812','H41_OWNER_HEAD');entries=j['projection'];count=len(entries);require(count==222,'H41_PATHS')
   for e in entries:
    b=z.read('source/'+e['path']);require(sha(b)==e['sha256'] and git_blob(b)==e['sha'],'GIT_SOURCE '+e['path'])
   locks[k]={e['path']:{'sha256':e['sha256'],'git_blob':e['sha']} for e in entries};require(len(j['changes'])==10,'H41_CHANGED')
   for mode in ('normal','opt'):
    require(z.read('h41_'+mode+'.exit').strip()==b'0' and z.read('h41_'+mode+'.log').strip().endswith(b'OK'),'H41_OWNER_LOG '+mode)
    require(z.read('h41_reg_'+mode+'.exit').strip()==b'0' and z.read('h41_reg_'+mode+'.log').strip().endswith(b'OK'),'H41_REG_LOG '+mode)
  elif k=='H46':
   count=len(j);require(count==228,'H46_PATHS');locks[k]={}
   for n,e in j.items():
    b=z.read('source/'+n);require(sha(b)==e['sha256'] and git_blob(b)==e['gitblob'],'GIT_SOURCE '+n);locks[k][n]={'sha256':e['sha256'],'git_blob':e['gitblob']}
   for mode in ('normal','optimized'):
    require(z.read('evidence/owner-'+mode+'.exit').strip()==b'0' and b'Ran 23 tests' in z.read('evidence/owner-'+mode+'.log') and z.read('evidence/owner-'+mode+'.log').strip().endswith(b'OK'),'H46_OWNER_LOG '+mode)
   pins=json.loads(z.read('evidence/H46_M1_CONSUMER_PINS.json'));require(pins['m1']==plan['sources']['H41']['cut'],'H46_SELECTOR_M1');require(locks[k][pins['path']]['git_blob']==pins['before'],'H46_SELECTOR_BEFORE');require(git_blob(z.read('detached/'+pins['path']))==pins['after'] and git_blob(z.read('detached/'+pins['test_path']))==pins['test_sha'],'H46_SELECTOR_AFTER')
  else:
   items=j.get('payloads',j.get('files',j));count=len(items)
   for n,e in items.items():
    b=z.read(n);require(sha(b)==(e['sha256'] if isinstance(e,dict) else e),'MANIFEST '+k+' '+n)
    if isinstance(e,dict) and 'bytes' in e:require(len(b)==e['bytes'],'LENGTH')
   if k in ('H44','H45'):
    l=json.loads(z.read(k+'_SOURCE_LOCK.json'));require(len(l)=={'H44':213,'H45':214}[k],'M2_PATHS');locks[k]=l
    for n,e in l.items():
     b=z.read('source/'+n);require(sha(b)==e['sha256'] and git_blob(b)==e['git_blob'],'GIT_SOURCE '+n)
   if k=='H45':
    for e in json.loads(z.read('H45_M1_CONSUMER_PINS.json')):
     if e['before'] is not None:require(locks[k][e['path']]['git_blob']==e['before'],'H45_SELECTOR_BEFORE')
     b=z.read('detached/'+e['path']);require(git_blob(b)==e['after'] and sha(b)==e['sha256'],'H45_SELECTOR_AFTER')
   if k=='AG23':require(count==64,'AG23_PAYLOADS')
   if k=='BG17R1':require(count==77,'BG17R1_PAYLOADS')
   if k=='HB34':require(count==32,'HB34_PAYLOADS')
  verified[k]={**src,'archive_members':len(ns),'declared_verified':count,'manifest_sha256':sha(raw)}
# Fresh exact H46 projection: all owner-specific H41 changed paths match; no invented full Git join.
lock=json.loads(read_source('EXEC','r12_projection_lock.json'));require(len(lock['paths'])==228 and lock['H41']==plan['sources']['H41']['cut'] and lock['H46']==plan['sources']['H46']['cut'],'H46_FRESH_LOCK')
require({n:{'sha256':e['sha256'],'git_blob':e['gitblob']} for n,e in lock['paths'].items()}==locks['H46'],'H46_LOCK_MATCH');hm=json.loads(read_source('H41','H41_MANIFEST.json'));require(lock['h41_exact_changed_paths']==[e['path'] for e in hm['changes']],'H41_CHANGED_LOCK')
for e in hm['changes']:require(locks['H46'][e['path']]['sha256']==e['sha256'],'H41_CHANGED_MISMATCH '+e['path'])
for mode in ('normal','opt'):
 for suite,num in [('focus',6),('selector',1)]:
  log=read_source('EXEC','r12_'+suite+'_'+mode+'.log');require(read_source('EXEC','r12_'+suite+'_'+mode+'.exit').strip()==b'0' and ('Ran '+str(num)+' test').encode() in log and log.strip().endswith(b'OK'),'R12_FRESH_LOG '+suite+' '+mode)
 # Interrupted attempt stays a separate adverse/partial receipt, including wrong module name.
 log=read_source('EXEC','r12_'+mode+'.log');require(b'test_h44_m2_asymmetric_encounter' in log and b'ERROR' in log and b'h41_ag22_culture_probe' in log,'INTERRUPTED_LOG');require(not log.strip().endswith(b'OK'),'NO_FALSE_BROAD_PASS')
observed=json.loads(read_source('EXEC','OBSERVED_EXTERNAL_RECEIPTS.json'));require(len(observed['C16a']['required_jobs'])==10 and all(v=='success' for v in observed['C16a']['required_jobs'].values()),'C16A_READBACK');require(observed['F05']['grade']=='EXACT_OWNER_RETURN_READ_ONLY_RAW_ARCHIVE_PENDING_TRANSFER' and observed['IE']['grade']=='COMMITTED_UNTESTED_AT_OBSERVATION','NO_PROMOTION')
for k,n in [('AG23','AG23_native_proposals.json'),('HB34','H34_TRANSFORMATION_VERSION_PROPOSALS.json'),('BG17R1','proposal.json')]:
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
require(proposal_checks['AG23']==8 and proposal_checks['HB34']==6 and proposal_checks['BG17R1']==6,'PROPOSAL_DENOMINATOR')
require({i for k in proposal_pins for i,v in proposal_pins[k]}<= {'TRANSFORMATION:R87:'+r[0] for r in plan['decisions']},'PROPOSAL_ID_CONSERVATION')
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
     if i not in members:continue
     now=old_heads[i]
     if not any(q['id']==i and q['expected_version']==v for q in parts):parts.append({'id':i,'expected_version':v,'role':'original_worker_proposed_exact_predecessor','binding_mode':'HISTORICAL_EXACT_PIN' if v!=now else 'CURRENT_EXACT_PIN'})
     if v!=now:historical.append({'id':i,'original':v,'observed':now,'source':source})
  for i in sorted(members)+[dest]:
   if not any(q['id']==i and q['expected_version']==old_heads[i] for q in parts):parts.append({'id':i,'expected_version':old_heads[i],'role':'existing_transformation_exact_member' if i in transforms else 'existing_receiving_record'})
  payload={'title':cfg['title'],'actual_scope':cfg['actual'],'mulch_group':cfg['mulch_group'],'source_qualification':src,'original_proposal_documents':refs_by_source,'historical_pin_differences':historical,'exact_pins':parts,'scope':'R12 source-qualified compound constructional candidate; preserve immutable original R10 proposal bodies/pins, exact rebase on R11, old and new adverse evidence. H41/H46 exact selected projection and separate detached housing selector; attributed owner/independent results distinguished. No independent acceptance of MINE-A or protected promotion.'};basis=list(dict.fromkeys([q['expected_version'] for q in parts]));ancestry=list(dict.fromkeys([q['expected_version'] for q in parts if q['id'].startswith('REL:')])) or basis[:1]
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
 receipt={'round':ROUND,'base_manifest':BASE,'base_db':DB,'sources':verified,'contexts':contexts,'recruited_existing_contexts':plan['existing_contexts'],'mulch_groupings':{k:v['mulch_group'] for k,v in plan['contexts'].items()},'records':[r[5] for r in rows],'native_transformations':len(transforms),'distribution':dict(sorted(distribution.items())),'front_identity_membership_not_rebound':fronts,'native_transaction':'Existing RECEIVE provisional previews for contexts; existing CAS successor transaction for actual transformations. Historical proposal pins conserved without silent rebind.','tests':{'context_rollback_idempotence':len(contexts),'context_negative_controls':refusals,'transformation_rollback_idempotence':len(rows),'stale_expected_refused':len(rows),'integrity':'OK_FK0','all_prior_versions_and_participants_conserved':True,'all_source_tables_conserved':len(source_tables),'original_cas_rows_conserved':True,'direct_comparisons_conserved':len(prior_direct),'exact_original_proposal_checks':dict(proposal_checks)},'counts':{'objects_before':len(old_obj),'objects_after':len(old_obj)+len(new_objects),'versions_before':len(old_ver),'versions_after':len(nv),'participants_before':len(old_parts),'participants_after':len(np)}, 'scope':plan['scope']+' Fresh 228-path H46 exact selected projection with ten H41 changed paths verified; six H44/H45/H46 focused methods each mode and one detached housing selector each mode. Broad H41 test rerun wrong module and interrupted; not a new full developmental PASS. H41 actual AG22/H43 owner adoption. AG23 pair motif, BG17R1 independently renewed care and HB34 configural learned candidate remain detached. F05 owner receipt only, raw archive pending; actual blocked live choice, no strict takeup. C16a ten required jobs success exact earlier cut; IE b989d1c7 queued, no test credit. B32/B39, actual organized-life cessation, historically constituted home, labor appropriation, genuine human control and durable source standing remain. No protected promotion; HQ_CURRENTNESS_HOLD.'};m['h01_residual_r12']=receipt;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'H01_RESIDUAL_R12_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(old_obj)+len(new_objects),versions=len(nv),participants=len(np),h01_residual_r12=receipt);O.write_text(json.dumps(om,ensure_ascii=False,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','H01_RESIDUAL_R12_receipt.json',I.name,'apply_h01_residual_r12.py']+[str(p.relative_to(B)) for p in sorted(ev.glob('*.zip'))]:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':receipt['counts'],'distribution':receipt['distribution'],'manifest':sha(M.read_bytes()),'db':sha(D.read_bytes()),'payloads':len(m['payloads']),'contexts':contexts,'fronts':{k:len(v['revised_members']) for k,v in fronts.items()}}))
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted(['MANIFEST.json']+list(m['payloads'])):
   zi=zipfile.ZipInfo(n,(2026,12,6,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(B/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 print('ZIP',sha(Path(sys.argv[2]).read_bytes()))
