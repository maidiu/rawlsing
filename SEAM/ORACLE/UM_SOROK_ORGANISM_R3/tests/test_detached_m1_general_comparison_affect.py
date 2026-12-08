"""Novel affect from ordinary historical comparison, with model-selected grounded recruitment."""
import unittest,tempfile,shutil,json
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,canonical,stable_id
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.reflective_regulation import private_lived_affect_memory_witness
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import received_event_memory_standing,private_product_memory_standing,offer_private_comparisons
from um_sorok_organism.historical_formation import historical_form_standing

PAST='An ordinary expression can invite continuing company.'
RECEIVED='An independent occurrence can be meaningful without involving my own act.'
PRIVATE='A private meaning of company need not become further speech.'

class GeneralComparisonAffect(unittest.TestCase):
 def arm(self,db,domain,mode,product_depth=0):
  ctl={'phase':'origin'}; aid='person';other='other';other_op='REST' if domain=='social' else 'MAKE_OBJECT'
  def callback(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who==other:return {'task':task,'action':'REST' if phase=='observe' else 'WAIT'}
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('origin','later'):
     if phase=='later':
      ctl['active']={q['id'] for q in p['situated']['recruited']};
      if ctl.get('affect') in ctl['active'] and ctl.get('orientation')=='WITHHOLD':return {'task':task,'action':'WAIT'}
     options=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='ordinary'];self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
    if phase in ('compare','make-product'):
     rows=p.get('private_comparison_options',[]);a=[q for q in rows if q.get('lived_attempt_memory') and q.get('remembered_content_hypothesis')==PAST and q.get('affect_ref') is None and not q.get('lived_affect_object')];b=[q for q in rows if q.get('received_event_memory') and q.get('remembered_content_hypothesis')==RECEIVED and not q.get('lived_affect_object')]
     if product_depth and ctl.get('product_stage',0)>0:
      b=[q for q in rows if q.get('private_product_memory') and q.get('remembered_content_hypothesis')==PRIVATE+' product '+str(ctl['product_stage']-1) and not q.get('lived_affect_object')]
     if mode in ('absent','no_memory'):
      self.assertFalse(b);return {'task':task,'action':'WAIT'}
     self.assertEqual((len(a),len(b)),(1,1),(a,b));return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':PRIVATE+' product '+str(ctl['product_stage']) if phase=='make-product' else PRIVATE}
    if phase=='recursive':
     rows=p.get('private_comparison_options',[]);typed=[q for q in rows if q.get('private_lived_affect_memory')];ordinary=[q for q in rows if q.get('lived_attempt_memory') and q.get('remembered_content_hypothesis')==PAST and q.get('affect_ref') is None and not q.get('lived_affect_object')]
     self.assertEqual((len(typed),len(ordinary)),(1,1),(typed,ordinary));return {'task':task,'action':'WAIT','private_rehearsal_id':typed[0]['rehearsal_id'],'private_rehearsal_companion_id':ordinary[0]['rehearsal_id'],'private_rehearsal_content':'A further privately constructed significance.'}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='origin' and ex.get('own_action')=='SPEAK':
    offer=p['historically_possible_lived_attempt_memory'];ctl['origin']=offer['lived_attempt_memory_ref'];sign=next(c for c in ex['perceived_cues'] if c.get('source_actor')==aid and c['kind']=='performed_speak')
    cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':PAST,'cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','lived_attempt_memory_ref':ctl['origin'],'content':PAST,'cue_terms':[]}]
   if phase=='observe':
    self.assertIsNone(ex['own_action']);self.assertEqual(ex['status'],'OBSERVED');self.assertIsNone(ex['felt_enactment']);self.assertFalse(any(q['experience_ref']==ex['ref'] for q in p['recent_personally_lived_genesis_witnesses_analyst_only']))
    offers=p.get('historically_possible_received_event_memories',[]);self.assertTrue(offers,(ex,offers));ctl['observed']=ex['ref'];ctl['sign']=offers[0]['received_event_memory_ref']
    if mode!='no_memory':cs=[{'kind':'MEMORY','received_event_memory_ref':ctl['sign'],'content':RECEIVED,'cue_terms':[]}]
   if phase=='make-product':
    cs=[{**p['historically_possible_private_product_memory'],'cue_terms':[]}]
   if phase=='compare' and mode not in ('absent','no_memory'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    offers=[b for b in p['historically_possible_lived_affects'] if b.get('ordinary_history_comparison')];self.assertEqual(len(offers),1,offers);b=offers[0];self.assertIsNone(b['object_affect_ref']);self.assertEqual(len(b['ordinary_history_comparison']),2)
    if product_depth:
     self.assertNotIn('wait',b['cue_terms']);self.assertNotIn('performed_wait',b['cue_terms']);self.assertTrue(any(q['memory_ref']==ctl['product_ref'] for q in b['ordinary_history_comparison']))
    anchor='performed_speak' if mode=='alternate_anchor' else 'performed_'+other_op.lower();self.assertIn(anchor,b['cue_terms'])
    if mode!='abstain':
     ctl['affect']=stable_id('lived_form_affect',{'actor':aid,'basis':b});ctl['orientation']='APPROACH' if mode=='approach' else 'WITHHOLD'
     terms=['invented_unreceived_term'] if mode=='forge' else [anchor]
     cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'An emergent concern from ordinary historical comparison','personal_sense':PRIVATE,'course_orientation':ctl['orientation'],'recruitment_terms':terms}]
     if mode=='recursive':cs.append({'kind':'MEMORY','private_lived_affect_memory_basis':b,'content':PRIVATE,'cue_terms':[]})
   if phase=='recursive':
    offers=[b for b in p['historically_possible_lived_affects'] if b.get('object_affect_ref')==ctl['affect'] and b['source_kind']=='PRIVATE_COMPARISON'];self.assertEqual(len(offers),1,offers)
    self.assertEqual(offers[0]['cue_terms'],['performed_'+other_op.lower()]);cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'An affect about the earlier newly acquired affect','personal_sense':'A further affective distinction.','course_orientation':'NO_DIRECT_TENDENCY'}]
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
   self.assertEqual(observe()['status'],'PERFORMED');ctl['phase']='idle'
   if mode=='absent':
    self.assertNotIn('observed',ctl);self.assertEqual(r.step(aid,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
   else:self.assertIn('observed',ctl)
   formed=mode not in ('absent','no_memory','abstain','forge');retained=mode not in ('absent','no_memory');ms=[m for m in a()['memories'] if m.get('received_event_memory')];self.assertEqual(len(ms),int(retained))
   self.assertFalse(any(f.get('lived_affect') for f in a()['forms'].values()),'no pre-existing typed affect')
   for i in range(product_depth):
    ctl.update(phase='make-product',product_stage=i);self.assertEqual(r.step(aid)['attempt'],'WAIT')
    product=next(m for m in a()['memories'] if m['content']==PRIVATE+' product '+str(i));self.assertTrue(private_product_memory_standing(a(),aid,product));ctl['product_ref']=product['id'];ctl['product_stage']=i+1
    self.assertFalse(any(f.get('lived_affect') for f in a()['forms'].values()))
   ctl['phase']='compare';before=snap()
   if mode=='forge':
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNQUALIFIED_RECRUITMENT_TERMS'):r.step(aid)
    self.assertEqual(snap(),before);return
   self.assertEqual(r.step(aid)['attempt'],'WAIT');forms=[f for f in a()['forms'].values() if f.get('lived_affect')];self.assertEqual(len(forms),int(formed))
   if formed:
    f,=forms;self.assertEqual(f['id'],ctl['affect']);self.assertTrue(lived_affect_standing(a(),f));self.assertEqual(f['cues'],['performed_speak' if mode=='alternate_anchor' else 'performed_'+other_op.lower()]);self.assertEqual(f['enables'],[])
    original=a();event=ms[0]['origin'][0]
    bad=deepcopy(original);bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=event];self.assertFalse(lived_affect_standing(bad,bad['forms'][f['id']]));self.assertTrue(historical_form_standing(bad,bad['forms']['origin']))
    bad=deepcopy(original);bad['forms'][f['id']]['cues']=['invented'];bad['forms'][f['id']]['lived_affect']['recruitment_terms']=['invented'];self.assertFalse(lived_affect_standing(bad,bad['forms'][f['id']]))
    if mode=='recursive':
     m,=[x for x in a()['memories'] if x.get('private_lived_affect_memory')];self.assertTrue(private_lived_affect_memory_witness(a(),m,f['id']));ctl['phase']='recursive';self.assertEqual(r.step(aid)['attempt'],'WAIT');child,=[x for x in a()['forms'].values() if x.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==f['id']];self.assertEqual(child['lived_affect']['depth'],2);self.assertTrue(lived_affect_standing(a(),child))
   ctl['phase']='idle';r.step(other,requested_action='WAIT');r.step(other,requested_action='WAIT');before=snap();r.close();r=ConstitutiveRuntime(str(db),semantic=service);self.assertEqual(snap(),before)
   self.assertEqual(r.step(other,requested_action=other_op)['status'],'PERFORMED');ctl['phase']='later';out=r.step(aid);wanted='WAIT' if mode in ('withhold','recursive') else 'SPEAK';self.assertEqual((out['attempt'],out['status']),(wanted,'PERFORMED'))
   if formed:self.assertEqual(ctl['affect'] in ctl['active'],mode!='alternate_anchor')
   self.assertEqual(len(a()['projects']),1);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertNotIn(PRIVATE,canonical(r.ledger.actor(other)[1]));self.assertTrue(r.verify()['valid']);print('GENERAL_AFFECT',domain,mode,'product_depth',product_depth,'formed',formed,'later',out['attempt'],flush=True)
  finally:r.close()
 def test_same_constructor_received_social_and_material_occurrences(self):
  with tempfile.TemporaryDirectory() as d:
   for domain in ('social','material'):
    for mode in ('withhold','approach','alternate_anchor','recursive','abstain','no_memory','absent','forge'):
     with self.subTest(domain=domain,mode=mode):self.arm(Path(d)/f'{domain}-{mode}',domain,mode)
 def test_generic_recursive_private_product_can_acquire_affect(self):
  with tempfile.TemporaryDirectory() as d:
   for domain in ('social','material'):
    for mode in ('withhold','abstain','forge'):
     with self.subTest(domain=domain,mode=mode):self.arm(Path(d)/f'product-{domain}-{mode}',domain,mode,product_depth=2)
if __name__=='__main__':unittest.main()
