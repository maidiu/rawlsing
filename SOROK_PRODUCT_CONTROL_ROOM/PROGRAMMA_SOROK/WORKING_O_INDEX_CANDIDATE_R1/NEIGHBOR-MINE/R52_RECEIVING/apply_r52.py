"""R52 conserving native receiving; actual joined positives and adverse, detached evidence distinct."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE='9fe34a0db6ef3ef09245c0a42a107dcf7fbce5a317b94fccd8d79354b536849a'
DB='a8a4e10341af69ac276e8ec6049de958c3f05b621cd31c2d9a7dfdd688990cb2'
PLAN={'MINE_B35:distinct_valuation_and_opposed_affective_courses': ('7e9ee502cdd92c247aa3ca0deb29f08f52103c3f81ade152eb89c98f0ee3e84b',
                                                               ['B_R2N', 'C_R20'],
                                                               'R2n twelve actual alternating revisions and exercises '
                                                               'with maintained material reproduction, four exact '
                                                               'detached histories; C joined normal two/three '
                                                               'encounters and further formation PASS, six-encounter '
                                                               'prefix comparison FAIL.',
                                                               'Retire only named detached depth and previously '
                                                               'timed-out R2k/l optimized regressions; repair joined '
                                                               'prefix discriminator without deleting qualified '
                                                               'history; do not infer indefinite depth or spontaneous '
                                                               'maintenance.'),
 'MINE_B41:temporal_retention_refunction_and_opposed_courses': ('f000f0acec447893a032109b2324d9e832980c2867d252d7faa9eacbca157920',
                                                                ['B_R2N', 'C_R20'],
                                                                'R2n twelve exact cutoff boundaries and eleven '
                                                                'transitive cut/restore checks; selected cache '
                                                                'preserves actual twelve-revision history. Current C '
                                                                'six-encounter history produced but prefix comparison '
                                                                'fails 4 != 6.',
                                                                'Distinguish detached depth evidence from joined read; '
                                                                'retain exact prior ancestry, resolve actual joined '
                                                                'prefix mismatch through owner. Preserve lawful '
                                                                'material interruption and historical standing '
                                                                'independent of current enactment.'),
 'MINE_B30:reusable_organization_not_token_economy': ('9dc707b21a3742d933bae73a57d43fe5a320d54b5f9ca84fabf1c99b4fa6f4fa',
                                                      ['B_R2N', 'C_R20'],
                                                      'R2n selected read-scoped memo 108 to 33 singing checks and '
                                                      '11016 to 9260 Python calls on same state; exact prior R2k/l '
                                                      'both modes now complete. Explicit stack alternative slower, '
                                                      'rejected; selected artificial stack limit30 now fails where '
                                                      'previous succeeds.',
                                                      'No arbitrary-depth or production performance claim. Cache exact '
                                                      'prior cutoff independently, preserve semantic results and scope '
                                                      'expiry. Current composite prefix error precludes joined '
                                                      'equivalence claim.'),
 'MINE_B26:nutrition_and_actual_food': ('ba1f5f945f4d62cdfef03697dc3a8a3fd1699c44e2bcc9158ff9f2191e351634',
                                        ['B_R2N', 'B_R2O', 'M2_H251'],
                                        'R2n maintained actual requested meals consume 2 of 60 food, restore '
                                        'nutrition; R2o two normal attempts lack project-free elective adult EAT after '
                                        'own received meal. M2 actual standing allocation and supply wage feeding '
                                        'positive at detached native scope.',
                                        'Existing food receipt and objective available stock do not establish '
                                        'personally accessible means or actor initiation. Construct bounded recurrent '
                                        'self-meal entrance through existing owner, distinguish actual '
                                        'receipt/availability/access, no compulsory selection or implicit ownership; '
                                        'R2o no new code. Preserve bare H227 secondary sign gap.'),
 'B17:preproject': ('99cb8806236e21eb0ea6a87f8ef65c6443ffe6a23afa7202ca4eb8076ef066c5',
                    ['B_R2O'],
                    'Two actual normal R2o histories reach same twelve-revision snapshot and selected SING, but no '
                    'elective adult EAT; exact current C constitution still child+own held exploratory gate, self-meal '
                    'source alternatives refine existing EAT.',
                    'New optional adult meal entrance using exact own historical receipt and present qualified '
                    'access/eligibility; do not widen shared stock knowledge, infer prior motive or mandate formation. '
                    'No optimized or actual repair evidence.'),
 'B17:notice': ('4845c2770504c6ec5fbe1786a810b19b05f7b24b03544723fb0e39aa78a9450a',
                ['M2_H236'],
                'H216 notice replay repaired by distinct notice identity, 29-method native focused normal/-O PASS at '
                'H236; later H251 36-method both modes PASS.',
                'Retain collision refusal and original adverse as historical; actual current integrated notice and '
                'actor-local reception distinct from objective notice identity.'),
 'REPRO:material_child_receipt': ('862191b96344afd00c504fcb424683df300204555945d5716a30359efa0f4fa9',
                                  ['M2_H236', 'M2_H251', 'C_R20'],
                                  'H227 bare native secondary tactile omission now explicitly tested; actual tactile '
                                  'receipt via detached existing C secondary consumer passes both modes at H236. H251 '
                                  'native responsive feeding and same-food bare receipt gap pass. Current C anonymous '
                                  'CARE court fails; not identical to FEED.',
                                  'Retire previous named FEED contact failure only for actual detached consumer cut; '
                                  'preserve bare omission and exact current joined CARE adverse; no automatic affect '
                                  'or generalized caregiver recognition.'),
 'WAGE:material_terms_and_household': ('ae042e10a1216482b1d9e17f954c4029c600668b9e2361127945582ac08cf7ca',
                                       ['M2_H251', 'B_R2N'],
                                       'H251 36 native methods both modes PASS including standing household '
                                       'allocation, supply-funded wages, standing contributions and feeding, actual '
                                       'rent and reentry. R2n employer fatigue blocks ninth sanction without '
                                       'maintenance; meals/rest externally requested in maintained twelve.',
                                       'Retain independent wage/household claims and actual bodily feasibility; C '
                                       'standing-rent recut fails imports before substantive test (missing H155 '
                                       'fixture), wider service-payroll and current household owner compatibility '
                                       'unresolved.'),
 'B18:material_life': ('0f018c58d258f8a3f2cfa5d6ab7d057fb9c5a0080f96f83eda5ac2fa3acde180',
                       ['M2_H251', 'C_R20', 'B_R2O'],
                       'M2 detached standing rent, lapse and new funded entry pass; C H251 narrow recut missing H155 '
                       'fixture both modes. Current C own cargo, recurrence and inspected alternative market courts '
                       'fail BLOCKED vs PERFORMED; R2o no adult elective self-meal.',
                       'Do not replace owners; repair exact joined material means and qualification, preserve distinct '
                       'selected/requested course, current entitlement and receipt. No joined positive from source '
                       'receiving alone.'),
 'B22:home_ultimacy': ('46803bc6f946bc7a7b3d3f0e78eee6ad2eaa851908ec6414c7e07249b50f54cd',
                       ['M2_H251'],
                       'Actual detached H243/H251 finite rent continuity/lapse and newly funded independent '
                       'authorization/reentry. Both native modes at H251 PASS.',
                       'Current C recut import failure precedes actual witness; no eviction, assent, permanent '
                       'entitlement or housing-affect inference. Preserve independent household claims and exact '
                       'reentry history.'),
 'B18:material_object': ('6115babd78408a52a455dfdfd19bb0e2579f31349d4dd8817e88816e424e9bf4',
                         ['C_R20', 'M1_CROSS', 'HB_XXIV'],
                         'Current C normal joined trial and recursive material-play courts PASS. M1 cross-object '
                         'candidate fails fixture domain before substantive assertions; diagnostic overlay '
                         'angular/spotted passes reported both modes. HB XXIV reflective play-object entrance '
                         'extracted only.',
                         'Retire named current normal joined play tests, preserve original cross-object failure and '
                         'diagnostic-only repair; actual corrected reissue and optimized joined scope distinct. No '
                         'inferred received-Other memory from own play.'),
 'MINE_B35:ordinary_noninstrumental_activity_and_open_ends': ('2c189f6c93c423a811962ed2d7e5ff2b132a9c1074d374db783a13c9afa70a3c',
                                                              ['C_R20', 'M1_CROSS'],
                                                              'Current C normal joined project-free trial and '
                                                              'recursive play courts PASS; cross-object detached '
                                                              'as-written fixture error, diagnostic-only corrected '
                                                              'court reported PASS.',
                                                              'Retain broader cross-object and heterogeneous meaning, '
                                                              'native corrected reissue and full joined regression; no '
                                                              'automatic project or compulsory cultural play.'),
 'B18:affect': ('7f656a72d99c3ec1e148ce647ea249bda8cc75bf6721c6db77f0407bf6db75e3',
                ['C_R20', 'B_R2N', 'HB_XXIV'],
                'Current C normal two/three encounter and descendant formation PASS; six prefix FAIL, HA anonymous '
                'care and household motif fail. R2n exact detached twelve history; HB own-play reflective entrance '
                'extracted only.',
                'Distinguish current joined adverse and detached long-history positive. Actual own/Other signs and '
                'later optional valuation preserve different origin; repair current joined CARE/household without '
                'relaxing body or authority.')}
EVIDENCE={'B_R2N': {'archive': 'MINE_B_R2N_MATERIAL_HISTORICAL_ECONOMY_EXECUTED.zip',
           'archive_sha256': 'baccf4993ac93f309c437beae6f41b74a1c1a86273b2429edae11a89536b8ed1',
           'archive_bytes': 66322,
           'manifest_sha256': 'f6e6b010b794cdbae7bb41e7c3fe4088467ea4a8a03e7d8d6313e4e8ab4adb1a',
           'payloads': 86,
           'equal_outputs': [('deep12_maintained.json', 'deep12_base_optimized.json'),
                             ('deep12_maintained.json', 'deep12_selected_normal.json'),
                             ('deep12_maintained.json', 'deep12_selected_optimized.json'),
                             ('reg_r2k_normal.json', 'reg_r2k_optimized.json'),
                             ('reg_r2l_normal.json', 'reg_r2l_optimized.json')],
           'comment': 7644691188,
           'scope': 'Exact detached evidence; selected rowmemo+selected only, rejected stack and incremental '
                    'alternatives retained. Actual 12 revisions with researcher-requested 2 meals/4 rests; fatigue '
                    'blocks ninth unmaintained; selected artificial limit30 adverse. No current joined adoption.'},
 'B_R2O': {'archive': 'MINE_B_R2O_MEAL_ENTRANCE_ADVERSE.zip',
           'archive_sha256': '9d860453413b9a68636c113e3d7cd415fe5610a26f6e2e6c0794185566c555de',
           'archive_bytes': 16117,
           'manifest_sha256': 'b31e43f616110f187001f6de21bc0c0fcd8c6464edda4173513cccce08de6d09',
           'manifest_name': 'manifest.json',
           'payloads': 5,
           'equal_outputs': [('accept_normal.err', 'decline_normal.err')],
           'comment': 7644768675,
           'current_constitution': 'aa97d45c667497d960c610d13f419c997ca3a1b5',
           'current_provisioning': '2b961be5321728c24fc6d12ce851ac6db38e9a17',
           'scope': 'Two normal adverse histories no project-free adult EAT; exact current C source inspected. No '
                    'optimized run or repair.'},
 'M2_H236': {'head': '5f1162c905212313f34c277e1927578ac66f805c',
             'run': 48931610412,
             'jobs': [150494984540, 150494984586, 150494984610],
             'scope': '29 normal/-O native methods PASS, H216 repaired; bare H227 contact omission retained, detached '
                      'C secondary consumer 2 tests each mode PASS; raw logs inspected. Not current composite.'},
 'M2_H251': {'head': '71e26e68ed0e486f7175d798ffcc4546a0247f86',
             'run': 48932964073,
             'jobs': [150499454233, 150499454528, 150499454412],
             'scope': '36 native methods normal/-O PASS including H216 H227 H237 H240 H243 H251. C exact a193dff recut '
                      'both modes 4 tests 2 errors missing tests.test_h155_particular_material_contexts, before named '
                      'H237/H251 actual witness. Prior actual H236 full 1021/1032 owner reported. No current '
                      'integration inferred.'},
 'C_R20': {'head': 'a193dff7bcac77cb448c9b026c1264810bb66415',
           'checkout': 'a4aa294 merge into d19bb4df95cfe953d6b024eb2929b08531b5df2b',
           'run': 48932565196,
           'job': 150498141061,
           'scope': 'Raw logs normal full 1371 methods RED 16 failures 7 errors; 12 focused each mode PASS. M1 two '
                    'named play tests PASS, B two/three/further formation PASS, six prefix FAIL; HB186 material '
                    'pressure, HA anonymous care/household motif/recurrence/alternative/cargo adverse; R23 two drift '
                    'and POD76 two missing obstruction imports retained. No optimized full result.'},
 'M1_CROSS': {'head': 'eb25666f5c9320e2f3326254d67d9599c6e231f7',
              'comment': 7644675318,
              'scope': 'Attributed owner as-written both modes fail invalid surface square/dotted; diagnostic-only '
                       'corrected angular/spotted passes; 70/72 module runs pass as written. No actual corrected '
                       'source reissue or independent raw authentication.'},
 'HB_XXIV': {'head': 'f6e6e18c107f8f3d3d772bea870d78336cdae35e',
             'comment': 7644703240,
             'scope': 'Attributed XXII–XXIV 60 extracted contrasts/mode; reflective reciprocal concern, older '
                      'coactivation spare slots, own played investment object distinct from received-Other memory. '
                      'Recut no full joined execution.'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1366,'BASE_COUNT')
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
 c=conn(out/'neighbor_mine.sqlite',False); prior_meta=dict(c.execute('select * from meta'));need('nahag_r52' not in prior_meta,'META_COLLISION');heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25321,80750),'COUNTS')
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
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R52_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nPredecessor requirements remain operative except the specifically narrowed witness above: '+str(p['R52_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R52: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R52';p['R52_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R52','base_manifest':BASE,'previous_version':old,'evidence':p['R52_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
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
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R52_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role and bg in ('EXACT_PROJECTED_VERSION','PROVISIONAL_EXACT_VERSION_PROPOSAL') else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R52','previous_version':old,'navigation_only':p['R52_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R52_current_navigation_reconciliation']})
 need(len(edges)>0,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all((ep,ver,ro,bg) in [(p[0],p[1],p[3],p[4]) for p in parts(nh[i])] for i,ep,ver,ro,bg in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R52','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_bindings_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(sorted(dist.items()))},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'R52 native candidate only. B R2n/o authenticated archive evidence, not rerun organism; M2 and C exact hosted logs inspected; M1 and HB attributed scope. No grade or selected pointer change.'};m['nahag_r52']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r52',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in prior_meta.items()),'META_CONSERVATION');c.commit();c.close()
 (out/'NAHAG_R52_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r52.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r52=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R52_receipt.json','apply_r52.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 need(all(m['payloads'][n]==v for n,v in json.loads((root/'MANIFEST.json').read_bytes())['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PREDECESSOR_PAYLOAD_CONSERVATION');(out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id']==i and b['asserted_endpoint']['version']==v['after'] for b in participant_bindings(c,e['after'])) for i,v in e['members'].items()) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
