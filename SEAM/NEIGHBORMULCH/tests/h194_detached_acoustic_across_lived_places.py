"""Actual diverse places support optional bounded acoustic formation, not universal recognition."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h129_native_ordinary_material_sense import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose

def place_habitat():
    w=habitat()
    w['sites']['home'].pop('ordinary_environment',None)
    w['sites']['hall']['access']='public'
    for loc,who in [('workshop','b'),('hall','c')]:
        w['sites'][loc]['ordinary_surfaces']=['table']
        o=deepcopy(w['material_objects']['tile']);ref='tile-'+loc
        o.update(id=ref,location=loc,owner=who)
        q=o['ordinary_handling']
        q.update(source_ref=ref+'-physical',initial={'location':loc,'surface':'table','face':0},
                 participants=[who],destinations=[loc])
        o['ordinary_sound']['source_ref']=ref+'-sound'
        w['material_objects'][ref]=o
    return w

class AcrossLivedPlaces(unittest.TestCase):
    def test_actual_selected_receptions_and_only_supported_scope(self):
        with TemporaryDirectory() as d:
            stage={'train':True};seen=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='actor_attempt':
                    options=[q for q in p['practical_options']
                             if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('modality')=='auditory']
                    active=[q for q in p['situated']['currents'] if q.get('kind')=='DISCRIMINATION']
                    if p['actor']['id']=='learner' and options and (stage['train'] or active):
                        return {'task':task,'practical_option_id':options[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if task=='development':
                    rows=[q for q in p.get('historically_possible_sound_discriminations',[]) if 'received_locations' in q]
                    if p['actor']['id']=='learner' and rows and stage['train']:
                        b=rows[0];seen.append(deepcopy(b))
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','material_sound_basis':b,
                            'form':{'kind':'DISCRIMINATION','object':'acoustic quality across familiar places',
                                    'cues':[b['quality_ref']],'enables':['ORIENT'],
                                    'scope':{'locations':b['received_locations']},'strength':.7}}]}
                    return {'task':task,'candidates':[]}
                raise AssertionError(task)
            svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life'
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(place_habitat(),[adult('a','A'),adult('b','B','workshop'),
                    adult('c','C','hall'),adult('learner','Learner')])
                for _ in range(2):
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    self.assertEqual(r.step('learner')['attempt'],'ORIENT')
                self.assertFalse(seen);self.assertFalse(r.ledger.actor('learner')[1]['forms'])
                self.assertEqual(r.step('learner',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                for _ in range(2):
                    self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref='tile-workshop')['status'],'PERFORMED')
                    self.assertEqual(r.step('learner')['attempt'],'ORIENT')
                self.assertEqual(len(seen),1);b=seen[0]
                self.assertEqual(b['received_locations'],['home','workshop'])
                self.assertEqual(len(b['own_reception_refs']),4)
                form,=r.ledger.actor('learner')[1]['forms']
                stage['train']=False
                self.assertEqual(r.step('learner',requested_action='MOVE',object_ref='hall')['status'],'PERFORMED')
                self.assertEqual(r.step('c',requested_action='TURN_OBJECT',object_ref='tile-hall')['status'],'PERFORMED')
                self.assertFalse(any(q.get('ref')==form for q in r.situated('learner')['currents']))
                self.assertEqual(r.step('learner')['attempt'],'WAIT')
                self.assertEqual(r.step('learner',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                self.assertTrue(any(q.get('ref')==form for q in r.situated('learner')['currents']))
                w=r.ledger.world()[1];learner=r.ledger.actor('learner')[1]
                bad=deepcopy(w);historical=next(q['own_selected_sound_reception'] for q in learner['evidence_paths']
                    if q.get('own_selected_sound_reception',{}).get('location')=='workshop')
                bad['cues']=[q for q in bad['cues'] if q['id']!=historical['sound_occurrence_ref']]
                self.assertIn(form,compose(materialize(learner,bad),actor_access(learner,bad)).dormant)
                self.assertEqual(r.step('learner')['attempt'],'ORIENT')
                self.assertFalse(r.ledger.actor('a')[1]['forms'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
