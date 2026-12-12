"""Actual prior meal; copied read-only adversarial variants; cold optional choice."""
import json,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,digest
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,compose,materialize,_recurrent_shared_meal_receipt
from um_sorok_organism.household_reproduction import POLICY
T=unittest.TestCase();stage={'choose':False};seen=[]
def policy(task,p):
 if task=='development':return {'task':task,'candidates':[]}
 if task=='expression':return {'task':task,'surface':'Ordinary life.'}
 if task=='actor_attempt':
  options=[q for q in p['practical_options'] if q['operation']=='EAT' and q['project_id'] is None]
  seen.append(bool(options))
  return {'task':task,'practical_option_id':options[0]['option_id']} if options and stage['choose'] else {'task':task,'action':'WAIT'}
 raise ValueError(task)
svc=ValidatingSemanticService(CallbackLLMProvider(policy));results={}
with tempfile.TemporaryDirectory() as d:
 db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
 try:
  w=blank_world();a=adult('a','A');a['body']['nutrition']=.3;b=adult('b','B');r.ledger.initialize(w,[a,b]);r.step('a');T.assertFalse(seen[-1]);T.assertEqual(r.step('a',requested_action='EAT')['status'],'PERFORMED');w=r.ledger.world()[1];a=r.ledger.actor('a')[1];ep=next(e for e in a['lived_genesis_episodes'] if e['actor_felt_attempt']=='EAT');event=ep['event_ref'];cue=next(s['cue_ref'] for s in ep['personally_perceived_sign_sources'] if s['kind']=='performed_eat');T.assertEqual(ep['selection_source'],'INJECTED_NOT_NATIVE_ACTOR_CHOICE');T.assertFalse(a['projects']);T.assertFalse(a['forms'])
  # The next native read is at the *same* clock as the previous receipt;
  # advance by an actual WAIT before requiring a strictly earlier receipt.
  r.step('a',requested_action='WAIT');w=r.ledger.world()[1];a=r.ledger.actor('a')[1];base=digest([w,a]);
  def probe(aa,ww):
   access=actor_access(aa,ww);s=compose(materialize(aa,ww),access);cs=[c for c in access.cues if c.get('kind')=='recurrent_shared_meal'];opts=[q for q in s.candidate_actions if q['action']=='EAT'];return bool(cs),bool(opts)
  for case in ('intact','episode','duplicate_episode','path','participation','sign','path_sign','participation_sign','relief','body_delta','future','other','foreign_sign','empty','no_shared','no_visual','no_site_access','fatigue','different_site','not_member','other_food_only'):
   aa,ww=deepcopy(a),deepcopy(w);e=next(x for x in aa['lived_genesis_episodes'] if x['event_ref']==event);p=next(x for x in aa['evidence_paths'] if x['event']==event);pr=next(x for x in aa['participation_history'] if x['event_ref']==event)
   if case=='episode':aa['lived_genesis_episodes'].remove(e)
   elif case=='duplicate_episode':aa['lived_genesis_episodes'].append(deepcopy(e))
   elif case=='path':aa['evidence_paths'].remove(p)
   elif case=='participation':aa['participation_history'].remove(pr)
   elif case=='sign':e['received_sign_refs'].remove(cue)
   elif case=='path_sign':p['lived_affect_signs_analytic_only']=[]
   elif case=='participation_sign':pr['received_cue_refs'].remove(cue)
   elif case=='relief':e['received_relief']={}
   elif case=='body_delta':pr['bodily_differences_objective_analytic_not_actor_beliefs']=[]
   elif case=='future':e['clock']=ww['clock']
   elif case=='other':e['actor']='b'
   elif case=='foreign_sign':next(x for x in e['personally_perceived_sign_sources'] if x['cue_ref']==cue)['source_actor']='b'
   elif case=='empty':ww['sites']['home']['food']=0
   elif case=='no_shared':ww['sites']['home']['shared_household_food']=False
   elif case=='no_visual':aa['body']['sensor']=0.
   elif case=='no_site_access':ww['sites']['home']['access']='controlled'
   elif case=='fatigue':aa['body']['rest']=.01
   elif case=='different_site':ww['positions']['a']='workshop';aa['location']='workshop'
   elif case=='other_food_only':ww['sites']['home']['food']=0;ww.setdefault('holdings',{}).setdefault('b',{})['food']=17
   elif case=='not_member':
    ww['accounts']['family-purse']=0.;ww['household_reproduction_charters']={'family':{'id':'family','policy':POLICY,'source_ref':'fictional family fixture','site':'home','purse':'family-purse','members':['b'],'contributors':['b'],'shoppers':['b'],'markets':['workshop'],'standing_interval':1,'standing_count':1,'cash_unit':1.}}
   # read-only projection from copied state; no assertion these mutations are actual history
   old=digest([aa,ww]);got=probe(aa,ww);T.assertEqual(digest([aa,ww]),old,case);expected=(True,True) if case=='intact' else (True,False) if case=='fatigue' else (False,False);T.assertEqual(got,expected,case);results[case]=got
  T.assertEqual(digest([w,a]),base);food=w['sites']['home']['food'];r.step('a');T.assertTrue(seen[-1]);T.assertEqual(r.ledger.world()[1]['sites']['home']['food'],food);T.assertFalse(r.ledger.actor('a')[1]['projects']);r.close();r=ConstitutiveRuntime(str(db),semantic=svc);stage['choose']=True;res=r.step('a');T.assertEqual((res['attempt'],res['status']),('EAT','PERFORMED'));T.assertEqual(r.ledger.world()[1]['sites']['home']['food'],food-1);T.assertFalse(r.ledger.actor('a')[1]['projects']);T.assertTrue(r.verify()['valid']);results['actual_decline_then_cold_meal']={'food_before':food,'food_after':food-1,'project_free':True,'prior_requested_not_elected':True}
 finally:r.close()
print(json.dumps(results,sort_keys=True,indent=2))
