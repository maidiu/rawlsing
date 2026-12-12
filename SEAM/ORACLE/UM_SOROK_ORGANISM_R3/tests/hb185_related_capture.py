"""HB183 native related-self revision, derived from the attributed MINE-A proof witness."""
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.historical_formation import _receiving_exercise
from um_sorok_organism.livelihood_history import possible_relief_reconstitution
from um_sorok_organism.types import digest,stable_id
import um_sorok_organism.runtime as runtime_module
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider
from um_sorok_organism.development import InvalidDevelopment
PARENT={'source_ref':'r19_fictional_not_PYAT','source_grade':'UNQUALIFIED_FICTIONAL_TEST_FIXTURE','answers':{'r19_synthetic':'no_real_respondent_hypothesis'},'fictional_seed':{'projects':[]}}
def employment_spec():return {'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'r19_sourcefree_existing_enterprise_employment','site':'workshop','controller':'workshop_steward','eligible_workers':['mother','father'],'delegates':['father']}
def need(x,msg):
 if not x:raise RuntimeError(msg)
def arm(mode):
 stage={'name':'quiet'}; refs={}; out={}; offers=[]; issued=[]; nominated=[]
 def cb(task,p):
  if task=='adult_constructor':return HeuristicSemanticProvider().propose(task,p)
  if task=='expression':return {'task':task,'surface':'Ordinary life continues.'}
  if task=='actor_attempt':
   if stage['name']=='later':
    work=any(o.get('operation')=='WORK' for o in p.get('practical_options',[]))
    pressure=any(c.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE' and c.get('action')=='WORK' and c.get('polarity')=='APPROACH' for c in p['situated']['currents'])
    return {'task':task,'action':'WORK' if work and pressure else 'WAIT'}
   return {'task':task,'action':{'origin':'WORK','self':'WORK','restgood':'REST','restself':'REST','relief':'DRAW_WAGE_RELIEF'}.get(stage['name'],'WAIT')}
  if task=='development':
   if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
   cs=[]; e=p['experience'];name=stage['name']
   if name=='origin':
    q=p.get('historically_possible_recurrent_livelihood_orientation',[])
    if q and not p.get('actor_historical_orientations_analyst_only'):
     g=q[0];cs=[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'WORK','orientation_mode':'APPROACH','perceived_cue_ref':g['current_received_work_sign_ref'],'recurrent_work_practice':{k:g[k] for k in ('prior_exercised_work_refs','current_received_work_sign_ref','current_world_event_ref')}}]
   if name=='self' and e['own_action']=='WORK' and e['status']=='PERFORMED':
    cs=[{'kind':'ACTOR_SELF_MODEL','operative_action':'WORK','orientation_mode':'APPROACH','source_orientation_ref':refs['origin'],'claim':'I am worthy through reliable work'}]
   if name=='restgood' and e['own_action']=='REST' and e['status']=='PERFORMED':
    cs=[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'REST','orientation_mode':'APPROACH'}]
   if name=='restself' and e['own_action']=='REST' and e['status']=='PERFORMED':
    cs=[{'kind':'ACTOR_SELF_MODEL','operative_action':'REST','orientation_mode':'APPROACH','source_orientation_ref':refs['restgood'],'claim':'Rest matters for itself'}]
   if name=='relief':
    q=p.get('historically_possible_relief_reconstitution',[]);offers.extend(deepcopy(q))
    if q:
     if mode!='none':cs=[deepcopy(q[0])]
     if mode=='hypothesis':cs.append({'kind':'ACTOR_SELF_MODEL','claim':'I no longer value respectability'})
     issued[:]=deepcopy(p.get('historically_possible_related_self_reconstitutions',[]));need(len(issued)==1,'native related self offer');need(issued[0]['self_organization_ref']==refs['self'],'wrong relation target');out['related_offer_count']=len(issued);out['unrelated_self_not_offered']=True
     if mode in ('both','wrong_relation','selfonly','missingissuer','both_reverse'):
      from um_sorok_organism.inference_handoffs import expand_development_decisions
      field='historically_possible_related_self_reconstitutions'
      c=expand_development_decisions(p,{'task':'development','decisions':[{'offer':field,'index':0,'construct':'EXACT','augment':{}}]})['candidates'][0];need(c==issued[0],'wire lowering')
      try:expand_development_decisions(p,{'task':'development','decisions':[{'offer':field,'index':0,'construct':'EXACT','augment':{'self_organization_ref':refs['restself']}}]})
      except ValueError:out['wire_forged_target_refused']=True
      else:raise RuntimeError('wire forged target')
      if mode=='wrong_relation':c['self_organization_ref']=refs['restself']
      cs=([] if mode=='selfonly' else cs)+[c]
      if mode=='both_reverse':cs.reverse()
   return {'task':task,'candidates':cs}
  raise RuntimeError(task)
 svc=ValidatingSemanticService(CallbackLLMProvider(cb))
 with TemporaryDirectory() as d:
  db=Path(d)/'life';rt=ConstitutiveRuntime(str(db),semantic=svc)
  def a():return rt.ledger.actor('mother')[1]
  def w():return rt.ledger.world('w1')[1]
  def step(aid,op=None,**kw):
   r=rt.step(aid,requested_action=op,**kw) if op else rt.step(aid)
   need(r['status']=='PERFORMED',str((aid,op,r)));return r
  def rest(n=2,aid='mother'):
   stage['name']='quiet'
   for _ in range(n):step(aid,'REST')
  try:
   rt.initialize([('mother','Mother',PARENT),('father','Father',PARENT)])
   spec=rt.register_sourcefree_work_regime(employment_spec())
   for aid in ('mother','father'):
    step(aid,'MOVE',object_ref='workshop');step(aid,'INSPECT',object_ref=spec['terms_notice_ref']);step(aid,'ACCEPT_WORK_TERMS')
   for _ in range(3):
    rest();stage['name']='origin';need(step('mother')['attempt']=='WORK','work selection')
   old=a()['historical_orientations'];need(len(old)==1,'work orientation count');refs['origin']=old[0]['id']
   rest();stage['name']='self';need(step('mother')['attempt']=='WORK','self later work selection');own=a()['self_model']['operative'];need(len(own)==1 and own[0]['source_orientation_ref']==refs['origin'],'self derivation');refs['self']=own[0]['id']
   rest();stage['name']='restgood';need(step('mother')['attempt']=='REST','rest selection');restgood=[x for x in a()['historical_orientations'] if x['operation']=='REST'];need(len(restgood)==1,'restgood formation');refs['restgood']=restgood[0]['id'];stage['name']='restself';need(step('mother')['attempt']=='REST','rest self');rs=[x for x in a()['self_model']['operative'] if x['operation']=='REST'];need(len(rs)==1,'rest self formation');refs['restself']=rs[0]['id']
   rest();rest(1,'father');step('father','WORK');step('father','CONTRIBUTE_WAGE_RELIEF');step('father','SUSPEND_WAGE_WORK',target='mother');blocked=rt.step('mother',requested_action='WORK');need(blocked['status']=='BLOCKED','actual suspension failed')
   before=deepcopy(w());ab=deepcopy(a());stage['name']='relief'
   def relief_step():
    if mode=='missingissuer':
     orig=runtime_module.admit
     def admit_without_related(*args,**kwargs):return orig(*args,**{**kwargs,'issued_related_self':()})
     with patch.object(runtime_module,'admit',admit_without_related):return rt.step('mother')
    from um_sorok_organism.inference_lab import WorkloadCapture
    from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions,_recorded_issued
    cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HB185_RELATED_SELF',sourcefree_fixture_attested=True)
    obs=AdmissionCapture(cap);native=runtime_module.admit;orig=CallbackLLMProvider.propose;pending=[False]
    class Direct:
     def __init__(self,p):self.provider=p
     def propose(self,task,packet):return orig(self.provider,task,packet)
    def bridge(provider,task,p):
     if task=='development' and p.get('actor',{}).get('id')=='mother' and p.get('historically_possible_related_self_reconstitutions'):
      ans=cap.invoke(Direct(provider),task,p);pending[0]=True;return ans
     return orig(provider,task,p)
    def observe(*args,**kw):
     if pending[0]:pending[0]=False;return obs.invoke(native,*args,**kw)
     return native(*args,**kw)
    with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(runtime_module,'admit',observe):res=rt.step('mother')
    state={'world':w(),'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state)
    need(len(verify_admissions(doc,wit))==1,'actual replay')
    packet=doc['payload']['rows'][0]['packet'];row=wit['payload']['rows'][0];key='issued_related_self';need(row['issued_psychological_evidence'][key]==packet['historically_possible_related_self_reconstitutions'] and len(row['issued_psychological_evidence'][key])==1,'actual issuer')
    for mutation in ('missing','empty','tampered'):
     bad=deepcopy(wit);e=bad['payload']['rows'][0]['issued_psychological_evidence']
     if mutation=='missing':del e[key]
     elif mutation=='empty':e[key]=[]
     else:e[key][0]['self_organization_ref']='invented'
     bad['sha256']=digest(bad['payload'])
     try:verify_admissions(doc,bad)
     except ValueError as ex:need('LAB_ADMISSION_ISSUER_MISMATCH' in str(ex),'wrong refusal')
     else:raise RuntimeError('false capture accepted')
    empty=deepcopy(packet);empty.pop('historically_possible_related_self_reconstitutions');legacy=deepcopy(row);del legacy['issued_psychological_evidence'][key];need(_recorded_issued(legacy,empty)[key]==[],'empty legacy compatibility');print('HB185 ACTUAL RELATED SELF CAPTURE REPLAY PASS; THREE ADVERSARIES REFUSED; EMPTY LEGACY PASS')
    return res
   if mode in ('wrong_relation','missingissuer'):
    try:relief_step()
    except InvalidDevelopment as ex:out['atomic_refusal']=str(ex);need('RELATED_SELF_RELIEF_REVISION_UNQUALIFIED' in str(ex),'unexpected refusal')
    else:raise RuntimeError('unqualified self accepted')
    need(a()==ab and w()==before and rt.verify()['valid'],'rollback failed');return out
   res=relief_step();need(res['attempt']=='DRAW_WAGE_RELIEF' and res['status']=='PERFORMED','relief selected');need(len(offers)==1,'expected one offer');ww=w();need(ww['accounts']['mother']==before['accounts']['mother']+.25 and ww['accounts'][spec['relief_pool_ref']]==0 and ww['work_regimes']['workshop']['contracts']['mother']['status']=='ACTIVE','actual relief settlement')
   out['relief_payment']=ww['accounts']['mother']-before['accounts']['mother'];after=a();need(after['historical_orientations'][1]==ab['historical_orientations'][1],'unrelated REST altered');need({k:v for k,v in after['historical_orientations'][0].items() if k!='revisions'}=={k:v for k,v in ab['historical_orientations'][0].items() if k!='revisions'},'origin erased');need({k:v for k,v in after['self_model']['operative'][0].items() if k!='revisions'}=={k:v for k,v in ab['self_model']['operative'][0].items() if k!='revisions'},'derived record erased');out['orientation_revisions']=len(after['historical_orientations'][0]['revisions']);out['self_revisions']=len(after['self_model']['operative'][0]['revisions']);need(after['self_model']['operative'][1]==ab['self_model']['operative'][1],'unrelated operative self altered');out['narrative_only']=len(after['self_model'].get('hypotheses',[]))-len(ab['self_model'].get('hypotheses',[]))
   if mode in ('both','selfonly','both_reverse'):
    from um_sorok_organism.historical_self_organization import project_qualified_self_model
    sf=after['self_model']['operative'][0];rev,=sf['revisions'];b=rev['related_self_relief_basis'];need(b==issued[0]['related_self_relief_basis'],'historical basis not retained');need(project_qualified_self_model(after)==after['self_model'],'valid historical projection')
    rel=b['current_typed_relief_basis'];ep=b['derived_episode_ref'];sr=refs['self'];first=b['prior_work_receipts'][0]['ref']
    for label,mut in [('derived_episode',lambda x:x.update(lived_genesis_episodes=[z for z in x['lived_genesis_episodes'] if z['id']!=ep])),('source_relation',lambda x:next(z for z in x['self_model']['operative'] if z['id']==sr).update(source_orientation_ref=refs['restgood'])),('source_event',lambda x:next(z for z in x['self_model']['operative'] if z['id']==sr).update(source_event='invented')),('prior_work',lambda x:x.update(power_exercises=[z for z in x['power_exercises'] if z['id']!=first])),('relief_path',lambda x:x.update(evidence_paths=[z for z in x['evidence_paths'] if z['event']!=rel['relief_event_ref']])),('relief_participation',lambda x:x.update(participation_history=[z for z in x['participation_history'] if z['event_ref']!=rel['relief_event_ref']])),('unfinished',lambda x:x.update(labor_dependency_encounters=[z for z in x['labor_dependency_encounters'] if z['id']!=rel['unfinished_work_ref']])),('origin_constitution',lambda x:next(z for z in x['historical_orientations'] if z['id']==refs['origin']).update(orientation_mode='WITHHOLD'))]:
     cut=deepcopy(after);mut(cut);proj=project_qualified_self_model(cut);need(not proj['operative'][0]['revisions'],'historical source cut retained revision '+label);need(proj['operative'][1]==after['self_model']['operative'][1],'unrelated self changed');need(len(cut['self_model']['operative'][0]['revisions'])==1,'raw revision erased');out['cut_'+label]='withheld'
    # Verify actual constitution consumer, not only helper.
    from um_sorok_organism.constitution import materialize
    cut=deepcopy(after);cut['lived_genesis_episodes']=[z for z in cut['lived_genesis_episodes'] if z['id']!=ep];need(not materialize(cut,w()).self_model['operative'][0]['revisions'],'materialize failed to read projection');out['cold_projection_cut']=True
   rest(5);need(rt.verify()['valid'],'ledger invalid before reopen')
  finally:rt.close()
  rt=ConstitutiveRuntime(str(db),semantic=svc)
  try:
   view=rt.situated('mother');need(any(o['action']=='WORK' for o in view['candidate_actions']),'work not feasible');labels={v:k for k,v in refs.items()};out['cold_currents']=sorted(labels[c['ref']] for c in view['currents'] if c.get('ref') in labels and c.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE');expected={'none':['origin','self','restgood','restself'],'origin':['self','restgood','restself'],'hypothesis':['self','restgood','restself'],'both':['restgood','restself'],'both_reverse':['restgood','restself'],'selfonly':['origin','restgood','restself']}[mode];need(out['cold_currents']==sorted(expected),str(out));cash=w()['accounts']['mother'];stage['name']='later';q=step('mother');out['cold_choice']=q['attempt'];out['later_wage']=round(w()['accounts']['mother']-cash,5);need(q['attempt']==('WAIT' if mode in ('both','both_reverse') else 'WORK'),'incorrect cold choice');need(out['later_wage']==(0 if mode in ('both','both_reverse') else .25),'later wage mismatch');need(rt.verify()['valid'],'invalid cold ledger')
  finally:rt.close()
 return out
print(json.dumps(arm('both'),sort_keys=True,indent=2))
