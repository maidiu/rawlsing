"""Actual product ancestry, differentiated access and later reconstitution.
Derived from HARMONIZER-B H35's independently exercised adult course.
Controlled semantic policy; no claim of live subjective experience.
"""
from pathlib import Path
import tempfile,shutil,json,unittest
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import offer_private_comparisons,private_comparison_standing,private_product_memory_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.historical_memory_access import restored_access_qualified
from neighbor_runtime import NeighborEncounter
import mii
OBJECT='The worked object was interesting to look at.'
HUMAN='The visitor spoke of a doorway in a story.'
FIRST='An imagined garden entered through the worked object.'
SECOND='An imagined place beyond that garden.'
RENEWED='The remembered starting points could mean something different now.'
FINAL='The object need not be explored again.'

class PrivateProductAccess(unittest.TestCase):
 def test_continuing_product_access_and_activity(self):
  ctl={'phase':'idle','mode':'seed','object':None,'offers':[]}
  def pick(p,op):
   rows=[q for q in p['practical_options'] if q['operation']==op and q['world_request'].get('material_object_ref')==ctl['object'] and q.get('project_id') is None]
   self.assertEqual(len(rows),1,rows);return {'task':'actor_attempt','practical_option_id':rows[0]['option_id']}
  def model(task,p):
   aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
   if task=='expression':
    for text in (OBJECT,HUMAN,FIRST,SECOND,RENEWED,FINAL):self.assertNotIn(text,canonical(p))
    return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if aid=='maker' and phase=='make':return {'task':task,'action':'MAKE_OBJECT','project_id':'make'}
    if aid!='person':return {'task':task,'action':'WAIT'}
    if phase=='inspect':return pick(p,'INSPECT')
    if phase=='receive':
     rows=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];self.assertEqual(len(rows),1);return {'task':task,'action':'ORIENT','focal_encounter_id':rows[0]['attention_id']}
    if phase=='final-activity':
     ctl['recruited']=[q['id'] for q in p['situated']['recruited']]
     return pick(p,'INSPECT') if 'origin' in ctl['recruited'] else {'task':task,'action':'WAIT'}
    if phase in ('imagine','second','renew','final-compare'):
     offers=p.get('private_comparison_options',[]);ctl['offers']=deepcopy(offers)
     source={'imagine':HUMAN,'second':FIRST,'renew':SECOND if mode=='wrong_source' else HUMAN,'final-compare':FIRST}[phase]
     def find(text):return [q for q in offers if q.get('remembered_content_hypothesis')==text and q.get('affect_ref') is None and not any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object'))]
     a=[q for q in offers if q.get('remembered_content_hypothesis')==source and 'lived_affect_object' in q];b=find(OBJECT)
     if phase=='final-compare' and not a:return {'task':task,'action':'WAIT'}
     self.assertEqual((len(a),len(b)),(1,1),(phase,offers));content={'imagine':FIRST,'second':SECOND,'renew':RENEWED,'final-compare':FINAL}[phase]
     return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':content}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if aid!='person':return {'task':task,'candidates':[]}
   if phase=='inspect' and ex['own_action']=='INSPECT':
    cue=next(q for q in ex['perceived_cues'] if q.get('material_object_ref')==ctl['object'] and q['kind']=='performed_inspect');ctl['object_episode']=next(q['id'] for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']);cs=[{'kind':'MEMORY','content':OBJECT,'cue_terms':['material_object']},{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':'Particular object significance','cues':['material_object'],'enables':['INSPECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[cue['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
   if phase=='receive':
    q=p.get('historically_possible_focal_encounter_memory');self.assertTrue(q);cs=[{'kind':'MEMORY','focal_encounter_ref':q['focal_encounter_ref'],'content':HUMAN,'cue_terms':['speech']}]
    b,=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='RECEIVED_SIGN' and b['object_affect_ref'] is None and b['current_cue_ref'] in [c['id'] for c in ex['perceived_cues'] if c['kind']=='visitor_speech']];cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Welcome','personal_sense':'Personal significance of received speech','course_orientation':'APPROACH'})
   if phase in ('imagine','second'):
    off=p['historically_possible_private_product_memory'];cs=[{**off,'cue_terms':[]}]
    b,=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='PRIVATE_COMPARISON'];self.assertTrue(b['cue_terms']);self.assertIn('speech',b['cue_terms']);cs.insert(0,{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Reconsideration '+phase,'personal_sense':'Different significance of earlier affect '+phase,'course_orientation':'NO_DIRECT_TENDENCY'})
    if phase=='second':
     rows=[q for q in p.get('historically_possible_memory_access_decreases',[]) if q['basis']['memory_ref']==ctl['first_id']];self.assertEqual(len(rows),1,rows)
     if mode!='no_loss':
      loss=deepcopy(rows[0]);
      if mode=='forge_loss':loss['basis']['private_product_origin_digest']='forged'
      cs.append(loss)
   if phase=='renew':
    rows=[q for q in p.get('historically_possible_memory_reaccess',[]) if q['basis']['memory_ref']==ctl['first_id']];self.assertEqual(len(rows),int(mode not in ('wrong_source','no_loss')),rows)
    if mode in ('restore','forge_restore'):
     q=deepcopy(rows[0]);
     if mode=='forge_restore':q['basis']['current_comparison_ref']='forged'
     cs=[q]
   if phase=='final-compare':
    rec=p.get('actual_private_rehearsal_analyst_only')
    if rec:
     prior=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['event_ref']==rec['comparison_sources'][0]['option']['memory_event_ref']];self.assertEqual(len(prior),1)
     cs=[{'kind':'DIFFERENTIATE','form':{'id':'later-inhibition','kind':'MEDIATOR','content':FINAL,'cues':['material_object'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['object_episode'],prior[0]['id']],'source_form_refs':['origin'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'origin','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(model))
  def rt(db):return ConstitutiveRuntime(str(db),semantic=svc)
  def mem(a,text):return next(m for m in a['memories'] if m.get('content')==text)
  def offered(a,text,clock):return any(q.get('remembered_content_hypothesis')==text for q in offer_private_comparisons(a,clock,a['location'],['WAIT','ORIENT']))
  def snap(r):return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  with tempfile.TemporaryDirectory() as d:
   seed=Path(d)/'seed';r=rt(seed)
   try:
    a=adult('person','Mara');a['projects']=[];a['body'].update(rest=.99,nutrition=.95);m=adult('maker','Maker');m['projects']=[{'id':'make','object':'ordinary worked things','means':['MAKE_OBJECT'],'status':'active'}];r.ledger.initialize(blank_world(),[a,m]);ctl['phase']='make';self.assertEqual(r.step('maker')['status'],'PERFORMED');ctl['object']=next(iter(r.ledger.world()[1]['material_objects']));ctl['phase']='inspect';self.assertEqual(r.step('person')['attempt'],'INSPECT');ctl['phase']='idle';self.assertEqual(r.step('person',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED');r.step('person',requested_action='REST');n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('workshop','home')},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('person','maker')}},request_id='geometry');self.assertEqual(n.contribute('arrive','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('remark','SAY',text='Imagine a doorway in a story.',target_actor_ref='person')['status'],'PERFORMED');ctl['phase']='receive';self.assertEqual(n.independent_actor_beat('person')['attempt'],'ORIENT');n.contribute('leave','LEAVE');ctl['phase']='idle';r.step('person',requested_action='REST');self.assertEqual(len(r.ledger.actor('person')[1]['memories']),2);baseline=snap(r)
   finally:r.close()
   for mode in ('restore','decline_restore','wrong_source','no_loss','forge_loss','forge_restore'):
    with self.subTest(mode=mode):
     db=Path(d)/mode;shutil.copyfile(seed,db);r=rt(db);ctl.update(phase='imagine',mode=mode)
     try:
      self.assertEqual(snap(r),baseline);self.assertEqual(r.step('person')['status'],'PERFORMED');a=r.ledger.actor('person')[1];first=mem(a,FIRST);ctl['first_id']=first['id'];self.assertTrue(private_product_memory_standing(a,'person',first));ctl['phase']='second'
      if mode=='forge_loss':
       before=snap(r)
       with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_DECREASE_UNQUALIFIED_HISTORY'):r.step('person')
       self.assertEqual(snap(r),before);print('H48 REFUSED',mode,flush=True);continue
      self.assertEqual(r.step('person')['status'],'PERFORMED');a=r.ledger.actor('person')[1];clock=r.ledger.world()[1]['clock'];self.assertTrue(private_product_memory_standing(a,'person',mem(a,FIRST)));self.assertTrue(private_product_memory_standing(a,'person',mem(a,SECOND)));self.assertEqual(offered(a,FIRST,clock),mode=='no_loss');self.assertTrue(offered(a,SECOND,clock));before=snap(r);r.close();r=rt(db);self.assertEqual(snap(r),before);ctl['phase']='renew'
      if mode=='forge_restore':
       before=snap(r)
       with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):r.step('person')
       self.assertEqual(snap(r),before);print('H48 REFUSED',mode,flush=True);continue
      self.assertEqual(r.step('person')['status'],'PERFORMED');a=r.ledger.actor('person')[1];clock=r.ledger.world()[1]['clock'];access=mode in ('restore','no_loss');self.assertEqual(offered(a,FIRST,clock),access);self.assertTrue(offered(a,SECOND,clock));self.assertTrue(private_product_memory_standing(a,'person',mem(a,SECOND)));self.assertTrue(private_product_memory_standing(a,'person',mem(a,FIRST)));transitions=[q['kind'] for q in mem(a,FIRST).get('accessibility_transitions',[])];ctl['phase']='idle';self.assertEqual(r.step('person',requested_action='MOVE',object_ref='home')['status'],'PERFORMED');ctl['phase']='final-compare';self.assertEqual(r.step('person')['status'],'PERFORMED');a=r.ledger.actor('person')[1];self.assertEqual('later-inhibition' in a['forms'],access);self.assertTrue(historical_form_standing(a,a['forms']['origin']))
      if access:self.assertTrue(historical_form_standing(a,a['forms']['later-inhibition']))
      forms=[f for f in a['forms'].values() if f.get('lived_affect')];self.assertEqual(sorted(f['lived_affect']['depth'] for f in forms),[1,2,3]);self.assertTrue(all(lived_affect_standing(a,f) for f in forms))
      if mode=='restore':
       intact=deepcopy(a);t=mem(a,FIRST)['accessibility_transitions'][-1];ev=t['event_ref'];bad=deepcopy(a);bad['evidence_paths']=[q for q in bad['evidence_paths'] if q['event']!=ev];clock=r.ledger.world()[1]['clock'];self.assertFalse(offered(bad,FIRST,clock));self.assertTrue(private_product_memory_standing(bad,'person',mem(bad,FIRST)));self.assertTrue(private_product_memory_standing(bad,'person',mem(bad,SECOND)));self.assertFalse(historical_form_standing(bad,bad['forms']['later-inhibition']));self.assertEqual(a,intact)
      before=snap(r);r.close();r=rt(db);self.assertEqual(snap(r),before);ctl['phase']='final-activity';x=r.step('person');self.assertEqual((x['attempt'],x['status']),('WAIT' if access else 'INSPECT','PERFORMED'),(x,ctl['recruited']));a=r.ledger.actor('person')[1];self.assertEqual(a['projects'],[]);self.assertEqual(a['possible_ends'],[]);self.assertTrue(r.verify()['valid']);ctl['phase']='idle';n=NeighborEncounter(r,'visitor',mii_module=mii);self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED');view=n.private_surface(n.new_private_profile());self.assertTrue(view['return_context']['intervening_life_not_disclosed'])
      for text in (FIRST,SECOND,RENEWED,FINAL):
       for surface in (r.ledger.world()[1],r.ledger.actor('maker')[1],view):self.assertNotIn(text,canonical(surface))
      print('H48 RESULT',json.dumps({'mode':mode,'access':access,'transitions':transitions,'product_standing':True,'recursive_depths':[1,2,3],'descendant_standing':True,'later_formation':access,'later':x['attempt'],'projects':0},sort_keys=True),flush=True)
     finally:r.close()
if __name__=='__main__':unittest.main()
