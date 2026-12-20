"""Durable, separately authored material signs in one continuing world."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from unittest.mock import patch
import test_h36_m2_ordinary_material_life as old
from neighbor_runtime import NeighborEncounter
import mii
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import canonical
from um_sorok_organism.material_objects import ordinary_object_state,ordinary_surface,ordinary_object_options


def habitat():
    w=BASE()
    for o in w['material_objects'].values():
        c=o['ordinary_handling'];c['marking']={'markers':['a','visitor','child'],'erasers':['a'],'forms':['circle','wave','dot'],'capacity':2,'budget':3}
    return w
BASE=old.habitat

class SharedMaterialCulture(unittest.TestCase):
    def test_independent_authorship_transport_hidden_face_and_reentry(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life'
            with patch.object(old,'habitat',habitat):r,n=old.build(db,prehistory_days=80)
            try:
                self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref='tile',destination='wave')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref='tile',target='circle')['status'],'PERFORMED')
                self.assertEqual(n.contribute('overflow','MARK_OBJECT',target_object_ref='tile',destination='dot')['status'],'BLOCKED')
                self.assertEqual(n.contribute('erase','ERASE_OBJECT_MARK',target_object_ref='tile')['status'],'BLOCKED')
                self.assertEqual(r.step('child',requested_action='INSPECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];c=[c for c in w['cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')=='child'][-1]
                self.assertEqual(c['material_surface_features']['mark_1'],'wave');self.assertEqual(c['material_surface_features']['mark_2'],'circle');self.assertEqual(c['private_to'],'child')
                self.assertNotIn('participant',c);self.assertNotIn('private_history',c)
                self.assertEqual(n.contribute('turn','TURN_OBJECT',target_object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(ordinary_surface(w,w['material_objects']['tile'],close=True)['marked'],'no')
                self.assertEqual(n.contribute('second-face','MARK_OBJECT',target_object_ref='tile',destination='dot')['status'],'PERFORMED')
                self.assertEqual(n.contribute('carry','CARRY_OBJECT',target_object_ref='tile',destination='workshop')['status'],'PERFORMED')
                n.contribute('leave','LEAVE');r.step('a',requested_action='MOVE',object_ref='workshop')
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ERASE_OBJECT_MARK',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(ordinary_surface(w,w['material_objects']['tile'],close=True)['mark_1'],'wave')
                self.assertNotIn('mark_2',ordinary_surface(w,w['material_objects']['tile'],close=True));self.assertEqual(w['material_objects']['tile']['ordinary_state']['mark_budget'],0)
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref='tile',target='dot')['status'],'BLOCKED')
                w=r.ledger.world()[1];h=deepcopy(w['material_objects']['tile']['ordinary_handling_history'])
                r.background(30,processes={});self.assertEqual(r.ledger.world()[1]['material_objects']['tile']['ordinary_handling_history'],h)
                r.close();r=ConstitutiveRuntime(str(db),semantic=old.service(old.neutral));n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.contribute('return','MOVE',destination='workshop');profile=n.new_private_profile()
                self.assertNotIn('mark_1',canonical(n.private_surface(profile)))
                n.contribute('look','LOOK',target_object_ref='tile');close=canonical(n.private_surface(profile,command='look',target='tile'))
                self.assertIn('wave',close);self.assertNotIn('circle',close);self.assertNotIn(old.SECRET,close)
                w=r.ledger.world()[1];o=w['material_objects']['tile'];self.assertEqual(ordinary_object_state(w,o)['marks'],[['wave'],['dot']]);self.assertEqual(len(h),7)
                self.assertEqual([x['participant_kind'] for x in h],['HUMAN','ACTOR','HUMAN','HUMAN','HUMAN','ACTOR','ACTOR'])
                for mode in ('missing','cache','permission'):
                    bad=deepcopy(w);o=bad['material_objects']['tile']
                    if mode=='missing':bad['neighbor_user_events']=[x for x in bad['neighbor_user_events'] if x.get('ordinary_object_act_ref')!=h[0]['id']]
                    if mode=='cache':o['ordinary_state']['marks'][0].append('circle')
                    if mode=='permission':o['ordinary_handling']['marking']['erasers']=[]
                    with self.assertRaises(ValueError):ordinary_object_state(bad,o)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_no_unqualified_creation_or_erasure(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(old,'habitat',habitat):r,n=old.build(Path(d)/'life',visible=False)
            try:
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref='tile',target='wave')['status'],'BLOCKED')
                with self.assertRaisesRegex(ValueError,'MOTOR_CAPABILITY'):r.step('child',requested_action='MARK_OBJECT',object_ref='tile',target='wave')
                self.assertEqual(n.contribute('unknown','MARK_OBJECT',target_object_ref='tile',destination='private-meaning')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects']['tile'])['marks'],[[],[]]);self.assertNotIn('ordinary_handling_history',w['material_objects']['tile'])
                self.assertEqual(r.step('b',requested_action='MARK_OBJECT',object_ref='other',target='wave')['status'],'BLOCKED')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
