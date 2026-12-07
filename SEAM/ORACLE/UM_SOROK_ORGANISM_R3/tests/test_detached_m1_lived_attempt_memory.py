"""Personally attempted activity becomes a historical object of imagination.
No claim that the actor knows analyst settlement, cause or institution state.
Controlled material history and semantic proposal, same existing graph owner.
"""
import tempfile,shutil,json,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import lived_attempt_memory_standing,offer_private_comparisons,private_product_memory_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.institutional_lifecycle import phase_at
from test_h48_m2_institutional_lifecycle import lifecycle_world

ORIGIN='The ordinary task can sustain our life.'
BLOCK='The attempted work did not unfold as I wanted.'
NOTICE='There were words posted at the entrance.'
PRIVATE='An interval need not mean that ordinary work must fill all of life.'

class AttemptMemory(unittest.TestCase):
 def test_independently_settled_attempts_as_sources(self):
  ctl={'phase':'origin','mode':'formed','refs':{}}
  def policy(task,p):
   aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'An ordinary day.'}
   if task=='actor_attempt':
    if aid!='father':return {'task':task,'action':'WAIT'}
    if phase in ('origin','fill','blocked','later'):
     if phase=='later' and 'pause-meaning' in {f['id'] for f in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
     opts=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')=='work'];self.assertEqual(len(opts),1,(phase,opts));return {'task':task,'practical_option_id':opts[0]['option_id']}
    if phase=='inspect':
     opts=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==ctl['notice']];self.assertEqual(len(opts),1,(phase,p['practical_options']));return {'task':task,'practical_option_id':opts[0]['option_id']}
    if phase=='compare':
     rows=[q for q in p.get('private_comparison_options',[]) if not q.get('affect_ref') and q.get('lived_attempt_memory') and not any(k in q for k in ('relation_object','affective_motif_object','lived_affect_object'))]
     first=[q for q in rows if q['remembered_content_hypothesis']==ORIGIN];second=[q for q in rows if q['remembered_content_hypothesis']==BLOCK]
     if mode=='absent':
      self.assertFalse(second);return {'task':task,'action':'WAIT'}
     self.assertEqual((len(first),len(second)),(1,1),(first,second))
     return {'task':task,'action':'WAIT','private_rehearsal_id':first[0]['rehearsal_id'],'private_rehearsal_companion_id':second[0]['rehearsal_id'],'private_rehearsal_content':PRIVATE}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if aid!='father':return {'task':task,'candidates':[]}
   if phase in ('origin','blocked','inspect'):
    offer=p.get('historically_possible_lived_attempt_memory')
    if phase=='blocked' and mode=='external':
     self.assertIsNone(offer);return {'task':task,'candidates':[]}
    self.assertTrue(offer,(phase,ex));ctl['refs'][phase]=offer['lived_attempt_memory_ref']
    if phase!='blocked' or mode!='absent':
     q={k:v for k,v in offer.items() if k!='content_requires_actor_local_semantic_proposal'};q['content']={'origin':ORIGIN,'blocked':BLOCK,'inspect':NOTICE}[phase];q['cue_terms']=[]
     if phase=='blocked' and mode=='forge':q['lived_attempt_memory_ref']='forged'
     cs.append(q)
    if phase=='origin':
     sign=next(q for q in ex['perceived_cues'] if q['kind']=='performed_work' and q.get('source_actor')=='father')
     cs.append({'kind':'ADD_FORM','form':{'id':'working-significance','kind':'MEDIATOR','content':ORIGIN,'cues':['work'],'enables':['WORK'],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['work']})
   if phase=='compare' and mode not in ('absent','external'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    if mode=='formed':
     cs=[{'kind':'DIFFERENTIATE','form':{'id':'pause-meaning','kind':'MEDIATOR','content':PRIVATE,'cues':['work'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['refs']['origin'],ctl['refs']['blocked']],'source_form_refs':['working-significance'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'working-significance','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}, {'kind':'MEMORY','private_product_ref':rec['id'],'content':PRIVATE,'cue_terms':[]}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(policy))
  def rt(p):return ConstitutiveRuntime(str(p),semantic=svc)
  def snap(r):return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  def a(r):return r.ledger.actor('father')[1]
  def mem(actor,text):return next(q for q in actor['memories'] if q['content']==text)
  with tempfile.TemporaryDirectory() as d:
   seed=Path(d)/'seed';r=rt(seed)
   try:
    w,people=lifecycle_world();w['institutional_lifecycle_charters']['workshop']['transitions'][0]['notice']['location']='workshop'
    people[0]['body']['rest']=1.;people[0]['body']['nutrition']=.99
    r.ledger.initialize(w,people);self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertTrue(lived_attempt_memory_standing(a(r),'father',mem(a(r),ORIGIN)))
    ctl['phase']='fill';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'SUSPENDED');baseline=snap(r)
   finally:r.close()
   for mode in ('formed','abstain','absent','external','forge'):
    with self.subTest(mode=mode):
     db=Path(d)/mode;shutil.copyfile(seed,db);r=rt(db);ctl.update(phase='blocked',mode=mode)
     try:
      self.assertEqual(snap(r),baseline)
      if mode=='forge':
       with self.assertRaisesRegex(ValueError,'LIVED_ATTEMPT_MEMORY_UNQUALIFIED'):r.step('father')
       self.assertEqual(snap(r),baseline);continue
      out=r.step('father',requested_action='WORK') if mode=='external' else r.step('father');self.assertEqual((out['attempt'],out['status']),('WORK','BLOCKED'))
      if mode not in ('external','absent'):
       m=mem(a(r),BLOCK);self.assertTrue(lived_attempt_memory_standing(a(r),'father',m));self.assertEqual(m['lived_attempt_memory']['witness']['own_status'],'BLOCKED')
       self.assertEqual(m['lived_attempt_memory']['operation'],'WORK')
      else:self.assertFalse(any(m.get('content')==BLOCK for m in a(r)['memories']))
      ctl['notice']=next(q['id'] for q in r.ledger.world()[1]['public_notices'] if 'lifecycle_transition_ref' in q)
      ctl['phase']='inspect';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual(a(r)['notice_exposures'][-1]['public_notice_ref'],ctl['notice'])
      self.assertTrue(lived_attempt_memory_standing(a(r),'father',mem(a(r),NOTICE)))
      ctl['phase']='compare' if mode!='external' else 'idle';self.assertEqual(r.step('father')['status'],'PERFORMED')
      formed=mode=='formed';self.assertEqual('pause-meaning' in a(r)['forms'],formed)
      if formed:
       owner=a(r);form=owner['forms']['pause-meaning'];self.assertTrue(historical_form_standing(owner,form));self.assertTrue(private_product_memory_standing(owner,'father',mem(owner,PRIVATE)))
       for field,key in [('participation_history','event_ref'),('evidence_paths','event'),('lived_genesis_episodes','event_ref')]:
        cut=deepcopy(owner);event=mem(cut,BLOCK)['origin'][0];cut[field]=[q for q in cut[field] if q.get(key)!=event];self.assertFalse(lived_attempt_memory_standing(cut,'father',mem(cut,BLOCK)));self.assertFalse(historical_form_standing(cut,cut['forms']['pause-meaning']));self.assertFalse(private_product_memory_standing(cut,'father',mem(cut,PRIVATE)));self.assertTrue(historical_form_standing(cut,cut['forms']['working-significance']))
      ctl['phase']='idle';r.step('father',requested_action='REST');self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'OPERATING');self.assertEqual(r.step('neighbor',requested_action='WORK')['status'],'PERFORMED');snap0=snap(r);r.close();r=rt(db);self.assertEqual(snap0,snap(r));ctl['phase']='later';out=r.step('father');self.assertEqual((out['attempt'],out['status']),('WAIT' if formed else 'WORK','PERFORMED'));self.assertEqual(len(a(r)['projects']),1);self.assertTrue(r.verify()['valid']);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));print('DETACHED_ATTEMPT',mode,out['attempt'],flush=True)
     finally:r.close()
 def test_same_typed_memory_constructor_in_caregiving(self):
  from um_sorok_organism.types import adult,newborn,blank_world
  from test_contradictory_life_campaign_r65 import proj
  ctl={'phase':'feed','seen':[]};first='The child was fed.';second='I reached to feed again.';product='The need persists even when my attempt cannot supply it.'
  def policy(task,p):
   if task=='expression':return {'task':task,'surface':'Ordinary life.'}
   aid=p.get('actor',{}).get('id');phase=ctl['phase']
   if aid!='giver':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
   if task=='actor_attempt':
    if phase=='feed':
     options=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q.get('selected_feeding_source') is None]
     self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
    if phase=='compare':
     options=[q for q in p.get('private_comparison_options',[]) if q.get('lived_attempt_memory') and q.get('affect_ref') is None and not any(k in q for k in ('relation_object','affective_motif_object','lived_affect_object'))]
     x,y=([q for q in options if q['remembered_content_hypothesis']==t] for t in (first,second));self.assertEqual((len(x),len(y)),(1,1));return {'task':task,'action':'WAIT','private_rehearsal_id':x[0]['rehearsal_id'],'private_rehearsal_companion_id':y[0]['rehearsal_id'],'private_rehearsal_content':product}
    return {'task':task,'action':'WAIT'}
   if phase=='feed':
    offered=p.get('historically_possible_lived_attempt_memory');self.assertTrue(offered);ex=p['experience'];ctl['seen'].append(ex['status']);return {'task':task,'candidates':[{'kind':'MEMORY','lived_attempt_memory_ref':offered['lived_attempt_memory_ref'],'content':first if ex['status']=='PERFORMED' else second,'cue_terms':[]}]}
   if phase=='compare':
    rec=p['actual_private_rehearsal_analyst_only'];return {'task':task,'candidates':[{'kind':'MEMORY','private_product_ref':rec['id'],'content':product,'cue_terms':[]}]}
   return {'task':task,'candidates':[]}
  svc=ValidatingSemanticService(CallbackLLMProvider(policy))
  with tempfile.TemporaryDirectory() as d:
   r=ConstitutiveRuntime(str(Path(d)/'care'),semantic=svc)
   try:
    w=blank_world();w['sites']['home']['food']=0.;w['holdings']={'giver':{'food':1.}};giver=adult('giver','Giver');giver['body']['rest']=1.;giver['projects']=[proj('care',['FEED'],'nadia')];child=newborn('nadia','Nadia');child['body']['nutrition']=.4;r.ledger.initialize(w,[giver,child]);self.assertEqual(r.step('giver')['status'],'PERFORMED');self.assertEqual(r.step('giver')['status'],'BLOCKED');self.assertEqual(ctl['seen'],['PERFORMED','BLOCKED']);ctl['phase']='compare';self.assertEqual(r.step('giver')['status'],'PERFORMED');a=r.ledger.actor('giver')[1];m=next(q for q in a['memories'] if q['content']==product);self.assertTrue(private_product_memory_standing(a,'giver',m));self.assertEqual(r.ledger.world()[1]['holdings']['giver']['food'],0.);self.assertNotIn(product,canonical(r.ledger.actor('nadia')[1]));self.assertTrue(r.verify()['valid']);print('DETACHED_ATTEMPT caregiving',ctl['seen'],'private product stands',flush=True)
    prior=next(q for q in a['memories'] if q['content']==second);bad=deepcopy(a);altered=next(q for q in bad['memories'] if q['id']==prior['id']);altered['content']='altered retrospective story';self.assertFalse(lived_attempt_memory_standing(bad,'giver',altered));self.assertFalse(private_product_memory_standing(bad,'giver',m))
   finally:r.close()

if __name__=='__main__':unittest.main()
