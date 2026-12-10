"""An actually authored human object act is an independent acoustic cause."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.material_objects import AUTHORED_SOUND_POLICY,ORDINARY_SOUND_POLICY,qualified_ordinary_sound
from um_sorok_organism.world import project_recursive_actor_sign
import test_h36_m2_ordinary_material_life as owner

BASE=owner.habitat
def habitat():
    w=BASE()
    w['material_objects']['tile']['ordinary_sound']={
        'policy':AUTHORED_SOUND_POLICY,'source_ref':'physical-toy','participant_kinds':['ACTOR','HUMAN'],
        'operations':{'TURN_OBJECT':{'quality':'a wooden rattle','threshold':.2,'lasting_ticks':1}}}
    return w

def sounds(w,a):
    return [q for q in actor_ambient_access(w,a,w['positions'][a['id']]) if q.get('material_sound_cue_ref')]

class AuthoredMaterialSound(unittest.TestCase):
    def test_actual_human_emission_and_actor_local_uptake(self):
        with TemporaryDirectory() as d:
            with patch.object(owner,'habitat',habitat):r,n=owner.build(Path(d)/'life')
            try:
                before=deepcopy(r.ledger.actors())
                result=n.contribute('turn','TURN_OBJECT',target_object_ref='tile')
                self.assertEqual(result['status'],'PERFORMED')
                self.assertEqual(r.ledger.actors(),before)
                w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                e=w['neighbor_user_events'][-1]
                raw=next(c for c in w['cues'] if c['id']==e['material_sound_cue_ref'])
                self.assertEqual(raw['material_sound_human_event_ref'],e['event_ref'])
                self.assertEqual(raw['material_sound_act_ref'],e['ordinary_object_act_ref'])
                self.assertIsNone(project_recursive_actor_sign(w,child,raw,'home'))
                cue,=sounds(w,child)
                self.assertIsNone(cue['source_actor'])
                self.assertNotIn('material_sound_human_event_ref',cue)
                self.assertNotIn('material_sound_object_ref',cue)
                snap=deepcopy(w)
                self.assertEqual(n.contribute('turn','TURN_OBJECT',target_object_ref='tile')['receipt'],result['receipt'])
                self.assertEqual(r.ledger.world()[1],snap)
                self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=cue['ambient_feature_ref'])['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(len([c for c in w['cues'] if c.get('kind')=='ordinary_material_sound']),1)
                self.assertFalse(r.ledger.actor('child')[1]['forms'])
                bad=deepcopy(w);bad['neighbor_user_events'][-1].pop('material_sound_cue_ref')
                self.assertIsNone(qualified_ordinary_sound(bad,raw,'home',w['clock']))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_actor_only_legacy_does_not_extend_to_human(self):
        def old():
            w=habitat();q=w['material_objects']['tile']['ordinary_sound']
            q['policy']=ORDINARY_SOUND_POLICY;q.pop('participant_kinds');return w
        with TemporaryDirectory() as d:
            with patch.object(owner,'habitat',old):r,n=owner.build(Path(d)/'life')
            try:
                self.assertEqual(n.contribute('turn','TURN_OBJECT',target_object_ref='tile')['status'],'PERFORMED')
                self.assertNotIn('material_sound_cue_ref',r.ledger.world()[1]['neighbor_user_events'][-1])
            finally:r.close()
