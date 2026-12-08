"""A-G21 compound material reproduction and preverbal re-presentation.
Actual owner world operations; controlled semantic hypotheses, not human or live provider."""
import unittest,tempfile,json,hashlib
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import canonical,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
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
TERM='material_surface:hue:blue';FORM='earlier-blue-exploration';LATER='later-shared-surface-making';LATER2='later-second-shared-making';PRIVATE='A private nonlinguistic affective hypothesis, not the child speaking.'

class WholeLife(unittest.TestCase):
 def arm(self,db,mode,saturate=False,plural_early=False):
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
    self.assertNotIn(PRIVATE,canonical(p));self.assertNotIn('nondeclarative_representation_option',canonical(p));return {'task':task,'surface':'Ordinary life.'}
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
    if phase=='mature-inspect':return pick(task,p,'INSPECT','third')
    if phase=='mature-play':return pick(task,p,'MARK_OBJECT','third','circle')
    if phase=='restore-private':
     if mode=='loss_only':return {'task':task,'action':'WAIT'}
     rows=p.get('nondeclarative_representation_options',[]);prim=[q for q in rows if q['source']['form_ref']==ctl['aff']];self.assertEqual(len(prim),1)
     cs=[q for q in p.get('mature_nondeclarative_companion_options',[]) if q['form_ref']==(LATER2 if mode=='wrong_source' else LATER)];self.assertEqual(len(cs),1)
     return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':prim[0]['rehearsal_id'],'mature_nondeclarative_companion_id':cs[0]['companion_id']}
    if phase=='paired':
     opts=p.get('private_comparison_options',[]);a,b=ctl['ids'];prim=[q for q in opts if q.get('private_motif_memory',{}).get('motif_ref')==a];comp=[q for q in opts if q.get('private_motif_memory',{}).get('motif_ref')==b];self.assertEqual(len(prim),1,opts);self.assertEqual(len(comp),1,opts)
     if mode=='no_comparison':return {'task':task,'action':'WAIT'}
     return {'task':task,'action':'WAIT','private_rehearsal_id':prim[0]['rehearsal_id'],'private_rehearsal_companion_id':comp[0]['rehearsal_id'],'private_rehearsal_content':'A later consideration of two earlier private activities'}
    if phase in ('mixed','mixed2'):
     rows=p.get('nondeclarative_representation_options',[]);prim=[q for q in rows if q['source']['form_ref']==ctl['aff']];self.assertEqual(len(prim),1)
     cs=[q for q in p.get('mature_nondeclarative_companion_options',[]) if q['form_ref']==(LATER if phase=='mixed' else LATER2)]
     if mode=='no_language':self.assertEqual(cs,[]);return {'task':task,'action':'WAIT'}
     self.assertEqual(len(cs),1,(p['actor']['body'],cs));self.assertGreaterEqual(p['actor']['body']['language'],.35)
     if mode=='no_mixed':return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':prim[0]['rehearsal_id']}
     return {'task':task,'action':'WAIT','nondeclarative_rehearsal_id':prim[0]['rehearsal_id'],'mature_nondeclarative_companion_id':'forged' if ctl.get('forge') else cs[0]['companion_id']}
    if phase=='second-mark':return pick(task,p,'MARK_OBJECT','fourth','circle')
    if phase=='final-play':
     active={q['id'] for q in p['situated']['recruited']};ctl['active']=sorted(active);ctl['antagonisms']=deepcopy(p['situated']['antagonisms']);ctl['currents']=deepcopy(p['situated']['currents'])
     return pick(task,p,'MARK_OBJECT','fifth','circle') if LATER in active and mode!='voluntary_wait' else {'task':task,'action':'WAIT'}
    if phase=='recursive-outward':
     ctl['active']={q['id'] for q in p['situated']['recruited']};ctl['currents']=deepcopy(p['situated']['currents'])
     return pick(task,p,'TURN_OBJECT','third') if ctl['third_aff'] in ctl['active'] else {'task':task,'action':'WAIT'}
    if phase=='first-play':return pick(task,p,'TURN_OBJECT','tile')
    if phase in ('second-play','trace-extra'):return pick(task,p,'INSPECT','other')
    if phase in ('private','private-next'):
     self.assertLess(p['actor']['body']['language'],.35);self.assertFalse(p.get('private_comparison_options'));self.assertFalse(p.get('private_rehearsal_options'))
     rows=p.get('nondeclarative_representation_options',[]);prim=[q for q in rows if q['source']['form_ref']==(ctl['plural'] if phase=='private-next' else ctl['aff'])];other=[q for q in rows if q['source']['form_ref']==(ctl['first_aff'] if plural_early else FORM)];self.assertEqual(len(prim),1,rows);self.assertEqual(len(other),1,rows)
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
   if phase in ('mature-play','second-mark') and ex['own_action']=='MARK_OBJECT':
    # Different independently present object, same feature only after actual turn.
    q,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_mark_object' and c.get('source_actor')==aid]
    cs=[{'kind':'ADD_FORM','form':{'id':LATER if phase=='mature-play' else LATER2,'kind':'MEDIATOR','content':'Later acquired making on a shared surface','cues':['material_surface:marked:yes'],'enables':['MARK_OBJECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'MEMORY','content':'My recent own addition to this already marked surface','cue_terms':['material_surface:marked:yes']} ] if mode!='no_language' else []
   if phase in ('mixed','mixed2'):
    target=LATER if phase=='mixed' else LATER2;pol='APPROACH' if phase=='mixed' else 'WITHHOLD';receipt=p.get('actual_private_rehearsal_analyst_only');self.assertTrue(receipt and receipt.get('mature_memory_companion'));ms=[q for q in p['historically_possible_affective_motifs'] if q['basis'].get('source_kind')=='NONDECLARATIVE_REPRESENTATION' and q['basis']['source_forms']==[ctl['aff'],target]];self.assertEqual(len(ms),1,ms);b=ms[0]
    cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','affective_motif_basis_ref':b['basis_ref'],'motif':{'source_forms':b['basis']['source_forms'],'locations':['home'],'cue_terms':[],'effects':[{'kind':'RELATION_MEDIATION','source':ctl['aff'],'target':target,'relation':'SUPPORTS' if pol=='APPROACH' else 'INHIBITS','mediated_action':'MARK_OBJECT','polarity':pol}]}},{'kind':'MEMORY','content':'My own earlier private comparison','cue_terms':[],'private_motif_memory_basis_ref':'forged' if ctl.get('forge_memory') else b['basis_ref']}]
   if phase=='paired':
    ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='REORGANIZE_RELATIONAL_MOTIF'];aff=[q for q in p['historically_possible_lived_affects'] if q.get('affective_motif_objects')];self.assertEqual(len(ms),0 if mode=='no_comparison' else 2,ms);self.assertEqual(len(aff),0 if mode=='no_comparison' else 1,aff)
    if aff and mode!='abstain':cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':aff[0],'affect_name':'Contradictory significance of earlier private organization','personal_sense':PRIVATE,'course_orientation':'NO_DIRECT_TENDENCY'}]
    changes={'both':{1:'APPROACH'},'oppose':{0:'WITHHOLD'},'swap':{0:'WITHHOLD',1:'APPROACH'}}.get(mode,{})
    for idx,pol in changes.items():
     b,=[q for q in ms if q['basis']['motif_ref']==ctl['ids'][idx]];cs.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':ctl['ids'][idx],'affective_motif_revision_basis_ref':b['basis_ref'],'new_relation':'SUPPORTS' if pol=='APPROACH' else 'INHIBITS','new_polarity':pol})
   if phase=='paired':
    offers=p.get('historically_possible_memory_access_decreases',[])
    self.assertEqual(len(offers),2,offers)
    if mode!='no_loss':
     q,=[q for q in offers if q['basis']['memory_ref']==ctl['memory_A']];q=deepcopy(q)
     if ctl.get('forge_access'):q['basis']['private_origin_digest']='forged'
     cs.append(q)
   if phase=='restore-private':
    offers=p.get('historically_possible_memory_reaccess',[])
    self.assertEqual(len(offers),int(mode in ('restore','decline_restore')),offers)
    if mode=='restore':
     q=deepcopy(offers[0]);self.assertEqual(q['basis']['memory_ref'],ctl['memory_A'])
     if ctl.get('forge_restore'):q['basis']['current_representation_ref']='forged'
     cs.append(q)
   if phase=='first-play' and ex['own_action']=='TURN_OBJECT':
    q,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_turn_object' and TERM in c.get('tags',[]) and c.get('source_actor')==aid]
    cs=[{'kind':'ADD_FORM','form':{'id':FORM,'kind':'MEDIATOR','content':'Acquired material exploration','cues':[TERM],'enables':['TURN_OBJECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':FORM,'nondeclarative_cue_ref':q['id']}]
    if plural_early:
     b,=[b for b in p['historically_possible_lived_affects'] if b['current_cue_ref']==q['id'] and b['object_affect_ref'] is None]
     ctl['first_aff']=stable_id('lived_form_affect',{'actor':aid,'basis':b})
     cs.extend([{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Significance of own turning','personal_sense':PRIVATE,'course_orientation':'WITHHOLD'},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ctl['first_aff'],'nondeclarative_cue_ref':q['id']}])
   if phase=='second-play' and ex['own_action']=='INSPECT':
    signs=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_inspect' and TERM in c.get('tags',[]) and c.get('source_actor')==aid];self.assertTrue(signs)
    rows=[b for b in p['historically_possible_lived_affects'] if b['current_cue_ref'] in {q['id'] for q in signs} and b['object_affect_ref'] is None];self.assertEqual(len(rows),1,(signs,p['historically_possible_lived_affects']));b=rows[0];ctl['aff']=stable_id('lived_form_affect',{'actor':aid,'basis':b});cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'sensible attraction','personal_sense':PRIVATE,'course_orientation':'APPROACH'},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ctl['aff'],'nondeclarative_cue_ref':b['current_cue_ref']}]
   if phase=='trace-extra' and ex['own_action']=='INSPECT':
    q,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')==aid]
    ident='additional-sensible-occasion-'+str(ctl['trace_index'])
    cs=[{'kind':'ADD_FORM','form':{'id':ident,'kind':'MEDIATOR','content':'A particular further encounter with this surface','cues':[TERM],'enables':['INSPECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id']],'prior_episode_refs':[],'source_form_refs':[]}},{'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ident,'nondeclarative_cue_ref':q['id']}]
   if phase in ('private','private-next'):
    self.assertTrue(p.get('actual_private_rehearsal_analyst_only'))
    if plural_early:
     b,=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='NONDECLARATIVE_REPRESENTATION' and b.get('plural_affective_objects')]
     self.assertEqual({q['form_ref'] for q in b['plural_affective_objects']},{ctl['first_aff'],ctl['plural'] if phase=='private-next' else ctl['aff']})
     self.assertTrue(b['no_new_world_sign_or_proposition']);self.assertIsNone(b['current_cue_ref'])
     ref=stable_id('lived_form_affect',{'actor':aid,'basis':b});ctl['third_aff' if phase=='private-next' else 'plural']=ref
     if not ctl.get('abstain_early'):
      cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Changed sensible relationship','personal_sense':PRIVATE,'course_orientation':'NO_DIRECT_TENDENCY','recruitment_terms':['forged'] if ctl.get('forge_early') else [TERM] if mode in ('early_recursive','early_recursive_abstain') else b['cue_terms'][:1]}]
      if mode=='early_recursive_abstain' and phase=='private-next':cs=[]
      elif mode in ('early_recursive','early_recursive_abstain'):cs.append({'kind':'TRACE','content':'','cue_terms':[],'nondeclarative_form_ref':ref,'nondeclarative_representation_ref':'forged' if ctl.get('forge_trace') else b['private_comparison_ref']})
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
  def w():return r.ledger.world()[1]
  def a(who=aid):return r.ledger.actor(who)[1]
  def req(who,op,**kw):
   x=r.step(who,requested_action=op,**kw);self.assertEqual(x['status'],'PERFORMED',(who,op,x));return x
  def cold():
   nonlocal r,n
   snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));n=NeighborEncounter(r,'visitor',mii_module=mii)
  def wait_for_traces(*refs):
   if not saturate:return
   ctl['phase']='quiet'
   for _ in range(20):
    opts=offer_nondeclarative_representations(a(),w()['clock'],a()['location'],['WAIT'])
    if set(refs)<={q['source']['form_ref'] for q in opts}:return
    self.assertEqual(r.step(aid)['attempt'],'WAIT')
   self.fail('Previously acquired traces never became available together')
  try:
   world,people=household_world();world['sites']['home']['food']=0.;world['holdings']['father']['food']=551.;h=habitat();world['material_objects']=deepcopy(h['material_objects']);world['material_objects']['third']=deepcopy(world['material_objects']['other']);third=world['material_objects']['third'];third['id']='third';third['ordinary_handling']['source_ref']='material:third';third['ordinary_handling']['initial']['face']=1
   world['material_objects']['fourth']=deepcopy(third);fourth=world['material_objects']['fourth'];fourth['id']='fourth';fourth['ordinary_handling']['source_ref']='material:fourth';fourth['ordinary_handling']['initial']['face']=1
   world['material_objects']['fifth']=deepcopy(fourth);world['material_objects']['fifth']['id']='fifth';world['material_objects']['fifth']['ordinary_handling']['source_ref']='material:fifth'
   for key in ('home','workshop','hall'):world['sites'][key]['ordinary_surfaces']=h['sites'][key]['ordinary_surfaces']
   for obj in world['material_objects'].values():
    obj['ordinary_handling']['participants']=['mother','father','nadia','visitor'];obj['ordinary_handling']['marking']={'markers':['mother','father','nadia','visitor'],'erasers':['father','nadia'],'forms':['circle','wave','dot'],'capacity':3,'budget':4}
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
   self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');n.contribute('place','PLACE_OBJECT',target_object_ref='tile',destination='shelf');ctl['phase']='first-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'TURN_OBJECT');self.assertTrue(historical_form_standing(a(),a()['forms'][FORM]));self.assertEqual(len(a()['traces']),2 if plural_early else 1)
   ctl['phase']='quiet';self.assertEqual(n.contribute('carry-first','CARRY_OBJECT',target_object_ref='tile',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('turn-other','TURN_OBJECT',target_object_ref='other')['status'],'PERFORMED');self.assertEqual(n.contribute('bring-other','CARRY_OBJECT',target_object_ref='other',destination='home')['status'],'PERFORMED')
   ctl['phase']='second-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'INSPECT');self.assertTrue(lived_affect_standing(a(),a()['forms'][ctl['aff']]));self.assertEqual(len(a()['traces']),3 if plural_early else 2)
   if saturate:
    for i in range(13):
     ctl.update(phase='trace-extra',trace_index=i);self.assertEqual(n.independent_actor_beat(aid)['attempt'],'INSPECT')
     ctl['phase']='quiet';req(aid,'REST')
    self.assertEqual(len(a()['traces']),15)
   ctl['phase']='quiet';self.assertEqual(n.contribute('carry-other','CARRY_OBJECT',target_object_ref='other',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('depart','LEAVE')['status'],'PERFORMED');r.step('father');r.step('father');cold()
   self.assertFalse(w()['neighbor_users']['visitor']['present']);self.assertFalse(offer_private_comparisons(a(),w()['clock'],'home',['WAIT','REST','ORIENT']));self.assertEqual(len(offer_nondeclarative_representations(a(),w()['clock'],'home',['WAIT'])),12 if saturate else (3 if plural_early else 2))
   wait_for_traces(FORM,ctl['aff']);ctl['phase']='private'
   if plural_early:
    parents={f:deepcopy(a()['forms'][f]) for f in (ctl['first_aff'],ctl['aff'])}
    ctl['forge_early']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNQUALIFIED_RECRUITMENT_TERMS'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_early']=False
    ctl['abstain_early']=mode=='early_abstain'
    if mode in ('early_recursive','early_recursive_abstain'):
     ctl['forge_trace']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
     with self.assertRaisesRegex(ValueError,'NONDECLARATIVE_TRACE_UNQUALIFIED_RECEIPT'):r.step(aid)
     self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_trace']=False
   self.assertEqual(r.step(aid)['attempt'],'WAIT');oldtraces=deepcopy(a()['traces']);self.assertEqual(len(oldtraces),15 if saturate else (4 if mode in ('early_recursive','early_recursive_abstain') else (3 if plural_early else 2)));self.assertEqual(a()['body']['language'],0);cold()
   if plural_early:
    self.assertEqual(a()['memories'],[]);self.assertEqual(a()['projects'],[])
    for f,parent in parents.items():self.assertEqual(a()['forms'][f],parent)
    if mode=='early_abstain':self.assertNotIn(ctl['plural'],a()['forms']);return
    f=a()['forms'][ctl['plural']];self.assertEqual(f['lived_affect']['depth'],2);self.assertTrue(lived_affect_standing(a(),f))
    for removed in parents:
     bad=deepcopy(a());bad['traces']=[t for t in bad['traces'] if t.get('nondeclarative_source',{}).get('form_ref')!=removed]
     self.assertEqual(len(bad['traces']),len(a()['traces'])-1);self.assertFalse(lived_affect_standing(bad,f))
     for parent in parents:self.assertTrue(lived_affect_standing(bad,bad['forms'][parent]))
     bad=deepcopy(a());bad['forms'].pop(removed);self.assertFalse(lived_affect_standing(bad,f))
     for remaining in set(parents)-{removed}:self.assertTrue(lived_affect_standing(bad,bad['forms'][remaining]))
    print('PREVERBAL_PLURAL',json.dumps({'parents':len(parents),'depth':2,'language':a()['body']['language'],'memories':len(a()['memories']),'projects':len(a()['projects'])}),flush=True)
    if mode in ('early_recursive','early_recursive_abstain'):
     t,=[t for t in a()['traces'] if t.get('nondeclarative_source',{}).get('form_ref')==ctl['plural']]
     self.assertIsNone(t['nondeclarative_source']['cue_ref']);self.assertEqual(t['content'],'')
     ctl['phase']='quiet';self.assertEqual(r.step(aid)['attempt'],'WAIT');cold()
     ctl['phase']='private-next';self.assertEqual(r.step(aid)['attempt'],'WAIT');cold()
     formed=mode=='early_recursive'
     if formed:
      further=a()['forms'][ctl['third_aff']];self.assertEqual(further['lived_affect']['depth'],3);self.assertTrue(lived_affect_standing(a(),further))
      bad=deepcopy(a());bad['traces']=[x for x in bad['traces'] if x['id']!=t['id']];self.assertTrue(lived_affect_standing(bad,f));self.assertFalse(lived_affect_standing(bad,further))
     else:self.assertNotIn(ctl['third_aff'],a()['forms'])
     self.assertEqual(a()['memories'],[]);self.assertEqual(a()['projects'],[]);self.assertEqual(a()['body']['language'],0)
     self.assertTrue(r.verify()['valid']);self.assertNotIn(PRIVATE,canonical(w()));self.assertNotIn(PRIVATE,canonical(a('father')))
     print('PREVERBAL_RECURSION',json.dumps({'depth':3 if formed else 2,'traces':len(a()['traces']),'language':0,'memories':0,'projects':0}),flush=True)
     ctl['phase']='quiet';self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('bring-third','CARRY_OBJECT',target_object_ref='third',destination='home')['status'],'PERFORMED');cold()
     before=hashlib.sha256(canonical(w()).encode()).hexdigest();before_body=deepcopy(a()['body']);self.assertEqual(ordinary_object_state(w(),w()['material_objects']['third'])['face'],1)
     ctl['phase']='recursive-outward';x=n.independent_actor_beat(aid);self.assertEqual((x['attempt'],x['status']),('TURN_OBJECT' if formed else 'WAIT','PERFORMED'));self.assertEqual(ctl['third_aff'] in ctl['active'],formed)
     self.assertEqual(any(c.get('kind')=='LIVED_AFFECT_CURRENT' and c.get('ref')==ctl['third_aff'] and c.get('depth')==3 for c in ctl['currents']),formed)
     self.assertEqual(ordinary_object_state(w(),w()['material_objects']['third'])['face'],0 if formed else 1);self.assertEqual(a()['projects'],[]);self.assertEqual(a()['body']['language'],0)
     print('PREVERBAL_OUTWARD',json.dumps({'formed':formed,'attempt':x['attempt'],'face':ordinary_object_state(w(),w()['material_objects']['third'])['face'],'pre_world':before,'pre_body':before_body},sort_keys=True),flush=True)
     self.assertTrue(r.verify()['valid']);self.assertNotIn(PRIVATE,canonical(w()));self.assertNotIn(PRIVATE,canonical(a('father')))
     return before,before_body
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
   cold();ctl['phase']='quiet';self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('mark-third','MARK_OBJECT',target_object_ref='third',destination='wave')['status'],'PERFORMED');self.assertEqual(n.contribute('third','CARRY_OBJECT',target_object_ref='third',destination='home')['status'],'PERFORMED');req('father','MARK_OBJECT',object_ref='third',target='dot')
   ctl['phase']='mature-inspect';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'INSPECT');ctl['phase']='mature-play';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'MARK_OBJECT');hist=w()['material_objects']['third']['ordinary_handling_history'];self.assertEqual([q['participant_kind'] for q in hist if q['operation']=='MARK_OBJECT'],['HUMAN','ACTOR','ACTOR']);self.assertEqual(w()['material_objects']['third']['ordinary_state']['marks'][1],['wave','dot','circle'])
   if mode!='no_language':self.assertTrue(historical_form_standing(a(),a()['forms'][LATER]));self.assertEqual(len(a()['memories']),1)
   ctl['phase']='quiet';self.assertEqual(n.contribute('remove-third','CARRY_OBJECT',target_object_ref='third',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('depart-again','LEAVE')['status'],'PERFORMED');r.step('father');cold()
   from um_sorok_organism.relational_metabolism import private_motif_memory_witness
   wait_for_traces(ctl['aff']);ctl['phase']='mixed';ctl['forge_memory']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
   with self.assertRaisesRegex(ValueError,'PRIVATE_MOTIF_MEMORY_UNQUALIFIED_SOURCE'):r.step(aid)
   self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_memory']=False;self.assertEqual(r.step(aid)['attempt'],'WAIT');self.assertEqual(len(a()['relational_motifs']),1)
   cold();ctl['phase']='quiet';self.assertEqual(n.contribute('return-again','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('mark-fourth','MARK_OBJECT',target_object_ref='fourth',destination='dot')['status'],'PERFORMED');self.assertEqual(n.contribute('fourth','CARRY_OBJECT',target_object_ref='fourth',destination='home')['status'],'PERFORMED');ctl['phase']='second-mark';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'MARK_OBJECT');self.assertTrue(historical_form_standing(a(),a()['forms'][LATER2]))
   ctl['phase']='quiet';self.assertEqual(n.contribute('remove-fourth','CARRY_OBJECT',target_object_ref='fourth',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('depart-third','LEAVE')['status'],'PERFORMED');r.step('father');cold();wait_for_traces(ctl['aff']);ctl['phase']='mixed2';self.assertEqual(r.step(aid)['attempt'],'WAIT')
   motifs=a()['relational_motifs'];self.assertEqual(len(motifs),2);ctl['ids']=[m['id'] for m in motifs];self.assertEqual([project_affective_motif(a(),m)['effects'][0]['polarity'] for m in motifs],['APPROACH','WITHHOLD']);mems=[m for m in a()['memories'] if m.get('private_motif_memory')];self.assertEqual(len(mems),2);self.assertTrue(all(private_motif_memory_witness(a(),m,m['private_motif_memory']['motif_ref'])==m['private_motif_memory'] for m in mems))
   ctl['memory_A']=mems[0]['id'];ctl['memory_B']=mems[1]['id']
   pre=hashlib.sha256(canonical(w()).encode()).hexdigest();body=deepcopy(a()['body']);ctl['phase']='paired'
   if mode!='no_loss':
    ctl['forge_access']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_DECREASE_UNQUALIFIED_HISTORY'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_access']=False
   self.assertEqual(r.step(aid)['attempt'],'WAIT');motifs=a()['relational_motifs'];expected={'both':['APPROACH','APPROACH'],'oppose':['WITHHOLD','WITHHOLD'],'swap':['WITHHOLD','APPROACH']}.get(mode,['APPROACH','WITHHOLD']);self.assertEqual([project_affective_motif(a(),m)['effects'][0]['polarity'] for m in motifs],expected)
   vals=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('affective_motif_objects')];self.assertEqual(len(vals),0 if mode in ('abstain','no_comparison') else 1)
   if vals:
    self.assertTrue(lived_affect_standing(a(),vals[0]));bad=deepcopy(a());bad['memories']=[m for m in bad['memories'] if m['id']!=mems[-1]['id']];self.assertFalse(lived_affect_standing(bad,vals[0]));self.assertTrue(affective_motif_origin_standing(bad,motifs[0]));self.assertTrue(affective_motif_origin_standing(bad,motifs[1]))
   def memory(actor,k='A'):return next(m for m in actor['memories'] if m['id']==ctl['memory_'+k])
   def offered(actor,k='A'):
    return any(q['memory_ref']==ctl['memory_'+k] for q in offer_private_comparisons(actor,w()['clock'],actor['location'],['WAIT','ORIENT']))
   self.assertEqual(offered(a()),mode=='no_loss');self.assertTrue(offered(a(),'B'))
   self.assertEqual(memory(a())['content'],mems[0]['content']);self.assertEqual(memory(a())['private_motif_memory'],mems[0]['private_motif_memory'])
   self.assertTrue(lived_affect_standing(a(),vals[0]));self.assertTrue(all(affective_motif_origin_standing(a(),m) for m in motifs))
   cold();wait_for_traces(ctl['aff']);ctl['phase']='restore-private'
   if mode=='restore':
    ctl['forge_restore']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_restore']=False
   self.assertEqual(r.step(aid)['attempt'],'WAIT');self.assertEqual(offered(a()),mode in ('restore','no_loss'));self.assertTrue(offered(a(),'B'))
   if mode=='restore':
    t=memory(a())['accessibility_transitions'][-1];bad=deepcopy(a());bad['evidence_paths']=[q for q in bad['evidence_paths'] if q['event']!=t['event_ref']]
    self.assertFalse(offered(bad));self.assertTrue(lived_affect_standing(bad,vals[0]));self.assertTrue(all(affective_motif_origin_standing(bad,m) for m in motifs))
   self.assertTrue(lived_affect_standing(a(),vals[0]));self.assertTrue(all(affective_motif_origin_standing(a(),m) for m in motifs));access=offered(a());kinds=[t['kind'] for t in memory(a()).get('accessibility_transitions',[])]
   cold();ctl['phase']='quiet';self.assertEqual(n.contribute('return-fourth','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('mark-fifth','MARK_OBJECT',target_object_ref='fifth',destination='dot')['status'],'PERFORMED');self.assertEqual(n.contribute('fifth','CARRY_OBJECT',target_object_ref='fifth',destination='home')['status'],'PERFORMED');ctl['phase']='final-play';x=n.independent_actor_beat(aid);self.assertEqual(x['attempt'],'WAIT' if mode in ('oppose','voluntary_wait') else 'MARK_OBJECT',(x,ctl['active']));self.assertEqual(x['status'],'PERFORMED');conflicts=[q for q in ctl['antagonisms'] if q['action']=='MARK_OBJECT'];self.assertEqual(bool(conflicts),len(set(expected))==2);self.assertEqual(w()['material_objects']['fifth']['ordinary_state']['marks'][1],['dot'] if x['attempt']=='WAIT' else ['dot','circle'])
   self.assertEqual(a()['projects'],[]);self.assertNotIn(PRIVATE,canonical(n.private_surface(n.new_private_profile())));self.assertNotIn(PRIVATE,canonical(a('father')));self.assertNotIn(PRIVATE,canonical(w()));self.assertEqual(sum(w()['accounts'].values()),total);self.assertTrue(r.verify()['valid'])
   print('RESULT',json.dumps({'mode':mode,'saturated_traces':saturate,'access':access,'transitions':kinds,'age':a()['age_days'],'language':a()['body']['language'],'child_projects':0,'private_motif_memories':len(mems),'pair_valuation':bool(vals),'polarity':expected,'opposed':bool(conflicts),'later':x['attempt'],'fifth_marks':w()['material_objects']['fifth']['ordinary_state']['marks'][1],'actual_provisioned_units':sum(q['consumed_food_units'] for q in w()['material_provisioning_periods'] if q.get('giver')=='father'),'pre_world':pre,'pre_body':body},sort_keys=True),flush=True)
  finally:r.close()
 def test_whole_life(self):
  with tempfile.TemporaryDirectory() as d:
   for mode in ('restore','loss_only','wrong_source','decline_restore','no_loss'):
    with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
 def test_continuing_child_saturated_trace_history(self):
  with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'saturated','restore',saturate=True)
 def test_preverbal_plural_affective_formation(self):
  with tempfile.TemporaryDirectory() as d:
   for mode in ('restore','early_abstain'):
    with self.subTest(mode=mode):self.arm(Path(d)/mode,mode,plural_early=True)
 def test_preverbal_private_product_trace_recursion(self):
  with tempfile.TemporaryDirectory() as d:
   outcomes=[self.arm(Path(d)/mode,mode,plural_early=True) for mode in ('early_recursive','early_recursive_abstain')]
   self.assertEqual(outcomes[0],outcomes[1])
if __name__=='__main__':unittest.main()
