"""R51 conserving native candidate: authenticated detached B banks, qualified M1 owner receipts, no current organism accreditation."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE='9bba2968f3eac314fc2dedba306605cf02a03f6b0eda78b98f0002c40b0af5fa'
DB='8b76eff814f88328f4176dbdcaa2b44d3ab803710e45456aa4e4f68b25de307c'
PLAN={'MINE_B35:distinct_valuation_and_opposed_affective_courses': ('915b58b4912cc412ea51dc9b881a0cca5f3a036cfa23e61cf39899693c0fc145',
                                                               ['B_R2K', 'B_R2L', 'B_R2M'],
                                                               'R2k actual alternating paid/unpaid valuations can '
                                                               'become reciprocal constituents through prior actually '
                                                               'selected and performed exercises; dependent and '
                                                               'independent final WAIT have distinct transitive '
                                                               'standing. R2l descendant REST differs in ancestry '
                                                               'under matched material circumstances. R2m six '
                                                               'encounters preserve original/adapted state.',
                                                               'Retire named detached reciprocal three-encounter '
                                                               'contrast and six-encounter depth witness only; retain '
                                                               'heterogeneous contradictory life, broader activities, '
                                                               'independent consequences, actual current owner join '
                                                               'and full regression. No unique causal motive or '
                                                               'automatic revision.'),
 'MINE_B41:temporal_retention_refunction_and_opposed_courses': ('657b57a74146053628b4aa56da5439e7901b8c219124aacb32b030a84bb4c894',
                                                                ['B_R2K', 'B_R2L', 'B_R2M'],
                                                                'Actual strict earlier-exercise dependency across '
                                                                'three and six encounters; source cuts first/middle '
                                                                'distinguish dependent from independently constituted '
                                                                'REST descendant, both require own final exercise and '
                                                                'receiving episode. Earlier carriers survive.',
                                                                'Conserve exact as-of prefix and no synchronous cycle. '
                                                                'Actual current C integration and cross-family long '
                                                                'life remain; optimized combined regression timed out; '
                                                                'no general deep-history adequacy or disappearance of '
                                                                'independent alternatives.'),
 'MINE_B41:contextual_partition_and_higher_order_relations': ('ca63f98a0d4c805c516a55875c0d7b3c0ae1a3ffea5f22cce456b4ba54c55d10',
                                                              ['B_R2K', 'B_R2L', 'HB_XXI'],
                                                              'R2l later selected REST after third exercised valuation '
                                                              'yields optional restorative formation; '
                                                              'omission/decline/requested receiving WAIT. Equal '
                                                              'material reception not equivalent to same dependent '
                                                              'genesis. HB XXI alternative sign/parent offer local '
                                                              'only.',
                                                              'Retain heterogeneous and actually independent '
                                                              'material/relational routes and opacity. Do not treat '
                                                              'extra offer slots or synthetic direct-parent depth as '
                                                              'native joined generality. Preserve lawful nonformation '
                                                              'and distinguish current solicitation from ancestry.'),
 'B18:affect': ('e724913da037a8a6df154bc87c44bece7528bafff1a36cdc99a8bf1e16cc83bd',
                ['B_R2K', 'B_R2L', 'HB_XXI'],
                'R2k/l exact detached alternate revised valuation and separately elected receiving REST make previous '
                'recursively acquired history a constituent of later form. First/middle cuts defeat dependent not '
                'independently formed descendant. HB direct ancestry and alternative sign proposal extracted only.',
                'Do not repeat named detached discriminator; retain joined execution and arbitrary heterogeneous '
                'affective relations, zero-means sources, optional formation, actual access and recruitment. No '
                'promotion from synthetic extracted ancestry.'),
 'MINE_B24:relation_object_higher_order': ('fb4539c0a3e76e568fd8bacfde1c3029600f1ce0ac3fc46ad4bb09c9672abd6a',
                                           ['B_R2L', 'HB_XXI'],
                                           'R2l recursive valuation can be ingredient of further restorative '
                                           'undertaking following distinct selected actual receiving course; exact '
                                           'source cuts preserve distinction from independent genesis. HB XX direct '
                                           'affect ancestry 420 synthetic forms and XXI alternative sign combinations '
                                           'at extracted scope.',
                                           'Actual lived heterogeneous zero-means affect as further object remains '
                                           'distinct from new REST means; require native joined direct and '
                                           'mixed-family ancestry and meaningful selection under finite capacity. No '
                                           'vitality-by-depth metric.'),
 'B18:material_object': ('0d4286be3d2991c39f1853db4b3f648b8b528c92b28017d134e427f5e06011f1',
                         ['M1_RECURSIVE', 'HB_XIX'],
                         'M1 owner reports actual detached trial, independently resumed same-object play, optional '
                         'opposed SUSTAIN/WITHHOLD investments; elected SUSTAIN exercise and independent Other turn '
                         'enable optional UNRESOLVED reconstitution. Exact test sources require cuts, cold roster, '
                         'project-free and rollback; both modes reported pass.',
                         'Retire named detached execution debt (not current join); retain independent owner '
                         'integration and current-tree tests, noninstrumental heterogeneous objects, live semantic '
                         'operation. HB own-product reencounter/reciprocal basis source-only, not equivalent to M1 '
                         'actual court.'),
 'MINE_B35:ordinary_noninstrumental_activity_and_open_ends': ('0f4e08000804cab1ed2bbfcc9af4bc0897506035db87a293cf6bc5251018f783',
                                                              ['M1_RECURSIVE'],
                                                              'M1 corrected owner execution: prior trial and '
                                                              'independently resumed play permit optional '
                                                              'contradictory object investments, actual separately '
                                                              'elected exercise and later Other change allow further '
                                                              'unresolved investment; no projects, forged choices '
                                                              'rollback, cold option preserves competing orientations.',
                                                              'Do not recommission exact detached trial/recursive '
                                                              'court, preserve scheduler correction. C compatible '
                                                              'integration and runtime/model prompt evidence remain. '
                                                              'Neither universal same-object requirement nor '
                                                              'deprivation-based account of ordinary activity.'),
 'MINE_B30:reusable_organization_not_token_economy': ('b8f222c7de8dd068c19bdde9b707f64dbc80ea717587d6d738ec76c4d4137c0d',
                                                      ['B_R2M', 'HB_XXI'],
                                                      'R2m read-scoped historical qualification cache retains exact '
                                                      'six-encounter states and source cuts; body calls reduced 500 to '
                                                      '108 singing,154 to 30 original affect,58 to 6 pair,58 to 16 '
                                                      'pressure. Cache discarded finally; no persistent authority. HB '
                                                      'iterative reader local only.',
                                                      'Retire named repeated read work only on exact detached history. '
                                                      'Preserve original semantic necessity and exact scope, no '
                                                      'production speed claim, no persistent cache or state identity '
                                                      'assumptions across mutation. Full optimized regression timeout '
                                                      'and mixed-family native scaling remain.'),
 'B18:material_life': ('79dc67f65039c449099c9d0a83b57de5665b326ac4c5f5a2bf795313ae5b2dee',
                       ['HA_XXV'],
                       'HA XXIV-XXV local predicate evidence proposes selected blocked procurement receipt paired with '
                       'next actual own other-market purchase and optional generic ADD_FORM. Distinct from R50 H230 '
                       'requested blocked MOVE/independent stock.',
                       'No new actual joined material route or grade. H216 notice and H227 feeding adverse remain. '
                       'Join exact own selected attempt/receipt and distinct new activity without hidden market '
                       'knowledge, compulsory formation or equating requested and actor-selected diversion.')}
EVIDENCE={'B_R2K': {'archive': 'MINE_B_R2K_RECIPROCAL_VALUATION_EXECUTED.zip',
           'archive_sha256': 'c5b7f99c985ed7b5015117795274020fad4583cfd8d0219ffa0532066bdb94f5',
           'archive_bytes': 47796,
           'manifest_sha256': '7f15498666e0e151674e9f76490e482e5ba47d45438f464df9947fd9952b1f6d',
           'payloads': 36,
           'equal_outputs': [('normal.json', 'optimized.json'), ('recursion_normal.json', 'recursion_optimized.json')],
           'comment': 7643753938,
           'source_lock_scope': 'Detached R2g/R2j reconstruction; missing earlier nonoperative test f3d73654 retained; '
                                'three-file checked source delta. Exact R2j direct roster regression needs filter; '
                                'original roster changed 2 to 3.',
           'scope': '30 new controlled histories across modes; prior selected exercise and later dependent counterpart '
                    'revision; indexed explicit unique row fix; no current C integration or live model.'},
 'B_R2L': {'archive': 'MINE_B_R2L_RECIPROCAL_GENERATIVITY_EXECUTED.zip',
           'archive_sha256': '7a8eadff3796f24c6e5b43b1b14c598c29addd2772331c246e9c1a32473c5234',
           'archive_bytes': 20701,
           'manifest_sha256': '84b7000e5dd994f0cc09cab1627170758d1747773a8ec7122fa82ea0c1a2edfe',
           'payloads': 7,
           'equal_outputs': [('descendant_normal.json', 'descendant_optimized.json')],
           'comment': 7643801710,
           'requires': 'B_R2K',
           'scope': 'Five histories per mode, 24 copied cuts across modes: dependent versus independently constituted '
                    'REST descendant has identical outward cold choice, differentiated ancestry. No new production '
                    'code.'},
 'B_R2M': {'archive': 'MINE_B_R2M_HISTORICAL_ECONOMY_EXECUTED.zip',
           'archive_sha256': '8b1b8faf27928f7935b23f5c2c3d89e37a563a4a8b0197dc6cf765f8362a95ed',
           'archive_bytes': 33109,
           'manifest_sha256': '11d67f20795aed2ebb6d28a75e603c38127f74b4f6e2dd5a636eb04be4a01f2a',
           'payloads': 30,
           'equal_outputs': [('deep_normal.json', 'deep_optimized.json'),
                             ('deep_normal.json', 'deep_base_normal.json'),
                             ('cutoff_adapted_normal.json', 'cutoff_adapted_optimized.json'),
                             ('cutoff_adapted_normal.json', 'cutoff_base_normal.json'),
                             ('cutoff_adapted_normal.json', 'cutoff_base_optimized.json')],
           'comment': 7643993243,
           'requires': 'B_R2K',
           'scope': 'Six successive encounters, exact unmodified/adapted normal and adapted optimized state; '
                    'synchronous read-only scoped cache. Body call counts 500->108 singing,154->30 affect '
                    'history,58->6 pair,58->16 pressure; exact cut restore, cutoff, exception and mutation controls. '
                    'R2k/l normal regression exact, optimized combined timeout; no unbounded scale, live or full suite '
                    'claim.'},
 'M1_RECURSIVE': {'head': '8d84980b86bb099b7205f56930730e3478900a70',
                  'tree': '2de5c5cf21ffc81610888ecfefa8f2ee4e6a756a',
                  'comment': 7643716643,
                  'receiving_comment': 7643756827,
                  'test_blobs': ['7f3847fc1c17f32bf1966749740cb82bfbb5d260',
                                 '414b090e186dc90c69f4e6c012301354d02265bb'],
                  'scope': 'Attributed owner detached deterministic execution 112/112 module runs, 147 methods/mode, '
                           'both new courts and 54 inherited modules; A inspected exact test sources, not owner raw '
                           'bundle or native rerun. Corrected scheduler helper clips boundary; no production repair. C '
                           'integration not inferred.',
                  'evidence_bundle_sha256': '34caf88b5928f3cd1aacc5d65a2667151c31b92b9d227844c30145f3e6e2c5b0'},
 'HA_XXV': {'head': 'b8083083023e3cf10a1cedf3cbc3db6755d65ff2',
            'comment': 7643908419,
            'scope': '31 extracted local checks/mode, synthetic actor-local fixtures; actual selected blocked '
                     'procurement plus later purchase proposed ADD_FORM; native joined unrun. Earlier HA VIII-XVII '
                     'source receiving on C a2f1d229, not execution.'},
 'HB_XXI': {'head': '0b4bae0f9802984309ff1b5b8ef0c8719ba7d804',
            'comment': 7643932470,
            'scope': 'HB XX iterative direct-parent path 420 intact direct forms vs prior RecursionError at controlled '
                     'limit; XXI alternative sign/parent extra slots within 17 cap. Extracted synthetic only, '
                     'mixed-family recursion/cost and joined unrun.'},
 'HB_XIX': {'head': '204b8b85a867febba056fb1cd2a0b760197db1c2',
            'comment': 7643849850,
            'scope': '32 extracted cases/mode, original malformed XVI prompt withdrawn for integration, combined '
                     'corrected source uncompiled native. Actual reciprocal exercise and own-product reencounter '
                     'proposed, no grade.'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1361,'BASE_COUNT')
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
   raw=z.read('MANIFEST.json');need(sha(raw)==d['manifest_sha256'],'BANK_MANIFEST:'+k);bm=json.loads(raw)
   need(len(bm)==d['payloads'] and set(names)==set(bm)|{'MANIFEST.json'},'BANK_MEMBERS:'+k)
   for n,v in bm.items():
    need('/' not in n and '\\' not in n and n not in ('.','..'),'BANK_PATH:'+n);b=z.read(n);need(len(b)==v['size'] and sha(b)==v['sha256'],'BANK_MEMBER:'+n)
   for a1,a2 in d['equal_outputs']:need(z.read(a1)==z.read(a2),'BANK_EQUAL:'+a1+':'+a2)
  shutil.copyfile(a,out/d['archive'])
 c=conn(out/'neighbor_mine.sqlite',False); prior_meta=dict(c.execute('select * from meta'));need('nahag_r51' not in prior_meta,'META_COLLISION');heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25270,80414),'COUNTS')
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
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R51_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nPredecessor requirements remain operative except the specifically narrowed witness above: '+str(p['R51_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R51: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R51';p['R51_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R51','base_manifest':BASE,'previous_version':old,'evidence':p['R51_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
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
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R51_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R51','previous_version':old,'navigation_only':p['R51_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R51_current_navigation_reconciliation']})
 need(len(edges)>0,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all((ep,ver,ro,bg) in [(p[0],p[1],p[3],p[4]) for p in parts(nh[i])] for i,ep,ver,ro,bg in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R51','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_bindings_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(sorted(dist.items()))},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'R51 native candidate only. B R2k/l/m archived detached execution independently authenticated, not rerun organism. M1 attributed detached execution with exact test source inspected, HA/HB attributed extracted scope; C latest source receiving not execution. No grade or selected pointer change.'};m['nahag_r51']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r51',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in prior_meta.items()),'META_CONSERVATION');c.commit();c.close()
 (out/'NAHAG_R51_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r51.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r51=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R51_receipt.json','apply_r51.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 need(all(m['payloads'][n]==v for n,v in json.loads((root/'MANIFEST.json').read_bytes())['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PREDECESSOR_PAYLOAD_CONSERVATION');(out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id']==i and b['asserted_endpoint']['version']==v['after'] for b in participant_bindings(c,e['after'])) for i,v in e['members'].items()) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
