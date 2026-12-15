"""Conserving native successor transaction for H01 R13; authenticates compound native evidence, exact owner unions, and independent material selection."""
import collections,copy,hashlib,json,sys,zipfile
from pathlib import Path,PurePosixPath
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import current,object_at,digest,prepare_delta,apply_disposable_delta
from neighbor_mine_physical import table_digest
BASE='d4d2db07f9c8194053be6d7af536ac55d00b6e4c550082f15c596d67f21f226c';DB='85fd8ae57b4c272827a4b7aa533ad6bc0a8cc54512e8beb5ad62c38353cc84bf';ROUND='H01_RESIDUAL_R13_20261206'
B=Path(sys.argv[1]);M=B/'MANIFEST.json';D=B/'neighbor_mine.sqlite';O=B/'ORG_MANIFEST.json';I=B/'H01_RESIDUAL_R13_decisions.json';ev=B/'H01_R13_EVIDENCE'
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
  if k=='H45':
   require(j['head']==src['cut'] and j['m2']=='04c72938f4277f693fdabc2569c6bf479e96e93f','H45_OWNER_HEAD');entries=j['projection'];count=len(entries);require(count==240,'H45_PATHS')
   for e in entries:
    b=z.read('source/'+e['path']);require(sha(b)==e['sha256'] and git_blob(b)==e['sha'],'GIT_SOURCE '+e['path'])
   locks[k]={e['path']:{'sha256':e['sha256'],'git_blob':e['sha']} for e in entries};require(len(j['changes'])==4,'H45_CHANGED')
   for mode in ('normal','opt'):
    log=z.read('h45_final_'+mode+'.log');require(z.read('h45_final_'+mode+'.exit').strip()==b'0' and b'Ran 20 tests' in log and log.strip().endswith(b'OK'),'H45_OWNER_LOG '+mode)
  else:
   items=j.get('payloads',j.get('files',j));count=len(items)
   for n,e in items.items():
    b=z.read(n);require(sha(b)==(e['sha256'] if isinstance(e,dict) else e),'MANIFEST '+k+' '+n)
    if isinstance(e,dict) and 'bytes' in e:require(len(b)==e['bytes'],'LENGTH')
   require(count=={'OWNER':108,'EXEC':66,'AG25':62,'AG25_ADD':84,'HB35':28,'MS45':24}[k],'PAYLOAD_COUNT '+k)
   if k=='OWNER':
    osrc=json.loads(z.read('ORIGINALS.json'));require(set(osrc)=={'H42','H43','H44'},'OWNER_ORIGINALS')
    for tag,count_paths,changed in [('H42',227,10),('H43',229,9),('H44',239,25)]:
     mm=json.loads(z.read(tag+'/'+tag+'_MANIFEST.json'));require(mm['head']==osrc[tag]['head'] and len(mm['projection'])==count_paths and len(mm['changes'])==changed,'OWNER_DELTA '+tag)
     for e in mm['changes']:
      b=z.read(tag+'/source/'+e['path']);require(sha(b)==e['sha256'] and git_blob(b)==e['sha'],'OWNER_CHANGED_BLOB '+e['path'])
     for mode in ('normal','opt'):
      prefix=tag+'/'+tag.lower()+'_reg_'+mode;log=z.read(prefix+'.log');require(z.read(prefix+'.exit').strip()==b'0' and log.strip().endswith(b'OK'),'OWNER_REG '+prefix)
    require(json.loads(z.read('H44/H44_MANIFEST.json'))['m2']=='04c72938f4277f693fdabc2569c6bf479e96e93f','H44_TRUE_M2_JOIN')
  verified[k]={**src,'archive_members':len(ns),'declared_verified':count,'manifest_sha256':sha(raw)}
# Authenticate previous H46 selected projection from exact archived R12 evidence and all retest payloads.
lock=json.loads(read_source('EXEC','r12_projection_lock.json'));require(len(lock['paths'])==228 and lock['H46']=='04c72938f4277f693fdabc2569c6bf479e96e93f','H46_RETEST_LOCK')
with zipfile.ZipFile(B/'H01_R12_EVIDENCE'/'H46_M2_return.zip') as z:
 l=json.loads(z.read('evidence/H46_SOURCE_LOCK.json'));require(lock['paths']==l,'H46_RETEST_LOCK_MATCH')
 for n,e in l.items():
  b=z.read('source/'+n);require(sha(b)==e['sha256'] and git_blob(b)==e['gitblob'],'H46_EXACT_SOURCE '+n)
meta=json.loads(read_source('EXEC','retest_manifest.json'));require(meta['cut']==lock['H46'] and meta['paths']==228,'RETEST_META')
for n,e in meta['originals'].items():
 original=read_source('EXEC','original/probe_'+n+'.py');changed=read_source('EXEC','probe_'+n+'.py');require(sha(original)==e['original_sha256'] and sha(changed)==e['retest_sha256'] and changed==original.replace(b'9928a747bbedd0b9af9ac1b5c52a24b396b4aaac',lock['H46'].encode()),'RETEST_NO_PROBE_BODY_CHANGE '+n)
 expected=b'1' if n in ('plural_course_r87','coactor_gate_r87','expressive_cessation_r87') else b'0';require(read_source('EXEC',n+'.normal.exit').strip()==expected,'ORIGINAL_RETEST_OUTCOME '+n)
for name in ('plural','coactor','lifecycle','cessation','blind','focal','identity'):
 require(read_source('EXEC',name+'.normal.json')==read_source('EXEC',name+'.opt.json'),'FRESH_MODE_MAP '+name)
 for mode in ('normal','opt'):require((name+' PASS').encode() in read_source('EXEC','successor_'+mode+'.log'),'FRESH_COURT '+name+' '+mode)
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
require(proposal_checks['AG25']==6 and proposal_checks['AG25_ADD']==6 and proposal_checks['HB35']==5 and proposal_checks['MS45']==42 and proposal_checks['MS45_participant_pins']==741,'PROPOSAL_DENOMINATOR')
revised_ids={'TRANSFORMATION:R87:'+r[0] for r in plan['decisions']};require({i for k in ('AG25','AG25_ADD','HB35') for i,v in proposal_pins[k]}<=revised_ids,'INDEPENDENT_PROPOSAL_ID_CONSERVATION')
proposal_not_revised=sorted({i for i,v in proposal_pins['MS45']}-revised_ids)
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
  payload={'title':cfg['title'],'actual_scope':cfg['actual'],'mulch_group':cfg['mulch_group'],'source_qualification':src,'original_proposal_documents':refs_by_source,'historical_pin_differences':historical,'exact_pins':parts,'scope':'R13 source-qualified constructional candidate: preserve exact original historical proposal bodies and predecessors, no serial stale application. Old adverse and current fresh successor contrasts kept distinct; actual owner intake and separate detached candidate evidence. No protected promotion.'};basis=list(dict.fromkeys([q['expected_version'] for q in parts]));ancestry=list(dict.fromkeys([q['expected_version'] for q in parts if q['id'].startswith('REL:')])) or basis[:1]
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
 receipt={'round':ROUND,'base_manifest':BASE,'base_db':DB,'sources':verified,'contexts':contexts,'recruited_existing_contexts':plan['existing_contexts'],'mulch_groupings':{k:v['mulch_group'] for k,v in plan['contexts'].items()},'records':[r[5] for r in rows],'native_transformations':len(transforms),'distribution':dict(sorted(distribution.items())),'front_identity_membership_not_rebound':fronts,'native_transaction':'Existing RECEIVE provisional previews for contexts; existing CAS successor transaction for actual transformations. Historical proposal pins conserved without silent rebind.','tests':{'context_rollback_idempotence':len(contexts),'context_negative_controls':refusals,'transformation_rollback_idempotence':len(rows),'stale_expected_refused':len(rows),'integrity':'OK_FK0','all_prior_versions_and_participants_conserved':True,'all_source_tables_conserved':len(source_tables),'original_cas_rows_conserved':True,'direct_comparisons_conserved':len(prior_direct),'exact_original_proposal_checks':dict(proposal_checks),'MS45_verified_original_proposals_not_revised_this_round':proposal_not_revised},'counts':{'objects_before':len(old_obj),'objects_after':len(old_obj)+len(new_objects),'versions_before':len(old_ver),'versions_after':len(nv),'participants_before':len(old_parts),'participants_after':len(np)}, 'scope':plan['scope']+' H46 ten original probes: seven normal-mode prior expectations match; old plural/coactor adverse outcomes superseded and depletion floor changed, old failed assertions retained. H45 seven current successor courts each mode, 34 explicit arms plus inherited lifecycle and two R57 methods; seven maps byte-identical, target leakage/focal tail/institution alias still adverse. B39 fresh make/surrender only, not food transfer. Actual H42/H43/H44 owner intake from full archive authentication and compact exact changed-source/log evidence, H45 240 paths and attributed 20 tests/mode. AG25/HB35 remain detached; MS45 actual six-history older detached witness and later specific arrangement reader owner intake distinct. 42 consolidated historical proposal records, exact historical pins checked, unrevised entries conserved without duplicate version. Detailed time, legacy scope, triadic direct packet, provider measurement capacity, genuine cessation, external authority, live/human and protected receiving remain. No protected promotion; HQ_CURRENTNESS_HOLD.'};m['h01_residual_r13']=receipt;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'H01_RESIDUAL_R13_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(old_obj)+len(new_objects),versions=len(nv),participants=len(np),h01_residual_r13=receipt);O.write_text(json.dumps(om,ensure_ascii=False,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','H01_RESIDUAL_R13_receipt.json',I.name,'apply_h01_residual_r13.py']+[str(p.relative_to(B)) for p in sorted(ev.glob('*.zip'))]:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':receipt['counts'],'distribution':receipt['distribution'],'manifest':sha(M.read_bytes()),'db':sha(D.read_bytes()),'payloads':len(m['payloads']),'contexts':contexts,'fronts':{k:len(v['revised_members']) for k,v in fronts.items()}}))
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted(['MANIFEST.json']+list(m['payloads'])):
   zi=zipfile.ZipInfo(n,(2026,12,6,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(B/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 print('ZIP',sha(Path(sys.argv[2]).read_bytes()))
