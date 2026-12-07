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

class AttemptAccess(unittest.TestCase):
 def test_optional_loss_and_reaccess_of_actual_attempt(self):
  ctl={'phase':'origin','mode':'formed','refs':{}}
  def policy(task,p):
   aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'An ordinary day.'}
   if task=='actor_attempt':
    if aid!='father':return {'task':task,'action':'WAIT'}
    if phase in ('origin','fill','blocked','renew','later'):
     if phase=='later' and 'pause-meaning' in {f['id'] for f in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
     opts=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')==('other-work' if phase=='renew' and mode=='wrong-course' else 'work')];self.assertEqual(len(opts),1,(phase,opts));return {'task':task,'practical_option_id':opts[0]['option_id']}
    if phase=='inspect':
     opts=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==ctl['notice']];self.assertEqual(len(opts),1,(phase,p['practical_options']));return {'task':task,'practical_option_id':opts[0]['option_id']}
    if phase in ('compare','final-compare'):
     rows=[q for q in p.get('private_comparison_options',[]) if not q.get('affect_ref') and q.get('lived_attempt_memory') and not any(k in q for k in ('relation_object','affective_motif_object','lived_affect_object'))]
     first=[q for q in rows if q['remembered_content_hypothesis']==ORIGIN];second=[q for q in rows if q['remembered_content_hypothesis']==BLOCK]
     if phase=='final-compare' and mode not in ('restore','no-loss'):
      self.assertFalse(second);return {'task':task,'action':'WAIT'}
     self.assertEqual((len(first),len(second)),(1,1),(first,second))
     return {'task':task,'action':'WAIT','private_rehearsal_id':first[0]['rehearsal_id'],'private_rehearsal_companion_id':second[0]['rehearsal_id'],'private_rehearsal_content':('Earlier comparison stands independently.' if phase=='compare' else PRIVATE)}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if aid!='father':return {'task':task,'candidates':[]}
   if phase in ('origin','blocked','inspect'):
    offer=p.get('historically_possible_lived_attempt_memory')
    self.assertTrue(offer,(phase,ex));ctl['refs'][phase]=offer['lived_attempt_memory_ref']
    q={k:v for k,v in offer.items() if k!='content_requires_actor_local_semantic_proposal'};q['content']={'origin':ORIGIN,'blocked':BLOCK,'inspect':NOTICE}[phase];q['cue_terms']=[];cs.append(q)
    if phase=='origin':
     sign=next(q for q in ex['perceived_cues'] if q['kind']=='performed_work' and q.get('source_actor')=='father')
     cs.append({'kind':'ADD_FORM','form':{'id':'working-significance','kind':'MEDIATOR','content':ORIGIN,'cues':['work'],'enables':['WORK'],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['work']})
   if phase=='compare':
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    offers=p.get('historically_possible_memory_access_decreases',[])
    loss=[q for q in offers if q['basis']['memory_ref']==ctl['blocked-memory']];self.assertEqual(len(loss),1,offers)
    cs=[{'kind':'MEMORY','private_product_ref':rec['id'],'content':'Earlier comparison stands independently.','cue_terms':[]}]
    if mode!='no-loss':cs.append(loss[0])
   if phase=='renew':
    offers=p.get('historically_possible_memory_reaccess',[])
    self.assertNotIn(BLOCK,canonical(offers))
    selected=[q for q in offers if q['basis']['memory_ref']==ctl['blocked-memory']]
    self.assertEqual(len(selected),int(mode not in ('external','wrong-course','no-loss')),offers)
    if mode in ('restore','forge'):
     proposal=deepcopy(selected[0])
     if mode=='forge':proposal['basis']['renewed_course']['project_ref']='fabricated'
     cs.append(proposal)
   if phase=='final-compare' and mode in ('restore','no-loss'):
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
    cs=[{'kind':'DIFFERENTIATE','form':{'id':'pause-meaning','kind':'MEDIATOR','content':PRIVATE,'cues':['work'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['refs']['origin'],ctl['refs']['blocked']],'source_form_refs':['working-significance'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'working-significance','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(policy))
  def rt(p):return ConstitutiveRuntime(str(p),semantic=svc)
  def snap(r):return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  def a(r):return r.ledger.actor('father')[1]
  def mem(actor,text):return next(q for q in actor['memories'] if q['content']==text)
  with tempfile.TemporaryDirectory() as d:
   seed=Path(d)/'seed';r=rt(seed)
   try:
    w,people=lifecycle_world();w['institutional_lifecycle_charters']['workshop']['transitions'][0]['notice']['location']='workshop';w['institutional_lifecycle_charters']['workshop']['transitions'][2]['clock']=30
    people[0]['projects'].append(dict(deepcopy(people[0]['projects'][0]),id='other-work'))
    people[0]['body']['rest']=1.;people[0]['body']['nutrition']=.99
    r.ledger.initialize(w,people);self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertTrue(lived_attempt_memory_standing(a(r),'father',mem(a(r),ORIGIN)))
    ctl['phase']='fill';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'SUSPENDED');baseline=snap(r)
   finally:r.close()
   for mode in ('restore','decline','external','wrong-course','no-loss','forge'):
    with self.subTest(mode=mode):
     db=Path(d)/mode;shutil.copyfile(seed,db);r=rt(db);ctl.update(phase='blocked',mode='formed')
     try:
      self.assertEqual(snap(r),baseline);self.assertEqual(r.step('father')['status'],'BLOCKED');ctl['blocked-memory']=mem(a(r),BLOCK)['id'];ctl['mode']=mode
      ctl['notice']=next(q['id'] for q in r.ledger.world()[1]['public_notices'] if 'lifecycle_transition_ref' in q)
      ctl['phase']='inspect';self.assertEqual(r.step('father')['status'],'PERFORMED')
      ctl['phase']='compare';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual(mem(a(r),BLOCK)['status'],'ACTOR_ACCESSIBLE' if mode=='no-loss' else 'ACTOR_INACCESSIBLE')
      self.assertTrue(private_product_memory_standing(a(r),'father',mem(a(r),'Earlier comparison stands independently.')))
      ctl['phase']='idle';r.step('father',requested_action='REST');self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'OPERATING')
      ctl['phase']='renew';before=snap(r)
      if mode=='forge':
       with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):r.step('father')
       self.assertEqual(snap(r),before);continue
      out=r.step('father',requested_action='WORK') if mode=='external' else r.step('father');self.assertEqual((out['attempt'],out['status']),('WORK','PERFORMED'))
      accessible=mode in ('restore','no-loss');self.assertEqual(mem(a(r),BLOCK)['status'],'ACTOR_ACCESSIBLE' if accessible else 'ACTOR_INACCESSIBLE')
      self.assertTrue(lived_attempt_memory_standing(a(r),'father',mem(a(r),BLOCK)));self.assertTrue(private_product_memory_standing(a(r),'father',mem(a(r),'Earlier comparison stands independently.')))
      ctl['phase']='final-compare';self.assertEqual(r.step('father')['status'],'PERFORMED');self.assertEqual('pause-meaning' in a(r)['forms'],accessible)
      if mode=='restore':
       from um_sorok_organism.historical_memory_access import restored_access_qualified
       owner=a(r);event=mem(owner,BLOCK)['accessibility_transitions'][-1]['event_ref'];clock=r.ledger.world()[1]['clock']
       for field,key in [('participation_history','event_ref'),('evidence_paths','event'),('lived_genesis_episodes','event_ref')]:
        cut=deepcopy(owner);cut[field]=[q for q in cut[field] if q.get(key)!=event];self.assertFalse(restored_access_qualified(cut,mem(cut,BLOCK),clock));self.assertTrue(lived_attempt_memory_standing(cut,'father',mem(cut,BLOCK)));self.assertTrue(private_product_memory_standing(cut,'father',mem(cut,'Earlier comparison stands independently.')));self.assertFalse(historical_form_standing(cut,cut['forms']['pause-meaning']))
      ctl['phase']='idle';r.step('father',requested_action='REST');self.assertEqual(r.step('neighbor',requested_action='WORK')['status'],'PERFORMED');snap0=snap(r);r.close();r=rt(db);self.assertEqual(snap0,snap(r));ctl['phase']='later';out=r.step('father');self.assertEqual((out['attempt'],out['status']),('WAIT' if accessible else 'WORK','PERFORMED'));self.assertEqual(len(a(r)['projects']),2);self.assertTrue(r.verify()['valid']);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));print('DETACHED_ACCESS',mode,accessible,out['attempt'],flush=True)
     finally:r.close()
 def test_blocked_renewal_can_occasion_access_without_supplies(self):
  from um_sorok_organism.types import adult,newborn,blank_world
  from test_contradictory_life_campaign_r65 import proj
  from um_sorok_organism.historical_memory_access import restored_access_qualified
  for choose in (True,False):
   with self.subTest(restore=choose), tempfile.TemporaryDirectory() as d:
    ctl={'phase':'first','memory':None}
    first='The child was fed.';second='My attempt stopped.';product='Need continues.'
    def policy(task,p):
     if task=='expression':return {'task':task,'surface':'Ordinary life.'}
     aid=p.get('actor',{}).get('id');phase=ctl['phase']
     if aid!='giver':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
     if task=='actor_attempt':
      if phase in ('first','second','renew'):
       options=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q.get('selected_feeding_source') is None]
       self.assertEqual(len(options),1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
      rows=[q for q in p.get('private_comparison_options',[]) if q.get('lived_attempt_memory') and not q.get('affect_ref') and not any(k in q for k in ('relation_object','affective_motif_object','lived_affect_object'))]
      a,b=([q for q in rows if q['remembered_content_hypothesis']==t] for t in (first,second))
      if phase=='final' and not choose:self.assertFalse(b);return {'task':task,'action':'WAIT'}
      self.assertEqual((len(a),len(b)),(1,1));return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':product}
     if phase in ('first','second'):
      offer=p.get('historically_possible_lived_attempt_memory');self.assertTrue(offer)
      return {'task':task,'candidates':[{'kind':'MEMORY','lived_attempt_memory_ref':offer['lived_attempt_memory_ref'],'content':first if phase=='first' else second,'cue_terms':[]}]}
     if phase=='compare':
      offers=[q for q in p.get('historically_possible_memory_access_decreases',[]) if q['basis']['memory_ref']==ctl['memory']];self.assertEqual(len(offers),1)
      return {'task':task,'candidates':offers}
     if phase=='renew':
      offers=[q for q in p.get('historically_possible_memory_reaccess',[]) if q['basis']['memory_ref']==ctl['memory']];self.assertEqual(len(offers),1);self.assertNotIn(second,canonical(offers));self.assertEqual(offers[0]['basis']['renewed_course']['witness']['witness']['own_status'],'BLOCKED')
      return {'task':task,'candidates':offers if choose else []}
     if phase=='final' and choose:
      rec=p['actual_private_rehearsal_analyst_only'];return {'task':task,'candidates':[{'kind':'MEMORY','private_product_ref':rec['id'],'content':product,'cue_terms':[]}]}
     return {'task':task,'candidates':[]}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(Path(d)/'care'),semantic=svc)
    def owner():return r.ledger.actor('giver')[1]
    def memory():return next(q for q in owner()['memories'] if q['content']==second)
    try:
     w=blank_world();w['sites']['home']['food']=0.;w['holdings']={'giver':{'food':1.}};giver=adult('giver','Giver');giver['body']['rest']=1.;giver['projects']=[proj('care',['FEED'],'nadia')];child=newborn('nadia','Nadia');child['body']['nutrition']=.4;r.ledger.initialize(w,[giver,child]);self.assertEqual(r.step('giver')['status'],'PERFORMED');ctl['phase']='second';self.assertEqual(r.step('giver')['status'],'BLOCKED');ctl['memory']=memory()['id'];ctl['phase']='compare';self.assertEqual(r.step('giver')['status'],'PERFORMED');self.assertEqual(memory()['status'],'ACTOR_INACCESSIBLE');ctl['phase']='renew';self.assertEqual(r.step('giver')['status'],'BLOCKED');self.assertEqual(restored_access_qualified(owner(),memory(),r.ledger.world()[1]['clock']),choose);self.assertTrue(lived_attempt_memory_standing(owner(),'giver',memory()));ctl['phase']='final';self.assertEqual(r.step('giver')['status'],'PERFORMED');self.assertEqual(any(q.get('content')==product for q in owner()['memories']),choose);self.assertEqual(r.ledger.world()[1]['holdings']['giver']['food'],0.);self.assertNotIn(product,canonical(r.ledger.actor('nadia')[1]));self.assertTrue(r.verify()['valid']);print('DETACHED_ACCESS blocked caregiving',choose,flush=True)
    finally:r.close()

if __name__=='__main__':unittest.main()
