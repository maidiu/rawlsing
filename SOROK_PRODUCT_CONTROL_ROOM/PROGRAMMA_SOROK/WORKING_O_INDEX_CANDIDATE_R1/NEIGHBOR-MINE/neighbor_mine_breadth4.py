"""Finish provisional parent breadth and receive G4 exact source identity/grade/evidence projections.
Concise residuals are A's synthesis of original source rounds, not their literal field overlays.
No organism or schema modification, no grade propagation. Original invalid B24 R60 pin held.
"""
from pathlib import Path
from collections import Counter
import json
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_broad_r87 import CUT,STATUS,O,N
from neighbor_mine_breadth3 import explicit
BASE='07923a9c264bf537a18eea3ea2c6c5c94ec2aaede90a6fd4ade72ea51d48c335'
INVALID_B24='adaccb31c1a8a063dfc2e12072627a07ae6e45c41ab6cab30eaeea8995247405'
ROUNDS={
 'B24':('baecee9eadee7809f7563e22a361336b50b65e9e','CIC-G4-B-ADVERSARIAL-20261203-B24.json','6fda14bbb7cdfeb6867397ec0c4178d6b6e77cf4','8abf2850e24f32f9a5669c64c8e312bc993e9f15','31e407c18e233b1dea666a6a16d95e2b000257e5',87),
 'B25':('e9a30ca95596b0d0b2a08f5461e352d9dad11067','CIC-G4-B-ADVERSARIAL-20261203-B25.json','ab87685f0946fdd5d1f3b988cd4101c37f5f59bf','c9b4a074aabf9f338cbed1ddc2fca0e4abd7ad70','d8cecc04584a5b8baab3e98ded219915913643c5',48),
 'A31':('4e3d8568f7beece52d7eba6ad94b0b117f34035b','CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A31-20261203.json','822693235a6a8fdbf480580cc101ebb14f6de884','f1b409173a975363ac59318d55a28f7f3b862b0d','c987037f03aa64faed468377eea10d2e105e3367',30)}
A31_VERSION_BLOB='1cbb30af91ecf8a315524f2a29d46c1ce4559316'
ORIG_GR={'I':'IMPLEMENTED_AT_BOUNDED_NATIVE_MINIMUM','P':'PARTIAL_OR_DISCONNECTED','M':'UNIMPLEMENTED_AT_INSPECTED_R87_ROUTE','U':'UNCERTAIN'}
A31_GR={'P':'PARTIALLY_IMPLEMENTED_OR_DISCONNECTED','M':'UNIMPLEMENTED_WITHIN_INSPECTED_OWNER_ROUTE','U':'UNCERTAIN_NOT_LOCATED'}
def ident(x):
 f=x[0];n,*s=x[1:].split('.',1);return {'A':'CO-A:CO-A-R','B':'CO-B:B-CO-R','N':'NEIGHBOR-A:NEI-A-R','V':'NEIGHBOR-B:NB-R'}[f]+(str(int(n)) if f=='A' else f'{int(n):03d}')+('.'+s[0] if s else '')
def a(f,s):return 'ACTUAL:'+O+f+'::'+s
def n(s):return 'ACTUAL:'+N+'::'+s
SOURCES={
 'human':[n('NeighborEncounter.contribute'),n('sensory_evidence')],
 'exit':[n('NeighborEncounter.contribute'),n('NeighborEncounter.continue_absent_life_until')],
 'parent':[a('parents.py','construct_parent'),a('historical_parent_bridge.py','adult_conditioning_input'),a('historical_parent_bridge.py','historically_conditioned_entrances')],
 'plan':[n('NeighborEncounter.contribute'),a('plans.py','qualified_learned_compositions'),a('development.py','_admit_in_place')],
 'percept':[n('NeighborEncounter._presented_recognition'),n('NeighborEncounter.private_surface'),n('sensory_evidence')],
 'branch':[n('NeighborEncounter.new_private_profile'),n('NeighborEncounter.load_private_profile'),a('storage.py','ResearchLedger.initialize'),a('continuity_clock.py','qualify_contingent_world_notice')],
 'world':[a('world.py','IndependentWorldAuthority.resolve'),a('storage.py','ResearchLedger.commit'),a('runtime.py','ConstitutiveRuntime.step')],
 'clock':[a('continuity_clock.py','continue_mixed_history'),a('continuity_clock.py','continue_to_discontinuity'),n('NeighborEncounter.continue_absent_life_until')],
 'model':[a('development.py','_admit_in_place'),a('historical_self_organization.py','acquire_operative_self'),a('runtime.py','ConstitutiveRuntime._actor_plan'),a('runtime.py','ConstitutiveRuntime.step'),a('constitution.py','actor_access')],
 'lifecycle':[a('development.py','_admit_in_place'),a('constitution.py','compose')],
 'r60':[n('NeighborEncounter.surrender_entry_permission'),n('NeighborEncounter.send_correspondence'),a('world.py','IndependentWorldAuthority.resolve')]}
OWNERS={
 'human':'Existing NEIGHBOR contribution, actual world settlement and CO expression owners',
 'exit':'Existing NEIGHBOR continuation and competent product/user authority owners',
 'parent':'Existing modern generation, parents/historical bridge, CO development and competent PYAT source owners',
 'plan':'Existing CO practical composition, NEIGHBOR authored contribution and actual world authority owners',
 'percept':'Existing MII, NEIGHBOR sensory projection and CO actor access/reception owners',
 'branch':'Existing ResearchLedger, continuity and competent NEIGHBOR product authority owners',
 'world':'Existing IndependentWorldAuthority, CO development/continuity and NEIGHBOR owners',
 'clock':'Existing continuity, initiative, ordinary-life and material reproduction owners',
 'model':'Existing CO historical psychology, relational metabolism, actor selection/experience and NEIGHBOR expression owners',
 'lifecycle':'Existing CO developmental admission, constitution and recruitment owners',
 'r60':'Existing NEIGHBOR reachability/channel and world authority owners'}

def rows(bundle,tag):
 f=bundle/('breadth4_author.txt' if tag=='AUTHOR' else 'breadth4_g4_'+tag.removeprefix('G4_')+'.txt');d=[]
 for line in f.read_text().splitlines():
  if not line or line.startswith('#'):continue
  if line.startswith('@'):d.append(line[1:]);continue
  if tag=='AUTHOR':i,grade,w,src,rem=line.split('|');ws=w.split(';')
  else:i,grade,w,rem=line.split('|');ws=[d[int(n)] for n in w.split(',')];src=None
  yield ident(i),grade,['ACTUAL-REL:R87:'+a for a in ws],src,rem

def normalized(rows,head,tag):
 # B24 original malformed native pin is retained precisely; no invented ancestry.
 return (('\n'.join(sorted('|'.join([i,INVALID_B24 if tag=='B24' and i=='CO-A:CO-A-R60' else head[i],g]) for i,g,w,s,r in rows))+'\n').encode(),('\n'.join(sorted('|'.join([i,*w]) for i,g,w,s,r in rows))+'\n').encode())

def extend(bundle,g):
 lock=json.loads((bundle/'breadth4_pins.json').read_text());require(lock['base_manifest']==BASE and lock['actual_cut']==CUT,'B4_BASE');require(all(g.head.get(i)==v for i,v in lock['expected_versions'].items()),'B4_PIN')
 for f,h in lock['input_sha256'].items():require(sha((bundle/f).read_bytes())==h,'B4_INPUT:'+f)
 before=explicit(g);require(len(before)==491,'B4_BEFORE_COUNT');vv={v[0]:v for v in g.versions};src_lock={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};checked=set();counts={};witnesses=set();exceptions=[];new_by={};source_refs={};overlap={}
 # Verify actual missing-stage source distinctions (exact locked files, not word-search absence).
 for f,anchors in [(N,['def contribute(self, request_id: str, operation: str, *, text:',"if operation not in _ALLOWED:","world['clock'] += 1",'Private ATTEND remains MII-only.','def private_surface(self, profile: dict, *, command:',"scope = {'root': root, 'branch': self.runtime.world_id, 'user': self.user_id}"]),(O+'development.py',["elif op=='ACQUIRE_COMPOSITION_METHOD':","len(set(refs))!=2","elif op in ('SET_DORMANT','REACTIVATE'):","actor['other_models'].setdefault(other,[]).append(entry)"]),(O+'constitution.py',["f.get('lifecycle') in ('ENDED','DORMANT')"]),(O+'runtime.py',["'expression_phase':'LEXICAL_REALIZATION_BEFORE_EXPERIENCE'","'restriction':'ONLY_SPOKEN_WORDS_NO_NEW_ACTS_OR_WORLD_FACTS; CLAIMS_NOT_TRUTH'","'conscious_availability':'NOT_INFERRED'"]),(O+'historical_parent_bridge.py',["'THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY'","'sampled_answers_not_an_adult_motive_algorithm':True"]),(O+'plans.py',["if not set(operations).issubset(available):continue"]),(O+'historical_self_organization.py',["'not_an_objectively_true_personality': True"])]:
  raw=(bundle/'actual_source'/f).read_bytes();require(blob(raw)==src_lock[f] and all(x in raw.decode() for x in anchors),'B4_SOURCE_ANCHOR:'+f)
 def sources(family):
  out=[]
  for a in SOURCES.get(family,[]):
   path=a[7:].split('::')[0];raw=(bundle/'actual_source'/path).read_bytes();require(blob(raw)==src_lock[path],'B4_ACTUAL_SOURCE:'+path);q=json.loads(vv[g.head[a]][5]);out.append((a,{'cut':CUT,'path':path,'blob':src_lock[path],'lines':q.get('line_span'),'projected_version':g.head[a],'qualification':'Inspected actual owner; exact source boundary, not a fresh execution.'}));checked.add(a)
  return out
 def add(tag,i,grade,ws,src,rem,original=None):
  parent=g.objects[i]=='source_requirement';require(parent or g.objects[i]=='source_constituent','B4_KIND');v=g.head[i];q=json.loads(vv[v][5]);stmt=q.get('statement',q.get('proposition',q.get('requirement')));require(isinstance(stmt,str) and stmt,'B4_STATEMENT')
  oid='CORRESPONDENCE:R87:'+('BROAD_FIRST_PASS:' if tag=='AUTHOR' and parent else 'BREADTH4_'+tag+':')+i;require(oid not in g.objects,'B4_ID:'+oid)
  input_file=('breadth4_g4_B24.txt' if original and tag=='AUTHOR' else 'breadth4_author.txt' if tag=='AUTHOR' else 'breadth4_g4_'+tag.removeprefix('G4_')+'.txt');refs=[{'projected_version':v},{'base_manifest_sha256':BASE,'author_input':input_file,'sha256':lock['input_sha256'][input_file]}];parts=[(i,'specified_requirement' if parent else 'specified_constituent',True)];evidence=[]
  if original:refs.append(original)
  for a in ws:
   av=g.head[a];evidence.append({'id':a,'version':av,'inherited_grade':vv[av][4]});refs.append({'projected_version':av,'qualification':'Inherited evidence, no new execution or grade promotion.'});parts.append((a,'actual_relation_witness' if grade in ('P','I') else 'adjacent_non_equivalent_source_boundary',True));witnesses.add(a)
  for a,ref in sources(src):refs.append(ref);parts.append((a,'inspected_actual_owner_surface',True))
  owner=OWNERS.get(src,'Existing CO and NEIGHBOR owners with competent actual world, history and semantic owner dependencies; see original exact G4 round')
  payload={'judgment':STATUS[grade],'constructional_disposition':STATUS[grade],'assessment_scope':'PARENT_NATIVE_MINIMUM_OR_BOUNDED_MISSING_POWER_FIRST_PASS' if parent else 'CONSTITUENT_MISSING_POWER_AT_INSPECTED_R87_OWNER_ROUTE','assessment_closure':'NOT_COMPLETE','effective_demand':{'native_id':i,'version':v,'statement':stmt},'remaining_transformation':rem,'next_owner':owner,'actual_evidence':evidence,'scope':'Provisional source-bounded comparison; I is bounded minimum only; M missing stage only in inspected route; U unlocated, not absence. No whole-parent closure or constituent inheritance. No new execution.'}
  if original:payload['original_g4_receiving']=original;payload['scope']+=' Original G4 identity, grade and witness IDs authenticated against normalized Git projections; remaining_transformation is A concise source-derived synthesis, not literal round or CIC overlay. A31 original witness versions authenticated.'
  if tag=='AUTHOR' and original:payload['scope']='Independent current A judgment after invalid B24 original native pin; original source assertion retained but not accepted as exact current binding. '+payload['scope']
  g.add(oid,'comparison',payload,'PROVISIONAL_SOURCE_BOUNDED_CONSTRUCTIONAL_DISPOSITION',refs,'required_actual_correspondence',parts)
  return oid
 for tag,rr in ROUNDS.items():
  cut,path,rblob,pblob,wblob,total=rr;rrs=list(rows(bundle,tag));require(len(rrs)==total and len({r[0] for r in rrs})==total,'B4_G4_SCOPE:'+tag);pn,wn=normalized(rrs,g.head,tag);require(blob(pn)==pblob and blob(wn)==wblob,'B4_G4_NORMALIZED:'+tag)
  if tag=='A31':
   vp=('\n'.join(sorted('|'.join([i,a,g.head[a]]) for i,gr,ws,src,rem in rrs for a in ws))+'\n').encode();require(blob(vp)==A31_VERSION_BLOB,'B4_A31_WITNESS_VERSION')
  first=explicit(g);ct=Counter();reused=[]
  for i,grade,ws,src,rem in rrs:
   orig={'cut':cut,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+path,'blob':rblob,'original_parent_id':i,'original_parent_version':INVALID_B24 if tag=='B24' and i=='CO-A:CO-A-R60' else g.head[i],'original_disposition':(A31_GR if tag=='A31' else ORIG_GR)[grade],'normalized_parent_pin_grade_git_blob':pblob,'normalized_witness_id_git_blob':wblob,'qualification':'Original source round remains authoritative for literal prose; A-local concise residual. No literal CIC field replay.'}
   if tag=='A31':orig['original_witness_version_git_blob']=A31_VERSION_BLOB
   if tag=='B24' and i=='CO-A:CO-A-R60':
    require(INVALID_B24 not in vv and INVALID_B24!=g.head[i],'B4_INVALID_PIN_SCOPE');orig['qualification']='B24 original parent pin does not exist in current version graph; no valid ancestry. Original retained but not accepted as current native pin.';orig['current_parent_version']=g.head[i];exceptions.append(orig);add('AUTHOR',i,grade,ws,'r60',rem,orig);ct['invalid_original_pin_separate_A_judgment']+=1;continue
   prior='CORRESPONDENCE:R87:G4_B24_FIRST_PASS:'+i
   if tag=='B24' and prior in g.objects:
    old=json.loads(vv[g.head[prior]][5]);require(old['constructional_disposition']==STATUS[grade] and [e['id'] for e in old['actual_evidence']]==ws,'B4_PRIOR_B24_CONSERVATION');reused.append(i);ct['previously_received']+=1;continue
   add('G4_'+tag,i,grade,ws,None,rem,orig);ct[grade]+=1
  after=explicit(g);new_by[tag]=len(after.keys()-first.keys());overlap[tag]=sorted(set(i for i,*_ in rrs)&first.keys());counts[tag]={'records':total,'new':dict(ct),'prior_received':reused,'new_distinct_parents':new_by[tag],'overlap_count':len(overlap[tag]),'exact_pin_witness_projection':True}
 first=explicit(g);author=list(rows(bundle,'AUTHOR'));parents={i for i,*_ in author if g.objects[i]=='source_requirement'};universe={i for i,k in g.objects.items() if k=='source_requirement'};require(len(universe)==612 and parents==universe-first.keys(),'B4_REMAINING_SCOPE');require(len(parents)==46 and len(author)==53,'B4_AUTHOR_COUNT');ct=Counter()
 for i,grade,ws,src,rem in author:
  add('AUTHOR',i,grade,ws,src,rem);ct[('parent_' if i in parents else 'leaf_')+grade]+=1
 after=explicit(g);require(set(after)==universe and len(after)==612,'B4_WHOLE_PARENT_SCOPE');counts['author']=dict(ct);return {'before':len(before),'after':len(after),'remaining':0,'counts':counts,'new_distinct_parents':len(after.keys()-before.keys()),'exclusive_dispositions':dict(Counter(' + '.join(sorted(v)) for v in after.values())),'by_family':dict(Counter(i.split(':')[0] for i in after)),'competing':{i:sorted(v) for i,v in after.items() if len(v)>1},'original_pin_exceptions':exceptions,'recruited_actual_relations':len(witnesses),'inspected_source_symbols':len(checked),'exact_before_pins':len(lock['expected_versions']),'scope':'All 612 effective parents have at least one provisional constructional disposition; not completed constituent or actual-to-SPEC assessment. B24/B25/A31 normalized exact identity/grade/witness projections, except explicit R60 source pin hold; literal CIC convergence held.'}
