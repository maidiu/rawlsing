"""MINE-B derived from C90 tests/test_h25_m1_affect_generativity.py
blob 4a28c8586af23df10bbf8178c214f193cfa5ee92.
Shortened to actual affect genealogy, changed selected purpose of same CARE,
optional further form/undertaking, cold REST; excludes original FEED sequel.
"""
import tempfile, unittest, json, sys
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import exercised_affect_source_rows
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import compose,materialize,actor_access

ADAPTED='adapted' in sys.argv
class Court(unittest.TestCase):
 def arm(self,db,mode):
  c={'stage':'first','origins':{}}
  selected={'single':['recovery'],'joint':['duty','recovery'],'reverse':['recovery','duty'],'other':['duty'],'decline':['duty','recovery'],'injected':[]}[mode]
  expect=mode=='single' or ADAPTED and mode in ('joint','reverse','decline')
  formed=expect and mode!='decline'
  def policy(task,p):
   stage=c['stage'];aid=p.get('actor',{}).get('id')
   if task=='expression':return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if aid!='worker':return {'task':task,'action':'WAIT'}
    if stage=='first':return {'task':task,'action':'CARE','project_ids':['duty','recovery']}
    if stage=='exercise':
     if len(selected)>1:return {'task':task,'action':'CARE','project_ids':selected}
     if selected:
      rows=[q for q in p['practical_options'] if q.get('project_id')==selected[0] and q['operation']=='CARE']
      self.assertEqual(len(rows),1)
      return {'task':task,'practical_option_id':rows[0]['option_id']}
    if stage=='receive':return {'task':task,'action':'REST'}
    if stage=='later':
     rows=[q for q in p['practical_options'] if q.get('project_id')=='sustain_recovery' and q['operation']=='REST']
     return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development')
   if aid!='worker':return {'task':task,'candidates':[]}
   if stage=='appraise':
    q=[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':x['expectation_ref'],'perceived_cue_ref':x['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_DISAPPOINTED' if x['expectation_ref']==c['origins']['duty'] else 'ACTOR_INTERPRETS_SUPPORTED'} for x in p['historically_possible_delayed_appraisals'] if x['expectation_ref'] in c['origins'].values()]
    self.assertEqual(len(q),2);return {'task':task,'candidates':q}
   if stage in ('first_affect','higher'):
    pid='duty' if stage=='first_affect' else 'recovery';obj=None if stage=='first_affect' else c['parent']
    q,=[q for q in p['historically_possible_activity_affects'] if q['project_ref']==pid and q['object_affect_ref']==obj]
    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'differentiated unease','personal_sense':'Care alone leaves nourishment unresolved.' if obj is None else 'The closeness I seek can conflict with feeding the child right now.','course_orientation':'APPROACH' if obj is None else 'WITHHOLD'}]}
   if stage=='receive':
    offers=p.get('historically_exercised_affect_sources',[]);c['offers']=deepcopy(offers)
    self.assertEqual(bool(offers),expect)
    if not formed:return {'task':task,'candidates':[]}
    self.assertEqual(len(offers),1)
    ex=p['experience'];sign,=[q for q in ex['perceived_cues'] if q.get('kind')=='performed_rest' and q.get('source_actor')=='worker']
    basis={'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[offers[0]['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':offers[0]['id']}
    return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':basis,'form':{'id':'sustain-recovery','kind':'MEDIATOR','content':'Allow myself a separate interval of recovery when closeness and feeding pull differently.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'new_undertaking':{'id':'sustain_recovery','object':'Maintain a distinct restorative interval','motive':'Care and nourishment need not absorb every interval.','means':['REST'],'priority':.9}}]}
   return {'task':task,'candidates':[]}
  svc=ValidatingSemanticService(CallbackLLMProvider(policy))
  def runtime():return ConstitutiveRuntime(str(db),semantic=svc)
  rt=runtime()
  def actor():return rt.ledger.actor('worker')[1]
  try:
   a=adult('worker','Mara');a['projects']=[{'id':'duty','object':'keep child nourished','addressed_party_ref':'child','means':['CARE','FEED'],'status':'active','expected_difference':{'feature':'availability','direction':'PRESERVE','sign_tags':['wait']}},{'id':'recovery','object':'sustain closeness with child','addressed_party_ref':'child','means':['CARE'],'status':'active','expected_difference':{'feature':'room for myself','direction':'MORE','sign_tags':['wait']}}]
   w=blank_world();w['sites']['home']['food']=1;rt.ledger.initialize(w,[a,newborn('child','Child'),adult('other','Other')]);self.assertEqual(rt.step('worker')['status'],'PERFORMED')
   c['stage']='quiet';self.assertEqual(rt.step('worker',requested_action='CARE',target='child')['status'],'PERFORMED')
   c['origins']={e['project_id']:e['id'] for e in actor()['expectations']};self.assertEqual(set(c['origins']),{'duty','recovery'})
   self.assertEqual(len({e['origin_event'] for e in actor()['expectations']}),1)
   rt.step('worker');c['stage']='appraise';rt.step('worker');c['stage']='first_affect';rt.step('worker')
   c['parent']=next(e['affective_organizations'][0]['id'] for e in actor()['expectations'] if e['project_id']=='duty')
   c['stage']='quiet';rt.step('worker');c['stage']='higher';rt.step('worker');affects=[f for e in actor()['expectations'] for f in e.get('affective_organizations',[])];self.assertEqual(len(affects),2)
   c['stage']='exercise';exercise=rt.step('worker',requested_action='CARE',target='child') if mode=='injected' else rt.step('worker');self.assertEqual((exercise['attempt'],exercise['status']),('CARE','PERFORMED'))
   state=actor();path=state['evidence_paths'][-1];ep=state['lived_genesis_episodes'][-1]
   if 'debug' in sys.argv:print('EXERCISE',mode,json.dumps({'path':path,'episode':ep,'part':state['participation_history'][-1],'projects':[{k:p.get(k) for k in ('id','addressed_party_ref','operational_history','lived_attempt_history')} for p in state['projects']]},sort_keys=True))
   rows=exercised_affect_source_rows(state,'home',rt.ledger.world()[1]['clock']+1);self.assertEqual(bool(rows),expect)
   effect=rt.ledger.actor('child')[1]['body'];body=state['body'];
   if self.matched is None:self.matched=(body,effect)
   else:self.assertEqual((body,effect),self.matched)
   c['stage']='receive';result=rt.step('worker');self.assertEqual((result['attempt'],result['status']),('REST','PERFORMED'));state=actor();self.assertEqual('sustain-recovery' in state['forms'],formed);self.assertEqual([f for e in state['expectations'] for f in e.get('affective_organizations',[])],affects)
   cuts=[]
   if formed:
    f=state['forms']['sustain-recovery'];self.assertTrue(historical_form_standing(state,f));u=f['historical_formation']['exercised_affect_use'];self.assertEqual(u,c['offers'][0]);ev=u['event_ref'];self.assertEqual(u['project_ref'],'recovery')
    def cut(name,mut):
     s=deepcopy(state);mut(s);self.assertFalse(historical_form_standing(s,s['forms']['sustain-recovery']),name);cuts.append(name)
    cut('source_path',lambda s:s.update(evidence_paths=[x for x in s['evidence_paths'] if x['event']!=ev]))
    cut('participation',lambda s:s.update(participation_history=[x for x in s['participation_history'] if x['event_ref']!=ev]))
    cut('affect_origin',lambda s:s.update(evidence_paths=[x for x in s['evidence_paths'] if x['event']!=next(y for y in affects if y['id']==u['affect_ref'])['origin_event_ref']]))
    if len(selected)>1:
     cut('other_project_operation',lambda s:next(x for x in s['projects'] if x['id']=='duty').update(operational_history=[x for x in next(p for p in s['projects'] if p['id']=='duty')['operational_history'] if x['event']!=ev]))
     cut('other_project_lived',lambda s:next(x for x in s['projects'] if x['id']=='duty').update(lived_attempt_history=[x for x in next(p for p in s['projects'] if p['id']=='duty')['lived_attempt_history'] if x['event']!=ev]))
     cut('selected_set',lambda s:next(x for x in s['evidence_paths'] if x['event']==ev).update(selected_project_refs=['recovery']))
     cut('wrong_option',lambda s:next(x for x in s['evidence_paths'] if x['event']==ev).update(practical_option_ref='forged'))
     cut('wrong_recipient',lambda s:next(x for x in s['lived_genesis_episodes'] if x['event_ref']==ev).update(selected_addressed_party_ref='other'))
     cut('frozen_joint_context',lambda s:next(x for x in s['evidence_paths'] if x['event']==ev)['selected_exercised_affect_candidates_analytic_only'][0].update(joint_option_ref='forged'))
   before=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=runtime();self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors()));c['stage']='later';result=rt.step('worker');self.assertEqual((result['attempt'],result['status']),('REST' if formed else 'WAIT','PERFORMED'));self.assertTrue(rt.verify()['valid'])
   return {'mode':mode,'selected':selected,'rows':len(rows),'offer':len(c['offers']),'formed':formed,'later':result['attempt'],'child_body':effect,'actor_body':body,'cuts':cuts}
  finally:rt.close()
 def run_all(self):
  self.matched=None
  with tempfile.TemporaryDirectory() as d:
   return [self.arm(Path(d)/f'{mode}.db',mode) for mode in ('single','joint','reverse','other','decline','injected')]
if __name__=='__main__':print(json.dumps(Court().run_all(),sort_keys=True))
