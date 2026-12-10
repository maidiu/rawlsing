"""A recurring public program is not a biography; join only personally received performances."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,personally_lived_drop_in_participation

class LivedCulturalSeries(unittest.TestCase):
    def test_world_occurrence_not_identical_to_own_lived_history(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                r.ledger.initialize(repeated(),[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                r.background(2)
                r.background(4)
                self.assertEqual(r.step('b',requested_action='SING',object_ref=drop_in_ref('evening',11))['status'],'PERFORMED')
                r.background(2)
                r.background(4)
                r.background(3)
                w=r.ledger.world()[1];actors=r.ledger.actors()
                basis=personally_lived_drop_in_participation(w,actors['a'],'evening')
                self.assertEqual([q['clock'] for q in basis],[5])
                self.assertEqual([q['clock'] for q in personally_lived_drop_in_participation(w,actors['b'],'evening')],[12])
                self.assertEqual(personally_lived_drop_in_participation(w,actors['c'],'evening'),[])
                self.assertNotIn('participants',basis[0])
                self.assertNotIn('missed_windows',basis[0])
                for key in ('evidence_paths','participation_history','lived_genesis_episodes'):
                    bad=deepcopy(actors['a']);bad[key]=[]
                    self.assertEqual(personally_lived_drop_in_participation(w,bad,'evening'),[])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
