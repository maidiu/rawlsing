"""H129 native actual ordinary material sensory contrast, no imported M1 fixture.

A child's earlier orienting act cannot establish a later sensory effect.
An independently realized object mutation produces different current physical
opportunities, and the child can separately orient or fail to orient.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,Attempt,canonical
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.ambient_sensory import (SURFACE_ORIENTATION_POLICY,
    actor_ambient_access,qualify_orientation)
from um_sorok_organism.material_objects import (AUTHORED_SOUND_POLICY,ORDINARY_SOUND_POLICY,
    qualified_ordinary_sound,ordinary_sound_contract)
from um_sorok_organism.world import project_recursive_actor_sign
from tests.test_h124_contingent_actual_context import setup_world
from tests.test_h122_open_ordinary_life import model


def habitat(policy=ORDINARY_SOUND_POLICY):
    w=setup_world()
    w.pop('ordinary_occasion_charters');w.pop('public_notices')
    w['sites']['home']['ordinary_surface_orientation']=SURFACE_ORIENTATION_POLICY
    w['material_objects']['tile']['ordinary_sound']={'policy':policy,'source_ref':'physical-tile',
        'operations':{'TURN_OBJECT':{'quality':'a wooden rattle','threshold':.2,'lasting_ticks':1}}}
    if policy==AUTHORED_SOUND_POLICY:
        w['material_objects']['tile']['ordinary_sound']['participant_kinds']=['ACTOR','HUMAN']
    return w

def physical(w,a,key):
    return [q for q in actor_ambient_access(w,a,w['positions'][a['id']]) if key in q]

class NativeOrdinaryMaterialSense(unittest.TestCase):
    def test_independent_change_and_own_bodily_orientation(self):
        for policy in (ORDINARY_SOUND_POLICY,AUTHORED_SOUND_POLICY):
            with self.subTest(policy=policy),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    r.ledger.initialize(habitat(policy),[adult('a','A'),newborn('child','Nadia'),adult('b','B','workshop')])
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    self.assertEqual(child['body']['language'],0.)
                    red,=physical(w,child,'ordinary_surface_object_ref')
                    self.assertEqual(red['ordinary_surface_features'],{'hue':'red','contour':'round'})
                    self.assertNotIn('plain',canonical(red))
                    self.assertEqual(physical(w,child,'material_sound_cue_ref'),[])
                    self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=red['ambient_feature_ref'])['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    receipt=[q for q in w['cues'] if q.get('kind')=='performed_orient' and q.get('ordinary_surface_object_ref')=='tile'][-1]
                    self.assertIsNotNone(project_recursive_actor_sign(w,child,receipt,'home'))
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    blue,=physical(w,child,'ordinary_surface_object_ref');sound,=physical(w,child,'material_sound_cue_ref')
                    self.assertEqual(blue['ordinary_surface_features'],{'hue':'blue','contour':'round'})
                    self.assertNotIn('striped',canonical(blue))
                    self.assertNotEqual(red['ambient_feature_ref'],blue['ambient_feature_ref'])
                    self.assertIsNone(qualify_orientation(w,child,Attempt('child','ORIENT',object_ref=red['ambient_feature_ref']),'home'))
                    raw=next(q for q in w['cues'] if q['id']==sound['material_sound_cue_ref'])
                    self.assertEqual(sound['ambient_quality'],'a wooden rattle')
                    self.assertIsNone(sound['source_actor'])
                    self.assertNotIn('material_sound_object_ref',sound)
                    self.assertIsNone(project_recursive_actor_sign(w,child,raw,'home'))
                    self.assertIsNotNone(qualified_ordinary_sound(w,raw,'home',w['clock']))
                    bad=deepcopy(w);e=next(e for e in bad['public_history'] if e.get('material_sound_cue_ref')==raw['id']);e.pop('material_sound_cue_ref')
                    self.assertEqual(physical(bad,child,'material_sound_cue_ref'),[])
                    weak=deepcopy(child);weak['body']['sensor']=.01
                    self.assertEqual(physical(w,weak,'material_sound_cue_ref'),[])
                    self.assertEqual(physical(w,r.ledger.actor('b')[1],'material_sound_cue_ref'),[])
                    self.assertEqual(r.step('child',requested_action='ORIENT',object_ref=sound['ambient_feature_ref'])['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    q=next(c for c in reversed(w['cues']) if c.get('kind')=='performed_orient' and c.get('material_sound_cue_ref')==raw['id'])
                    self.assertIsNotNone(project_recursive_actor_sign(w,child,q,'home'))
                    self.assertIsNone(qualify_orientation(w,child,Attempt('child','ORIENT',object_ref=sound['ambient_feature_ref']),'home'))
                    self.assertFalse(child['forms']);self.assertFalse(child['possible_ends'])
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    w=r.ledger.world()[1];child=r.ledger.actor('child')[1]
                    self.assertEqual(physical(w,child,'ordinary_surface_object_ref')[0]['ambient_feature_ref'],red['ambient_feature_ref'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_actor_and_human_charter_disjoint_opt_in(self):
        obj=habitat(AUTHORED_SOUND_POLICY)['material_objects']['tile']
        for invalid in ([],['ACTOR','ACTOR'],['UNKNOWN'],['ACTOR',{}]):
            bad=deepcopy(obj);bad['ordinary_sound']['participant_kinds']=invalid
            with self.assertRaises(ValueError):ordinary_sound_contract(bad)
        legacy=habitat()['material_objects']['tile']
        self.assertNotIn('participant_kinds',ordinary_sound_contract(legacy))
