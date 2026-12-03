"""Missing current causal stages, A30 exact parent intake, B24 scoped missing-route intake.
Uses incumbent graph. No authority, organism or schema change."""
from collections import Counter
import json
from neighbor_mine import require,blob,sha,GIT_ROOT
from neighbor_mine_broad_r87 import STATUS,P,CUT
BASE='3cbdb26902f85589f2f0e1b4f2e22124e022fd56bcccc9cf570bc482085d9b2a'
O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py'
A30={'cut':'405c0d3ca89b56a13931544df2df05568166378c','path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A30-20261203.json','blob':'195250794cf3240a79df9e470ec2f2ad5e05d4e7','qualification':'Exact normalized original A30 parent, grade, residual, owner and all original evidence versions; no literal CIC overlay or independent acceptance.'}
B24={'cut':'baecee9eadee7809f7563e22a361336b50b65e9e','path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-G4-B-ADVERSARIAL-20261203-B24.json','blob':'6fda14bbb7cdfeb6867397ec0c4178d6b6e77cf4','qualification':'Three selected exact original B24 missing-route parent judgments; not the other 84 or full CIC intake.'}
HIST={'cut':'4d1a6195daca54b4dd63491f55c1eff73907f534','path':'SEAM/14_SOROK_HORIZON_COMPUTATIONAL_FEASIBILITY_PROBE_R1.py','blob':'8a2f9381028fb305a1883e75dccdd422931a7c94','lines':'12–104','qualification':'Historical finite sourcefree probe inspected at pinned Git blob; not rerun, not joined R87. B23 reported earlier probe evidence retained.'}
def extend(bundle,g):
 d=json.loads((bundle/'higher_order_focus.json').read_text());require(d['base_manifest']==BASE and d['actual_cut']==CUT,'HIGHER_BASE');require(all(g.head.get(i)==v for i,v in d['expected_versions'].items()),'HIGHER_PINS');vv={v[0]:v for v in g.versions};locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};counts=Counter();reused=set();prior={v[0] for v in g.versions if v[3]=='required_actual_correspondence' and g.head.get(v[1])==v[0]};prior_targets={x[2] for x in g.members if x[0] in prior and x[5] in ('specified_requirement','specified_constituent')};before={i[len(P):] for i in g.head if i.startswith(P) and g.objects.get(i[len(P):])=='source_requirement'}|{i.split('G4_B23_FIRST_PASS:',1)[1] for i in g.head if 'G4_B23_FIRST_PASS:' in i};new=set();seen=set();repins=[]
 def source(p,lines):
  path=p[7:].split('::')[0];raw=(bundle/'actual_source'/path).read_bytes();require(blob(raw)==locked[path],'HIGHER_SOURCE:'+path);return {'cut':CUT,'path':path,'blob':locked[path],'lines':lines,'projected_version':g.head[p],'qualification':'Exact R87 owner inspected; no new execution or universal absence.'}
 def witness(a,grade,refs,parts,old=None):
  v=vv[g.head[a]];reused.add(a);refs.append({'projected_version':v[0]});parts.append((a,'actual_relation_witness' if grade=='P' else 'adjacent_non_equivalent_source_boundary',True));item={'id':a,'version':v[0],'inherited_grade':v[4]}
  if old is not None:
   require(vv[old][1]==a,'HIGHER_ORIGINAL_WITNESS');p=v[0]
   while p!=old and p is not None:p=vv[p][2]
   require(p==old,'HIGHER_ORIGINAL_WITNESS_ANCESTRY');item['original_A30_version']=old;refs.append({'projected_version':old,'qualification':'Original A30 evidence pin, retained immutable; current binding uses B22 corrected descendant where applicable.'})
   if old!=v[0]:repins.append([a,old,v[0]])
  return item
 def add(i,grade,oid,rem,owner,finding,refs,parts,ev,scope,extra=None):
  require(oid not in g.objects and grade in STATUS,'HIGHER_ID:'+i);k=g.objects[i];parent=k=='source_requirement';require(parent or k=='source_constituent','HIGHER_NATIVE_KIND');q=json.loads(vv[g.head[i]][5]);statement=q.get('statement',q.get('proposition',q.get('requirement')));require(isinstance(statement,str),'HIGHER_STATEMENT:'+i)
  payload={'judgment':STATUS[grade],'constructional_disposition':STATUS[grade],'assessment_scope':'PARENT_NATIVE_MINIMUM_OR_BOUNDED_MISSING_POWER_FIRST_PASS' if parent else 'CONSTITUENT_MISSING_POWER_AT_INSPECTED_R87_OWNER_ROUTE','assessment_closure':'NOT_COMPLETE','effective_demand':{'native_id':i,'version':g.head[i],'statement':statement},'finding':finding,'remaining_transformation':rem,'next_owner':owner,'actual_evidence':ev,'scope':scope};payload.update(extra or {})
  g.add(oid,'comparison',payload,'SOURCE_BOUNDED_CONSTRUCTIONAL_DISPOSITION_OR_EXACT_G4_INTAKE',[{'projected_version':g.head[i]}]+refs,'required_actual_correspondence',[(i,'specified_requirement' if parent else 'specified_constituent',True)]+parts);counts[('parent' if parent else 'leaf')+'_'+grade]+=1;counts['prior_direct_target' if i in prior_targets else 'new_direct_target']+=1
  if parent:new.add(i)
 # Verify source anchors and precise producer/consumer boundaries (not global word search).
 for file,anchors in [('prospective_horizon.py',['Attach *prospectable* trials to existing eligible operations.','POSSIBLE_NOT_ACQUIRED_MOTIVE']),('historical_self_organization.py',["'not_an_omnipotent_executive': True",'No world action is created here.']),('cultural_mediation.py',['"specific_word_not_encoded":True','"not_learning_any_specific_word":True' ]),('material_conjunction.py',["world['positioned_material_records'].extend(positions)","'CONFLICTING_POSITIONED_RECORDS'"]),('types.py',["'positioned_material_records': []","'material_objects': {}"]),('runtime.py',['world=blank_world(self.world_id)','admit_authored_structural_history(']),('world.py',["world.setdefault('ensemble_occurrences',[]).append({","output='SPEECH_PERFORMED'"]),('psychic_genesis.py',['"no_pleasure_or_mastery_inferred":True'])]:
  raw=(bundle/'actual_source'/ (O+file)).read_bytes();require(blob(raw)==locked[O+file] and all(a in raw.decode() for a in anchors),'HIGHER_ANCHOR:'+file)
 for f in d['families']:
  refs=[{'base_manifest_sha256':BASE,'author_input':'higher_order_focus.json','sha256':sha((bundle/'higher_order_focus.json').read_bytes()),'focus':f['id']}];parts=[]
  for s,l in f['sources']:
   a='ACTUAL:'+O+s;refs.append(source(a,l));parts.append((a,'inspected_actual_owner_surface',True))
  if f['historical_seam14']:refs.append(HIST)
  for i,grade in f['targets']:
   require(i not in seen,'HIGHER_DUP');seen.add(i);ispar=g.objects[i]=='source_requirement';require(not ispar or i not in before,'HIGHER_PARENT_ALREADY');oid=P+i if ispar else 'CORRESPONDENCE:R87:HIGHER_ORDER_FOCUS:'+i;rr=list(refs);pp=list(parts);ev=[witness('ACTUAL-REL:R87:'+a,grade,rr,pp) for a in f['witnesses']]
   add(i,grade,oid,f['remaining'],f['owner'],f['finding'],rr,pp,ev,'Specific inspected owner route only; prior adjacent and competing judgments retained. No whole parent inheritance or fresh organism execution.',{'missing_power':f['id'],'missing_power_kind':f['kind']})
 # Exact A30 normalized row projections and original version mappings (3 independently authenticated Git blobs).
 for name,expected in [('a30_parent_intake.txt','58c732c814d21a3d1f6610f19df4b1882ee935a1'),('a30_original_parent_pins.txt','09ee53b6e4e52b003d2dc53d609191c3b8a81fba'),('a30_original_witness_pins.txt','663b22e6bf753b0b2ddcc7fa7951498bd64ef8fd')]:require(blob((bundle/name).read_bytes())==expected,'A30_EXACT:'+name)
 pr={i:(v,gr) for i,v,gr in [l.split('|') for l in (bundle/'a30_original_parent_pins.txt').read_text().splitlines()]};wp={(i,a):v for i,a,v in [l.split('|') for l in (bundle/'a30_original_witness_pins.txt').read_text().splitlines()]};require(len(pr)==33 and len(wp)==101,'A30_SCOPE')
 for line in (bundle/'a30_parent_intake.txt').read_text().splitlines():
  i,grade,ws,res,owner=line.split('|');require(pr[i]==(g.head[i],grade) and i not in before|new,'A30_PARENT_PIN:'+i);refs=[dict(A30,parent_id=i,original_parent_version=pr[i][0])];pp=[];ev=[]
  for w in ws.split(';'):
   a='ACTUAL-REL:R87:'+w;ev.append(witness(a,grade,refs,pp,wp[(i,a)]))
  add(i,grade,'CORRESPONDENCE:R87:G4_A30_FIRST_PASS:'+i,res,owner,'Original A30 source-grounded residual and existing evidence; current evidence descendants preserve exact original pins.',refs,pp,ev,'Exact normalized A30 source content and original source/evidence version pins. No new runtime execution, no literal CIC field replay.');counts['A30_'+grade]+=1
 # Selected B24 missing-route parent judgments remain separate even when differing from an A partial parent.
 for i,v,finding,res,ws in d['b24_selected']:
  require(g.head[i]==v,'B24_PARENT_PIN');refs=[dict(B24,parent_id=i,original_parent_version=v)];pp=[];ev=[witness('ACTUAL-REL:R87:'+w,'M',refs,pp) for w in ws];a='ACTUAL:'+N+'::NeighborEncounter.contribute';refs.append(source(a,'442–508,704,743–779'));pp.append((a,'inspected_actual_owner_surface',True));add(i,'M','CORRESPONDENCE:R87:G4_B24_FIRST_PASS:'+i,res,'Existing NEIGHBOR encounter/cultural realization and world settlement owners',finding,refs,pp,ev,'B24 selected three original missing-route parent judgments; original parent pin, original finding and residual, original witness identities, current native witness versions. Earlier broader partial judgment preserved; no new proof of universal absence.');counts['B24_M']+=1
 return {'families':len(d['families']),'focused_comparisons':len(seen),'counts':dict(counts),'exact_before_pins':len(d['expected_versions']),'A30_original_parent_pins':len(pr),'A30_original_witness_pins':len(wp),'A30_witness_descendant_bindings':repins,'existing_actual_relations_reused':len(reused),'previous_explicit_parents':len(before),'new_explicit_parents':len(new-before),'total_explicit_parents':len(new|before),'remaining_explicit_parents':612-len(new|before),'no_new_runtime_execution':True,'scope':'Higher-order source-bounded missing powers, A30 33 exact parent judgments, B24 three selected missing judgments; 84 other B24 parents held. No complete assessment, full CIC or global absence.'}
