"""H190: same object/same operation with independently altered acoustic quality.

The matched controlled policies select a later act differently only when the
optional qualified discrimination is recruited. No empirical transfer law.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h189_state_dependent_material_sound import state_sound
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_sound_genesis import world_qualified_sound_formation_candidates
from um_sorok_organism.constitution import materialize,actor_access,compose

class ActualAcousticReconstitution(unittest.TestCase):
    def test_optional_actual_formation_and_changed_later_activity(self):
        for accept in (True,False):
            with self.subTest(accept=accept),TemporaryDirectory() as d:
                stage={'training':True};candidates=[];queries=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'
                              and q.get('modality')=='auditory']
                        active=[q for q in p['situated']['currents'] if q.get('kind')=='DISCRIMINATION']
                        if p['actor']['id']=='child':queries.append((deepcopy(rows),deepcopy(active)))
                        if rows and p['actor']['id']=='child' and (stage['training'] or active):
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        rows=p.get('historically_possible_sound_discriminations',[])
                        if p['actor']['id']=='child' and rows:
                            candidates.extend(deepcopy(rows))
                            if accept and stage['training']:
                                b=rows[0]
                                return {'task':task,'candidates':[{'kind':'ADD_FORM','material_sound_basis':b,
                                    'form':{'kind':'DISCRIMINATION','object':'recurring acoustic quality',
                                        'cues':[b['quality_ref']],'enables':['ORIENT'],
                                        'scope':{'locations':[b['location']]},'strength':.7}}]}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life'
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    r.ledger.initialize(state_sound(),[adult('a','A'),newborn('child','Nadia')])
                    for i in range(3):
                        self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                        self.assertEqual(r.step('child')['attempt'],'ORIENT')
                    self.assertEqual(len(candidates),1)
                    self.assertEqual(candidates[0]['quality'],'wooden rattle')
                    child=r.ledger.actor('child')[1];self.assertEqual(bool(child['forms']),accept)
                    self.assertFalse(child['projects'])
                    stage['training']=False
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    # Same operation and object; independently changed material quality.
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    self.assertEqual(r.step('child')['attempt'],'WAIT')
                    self.assertEqual(queries[-1][0][0]['ambient_quality'],'soft tapping')
                    self.assertFalse(queries[-1][1])
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    if accept:
                        fid,=child['forms'];w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                        self.assertTrue(any(q.get('ref')==fid for q in r.situated('child')['currents']))
                        missing=deepcopy(w);old=candidates[0]['own_reception_refs'][0]
                        first=next(q['own_selected_sound_reception'] for q in a['evidence_paths']
                            if q.get('own_selected_sound_reception',{}).get('id')==old)
                        missing['cues']=[q for q in missing['cues'] if q['id']!=first['sound_occurrence_ref']]
                        self.assertIn(fid,compose(materialize(a,missing),actor_access(a,missing)).dormant)
                    self.assertEqual(r.step('child')['attempt'],'ORIENT' if accept else 'WAIT')
                    self.assertEqual(queries[-1][0][0]['ambient_quality'],'wooden rattle')
                    self.assertEqual(bool(queries[-1][1]),accept)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
