"""Conserving R50 candidate. Source-bank authentication is distinct from runtime rerun."""
import hashlib,json,sys,shutil,zipfile,copy,collections
from pathlib import Path
BASE='a80069922a89f3a26feb42920d2956290379258df80ec414127b04c6c8febcb4'
DB='1a4f15776cf57e6cd5b9d7dc445cc3f9c0fd7343c2c3d189dccf8dc1a4bd4d41'
PLAN={'B17:notice': ('f5baacf2150ae6e62ed2cfc7e430fdc1180495f1023873876ca72eb3fce07391',
                ['M2_H230', 'M2_H216_H227'],
                'H230 actual independent closure and supply/no-supply contrast changes qualified present market availability; no '
                'move or purchase inferred from notice. H216 latest opt-in material chain reaches later '
                'offer_contingent_world_notice and fails CONTINGENT_NOTICE_CONFLICTING_REPLAY in both modes.',
                'Preserve prior valid notice routes. Repair exact same-source later notice identity/replay in competent owner; '
                'do not weaken collision refusal or infer actor knowledge. Distinguish analyst material chain, qualified public '
                'cue, received source, and actor uptake.'),
 'B18:material_life': ('2388da8acaaab5a92b2cbcc6883499d5c9fd26bc1b7e210821f99fa026138671',
                       ['M2_H230', 'M2_H216_H227', 'HA_XVIII'],
                       'Actual H230 first market becomes independently unavailable at clock4; blocked MOVE at clock5, '
                       'independent hall supply 1 versus 0, requested alternative MOVE then purchase and delivery succeed only '
                       'with stock; household purse and aggregate cash conserved, exact distinct own blocked/performed receipts '
                       'and cold continuation. H216 subsequent notice replay fails.',
                       'Retire named independent closure/supply diversion and exact own historical reader at tested requested '
                       'scope; no spontaneous alternative selection, psychological acquisition or causal exclusivity. Join '
                       'current own cargo recruitment and optional lived-affect uptake without conflating analyst history, real '
                       'present means or independently received sign. HA XVIII source only; H216 notice conflict remains.'),
 'WAGE:material_terms_and_household': ('cb8a983210f577b81dd5e80298d658f62fef64a105c416f0089d1236ef014331',
                                       ['M2_H230', 'M2_H216_H227'],
                                       'H230 wage-funded household contribution persists when workshop retail closes; '
                                       'independent food circulation creates alternative hall purchase only on actual stock, '
                                       'subsequent own delivery and cash conservation. Both modes positive. H216 latest opt-in '
                                       'later sourcefree notice error; prior historical H216 positive not erased.',
                                       'Extend independent institutional restriction and household availability across competing '
                                       'resources and varying actors, actual unrequested course and actor-local meaning; '
                                       'preserve distinct wage receipt, contribution, purchase, and delivery. Repair exact '
                                       'notice replay before claiming current H216 full chain cold success.'),
 'MINE_B26:nutrition_and_actual_food': ('c492111dc22ac3c0b73ab7b53e9bd29b035a55f4b082a1b8642cd86af51bd57d',
                                        ['M2_H230', 'M2_H216_H227'],
                                        'H230 independent world stock changes actual purchase/delivery; no stock no delivery '
                                        'despite visit. H227 reaches material FEED and increased nutrition, but contact arm '
                                        'lacks qualified anonymous feeding sign; full three-arm matched nutrition witness did '
                                        'not complete.',
                                        'Use tested independent procurement and body-food separation. Retain anonymous feeding '
                                        'contact producer→own reception failure, with actual equal-body contrast required after '
                                        'repair; food ancestry does not imply experience, recognition, affection or project.'),
 'REPRO:material_child_receipt': ('ef7e227d8d8578498bd5311dfcfbd008c8392606b3fdbbbc5ed295faaffe2b5c',
                                  ['M2_H216_H227', 'HA_XVIII'],
                                  'H227 named-visible and obstructed arms do not report failure; contact arm actual nourishment '
                                  'but expected anonymous received feeding contact absent. Overall 2 != 3 because that arm '
                                  'aborts before material append. Do not claim complete equal-nourishment court. HA corrected '
                                  'overlay requires combined C/M2 owners; C-only anonymous CARE court unrun.',
                                  'Repair actual anonymous FEED contact producer/reception before H227 equal-nourishment and '
                                  'cold source proof; preserve anonymous quality vs identified Other, no-source vs '
                                  'no-experience, separate optional later affect and actual independent caregiver formation. HA '
                                  'XVIII composition unexecuted, not new grade.'),
 'B18:affect': ('4994e6a9cb763e697aa9e5446261e2cfe3dad21ae414addd21d1382ab536acd9',
                ['C_B_RECURSIVE', 'HA_XVIII'],
                'CONVERGENCE R19 full normal joined checkout executed all three B recursive receiving wrappers (R2h one-life, '
                'R2i dual carrier, R2j revised affect), exact output hashes, each PASS. Enclosing 1349 methods RED 4 errors. HA '
                'XV–XVI bounded extracted predicates positive/adverse; joined composition not executed.',
                'Do not recommission these named B source cases as unexecuted in C; preserve detached/normal joined test scope '
                'and full adverse. Broaden actual household and child zero-means affect sources, distinct later course and '
                'optional depth-two valuation, independent conditions and lived not merely lexical source. No live model or '
                'current HA full joined proof.'),
 'MINE_B41:temporal_retention_refunction_and_opposed_courses': ('13803561a8c0ad618e81e0c554ebbde629487b874f5b1b9678d2800782c22764',
                                                                ['C_B_RECURSIVE', 'HA_XVIII'],
                                                                'C exact normal R19 wrapper execution now reproduces R2i and R2j '
                                                                'output hashes as well as one-life receipt, not just source '
                                                                'banking; full suite retains four distinct errors. HA XVIII '
                                                                'conserves R2j revised historical prefix in separate detached '
                                                                'source composition, no new execution.',
                                                                'Retain exact earlier course/standing and later contrary '
                                                                'orientation distinction; further optional affect requires '
                                                                'actual separate later receipt. Prior acquired standing does not '
                                                                'automatically produce current recruitment. Actual HA household '
                                                                'recurrence and broader independent trajectories remain, as do '
                                                                'full owner regression repairs.')}
EVIDENCE={'M2_H230': {'author_head': 'c37772a3bea1110f57fed13757ff7ae1eeb87a93',
             'run': 48919712200,
             'jobs': [150455554939, 150455554971],
             'test_blob': '4aa92de6c8825063adb3b241a5e31e3a98b152d9',
             'test': 'test_independent_closure_and_food_circulation_change_actual_destination',
             'scope': 'Named actual normal/-O pass on exact author checkout; requested operations, not spontaneous motive. Both '
                      'enclosing 29-method courts fail 2 failures/1 error.'},
 'M2_H216_H227': {'author_head': 'c37772a3bea1110f57fed13757ff7ae1eeb87a93',
                  'run': 48919712200,
                  'jobs': [150455554939, 150455554971],
                  'test_blobs': {'H216': '01619755a728299e12a153124a2e144467c51571',
                                 'H227': 'c70307db3630698212570451c685ea25cc35e37e'},
                  'adverse': ['H216 opt_in=True: CONTINGENT_NOTICE_CONFLICTING_REPLAY at line 152',
                              'H227 contact: [] != [OWN_RECEIVED_SOURCE_ANONYMOUS_FEEDING_CONTACT] at line 56',
                              'H227 outer equality witness aborts with 2 != 3 at line 71'],
                  'scope': 'Both normal and -O same adverse; earlier H216 positive remains historical; H227 lit/dark subarms did '
                           'not report errors, but full equal-nourishment comparison and contact cold read not completed.'},
 'C_B_RECURSIVE': {'author_head': 'ccc2088ac1b9d25fd6998e53532adcca5e5463af',
                   'checkout': '0908a1d Merge ccc2088ac1b9d25fd6998e53532adcca5e5463af into '
                               'd19bb4df95cfe953d6b024eb2929b08531b5df2b',
                   'run': 48920397128,
                   'job': 150457881226,
                   'normal_output_hashes': {'R2h_one_life': '8f85334b6c68dc8f28e89f4e38df461e0d15d90819445143726ae8d417113991',
                                            'R2i_dual_carrier': 'de301ca558f1dd1570d5c5e0a40e7313e933701113c96aab9400f91674e2d498',
                                            'R2j_revised_affect': 'aa851fa734ea53696c53811193b032ab693e0ad96c57949cbf1ce64e7c3e74e2'},
                   'scope': 'All three discovery wrapper methods passed in normal full joined checkout. Enclosing 1349 RED 4 '
                            'errors: two R23 inherited source drift, two POD76 qualified_work_obstruction imports. Not optimized '
                            'full suite or live model, not protected or whole life.'},
 'HA_XVIII': {'head': 'ae1ed8c7b61c74a6a1af760d63e14d760a8670cd',
              'base': 'ccc2088ac1b9d25fd6998e53532adcca5e5463af',
              'comment': 7643512280,
              'scope': 'Attributed source-only recut: R2j and HA lived household affect tail disjoint splice, 14 paths. HA '
                       'XV-XVI 2 extracted predicate methods / 21 checks per mode (3 positive,18 negative) on synthetic inputs, '
                       'not joined execution; XIV missing lived-affect import on M2-only parent withdrawn; corrected overlay '
                       'outside discovery. No positive native grade.'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main(root,banks,out):
 need(not out.exists() and fs(root/'MANIFEST.json')==BASE and fs(root/'neighbor_mine.sqlite')==DB,'BASE')
 m=json.loads((root/'MANIFEST.json').read_bytes());need(len(m['payloads'])==1359,'BASE_COUNT')
 for n,v in m['payloads'].items():
  p=root/n;need(p.stat().st_size==v['bytes'] and fs(p)==v['sha256'],'BASE_PAYLOAD:'+n)
 sys.path.insert(0,str(root));from neighbor_mine import conn,dump
 from neighbor_mine_org import current,digest,query,participant_bindings
 from neighbor_mine_physical import table_digest
 out.mkdir();shutil.copyfile(root/'MANIFEST.json',out/'MANIFEST.json');
 for n in m['payloads']:
  (out/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,out/n)
 ev=copy.deepcopy(EVIDENCE)
 c=conn(out/'neighbor_mine.sqlite',False); prior_meta=dict(c.execute('select * from meta'));need('nahag_r50' not in prior_meta,'META_COLLISION');heads=dict(c.execute('select * from org_head'));objs=set(c.execute('select * from org_object'));vs=set(c.execute('select * from org_version_nm'));ps0=set(c.execute('select * from org_participant'));cas={t:set(c.execute('select * from '+t)) for t in ('nm_chunk','nm_payload')};tabs={n:table_digest(c,n) for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'") if n not in ('nm_chunk','nm_payload','meta','org_object','org_version_nm','org_head','org_participant')}
 need((len(objs),len(vs),len(ps0))==(19833,25236,80175),'COUNTS')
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
  i='TRANSFORMATION:R87:'+suffix;v=current(c,i,True);need(v['version']==old,'PIN:'+i);p=copy.deepcopy(v['payload']);p['R50_predecessor_remaining_historical']=p.get('remaining',p.get('remaining_transformation'));p['remaining']=res+'\nPredecessor requirements remain operative except the specifically narrowed witness above: '+str(p['R50_predecessor_remaining_historical'])
  if 'remaining_transformation' in p:p['remaining_transformation']=p['remaining']
  p['demonstrated_local_scope']=str(p.get('demonstrated_local_scope',''))+' | R50: '+pos;p['prior_reconciliation_round']=p.get('reconciliation_round');p['reconciliation_round']='NAHAG_R50';p['R50_evidence']={k:ev[k] for k in refs};new=append(v,p,v['provenance']+[{'round':'NAHAG_R50','base_manifest':BASE,'previous_version':old,'evidence':p['R50_evidence'],'scope':'No grade change or whole joined life'}],parts(old));delta[i]=(old,new);decisions.append({'id':i,'before':old,'after':new,'evidence':refs,'positive':pos,'remaining':res,'grade':v['grade']})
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
  v=current(c,i,True);p=copy.deepcopy(v['payload']);p['R50_current_navigation_reconciliation']={k:{'before':x,'after':y} for k,(x,y) in elig.items()};nps=[(ep,elig[ep][1],native,ro,bg) if ep in elig and ver==elig[ep][0] and ro==role else (ep,ver,native,ro,bg) for ep,ver,native,ro,bg in ps];new=append(v,p,v['provenance']+[{'round':'NAHAG_R50','previous_version':old,'navigation_only':p['R50_current_navigation_reconciliation'],'scope':'Same current navigation, no causal or grade promotion'}],nps);edges.append({'id':i,'before':old,'after':new,'members':p['R50_current_navigation_reconciliation']})
 need(len(edges)>0,'NAVIGATION_SCOPE')
 nv=set(c.execute('select * from org_version_nm'));np=set(c.execute('select * from org_participant'));nh=dict(c.execute('select * from org_head'));need(objs==set(c.execute('select * from org_object')) and vs<=nv and ps0<=np,'CONSERVATION');need({i for i in heads if heads[i]!=nh[i]}==set(delta)|{e['id'] for e in edges} and len(nv)-len(vs)==len(delta)+len(edges),'HEAD_SCOPE');need(all(cas[t]<=set(c.execute('select * from '+t)) for t in cas) and all(table_digest(c,t)==d for t,d in tabs.items()),'SOURCE_CONSERVATION');need(all((ep,ver,ro,bg) in [(p[0],p[1],p[3],p[4]) for p in parts(nh[i])] for i,ep,ver,ro,bg in preserved),'HISTORICAL_REBIND');need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY')
 direct=c.execute("select count(distinct p.endpoint_id) from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.role='specified_constituent' and v.relation_type='required_actual_correspondence'").fetchone()[0];dist=collections.Counter(current(c,i,True)['payload'].get('functional_adequacy') for i,k in objs if k=='transformation');need(direct==3255 and dist=={'joined_interconstitution':104,'bounded_local_realization':83,'partial':85},'GRADE_COVERAGE')
 receipt={'round':'NAHAG_R50','base_manifest':BASE,'base_db':DB,'banks':ev,'decisions':decisions,'navigation':edges,'historical_bindings_preserved':preserved,'counts':{'objects':len(objs),'versions':len(nv),'participants':len(np),'new_versions':len(nv)-len(vs),'new_participants':len(np)-len(ps0),'direct':direct,'uncompared':343,'distribution':dict(sorted(dist.items()))},'conservation':{'source_tables':len(tabs),'all_prior_rows':True,'stale_refusals':len(decisions)+len(edges),'rollback_repeat':len(decisions)+len(edges),'grade_promotions':0},'scope':'Native candidate only; M2 exact named normal and optimized receipts, C normal joined checkout wrapper execution, HA attributed source-only recut. A inspected exact hosted logs and M2 test sources, not independent organism rerun; no selected pointer or grade change.'};m['nahag_r50']=receipt;c.execute('insert or replace into meta values (?,?)',('nahag_r50',dump(receipt)));need(all(dict(c.execute('select * from meta'))[k]==v for k,v in prior_meta.items()),'META_CONSERVATION');c.commit();c.close()
 (out/'NAHAG_R50_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');shutil.copyfile(__file__,out/'apply_r50.py');om=json.loads((out/'ORG_MANIFEST.json').read_bytes());om['counts'].update(versions=len(nv),participants=len(np),nahag_r50=receipt);(out/'ORG_MANIFEST.json').write_text(json.dumps(om,indent=2,ensure_ascii=False)+'\n')
 for n in ['neighbor_mine.sqlite','ORG_MANIFEST.json','NAHAG_R50_receipt.json','apply_r50.py']+[d['archive'] for d in ev.values() if 'archive' in d]:
  p=out/n;m['payloads'][n]={'bytes':p.stat().st_size,'sha256':fs(p)}
 need(all(m['payloads'][n]==v for n,v in json.loads((root/'MANIFEST.json').read_bytes())['payloads'].items() if n not in ('neighbor_mine.sqlite','ORG_MANIFEST.json')),'PREDECESSOR_PAYLOAD_CONSERVATION');(out/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');manifest=fs(out/'MANIFEST.json');db=fs(out/'neighbor_mine.sqlite')
 for d in decisions:need(query(out,'build',d['id'],expected=manifest,limit=3,expand=True)['object']['version']==d['after'],'COLD_BUILD')
 for d in decisions:need(query(out,'impact',d['id'],expected=manifest,limit=3)['focus']==d['id'],'COLD_IMPACT')
 c=conn(out/'neighbor_mine.sqlite');need(all(all(any(b['disposition']=='EXACT_PIN_CURRENT' and b['asserted_endpoint']['id']==i and b['asserted_endpoint']['version']==v['after'] for b in participant_bindings(c,e['after'])) for i,v in e['members'].items()) for e in edges),'COLD_NAVIGATION');c.close();need(fs(out/'neighbor_mine.sqlite')==db,'COLD_MUTATION');print(json.dumps({'manifest':manifest,'db':db,'counts':receipt['counts'],'conservation':receipt['conservation'],'navigation':len(edges),'historical_held':len(preserved),'bank_payloads':{k:v['payloads'] for k,v in ev.items() if 'payloads' in v}},sort_keys=True))
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
