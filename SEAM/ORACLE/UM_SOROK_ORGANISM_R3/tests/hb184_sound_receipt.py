"""Actual particular sensory receipt, not temporal organization or motive."""
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,canonical,stable_id
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.modality_history import SOUND_FIELD,qualified_oriented_material_sound
from test_h129_native_ordinary_material_sense import habitat
import json

def need(x,msg):
 if not x:raise RuntimeError(msg)

def arm(mode):
 stage={'op':'TURN_OBJECT','obj':'tile'};out={}
 def cb(task,p):
  if task=='actor_attempt':
   if stage['op']=='WAIT':return {'task':task,'action':'WAIT'}
   rows=[o for o in p.get('practical_options',[]) if o.get('operation')==stage['op'] and o.get('world_request',{}).get('material_object_ref')==stage['obj']]
   need(len(rows)==1,'exact practical option '+str(rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
  if task=='development':return {'task':task,'candidates':[]}
  if task=='expression':return {'task':task,'surface':'Ordinary life.'}
  raise RuntimeError(task)
 svc=ValidatingSemanticService(CallbackLLMProvider(cb))
 with TemporaryDirectory() as d:
  db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
  try:
   w=habitat();w['material_objects']['tile']['ordinary_handling']['participants']=['a','child'];c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30 # declared sourcefree feasible initial body, not developmental attainment
   if mode=='metal':w['material_objects']['tile']['ordinary_sound']['operations']['TURN_OBJECT']['quality']='a metallic rattle'
   r.ledger.initialize(w,[adult('a','A'),c])
   emitter='a' if mode=='other' else 'child';step=r.step(emitter);need(step['status']=='PERFORMED' and step['attempt']=='TURN_OBJECT','actual emit')
   w=r.ledger.world()[1];a=r.ledger.actor('child')[1];sounds=[q for q in actor_ambient_access(w,a,'home') if q.get('material_sound_cue_ref')];need(len(sounds)==1,'actual present sound');sound=sounds[0];need(sound.get('source_actor') is None and 'material_sound_object_ref' not in sound,'hidden identity exposed');stage.update(op='ORIENT',obj=sound['ambient_feature_ref'])
   if mode=='missed':stage.update(op='WAIT');step=r.step('child')
   elif mode=='requested':step=r.step('child',requested_action='ORIENT',object_ref=sound['ambient_feature_ref'])
   else:step=r.step('child')
   need(step['status']=='PERFORMED','actual child act');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];p=a['evidence_paths'][-1];raw=p.get(SOUND_FIELD);q=qualified_oriented_material_sound(w,a,p);out.update(receipt=raw is not None,selected_source=None if q is None else q['source_configuration_analytic_only'],quality=None if raw is None else raw['ambient_quality'])
   if mode=='missed':need(raw is None and q is None,'unreceived sound backfilled')
   elif mode=='requested':need(raw is not None and q is None,'requested receipt wrongly credited as elected')
   else:
    need(q is not None and q['source_configuration_analytic_only']==('INDEPENDENT_OTHER_EMISSION' if mode=='other' else 'OWN_ACTUAL_EMISSION'),'analytic provenance')
    need(set(raw)=={'id','actor','event','experience_ref','location','clock','received_sign_ref','ambient_feature_ref','ambient_quality','material_sound_cue_ref','modality','source_identity_not_received','not_cause_or_value_inference'},'receipt leaks hidden identity')
    cuts=[]
    for name in ('path_receipt','received_sign','participation','episode_selection','world_emission','world_orientation','world_mutation','quality_rebind'):
     aa=deepcopy(a);ww=deepcopy(w);pp=aa['evidence_paths'][-1]
     if name=='path_receipt':pp.pop(SOUND_FIELD)
     if name=='received_sign':pp['received_cue_refs'].remove(raw['received_sign_ref'])
     if name=='participation':aa['participation_history']=[x for x in aa['participation_history'] if x['event_ref']!=raw['event']]
     if name=='episode_selection':aa['lived_genesis_episodes'][-1]['selection_source']='EXTERNAL_RESEARCH_PLAN'
     if name=='world_emission':ww['cues']=[x for x in ww['cues'] if x['id']!=raw['material_sound_cue_ref']]
     if name=='world_orientation':ww['public_history']=[x for x in ww['public_history'] if x.get('primary_occurrence_cue_ref')!=raw['received_sign_ref']]
     if name=='world_mutation':ww['public_history']=[x for x in ww['public_history'] if x.get('material_sound_cue_ref')!=raw['material_sound_cue_ref']]
     if name=='quality_rebind':
      rr=pp[SOUND_FIELD];rr['ambient_quality']='fabricated quality';rr['id']=stable_id('received_oriented_material_sound',{k:v for k,v in rr.items() if k!='id'})
     need(qualified_oriented_material_sound(ww,aa,pp) is None,'accepted cut '+name);cuts.append(name)
    out['cuts']=cuts;stage.update(op='WAIT');need(r.step('child')['status']=='PERFORMED','interval wait');need(r.verify()['valid'],'before cold verify');r.close();r=ConstitutiveRuntime(db,semantic=svc);a=r.ledger.actor('child')[1];w=r.ledger.world()[1];ps=[p for p in a['evidence_paths'] if p.get(SOUND_FIELD,{}).get('id')==raw['id']];need(len(ps)==1 and qualified_oriented_material_sound(w,a,ps[0])==q,'cold historical read');need(not any(x.get('material_sound_cue_ref')==raw['material_sound_cue_ref'] for x in actor_ambient_access(w,a,'home')),'past sound now present');out['cold_after_interval']=True
   need(not a['forms'] and not a['projects'] and not a['expectations'],'unearned psychic acquisition');need(r.verify()['valid'],'ledger');return out
  finally:r.close()
if __name__=='__main__':print(json.dumps({m:arm(m) for m in ('own','other','metal','requested','missed')},sort_keys=True))
