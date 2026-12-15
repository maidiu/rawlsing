from pathlib import Path
import json, zipfile, copy, sys
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import Graph,TABLES,current,participant_bindings,prepare_delta,apply_disposable_delta
from neighbor_mine_physical import table_digest
from neighbor_mine_shared_context import shared_context
from neighbor_mine_reverse_impact import constructional_reverse_impact
B=Path(__file__).resolve().parent; M=B/'MANIFEST.json'; D=B/'neighbor_mine.sqlite'; O=B/'ORG_MANIFEST.json'; I=B/'remont_constructional_infusion.json'
info=json.loads(I.read_text()); base=sha(M.read_bytes());require(base==info['base_manifest'] and sha(D.read_bytes())==info['base_db'],'BASE');m=json.loads(M.read_text());c=conn(D,False)
old={t:set(c.execute('select * from '+t)) for t in TABLES};g=Graph();g.objects=dict(old['org_object']);g.head=dict(old['org_head']);before=g.head.copy();R='REL:R87:';T='TRANSFORMATION:R87:';A='ACTUAL-REL:R87:'
def pin(i,v=None):require(i in before and (v is None or before[i]==v),'PIN '+i);return {'id':i,'version':before[i]}
def pred():return {r[0] for r in c.execute("select distinct p.endpoint_id from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'")}
prior=pred();require(len(prior)==3255,'DIRECT');sb={t:table_digest(c,t) for t, in c.execute("select name from sqlite_master where type='table' and name not like 'org_%' and name not like 'nm_%' and name not like 'sqlite_%' and name!='meta' and name not like '%fts%' order by name")}
external=[];exprops={}
for key,zpath,zhash,pname,phash,pvname in [('P004',Path(sys.argv[1]),'7eb492eb9873a474e069515b3c28fca1d5d08f8468bc8baab24ce9057746dd8d','P004_PROPOSAL.json','253d47535cdfcdb8c7920c703889d4db7aa618b8a6b2acf1b48d48b2f5ef68ed','P004_PREVIEW.json'),('H11',Path(sys.argv[2]),'a8392ee9af4c8c6b06fd73e0523476d7dbacef8047425f2113f322967b571e75','RECEIVE_PROPOSAL.json','32bb7ec882376882633d14df337f86ed88f4f62fdc739465b72cd4e502a44bae','RECEIVE_PREVIEW.json')]:
 require(sha(zpath.read_bytes())==zhash,'ZIP '+key)
 with zipfile.ZipFile(zpath) as z:
  require(z.testzip() is None,'CRC '+key);pb=z.read(pname);require(sha(pb)==phash,'PROPOSAL '+key);p=json.loads(pb);prev=json.loads(z.read(pvname))
 d=prepare_delta(c,p);require(d==prev,'PREVIEW '+key);c.execute('BEGIN');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='APPENDED','APPEND');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='ALREADY_APPLIED','IDEMPOTENT');c.rollback();exprops[key]=p
 external.append({'id':key,'archive_sha256':zhash,'proposal_sha256':phash,'identity':p['identity'],'preview_version':d['version_row'][0],'participants':len(p['participants']),'exact_preview_match':True,'disposable_append_idempotence_rollback':'PASS','qualification':'Original preview exercised; not separately installed or grade-promoted.'})
p23=[('CO-B:B-CO-R051.02','9275312aa351facd6389956d43e2827d71673a7ac25191406ec67a2428167958'),('CO-B:B-CO-R051.01','2952ca312be858d0025a0a4b7583822b32e581b5fb7591fa9a157ad1efa3c5d9'),('CO-B:B-CO-R051.05','fb4d8d4939ec2cf58a93995a274332241e0e41c3d8fbd4209a457fa403771796'),('CO-B:B-CO-R035.01','7d41215b6cc60fccc2483d0a06e1ceea3172de59a80d7689b86005744b7b5d9d'),('NEIGHBOR-B:NB-R139.C1','6ebd2be8ae38901b934e0859f66ac40811f540be3385572b7ef0971af093980c'),('NEIGHBOR-B:NB-R139.C2','84341182d3a0f9e88b768bb1440d679e4a7968c8ec7b10074571a9828d4b9964'),(T+'B16:generative','48ffa71aea35b39a88e27143085ebd9039c8bfb4e6b68591455e49937b6d52e2'),(T+'B06:operative_qualitative_possible_end','4b11ffb467e10f32aeb3529fe5a216e138e62a37a4c42343801c3639e6f6bf3a'),(T+'ACTUAL_COURSES:afterlife','73aef800a9f1ba72716c04e6d98462be25c89a46ebe8c0efbb63dcad74629627'),(T+'HISTORICAL_CONSTITUTION:genesis','b8f3ababf3871f9f3cac5194f56413186ff05f7d17ea873b6a5f1d6fc0fc790f'),(A+'B16:unforeseen_trial_to_project','da9a35ef14320d764c394464524b63db6a2412142a687bc4e012017d27acfdf7'),(A+'ACTUAL_COURSES:afterlife','025f9bd3733aede6103ed775ae366a4680c8ba3befbd8502c1e62cd68347bdb5'),(R+'B74:front_consolidation:8','484e76a5aeb2c590f30e240c53f3d6705e8ed8e73ff1494703034f6b0e448b6f'),(R+'B74:front_consolidation:16','8d6f37fc1e2884619144deb6aa44afc29adb055835d97549a779094ceff66aff'),(R+'B76:constructional_reentry','73b158ac3397d311f115e83eda9f6f5f9370fa13749c7783c0f6215307010836')]
for i,v in p23:pin(i,v)
external.append({'id':'P023','published_comment':'https://github.com/maidiu/rawlsing/pull/1452#issuecomment-7439851052','original_preview_version':'bf86fcecb73aa825cc74ca48c50a83c5f61585267e5c142ced83f51a5292e369','participants':15,'exact_current_pins':True,'original_body_unavailable':True})
rec=[];refused=0
for x in info['complexes']:
 ident=R+'REMONT:'+x['key'];require(ident not in before,'DUPLICATE');parts={}
 def add(i,role):pin(i);parts.setdefault(i,role)
 add(x['dest'],'specified_native_constituent_scope')
 for s in x['transforms']:
  i=T+s;add(i,'existing_transformation_exact_member');cand=[b for b in participant_bindings(c,before[i]) if b['role']=='correspondence_basis' and b['disposition']=='EXACT_PIN_CURRENT' and b['current_endpoint']]
  if cand:add(cand[0]['current_endpoint']['id'],'correspondence_basis')
 for s in x['actual']:add(A+s,'common_writer_adjacent_actual_context')
 for f in x['fronts']:add(R+'B74:front_consolidation:'+str(f),'related_existing_front_not_compulsory_prerequisite')
 for u in x['undertakings']:add(R+'B74:undertaking_consolidation:'+str(u),'source_qualified_context')
 add(R+'B76:constructional_reentry','prior_shared_construction_relationship');extras=[]
 if x['key']=='motive_recruitment_end_genesis':
  for i,v in [(p['id'],p['expected_version']) for p in exprops['P004']['participants']]+p23:
   pin(i,v);role='existing_transformation_exact_member' if i.startswith(T) else 'correspondence_basis' if i.startswith('CORRESPONDENCE:') else 'common_writer_adjacent_actual_context' if i.startswith(('ACTUAL:','ACTUAL-REL:')) else 'specified_native_constituent_scope' if g.objects[i].startswith('source_') else 'related_existing_front_not_compulsory_prerequisite';add(i,role)
  extras=[external[0],external[2]]
 if x['key'] in ('material_institutional_reproduction','independent_relational_development'):extras=[external[1]]
 source=[{'url':info['handoff'],'comment_id':7440278929}]+[{**s,'selectors':x['ids']} for s in info['ledger_sources']]
 payload={**x,'qualification':info['qualification'],'exact_pins':[dict(pin(i),role=r) for i,r in parts.items()],'original_proposal_receipts':extras,'source_cut':info['common_cut'],'source_provenance':source}
 p={'identity':'PROPOSAL:REMONT:COMMON:'+x['key'],'kind':'relation','relation_type':'proposed_shared_construction_relationship','grade':'PROVISIONAL_ORGANIZATION_PROPOSAL','expected_version':None,'base_manifest_sha256':base,'basis_versions':[before[i] for i in parts if i!=R+'B76:constructional_reentry'],'ancestor_versions':[before[R+'B76:constructional_reentry']],'existing_receiving_record':x['dest'],'expected_receiving_version':before[x['dest']],'participants':[{'id':i,'expected_version':before[i],'role':r} for i,r in parts.items()],'payload':payload}
 d=prepare_delta(c,p);c.execute('BEGIN');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='APPENDED','NATIVE_APPLY');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='ALREADY_APPLIED','IDEMPOTENT');c.rollback()
 for key in ('grade','participant','destination'):
  bad=copy.deepcopy(p)
  if key=='grade':bad['grade']='PROTECTED_RECEIVED'
  elif key=='participant':bad['participants'][0]['expected_version']='0'*64
  else:bad['expected_receiving_version']='0'*64
  try:prepare_delta(c,bad)
  except Exception as e:require('RECEIVE_' in str(e),'WRONG_REFUSAL');refused+=1
  else:raise RuntimeError('BAD_PROPOSAL_ACCEPTED')
 g.add(ident,'relation',payload,'SOURCE_QUALIFIED_CONSTRUCTION_CONTEXT_RECEIVED_NOT_PROTECTED',source,'proposed_shared_construction_relationship',[(i,r,True) for i,r in parts.items()]);rec.append({'id':ident,'version':g.head[ident],'identities':x['ids'],'participants':len(parts),'existing_transforms':sum(i.startswith(T) for i in parts),'preview_version':d['version_row'][0]})
new={'org_object':[(i,k) for i,k in g.objects.items() if i not in before],'org_version':g.versions,'org_head':[(i,v) for i,v in g.head.items() if i not in before],'org_participant':g.members};require(all(set(c.execute('select * from '+t))==old[t] for t in TABLES),'PREVIEW_ROLLBACK_CONSERVATION')
with c:
 for t in TABLES:c.executemany('INSERT INTO '+t+' VALUES('+','.join('?' for _ in new[t][0])+')',new[t]);require(set(c.execute('select * from '+t))==old[t]|set(new[t]),'CONSERVATION '+t)
 require(pred()==prior and sum(k=='transformation' for k in g.objects.values())==272,'NO_PROMOTION');require(sb=={t:table_digest(c,t) for t in sb},'SOURCE_CHANGE');require(c.execute('pragma integrity_check').fetchone()==('ok',) and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 for r in rec:
  x=current(c,r['id'],True)['payload'];s=shared_context(c,r['id'],30);require(s['transformation_total']==r['existing_transforms'],'NAV '+r['id']);route=next(i['id'] for i in x['exact_pins'] if i['role']=='correspondence_basis');found=False
  for off in range(0,shared_context(c,route,30)['route_total'],30):
   if any(v['shared_relation']==r['id'] for v in shared_context(c,route,30,off)['routes']):found=True;break
  require(found,'CORRESPONDENCE_NAV '+r['id']);a=next(i['id'] for i in x['exact_pins'] if i['role']=='common_writer_adjacent_actual_context');imp=constructional_reverse_impact(c,a,1000,0);require(any(v['record']['id']==r['id'] for v in imp['shared_relationships']['entries']),'IMPACT_NAV '+r['id']);r.update({'native_shared_transforms':s['transformation_total'],'builder_correspondence':route,'reverse_actual':a,'reverse_actual_route_verified':True})
 result={'base_manifest':base,'base_db':info['base_db'],'common_source_cut':info['common_cut'],'source_handoff':info['handoff'],'ledger_sources':info['ledger_sources'],'records':rec,'source_proposal_receipts':external,'official_preview_arms':6,'disposable_apply_idempotence_rollback':6,'negative_controls_refused':refused,'direct_before_after':[len(prior),len(pred())],'transforms_before_after':[272,272],'context_memberships':'555 unchanged: no old rows lost or modified, no new membership-kind record','source_tables_conserved':True,'conservation':{t:{'before':len(old[t]),'after':len(old[t])+len(new[t]),'loss':0} for t in TABLES},'integrity':'OK_FK0','scope':info['qualification']};m['remont_constructional_infusion']=result;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'REMONT_constructional_infusion_receipt.json').write_text(json.dumps(result,indent=2)+'\n');(B/'REMONT_constructional_infusion_delta.json').write_text(json.dumps({'receipt':result,'exact_append_rows':new},ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(g.objects),versions=len(old['org_version'])+len(new['org_version']),participants=len(old['org_participant'])+len(new['org_participant']),remont_constructional_infusion=result);O.write_text(json.dumps(om,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','REMONT_constructional_infusion_receipt.json','REMONT_constructional_infusion_delta.json',I.name,Path(__file__).name]:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(result,indent=2));print('MANIFEST',sha(M.read_bytes()),'DB',sha(D.read_bytes()))
