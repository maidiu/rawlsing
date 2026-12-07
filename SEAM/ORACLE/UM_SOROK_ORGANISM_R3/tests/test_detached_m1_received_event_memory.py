"""Received social/material events can be remembered without an invented own episode."""
import unittest,tempfile,shutil,json
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import received_event_memory_standing,private_product_memory_standing,offer_private_comparisons
from um_sorok_organism.historical_formation import historical_form_standing

PAST='An ordinary expression can invite continuing company.'
RECEIVED='An independent occurrence can be meaningful without involving my own act.'
PRIVATE='A private meaning of company need not become further speech.'

class ReceivedEventMemory(unittest.TestCase):
 def arm(self,db,domain,mode):
  ctl={'phase':'origin'}; aid='person';other='other';other_op='REST' if domain=='social' else 'MAKE_OBJECT'
  def callback(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who==other:return {'task':task,'action':'REST' if phase=='observe' else 'WAIT'}
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('origin','later'):
     if phase=='later' and 'withdrawal' in {q['id'] for q in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
     options=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='ordinary'];self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
    if phase=='compare':
     rows=p.get('private_comparison_options',[]);a=[q for q in rows if q.get('lived_attempt_memory') and q.get('remembered_content_hypothesis')==PAST and q.get('affect_ref') is None];b=[q for q in rows if q.get('received_event_memory') and q.get('remembered_content_hypothesis')==RECEIVED]
     if mode in ('absent','no_memory'):
      self.assertFalse(b);return {'task':task,'action':'WAIT'}
     self.assertEqual((len(a),len(b)),(1,1),(a,b));return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':PRIVATE}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='origin' and ex.get('own_action')=='SPEAK':
    offer=p['historically_possible_lived_attempt_memory'];ctl['origin']=offer['lived_attempt_memory_ref'];sign=next(c for c in ex['perceived_cues'] if c.get('source_actor')==aid and c['kind']=='performed_speak')
    cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':PAST,'cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','lived_attempt_memory_ref':ctl['origin'],'content':PAST,'cue_terms':[]}]
   if phase=='observe':
    self.assertIsNone(ex['own_action']);self.assertEqual(ex['status'],'OBSERVED');self.assertIsNone(ex['felt_enactment']);self.assertFalse(any(q['experience_ref']==ex['ref'] for q in p['recent_personally_lived_genesis_witnesses_analyst_only']))
    offers=p.get('historically_possible_received_event_memories',[]);self.assertTrue(offers,(ex,offers));ctl['observed']=ex['ref'];ctl['sign']=offers[0]['received_event_memory_ref']
    if mode!='no_memory':cs=[{'kind':'MEMORY','received_event_memory_ref':'forged' if mode=='forge' else ctl['sign'],'content':RECEIVED,'cue_terms':[]}]
   if phase=='compare' and mode not in ('absent','no_memory','abstain'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    cs=[{'kind':'ADD_FORM','form':{'id':'withdrawal','kind':'MEDIATOR','content':PRIVATE,'cues':['speak'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['origin']],'source_form_refs':['origin'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'origin','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]},{'kind':'MEMORY','private_product_ref':rec['id'],'content':PRIVATE,'cue_terms':[]}]
   return {'task':task,'candidates':cs}
  service=ValidatingSemanticService(CallbackLLMProvider(callback));r=ConstitutiveRuntime(str(db),semantic=service)
  def a():return r.ledger.actor(aid)[1]
  def snap():return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  try:
   w=blank_world();person=adult(aid,'Person');b=adult(other,'Other');person['body'].update(rest=1.,nutrition=.99);b['body'].update(rest=1.,nutrition=.99)
   person['projects']=[{'id':'ordinary','object':'ordinary conversation','means':['SPEAK'],'status':'active'}]
   if domain=='material':
    # Existing ordinary material production, not a new action or title law.
    w['sites']['home'].update(stock=8,material_use_grants=[other]);b['projects']=[{'id':'make','object':'ordinary production','means':['MAKE_OBJECT'],'status':'active'}]
   r.ledger.initialize(w,[person,b]);self.assertEqual(r.step(aid)['attempt'],'SPEAK');ctl['phase']='idle'
   if mode=='absent':self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
   ctl['phase']='observe';before=snap()
   def observe():return r.step(other) if domain=='social' else r.step(other,requested_action='MAKE_OBJECT')
   if mode=='forge':
    with self.assertRaisesRegex(ValueError,'RECEIVED_EVENT_MEMORY_UNQUALIFIED'):observe()
    self.assertEqual(snap(),before);return
   self.assertEqual(observe()['status'],'PERFORMED');ctl['phase']='idle'
   if mode=='absent':
    self.assertNotIn('observed',ctl);self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
   else:self.assertIn('observed',ctl)
   formed=mode=='formed';retained=mode not in ('absent','no_memory');ms=[m for m in a()['memories'] if m.get('received_event_memory')];self.assertEqual(len(ms),int(retained))
   if retained:
    m=ms[0];self.assertTrue(received_event_memory_standing(a(),aid,m));self.assertEqual(m['received_event_memory']['sign_kind'],'performed_'+other_op.lower());self.assertFalse(any(e['event_ref']==m['origin'][0] for e in a()['lived_genesis_episodes']))
   ctl['phase']='compare';self.assertEqual(r.step(aid)['attempt'],'WAIT');self.assertEqual('withdrawal' in a()['forms'],formed)
   if formed:
    original=a();self.assertTrue(historical_form_standing(original,original['forms']['withdrawal']));m=next(x for x in original['memories'] if x.get('received_event_memory'));product=next(x for x in original['memories'] if x.get('private_product_memory'));self.assertTrue(private_product_memory_standing(original,aid,product));event=m['origin'][0]
    for flaw in ('path','sign','content'):
     bad=deepcopy(original);bm=next(x for x in bad['memories'] if x['id']==m['id'])
     if flaw=='path':bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=event]
     elif flaw=='sign':next(p for p in bad['evidence_paths'] if p['event']==event)['received_event_source_analytic_only']['signs']=[]
     else:bm['content']='fabricated'
     self.assertFalse(received_event_memory_standing(bad,aid,bm));self.assertFalse(historical_form_standing(bad,bad['forms']['withdrawal']));self.assertFalse(private_product_memory_standing(bad,aid,next(x for x in bad['memories'] if x['id']==product['id'])));self.assertTrue(historical_form_standing(bad,bad['forms']['origin']))
   ctl['phase']='idle';r.step(other,requested_action='SPEAK');before=snap();r.close();r=ConstitutiveRuntime(str(db),semantic=service);self.assertEqual(snap(),before);ctl['phase']='later';out=r.step(aid);self.assertEqual((out['attempt'],out['status']),('WAIT' if formed else 'SPEAK','PERFORMED'));self.assertEqual(len(a()['projects']),1);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertNotIn(PRIVATE,canonical(r.ledger.actor(other)[1]));self.assertTrue(r.verify()['valid']);print('RECEIVED',domain,mode,out['attempt'],flush=True)
  finally:r.close()
 def test_same_constructor_received_social_and_material_occurrences(self):
  with tempfile.TemporaryDirectory() as d:
   for domain in ('social','material'):
    for mode in ('formed','abstain','no_memory','absent','forge'):
     with self.subTest(domain=domain,mode=mode):self.arm(Path(d)/f'{domain}-{mode}',domain,mode)
if __name__=='__main__':unittest.main()
