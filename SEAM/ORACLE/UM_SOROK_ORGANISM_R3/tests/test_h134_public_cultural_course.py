"""H134: actual own public inspection and received attendance jointly ground a later option."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,preproject_occasion_alternatives

class PublicCulturalCourse(unittest.TestCase):
    def test_own_prior_knowledge_and_personal_history_distinguished(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                r.ledger.initialize(repeated(),[adult(a,a.upper()) for a in ('a','b','c')])
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                r.background(2)
                w=r.ledger.world()[1]
                def options(a,world):
                    return [q for q in preproject_occasion_alternatives(world,a,actor_access(a,world),'SING')
                        if q['world_request']['material_object_ref'].startswith('ordinary-drop-in:')]
                a,b,c=(r.ledger.actor(x)[1] for x in ('a','b','c'))
                self.assertEqual(len(options(a,w)),1)
                self.assertEqual(options(a,w)[0]['prior_own_lived_occasion_refs'],[])
                self.assertEqual(options(c,w),[])
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                r.background(2);r.background(4)
                w=r.ledger.world()[1]
                a,b,c=(r.ledger.actor(x)[1] for x in ('a','b','c'))
                rows=options(a,w)
                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0]['world_request']['material_object_ref'],drop_in_ref('evening',11))
                self.assertEqual(len(rows[0]['prior_own_lived_occasion_refs']),1)
                self.assertEqual(options(b,w)[0]['prior_own_lived_occasion_refs'],[])
                self.assertEqual(options(c,w),[])
                self.assertNotIn('participants',rows[0])
                fake=deepcopy(a);fake['evidence_paths']=[]
                self.assertEqual(options(fake,w),[])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
