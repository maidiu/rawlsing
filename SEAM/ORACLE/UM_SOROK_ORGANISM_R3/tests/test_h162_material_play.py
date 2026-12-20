"""H162: an independently available play window and an actual material act
are settled in one existing world transition, not a symbolic attendance."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h157_material_cultural_availability import world
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import occasion_terms,drop_in_ref,history,personally_lived_drop_in_participation
from um_sorok_organism.material_objects import ordinary_object_state

def play_world():
    w=world()
    p=w['ordinary_occasion_charters']['evening']
    p.update(activity='TURN_OBJECT',activity_object_ref='tile',places=2,end=10,series_interval=8)
    w['material_objects']['tile']['ordinary_handling']['participants']=['a','b']
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    w['public_notices'][0]['public_text']='Two places for turning the shared tile.'
    return w

class MaterialPlay(unittest.TestCase):
    def test_two_distinct_material_turns_and_no_invented_attendance(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(play_world(),[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4);ref=drop_in_ref('evening',4)
                self.assertEqual(r.step('c',requested_action='TURN_OBJECT',object_ref=ref)['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertNotIn(ref,history(w)[4])
                self.assertEqual(ordinary_object_state(w,w['material_objects']['tile'])['face'],0)
                for aid,face in (('a',1),('b',0)):
                    self.assertEqual(r.step(aid,requested_action='TURN_OBJECT',object_ref=ref)['status'],'PERFORMED')
                    w=r.ledger.world()[1];row=history(w)[4][ref][aid]
                    self.assertEqual(ordinary_object_state(w,w['material_objects']['tile'])['face'],face)
                    actual=w['public_history'][-1]
                    self.assertEqual(actual['object_ref'],'tile')
                    self.assertEqual(actual['ordinary_occasion_request_ref'],ref)
                    self.assertEqual(actual['ordinary_object_act_ref'],row['ordinary_object_act_ref'])
                    self.assertEqual(actual['ordinary_occasion_ref'],row['id'])
                    self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor(aid)[1],'evening')),1)
                self.assertEqual(r.step('a',requested_action='TURN_OBJECT',object_ref=ref)['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(set(history(w)[4][ref]),{'a','b'})
                self.assertEqual(len(w['material_objects']['tile']['ordinary_handling_history']),2)
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'),[])
                for field in ('ordinary_object_act_ref','ordinary_occasion_request_ref'):
                    bad=deepcopy(w)
                    next(q for q in bad['public_history'] if q.get('ordinary_occasion_ref'))[field]='forged'
                    with self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
