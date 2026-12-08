"""H112: independent object change is a new actual preverbal opportunity."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from um_sorok_organism.ambient_sensory import (
    SURFACE_ORIENTATION_POLICY,actor_ambient_access,ambient_rows,qualify_orientation)
from um_sorok_organism.types import Attempt,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
import test_h36_m2_ordinary_material_life as owner

BASE=owner.habitat
def habitat():
    w=BASE()
    w['sites']['home']['ordinary_surface_orientation']=SURFACE_ORIENTATION_POLICY
    return w

def surfaces(w,a):
    return [q for q in actor_ambient_access(w,a,w['positions'][a['id']])
            if 'ordinary_surface_object_ref' in q]

class SurfaceOrientation(unittest.TestCase):
    def test_actual_turn_and_distinct_own_orientation(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life'
            with patch.object(owner,'habitat',habitat):r,n=owner.build(db)
            try:
                w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                self.assertEqual(a['body']['language'],0)
                red,=surfaces(w,a)
                self.assertEqual(red['ordinary_surface_features'],{'hue':'red','contour':'round'})
                self.assertNotIn('plain',canonical(red))
                self.assertNotIn(owner.SECRET,canonical(red))
                self.assertNotIn('owner',red)
                ref=red['ambient_feature_ref']
                attempt=Attempt('child','ORIENT',object_ref=ref)
                self.assertIsNotNone(qualify_orientation(w,a,attempt,'home'))
                self.assertIsNone(qualify_orientation(w,a,Attempt('child','ORIENT',object_ref='ambient_feature_forged'),'home'))
                before=deepcopy(w['material_objects'])
                self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['material_objects'],before)
                sign=[c for c in w['cues'] if c.get('kind')=='performed_orient' and c.get('ambient_feature_ref')==ref][-1]
                self.assertEqual(sign['private_to'],'child')
                self.assertEqual(sign['ordinary_surface_object_ref'],'tile')
                self.assertEqual(sign['ordinary_surface_features'],red['ordinary_surface_features'])
                from um_sorok_organism.world import project_recursive_actor_sign
                a=r.ledger.actor('child')[1]
                self.assertIsNotNone(project_recursive_actor_sign(w,a,sign,'home'))
                for mode in ('event','face','foreign','ref'):
                    bad=deepcopy(w);forged=deepcopy(sign)
                    if mode=='event':bad['public_history']=[e for e in bad['public_history'] if e.get('primary_occurrence_cue_ref')!=sign['id']]
                    if mode=='face':forged['ordinary_surface_features']['hue']='blue'
                    if mode=='foreign':forged['private_to']='a'
                    if mode=='ref':forged['id']='forged'
                    self.assertIsNone(project_recursive_actor_sign(bad,a,forged,'home'),mode)
                self.assertFalse(any('ordinary_surface_object_ref' in q for q in ambient_rows(w,'home',w['clock']-1)))
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                blue,=surfaces(w,a)
                self.assertEqual(blue['ordinary_surface_features'],{'hue':'blue','contour':'round'})
                self.assertNotEqual(ref,blue['ambient_feature_ref'])
                self.assertIsNone(qualify_orientation(w,a,attempt,'home'))
                self.assertNotIn('striped',canonical(blue))
                r.close();r=ConstitutiveRuntime(str(db),semantic=owner.service(owner.neutral))
                w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                self.assertEqual(surfaces(w,a)[0]['ambient_feature_ref'],blue['ambient_feature_ref'])
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                self.assertEqual(surfaces(w,a)[0]['ambient_feature_ref'],ref)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_local_access_and_no_legacy_expansion(self):
        with TemporaryDirectory() as d:
            with patch.object(owner,'habitat',habitat):r,n=owner.build(Path(d)/'life')
            try:
                w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                ref=surfaces(w,a)[0]['ambient_feature_ref']
                for mode in ('low_sensor','blocked_path','absent','hidden','opt_out'):
                    bad=deepcopy(w);person=deepcopy(a)
                    if mode=='low_sensor':person['body']['sensor']=.01
                    if mode=='blocked_path':bad['neighbor_sensory_source']['actor_conditions']['child']['visual']=False
                    if mode=='absent':bad['positions']['child']='workshop'
                    if mode=='hidden':bad['material_objects']['tile']['visible']=False
                    if mode=='opt_out':del bad['sites']['home']['ordinary_surface_orientation']
                    self.assertEqual(surfaces(bad,person),[],mode)
                    self.assertIsNone(qualify_orientation(bad,person,Attempt('child','ORIENT',object_ref=ref),bad['positions']['child']))
                bad=deepcopy(w);bad['sites']['home']['ordinary_surface_orientation']='invented'
                with self.assertRaisesRegex(ValueError,'INVALID_SURFACE_ORIENTATION_POLICY'):ambient_rows(bad,'home')
                # Current lit view does not license a performed visual receipt
                # across the existing world's independently dark next beat.
                bad=deepcopy(w);t=w['clock']
                bad['sites']['home']['ordinary_environment']={'source_ref':'lamp','origin_clock':t,
                    'phases':[{'ticks':1,'light':'lit','sound_path':'audible'},
                              {'ticks':3,'light':'dark','sound_path':'audible'}]}
                self.assertEqual(surfaces(bad,a)[0]['ambient_feature_ref'],ref)
                self.assertIsNone(qualify_orientation(bad,a,Attempt('child','ORIENT',object_ref=ref),'home'))
            finally:r.close()
