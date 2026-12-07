"""Joined bodily vulnerability, acquired private graph, and household reproduction.
Actual provisional material law, controlled callback—not a medical/human prediction.
"""
from pathlib import Path
import tempfile,unittest,json,hashlib
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import canonical,stable_id
from um_sorok_organism.historical_formation import historical_form_standing,project_reconstitutive_relation_revisions
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.bodily_vulnerability import history
from um_sorok_organism.residential_tenure import residence_history,residence_entry_allowed
from um_sorok_organism.organism import eligible
from test_h47_m2_bodily_livelihood import exposed_household
from test_h46_m2_residential_continuity import housing_world,tenure
from test_h40_m2_household_reproduction import act
from neighbor_runtime import NeighborEncounter,EncounterRefusal
from test_h43_m2_produced_cultural_life import geometry
from test_h36_m2_ordinary_material_life import habitat
from um_sorok_organism.reflective_regulation import nondeclarative_representation_standing
import mii

class Joined(unittest.TestCase):
 def arm(self,db,mode):
  ctl={'phase':'quiet'};secret='A private hypothesis about bodily capacity and continued livelihood.'
  def generic(q):return q.get('affect_ref') is None and not any(q.get(k) for k in ('relation_object','lived_affect_object','affective_motif_object','private_motif_memory'))
  def pick(task,p,op):
   rows=[q for q in p.get('practical_options',[]) if q['operation']==op and q.get('project_id')==('health' if op=='USE_BODILY_SUPPORT' else 'work')]
   self.assertEqual(len(rows),1,(op,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
  parent_mode,child_mode=mode.split(':');mode=parent_mode;term='material_surface:hue:blue';child_secret='Actor-local nondeclarative relation to a received surface.'
  def cb(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(secret,canonical(p));self.assertNotIn(child_secret,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who=='nadia':
     if phase in ('child-first','child-second','child-later'):
      obj={'child-first':'tile','child-second':'second','child-later':'third'}[phase]
      if phase=='child-later' and 'child-origin' not in {f['id'] for f in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
      opts=[q for q in p.get('practical_options',[]) if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==obj]
      self.assertEqual(len(opts),1,(phase,opts));return {'task':task,'practical_option_id':opts[0]['option_id']}
     if phase=='child-private' and child_mode!='no_comparison':
      opts=p.get('nondeclarative_representation_options',[]);first=[q for q in opts if q['source']['form_ref']=='child-origin'];later=[q for q in opts if q['source']['form_ref']==ctl['child-affect']];self.assertEqual((len(first),len(later)),(1,1),opts)
      return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':later[0]['rehearsal_id'],'nondeclarative_companion_id':first[0]['rehearsal_id']}
     return {'task':task,'action':'WAIT'}
    if who!='father':return {'task':task,'action':'WAIT'}
    if phase in ('work1','work2'):return pick(task,p,'WORK')
    if phase=='support1':return pick(task,p,'USE_BODILY_SUPPORT')
    if phase=='support2':return pick(task,p,'USE_BODILY_SUPPORT') if False else {'task':task,'action':'WAIT'}
    if phase=='compare' and mode!='no_comparison':
     rows=p.get('private_comparison_options',[]);aa=[q for q in rows if generic(q) and q['remembered_content_hypothesis']=='earlier performed work'];bb=[q for q in rows if q.get('relation_object',{}).get('source_form_ref')=='support-history'];self.assertEqual((len(aa),len(bb)),(1,1),rows)
     return {'task':task,'action':'WAIT','private_rehearsal_id':aa[0]['rehearsal_id'],'private_rehearsal_companion_id':bb[0]['rehearsal_id'],'private_rehearsal_content':secret}
    if phase=='later':
     active={q['id'] for q in p['situated']['recruited']};ctl['active']=sorted(active)
     return pick(task,p,'WORK') if 'work-history' in active else {'task':task,'action':'WAIT'}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');e=p['experience'];cs=[]
   if who=='nadia':
    if phase in ('child-first','child-second'):
     sign,=[q for q in e['perceived_cues'] if q.get('source_actor')=='nadia' and q.get('kind')=='performed_inspect']
     if phase=='child-first':
      self.assertIn(term,sign['tags']);cs=[{'kind':'ADD_FORM','form':{'id':'child-origin','kind':'MEDIATOR','content':'Acquired material orientation','cues':[term],'enables':['INSPECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':'child-origin','nondeclarative_cue_ref':sign['id']}]
     else:
      ctl['blue_received']=term in sign['tags'];offers=[b for b in p['historically_possible_lived_affects'] if b['current_cue_ref']==sign['id'] and b['object_affect_ref'] is None];self.assertEqual(len(offers),1,offers);b=offers[0];ctl['child-affect']=stable_id('lived_form_affect',{'actor':'nadia','basis':b});cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Sensible material significance','personal_sense':child_secret,'course_orientation':'NO_DIRECT_TENDENCY'},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ctl['child-affect'],'nondeclarative_cue_ref':sign['id']}]
    if phase=='child-private' and child_mode not in ('abstain','no_comparison'):
     rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
     # Controlled semantic contrast: own two received sources, not a received parental intention.
     # Only actual later blue receipt supports the chosen shared-feature reconstitution.
     if ctl['blue_received']:
      cs=[{'kind':'ADD_FORM','form':{'id':'child-graph','kind':'MEDIATOR','content':child_secret,'cues':[term],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[],'prior_episode_refs':[],'source_form_refs':[ctl['child-affect'],'child-origin'],'nondeclarative_representation_ref':rec['id']},'source_links':[{'source_form_ref':'child-origin','relation':'INHIBITS' if child_mode=='withhold' else 'RECRUITS','direction':'FROM_NEW_FORM'}]}]
    return {'task':task,'candidates':cs}
   if who!='father':return {'task':task,'candidates':[]}
   if phase in ('work1','support1') and e.get('status')=='PERFORMED':
    op='WORK' if phase=='work1' else 'USE_BODILY_SUPPORT';fid='work-history' if phase=='work1' else 'support-history';tag=op.lower();project='work' if phase=='work1' else 'health';cues=[q['id'] for q in e['perceived_cues'] if q.get('source_actor')=='father' and q.get('kind')=='performed_'+tag];self.assertEqual(len(cues),1)
    ep=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==e['ref']];self.assertEqual(len(ep),1);ctl[fid]=ep[0]['id'];ctl[fid+'-event']=ep[0]['event_ref']
    cs=[{'kind':'ADD_FORM','form':{'id':fid,'kind':'MEDIATOR','content':'Personally acquired work or support significance','cues':[tag] if phase=='work1' else ['work',tag],'enables':[op],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':cues,'prior_episode_refs':[] if phase=='work1' else [ctl['work-history']],'source_form_refs':[] if phase=='work1' else ['work-history']},'activity_refs':[project]},{'kind':'MEMORY','content':'earlier performed work' if phase=='work1' else 'earlier performed bodily support','cue_terms':[tag]}]
    offers=[b for b in p['historically_possible_lived_affects'] if b['current_cue_ref']==cues[0] and b['object_affect_ref'] is None];self.assertEqual(len(offers),1)
    cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'Livelihood and embodied cost' if phase=='work1' else 'Replenished capacity','personal_sense':secret,'course_orientation':'NO_DIRECT_TENDENCY'})
    if phase=='support1':cs[0]['source_links']=[{'source_form_ref':'work-history','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]
   if phase=='compare' and mode not in ('abstain','no_comparison'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    rels=p['historically_possible_reconstitutive_relation_revisions'];self.assertEqual(len(rels),1,rels)
    af=[q for q in p['historically_possible_lived_affects'] if q['source_kind']=='PRIVATE_COMPARISON' and q.get('relation_object',{}).get('source_form_ref')=='support-history'];self.assertEqual(len(af),1,af)
    if mode in ('both','revision_only','forged'):
     b=rels[0];cs.append({'kind':'REVALUE_RELATION','relation_id':b['basis']['relation_ref'],'reconstitution_basis_ref':'forged' if mode=='forged' else b['basis_ref'],'new_relation':'INHIBITS'})
    if mode in ('both','value_only'):
     cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':af[0],'affect_name':'Unease about relation of bodily support and livelihood','personal_sense':secret,'course_orientation':'WITHHOLD'})
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
  def w():return r.ledger.world()[1]
  def a(who='father'):return r.ledger.actor(who)[1]
  def req(who,op,**kw):
   x=r.step(who,requested_action=op,**kw);self.assertEqual(x['status'],'PERFORMED',(who,op,x));return x
  try:
   world,people=housing_world();haz,_=exposed_household(protection=0,recovery=1 if mode=='empty' else 2)
   for k in ('occupational_exposure','bodily_support','protective_stock','recovery_stock'):world['sites']['workshop'][k]=deepcopy(haz['sites']['workshop'][k])
   world['sites']['workshop']['stock']=30.;world['accounts']['workshop_steward']=100.;world['sites']['hall']['stock']=30.;world['accounts']['hall_board']=0.;world['residential_tenure_terms']['home-tenure'].update(duration=200,interval=100)
   h=habitat();world['material_objects']={'tile':deepcopy(h['material_objects']['tile'])};world['material_objects']['tile']['ordinary_handling']['initial']['face']=1
   for loc in ('home','workshop','hall'):world['sites'][loc]['ordinary_surfaces']=h['sites'][loc]['ordinary_surfaces']
   for obj in ('second','third'):
    world['material_objects'][obj]=deepcopy(world['material_objects']['tile']);o=world['material_objects'][obj];o['id']=obj;o['ordinary_handling']['source_ref']='material:'+obj;o['ordinary_handling']['initial']['face']=0 if obj=='second' else 1
   for o in world['material_objects'].values():o['ordinary_handling']['participants']=['mother','father','nadia','visitor']
   world['holdings']['mother']['food']=120.
   father=next(x for x in people if x['id']=='father');father['projects'].append({'id':'health','object':'maintain embodied capacity','means':['USE_BODILY_SUPPORT'],'bodily_support_ref':'recovery-resource','status':'active'})
   total=sum(world['accounts'].values());r.ledger.initialize(world,people)
   self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(tenure(r)['status'],'PERFORMED');due=residence_history(w())[1]['home-tenure']['next_due']
   ctl['phase']='work1';self.assertEqual(r.step('father')['attempt'],'WORK');self.assertEqual(a()['body']['illness'],.5);ctl['phase']='work2';req('father','REST');self.assertEqual(r.step('father')['attempt'],'WORK');self.assertEqual(a()['body']['illness'],1.)
   ctl['phase']='support1';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual(a()['body']['illness'],.4);self.assertEqual(w()['accounts']['father'],.25)
   self.assertTrue(all(historical_form_standing(a(),a()['forms'][fid]) for fid in ('work-history','support-history')))
   ctl['phase']='quiet';req('father','REST');req('neighbor','WAIT');req('neighbor','WAIT');ctl['phase']='compare';pre_body=deepcopy(a()['body']);pre_cash=w()['accounts']['father']
   if mode=='forged':
    snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events']);with_fail=False
    try:r.step('father')
    except ValueError as x:self.assertIn('RECONSTITUTIVE_RELATION_REVISION_UNISSUED',str(x));with_fail=True
    self.assertTrue(with_fail);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));print('RESULT',json.dumps({'mode':mode,'atomic_forged':True},sort_keys=True),flush=True);return
   before_projects=deepcopy(a()['projects']);before_forms=deepcopy(a()['forms'])
   self.assertEqual(r.step('father')['attempt'],'WAIT');formed=mode in ('both','value_only');rev=mode in ('both','revision_only')
   self.assertEqual(a()['projects'],before_projects);self.assertTrue(all(a()['forms'][k]==v for k,v in before_forms.items()))
   av=[f for f in a()['forms'].values() if (f.get('lived_affect') or {}).get('basis',{}).get('relation_object')];self.assertEqual(len(av),int(formed));link,=[l for l in a()['links'] if l.get('source')=='support-history'];self.assertEqual(project_reconstitutive_relation_revisions(a(),link)['relation'],'INHIBITS' if rev else 'RECRUITS')
   if formed:
    self.assertTrue(lived_affect_standing(a(),av[0]));bad=deepcopy(a());bad['links']=[l for l in bad['links'] if l.get('source')!='support-history'];self.assertFalse(lived_affect_standing(bad,av[0]))
   if rev:
    x=link['relational_history'][-1]['reconstitutive_revision']['basis']['current_receipt']['event'];bad=deepcopy(a());bad['evidence_paths']=[p for p in bad['evidence_paths'] if p.get('event')!=x];self.assertEqual(project_reconstitutive_relation_revisions(bad,link)['relation'],'RECRUITS')
   ctl['phase']='quiet';req('neighbor','WORK');ctl['phase']='later';x=r.step('father');later=x['attempt'];self.assertEqual(later,'WAIT' if mode in ('both','revision_only') else 'WORK');self.assertEqual(a()['body']['illness'],.4 if mode in ('both','revision_only') else .9);self.assertEqual(w()['accounts']['father'],.25 if mode in ('both','revision_only') else .5)
   ctl['phase']='support2';x=r.step('father');self.assertEqual(x['status'],'PERFORMED');self.assertEqual(x['attempt'],'WAIT');self.assertEqual(a()['body']['illness'],.4 if rev else .9)
   ctl['phase']='quiet';can_move=rev;self.assertEqual(eligible(a()['body'],'MOVE')[0],can_move)
   if can_move:
    req('father','MOVE',object_ref='home');self.assertEqual(act(r,'father','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(w()['accounts']['household-purse'],.25)
   else:
    with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:ILLNESS_LIMIT'):r.step('father',requested_action='MOVE',object_ref='home')
   # Independent actual maternal provision over the remaining interval.
   req('mother','MOVE',object_ref='home');start=w()['clock'];process=[]
   for kind,hours in [('QUALIFIED_MATERIAL_FEEDING',2.),('QUALIFIED_REPRODUCTIVE_CARE',2.)]:
    ref=r.register_historical_routine_source({'kind':kind,'actor':'mother','location':'home','start_clock':start,'end_clock':due,'max_hours_per_active_day':hours,'description':'Finite independently borne modeled care'})['source_ref']
    row={'kind':kind,'actor':'mother','recipient':'nadia','location':'home','source_ref':ref,'hours_per_active_day':hours,'provisional_exposure_fraction':1.}
    if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin='GIVER_HELD_FOOD',food_units_per_active_day=1.)
    process.append(row)
   while w()['clock']<due-4:r.advance_to_discontinuity(horizon=min(20,due-4-w()['clock']),processes=process)
   self.assertEqual(a('nadia')['body']['language'],0.);self.assertEqual(a('nadia')['projects'],[])
   ctl['phase']='child-first';self.assertEqual(r.step('nadia')['attempt'],'INSPECT');self.assertTrue(historical_form_standing(a('nadia'),a('nadia')['forms']['child-origin']));ctl['phase']='quiet'
   # Real child has not moved or been assigned a private understanding.
   self.assertEqual(w()['positions']['nadia'],'home');self.assertLess(w()['clock'],due);human=deepcopy(w().get('neighbor_user_events',[]));public=deepcopy(w()['public_history']);prior_forms=deepcopy(a()['forms']);
   while w()['clock']<due:r.advance_to_discontinuity(horizon=due-w()['clock'],processes=process)
   self.assertEqual(w()['public_history'],public);self.assertEqual(w().get('neighbor_user_events',[]),human);self.assertEqual(a()['forms'],prior_forms);st=residence_history(w())[1]['home-tenure']['status'];self.assertEqual(st,'ACTIVE' if can_move else 'UNFUNDED_LAPSE');self.assertEqual(residence_entry_allowed(w(),'visitor','home'),can_move);self.assertEqual(w()['positions']['nadia'],'home')
   n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people);x=n.contribute('enter','MOVE',destination='home');self.assertEqual(x['status'],'PERFORMED' if can_move else 'BLOCKED')
   if can_move:self.assertEqual(n.contribute('turn','TURN_OBJECT',target_object_ref='second')['status'],'PERFORMED')
   ctl['phase']='child-second';self.assertEqual(r.step('nadia')['attempt'],'INSPECT');self.assertEqual(ctl['blue_received'],can_move);self.assertTrue(lived_affect_standing(a('nadia'),a('nadia')['forms'][ctl['child-affect']]))
   ctl['phase']='quiet'
   if can_move:self.assertEqual(n.contribute('leave','LEAVE')['status'],'PERFORMED')
   req('mother','REST');req('mother','REST');req('nadia','REST');child_pre_world=hashlib.sha256(canonical(w()).encode()).hexdigest();child_pre_body=deepcopy(a('nadia')['body']);ctl['phase']='child-private';self.assertEqual(r.step('nadia')['attempt'],'WAIT');child_formed=can_move and child_mode not in ('abstain','no_comparison');self.assertEqual('child-graph' in a('nadia')['forms'],child_formed)
   if child_formed:
    self.assertTrue(historical_form_standing(a('nadia'),a('nadia')['forms']['child-graph']));bad=deepcopy(a('nadia'));bad['traces']=[t for t in bad['traces'] if t.get('nondeclarative_source',{}).get('form_ref')!=ctl['child-affect']];self.assertFalse(historical_form_standing(bad,bad['forms']['child-graph']));self.assertTrue(historical_form_standing(bad,bad['forms']['child-origin']))
   ctl['phase']='child-later';child_later=r.step('nadia')['attempt'];self.assertEqual(child_later,'WAIT' if child_formed and child_mode=='withhold' else 'INSPECT')
   self.assertEqual(a('nadia')['projects'],[]);self.assertEqual(a('nadia')['memories'],[]);self.assertEqual(a('nadia')['body']['language'],0.);self.assertNotIn(secret,canonical(w()));self.assertNotIn(secret,canonical(a('nadia')));self.assertNotIn(child_secret,canonical(w()));self.assertNotIn(child_secret,canonical(a()));self.assertTrue(r.verify()['valid']);history(w());self.assertAlmostEqual(sum(w()['accounts'].values()),total)
   snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));print('RESULT',json.dumps({'mode':mode+':'+child_mode,'child_formed':child_formed,'child_later':child_later,'child_language':a('nadia')['body']['language'],'child_age':a('nadia')['age_days'],'child_pre_world':child_pre_world,'child_pre_body':child_pre_body,'provisioned_food_units':sum(q['consumed_food_units'] for q in w()['material_provisioning_periods'] if q.get('giver')=='mother'),'child_nutrition':a('nadia')['body']['nutrition'],'blue_received':ctl['blue_received'],'later':later,'formed':formed,'revised':rev,'pre_body':pre_body,'pre_cash':pre_cash,'illness':a()['body']['illness'],'cash':w()['accounts']['father'],'tenure':st,'visitor_return':x['status'],'child_location':w()['positions']['nadia'],'forms_stand':all(historical_form_standing(a(),a()['forms'][fid]) for fid in ('work-history','support-history'))},sort_keys=True),flush=True)
  finally:r.close()
 def test_joined(self):
  with tempfile.TemporaryDirectory() as d:
   for mode in ('both:approach','both:withhold','both:abstain','both:no_comparison','value_only:approach','value_only:withhold'):
    with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
if __name__=='__main__':unittest.main()
