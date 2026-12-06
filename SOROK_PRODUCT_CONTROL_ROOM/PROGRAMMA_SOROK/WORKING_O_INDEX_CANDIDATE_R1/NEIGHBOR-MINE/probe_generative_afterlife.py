"""R87 exact-source controlled-policy runtime and bounded direct-function courts.
Documentary assessment only; no MII, live model, human or scientific inference.
R55 reference test pinned in generative evidence. Added nomination-abstention
and untried arms; direct inquiry tests distinguish a candidate from uptake.
"""
import sys,json,tempfile,hashlib
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
B=Path(__file__).resolve().parent
lock=json.loads((B/'actual_source_lock.json').read_text())
for x in lock['files']:
 b=(B/'actual_source'/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['blob'],x['path']
sys.path.insert(0,str(B/'actual_source/SEAM/ORACLE/UM_SOROK_ORGANISM_R3'))
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService, HeuristicSemanticProvider
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.practical_inquiry import offer_actor_inquiry,retain_personal_notice_exposure,notices_present
from um_sorok_organism.unintended_goods import possible_unintended_goods, one_sourcefree_provisional_end
from um_sorok_organism.types import adult
from um_sorok_organism.reflective_regulation import offer_private_rehearsals,perform_private_rehearsal,admit_private_possible_end
from um_sorok_organism.prospective_horizon import project_trial_horizons
SEED={'source_ref':'SOURCEFREE_FICTIONAL_PARENT_NOT_PYAT','answers':{'fictional_instrument_field':'fictional_no_source_truth'},'fictional_seed':{'projects':[{'object':'participate in already acquired ordinary speech','means':['SPEAK'],'priority':.2,'cue_terms':['home']}]}}

def arm(db, mode):
 state={'phase':'old','new':None}; seen=[]; trace=[]
 acquired=mode!='no_acquisition'; nominate=mode!='no_nomination'
 def cb(task,p):
  if task=='adult_constructor': return HeuristicSemanticProvider().propose(task,p)
  if task=='development':
   if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
   if state['phase']=='old' and acquired:return {'task':task,'candidates':p.get('historically_possible_cultural_references',[])}
   if state['phase']=='new':
    q=p.get('historically_possible_cross_object_significance',[]);seen.extend(deepcopy(q))
    if q and nominate:
     basis=deepcopy(q[0]['incidental_object_end_basis'])
     if mode=='forged':basis['source_practice_ref']='foreign'
     return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':q[0]['source_cue_ref'],'origin_material_object_ref':q[0]['world_material_object_ref'],'possible_object':'discover how different made things can be cared for','possible_means':['INSPECT'],'cue_terms':['material_object'],'incidental_object_end_basis':basis}]}
   if state['phase']=='takeup':
    q=p.get('historically_possible_incidental_takeup',[])
    if q:return {'task':task,'candidates':[{'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':q[0]['possible_end_ref'],'later_perceived_cue_ref':q[0]['later_perceived_cue_ref'],'incidental_takeup_basis':q[0],'means':['INSPECT']}]}
   return {'task':task,'candidates':[]}
  if task=='actor_attempt':
   if p['actor']['id']!='nadia':return {'task':task,'action':'WAIT'}
   if state['phase']=='old':return HeuristicSemanticProvider().propose(task,p)
   if state['phase']=='trial':
    q=[t for t in p.get('possible_end_trials',[]) if t.get('source_material_object_ref')==state['new']];trace.append({'trial_offers':len(q)})
    if q and mode!='untried':return {'task':task,'possible_end_trial_id':q[0]['trial_id']}
    return {'task':task,'action':'WAIT'}
   q=[a for a in p.get('practical_options',[]) if a['operation']=='INSPECT' and a.get('world_request',{}).get('material_object_ref')==state['new'] and (a.get('project_id') is not None)==(state['phase']=='project')]
   return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
  if task=='expression':return {'task':task,'surface':'The ordinary activity continues.'}
  raise AssertionError(task)
 service=ValidatingSemanticService(CallbackLLMProvider(cb));rt=ConstitutiveRuntime(str(db),semantic=service)
 try:
  rt.initialize([('father','Father',SEED),('mother','Mother',SEED)])
  assert rt.step('father',requested_action='MAKE_OBJECT')['status']=='PERFORMED'
  old=next(iter(rt.ledger.world('w1')[1]['material_objects']));rt.step('father',requested_action='SPEAK',object_ref=old)
  assert rt.step('nadia')['attempt']=='INSPECT';a=rt.snapshot('nadia');assert len(a['cultural_reference_practices'])==int(acquired) and not a['possible_ends'] and not a['projects']
  state['phase']='gap';rt.step('mother',requested_action='REST');assert rt.step('father',requested_action='MAKE_OBJECT')['status']=='PERFORMED'
  new=next(x for x in rt.ledger.world('w1')[1]['material_objects'] if x!=old);state['new']=new;state['phase']='new'
  if mode=='forged':
   before=deepcopy(rt.snapshot('nadia'))
   try:rt.step('nadia');raise AssertionError('forged accepted')
   except InvalidDevelopment as e:err=str(e)
   assert rt.snapshot('nadia')==before and rt.verify()['valid'];return {'mode':mode,'refused':err,'unchanged_actor':True,'valid':True}
  assert rt.step('nadia')['attempt']=='INSPECT';a=rt.snapshot('nadia');assert len(a['possible_ends'])==int(acquired and nominate) and not a['projects']
  if acquired and nominate:
   assert seen[0]['incidental_object_end_basis']['earlier_material_object_ref']==old and a['possible_ends'][0]['origin_material_object_ref']==new
  trace.append({'prior_cultural_references':len(a['cultural_reference_practices']),'cross_object_offers':len(seen),'ends':len(a['possible_ends']),'projects':len(a['projects']),'memory_count':len(a['memories']),'old_object':old,'new_object':new})
  assert rt.verify()['valid']
 finally:rt.close()
 cold=ConstitutiveRuntime(str(db),semantic=service)
 try:
  state['phase']='trial';out=cold.step('nadia');a=cold.snapshot('nadia');trace.append({'trial_attempt':out['attempt'],'trial_status':out['status'],'trial_history_count':sum(len(e.get('trial_history',[])) for e in a['possible_ends']),'projects':len(a['projects'])})
  state['phase']='takeup';out=cold.step('nadia');a=cold.snapshot('nadia');trace.append({'later_attempt':out['attempt'],'later_status':out['status'],'projects':len(a['projects'])})
  state['phase']='project';out=cold.step('nadia');trace.append({'project_attempt':out['attempt'],'project_status':out['status']})
  assert cold.verify()['valid'];return {'mode':mode,'trace':trace,'valid':True}
 finally:cold.close()

def inquiry():
 # Minimal typed source-function fixture, not an actual world/actor event.
 a={'id':'a','notice_exposures':[]}
 # Use actual adult body from a fictional initialized runtime instead of inventing eligibility.
 with tempfile.TemporaryDirectory() as td:
  r=ConstitutiveRuntime(str(Path(td)/'body.sqlite'));r.initialize([('father','Father',SEED),('mother','Mother',SEED)]);body=r.snapshot('father')['body'];r.close()
 x=SimpleNamespace(actor='a',location='home',cues=[{'kind':'public_notice_visible','public_notice_ref':'notice:n'}])
 c=SimpleNamespace(actor='a',clock=4,body=body,notice_exposures=[],power_exercises=[],institutional_expectations=[])
 no=offer_actor_inquiry(c,x);c.power_exercises=[{'attempt_status_analyst_receipt':'BLOCKED','encounter_location':'home','experience_ref':'exp:old','event_ref':'event:old'}];yes=offer_actor_inquiry(c,x)
 c.power_exercises[0]['encounter_location']='elsewhere';wrong_place=offer_actor_inquiry(c,x);c.power_exercises[0]['encounter_location']='home';c.notice_exposures=[{'public_notice_ref':'notice:n'}];already=offer_actor_inquiry(c,x)
 e={'actor':'a','clock':4,'ref':'exp:inspect','perceived_cues':[{'kind':'performed_inspect','public_notice_ref':'notice:n','id':'sign:n','tags':['posted words']}]};ret=retain_personal_notice_exposure(a,e,'event:inspect');again=retain_personal_notice_exposure(a,e,'event:inspect')
 assert not no['offered'] and len(yes['offered'])==1 and not wrong_place['offered'] and not already['offered'] and len(ret)==1 and not again
 assert a['notice_exposures'][0]['actor_comprehension']=='NOT_ESTABLISHED'
 return {'no_history':len(no['offered']),'blocked_history':yes,'wrong_place':len(wrong_place['offered']),'already_received':len(already['offered']),'receipt':a['notice_exposures'][0],'idempotent':not again,'scope':'direct function typed fixture; not runtime execution of inquiry'}

def incidental():
 a={'id':'a','possible_ends':[]}; e={'actor':'a','participated':True,'status':'PERFORMED','felt_enactment':{'attempted_operation':'MAKE_OBJECT'},'perceived_cues':[{'id':'s','kind':'performed_make_object','material_object_ref':'o','tags':['actual surface'],'modality':'visual'}]}
 sel={'project_id':'p','anticipated_difference':{'sign_tags':['expected surface']}}
 yes=possible_unintended_goods(a,e,sel,'ev');overlap=possible_unintended_goods(a,e,{'project_id':'p','anticipated_difference':{'sign_tags':['actual surface']}},'ev');none=possible_unintended_goods(a,{**e,'perceived_cues':[]},sel,'ev');nonstrict=possible_unintended_goods(a,e,None,'ev');assert len(yes)==1 and 'incidental_object_end_basis' in yes[0] and not overlap and not none and len(nonstrict)==1 and 'incidental_object_end_basis' not in nonstrict[0];assert len(one_sourcefree_provisional_end(yes,a))==1 and not one_sourcefree_provisional_end(yes+yes,a)
 return {'strict':yes,'overlap':overlap,'unreceived':none,'unselected_expectation':nonstrict,'ambiguous_fallback_refuses':True,'scope':'direct function typed fixture; does not establish actual unforeseen world consequence'}
def private():
 a=adult('a','A'); body=deepcopy(a['body']);body.update(language=.7,regulation=.6,rest=.8);a['body']=body
 a['memories']=[{'id':'m','status':'ACTOR_ACCESSIBLE','origin':['ev:old'],'experience':'exp:old','content':'remember an earlier tiring effort'}]
 a['evidence_paths']=[{'event':'ev:old','experience_ref':'exp:old','received_cue_refs':['cue:old']}]
 a['lived_genesis_episodes']=[{'event_ref':'ev:old','experience_ref':'exp:old','actor':'a','clock':1,'location':'home','received_sign_refs':['cue:old']}]
 a['expectations']=[];a['possible_ends']=[]
 opts=offer_private_rehearsals(a,4,'home',['WAIT','REST','ORIENT']);assert len(opts)==1
 assert not offer_private_rehearsals(a,4,'home',['WAIT','REST'],body={**body,'language':.1})
 assert not offer_private_rehearsals(a,4,'elsewhere',['WAIT','REST'])
 bad=deepcopy(a);bad['evidence_paths']*=2;assert not offer_private_rehearsals(bad,4,'home',['WAIT','REST'])
 sel={'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[],'private_rehearsal':{'option':opts[0],'imagined_content':'try resting before another effort'}}
 exp={'actor':'a','clock':5,'location':'home','ref':'exp:private','own_action':'WAIT','status':'PERFORMED','participated':True,'own_practical_selection':sel}
 assert perform_private_rehearsal(a,exp,'ev:private',{},body) is None
 forged=deepcopy(sel);forged['private_rehearsal']['option']['memory_ref']='foreign';badexp={**exp,'own_practical_selection':forged}
 try:perform_private_rehearsal(a,badexp,'ev:private',forged,body);raise AssertionError('foreign accepted')
 except ValueError as err:assert str(err)=='PRIVATE_REHEARSAL_STALE_OR_FOREIGN_SOURCE'
 rec=perform_private_rehearsal(a,exp,'ev:private',sel,body);assert rec['private_activity_not_new_world_event']
 end=admit_private_possible_end(a,exp,'ev:private',{'kind':'NOTICE_PRIVATE_POSSIBLE_END','rehearsal_ref':rec['id'],'possible_object':'try resting first','possible_means':['REST']});assert len(a['possible_ends'])==1
 c=SimpleNamespace(actor='a',clock=6,possible_ends=a['possible_ends'],memories=a['memories']);x=SimpleNamespace(actor='a',location='home',cues=[]);ops=[{'action':'REST'}]
 projected=project_trial_horizons(c,x,ops);assert projected['trials_offered']==1
 wrong=project_trial_horizons(c,SimpleNamespace(actor='a',location='elsewhere',cues=[]),[{'action':'REST'}]);assert wrong['trials_offered']==0
 return {'private_option':opts[0],'private_receipt':rec,'possible_end':a['possible_ends'][0],'future_trial':ops[0]['possible_end_trials'][0],'low_capacity_refused':True,'ambiguous_origin_refused':True,'wrong_location_refused':True,'bare_wait_no_private_receipt':True,'foreign_source_refused':True,'wrong_location_trial_refused':True,'scope':'direct source-function fixture, not runtime private-act or history-generation witness'}

if __name__=='__main__':
 with tempfile.TemporaryDirectory() as td:
  arms=[arm(Path(td)/(m+'.sqlite'),m) for m in ('acquired','no_acquisition','no_nomination','untried','forged')]
 assert [a['trace'][-1]['project_attempt'] for a in arms[:-1]]==['INSPECT','WAIT','WAIT','WAIT']
 assert [a['trace'][-2]['projects'] for a in arms[:-1]]==[1,0,0,0]
 assert [a['trace'][2]['trial_history_count'] for a in arms[:-1]]==[1,0,0,0]
 out={'cut':lock['cut'],'tree':lock['tree'],'source_files_verified':len(lock['files']),'arms':arms,'inquiry':inquiry(),'incidental':incidental(),'private':private()};print(json.dumps(out,indent=2))
