"""A preexisting ordinary object is open to actual, bodily qualified later use."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_h137_originary_world import setting
from tests.test_h122_open_ordinary_life import model
from um_sorok_organism.originary_world import prepare_originary_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.material_objects import (OPEN_EXPLORATION_POLICY,ordinary_object_state,ordinary_object_options)
from um_sorok_organism.organism import eligible
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class OpenMaterialExploration(unittest.TestCase):
    def test_not_prenamed_not_prequalified_bodily_change_enables_use(self):
        s=setting();h=s['ordinary_objects']['tile']['ordinary_handling']
        h.update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
        initial=prepare_originary_world('w1',s,list(s['adult_locations']))
        self.assertNotIn('nadia',str(initial['material_objects']))
        # Native physical-owner fixture, not an originary admission: H147
        # separately proves actual birth through the existing source seal.
        w=blank_world();w['sites']['garden']=deepcopy(initial['sites']['garden'])
        w['material_objects']=deepcopy(initial['material_objects'])
        people=[adult(a,a.title(),s['adult_locations'][a]) for a in s['adult_locations']]
        people.append(newborn('nadia','Nadia','garden'))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                # The native owner validates actual initialized positions. The
                # H147 combined witness additionally exercises later birth.
                r.ledger.initialize(w,people)
                a=r.ledger.actor('nadia')[1]
                self.assertFalse(eligible(a['body'],'TURN_OBJECT')[0])
                before=r.ledger.world()[1]
                self.assertEqual(ordinary_object_options(before,before['material_objects']['tile'],'invented','garden'),[])
                for _ in range(4):
                    self.assertEqual(r.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertTrue(eligible(r.ledger.actor('nadia')[1]['body'],'TURN_OBJECT')[0])
                self.assertEqual(r.step('nadia',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(ordinary_object_state(w,obj)['face'],1)
                self.assertEqual(obj['ordinary_handling_history'][0]['participant'],'nadia')
                self.assertFalse(obj['ordinary_handling']['participants'])
                self.assertEqual(obj['owner'],'community')
                bad=deepcopy(w);bad['material_objects']['tile']['ordinary_handling']['participants']=['nadia']
                with self.assertRaises(ValueError):ordinary_object_state(bad,bad['material_objects']['tile'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
