"""Actual distinct affective histories become one new object, not merged parents."""
import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,canonical,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.reflective_regulation import private_lived_affect_memory_witness

class PluralAffectiveObjects(unittest.TestCase):
 def arm(self,db,mode):
  aid='person';other='other';ctl={'phase':'idle','parents':[]};texts=['The quiet company is welcome.','The object making is unsettling.'];sense='These different concerns can coexist without resolution.'
  def callback(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(sense,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('compare','recursive'):
     rows=p.get('private_comparison_options',[]);refs=ctl['parents'] if phase=='compare' else [ctl['parents'][0],ctl['child']]
     offers=[[q for q in rows if q.get('lived_affect_object',{}).get('form_ref')==f] for f in refs]
     if mode=='one_parent' and phase=='compare':self.assertEqual([len(o) for o in offers],[1,0]);return {'task':task,'action':'WAIT'}
     self.assertEqual([len(o) for o in offers],[1,1],offers);return {'task':task,'action':'WAIT','private_rehearsal_id':offers[0][0]['rehearsal_id'],'private_rehearsal_companion_id':offers[1][0]['rehearsal_id'],'private_rehearsal_content':sense}
    if phase=='later':
     ctl['active']={q['id'] for q in p['situated']['recruited']}
     if ctl.get('child') in ctl['active'] and ctl.get('orientation')=='WITHHOLD':return {'task':task,'action':'WAIT'}
     opts=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='ordinary'];self.assertEqual(len(opts),1);return {'task':task,'practical_option_id':opts[0]['option_id']}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase in ('first','second'):
    n=int(phase=='second');cue=next(c for c in ex['perceived_cues'] if c['kind']=='performed_'+('make_object' if n else 'rest') and c.get('source_actor')==other);offer=next(q for q in p['historically_possible_received_event_memories'] if q['received_event_memory_ref']==cue['id'])
    b,=[q for q in p['historically_possible_lived_affects'] if q['source_kind']=='INDEPENDENT_RECEIVED_SIGN' and q['object_affect_ref'] is None and q['current_cue_ref']==offer['received_event_memory_ref']]
    fid=stable_id('lived_form_affect',{'actor':aid,'basis':b});ctl['parents'].append(fid)
    cs=[{'kind':'MEMORY','received_event_memory_ref':offer['received_event_memory_ref'],'content':texts[n],'cue_terms':[]}]
    if not (n and mode=='one_parent'):cs.insert(0,{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':texts[n],'personal_sense':texts[n],'course_orientation':'WITHHOLD' if n else 'APPROACH'})
   if phase in ('compare','recursive') and mode!='one_parent':
    b,=[q for q in p['historically_possible_lived_affects'] if q.get('plural_affective_objects')];self.assertEqual(len(b['plural_affective_objects']),2)
    refs=ctl['parents'] if phase=='compare' else [ctl['parents'][0],ctl['child']];self.assertEqual({q['form_ref'] for q in b['plural_affective_objects']},set(refs));self.assertIsNone(b['object_affect_ref'])
    if mode!='abstain':
     if phase=='compare':ctl['child']=stable_id('lived_form_affect',{'actor':aid,'basis':b});ctl['orientation']='APPROACH' if mode=='approach' else 'WITHHOLD'
     anchor='performed_rest' if mode=='alternate' else 'performed_make_object';self.assertIn(anchor,b['cue_terms']);terms=['fabricated'] if mode=='forge' else [anchor]
     cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Affect about two distinct concerns','personal_sense':sense,'course_orientation':ctl['orientation'],'recruitment_terms':terms}]
     if phase=='compare' and mode=='recursive':cs.append({'kind':'MEMORY','private_lived_affect_memory_basis':b,'content':sense,'cue_terms':[]})
   return {'task':task,'candidates':cs}
  service=ValidatingSemanticService(CallbackLLMProvider(callback));r=ConstitutiveRuntime(str(db),semantic=service)
  def a():return r.ledger.actor(aid)[1]
  def snap():return r.ledger.world(),r.ledger.actors(),r.verify()['events']
  try:
   w=blank_world();person=adult(aid,'Person');o=adult(other,'Other');person['body'].update(rest=1.,nutrition=.99);o['body'].update(rest=1.,nutrition=.99)
   person['projects']=[{'id':'ordinary','object':'ordinary conversation','means':['SPEAK'],'status':'active'}];w['sites']['home'].update(stock=8,material_use_grants=[other]);o['projects']=[{'id':'make','object':'ordinary production','means':['MAKE_OBJECT'],'status':'active'}]
   r.ledger.initialize(w,[person,o]);ctl['phase']='first';self.assertEqual(r.step(other,requested_action='REST')['status'],'PERFORMED');ctl['phase']='second';self.assertEqual(r.step(other,requested_action='MAKE_OBJECT')['status'],'PERFORMED');old={f:deepcopy(a()['forms'][f]) for f in ctl['parents'] if f in a()['forms']};self.assertEqual(len(old),1 if mode=='one_parent' else 2)
   ctl['phase']='compare';before=snap()
   if mode=='forge':
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNQUALIFIED_RECRUITMENT_TERMS'):r.step(aid)
    self.assertEqual(snap(),before);return
   self.assertEqual(r.step(aid)['attempt'],'WAIT');formed=mode not in ('abstain','one_parent');self.assertEqual('child' in ctl,formed)
   for f,rec in old.items():self.assertEqual(a()['forms'][f],rec);self.assertTrue(lived_affect_standing(a(),rec))
   if formed:
    f=a()['forms'][ctl['child']];self.assertTrue(lived_affect_standing(a(),f));self.assertEqual(f['lived_affect']['depth'],2);self.assertEqual(f['enables'],[])
    if mode=='recursive':
     m,=[m for m in a()['memories'] if m.get('private_lived_affect_memory')];self.assertTrue(private_lived_affect_memory_witness(a(),m,f['id']));ctl['phase']='recursive';self.assertEqual(r.step(aid)['attempt'],'WAIT');g,=[g for g in a()['forms'].values() if g.get('lived_affect',{}).get('depth')==3];self.assertTrue(lived_affect_standing(a(),g))
    for gone in old:
     bad=deepcopy(a());bad['forms'].pop(gone);self.assertFalse(lived_affect_standing(bad,bad['forms'][f['id']]));self.assertTrue(lived_affect_standing(bad,bad['forms'][next(x for x in old if x!=gone)]))
    self.assertEqual(f['cues'],['performed_rest' if mode=='alternate' else 'performed_make_object'])
   ctl['phase']='idle';r.step(other,requested_action='WAIT');r.step(other,requested_action='WAIT');before=snap();r.close();r=ConstitutiveRuntime(str(db),semantic=service);self.assertEqual(snap(),before);self.assertEqual(r.step(other,requested_action='MAKE_OBJECT')['status'],'PERFORMED');ctl['phase']='later';out=r.step(aid);self.assertEqual(out['attempt'],'WAIT' if mode in ('withhold','recursive') else 'SPEAK');self.assertTrue(r.verify()['valid']);self.assertNotIn(sense,canonical(r.ledger.world()[1]));self.assertNotIn(sense,canonical(r.ledger.actor(other)[1]));print('PLURAL_AFFECT',mode,'formed',formed,'later',out['attempt'],flush=True)
  finally:r.close()
 def test_distinct_acquired_affects_remain_distinct(self):
  with tempfile.TemporaryDirectory() as d:
   for mode in ('withhold','approach','alternate','abstain','one_parent','recursive','forge'):
    with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)
