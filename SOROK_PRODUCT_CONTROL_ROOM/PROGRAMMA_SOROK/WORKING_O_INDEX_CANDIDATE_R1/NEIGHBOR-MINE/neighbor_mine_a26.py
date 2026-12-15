"""A26 exact documentary intake and actual independent endings/rights.
Native graph only: reuse existing material/communication witnesses, separate adjacent boundary from proof.
"""
import json
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_cic_delta import reconstruct_literal
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
A26='7e0e92e559bc30d35e27b36f5bab444c18449e5c'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py';O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
P='R87:A26_RIGHTS_ENDINGS:';RR='ACTUAL-REL:'+P
REF={'cut':A26,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A26-20261203.json','blob':'8ef4aa996c74722a2fa530e4bedba9a1c8de9eb6','qualification':'Existing A26 scope; no new G4 grade or accreditation'}

def extend_cic(bundle,c,g):
 d=json.loads((bundle/'cic_delta_a26.json').read_text());require(d['observed_cut']==A26,'A26_CUT');rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
 for part in d['partitions']:
  oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';raw=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,_,seen=reconstruct_literal(raw,part,d)
  for x in current['criteria']:
   if not any(i==x['id'] for i,k in seen):continue
   i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before));require(all(k in x and x[k]==val for k,val in prev.items()),'A26_CIC_NOT_ADDITIVE:'+i)
   if prev==x:continue
   refs=[{'cut':A26,'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction; all previous source fields and native grades conserved'}]
   for suffix,k,val in rows:
    if oid+suffix!=x['id']:continue
    r=val['round'];rb,rn=rounds[r];refs.append({'cut':A26,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact original native field and round locator; no independent acceptance by intake.'});fields+=int(k not in prev)
   after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
 return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':A26,'manifest':d['observed_manifest'],'scope':d['scope']}

def n(s,r):return ('ACTUAL:'+N+'::'+s,r,True)
def a(p,s,r):return ('ACTUAL:'+O+p+'::'+s,r,True)
# Only newly registered causal conjunctions. Existing adjacent grant/communication evidence reused.
REL=[
 ('surrender_not_ending_history','ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS','R30 own controlled-site admission surrendered after departure, idempotent retry, public/foreign surrender and departure-while-present refused. Other admitted people remain. Reentry BLOCKED; independently surviving mail route, actual opened farewell, cold optional private rehearsal produces new possible REST end and actual REST versus WAIT. Earlier joint practice and actual material feeding conserved in both arms; private reconstitution does not restore permission.','Separate channels, not distinct sufficient legal grounds for same target/mode; no full relationship extinction, renewed admission, mortality or empirical affection/visitor closure.',[n('NeighborEncounter.surrender_entry_permission','scoped_permission_writer'),n('NeighborEncounter._destination_permitted','subsequent_entry_reader'),n('NeighborEncounter.contribute','departure_and_blocked_attempt'),n('NeighborEncounter.send_correspondence','separate_channel'),n('NeighborEncounter.independent_actor_beat','independent_actual_activity')],['test_neighbor_rupture_r30.py','ba66975e653ed32c678f2d80763c473939c5059a','39–130',['test_rupture_keeps_acquired_practice_and_can_form_new_private_end','test_public_and_foreign_access_not_surrenderable']]),
 ('dated_structural_authority','ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS','R16 same locally granted REPAIR with separately conditioned institutional position: thin/permitted performs .56→.80 stock -1; denied and conflicting position BLOCKED, conflicting evidence UNRESOLVED not known exclusion. Actor unchanged by contribution, subsequent controlled own INSPECT admits investment only performed arm; cold REPAIR vs WAIT. Temporal [10,11] grant early blocked, actual later allowed, after expiry blocked; old retry stays blocked and prefix unchanged.','A bounded conjunction of applicable rules and conflicting records, not general alternative sufficient route calculus, authority source accreditation, upstream PYAT, or arbitrary legal history. No private administrative reasons visible to actor.',[n('NeighborEncounter.contribute','qualified_actual_writer'),a('material_conjunction.py','_predicate','dated_evidence_reader'),a('material_conjunction.py','evaluate_material_conjunction','structural_gate'),a('material_objects.py','repair_artifact','material_settlement'),n('NeighborEncounter.independent_actor_beat','later_actor_owned_activity')],['test_neighbor_historical_conditioning_r16.py','e162832fa46e3d18dba6ac912ce41ab42a35bb3c','12–123',['test_same_psychology_consumes_material_difference_not_upstream_identity','test_dated_authority_changes_actual_permission_without_rewriting_history']]),
 ('withdrawal_does_not_erase_independent_care','ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS','R36 actual pending pledge withdrawal before due clock preserves independent care through due boundary, child actual undergone care periods, no fabricated memories or visitor fulfillment. Return and new pledge have new identity, prior historical periods and withdrawn old row intact. Fulfilled and elapsed commitments refuse retroactive withdrawal; their exact different terminal statuses survive later WAIT.','Not permanent cessation or all obligations; no new actual human moral or account authority, no inferred gratitude or culpability. Existing distinct R36 notice/memory-to-EAT witness is not duplicated.',[n('NeighborEncounter.contribute','authored_withdrawal_or_new_pledge'),n('NeighborEncounter.own_food_commitments','owned_commitment_reader'),a('runtime.py','ConstitutiveRuntime.background','independent_elapsed_life')],['test_neighbor_withdrawal_r36.py','c3d11fd1eff8f35c1bd688abb23104f5ee8ea0e5','105–154',['test_withdrawal_cannot_erase_cost_or_fulfill_old_promise','test_exclusive_deadline_and_fulfillment_irreversible']]),
 ('living_limits_not_cessation','ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY','organism.eligible checks finite bounded distinct bodily variables, motor/language readiness, fatigue, pain and illness; REST/WAIT etc have different gates. apply_body debits elapsed nutrition/rest/comfort, applies performed effects and clamps distinct values. mature has a separate historical age/motor exercise floor. These functions do not adjudicate cessation of organized living processes.','No executed mortality court, irreversible organism cessation, surviving independent history or death-to-material relation established. Local gate absence of mortality semantics is not universal absence in whole codebase or medical science.',[a('organism.py','eligible','bodily_gate'),a('organism.py','apply_body','functional_regulation'),a('organism.py','mature','maturation')],None)]

EXIST={'material':'ACTUAL-REL:R87:VISITOR:material_grant_not_presence','mail':'ACTUAL-REL:R87:A25_CORRESPONDENCE:send_delivery_opening','commons':'ACTUAL-REL:R87:B07:counterstock_and_collective_rule','stock':'ACTUAL-REL:R87:OTHER:explicit_stock_bearer','notice':'ACTUAL-REL:R87:A25_CORRESPONDENCE:withdrawal_distinct_from_received_notice'}

def extend_rights(bundle,g):
 data=json.loads((bundle/'rights_endings_spec_pins.json').read_text());require(data['base_manifest']=='8c98a2279fe9fa131e99c18c60d3c4eb642f2c5cfa3eb569be71019eaa370105','A26_PIN_BASE');locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};versions={v[0]:v for v in g.versions};
 require(all(g.head.get(i)==v for i,v in data['all_expected_versions'].items()),'A26_EXACT_VERSION_PINS')
 ids=dict(EXIST)
 for tag,grade,desc,rem,parts,test in REL:
  identity=RR+tag;require(identity not in g.objects and all(i in g.head for i,_,_ in parts),'A26_ACTUAL_ENDPOINT')
  refs=[REF]
  paths=sorted({i.split('::')[0][7:] for i,_,_ in parts})
  for path in paths:
   src=(bundle/'actual_source'/path).read_bytes();require(blob(src)==locked[path],'A26_SOURCE_LOCK:'+path);refs.append({'cut':CUT,'path':path,'blob':locked[path]})
  if test:
   fn,b,l,names=test;refs.append({'cut':CUT,'path':'SEAM/NEIGHBORMULCH/tests/'+fn,'blob':b,'lines':l,'named_tests':names,'raw_job':141044881539,'qualification':'Exact R87 source and named historical PASS read. No new runtime execution.'})
  else:refs.append({'qualification':'Direct source inspection only; no actual cessation execution.'})
  refs.extend({'projected_version':g.head[i]} for i,_,_ in parts)
  g.add(identity,'relation',{'operative_form':desc,'remaining':rem,'actual_cut':CUT,'no_parent_grade_inheritance':True},grade,refs,'actual_rights_and_endings',parts);ids[tag]=identity
 comps={};reqs=[];reused=[];leaf=parents=0
 current_comparisons={x[0] for x in g.versions if x[3]=='required_actual_correspondence' and g.head.get(x[1])==x[0]};compared={x[2] for x in g.members if x[0] in current_comparisons}
 for i,v,witnesses,partial,residual in data['cases']:
  require(g.head[i]==v,'A26_SPEC_PIN:'+i);k=g.objects[i];require(k in ('source_constituent','source_requirement'),'A26_SPEC_KIND');q=json.loads(versions[v][5]);stmt=q.get('statement',q.get('proposition',q.get('requirement')));require(isinstance(stmt,str) and stmt,'A26_NATIVE_STATEMENT')
  aid=[ids[t] for t in witnesses];parts=[]
  # Distinct source requirement comparison is independent of leaf fulfillment.
  refs=[REF,{'projected_version':v}]
  if k=='source_constituent':
   leaf+=1;parts.append((i,'specified_constituent',True));ex=[j for j,kk in g.objects.items() if kk=='required_relation' and j.endswith(':'+i)];require(len(ex)<=1,'A26_REQ_AMBIGUITY:'+i)
   if ex:
    req=ex[0];prev=next(x for x in g.versions if x[0]==g.head[req]);require(json.loads(prev[5])['native_statement']==stmt,'A26_REQ_REUSE:'+i);reused.append(req)
   else:
    req='REQUIRED-REL:'+P+i;parent=i.split('.')[0];require(parent in g.head,'A26_PARENT');g.add(req,'required_relation',{'native_constituent':i,'native_statement':stmt,'qualification':'Exact effective requirement; not fulfillment'},'DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION',[REF,{'projected_version':v}],'specified_causal_relation',[(parent,'specified_parent',True),(i,'specified_native_constituent',True)]);reqs.append(req)
   parts.append((req,'required_relation',True));refs.append({'projected_version':g.head[req]})
  else:parents+=1;parts.append((i,'specified_requirement',True))
  # Avoid adding another direct comparison where current actual correspondence already exists.
  require(i not in compared,'A26_COMPARISON_ALREADY_PRESENT:'+i)
  cid='CORRESPONDENCE:'+P+i;comps[i]=cid;g.add(cid,'comparison',{'judgment':'PARTIAL_BOUNDED_CORRESPONDENCE' if partial else 'UNASSESSED_AT_REQUIRED_SCOPE_ADJACENT_BOUNDARY_ONLY','native_statement':stmt,'remaining':residual,'actual_cut':CUT,'no_parent_grade_inheritance':True},'A26_SOURCE_AND_EXISTING_EXECUTION_PROPOSED_CORRESPONDENCE',refs+[{'projected_version':g.head[j]} for j in aid],'required_actual_correspondence',parts+[(j,'actual_relation_witness' if partial else 'adjacent_non_equivalent_source_boundary',True) for j in aid])
 for tag,leaves,rem in data['residuals']:
  pp=[(comps[i],'correspondence_basis',True) for i in leaves];g.add('TRANSFORMATION:'+P+tag,'transformation',{'remaining':rem,'owner':'Existing CO/NEIGHBOR and G4 constitutive assessment','receiving':'NOT_COMPETENTLY_RECEIVED','mulch_nomination':'Bounded source-qualified residual, not engineering authority'},'A26_PROPOSED_CONSTRUCTION_RESIDUAL',[REF]+[{'projected_version':g.head[j]} for j,_,_ in pp],'derived_remaining_transformation',pp)
 return {'actual_relations':len(REL),'named_remote':sum(x[-1] is not None for x in REL),'source_boundary':sum(x[-1] is None for x in REL),'existing_witnesses_reused':len(EXIST),'leaf_comparisons':leaf,'parent_comparisons':parents,'partial':sum(x[3] for x in data['cases']),'unassessed':sum(not x[3] for x in data['cases']),'new_required':len(reqs),'reused_required':len(reused),'transformations':len(data['residuals']),'qualification':'Exact named historical sourcefree execution and separate source-only mortality boundary; no fresh runtime run or whole criterion acceptance.'}
