"""Conserving R47 candidate. Source-bank authentication is distinct from runtime rerun."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE='4cdb4aa9aa915f53454cbfb053067cb0c0671a4ea8b15083bf309ec9053a3b61'
DB='a045576aa84d664f8d1415a51d54d842fa358c7ae30d4afafe5bbd7aa8fae74e'
BANKS={
'R2C':('MINE_B_R2C_PLURAL_CARE_EXECUTED.zip','00cb478d813ace7d68da13403aa1bca6dc70f9e4eed259ea2d81728d0c2dbd59','2ad1236b86e6dea8759e668d1d765f9c36f6c24b305f54568e87df513f2118cd',7641035128),
'R2E':('MINE_B_R2D_E_LATER_STATEMENT_EXECUTED.zip','0c3198cd0bcb8a95a6066c0446e57e01aeca6552e7210f828b9aa83684641cb0','90f1a71a3fd13f182428ffef6713d02bc9968de5d5619ccc255905756c9025e9',7641247039),
'R2F':('MINE_B_R2F_HB185A_HA2_JOIN_EXECUTED.zip','6301570b52f7e582f6bd25de62ef3f5001b75df56902d779eaaf96e6fb713335','1bf922e3ae16fb359df053a5ef1a7b7d2d63bccebcb46e71d95aa93a9e519979',7641361985),
'R2G':('MINE_B_R2G_HB189_WIDER_JOIN_EXECUTED.zip','7c5abf2606df39718742b2e2907090b05cc2dcf961b72c346f65b84fd2a71515','64516d26107451f15eda56b9a8808c7d43e091c5cffdbd038bd78140e50fb8fa',7641430555),
'R2H':('MINE_B_R2H_OWN_LIVED_RECEIPT_EXECUTED.zip','cade5faf5b77dafe57300abaf6972479b48a6c62263de504c3f512ec9b6449a1','1253c5902bac9bfd46ad8457c7a38bf5d7419f71fe56852b11184c9059c6d030',7641542678)}
PLAN={
'B18:affect':('db0e820ee1aa9d13d4e8b6498fd1a146248c6845569856912acc91b7b5951906',['R2C','R2E','R2F','R2G'],'Actual plural duty+recovery CARE and reverse: one material act, qualified exercised-affect source and later cold REST; duty alone/requested CARE or declined undertaking WAIT. R2c independently rerun by A earlier; later B joins preserve exact outputs.','Retire tested plural CARE source defect only. Broaden plural paid/unpaid SING/FEED/WORK, other purposes, zero-means affect and affect-of-affect. Preserve exact selected set, one actual receipt, optionality, standing and lineage.'),
'MINE_B34:acquired_method_vs_compositional_hypothesis':('64ccc3d082ca4ae996f7995fcd1d6ad3133e5bfd23052cf087951d5528ca76d1',['R2E','R2F','R2G'],'R2e later same-site own statement INSPECT applies previously acquired statement-origin method: optional 2h→1h REST/PRACTICE, distinct actual course and cold operation; later cue/receipt cuts suppress dependent offer/formation while original method survives. Compact mock/tape replay and HA/H25 coexist.','Retire exact missing same-site route at detached scope. Cross-site, diverse operations, material/time competence, uncertain statements and source revalidation remain; distinguish numerical replay and acquired method. No global waiver of project guard.'),
'RELATIONAL_POWERS:method':('b14200b5c70bd78b94ccefa29bbe130147048a6820df2c763390c247076cc62f',['R2E','R2F','R2G'],'HA2 statement-origin formation and R2e later own statement application executed together and conserved across B joins. Distinct world-backed received statement, acquired method and realized independent course.','Retire blanket C90 missing project-free method route only for named same-site course. Preserve other kinds of statement/use, uncertainty, nonreceipt, optionality, cross-site and current owner integration.'),
'MINE_B35:distinct_valuation_and_opposed_affective_courses':('ebf7efcfcc55f58eb36da42278afb03bba1d5502c20372c17050af9c2132e20a',['R2C','R2F','R2G'],'HB182 sanction then restored access: prior paid/unpaid pair preserved, accept reconstitution changes later paid to APPROACH alongside unpaid APPROACH, decline preserves paid WITHHOLD/unpaid APPROACH; actual sanction removes paid opportunity without eliminating unpaid SING.','Do not recommission bounded old carrier refunction. Broaden changed independent conditions, simultaneous opposed determinations in other operations, zero-means value, heterogeneous sanctions and contexts; no universal polarity or liberation law.'),
'B19:self':('f79f2536c634aac904d908b8ed84110e4a9cb3350e0233252ac96e110fc7d578',['R2F','R2G'],'HB183/185 actual funded relief after unfinished work qualifies related self and orientation revision; exact source cuts, unrelated self excluded, issuer capture/replay. A successive typed reentry and B H25/HA2 coexist; narrative-only differs from operative reconstitution.','Retain opacity, defense, rival self-interpretation, relation-specific uptake, distinct orientation/self-revision, lawful null. Extend beyond relief/rest; no privileged self-knowledge.'),
'MINE_B41:contextual_partition_and_higher_order_relations':('a0829499243e94b6f00d28fc9977c7f88356ccc8211ba57aecc6035f2b3a9ae4',['R2F','R2G','R2H'],'HB182–189 joined: old carrier refunction, relation-qualified self, own/Other acoustic quality, earlier turn and later received sound, typed WAIT/interruption response, restored context reentry. Child received episode versus own adult LIVED_EPISODE variants support optional CARE/REST with exact source cuts.','Use particular prior/current course, episode and participation contracts. Broaden developmental/noncare contexts, durable self-reconstitution, affect-of-affect and ordinary null. Keep child received and adult own sources distinct; no general raw-history admission.'),
'MINE_B26:wage_liability_not_paid_claim':('2d29a7454356c78b55411e42a99b4f56b94c3f07ae926843edc02c94ccbfcbb8',['H215'],'H215 normal/-O H209/H213: opted-in actual produced-title enterprise sale and independent simultaneous supply revenues discharge outstanding cultural wage; own receipt and actual cash distinct.','Broaden enterprise/controller variation, independent receipt vs revaluation, uneven liability, competing uses, full joined current owner. Preserve stock/cash conservation and no same-boundary financing.'),
'WAGE:material_terms_and_household':('b1b5f552b934514b50d9ea8c30e1c5737e786e8d2e1a0db02df213869c377e53',['H215'],'H209/H213 named normal/-O: actual enterprise revenue can discharge preexisting cultural wage under explicit opt-in; private resale and unqualified settlement not equivalent.','Preserve debt/paid cash/personal notice/psychic uptake and household use distinction. Broaden enterprise/source qualification, household provisioning and current owner integration. No empirical calibration.')}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1345,'BASE_COUNT')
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
    b=z.read(a);need(sha(b)==(v if isinstance(v,str) else v['sha256']) and (isinstance(v,str) or len(b)==v['bytes']),'BANK_PAYLOAD:'+a)
  dest='R47_EVIDENCE/'+n;(out/dest).parent.mkdir(exist_ok=True);shutil.copyfile(p,out/dest);ev[k]={'archive':dest,'sha256':h,'manifest':mh,'payloads':len(j),'comment':comment,'scope':'B detached actual; A exact-bank authentication, earlier independent A rerun R2c only'}
 ev['H215']={'head':'5f267567696c9ae9068929f715f7dab2e91eebb1','run':48913947058,'jobs':[150436082115,150436082292,150436082336],'scope':'22 named native methods each mode and detached H204/H205/H198 PASS observed; no full regression'}
 c=conn(out/'neighbor_mine.sqlite',False);heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25147,79570),'COUNTS')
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
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R47_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nPredecessor requirements remain operative except the specifically narrowed witness above: '+str(p['R47_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R47: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R47';p['R47_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R47','base_manifest':BASE,'previous_version':old,'evidence':p['R47_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
 r=json.loads((root/'NAHAG_R46_receipt.json').read_bytes());r46={d['id']:(d['before'],d['after']) for d in r['decisions']};held={h['id']:h for h in r['other_historical_bindings_held']};edges=[];preserved=[]
 for i,old in sorted(heads.items()):
  if i in delta:continue
  ps=parts(old);typ=current(c,i)['relation_type'];role={'HAS_QUALIFIED_RESIDUAL':'to','RECRUITS_EXISTING_TRANSFORMATION':'member'}.get(typ)
  if not role:
   if i in held:preserved.append(i)
   continue
  elig={}
  for ep,ver,native,ro,bg in ps:
   if ro!=role or bg not in ('EXACT_PROJECTED_VERSION','PROVISIONAL_EXACT_VERSION_PROPOSAL'):continue
   if ep in delta and ver==delta[ep][0]:elig[ep]=(ver,delta[ep][1])
   elif i in held and ep in r46 and ver==r46[ep][0]:elig[ep]=(ver,current(c,ep)['version'])
  if not elig:continue
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R47_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R47','previous_version':old,'navigation_only':p['R47_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R47_current_navigation_reconciliation']})
 need(len(set(held)&{e['id'] for e in edges})==30 and len(preserved)==6,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all(nh[i]==heads[i] for i in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R47','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_claims_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(dist)},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'Native candidate only; B executed, A authenticated, prior R2c rerun; no selected pointer change'};m['nahag_r47']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r47',dump(receipt)));c.commit();c.close()
 (out/'NAHAG_R47_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r47.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r47=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R47_receipt.json','apply_r47.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 (out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions[:2]:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id'] in e['members'] for b in participant_bindings(c,e['after'])) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
