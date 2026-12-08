#!/usr/bin/env python3
"""Incremental read-only NAHAG R2. R1 is a conserved source slice, not a priority list."""
import argparse,ast,collections,json,pathlib,sqlite3,zipfile
from build_composition import build as build_r1, pin, parts, H, G, P, BASE, H48, need, decode
# Each group is a candidate functional view of actual native capital. No new runtime owner.
# Memberships are selective, non-exclusive and expressly not completeness claims.
GROUPS={
 'EMBODIED_LIFE':('Embodied living, need and changing capacity',
 ['ORDINARY_SCOPE:body','MINE_B26:nutrition_and_actual_food','MINE_B26:actual_rest_not_reserve','MINE_B26:pain_illness_history','MINE_B26:experienced_vitality_not_metabolic','REPRO:embodied_history_scope'],
 ['organism.py::apply_body','organism.py::eligible','ordinary_life.py::passage'],
 ['ORDINARY_SCOPE:body','REPRO:entry_body_guard','B07:feeding_materially_reproduces_power'],
 'Bodily state, personally felt significance and capacity are distinct; ordinary positive vitality and differentiated bodily life remain more than resource restoration.'),
 'REPRODUCTION':('Livelihood, care, home and independently distributed reproduction',
 ['B18:material_life','B10:sustaining_work_and_released_time','REPRO:material_child_receipt','REPRO:plural_care_and_other_independence','WAGE:time_care_displacement','B22:material_relief','MINE_B28:actual_family_not_inferred_relationship'],
 ['household_reproduction.py::settle_household_boundary','household_reproduction.py::settle_household_action','dependent_care.py::settle_care_arrangement','ordinary_mobility.py::settle_dependent_mobility'],
 ['REPRO:rest_to_other_care','B51:self_provision_and_care_division','REPRO:plural_personal_care'],
 'Distinct provision, actual recipient, bodily effect, time and reciprocal interests; not merely coercion or household optimization.'),
 'PRACTICAL_POWER':('Practical exercise, skill and productive capacity',
 ['PRACTICAL_ECONOMY:capacity','PRACTICAL_ECONOMY:effort','MINE_B26:acquired_effort_and_repertoire','MINE_B34:technical_facility_and_changed_terrain','WAGE:skill_appropriation','MINE_B30:reusable_organization_not_token_economy'],
 ['practical_powers.py::retain_exercised_power','practical_powers.py::active_repair_technique','practical_powers.py::situated_exercised_repertoire','historical_routine_reorganization.py::available_methods'],
 ['B46:retained_practical_efficacy_without_episodic_access','PRACTICAL_ECONOMY:capacity','B34:joint_practical_power_and_expressive_afterlife'],
 'Repeated exercise, acquired technique, bodily means and objective facility differ; broader independent skill acquisition and transfer remain residual.'),
 'OPEN_ENDS':('Interests, motives, exploration and production of new ends',
 ['B06:operative_qualitative_possible_end','B06:project_free_ordinary_source','B17:preproject','B16:questioning','GENERATIVE:strict_unintended_consequence_vs_cross_object','MINE_B35:ordinary_noninstrumental_activity_and_open_ends','HISTORICAL_CONSTITUTION:practice'],
 ['preproject_agency.py::recruit_preproject_anticipations','prospective_horizon.py::project_trial_horizons','historical_new_direction.py::possible_independent_directions','activity.py::eligible_activities','activity.py::record_activity_afterlife'],
 ['B17:infant_relief_to_preproject','B16:unforeseen_trial_to_project','B06:preproject_exercise','GENERATIVE:trial_not_project'],
 'Noticed end, exploratory trial, activity and durable motive distinct; ordinary inquiry and enjoyment do not require instrumental project or moral crisis.'),
 'PARTICULAR_COMPANY':('Independent Others, attachment, companionship and shared activity',
 ['SOCIAL_LIFE_DEEPENING:company','SOCIAL_LIFE_DEEPENING:pleasure','SOCIAL_LIFE_DEEPENING:recognition','MINE_B27:ordinary_positive_companionship_without_required_uptake','MINE_B35:particular_other_valuation_and_independent_conditions','MINE_B29:other_return_and_separate_meaning','MINE_B36:particular_other_models_and_retrospective_understanding','B21:joint'],
 ['joint_practice_genesis.py::possible_joint_practice','social_vocal_development.py::ordinary_expressive_opportunity','expectation_afterlife.py::possible_ordinary_project_affects','relational_metabolism.py::derive_relational_metabolism'],
 ['B27:ordinary_positive_companionship_without_required_uptake','SOCIAL_LIFE_DEEPENING:pleasure','B35:particular_other_valuation_and_independent_conditions','B29:other_return_and_separate_meaning'],
 'Positive relationship and noninstrumental activity matter independently of development, agreement or resolution; another person is never an inferred extension of the focal actor.'),
 'SENSORY_LIFE':('Sensibility, finite attention, discrimination and actual receipt',
 ['SENSORY_DEEPENING:acuity','SENSORY_DEEPENING:attention','SENSORY_DEEPENING:exposure','SENSORY_DEEPENING:recognition','MINE_B27:earned_discrimination_not_fixed_fixture_label','MINE_B32:actual_address_focal_reception_tail','FINITE_TIME:attention'],
 ['attention_field.py::situate_attention','attention_field.py::offer_focal_encounters','attention_field.py::received_focal_encounter','constitution.py::actor_access','cultural_mediation.py::recruit_cross_object_attention'],
 ['B47:prelinguistic_nonlexical_sensory_join','SENSORY_DEEPENING:attention','SENSORY_DEEPENING:recognition'],
 'Physical access, discrimination, focal selection and experienced particularity are distinct; broader sensory richness and exact focal window remain unresolved.'),
 'CULTURAL_LIFE':('Objectified culture, imagination, expression and material production',
 ['B18:material_object','B21:object','CULTURAL_OBLIGATION:culture','MINE_B31:objectified_culture_and_investment','MINE_B34:joint_practical_power_and_expressive_afterlife','MINE_B40:acquired_vocal_capacity_and_operative_ancestry','MINE_B27:symbolic_contradiction_and_collective_object'],
 ['material_objects.py::produce_artifact','material_objects.py::settle_ordinary_object','cultural_mediation.py::admit_cultural_reference','cultural_mediation.py::recruit_cross_object_attention','historical_symbolic_means.py::symbolic_formation_sources','social_vocal_development.py::ordinary_expressive_opportunity'],
 ['B13:particular_other_cross_object_attention','B73:cultural_practical_genesis','CULTURAL_AFTERLIFE:cultural_afterlife'],
 'Material object, maker, actual perception, acquired meaning, symbolic content and use are different. Imagination, aesthetic variation and symbolic circulation need broader construction; no general culture claim.'),
 'CONTINUING_TIME':('Independent duration, recurring practice, changing occasions and endings',
 ['FINITE_TIME:elapsed','FINITE_TIME:deferral','MINE_B29:ordinary_intervals_distinct_processes','ROUTINE:competing_time_cost_conservation','ROUTINE:acquisition_beyond_seeded_projects','MINE_B29:independent_life_absence_and_temporal_window','A26_RIGHTS_ENDINGS:organized_life_cessation'],
 ['ordinary_life.py::passage','continuity_clock.py::next_discontinuity','routine_sources.py::conserve_routine_period','routine_sources.py::acquired_routine_processes','activity.py::record_activity_afterlife'],
 ['B29:ordinary_intervals_distinct_processes','B48:reciprocal_time_reconstitution','ROUTINE:competing_acquired_time_claims','OTHER:absent_owner_continuity'],
 'Elapsed time, actual effort, opportunities, acquired routines and independent cessation differ. No invented daily events; organized-life cessation remains open.'),
}
# Particularity is not a taxonomy of persons. These are analytical access points for design.
PHENOMENA={
 'LIVING_PARTICULARITY':('Production of embodied and psychological particularity','Needs, felt life, dispositions, capacities, sensibilities and changing personal history.'),
 'EMERGING_MOTIVES':('Emergence of interests, motives and new ends','Ordinary noninstrumental activity, novelty, changing purposes and actual exercise.'),
 'PARTICULAR_RELATIONS':('Plural relations, enjoyment and shared life','Attachment, care, pleasure, affection, independent others and social reproduction.'),
 'CULTURAL_CREATIVITY':('Culture, imagination and expressive production','Acquired means, material cultural objects, inventive activity and historically specific expression.'),
 'CONTINUING_EXISTENCE':('Continuity, finite time and life transitions','Independent processes, recurring activity, interruptions, recovery and endings.'),
}
# An edge's claim is limited to the specified native/owner witness or a candidate design relation.
# These claims are not fresh execution or cross-owner causal proof.
JOINS=[
 ('EMBODIED_LIFE','SENSORY_LIFE','CONDITIONS_FOCAL_CAPACITY','SOURCE_INSPECTED_CANDIDATE','situate_attention reads body rest, comfort, arousal and language; bodily changes can affect available focus, not a universal attention law.', ['organism.py::apply_body','attention_field.py::situate_attention']),
 ('REPRODUCTION','CONTINUING_TIME','DISTRIBUTES_FINITE_OCCASIONS','NATIVE_BOUNDED_REFERENCE','Standing household claims and recurring care/work compete with finite opportunities; exact native time and care witnesses retained.', ['REPRO:time_budget_and_joint_claims','ROUTINE:competing_time_cost_conservation']),
 ('REPRODUCTION','EMBODIED_LIFE','SUPPLIES_MATERIAL_REPRODUCTION','NATIVE_BOUNDED_REFERENCE','Actual food and care can alter bodily powers of a particular recipient; no inferred receipt or automatic attachment.', ['REPRO:material_child_receipt','MINE_B26:nutrition_and_actual_food']),
 ('SENSORY_LIFE','CULTURAL_LIFE','QUALIFIES_RECEIVED_CULTURAL_MATERIAL','SOURCE_INSPECTED_CANDIDATE','A material object is not a personally received sign; cross-object attention requires the particular independently accessible Other and visible object.', ['cultural_mediation.py::recruit_cross_object_attention','constitution.py::actor_access']),
 ('CULTURAL_LIFE','OPEN_ENDS','SUPPLIES_NEW_OBJECTS_FOR_ACTIVITY','SOURCE_INSPECTED_CANDIDATE','Actual inspection of a new material object can furnish a bounded direction basis distinct from a durable project.', ['historical_new_direction.py::possible_independent_directions','material_objects.py::settle_ordinary_object']),
 ('PARTICULAR_COMPANY','CULTURAL_LIFE','MEDIATES_SHARED_EXPRESSIVE_ACTIVITY','NATIVE_BOUNDED_REFERENCE','Joint practical or vocal experience can qualify later expressive activity; company need not yield a formation.', ['MINE_B34:joint_practical_power_and_expressive_afterlife','MINE_B27:ordinary_positive_companionship_without_required_uptake']),
 ('PARTICULAR_COMPANY','OPEN_ENDS','OFFERS_NONINSTRUMENTAL_OCCASIONS','NATIVE_BOUNDED_REFERENCE','Ordinary positive company and open ends are native investigated relations, not an imposed objective or inferred new motive.', ['MINE_B35:ordinary_noninstrumental_activity_and_open_ends','MINE_B27:ordinary_positive_companionship_without_required_uptake']),
 ('PRACTICAL_POWER','CONTINUING_TIME','CONSERVES_EXERCISED_CAPACITY','SOURCE_INSPECTED_CANDIDATE','Acquired exercise history and compact aggregate coverage can support continuing practice; no fictitious episodic reconstruction.', ['practical_powers.py::retain_exercised_power','routine_sources.py::conserve_routine_period']),
 ('CONTINUING_TIME','PARTICULAR_COMPANY','CONDITIONS_ACTUAL_ENCOUNTER','NATIVE_BOUNDED_REFERENCE','Independent absence, deadline and return constrain occasions for company; absence does not itself dissolve standing.', ['MINE_B29:independent_life_absence_and_temporal_window','MINE_B29:other_return_and_separate_meaning']),
 ('OPEN_ENDS','SITUATED','QUALIFIES_EXPLORATORY_ALTERNATIVES','SOURCE_INSPECTED_CANDIDATE','project_trial_horizons attaches prospectable trials only to existing eligible operations; do not convert possibility into assigned selection.', ['prospective_horizon.py::project_trial_horizons','constitution.py::compose']),
 ('PRACTICAL_POWER','ACQUISITION','SUPPLIES_EXERCISED_MEANS','NATIVE_BOUNDED_REFERENCE','Retained exercise and acquired repertoire provide distinct material for later use; owner source qualification remains necessary.', ['MINE_B26:acquired_effort_and_repertoire','MINE_B34:technical_facility_and_changed_terrain']),
 ('CULTURAL_LIFE','SYMBOLIC','SUPPLIES_SYMBOLIC_MEANS','SOURCE_INSPECTED_CANDIDATE','Source-qualified symbolic means and actual cultural reference can condition symbolic production, but exposure is not appropriation.', ['historical_symbolic_means.py::symbolic_formation_sources','cultural_mediation.py::admit_cultural_reference']),
 ('SENSORY_LIFE','REFLEXIVE','QUALIFIES_AVAILABLE_HISTORICAL_MATERIAL','REQUIRED_JOIN','Trace whether exact reception, attention and later access permit new private products without copying objective knowledge; preserve absent and nonselected alternatives.', ['MINE_B32:actual_address_focal_reception_tail','MINE_B27:physical_access_distinct_from_attention_and_attribution']),
 ('RECONSTITUTION','OPEN_ENDS','REFUNCTIONS_AVAILABLE_PURPOSES','REQUIRED_JOIN','Discover when changed historical forms yield genuinely new interests or ends beyond seeded projects; do not infer motive from form existence.', ['MINE_B35:ordinary_noninstrumental_activity_and_open_ends','B06:operative_qualitative_possible_end']),
 ('CONTINUING_TIME','RECONSTITUTION','CONDITIONS_HISTORICAL_REFUNCTION','REQUIRED_JOIN','Historical economy must conserve relevant particularity over long ordinary life; not merely prompt compression or unconditional retrieval.', ['MINE_B29:ordinary_intervals_distinct_processes','MINE_B41:temporal_retention_refunction_and_opposed_courses']),
]
# Selective, specific higher-order relations. Not every phenomenon linked to every complex.
SIGNIFICANCE=[
 ('EMBODIED_LIFE','LIVING_PARTICULARITY','Bodily and felt life can condition emerging capacities without exhausting personhood.'),
 ('ACQUISITION','LIVING_PARTICULARITY','Personally acquired powers and source history contribute to differentiated existence.'),
 ('SENSORY_LIFE','LIVING_PARTICULARITY','Differentiated discrimination and situated attention contribute to particular experience.'),
 ('RECONSTITUTION','LIVING_PARTICULARITY','History can become material for subsequent formation.'),
 ('OPEN_ENDS','EMERGING_MOTIVES','Possible ends, trials and actual motives require distinction.'),
 ('PRACTICAL_POWER','EMERGING_MOTIVES','Acquired practical means can open new objects and capacities for activity.'),
 ('PARTICULAR_COMPANY','PARTICULAR_RELATIONS','Independent positive company and opposed personal meanings both have constitutive significance.'),
 ('REPRODUCTION','PARTICULAR_RELATIONS','Care and material provision condition continuing relationships without determining attachment.'),
 ('CULTURAL_LIFE','CULTURAL_CREATIVITY','Actual objectified production and circulation furnish conditions of expressive novelty.'),
 ('SYMBOLIC','CULTURAL_CREATIVITY','Particular symbolic means and actual expression are distinct from model output alone.'),
 ('CONTINUING_TIME','CONTINUING_EXISTENCE','Independent change and lived effort jointly delimit historical continuity.'),
 ('EMBODIED_LIFE','CONTINUING_EXISTENCE','Recovery, maturation, bodily impairment and continuing living capacity are distinct.'),
 ('OPEN_ENDS','DETERMINATION_GENERATIVITY','Existing powers and objective circumstances delimit new possible ends without prefiguring them.'),
 ('CULTURAL_LIFE','ICEBERG_TIP','Historical symbolic means can be actual productive activity, not only external description.'),
 ('PARTICULAR_COMPANY','RUH_DUNYA','Independent Others are constitutive through actual lived relationships and not reducible to actor organization.'),
 ('CONTINUING_TIME','DOMINANT_RESIDUAL_EMERGENT','Changing occasions can change efficacy of retained organizations; not a claim of calibrated dominance.'),
 ('REPRODUCTION','DEPENDENCY_SOVEREIGNTY','Independent conditions and material resources can change feasible activity without mandating an emancipatory trajectory.'),
]
# Cross-region investigative routes: actionable hypotheses, not commissions, causal demonstrations or rankings.
SCULPT=[
 {'id':'FOCAL_RICHNESS','manifestation':'SENSORY_LIFE','intervention':'EMBODIED_LIFE','via':['REPRODUCTION','EMBODIED_LIFE','SENSORY_LIFE','CULTURAL_LIFE'],'inadequacy':'A locally valid focal roster can remain poor in sensibility and available cultural occasions.','alteration':'Inspect the existing provision/body/focal boundary: actual rest or nourishment, timing and actor-local access; vary neither vocabulary nor focal quota by fiat.','discriminator':'Separate actual bodily change, sensory availability, chosen attention and cultural exercise; compare continued absence and lawful nonselection.','status':'PROVISIONAL_DESIGN_ROUTE'},
 {'id':'NEW_INTEREST','manifestation':'OPEN_ENDS','intervention':'CULTURAL_LIFE','via':['SENSORY_LIFE','CULTURAL_LIFE','OPEN_ENDS','SITUATED'],'inadequacy':'Correctly admitted trials can still recycle pre-seeded ends.','alteration':'Examine independently produced object variation and reception before modifying the prospective-horizon owner.','discriminator':'New material occurrence and personal encounter must precede optional notice/trial; durable interest distinct from mere inspection.','status':'PROVISIONAL_DESIGN_ROUTE'},
 {'id':'ORDINARY_COMPANY','manifestation':'PARTICULAR_COMPANY','intervention':'REPRODUCTION','via':['REPRODUCTION','CONTINUING_TIME','PARTICULAR_COMPANY','CULTURAL_LIFE'],'inadequacy':'Social activity may be technically available yet thin because ordinary work, care and independent time constrain actual encounter.','alteration':'Inspect actual scheduling and material release at existing boundaries; do not add social affinity or compulsory joint activity.','discriminator':'Independent other availability, selected shared activity and lawful nonformation; actual competing time/cost retained.','status':'PROVISIONAL_DESIGN_ROUTE'},
 {'id':'HISTORICAL_ECONOMY','manifestation':'RECONSTITUTION','intervention':'CONTINUING_TIME','via':['PRACTICAL_POWER','CONTINUING_TIME','RECONSTITUTION','OPEN_ENDS'],'inadequacy':'Locally exact private-source qualification may become uneconomical or narrow as ordinary lived history expands.','alteration':'Inspect exercised-power standing and aggregate-history carriers; preserve source semantics instead of pruning memories or expanding every prompt.','discriminator':'Retained qualification and later effective exercise, genuine new formation, independent absence and unresolved access distinct; compare cost only on comparable task.','status':'PROVISIONAL_DESIGN_ROUTE'},
]

def build(db,archive):
 v=build_r1(db,archive); c=sqlite3.connect('file:'+str(db.resolve())+'?mode=ro&immutable=1',uri=True)
 with zipfile.ZipFile(archive) as z:
  lock={x['path']:x for x in json.loads(z.read('H48_MANIFEST.json'))['projection']}
  def np(i):
   if i not in v['native']:
    a=pin(c,i);a['participants']=parts(c,a['version']);v['native'][i]=a
   return i
  def edge(a,b,t,g,claim,anchors=()):
   e={'from':a,'to':b,'type':t,'qualification':g,'claim':claim}
   if anchors:e['anchors']=list(anchors)
   need(not any((x['from'],x['to'],x['type'])==(a,b,t) for x in v['edges']),'DUPLICATE_R2_EDGE')
   v['edges'].append(e)
  def owner(s):
   f,symbol=s.split('::');p=P+f;b=z.read('source/'+p);q=lock[p];need(H(b)==q['sha256'] and G(b)==q['sha'],'SOURCE_LOCK:'+p);cur=ast.parse(b)
   for x in symbol.split('.'):
    hit=[n for n in cur.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==x];need(len(hit)==1,'SYMBOL:'+s);cur=hit[0]
   sid='OWNER:H48:'+p+'::'+symbol
   row={'cut':H48,'path':p,'symbol':symbol,'git_blob':q['sha'],'sha256':q['sha256'],'lines':[cur.lineno,cur.end_lineno],'source_slice_sha256':H(b'\n'.join(b.splitlines()[cur.lineno-1:cur.end_lineno])),'qualification':'SOURCE_DEFINITION_VERIFIED_NOT_REACHABILITY'}
   if sid in v['owner_sources']:need(row==v['owner_sources'][sid],'OWNER_RECORD_CHANGED')
   else:
    v['owner_sources'][sid]=row;hist='ACTUAL:'+p+'::'+symbol
    if c.execute('select 1 from org_head where object_id=?',(hist,)).fetchone():edge(sid,np(hist),'SAME_NAMED_HISTORICAL_SURFACE','NAME_AND_PATH_CORRESPONDENCE_NOT_EQUIVALENCE','Same path/symbol across cuts; no equivalence claim.')
   return sid
  for k,(title,ts,ss,actual,limit) in GROUPS.items():
   v['nodes'][k]={'kind':'candidate_compound_view','title':title,'limit':limit,'authority':'PROPOSED_NOT_RECEIVED'}
   for t in ts:edge(k,np('TRANSFORMATION:R87:'+t),'RECRUITS_EXISTING_TRANSFORMATION','NATIVE_EXACT_CURRENT_PIN','Existing transformation and residual recruited into candidate complex; not a code definition or promotion.')
   for s in ss:edge(k,owner(s),'CONSTITUENT_SOURCE_SURFACE','SOURCE_INSPECTED_CANDIDATE','Exact owner source surface; local invocation and wider causal adequacy remain separate.')
   for a in actual:edge(k,np('ACTUAL-REL:R87:'+a),'REUSES_EXISTING_FUNCTIONAL_COMPLEX','NATIVE_EXACT_CURRENT_PIN','Existing functional relationship, its original evidence and grade retained.')
  for k,(title,desc) in PHENOMENA.items():v['nodes'][k]={'kind':'higher_order_phenomenon','title':title,'description':desc,'authority':'ANALYTICAL_NOT_RUNTIME'}
  for a,b,t,g,claim,anchors in JOINS:
   pins=[owner(x) if '::' in x else np(('ACTUAL-REL:R87:' if x=='REPRO:time_budget_and_joint_claims' else 'TRANSFORMATION:R87:')+x) for x in anchors]
   edge(a,b,t,g,claim,pins)
  for a,b,claim in SIGNIFICANCE:edge(a,b,'DIALECTICAL_SIGNIFICANCE','PROVISIONAL_INTERPRETATION',claim)
  # Keep all original front pins exactly; enlarge only the selected read-only projection.
  for i,f in v['front_membership_projection'].items():
   payload,_=decode(c,c.execute('select payload from org_version_nm where version=?',(f['version'],)).fetchone()[0]);members=payload['exact_member_versions']
   for k,p in members.items():
    if k in v['native']:
     need(c.execute('select object_id from org_version_nm where version=?',(p,)).fetchone()==(k,),'FRONT_PIN_MISMATCH');f['selected_members'][k]=p
  c.close()
 v['schema']='NAHAG_COMPOSITION_VIEW_R2';v['predecessor']='NAHAG_COMPOSITION_VIEW_R1';v['scope']='Read-only incremental compositional discovery over authenticated R20/H48 historical cuts. No claim of contemporary combined owner adoption, new organism execution, complete ontology, native mutation, protected authority or empirical adequacy.'
 v['accession']={'principal_complexes':['EMBODIED_LIFE','REPRODUCTION','PRACTICAL_POWER','OPEN_ENDS','PARTICULAR_COMPANY','SENSORY_LIFE','CULTURAL_LIFE','CONTINUING_TIME','ACQUISITION','SITUATED','SYMBOLIC','RECONSTITUTION','REFLEXIVE','AUTHORITY'],'principal_phenomena':list(PHENOMENA),'general_dialectics':['RUH_DUNYA','ICEBERG_TIP','DETERMINATION_GENERATIVITY','ARTICULATION_ACTUALITY','DOMINANT_RESIDUAL_EMERGENT'],'investigation_dialectics':['IDENTIFICATION_ALIENATION','DEPENDENCY_SOVEREIGNTY','INTEGRATION_FRAGMENTATION','WISDOM_CLOSURE','FINITE_HORIZON'],'note':'Access groups are not weights, priorities or divisions of the organism; particular investigations available by explicit navigation, no hidden deletion.'}
 v['sculpting_routes']=SCULPT
 v['qualification_guide']={'NATIVE_EXACT_CURRENT_PIN':'Exact version at pinned R20 only; retain original grade and payload.','SOURCE_INSPECTED_CANDIDATE':'Source-defined surface or relationship, not dynamic reachability or proof of adequacy.','NATIVE_BOUNDED_REFERENCE':'Referenced native relationship/residual evidence at historical cut; new grouping not executed.','BOUNDED_EXISTING':'Conserved R1 claim; bounded historical evidence, not new or general integration.','REQUIRED_JOIN':'Specified relation needs actual qualification; no result claimed.','PROVISIONAL_INTERPRETATION':'Analytical significance, not causal proof.','NAME_AND_PATH_CORRESPONDENCE_NOT_EQUIVALENCE':'Historical names align; semantics not presumed equivalent.','PROVISIONAL_DESIGN_ROUTE':'Potential distant leverage; no priority, causal verdict or commission.'}
 ids=set(v['nodes'])|set(v['native'])|set(v['owner_sources']);need(all(e['from'] in ids and e['to'] in ids and set(e.get('anchors',[]))<=ids for e in v['edges']),'DANGLING_R2');need(H(db.read_bytes())==BASE,'MUTATED_NATIVE');return v
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('db',type=pathlib.Path);p.add_argument('owner_zip',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args();v=build(a.db,a.owner_zip);a.out.write_text(json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False)+'\n');print('R2',len(v['nodes']),len(v['native']),len(v['owner_sources']),len(v['edges']),collections.Counter(e['qualification'] for e in v['edges']))
