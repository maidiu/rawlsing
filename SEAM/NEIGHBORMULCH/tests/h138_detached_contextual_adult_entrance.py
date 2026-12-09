"""H138 contextual adult-constructor join; apply h138_detached_originary_parent_context.patch."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h137_originary_world import setting,packet
from um_sorok_organism.originary_world import initialize_originary_antecedent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

class ContextualAdultEntrance(unittest.TestCase):
    def test_same_constructor_materially_differentiated_not_a_trait_transmission(self):
        seen={};fallback=HeuristicSemanticProvider()
        def cb(task,p):
            if task=='adult_constructor':
                context=p['originary_material_context'];a=p['actor_id'];seen[a]=context
                # Provisional semantic construction: an activity organization
                # suited to particular independently supplied material life.
                out=fallback.propose(task,p)
                out['projects']=[{'id':'ordinary-course-'+a,
                    'object':'Look after scarce food' if context['own_material_opening']['food']<3 else 'Explore surroundings',
                    'means':['EAT'] if context['own_material_opening']['food']<3 else ['INSPECT'],
                    'priority':.5,'status':'active'}]
                return out
            return fallback.propose(task,p)
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                s=setting();initialize_originary_antecedent(r,[(a,a.title(),packet(a)) for a in s['adult_locations']],s)
                self.assertEqual(set(seen),set(s['adult_locations']))
                for aid in seen:
                    self.assertEqual(r.ledger.actor(aid)[1]['historical_entrances']['originary_material_context_ref'],seen[aid]['id'])
                self.assertNotEqual(r.ledger.actor('mother')[1]['projects'],r.ledger.actor('father')[1]['projects'])
                self.assertNotIn('father',str(seen['mother']))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
