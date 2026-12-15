"""R53 conserving residual receiving from authenticated R52; no grade promotion."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE="36a9e1de198aa0aa0abf8da8beb37b2b9abcb65edb018e5c6eba0f983a7ff4ed"
DB="43470757aeb41c55fddf9bf380b2499aeb48cecb7173f038af6c2f9bce0951e9"
PLAN={
  "MINE_B26:nutrition_and_actual_food": [
    "f43f8583bd065fe184c139c007290ed76d2fcd0bc3e2b0be523fea172cf453a7",
    [
      "B_R2P",
      "B_R2Q",
      "C_SOURCE"
    ],
    "B R2p attributed actual detached optional own shared-home EAT after an earlier actual requested meal, four matched long-history arms and 21 entrance variants per mode; exact C constitution source contains the new receipt gate. B R2q attributed 18 completed contrasting household histories: depletion and contribution change the later native option, earlier receipt survives.",
    "NARROW the R2o no-adult-entrance adverse at the detached R2p scope only; no generalized appetite, prior election, stock omniscience, or joined execution. Preserve H227 bare secondary-sign gap. R2q historical project EAT BLOCKED vs expected WAIT; timed-out correction gives no post-block standing proof. Keep acquired motive distinct from present option and independent settlement."
  ],
  "B17:preproject": [
    "a31830347dbd177bf0a9a764f0af3ac6013c479c653ba581ca6fa6a0795cbd0c",
    [
      "B_R2P",
      "B_R2Q",
      "C_SOURCE"
    ],
    "C source now binds own prior actual meal, participation, path, signs and bodily relief plus current qualified access/eligibility before optional EAT. B reports actual cold elective choice after earlier externally requested meal and decline; competition removes project-free offer.",
    "NARROW previous absent recurrent adult meal entrance only as source-joined / attributed detached executed. Actual C court and source-bank bytes still held; no first-ever shared-home meal initiation, forced election, generalized access, or requirement that a historically formed project disappear when the world blocks its operation."
  ],
  "B18:material_life": [
    "eb1f2f4af489795d11e11c8c4075b39ac820797b825504a868c62d8575e475c7",
    [
      "B_R2P",
      "B_R2Q",
      "H256",
      "C_SOURCE"
    ],
    "B reports actual food competition and requested donor contribution restoring elective EAT, no new project; raw H256 standing-rent exact recut a193dff plus patch four methods each mode PASS. C contains adult meal source and independent dependent-transport source.",
    "NARROW prior H155 fixture-import adverse for the exact H256 recut, not full current C. Preserve distinct requested/elected, blocked/performed and source/consumer qualifications; joined cargo/CARE/market adverse remain. Donor contribution was requested, not independent choice. R2q long adverse/timeout survives."
  ],
  "WAGE:material_terms_and_household": [
    "a08824e071c5684a669c408b2d26fdc46325f2452509d42b8f4337c18887c357",
    [
      "H256",
      "B_R2Q"
    ],
    "Raw H256 standing-rent recut a193dff plus patch both modes four named tests PASS: actual partial allocation and distinct purse, standing rent/new residence without payroll, fixed expiry and distinct wage/food/rent/access histories. B R2q attributed finite common stock competition.",
    "NARROW exact recut import defect only; preserve independent wage and household claims, bodily limits, outstanding service-payroll scope and new current joined execution. A shared stock is not each actor's private holding or motive; contribution must actually settle."
  ],
  "B22:home_ultimacy": [
    "4e80c37635e53b7053fe520ce30f463f8f44bc5bea6e811ba05883f19ce4b8a4",
    [
      "H256"
    ],
    "Raw H256 frozen C recut H251 and H46 tests PASS both modes; actual standing rent/new residence without service payroll, release/expiry do not relocate child; earlier missing-fixture failure retained as historical.",
    "NARROW prior C recut missing-H155 witness at this exact patched cut. No inferred eviction, assent, permanent entitlement, housing affect, or current composite pass; preserve household claims and reentry history."
  ],
  "MINE_B35:distinct_valuation_and_opposed_affective_courses": [
    "f7c3b0aa78a4eb5b26f12fed96fbc5dbffcd0905a915e87f09c0a7adc9e967e4",
    [
      "B_R2P",
      "B_R2Q",
      "C_SOURCE"
    ],
    "B R2p attributed twelve-revision history followed by elective meal, optional latest exercised revised SING plus own meal forms new undertaking, cold EAT vs decline WAIT; 12 cuts per accept mode defeat descendant. R2q attributed scarcity counterexample: project EAT still recruited but BLOCKED.",
    "NARROW cross-domain generative witness at detached controlled scope; preserve existing joined six-prefix mismatch, artificial recursion limit and unproved arbitrary depth. Do not infer compulsory transformation of singing into nourishment or automatic availability. Post-block standing and long matched scarcity replay held."
  ],
  "MINE_B41:temporal_retention_refunction_and_opposed_courses": [
    "4c313f0c3c5e1876f79dbfb8b28222fbeff02e380937df112c9730818f797967",
    [
      "B_R2P",
      "B_R2Q"
    ],
    "B reports actual long-history refunction into a different nourishment undertaking after actual selected meal, original paired carriers unchanged; short scarcity contrasts preserve prior receipt across independent depletion and replenishment.",
    "NARROW detached cross-course historical afterlife; preserve joined prefix discriminator, exact temporal boundaries, material interruptions and distinction between project survival, current recruitment and settlement. Long scarcity post-block standing unproved (assertion and timeout)."
  ]
}
EVIDENCE={
  "B_R2P": {
    "comment": 7646368127,
    "bank_locator": "https://drive.google.com/file/d/1OUFwUD-HDmA8hRX6K6zsyp1AfmVeTJCk/view",
    "archive_sha256": "e3cc6dd40b57dfba7238464c50116ec2c97262c8b0ae1eaf22e60f4b1b84d41f",
    "archive_bytes": 41942,
    "scope": "Attributed B execution; independently verified Drive metadata size/hash/parent only, not archive bytes or execution. Original R2o and all initial errors preserved."
  },
  "B_R2Q": {
    "comment": 7646589384,
    "bank_locator": "https://drive.google.com/file/d/1paqTNFo_9liyNh8RlVxcaPl1UMIxMTT6/view",
    "archive_sha256": "1f31ee4883fa4a5768ca3957c5cc635d15160e95d5299b65a61f4a7638a142e3",
    "archive_bytes": 23107,
    "scope": "Attributed B 18 completed histories; independently verified Drive metadata only, one long adverse and timeout preserved; no raw bank or joined execution."
  },
  "C_SOURCE": {
    "head": "00d5215dd789724a3a562bbc98c7cc3b070da72c",
    "constitution_blob": "f7363eb9966da7bb6530e7a91b79022247bcd6d8",
    "meal_receiving": "c6b74b8419c07931a49a69dbbe71a7547ec99daa",
    "scope": "Exact source inspection, R2p receipt gate present, joined runtime not executed at this head. No grade promotion."
  },
  "H256": {
    "head": "70a4bcff1925d05b96f7d214b47f6dd54602e9f6",
    "run": 48941563779,
    "jobs": [
      150527530023,
      150527530161,
      150527530172,
      150527530194,
      150527530301
    ],
    "scope": "Raw logs: native 37 methods each mode; a193dff patched standing-rent recut four exact methods per mode; distinct 74af85e patched H199/H200 two per mode. Not current C full suite."
  }
}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1370,'BASE_COUNT')
 for n,v in m['payloads'].items():
  p=root/n;need(p.stat().st_size==v['bytes'] and fs(p)==v['sha256'],'BASE_PAYLOAD:'+n)
 sys.path.insert(0,str(root));from neighbor_mine import conn,dump
 from neighbor_mine_org import current,digest,query,participant_bindings
 from neighbor_mine_physical import table_digest
 out.mkdir();shutil.copyfile(root/'MANIFEST.json',out/'MANIFEST.json');
 for n in m['payloads']:
  (out/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,out/n)
 ev=copy.deepcopy(EVIDENCE)
 for k,d in ev.items():
  if 'archive' not in d:continue
  a=banks/d['archive'];need(fs(a)==d['archive_sha256'] and a.stat().st_size==d['archive_bytes'],'BANK:'+k)
  with zipfile.ZipFile(a) as z:
   names=z.namelist();need(len(names)==len(set(names)) and z.testzip() is None,'BANK_ZIP:'+k)
   mn=d.get('manifest_name','MANIFEST.json');raw=z.read(mn);need(sha(raw)==d['manifest_sha256'],'BANK_MANIFEST:'+k);bm=json.loads(raw)
   need(len(bm)==d['payloads'] and set(names)==set(bm)|{mn},'BANK_MEMBERS:'+k)
   for n,v in bm.items():
    need('/' not in n and '\\' not in n and n not in ('.','..'),'BANK_PATH:'+n);b=z.read(n);need(len(b)==v.get('size',v.get('bytes')) and sha(b)==v['sha256'],'BANK_MEMBER:'+n)
   for a1,a2 in d['equal_outputs']:need(z.read(a1)==z.read(a2),'BANK_EQUAL:'+a1+':'+a2)
  shutil.copyfile(a,out/d['archive'])
 c=conn(out/'neighbor_mine.sqlite',False); prior_meta=dict(c.execute('select * from meta'));need('nahag_r53' not in prior_meta,'META_COLLISION');heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25389,81191),'COUNTS')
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
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R53_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nEarlier wording retained as historical context; all unaffected obligations remain operative; the specific narrowed adverse is not a new active absence: '+str(p['R53_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R53: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R53';p['R53_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R53','base_manifest':BASE,'previous_version':old,'evidence':p['R53_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
 edges=[];preserved=[]
 incoming={i for ep in delta for (i,) in c.execute('select distinct h.object_id from org_participant p join org_head h on h.version=p.version where p.endpoint_id=?',(ep,))}
 for i in sorted(incoming):
  old=heads[i]
  if i in delta:continue
  ps=parts(old);typ=current(c,i)['relation_type'];role={'HAS_QUALIFIED_RESIDUAL':'to','RECRUITS_EXISTING_TRANSFORMATION':'member'}.get(typ)
  elig={}
  for ep,ver,native,ro,bg in ps:
   if ep not in delta:continue
   if ro==role and bg in ('EXACT_PROJECTED_VERSION','PROVISIONAL_EXACT_VERSION_PROPOSAL') and ver==delta[ep][0]:elig[ep]=(ver,delta[ep][1])
   else:preserved.append((i,ep,ver,ro,bg))
  if not elig:continue
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R53_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role and bg in ('EXACT_PROJECTED_VERSION','PROVISIONAL_EXACT_VERSION_PROPOSAL') else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R53','previous_version':old,'navigation_only':p['R53_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R53_current_navigation_reconciliation']})
 need(len(edges)>0,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all((ep,ver,ro,bg) in [(p[0],p[1],p[3],p[4]) for p in parts(nh[i])] for i,ep,ver,ro,bg in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R53','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_bindings_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(sorted(dist.items()))},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'R53 native candidate only. B R2p/q attributed execution with independently checked Drive metadata, not authenticated bank bytes; H256 raw hosted logs and exact C source inspected. No grade or selected pointer change.'};m['nahag_r53']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r53',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in prior_meta.items()),'META_CONSERVATION');c.commit();c.close()
 (out/'NAHAG_R53_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r53.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r53=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R53_receipt.json','apply_r53.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 need(all(m['payloads'][n]==v for n,v in json.loads((root/'MANIFEST.json').read_bytes())['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PREDECESSOR_PAYLOAD_CONSERVATION');(out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id']==i and b['asserted_endpoint']['version']==v['after'] for b in participant_bindings(c,e['after'])) for i,v in e['members'].items()) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
