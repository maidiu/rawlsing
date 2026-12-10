"""H195: every particular material requisite must be present; independent movement changes opportunity."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from tests.test_h124_contingent_actual_context import setup_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (occasion_terms,drop_in_ref,history,
    drop_in_material_context,personally_lived_drop_in_participation)
from um_sorok_organism.material_objects import ordinary_object_state

from tests.test_h157_material_cultural_availability import world as single_world
from um_sorok_organism.types import stable_id

def world():
    w=single_world()
    instrument=deepcopy(w['material_objects']['tile'])
    instrument['id']='instrument'
    instrument['ordinary_handling']['source_ref']='other-implement'
    instrument['ordinary_handling']['participants']=['c']
    w['material_objects']['instrument']=instrument
    p=w['ordinary_occasion_charters']['evening']
    p['required_material_contexts']=[p.pop('required_material_context'),
        {'kind':'MATERIAL_OBJECT_CONDITION','object_ref':'instrument','minimum_condition':.2}]
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    return w

class ConjunctiveCulturalAvailability(unittest.TestCase):
    def test_independent_second_implement_changes_actual_attendance(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(world(),[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4)
                first=drop_in_ref('evening',4);second=drop_in_ref('evening',11)
                x=r.step('a',requested_action='SING',object_ref=first)
                self.assertEqual(x['status'],'PERFORMED')
                w=r.ledger.world()[1]
                row=deepcopy(history(w)[4][first]['a'])
                self.assertEqual(row['material_context_receipt']['opening_clock'],4)
                self.assertTrue(row['material_context_receipt']['not_actual_use_or_personal_perception'])
                self.assertEqual([q['object_ref'] for q in row['material_context_receipt']['object_contexts']],['tile','instrument'])
                self.assertEqual(r.step('c',requested_action='CARRY_OBJECT',target='workshop',object_ref='instrument')['status'],'PERFORMED')
                r.background(1);r.background(4)
                w=r.ledger.world()[1];self.assertEqual(w['clock'],11)
                self.assertEqual(ordinary_object_state(w,w['material_objects']['instrument'])['location'],'workshop')
                self.assertIsNone(drop_in_material_context(w,w['ordinary_occasion_charters']['evening']))
                self.assertEqual(ordinary_object_state(w,w['material_objects']['tile'])['location'],'home')
                self.assertEqual(history(w)[4][first]['a'],row)
                denied=r.step('b',requested_action='SING',object_ref=second)
                self.assertEqual(denied['status'],'BLOCKED')
                w=r.ledger.world()[1]
                self.assertNotIn(second,history(w)[4])
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('b')[1],'evening'),[])
                self.assertEqual(r.step('c',requested_action='CARRY_OBJECT',target='home',object_ref='instrument')['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                acts=history(w)[4]
                self.assertEqual(acts[first]['a'],row)
                self.assertEqual(acts[second]['b']['material_context_receipt']['opening_clock'],13)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('a')[1],'evening')),1)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('b')[1],'evening')),1)
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'),[])
                for mode in ('erase','alter','publication'):
                    bad=deepcopy(w)
                    if mode=='erase':bad['ordinary_occasion_history'][0].pop('material_context_receipt')
                    elif mode=='alter':bad['ordinary_occasion_history'][0]['material_context_receipt']['object_contexts'][1]['opening_condition']=.1
                    else:bad['public_notices'][0]['ordinary_occasion_terms'].pop('required_material_contexts')
                    with self.subTest(mode=mode),self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
