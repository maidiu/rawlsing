"""H189: material alteration changes the actual quality of the same bodily act.

Independent actor settlement, historical physical emission, receipt and
silence remain distinct. No expected discrimination or acquired motive.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h129_native_ordinary_material_sense import habitat,physical,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import (STATE_DEPENDENT_SOUND_POLICY,
    ordinary_sound_contract,ordinary_sound_for_act,qualified_ordinary_sound)
from um_sorok_organism.ordinary_life import read_actor_lived_course

def state_sound(silent=False):
    w=habitat()
    w['material_objects']['tile']['ordinary_sound']={'policy':STATE_DEPENDENT_SOUND_POLICY,
        'source_ref':'fictional-two-sided-rattle','participant_kinds':['ACTOR','HUMAN'],
        'operations':{'TURN_OBJECT':{'by_resulting_face':{
            '0':None if silent else {'quality':'soft tapping','threshold':.2,'lasting_ticks':1},
            '1':{'quality':'wooden rattle','threshold':.2,'lasting_ticks':1}}}}}
    return w

class StateDependentMaterialSound(unittest.TestCase):
    def test_same_action_changed_quality_and_actual_local_reception(self):
        for silent in (False,True):
            with self.subTest(silent=silent),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    r.ledger.initialize(state_sound(silent),[adult('a','A'),newborn('child','Nadia'),adult('b','B','workshop')])
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    one,=physical(w,child,'material_sound_cue_ref')
                    self.assertEqual(one['ambient_quality'],'wooden rattle')
                    raw=next(c for c in w['cues'] if c['id']==one['material_sound_cue_ref'])
                    first=raw['material_sound_act_ref']
                    self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=one['ambient_feature_ref'])['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1];obj=w['material_objects']['tile']
                    self.assertEqual(obj['ordinary_state']['face'],0)
                    self.assertEqual(ordinary_sound_for_act(w,obj,first)['quality'],'wooden rattle')
                    self.assertIsNone(qualified_ordinary_sound(w,raw,'home',w['clock']))
                    two=physical(w,child,'material_sound_cue_ref')
                    if silent:self.assertEqual(two,[])
                    else:
                        self.assertEqual(len(two),1)
                        self.assertEqual(two[0]['ambient_quality'],'soft tapping')
                        self.assertIsNone(two[0]['source_actor'])
                        self.assertNotEqual(two[0]['ambient_feature_ref'],one['ambient_feature_ref'])
                        self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=two[0]['ambient_feature_ref'])['status'],'PERFORMED')
                    now=r.ledger.world()[1]['clock']
                    own=read_actor_lived_course(r.ledger,'child',0,now)
                    qualities=[s['received_acoustic_quality']['quality_as_received'] for q in own['timeline']
                        for s in q.get('received_sign_sources',[]) if 'received_acoustic_quality' in s]
                    self.assertEqual(qualities,['wooden rattle'] if silent else ['wooden rattle','soft tapping'])
                    other=read_actor_lived_course(r.ledger,'b',0,now)
                    self.assertFalse(any('received_acoustic_quality' in s for q in other['timeline'] for s in q.get('received_sign_sources',[])))
                    self.assertFalse(r.ledger.actor('child')[1]['forms'])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_invalid_variant_domain_refused(self):
        obj=state_sound()['material_objects']['tile']
        for mode in ('missing','extra','all_silent','bool_threshold'):
            q=deepcopy(obj);rows=q['ordinary_sound']['operations']['TURN_OBJECT']['by_resulting_face']
            if mode=='missing':del rows['0']
            elif mode=='extra':rows['2']=deepcopy(rows['0'])
            elif mode=='all_silent':rows.update({'0':None,'1':None})
            else:rows['0']['threshold']=True
            with self.subTest(mode=mode),self.assertRaises(ValueError):ordinary_sound_contract(q)
