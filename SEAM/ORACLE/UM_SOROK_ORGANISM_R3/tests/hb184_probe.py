from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from test_h129_native_ordinary_material_sense import habitat
stage={'op':'TURN_OBJECT','obj':'tile'}
def cb(task,p):
 if task=='actor_attempt':
  opts=[o for o in p.get('practical_options',[]) if o.get('operation')==stage['op']]
  print('OPTIONS',canonical(opts)[:6000]); target=stage['obj']
  if stage['op']=='WAIT':return {'task':task,'action':'WAIT'}
  rows=[o for o in opts if o.get('world_request',{}).get('material_object_ref')==target]
  if len(rows)!=1:raise RuntimeError((stage,opts))
  return {'task':task,'practical_option_id':rows[0]['option_id']}
 if task=='development':
  if p['actor']['id']=='child':print('EXPERIENCE',canonical(p['experience'])[:18000])
  return {'task':task,'candidates':[]}
 if task=='expression':return {'task':task,'surface':'Ordinary life.'}
 raise RuntimeError(task)
with TemporaryDirectory() as d:
 r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
 try:
  w=habitat();w['material_objects']['tile']['ordinary_handling']['participants']=['a','child'];c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30
  r.ledger.initialize(w,[adult('a','A'),c]);print('STEP',r.step('child'));w=r.ledger.world()[1];a=r.ledger.actor('child')[1];print('AMBIENT',canonical(actor_ambient_access(w,a,'home')));print('PATH',canonical(a['evidence_paths'][-1]));print('EPISODE',canonical(a['lived_genesis_episodes'][-1]));print('PART',canonical(a['participation_history'][-1]));print('SOUND',canonical([q for q in w['cues'] if q.get('kind')=='ordinary_material_sound']));print('VERIFY',r.verify()['valid']);sound=next(q for q in actor_ambient_access(w,a,'home') if q.get('material_sound_cue_ref'));stage.update(op='ORIENT',obj=sound['ambient_feature_ref']);print('STEP2',r.step('child'));a=r.ledger.actor('child')[1];print('PATH2',canonical(a['evidence_paths'][-1]));print('EPISODE2',canonical(a['lived_genesis_episodes'][-1]));print('VERIFY2',r.verify()['valid']);print('PUBLIC',canonical(r.ledger.world()[1]['public_history']));print('OBJECT',canonical(r.ledger.world()[1]['material_objects']['tile']))
 finally:r.close()
