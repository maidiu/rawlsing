"""H45: same graph constructor for actual early and mature private representation.
Derived from attributed A-G22 material reproduction course; controlled callbacks."""
import unittest,tempfile,json,hashlib
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import canonical,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,project_reconstitutive_relation_revisions,reconstitutive_link_standing
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.reflective_regulation import nondeclarative_representation_standing,offer_private_comparisons,offer_nondeclarative_representations,offer_mature_nondeclarative_companions
from um_sorok_organism.relational_metabolism import project_affective_motif,affective_motif_origin_standing
from um_sorok_organism.material_objects import ordinary_object_state
from test_h40_m2_household_reproduction import household_world,_history
from test_h36_m2_ordinary_material_life import habitat
import test_early_ordinary_practice_r66 as early
from um_sorok_organism.organism import eligible
from neighbor_runtime import NeighborEncounter
import mii
TERM='material_surface:hue:blue';FORM='earlier-blue-exploration';LATER='later-blue-exploration';PRIVATE='A private nonlinguistic affective hypothesis, not the child speaking.'

class GeneralNondeclarativeReconstitution(unittest.TestCase):
 def arm(self,db,mode,revision_mode=None):
  ctl={'phase':'prepare','selection':[]};aid='nadia'
  def pick(task,p,op,obj=None,target=None):
   rows=[q for q in p.get('practical_options',[]) if q['operation']==op and (obj is None or q['world_request'].get('material_object_ref')==obj) and (target is None or q['world_request'].get('addressed_party_ref')==target)]
   if op=='WORK':rows=[q for q in rows if q.get('project_id')=='work']
   if op=='CARRY_CHILD':rows=[q for q in rows if q.get('project_id')=='care']
   if len(rows)==1:
    ctl['selection'].append((p['actor']['id'],op,obj,target));return {'task':task,'practical_option_id':rows[0]['option_id']}
   if obj is None and op in [q['action'] for q in p['options']]:return {'task':task,'action':op}
   return {'task':task,'action':'WAIT'}
  def cb(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));self.assertNotIn('An analytic hypothesis of nondeclarative attraction',canonical(p));self.assertNotIn('A changing significance of exploration',canonical(p));self.assertNotIn('nondeclarative_representation_option',canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who=='father' and phase=='work':return pick(task,p,'WORK')
    if who in ('father','mother') and p.get('requesting_actor')==aid and phase=='vocal':return {'task':task,'action':'SPEAK'}
    if who in ('father','mother') and phase in ('vocal','vocal-rest'):return {'task':task,'action':'REST'}
    if who=='mother' and phase=='return-home':return pick(task,p,'CARRY_CHILD','home','nadia')
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase=='vocal-rest':return {'task':task,'action':'REST'}
    if phase=='vocal':
     if not ctl.get('other'):return {'task':task,'action':'SIGNAL'}
     rows=[o for o in p['practical_options'] if o.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and o['world_request']['addressed_party_ref']==ctl['other']]
     self.assertEqual(len(rows),1,rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
    if phase=='mature-play':return pick(task,p,'TURN_OBJECT','third')
    if phase in ('mixed','revision'):
     rows=p.get('nondeclarative_representation_options',[]);prim=[q for q in rows if q['source']['form_ref']==ctl['aff']];self.assertEqual(len(prim),1)
     cs=[q for q in p.get('mature_nondeclarative_companion_options',[]) if q['form_ref']==LATER]
     if mode=='no_language':self.assertEqual(cs,[]);return {'task':task,'action':'WAIT'}
     self.assertEqual(len(cs),1,(p['actor']['body'],cs));self.assertGreaterEqual(p['actor']['body']['language'],.35)
     if mode=='no_mixed' or (phase=='revision' and revision_mode=='single'):return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':prim[0]['rehearsal_id']}
     return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':prim[0]['rehearsal_id'],'mature_nondeclarative_companion_id':'forged' if ctl.get('forge') else cs[0]['companion_id']}
    if phase=='final-play':
     active={q['id'] for q in p['situated']['recruited']};ctl['active']=sorted(active)
     return pick(task,p,'TURN_OBJECT','fourth') if LATER in active else {'task':task,'action':'WAIT'}
    if phase=='first-play':return pick(task,p,'TURN_OBJECT','tile')
    if phase=='second-play':return pick(task,p,'INSPECT','other')
    if phase=='private':
     self.assertLess(p['actor']['body']['language'],.35);self.assertFalse(p.get('private_comparison_options'));self.assertFalse(p.get('private_rehearsal_options'))
     rows=p.get('nondeclarative_representation_options',[]);prim=[q for q in rows if q['source']['form_ref']==ctl['aff']];other=[q for q in rows if q['source']['form_ref']==FORM];self.assertEqual(len(prim),1,rows);self.assertEqual(len(other),1,rows)
     self.assertFalse(any(c.get('material_object_ref') in ('tile','other') for c in p['accessible']['cues']))
     if False:return {'task':task,'action':'WAIT'}
     return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':'forged' if ctl.get('forge') else prim[0]['rehearsal_id'],**({'nondeclarative_companion_id':other[0]['rehearsal_id']} if mode!='single' else {})}
    if phase=='third-play':
     self.assertFalse(p.get('private_comparison_options'));active={q['id'] for q in p['situated']['recruited']}
     ctl['active']=sorted(active)
     if FORM in active:return pick(task,p,'TURN_OBJECT','third')
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='vocal' and mode!='no_language':cs=p.get('historically_possible_social_vocal_development',[])
   if phase=='mature-play' and ex['own_action']=='TURN_OBJECT':
    # Different independently present object, same feature only after actual turn.
    q,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_turn_object' and c.get('source_actor')==aid]
    cs=[{'kind':'ADD_FORM','form':{'id':LATER,'kind':'MEDIATOR','content':'Later acquired material exploration','cues':['material_surface:hue:red'],'enables':['TURN_OBJECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'MEMORY','content':'My recent encounter with this changed surface','cue_terms':['material_surface:hue:red']} ] if mode!='no_language' else []
   if phase=='mixed':
    receipt=p.get('actual_private_rehearsal_analyst_only');self.assertEqual(bool(receipt),mode!='no_language')
    if receipt:self.assertEqual(bool(receipt.get('mature_memory_companion')),mode!='no_mixed');self.assertNotIn('imagined_content',receipt)
    aff=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='NONDECLARATIVE_REPRESENTATION'];ms=[q for q in p['historically_possible_affective_motifs'] if q['basis'].get('source_kind')=='NONDECLARATIVE_REPRESENTATION' and q['basis']['source_forms']==[ctl['aff'],LATER]]
    self.assertEqual(len(aff),int(mode!='no_language'));self.assertEqual(len(ms),int(mode not in ('no_language','no_mixed')))
    if mode in ('approach','withhold','wrong_target','forged_receipt','injected_means'):
     target=FORM if ctl.get('bad_target') else LATER
     fid='mature-graph'
     cs=[{'kind':'DIFFERENTIATE','form':{'id':fid,'kind':'MEDIATOR','content':'A changing significance of exploration in relation to earlier experience.','cues':['material_surface:hue:red'],'enables':['TURN_OBJECT'] if ctl.get('bad_means') else [],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[],'source_form_refs':[ctl['aff'],target],'nondeclarative_representation_ref':'forged-representation' if ctl.get('bad_receipt') else receipt['id']},'source_links':[{'source_form_ref':target,'relation':'INHIBITS' if mode=='withhold' else 'RECRUITS','direction':'FROM_NEW_FORM'}]}]
   if phase=='revision':
    offers=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[]) if q['basis']['situated_relation_witness']['kind']=='RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES']
    if revision_mode=='single':self.assertEqual(offers,[])
    else:
     self.assertEqual(len(offers),1,offers);q=offers[0];b=q['basis'];self.assertEqual(b['source_form_ref'],'mature-graph');self.assertEqual(b['target_form_ref'],LATER)
     self.assertEqual(b['situated_relation_witness']['source_forms'],[ctl['aff'],LATER]);self.assertTrue(b['situated_relation_witness']['not_conscious_relation_object'])
     if revision_mode!='abstain':
      new='INHIBITS' if b['previous_relation']=='RECRUITS' else 'RECRUITS';self.assertIn(new,q['allowed_relations'])
      cs=[{'kind':'REVALUE_RELATION','relation_id':b['relation_ref'],'reconstitution_basis_ref':'forged-basis' if revision_mode=='forged' else q['basis_ref'],'new_relation':new}]
   if phase=='first-play' and ex['own_action']=='TURN_OBJECT':
    q,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_turn_object' and TERM in c.get('tags',[]) and c.get('source_actor')==aid]
    cs=[{'kind':'ADD_FORM','form':{'id':FORM,'kind':'MEDIATOR','content':'Acquired material exploration','cues':[TERM],'enables':['TURN_OBJECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':FORM,'nondeclarative_cue_ref':q['id']}]
   if phase=='second-play' and ex['own_action']=='INSPECT':
    signs=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_inspect' and TERM in c.get('tags',[]) and c.get('source_actor')==aid];self.assertTrue(signs)
    rows=[b for b in p['historically_possible_lived_affects'] if b['current_cue_ref'] in {q['id'] for q in signs} and b['object_affect_ref'] is None];self.assertEqual(len(rows),1,(signs,p['historically_possible_lived_affects']));b=rows[0];ctl['aff']=stable_id('lived_form_affect',{'actor':aid,'basis':b});cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'sensible attraction','personal_sense':PRIVATE,'course_orientation':'APPROACH'},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ctl['aff'],'nondeclarative_cue_ref':b['current_cue_ref']}]
   if phase=='private':
    rec=p.get('actual_private_rehearsal_analyst_only');self.assertTrue(rec)
    cs=[{'kind':'ADD_FORM','form':{'id':'early-graph','kind':'MEDIATOR','content':'An analytic hypothesis of nondeclarative attraction, not infant speech.','cues':[TERM],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[],'source_form_refs':[ctl['aff'],FORM],'nondeclarative_representation_ref':rec['id']},'source_links':[{'source_form_ref':FORM,'relation':'RECRUITS','direction':'FROM_NEW_FORM'}]}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
  def w():return r.ledger.world()[1]
  def a(who=aid):return r.ledger.actor(who)[1]
  def req(who,op,**kw):
   x=r.step(who,requested_action=op,**kw);self.assertEqual(x['status'],'PERFORMED',(who,op,x));return x
  def cold():
   nonlocal r,n
   snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));n=NeighborEncounter(r,'visitor',mii_module=mii)
  try:
   world,people=household_world();world['sites']['home']['food']=0.;world['holdings']['father']['food']=551.;h=habitat();world['material_objects']=deepcopy(h['material_objects']);world['material_objects']['third']=deepcopy(world['material_objects']['other']);third=world['material_objects']['third'];third['id']='third';third['ordinary_handling']['source_ref']='material:third';third['ordinary_handling']['initial']['face']=1
   world['material_objects']['fourth']=deepcopy(third);fourth=world['material_objects']['fourth'];fourth['id']='fourth';fourth['ordinary_handling']['source_ref']='material:fourth';fourth['ordinary_handling']['initial']['face']=0
   for key in ('home','workshop','hall'):world['sites'][key]['ordinary_surfaces']=h['sites'][key]['ordinary_surfaces']
   for obj in world['material_objects'].values():obj['ordinary_handling']['participants']=['mother','father','nadia','visitor']
   # A longer authored route window permits the later independent material
   # travel; no change to route rights after initialization.
   for e in world['ordinary_route_network']['edges']:e['last_clock']=1000
   for person in people:
    if person['id']=='mother':next(q for q in person['projects'] if q['id']=='care')['means'].append('CARRY_CHILD')
    if person['id'] in ('mother','father'):person['projects'].append({'id':'vocal:'+person['id'],'object':'vocal and care activity','means':['SPEAK','CARE','FEED'],'priority':.2,'cue_terms':['home'],'status':'active'})
   total=sum(world['accounts'].values());r.ledger.initialize(world,people)
   # Actual household material reproduction and bodily dependency, not an
   # invented childhood episode. Only father WORK and qualified return care
   # travel use actor-selected options; supporting acts are explicitly injected.
   req('mother','REST');ctl['phase']='work';self.assertEqual(r.step('father')['attempt'],'WORK');ctl['phase']='prepare';req('father','MOVE',object_ref='home');req('father','CONTRIBUTE_HOUSEHOLD_CASH',object_ref='household');req('father','CONTRIBUTE_HOUSEHOLD_FOOD',object_ref='household')
   req('mother','CARRY_CHILD',target=aid,object_ref='workshop');req('mother','BUY_HOUSEHOLD_FOOD',object_ref='household');self.assertEqual(_history(w())[-1][('household','mother')],1)
   req('mother','REST');ctl['phase']='return-home';x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('CARRY_CHILD','PERFORMED'),(x,ctl['selection']));ctl['phase']='prepare';req('mother','DELIVER_HOUSEHOLD_FOOD',object_ref='household');before=a()['body']['nutrition'];req('mother','FEED',target=aid);self.assertGreater(a()['body']['nutrition'],before);self.assertEqual(sum(w()['accounts'].values()),total)
   self.assertFalse(any(e['actor']==aid and e['action'] in ('MOVE','CARRY_CHILD') for e in w()['public_history']))
   # Explicit finite opening reserve (not manufactured by the early wage).
   # A registered ordinary care/feeding course consumes actual held food and
   # caregiver effort; these modeled periods do not invent daily scenes.
   start=w()['clock'];period_rows=[]
   for who,kind,hours in [('father','QUALIFIED_MATERIAL_FEEDING',2.),('mother','QUALIFIED_REPRODUCTIVE_CARE',2.)]:
    ref=r.register_historical_routine_source({'kind':kind,'actor':who,'location':'home','start_clock':start,'end_clock':start+800,'max_hours_per_active_day':hours,'description':'Authored finite ordinary care and provisioning course'})['source_ref']
    row={'kind':kind,'actor':who,'recipient':aid,'location':'home','source_ref':ref,'hours_per_active_day':hours,'provisional_exposure_fraction':1.}
    if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin='GIVER_HELD_FOOD',food_units_per_active_day=1.)
    period_rows.append(row)
   def provisioned(days,extra=()):
    while days:
     span=min(20,days);r.background(span,processes=[*period_rows,*extra]);days-=span
   provisioned(80);self.assertGreaterEqual(a()['body']['motor'],.2);self.assertLess(a()['body']['language'],.35);self.assertEqual(a()['projects'],[])
   n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in r.ledger.actors()}},request_id='geometry')
   self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');n.contribute('place','PLACE_OBJECT',target_object_ref='tile',destination='shelf');ctl['phase']='first-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'TURN_OBJECT');self.assertTrue(historical_form_standing(a(),a()['forms'][FORM]));self.assertEqual(len(a()['traces']),1)
   ctl['phase']='quiet';self.assertEqual(n.contribute('carry-first','CARRY_OBJECT',target_object_ref='tile',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('turn-other','TURN_OBJECT',target_object_ref='other')['status'],'PERFORMED');self.assertEqual(n.contribute('bring-other','CARRY_OBJECT',target_object_ref='other',destination='home')['status'],'PERFORMED')
   ctl['phase']='second-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'INSPECT');self.assertTrue(lived_affect_standing(a(),a()['forms'][ctl['aff']]));self.assertEqual(len(a()['traces']),2)
   ctl['phase']='quiet';self.assertEqual(n.contribute('carry-other','CARRY_OBJECT',target_object_ref='other',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('depart','LEAVE')['status'],'PERFORMED');r.step('father');r.step('father');cold()
   self.assertFalse(w()['neighbor_users']['visitor']['present']);self.assertFalse(offer_private_comparisons(a(),w()['clock'],'home',['WAIT','REST','ORIENT']));self.assertEqual(len(offer_nondeclarative_representations(a(),w()['clock'],'home',['WAIT'])),2)
   ctl['phase']='private';self.assertEqual(r.step(aid)['attempt'],'WAIT');oldtraces=deepcopy(a()['traces']);self.assertEqual(len(oldtraces),2);self.assertEqual(a()['body']['language'],0);self.assertTrue(historical_form_standing(a(),a()['forms']['early-graph']));self.assertEqual(a()['memories'],[]);cold()
   # Real independently responsive vocal episodes and embodied elapsed time,
   # using the existing R66 routine and admission rather than assigning language.
   ctl.update(phase='vocal',other=None);self.assertEqual(r.step(aid)['attempt'],'SIGNAL')
   fixture=early.EarlyOrdinaryPractice();proc=fixture.source(r,'SIGNAL',fixture.anchor(r,'SIGNAL'),100)
   provisioned(100,[proc]);print('AGE',a()['age_days'],a()['body'],flush=True)
   ctl.update(phase='vocal',other='father');self.assertEqual(r.step(aid)['coactor'],'SPEAK');provisioned(14)
   ctl['other']='mother';self.assertEqual(r.step(aid)['coactor'],'SPEAK');provisioned(450-a()['age_days'])
   for i in range(4):
    ctl.update(phase='vocal-rest',other=None);r.step(aid);r.step('father');r.step('mother')
    ctl.update(phase='vocal',other='father' if i%2==0 else 'mother');self.assertEqual(r.step(aid)['coactor'],'SPEAK');provisioned(14)
   self.assertEqual(a()['body']['language'],0 if mode=='no_language' else .35);self.assertGreater(a()['body']['nutrition'],.5);self.assertAlmostEqual(w()['holdings']['father']['food'],44.);self.assertAlmostEqual(sum(q['consumed_food_units'] for q in w()['material_provisioning_periods'] if q.get('giver')=='father'),506.);self.assertGreater(len(w()['reproductive_labor_periods']),20);self.assertEqual(a()['projects'],[]);self.assertEqual(a()['traces'],oldtraces);self.assertEqual(a()['memories'],[])
   cold();ctl['phase']='quiet';self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('third','CARRY_OBJECT',target_object_ref='third',destination='home')['status'],'PERFORMED')
   ctl['phase']='mature-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'TURN_OBJECT')
   if mode!='no_language':self.assertTrue(historical_form_standing(a(),a()['forms'][LATER]));self.assertEqual(len(a()['memories']),1)
   ctl['phase']='quiet';self.assertEqual(n.contribute('remove-third','CARRY_OBJECT',target_object_ref='third',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('depart-again','LEAVE')['status'],'PERFORMED');r.step('father');cold()
   pre=hashlib.sha256(canonical(w()).encode()).hexdigest();body=deepcopy(a()['body']);ctl['phase']='mixed'
   if mode not in ('no_language','no_mixed'):
    ctl['forge']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'MATURE_NONDECLARATIVE_UNISSUED_OR_CONFLICTING_COMPANION'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge']=False
   for mode_name,key,reason in [('wrong_target','bad_target','NONDECLARATIVE_RECONSTITUTION_UNREPRESENTED_SOURCE'),('forged_receipt','bad_receipt','NONDECLARATIVE_RECONSTITUTION_SOURCE'),('injected_means','bad_means','PRIVATE_COMPARISON_RECONSTITUTION_ONLY')]:
    if mode==mode_name:
     ctl[key]=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
     with self.assertRaisesRegex(ValueError,reason):r.step(aid)
     self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));print('REFUSED',mode,reason,flush=True);return
   self.assertEqual(r.step(aid)['attempt'],'WAIT');recs=[z for t in a()['traces'] for z in t.get('private_representations',[])];self.assertEqual(len(recs),1 if mode=='no_language' else 2)
   self.assertTrue(all(nondeclarative_representation_standing(a(),z) for z in recs));self.assertEqual(a()['relational_motifs'],[]);self.assertTrue(historical_form_standing(a(),a()['forms']['early-graph']))
   if mode in ('approach','withhold'):
    form=a()['forms']['mature-graph'];self.assertTrue(historical_form_standing(a(),form));self.assertEqual(form['enables'],[])
    self.assertEqual(form['historical_formation']['reconstitutive_current_witness']['kind'],'NONDECLARATIVE_REPRESENTATION')
    self.assertEqual(form['historical_formation']['reconstitutive_target_witnesses'][0]['form_ref'],LATER)
    intact=a()
    for cut in ('memory','trace','current-path','current-settlement'):
     bad=deepcopy(intact);ev=recs[-1]['event_ref']
     if cut=='memory':bad['memories']=[]
     elif cut=='trace':bad['traces']=[t for t in bad['traces'] if t['nondeclarative_source']['form_ref']!=ctl['aff']]
     elif cut=='current-path':bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=ev]
     else:bad['participation_history']=[p for p in bad['participation_history'] if p['event_ref']!=ev]
     self.assertFalse(historical_form_standing(bad,bad['forms']['mature-graph']),cut)
     self.assertTrue(historical_form_standing(bad,bad['forms'][LATER]),cut)
     if cut!='trace':self.assertTrue(historical_form_standing(bad,bad['forms']['early-graph']),cut)
    self.assertEqual(a(),intact)
   else:self.assertNotIn('mature-graph',a()['forms'])
   final_relation='INHIBITS' if mode=='withhold' else 'RECRUITS'
   if revision_mode:
    def edge(actor):return next(q for q in actor['links'] if q.get('source')=='mature-graph' and q.get('target')==LATER)
    original=deepcopy(edge(a()));self.assertEqual(original['relation'],final_relation);self.assertEqual(original.get('relational_history',[]),[])
    before_form=deepcopy(a()['forms']['mature-graph']);before_ids=set(a()['forms']);ctl['phase']='revision';cold()
    if revision_mode=='forged':
     snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
     with self.assertRaisesRegex(ValueError,'RECONSTITUTIVE_RELATION_REVISION_UNISSUED'):r.step(aid)
     self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));print('H46 REFUSED forged revision basis',flush=True);return
    events=[];prefix=[final_relation]
    for _ in range(2 if revision_mode=='twice' else 1):
     self.assertEqual(r.step(aid)['attempt'],'WAIT');cold();current=a();link=edge(current)
     if revision_mode in ('reverse','twice'):
      final_relation='INHIBITS' if final_relation=='RECRUITS' else 'RECRUITS';prefix.append(final_relation)
      history=link['relational_history'];events.append(history[-1]['event']);self.assertEqual(len(history),len(events))
      self.assertEqual(project_reconstitutive_relation_revisions(current,link)['relation'],final_relation)
     else:self.assertEqual(link,original)
     self.assertEqual(current['forms']['mature-graph'],before_form);self.assertEqual(set(current['forms']),before_ids);self.assertTrue(reconstitutive_link_standing(current,link));self.assertTrue(historical_form_standing(current,current['forms'][LATER]))
    # A failed later source chain preserves the valid earlier relation prefix.
    if events:
     intact=a()
     for i,ev in enumerate(events):
      for cut in ('path','settlement','private-record'):
       bad=deepcopy(intact)
       if cut=='path':bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=ev]
       elif cut=='settlement':bad['participation_history']=[p for p in bad['participation_history'] if p['event_ref']!=ev]
       else:
        for t in bad['traces']:
         if 'private_representations' in t:t['private_representations']=[q for q in t['private_representations'] if q['event_ref']!=ev]
       self.assertTrue(reconstitutive_link_standing(bad,edge(bad)),(i,cut));projected=project_reconstitutive_relation_revisions(bad,edge(bad));self.assertEqual(projected['relation'],prefix[i],(i,cut));self.assertEqual(len(projected['relational_history']),i);self.assertTrue(historical_form_standing(bad,bad['forms'][LATER]))
     self.assertEqual(a(),intact)
    print('H46',mode,revision_mode,original['relation'],final_relation,len(events),flush=True)
   cold();self.assertEqual(n.contribute('return-again','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('fourth','CARRY_OBJECT',target_object_ref='fourth',destination='home')['status'],'PERFORMED');ctl['phase']='final-play';x=n.independent_actor_beat(aid);expected='WAIT' if final_relation=='INHIBITS' or mode=='no_language' else 'TURN_OBJECT';self.assertEqual((x['attempt'],x['status']),(expected,'PERFORMED'),(x,ctl['active']))
   self.assertEqual(a()['projects'],[]);
   for phrase in (PRIVATE,'An analytic hypothesis of nondeclarative attraction','A changing significance of exploration'):
    for surface in (n.private_surface(n.new_private_profile()),a('father'),w()):self.assertNotIn(phrase,canonical(surface))
   self.assertNotIn(PRIVATE,canonical(n.private_surface(n.new_private_profile())));self.assertNotIn(PRIVATE,canonical(a('father')));self.assertNotIn(PRIVATE,canonical(w()));self.assertEqual(sum(w()['accounts'].values()),total);self.assertTrue(r.verify()['valid'])
   print('RESULT',json.dumps({'mode':mode,'age':a()['age_days'],'language':a()['body']['language'],'child_memories':len(a()['memories']),'child_projects':0,'representations':len(recs),'early_graph':True,'mature_graph':mode in ('approach','withhold'),'later':x['attempt'],'vocal_turns':len(a()['vocal_turn_experiences']),'actual_provisioned_units':sum(q['consumed_food_units'] for q in w()['material_provisioning_periods'] if q.get('giver')=='father'),'remaining_held_food':w()['holdings']['father']['food'],'care_periods':len(w()['reproductive_labor_periods']),'pre_mixed_world':pre,'pre_mixed_body':body},sort_keys=True),flush=True)
  finally:r.close()
 def test_whole_life(self):
  with tempfile.TemporaryDirectory() as d:
   for mode in ('withhold','approach','abstain','no_mixed','no_language','wrong_target','forged_receipt','injected_means'):
    with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
 def test_renewed_formative_sources_revalue_existing_relation(self):
  with tempfile.TemporaryDirectory() as d:
   for mode,revision in (('approach','reverse'),('withhold','reverse'),('approach','abstain'),('approach','single'),('approach','twice'),('approach','forged')):
    with self.subTest(mode=mode,revision=revision):self.arm(Path(d)/(mode+'-'+revision),mode,revision)
if __name__=='__main__':unittest.main()
