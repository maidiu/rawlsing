"""Conserving R48 candidate. Source-bank authentication is distinct from runtime rerun."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE='f52cf340b72ebd4a01261c1ad778bfe41b8d3a5cb099abe4107ce6d9696f3cc1'
DB='8ef9c94cb41116f90a8e92dd22f1cb713c223d43972db938cc098b3540313b7a'
BANKS={'R2H_ONE_LIFE': ('MINE_B_R2H_ONE_LIFE_EXECUTED.zip', '8750ebf31621b0f3f7e8e9b0de1575b858610e4861b0ce715b002fb151aec2d3', 'd091da8e4fdaec3826d144eb5e911362009f914649a99042a6e0dd87c5f3bb63', 7642156321), 'R2I': ('MINE_B_R2I_DUAL_CARRIER_EXECUTED.zip', '4132bf115c30d55bc0828c9875d7609784c6391ec3308a9ceb5ce65d21604d56', '56ac16a1a178917f05c49ffe56872a5224c9ac159d51ee3a3eb342cc08e4d446', 7642212621)}
PLAN={'B18:affect': ('c01961867259d0a2f15520257fb7c6d3397ab1f12b10b2a9cbd45db0612a8d94', ['R2H_ONE_LIFE'], 'B actual one-life recursive circuit: personally selected plural CARE, exercised higher-order affect, optional REST formation and actual REST, later own selected duty CARE, then optional derivative unaddressed restorative undertaking and cold REST versus WAIT; matched pre-cold world/body/child, rest .744 to .968 versus .738. Earlier source conserved; requested or unexercised REST/requested CARE do not qualify. Five histories per mode; 16 cuts on accept arm, nine each other arm.', 'Retire the narrow missing joined one-life exercised-form plus own-current-receipt route only. Do not recommission initial addressed-child proposal: refused UNDERTAKING_UNQUALIFIED_COUNTERPART because no new independent child act; retain requirement for independent counterpart, affect-of-affect across other purposes/operations, no spontaneous choice or child benefit inferred.'), 'MINE_B35:distinct_valuation_and_opposed_affective_courses': ('d15500ebfdc1e093b2ac0d3e3e367924ba94a1561d62054764fb5453a5247740', ['R2I'], 'B actual same-occasion optional target-local co-revision after one independent sanction and personally selected INSPECT; paid-only, unpaid-only, both/reverse, decline; original carrier pair unchanged, actual WAIT during dual revision and paid SING after independent restored eligibility (.25 wage). Removing either revision retains the other, common four source cuts suppress both; duplicate/missing issuer atomic refusal. Seven arms per mode.', 'Retire need to demonstrate parallel optional dual revision in named same paid/unpaid SING context; distinct from truly reciprocally dependent reconstitution of counterpart meanings, heterogeneous settings, zero-means value, broader operation and policy; maintain independent eligibility, source cuts, lawful decline and no universal polarity.'), 'MINE_B41:contextual_partition_and_higher_order_relations': ('ccb846a8b02ea1dfe14a12996f226e2c985683cd58d36402e24fe57152771208', ['R2H_ONE_LIFE', 'R2I'], 'Same-life exercised prior affect plus own current lived episode forms optional unaddressed restorative course with actual later cold body consequence; two target-local revision projections share exposure without depending on counterpart revised meaning. Both B owner banks contain identical normal/optimized outputs, 284 Python file locks, not live provider discovery.', 'Retain distinction own current receipt vs independent Other reception, selected vs actually exercised course, separate target-local revisions vs reciprocal causal dependence; broaden material/noncare/developmental source routes. No addressed-child formation without independent counterpart; initial refusal preserved. No higher grade.')}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1352,'BASE_COUNT')
 for n,v in m['payloads'].items():
  p=root/n;need(p.stat().st_size==v['bytes'] and fs(p)==v['sha256'],'BASE_PAYLOAD:'+n)
 sys.path.insert(0,str(root));from neighbor_mine import conn,dump
 from neighbor_mine_org import current,digest,query,participant_bindings
 from neighbor_mine_physical import table_digest
 out.mkdir();shutil.copyfile(root/'MANIFEST.json',out/'MANIFEST.json');
 for n in m['payloads']:
  (out/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,out/n)
 ev={}
 for k,(n,h,mh,comment) in BANKS.items():
  p=banks/n;need(fs(p)==h,'BANK_HASH:'+n)
  with zipfile.ZipFile(p) as z:
   names=z.namelist();mn=[x for x in names if x.endswith('MANIFEST.json')];need(len(mn)==1 and len(names)==len(set(names)) and z.testzip() is None,'BANK_ZIP');raw=z.read(mn[0]);need(sha(raw)==mh,'BANK_MANIFEST');j=json.loads(raw);need(set(names)==set(j)|set(mn),'BANK_SET')
   for a,v in j.items():
    b=z.read(a);need(sha(b)==(v if isinstance(v,str) else v['sha256']) and (isinstance(v,str) or len(b)==v['size']),'BANK_PAYLOAD:'+a)
   normal=z.read('normal.json'); optimized=z.read('optimized.json'); need(normal==optimized,'MODE_OUTPUT_MISMATCH'); expected={'R2H_ONE_LIFE':'8f85334b6c68dc8f28e89f4e38df461e0d15d90819445143726ae8d417113991','R2I':'de301ca558f1dd1570d5c5e0a40e7313e933701113c96aab9400f91674e2d498'};need(sha(normal)==expected[k],'MODE_OUTPUT_PIN'); need(len(json.loads(normal))==({'R2H_ONE_LIFE':5,'R2I':7}[k]),'COURT_ARMS')
  dest='R48_EVIDENCE/'+n;(out/dest).parent.mkdir(exist_ok=True);shutil.copyfile(p,out/dest);ev[k]={'archive':dest,'sha256':h,'manifest':mh,'payloads':len(j),'comment':comment,'scope':'B detached executed; A bank/member/output authentication, not independent runtime rerun'}
 
 c=conn(out/'neighbor_mine.sqlite',False); prior_meta=dict(c.execute('select * from meta'));need('nahag_r48' not in prior_meta,'META_COLLISION');heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25188,79817),'COUNTS')
 def parts(v):return list(c.execute('select endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(v,)))
 def append(v,p,refs,ps):
  i=v['id'];old=v['version'];new=digest([i,v['kind'],old,v['relation_type'],v['grade'],p,refs,ps]);vr=(new,i,old,v['relation_type'],v['grade'],dump(p),dump(refs));pr=[(new,n,*q) for n,q in enumerate(ps)]
  def apply(expected=None):
   now=current(c,i)['version'];need(expected is None or expected==now,'STALE_EXPECTED')
   if now==new:
    need(c.execute('select * from org_version where version=?',(new,)).fetchone()==vr and list(c.execute('select * from org_participant where version=? order by ordinal',(new,)))==pr,'IDEMPOTENCE');return 'ALREADY'
   need(now==old,'HEAD_CHANGED');c.execute('insert into org_version values (?,?,?,?,?,?,?)',vr);c.executemany('insert into org_participant values (?,?,?,?,?,?,?)',pr);need(c.execute('update org_head set version=? where object_id=? and version=?',(new,i,old)).rowcount==1,'CAS');return 'APPLIED'
  c.execute('savepoint preview');need(apply(old)=='APPLIED' and apply()=='ALREADY','PREVIEW')
  try:apply(old)
  except ValueError as e:need(str(e)=='STALE_EXPECTED','WRONG_REFUSAL')
  else:raise ValueError('STALE_ACCEPTED')
  c.execute('rollback to preview');c.execute('release preview');need(current(c,i)['version']==old and apply(old)=='APPLIED','ROLLBACK');return new
 c.execute('begin');delta={};decisions=[]
 for suffix,(old,refs,pos,res) in PLAN.items():
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R48_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nPredecessor requirements remain operative except the specifically narrowed witness above: '+str(p['R48_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R48: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R48';p['R48_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R48','base_manifest':BASE,'previous_version':old,'evidence':p['R48_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
 edges=[];preserved=[]
 for i,old in sorted(heads.items()):
  if i in delta:continue
  ps=parts(old);typ=current(c,i)['relation_type'];role={'HAS_QUALIFIED_RESIDUAL':'to','RECRUITS_EXISTING_TRANSFORMATION':'member'}.get(typ)
  elig={}
  for ep,ver,native,ro,bg in ps:
   if ep not in delta:continue
   if ro==role and bg in ('EXACT_PROJECTED_VERSION','PROVISIONAL_EXACT_VERSION_PROPOSAL') and ver==delta[ep][0]:elig[ep]=(ver,delta[ep][1])
   else:preserved.append((i,ep,ver,ro,bg))
  if not elig:continue
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R48_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R48','previous_version':old,'navigation_only':p['R48_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R48_current_navigation_reconciliation']})
 need(len(edges)>0,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all((ep,ver,ro,bg) in [(p[0],p[1],p[3],p[4]) for p in parts(nh[i])] for i,ep,ver,ro,bg in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R48','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_bindings_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(sorted(dist.items()))},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'Native candidate only; B executed, A authenticated both new archives and recorded output bytes; no independent organism rerun or selected pointer change'};m['nahag_r48']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r48',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in prior_meta.items()),'META_CONSERVATION');c.commit();c.close()
 (out/'NAHAG_R48_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r48.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r48=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R48_receipt.json','apply_r48.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 need(all(m['payloads'][n]==v for n,v in json.loads((root/'MANIFEST.json').read_bytes())['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PREDECESSOR_PAYLOAD_CONSERVATION');(out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id']==i and b['asserted_endpoint']['version']==v['after'] for b in participant_bindings(c,e['after'])) for i,v in e['members'].items()) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
