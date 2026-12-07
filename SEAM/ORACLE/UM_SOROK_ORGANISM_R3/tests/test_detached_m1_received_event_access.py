"""Renewed reception may occasion optional recall, not knowledge or identical meaning."""
import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import received_event_memory_standing,private_product_memory_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.historical_memory_access import restored_access_qualified
from test_detached_m1_received_event_memory import PAST,RECEIVED,PRIVATE
EARLIER='The earlier comparison has its own history.'

class ReceivedAccess(unittest.TestCase):
 def arm(self,db,domain,mode):
  ctl={'phase':'origin'}; aid='person';other='other';op='REST' if domain=='social' else 'MAKE_OBJECT';accessible=mode in ('restore','no-loss')
  def callback(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('origin','later'):
     if phase=='later' and 'withdrawal' in {q['id'] for q in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
     options=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='ordinary'];self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
    if phase in ('compare','final'):
     rows=p.get('private_comparison_options',[]);a=[q for q in rows if q.get('lived_attempt_memory') and q.get('remembered_content_hypothesis')==PAST and q.get('affect_ref') is None];b=[q for q in rows if q.get('received_event_memory') and q.get('remembered_content_hypothesis')==RECEIVED]
     if phase=='final' and not accessible:self.assertFalse(b);return {'task':task,'action':'WAIT'}
     self.assertEqual((len(a),len(b)),(1,1),(a,b));return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':EARLIER if phase=='compare' else PRIVATE}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='origin' and ex.get('own_action')=='SPEAK':
    offer=p['historically_possible_lived_attempt_memory'];ctl['origin']=offer['lived_attempt_memory_ref'];sign=next(c for c in ex['perceived_cues'] if c.get('source_actor')==aid and c['kind']=='performed_speak')
    cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':PAST,'cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','lived_attempt_memory_ref':ctl['origin'],'content':PAST,'cue_terms':[]}]
   if phase=='observe':
    self.assertIsNone(ex['own_action']);offers=p.get('historically_possible_received_event_memories',[]);self.assertTrue(offers);cs=[{'kind':'MEMORY','received_event_memory_ref':offers[0]['received_event_memory_ref'],'content':RECEIVED,'cue_terms':[]}]
   if phase=='compare':
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec);offers=[q for q in p.get('historically_possible_memory_access_decreases',[]) if q['basis']['memory_ref']==ctl['memory']];self.assertEqual(len(offers),1,offers)
    cs=[{'kind':'MEMORY','private_product_ref':rec['id'],'content':EARLIER,'cue_terms':[]}]+(offers if mode!='no-loss' else [])
   if phase=='renew':
    offers=[q for q in p.get('historically_possible_memory_reaccess',[]) if q['basis']['memory_ref']==ctl['memory']];self.assertNotIn(RECEIVED,canonical(offers));self.assertEqual(len(offers),int(mode in ('restore','decline','forge')),offers)
    ctl['renew_seen']=True
    if mode in ('restore','forge'):
     proposal=deepcopy(offers[0]);self.assertIsNone(ex['own_action'])
     if mode=='forge':proposal['basis']['renewed_reception']['source_actor']='fabricated'
     cs=[proposal]
   if phase=='final' and accessible:
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    cs=[{'kind':'ADD_FORM','form':{'id':'withdrawal','kind':'MEDIATOR','content':PRIVATE,'cues':['speak'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['origin']],'source_form_refs':['origin'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'origin','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
   return {'task':task,'candidates':cs}
  service=ValidatingSemanticService(CallbackLLMProvider(callback));r=ConstitutiveRuntime(str(db),semantic=service)
  def a():return r.ledger.actor(aid)[1]
  def mem(owner,content):return next(q for q in owner['memories'] if q['content']==content)
  def snap():return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  try:
   w=blank_world();people=[adult(aid,'Person'),adult(other,'Other'),adult('third','Third')]
   for q in people:q['body'].update(rest=1.,nutrition=.99)
   people[0]['projects']=[{'id':'ordinary','object':'ordinary conversation','means':['SPEAK'],'status':'active'}]
   if domain=='material':
    w['sites']['home'].update(stock=12,material_use_grants=[other,'third']);
    for q in people[1:]:q['projects']=[{'id':'make','object':'ordinary production','means':['MAKE_OBJECT'],'status':'active'}]
   r.ledger.initialize(w,people);self.assertEqual(r.step(aid)['attempt'],'SPEAK');ctl['phase']='observe';self.assertEqual(r.step(other,requested_action=op)['status'],'PERFORMED');ctl['memory']=mem(a(),RECEIVED)['id'];ctl['phase']='compare';self.assertEqual(r.step(aid)['status'],'PERFORMED');self.assertEqual(mem(a(),RECEIVED)['status'],'ACTOR_ACCESSIBLE' if mode=='no-loss' else 'ACTOR_INACCESSIBLE');self.assertTrue(private_product_memory_standing(a(),aid,mem(a(),EARLIER)))
   ctl['phase']='idle'
   if mode=='absent':self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
   ctl['phase']='renew';before=snap()
   def renew():return r.step('third' if mode=='wrong-source' else other,requested_action='SPEAK' if mode=='wrong-kind' else op)
   if mode=='forge':
    with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):renew()
    self.assertEqual(before,snap());return
   self.assertEqual(renew()['status'],'PERFORMED');ctl['phase']='idle'
   if mode=='absent':
    self.assertNotIn('renew_seen',ctl);self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
   else:self.assertTrue(ctl.get('renew_seen'))
   self.assertEqual(mem(a(),RECEIVED)['status'],'ACTOR_ACCESSIBLE' if accessible else 'ACTOR_INACCESSIBLE');self.assertTrue(received_event_memory_standing(a(),aid,mem(a(),RECEIVED)));self.assertTrue(private_product_memory_standing(a(),aid,mem(a(),EARLIER)))
   ctl['phase']='final';self.assertEqual(r.step(aid)['status'],'PERFORMED');self.assertEqual('withdrawal' in a()['forms'],accessible)
   if mode=='restore':
    owner=a();event=mem(owner,RECEIVED)['accessibility_transitions'][-1]['event_ref'];clock=r.ledger.world()[1]['clock'];self.assertTrue(restored_access_qualified(owner,mem(owner,RECEIVED),clock));self.assertFalse(any(e['event_ref']==event for e in owner['lived_genesis_episodes']))
    for flaw in ('path','sign','basis'):
     cut=deepcopy(owner)
     if flaw=='path':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=event]
     elif flaw=='sign':next(q for q in cut['evidence_paths'] if q['event']==event)['received_event_source_analytic_only']['signs']=[]
     else:mem(cut,RECEIVED)['accessibility_transitions'][-1]['basis']['current_clock']+=1
     self.assertFalse(restored_access_qualified(cut,mem(cut,RECEIVED),clock));self.assertTrue(received_event_memory_standing(cut,aid,mem(cut,RECEIVED)));self.assertTrue(private_product_memory_standing(cut,aid,mem(cut,EARLIER)));self.assertFalse(historical_form_standing(cut,cut['forms']['withdrawal']));self.assertTrue(historical_form_standing(cut,cut['forms']['origin']))
   ctl['phase']='idle';r.step(other,requested_action='SPEAK');before=snap();r.close();r=ConstitutiveRuntime(str(db),semantic=service);self.assertEqual(snap(),before);ctl['phase']='later';out=r.step(aid);self.assertEqual((out['attempt'],out['status']),('WAIT' if accessible else 'SPEAK','PERFORMED'));self.assertEqual(len(a()['projects']),1);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertNotIn(PRIVATE,canonical(r.ledger.actor(other)[1]));self.assertTrue(r.verify()['valid']);print('RECEIVED_ACCESS',domain,mode,accessible,out['attempt'],flush=True)
  finally:r.close()
 def test_optional_reaccess_through_independent_renewed_reception(self):
  with tempfile.TemporaryDirectory() as d:
   for domain in ('social','material'):
    for mode in ('restore','decline','wrong-source','wrong-kind','absent','no-loss','forge'):
     with self.subTest(domain=domain,mode=mode):self.arm(Path(d)/f'{domain}-{mode}',domain,mode)
if __name__=='__main__':unittest.main()
