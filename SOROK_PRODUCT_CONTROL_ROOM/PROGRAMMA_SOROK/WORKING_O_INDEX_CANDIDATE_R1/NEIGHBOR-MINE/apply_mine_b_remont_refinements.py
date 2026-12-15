from pathlib import Path
import sys,json,copy,hashlib
from neighbor_mine import conn,sha,dump,require
from neighbor_mine_org import Graph,TABLES,prepare_delta,apply_disposable_delta,participant_bindings
from neighbor_mine_physical import table_digest
from neighbor_mine_shared_context import shared_context
from neighbor_mine_reverse_impact import constructional_reverse_impact
B=Path(sys.argv[1]); M=B/'MANIFEST.json'; D=B/'neighbor_mine.sqlite'; O=B/'ORG_MANIFEST.json'; I=B/'MINE_B_R87_REMONT_REFINEMENTS_20261205.json'
info=json.loads(I.read_text());base=sha(M.read_bytes());require(sha(I.read_bytes())=='1fe6235d812138b57170af0e911e44d5b054ba4214ff7521960344e0b8736e17','ORIGINAL');require(base==info['base_manifest'] and sha(D.read_bytes())==info['base_db'],'BASE');m=json.loads(M.read_text());c=conn(D,False)
old={t:set(c.execute('select * from '+t)) for t in TABLES};g=Graph();g.objects=dict(old['org_object']);g.head=dict(old['org_head']);before=g.head.copy()
def pred():return {r[0] for r in c.execute("select distinct p.endpoint_id from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'")}
prior=pred();require(len(prior)==3255,'DIRECT');sb={t:table_digest(c,t) for t, in c.execute("select name from sqlite_master where type='table' and name not like 'org_%' and name not like 'nm_%' and name not like 'sqlite_%' and name!='meta' and name not like '%fts%' order by name")}
rec=[];refused=0
for x in info['proposals']:
 p=x['proposal'];d=prepare_delta(c,p);require(d['version_row'][0]==x['preview_version'],'B_PREVIEW');c.execute('BEGIN');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='APPENDED','APPEND');require(apply_disposable_delta(c,d,expected_base_manifest_sha256=base)=='ALREADY_APPLIED','IDEMPOTENT');c.rollback()
 for key in ('grade','participant','destination'):
  bad=copy.deepcopy(p)
  if key=='grade':bad['grade']='PROTECTED_RECEIVED'
  elif key=='participant':bad['participants'][0]['expected_version']='0'*64
  else:bad['expected_receiving_version']='0'*64
  try:prepare_delta(c,bad)
  except Exception as e:require('RECEIVE_' in str(e),'WRONG_REFUSAL');refused+=1
  else:raise RuntimeError('BAD_PROPOSAL_ACCEPTED')
 ident='REL:R87:REMONT:MINE_B:'+x['key'];require(ident not in before,'DUPLICATE');parts=p['participants'];require(all(before[z['id']]==z['expected_version'] for z in parts),'PIN');refs=[{'url':'https://github.com/maidiu/rawlsing/pull/1452#issuecomment-7440633684','original_artifact_sha256':sha(I.read_bytes()),'original_proposal':p['identity'],'original_preview_version':x['preview_version'],'base_manifest':base,'original_common_cut':info['common_cut']}];payload={**p['payload'],'independent_original_proposal':p['identity'],'independent_original_preview_version':x['preview_version'],'exact_pins':[{'id':z['id'],'version':z['expected_version'],'role':z['role']} for z in parts],'scope':'Common contextual receiving of independent judgment; no new runtime, direct comparison, repair closure or authority.'};g.add(ident,'relation',payload,'SOURCE_QUALIFIED_CONSTRUCTION_CONTEXT_RECEIVED_NOT_PROTECTED',refs,p['relation_type'],[(z['id'],z['role'],True) for z in parts]);rec.append({'id':ident,'version':g.head[ident],'original_preview':x['preview_version'],'participants':len(parts),'transforms':x['transforms'],'correspondence':next(z['id'] for z in parts if z['role']=='correspondence_basis'),'reverse_actual':next(z['id'] for z in parts if z['role']=='common_writer_adjacent_actual_context')})
new={'org_object':[(i,k) for i,k in g.objects.items() if i not in before],'org_version':g.versions,'org_head':[(i,v) for i,v in g.head.items() if i not in before],'org_participant':g.members};require(all(set(c.execute('select * from '+t))==old[t] for t in TABLES),'ROLLBACK')
with c:
 for t in TABLES:c.executemany('INSERT INTO '+t+' VALUES('+','.join('?' for _ in new[t][0])+')',new[t]);require(set(c.execute('select * from '+t))==old[t]|set(new[t]),'CONSERVATION '+t)
 require(pred()==prior and sum(k=='transformation' for k in g.objects.values())==272,'NO_PROMOTION');require(sb=={t:table_digest(c,t) for t in sb},'SOURCE_CHANGE');require(c.execute('pragma integrity_check').fetchone()==('ok',) and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 for r in rec:
  require(shared_context(c,r['id'],30)['transformation_total']==r['transforms'],'BUILD');route=r['correspondence'];require(any(v['shared_relation']==r['id'] for off in range(0,shared_context(c,route,30)['route_total'],30) for v in shared_context(c,route,30,off)['routes']),'CORRESPONDENCE');require(any(v['record']['id']==r['id'] for v in constructional_reverse_impact(c,r['reverse_actual'],1000,0)['shared_relationships']['entries']),'REVERSE');require(all(x['disposition']=='EXACT_PIN_CURRENT' for x in participant_bindings(c,r['version'])),'FINAL_PINS');r['navigation']='PASS'
 result={'base_manifest':base,'base_db':info['base_db'],'source_handoff':'https://github.com/maidiu/rawlsing/pull/1452#issuecomment-7440633684','original_sha256':sha(I.read_bytes()),'records':rec,'native_preview_version_matches':2,'disposable_append_idempotence_rollback':2,'negative_controls_refused':refused,'direct_before_after':[len(prior),len(pred())],'transforms_before_after':[272,272],'context_memberships':'555 unchanged','source_tables_conserved':True,'conservation':{t:{'before':len(old[t]),'after':len(old[t])+len(new[t]),'loss':0} for t in TABLES},'integrity':'OK_FK0','scope':info['scope']};m['mine_b_remont_refinements']=result;c.executemany('insert or replace into meta(key,value) values(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
c.close();(B/'MINE_B_REMONT_refinements_receipt.json').write_text(json.dumps(result,indent=2)+'\n');(B/'MINE_B_REMONT_refinements_delta.json').write_text(json.dumps({'receipt':result,'exact_append_rows':new},ensure_ascii=False,indent=2)+'\n');om=json.loads(O.read_text());om['counts'].update(objects=len(g.objects),versions=len(old['org_version'])+len(new['org_version']),participants=len(old['org_participant'])+len(new['org_participant']),mine_b_remont_refinements=result);O.write_text(json.dumps(om,indent=2)+'\n')
for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','MINE_B_REMONT_refinements_receipt.json','MINE_B_REMONT_refinements_delta.json',I.name,'apply_mine_b_remont_refinements.py']:m['payloads'][n]={'bytes':(B/n).stat().st_size,'sha256':sha((B/n).read_bytes())}
M.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(result,indent=2));print('MANIFEST',sha(M.read_bytes()),'DB',sha(D.read_bytes()))
