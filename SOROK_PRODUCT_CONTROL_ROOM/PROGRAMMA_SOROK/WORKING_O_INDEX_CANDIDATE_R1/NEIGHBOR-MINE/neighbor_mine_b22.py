"""Exact B22 documentary intake.
Native graph only: reuse existing material/communication witnesses, separate adjacent boundary from proof.
"""
import json
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_cic_delta import reconstruct_literal
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
B22='f50eeaf62795e176beeb81de45765115c22eb8a8'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py';O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
P='R87:B22_SPEAKABILITY:';RR='ACTUAL-REL:'+P
REF={'cut':B22,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-G4-B-ADVERSARIAL-20261203-B22.json','blob':'b5dfe08cb007c90b6665c232ebf63262ddf517ac','qualification':'Existing B22 scope; no new G4 grade or accreditation'}

def extend_cic(bundle,c,g):
 d=json.loads((bundle/'cic_delta_b22.json').read_text());require(d['observed_cut']==B22,'B22_CUT');rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
 for part in d['partitions']:
  oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';raw=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,_,seen=reconstruct_literal(raw,part,d)
  for x in current['criteria']:
   if not any(i==x['id'] for i,k in seen):continue
   i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before));require(all(k in x and x[k]==val for k,val in prev.items()),'B22_CIC_NOT_ADDITIVE:'+i)
   if prev==x:continue
   refs=[{'cut':B22,'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction; all previous source fields and native grades conserved'}]
   for suffix,k,val in rows:
    if oid+suffix!=x['id']:continue
    r=val.get('round','CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A23-20261202');rb,rn=rounds[r];refs.append({'cut':B22,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact original native field and round locator; no independent acceptance by intake.'});fields+=int(k not in prev)
   after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
 return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':B22,'manifest':d['observed_manifest'],'scope':d['scope']}


def n(s,r):return ('ACTUAL:'+N+'::'+s,r,True)
def a(p,s,r):return ('ACTUAL:'+O+p+'::'+s,r,True)
REL=[('undertaking_optional_private_afterlife','Actual identical authored PLEDGE_OFFER leaves actor unchanged. Selected undertaking ORIENT vs generic ORIENT yields exact receipt/memory vs none. Cold absence through deadline expires pledge without transfer in both arms. Optional rehearsal/possible end, later REST vs WAIT. Public surface excludes undertaking receipt, private rehearsal and proposed end.','This is recipient qualification of a human act, not actor-originated selective disclosure, comprehension or fulfillment. No duty to recall, confess, accept or transform.',[n('NeighborEncounter.contribute','authored_performed_undertaking'),a('attention_field.py','offer_undertaking_attention','eligible_local_sign'),a('attention_field.py','received_undertaking_attention','actual_selected_receipt'),a('reflective_regulation.py','offer_private_rehearsals','later_eligible_rehearsal'),a('reflective_regulation.py','perform_private_rehearsal','actual_private_activity'),n('NeighborEncounter.continue_absent_life_until','independent_elapsed_life'),n('NeighborEncounter.own_food_commitments','separate_objective_deadline'),n('NeighborEncounter.private_surface','finite_human_surface')],'test_identical_human_undertaking_differential_private_afterlife','15–112'),('vocal_manner_not_disclosed_meaning','R26 actual duty project REST and disappointed appraisal -> optional activity affect -> actual repeated SPEAK -> optional HALTING expressive acquisition. Cold performed SPEAK in three learn/audible arms: HALTING cue when learned; audible surface brief pauses vs ordinary sound; blocked hearing yields no auditory sign. Speaker identity NOT_ESTABLISHED and lexical content NOT_CAPTURED_OR_RECONSTRUCTED; private unease/expressive_practice absent, expression packet excludes selected analytic course affects.','Finite named projection boundary, not all private data leakage impossible; cadence is not a confession or privately comprehended meaning, lack of audible sign does not mean lack of actual act.',[a('expectation_afterlife.py','realized_vocal_cadence','historically_acquired_vocal_manner'),a('runtime.py','ConstitutiveRuntime.step','actual_attempt_and_projection'),n('NeighborEncounter.private_surface','bounded_observer_access'),a('world.py','visible_vocal_visitors','actual_observer_geometry')],'test_acquired_physical_vocal_manner_not_private_meaning_on_human_surface','115–190')]
EXIST={'own':'ACTUAL-REL:R87:own_vocal_evidence','affect':'ACTUAL-REL:R87:optional_affective_afterlife','audible':'ACTUAL-REL:R87:B14:audible_access_not_focal_receipt','joined':'ACTUAL-REL:R87:B14:joined_material_and_focal_afterlife','self':'ACTUAL-REL:R87:B19:operative_self_account'}

def extend_speakability(bundle,g):
 d=json.loads((bundle/'b22_speakability_pins.json').read_text());require(d['base_manifest']=='34ab6bc2a1520905250fa3c7ec947dd526538df62d6bf243cc74f2757f68fe3c','B22_PIN_BASE');require(all(g.head.get(i)==v for i,v in d['all_expected_versions'].items()),'B22_VERSION_PINS')
 locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};versions={v[0]:v for v in g.versions};ids=dict(EXIST)
 for tag,desc,remaining,parts,test,lines in REL:
  identity=RR+tag;require(identity not in g.objects and all(i in g.head for i,_,_ in parts),'B22_ACTUAL_ENDPOINT');refs=[REF]
  for path in sorted({i.split('::')[0][7:] for i,_,_ in parts}):
   src=(bundle/'actual_source'/path).read_bytes();require(blob(src)==locked[path],'B22_SOURCE_LOCK:'+path);refs.append({'cut':CUT,'path':path,'blob':locked[path]})
  refs.append({'cut':CUT,'path':'SEAM/NEIGHBORMULCH/tests/test_neighbor_private_reception_r26.py','blob':'f99fb3d6e942f42682a710c08ef585fdeafd481b','lines':lines,'named_test':test,'raw_job':141044881539,'qualification':'Exact raw job PASS and test body inspected; no fresh runtime execution.'})
  g.add(identity,'relation',{'operative_form':desc,'remaining':remaining,'actual_cut':CUT,'no_parent_grade_inheritance':True},'ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS',refs+[{'projected_version':g.head[i]} for i,_,_ in parts],'actual_private_reception_and_limited_tip',parts);ids[tag]=identity
 current={v[0] for v in g.versions if v[3]=='required_actual_correspondence' and g.head.get(v[1])==v[0]};compared={x[2] for x in g.members if x[0] in current and x[5] in ('specified_requirement','specified_constituent')}
 comps={};reused=[];reqs=[];leaf=parents=0
 for row in d['cases']:
  i,v,tags,judgment,remaining=row;require(g.head[i]==v and i not in compared,'B22_COMPARISON_EXPECTED_BEFORE:'+i);k=g.objects[i];q=json.loads(versions[v][5]);stmt=q.get('statement',q.get('proposition',q.get('requirement')));require(isinstance(stmt,str) and stmt,'B22_NATIVE_STATEMENT:'+i)
  refs=[REF,{'projected_version':v}];parts=[];aid=[ids[t] for t in tags]
  if k=='source_constituent':
   leaf+=1;parts.append((i,'specified_constituent',True));ex=[j for j,kk in g.objects.items() if kk=='required_relation' and j.endswith(':'+i)];require(len(ex)<=1,'B22_REQ_AMBIGUITY:'+i)
   if ex:
    req=ex[0];require(json.loads(versions[g.head[req]][5])['native_statement']==stmt,'B22_REQ_REUSE:'+i);reused.append(req)
   else:
    req='REQUIRED-REL:'+P+i;parent=d['parents'][i];require(parent in g.head,'B22_PARENT');g.add(req,'required_relation',{'native_constituent':i,'native_statement':stmt,'qualification':'Exact effective requirement; no fulfillment or policy receiving claim'},'DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION',[REF,{'projected_version':v}],'specified_causal_relation',[(parent,'specified_parent',True),(i,'specified_native_constituent',True)]);reqs.append(req)
   parts.append((req,'required_relation',True));refs.append({'projected_version':g.head[req]})
  else:require(k=='source_requirement','B22_SPEC_KIND');parents+=1;parts.append((i,'specified_requirement',True))
  cid='CORRESPONDENCE:'+P+i;comps[i]=cid;g.add(cid,'comparison',{'judgment':judgment,'native_statement':stmt,'remaining':remaining,'actual_cut':CUT,'no_parent_grade_inheritance':True,'scope':'B22 actual-source contrast or explicit unresolved native scope, not whole criterion acceptance'},'B22_SOURCE_AND_EXISTING_EXECUTION_PROPOSED_CORRESPONDENCE',refs+[{'projected_version':g.head[j]} for j in aid],'required_actual_correspondence',parts+[(j,'actual_relation_witness' if judgment=='PARTIAL_BOUNDED_CORRESPONDENCE' else 'adjacent_non_equivalent_source_boundary',True) for j in aid])
 for tag,leaves,remaining,owner in d['residuals']:
  pp=[(comps[i],'correspondence_basis',True) for i in leaves];g.add('TRANSFORMATION:'+P+tag,'transformation',{'remaining':remaining,'owner':owner,'receiving':'NOT_COMPETENTLY_RECEIVED','mulch_nomination':'Bounded source-qualified residual, no engineering authority'},'B22_PROPOSED_CONSTRUCTION_RESIDUAL',[REF]+[{'projected_version':g.head[j]} for j,_,_ in pp],'derived_remaining_transformation',pp)
 return {'actual_relations':len(REL),'existing_witnesses_reused':len(EXIST),'leaf_comparisons':leaf,'parent_comparisons':parents,'partial':sum(x[3]=='PARTIAL_BOUNDED_CORRESPONDENCE' for x in d['cases']),'unassessed_runtime':sum(x[3]=='UNASSESSED_AT_REQUIRED_SCOPE_ADJACENT_BOUNDARY_ONLY' for x in d['cases']),'unassessed_product_policy':sum(x[3]=='UNASSESSED_PRODUCT_POLICY_OWNER_SCOPE' for x in d['cases']),'new_required':len(reqs),'reused_required':len(reused),'transformations':len(d['residuals']),'qualification':'Existing named R87 sourcefree execution, no new runtime execution or capability admission. Product policy is not a demonstrated organism relation.'}
