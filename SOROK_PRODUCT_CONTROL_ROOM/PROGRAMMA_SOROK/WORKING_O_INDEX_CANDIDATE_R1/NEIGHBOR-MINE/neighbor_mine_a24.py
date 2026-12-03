"""A24 native human-contribution/agency comparison; reuse prior material and owner witnesses."""
import json
from neighbor_mine import require,sha,GIT_ROOT
from neighbor_mine_cic_delta import reconstruct_literal
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
A24='f1ce93c8676423450406365181340e5f736ed67d'
PREFIX='R87:A24_HUMAN:'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py'
O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/'
R='ACTUAL-REL:R87:'
PINS={
'CO-A:CO-A-R133.C01':'2cda79ddb041a18d5c7b2bde73fb89c5c121fcec11f0a90e52a4d75e8a7a49da',
'CO-A:CO-A-R133.C03':'66b1a2ee268517a1f10491a950ef51373583123a94ea89acc234c039d89e9b12',
'CO-A:CO-A-R133.C04':'1e61b9382076dd220b2b23baa806057785f3799c2842441d5e7ff6c336454a44',
'CO-B:B-CO-R169.01':'5dd7caeea2a44304e83ec54c0460bdbcf215ed97331c659311f640ad01f7f5a2',
'CO-B:B-CO-R169.03':'b135c99ad7870fb5d484bdfc47e67351cfe1706ca21cfea57590a2c9f3ac286c',
'CO-B:B-CO-R171.03':'9dc442e4c0088f0d4a6a1988451cea8e1e81a31b65f905fcbee795d6828cbe63',
'NEIGHBOR-A:NEI-A-R030.C01':'ce035065a571ae850069142fc8a3e45db609a0fa91fd6f8d6bb1ca85501c2783',
'NEIGHBOR-A:NEI-A-R030.C02':'a09be0723d305cf097e1d858116b928a24ac38169cd3a7a788bd68a0cfd9fc91',
'NEIGHBOR-A:NEI-A-R030.C03':'0abdcbe8e2c481f39db8533738e7436b4bf1c4213f62fcd354e85a7d71df051c',
'NEIGHBOR-A:NEI-A-R030.C04':'36ebd72f5d66074977428009feedc9f66accd4dd79a566bd499512d0bf7a7b8a',
'NEIGHBOR-A:NEI-A-R030.C05':'0e247f14c3da048b3eee6de41b745eccb13d1afeb311ac184f7dceaa62992ebf',
'NEIGHBOR-B:NB-R036.C1':'1c671015cf6f8e35df2df5440fa6255e80fdda391bfea0c766526e98ef154a13',
'NEIGHBOR-B:NB-R036.C2':'ae34feb12f9fb9fa5a01dd0d50aa08bd2b6ae1a6eeec6446632185049b985ed9',
'NEIGHBOR-B:NB-R036.C3':'723f40d40f3cc61255e4b46d4880abab3013e470334012a3e1c4aabdf32da0d0',
'NEIGHBOR-B:NB-R036.C4':'95bea0d5fbb0403cfe1634cb837a5616d484b0368bef8b2273a99cc8e9ca1b96',
'NEIGHBOR-B:NB-R036.C5':'718ecc2047339c511c0399ca195ac4f821cdf3980139bd2d0f2006c25b70f010',
'NEIGHBOR-B:NB-R036.C6':'2e61d795ff6587c699b310eb3510e879a7b23b1d28102f12c0e143544120c924',
'NEIGHBOR-B:NB-R017.C6':'6b811d6cd5ad5f3f3adeda2657fe509fd83b4e230f29d3afde2d541cd6c586f8',
'NEIGHBOR-B:NB-R018.C1':'508f1e77c92ac3d553a5b6fab9ee2ff79f69fb3bec542e48816eb8abc843c5be'}
A24REF={'cut':A24,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/CIC-INTEGRATIVE-CONSTITUTIVE-REALIZATION-A24-20261202.json','blob':'b7405714453e1b8baa5cfe2b009c822ae8c49e63','qualification':'Existing G4 qualified source/owner correspondence; not new authority'}

def extend_cic(bundle,c,g):
 d=json.loads((bundle/'cic_delta_a24.json').read_text());require(d['observed_cut']==A24,'A24_CUT');rounds={r:(b,n) for r,b,n in d['rounds']};adv=[];fields=0
 for part in d['partitions']:
  oid,old,new,n,rows=part;rel='CIC_PARTITIONS/obligations/'+oid+'.json';base=c.execute('select raw from source_file where path=?',(rel,)).fetchone()[0];current,raw,seen=reconstruct_literal(base,part,d)
  for x in current['criteria']:
   if not any(i==x['id'] for i,k in seen):continue
   i='CIC:'+x['id'];before=g.head[i];prev=json.loads(next(v[5] for v in g.versions if v[0]==before));require(all(k in x and x[k]==val for k,val in prev.items()),'A24_CIC_NOT_ADDITIVE:'+i)
   if prev==x:continue
   refs=[{'cut':A24,'path':GIT_ROOT+rel,'blob':new,'selector':x['id']},{'projected_version':before,'base_blob':old,'qualification':'Exact additive reconstruction, original grade and ancestor conserved'}]
   for suffix,k,val in rows:
    if oid+suffix!=x['id']:continue
    r=val['round'];rb,rn=rounds[r];refs.append({'cut':A24,'path':GIT_ROOT+'CIC_PARTITIONS/refinement_rounds/'+r+'.json','blob':rb,'bytes':rn,'field':k,'qualification':'Exact native field and round locator; no independent acceptance by intake.'})
    if k not in prev:fields+=1
   after=g.add(i,'source_criterion',x,'NATIVE_CRITERION_TARGETED_LIVE_ADDITIVE_RECONSTRUCTION',refs);adv.append([i,before,after])
 return {'partitions':len(d['partitions']),'new_fields':fields,'advanced_heads':adv,'cut':A24,'manifest':d['observed_manifest'],'scope':d['scope']}

def extend_human(bundle,g):
 versions={v[0]:v for v in g.versions};require(all(g.head.get(i)==v for i,v in PINS.items()),'A24_NATIVE_REQUIRED_PINS')
 locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']}
 require(locked[N]=='cf9063ca7ab501f1ccb9adf38063f873e201ed89','A24_NEIGHBOR_SOURCE')
 def endpoint(p,s,role):return ('ACTUAL:'+p+'::'+s,role,True)
 def newrel(s,description,remaining,parts,refs,grade):
  i=R+'A24_HUMAN:'+s;require(all(j in g.head for j,_,_ in parts),'A24_ACTUAL_ENDPOINT');g.add(i,'relation',{'operative_form':description,'remaining':remaining,'actual_cut':CUT,'adequacy':grade,'no_parent_grade_inheritance':True},grade,[A24REF]+refs+[{'projected_version':g.head[j]} for j,_,_ in parts],'actual_human_contribution_boundary',parts);return i
 bound=newrel('explicit_contribution_between_events','Typed contribute checks operation/arguments and request identity; authored SAY is one operation, current_occasion checks performed user event and rejects non-actor suffix. A new contribution interrupts the old occasion between committed events, not within an utterance. Actual actor initiative/selection and finite MII exposure remain independently owned.','No general broad-command decomposition, learned compression, performed speech prefix or within-utterance concurrency established at inspected path.',[endpoint(N,'NeighborEncounter.contribute','authored_operation'),endpoint(N,'NeighborEncounter.continue_present_life_until','continuation_reader'),endpoint(N,'NeighborEncounter.continue_present_life_until.current_occasion','actual_suffix_guard'),endpoint(N,'NeighborEncounter.independent_actor_beat','independent_writer'),(R+'OWNER_WITNESS:present_bounded_no_replay','prior_actual_bounded_witness',True)],[{'cut':CUT,'path':N,'blob':locked[N],'lines':'442–490,828–883,1165–1258'},{'cut':CUT,'path':'SEAM/NEIGHBORMULCH/tests/test_neighbor_live_interrupt_r2.py','blob':'eeb36bf8bc56a8bca5d6ca45732daba9f2c13e07','raw_job':141044881539,'tests':['test_actual_user_arrival_and_an_uncommanded_actor_event_in_one_world','test_visitor_absence_cannot_create_spurious_shared_scene']}],'ACTUAL_SOURCE_INSPECTED_WITH_ADJACENT_EXECUTION_BOUNDARY')
 a=O+'um_sorok_organism/activity.py';rt=O+'um_sorok_organism/runtime.py'
 reorg=newrel('same_project_reorganization_then_fresh_offer','R23 actual repeated offer history and optional independently admitted dependency reorganization retains project identity/origin/history, adds SIGNAL alongside EAT; cold fresh invitation SIGNAL versus WAIT. Fresh separately authored exact human offer and selected SIGNAL lead to actual debit 2→1 only in reorganized arm; generic offer does not convert invitation into acceptance. Distinct from prior VISITOR conditional assistance as same-project reorganization.', 'Actor-owned project change is not human-side broad-task compression or a learned division of human practical agency. No real human cognition or consent inferred.',[endpoint(N,'NeighborEncounter.contribute','fresh_independent_human_offer'),endpoint(N,'NeighborEncounter.independent_actor_beat','actual_actor_writer'),endpoint(a,'possible_dependency_project_reorganizations','historically_qualified_offer'),(R+'VISITOR:conditional_assistance_afterlife','prior_distinct_joint_practice',True),(R+'VISITOR:offered_food_not_transfer','prior_material_receipt_boundary',True)],[{'cut':CUT,'path':a,'blob':locked[a],'lines':'550 onward'},{'cut':CUT,'path':rt,'blob':locked[rt],'lines':'1464–1465'},{'cut':CUT,'path':'SEAM/NEIGHBORMULCH/tests/test_neighbor_human_project_reconstitution_r23.py','blob':'9a1259f455e5a8da795911187f9559d1db472761','lines':'75–156','raw_job':141044881539,'tests':['test_human_history_reorganizes_same_project_and_cold_fresh_cooperation','test_current_offer_does_not_convert_project_invitation_into_acceptance']}],'ACTUAL_NAMED_REMOTE_EXECUTION_WITNESS')
 material=R+'VISITOR:material_grant_not_presence';counter=R+'OWNER_WITNESS:counteroffer_actual_assent'
 # Exact inherited direct comparisons conserved; do not manufacture another equivalent row.
 old={i:'CORRESPONDENCE:R87:OWNER_WITNESS:'+i for i in ('CO-A:CO-A-R133.C04','CO-B:B-CO-R169.03','NEIGHBOR-B:NB-R036.C5')}
 cases={
 'CO-A:CO-A-R133.C01':(material,True,'Actual typed attempt, grant, material result and actor receipt distinct; generic intent/method/attribution relation unassessed.'),
 'CO-A:CO-A-R133.C03':(bound,False,'One tick and between-event interruption are not concurrent duration or performed speech prefix.'),
 'CO-B:B-CO-R169.01':(bound,False,'Actual duration/concurrency and within-act interruption remain unassessed.'),
 'CO-B:B-CO-R171.03':(reorg,False,'Fresh independent offer is not broad intellectual/expressive faculty, humor, argument or native explanation.'),
 'NEIGHBOR-A:NEI-A-R030.C01':(reorg,False,'Acquired actor coactivity is not human low-salience procedural delegation.'),
 'NEIGHBOR-A:NEI-A-R030.C02':(bound,False,'Explicit authored operation guard is not history-sensitive compression conserving moral/expressive/labor choices.'),
 'NEIGHBOR-A:NEI-A-R030.C03':(material,True,'Actual grant/stock and settled material operation distinguish method and consequence; broad task procedure and competing burden remain.'),
 'NEIGHBOR-A:NEI-A-R030.C04':(counter,True,'Specific fresh actual counteroffer assent is a bounded consequential choice; generic task forks, scarce material and allergy unassessed.'),
 'NEIGHBOR-A:NEI-A-R030.C05':(bound,False,'Owner/operation refusal is not a qualified human clarification or conservative action at an ambiguous consequential alternative.'),
 'NEIGHBOR-B:NB-R036.C1':(bound,False,'Typed operation is not broad-task opening.'),
 'NEIGHBOR-B:NB-R036.C2':(reorg,False,'Actor-owned reorganization not learned human routine or established plan compression.'),
 'NEIGHBOR-B:NB-R036.C3':(reorg,False,'Distinct human/actor contributions do not demonstrate historically learned division licensing broad-task procedure.'),
 'NEIGHBOR-B:NB-R036.C4':(bound,False,'Authored-operation safeguard is not proof of preservation of moral, expressive or disputed labor choices during compression.'),
 'NEIGHBOR-B:NB-R036.C6':(reorg,False,'Established plan licensing procedural compression not demonstrated by same-project actor reorganization.'),
 'NEIGHBOR-B:NB-R017.C6':(material,True,'Performed grant-qualified material action and denied no-debit distinct; genuine ignored/interrupted purpose and all contribution domains remain.'),
 'NEIGHBOR-B:NB-R018.C1':(bound,False,'Explicit text is actual authored medium input, not proof of actual human intellectual faculty or wider medium-native enactment.')}
 require(set(cases)|set(old)==set(PINS) and not set(cases)&set(old),'A24_CASE_CONSERVATION');comps=dict(old);newreq=reuse=0
 for i in old:require(old[i] in g.head,'A24_PRIOR_COMPARISON_MISSING')
 for i,(aid,partial,residual) in cases.items():
  v=g.head[i];x=json.loads(versions[v][5]);stmt=x.get('statement',x.get('proposition',x.get('requirement')));require(isinstance(stmt,str) and stmt,'A24_REQUIREMENT_STATEMENT')
  exist=[j for j,k in g.objects.items() if k=='required_relation' and j.endswith(':'+i)];require(len(exist)<=1,'A24_REQUIRED_AMBIGUITY');req=exist[0] if exist else 'REQUIRED-REL:'+PREFIX+i
  if exist:require(json.loads(next(vv[5] for vv in g.versions if vv[0]==g.head[req]))['native_statement']==stmt,'A24_REQUIRED_MEANING');reuse+=1
  else:g.add(req,'required_relation',{'native_constituent':i,'native_statement':stmt,'qualification':'Exact native requirement, not fulfillment'},'DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION',[A24REF,{'projected_version':v}],'specified_causal_relation',[(i.rsplit('.',1)[0],'specified_parent',True),(i,'specified_native_constituent',True)]);newreq+=1
  cid='CORRESPONDENCE:'+PREFIX+i;comps[i]=cid;g.add(cid,'comparison',{'judgment':'PARTIAL_BOUNDED_NAMED_REMOTE_WITNESS' if partial else 'UNASSESSED_AT_REQUIRED_SCOPE_NEARBY_EXECUTION_ONLY','remaining':residual,'actual_cut':CUT,'no_parent_grade_inheritance':True},'A24_SOURCE_AND_EXISTING_EXECUTION_PROPOSED_CORRESPONDENCE',[A24REF]+[{'projected_version':g.head[j]} for j in (i,req,aid)],'required_actual_correspondence',[(i,'specified_constituent',True),(req,'required_relation',True),(aid,'bounded_actual_witness' if partial else 'adjacent_not_equivalent_witness',True)])
 for tag,leaves,remaining in [('human_task_causal_hinge',[i for i in comps if 'R030' in i or 'R036' in i or 'R133.C04' in i or 'R169.03' in i],'Match broad intent, learned routine, actual separately established plan, unfamiliar ambiguity and new material fork. Independent human choice, method, cost, no inferred moral stance; actual settle and cold afterlife. Consult targeted existing P4/P5/MII consumers before general absence judgment.'),('performed_prefix_and_native_faculty',[i for i in comps if 'R030' not in i and 'R036' not in i and 'R133.C04' not in i and 'R169.03' not in i],'Actual duration/concurrency and interrupted performed prefix; only actually performed part is sign. Distinguish authored content, real native skill, actual material success/failure and independent uptake. Preserve bounded existing grants and same-project reorganization.')]:
  parts=[(comps[i],'correspondence_basis',True) for i in leaves];g.add('TRANSFORMATION:'+PREFIX+tag,'transformation',{'remaining':remaining,'owner':'Existing CO/NEIGHBOR human contribution, MII and runtime owners; G4 constitutive assessment','receiving':'NOT_COMPETENTLY_RECEIVED','mulch_nomination':'Exact source-qualified residual, not authority to engineer'},'A24_PROPOSED_CONSTRUCTION_RESIDUAL',[A24REF]+[{'projected_version':g.head[j]} for j,_,_ in parts],'derived_remaining_transformation',parts)
 return {'actual_relations':2,'historic_remote_new':1,'source_boundary':1,'leaf_comparisons':len(cases),'partial':sum(v[1] for v in cases.values()),'unassessed':sum(not v[1] for v in cases.values()),'prior_comparisons_reused':old,'new_required':newreq,'reused_required':reuse,'transformations':2,'qualification':'No new runtime execution; reuse exact R23 and R2 source/raw job witness and prior owner paths.'}
