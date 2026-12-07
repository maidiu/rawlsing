"""Independent reception can produce affect, remembered or not, and recursive private affect."""
import unittest,tempfile,shutil,json
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import received_event_memory_standing,private_product_memory_standing,offer_private_comparisons
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.reflective_regulation import private_lived_affect_memory_witness

PAST='An ordinary expression can invite continuing company.'
RECEIVED='An independent occurrence can be meaningful without involving my own act.'
PRIVATE='A private meaning of company need not become further speech.'

class ReceivedEventAffect(unittest.TestCase):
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
     if phase=='later':ctl['later_recruited']={q['id'] for q in p['situated']['recruited']}
     options=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='ordinary'];self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
    if phase=='compare':
     rows=p.get('private_comparison_options',[]);a=[q for q in rows if q.get('lived_attempt_memory') and q.get('remembered_content_hypothesis')==PAST and q.get('affect_ref') is None and not q.get('lived_affect_object')]
     b=[q for q in rows if q.get('received_event_memory') and q.get('remembered_content_hypothesis')==RECEIVED and q.get('lived_affect_object')]
     if mode in ('absent','no_memory','memory_only'):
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
    aff=[x for x in p['historically_possible_lived_affects'] if x['source_kind']=='INDEPENDENT_RECEIVED_SIGN' and x['current_cue_ref']==ctl['sign'] and x['object_affect_ref'] is None];self.assertEqual(len(aff),1,aff)
    basis=deepcopy(aff[0]);self.assertIsNone(basis['episode_digest']);self.assertEqual(basis['received_event_witness']['sign_ref'],ctl['sign'])
    if mode!='memory_only':
     if mode=='forge':basis['received_event_witness']['source_actor']='fabricated'
     cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':basis,'affect_name':'A personal response to independent life','personal_sense':RECEIVED,'course_orientation':'APPROACH'})
    if mode!='no_memory':cs.append({'kind':'MEMORY','received_event_memory_ref':ctl['sign'],'content':RECEIVED,'cue_terms':[]})
   if phase=='compare' and mode not in ('absent','no_memory','memory_only'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    offers=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='PRIVATE_COMPARISON' and b['object_affect_ref']==ctl['parent']];self.assertEqual(len(offers),1,offers)
    if mode!='abstain':cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'An affect about my prior response','personal_sense':PRIVATE,'course_orientation':'WITHHOLD'}, {'kind':'MEMORY','private_lived_affect_memory_basis':offers[0],'content':PRIVATE,'cue_terms':[]}]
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
   def observe():return r.step(other,requested_action='REST' if domain=='social' else 'MAKE_OBJECT')
   if mode=='forge':
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNISSUED_HISTORY'):observe()
    self.assertEqual(snap(),before);return
   self.assertEqual(observe()['status'],'PERFORMED');ctl['phase']='idle'
   if mode=='absent':
    self.assertNotIn('observed',ctl);self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
   else:self.assertIn('observed',ctl)
   formed=mode=='formed';retained=mode not in ('absent','no_memory');ms=[m for m in a()['memories'] if m.get('received_event_memory')];self.assertEqual(len(ms),int(retained))
   affects=[f for f in a()['forms'].values() if f.get('lived_affect')];has_affect=mode not in ('absent','memory_only');self.assertEqual(len(affects),int(has_affect))
   if has_affect:
    parent,=affects;ctl['parent']=parent['id'];self.assertTrue(lived_affect_standing(a(),parent));self.assertEqual(parent['lived_affect']['depth'],1)
    self.assertFalse(any(e['event_ref']==parent['origin'][0] for e in a()['lived_genesis_episodes']))
   if retained:
    m=ms[0];self.assertTrue(received_event_memory_standing(a(),aid,m));self.assertEqual(m['received_event_memory']['sign_kind'],'performed_'+other_op.lower())
   ctl['phase']='compare';self.assertEqual(r.step(aid)['attempt'],'WAIT')
   children=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('object_affect_ref') and f['lived_affect']['basis']['object_affect_ref']==ctl.get('parent')]
   self.assertEqual(len(children),int(formed))
   if formed:
    original=a();child,=children;self.assertEqual(child['lived_affect']['depth'],2);self.assertTrue(lived_affect_standing(original,child));m=next(x for x in original['memories'] if x.get('received_event_memory'));pm=next(x for x in original['memories'] if x.get('private_lived_affect_memory'));self.assertTrue(private_lived_affect_memory_witness(original,pm,child['id']));event=m['origin'][0]
    for flaw in ('path','sign','content'):
     bad=deepcopy(original);bm=next(x for x in bad['memories'] if x['id']==m['id'])
     if flaw=='path':bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=event]
     elif flaw=='sign':next(p for p in bad['evidence_paths'] if p['event']==event)['received_event_source_analytic_only']['signs']=[]
     else:bm['content']='fabricated'
     self.assertFalse(received_event_memory_standing(bad,aid,bm));self.assertFalse(lived_affect_standing(bad,bad['forms'][child['id']]));self.assertFalse(private_lived_affect_memory_witness(bad,next(x for x in bad['memories'] if x['id']==pm['id']),child['id']))
     self.assertEqual(lived_affect_standing(bad,bad['forms'][parent['id']]),flaw=='content');self.assertTrue(historical_form_standing(bad,bad['forms']['origin']))
   ctl['phase']='idle';before=snap();r.close();r=ConstitutiveRuntime(str(db),semantic=service);self.assertEqual(snap(),before)
   # The same actual independent occurrence again makes the earlier affect
   # recruitable. Acquisition does not dictate a change in the later action.
   self.assertEqual(observe()['status'],'PERFORMED');ctl['phase']='later';out=r.step(aid);self.assertEqual((out['attempt'],out['status']),('SPEAK','PERFORMED'))
   if has_affect:self.assertIn(ctl['parent'],ctl['later_recruited'])
   if formed:self.assertIn(child['id'],ctl['later_recruited'])
   self.assertEqual(len(a()['projects']),1);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertNotIn(PRIVATE,canonical(r.ledger.actor(other)[1]));self.assertTrue(r.verify()['valid']);print('RECEIVED_AFFECT',domain,mode,'parent',has_affect,'child',formed,'later',out['attempt'],flush=True)
  finally:r.close()
 def test_same_constructor_received_social_and_material_occurrences(self):
  with tempfile.TemporaryDirectory() as d:
   for domain in ('social','material'):
    for mode in ('formed','abstain','no_memory','memory_only','absent','forge'):
     with self.subTest(domain=domain,mode=mode):self.arm(Path(d)/f'{domain}-{mode}',domain,mode)
if __name__=='__main__':unittest.main()
