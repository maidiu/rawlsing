"""H176: exact actor feasibility is not publication or a reserved place."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h157_material_cultural_availability import world,model
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.ordinary_occasions import drop_in_ref,history

class ActualActorOpening(unittest.TestCase):
    def test_actual_gate_roster_body_and_capacity_not_knowledge(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                w=world();r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4)
                w=r.ledger.world()[1];a=r.ledger.actors()
                q={'kind':'ACTOR_FEASIBLE_DROP_IN','actor_ref':'a','program_ref':'evening','activity':'SING'}
                def verdict(w,a,q):return qualify_contingent_world_notice(w,a,proposal(w,'home',[q]))
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                self.assertEqual(verdict(w,a,q)['status'],good)
                before=deepcopy((w,a));basis=verdict(w,a,q)['qualified_context_analyst_only'][0]['basis']
                self.assertEqual(basis['remaining_places'],1)
                self.assertTrue(basis['not_allocated_place_or_personal_knowledge_or_willingness'])
                self.assertEqual((w,a),before)
                for mode in ('body','location','gate'):
                    x,y=deepcopy((w,a))
                    if mode=='body':y['a']['body']['motor']=0.
                    elif mode=='location':x['positions']['a']='workshop';y['a']['location']='workshop'
                    else:x['institutional_access_rules']=[{'id':'no-song','source_ref':'rule',
                        'location':'home','operation':'SING','effective_from':0,'all_of':[{'kind':'CURRENT_SITE','equals':'workshop'}]}]
                    self.assertEqual(verdict(x,y,q)['status'],bad)
                snap=r.ledger.actors();prior=history(w)[4]
                self.assertEqual(r.offer_contingent_world_notice(proposal(w,'home',[q]))['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                w=r.ledger.world()[1];self.assertEqual(r.ledger.actors(),snap)
                self.assertEqual(history(w)[4],prior)
                self.assertNotIn('structural_gate_readset',w['cues'][-1])
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actors()
                self.assertEqual(verdict(w,a,{**q,'actor_ref':'b'})['status'],bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
