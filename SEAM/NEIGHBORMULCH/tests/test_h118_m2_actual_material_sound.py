"""H118: actual independently moved material object emits a particular sound."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from um_sorok_organism.ambient_sensory import actor_ambient_access,qualify_orientation
from um_sorok_organism.material_objects import ORDINARY_SOUND_POLICY
from um_sorok_organism.types import Attempt
from um_sorok_organism.world import project_recursive_actor_sign
import test_h36_m2_ordinary_material_life as owner

BASE=owner.habitat
def habitat():
    w=BASE()
    w['material_objects']['tile']['ordinary_sound']={'policy':ORDINARY_SOUND_POLICY,'source_ref':'physical-toy',
        'operations':{'TURN_OBJECT':{'quality':'a little wooden rattle','threshold':.2,'lasting_ticks':1}}}
    return w

def sounds(w,a):
    return [q for q in actor_ambient_access(w,a,w['positions'][a['id']]) if q.get('material_sound_cue_ref')]

class ActualMaterialSound(unittest.TestCase):
    def test_actual_independent_object_change_and_child_orientation(self):
        with TemporaryDirectory() as d:
            with patch.object(owner,'habitat',habitat):r,n=owner.build(Path(d)/'life')
            try:
                w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                self.assertEqual(sounds(w,child),[])
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                cue,=sounds(w,child)
                self.assertEqual(cue['ambient_quality'],'a little wooden rattle')
                self.assertIsNone(cue['source_actor'])
                self.assertNotIn('material_sound_object_ref',cue)
                ref=cue['ambient_feature_ref'];source=cue['material_sound_cue_ref']
                self.assertIsNotNone(qualify_orientation(w,child,Attempt('child','ORIENT',object_ref=ref),'home'))
                for mode in ('wrong_quality','missing_event','blocked_sound','low_sensor'):
                    bad=deepcopy(w);actor=deepcopy(child)
                    if mode=='wrong_quality':bad['material_objects']['tile']['ordinary_sound']['operations']['TURN_OBJECT']['quality']='forged'
                    if mode=='missing_event':
                        # The actual mutation stays intact; only the sound link is cut.
                        for e in bad['public_history']:
                            if e.get('material_sound_cue_ref')==source:e.pop('material_sound_cue_ref')
                    if mode=='blocked_sound':bad['neighbor_sensory_source']['actor_conditions']['child']['hearing']=False
                    if mode=='low_sensor':actor['body']['sensor']=.01
                    self.assertEqual(sounds(bad,actor),[],mode)
                self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                receipt=[q for q in w['cues'] if q.get('kind')=='performed_orient' and q.get('material_sound_cue_ref')==source][-1]
                self.assertEqual(receipt['private_to'],'child')
                self.assertIsNotNone(project_recursive_actor_sign(w,child,receipt,'home'))
                forged=deepcopy(receipt);forged['ambient_quality']='made-up'
                self.assertIsNone(project_recursive_actor_sign(w,child,forged,'home'))
                self.assertIsNone(qualify_orientation(w,child,Attempt('child','ORIENT',object_ref=ref),'home'))
                self.assertFalse(child['forms'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
