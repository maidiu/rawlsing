"""H200–H202: an independent Other changes the actual trace of one's activity.

Exact origin, personally received independent change and subsequent objective
opportunity are different conditions. No imposed affect, end or common psyche.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h169_material_mark_course import mark_world
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,history,
    personally_lived_drop_in_participation,read_personally_received_cultural_contacts)
from um_sorok_organism.material_objects import ordinary_erased_mark_origin,ordinary_object_state
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class IndependentTraceHistory(unittest.TestCase):
    def test_identical_marks_have_distinct_origins_and_later_worldly_consequence(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=mark_world()
                w['material_objects']['tile']['ordinary_handling']['marking']['budget']=2
                r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                r.background(4);window=drop_in_ref('evening',4);erase=drop_in_ref('erase')
                for aid in ('a','b'):
                    self.assertEqual(r.step(aid,requested_action='MARK_OBJECT',object_ref=window)['status'],'PERFORMED')
                w=r.ledger.world()[1];acts=history(w)[4][window]
                first,second=[acts[aid]['ordinary_object_act_ref'] for aid in ('a','b')]
                self.assertNotEqual(first,second)
                self.assertEqual(ordinary_object_state(w,w['material_objects']['tile'])['marks'][0],['circle','circle'])
                self.assertIsNone(ordinary_erased_mark_origin(w,'tile',first))
                # Erasing B's equal-shaped mark must not become erasing A's.
                self.assertEqual(r.step('b',requested_action='ERASE_OBJECT_MARK',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile'];self_erasure=obj['ordinary_handling_history'][-1]['id']
                lineage=ordinary_erased_mark_origin(w,'tile',self_erasure)
                self.assertEqual(lineage['origin_act_ref'],second)
                self.assertEqual(lineage['origin_participant'],'b')
                q={'kind':'RECENT_INDEPENDENT_MARK_ERASURE','object_ref':'tile','origin_actor_ref':'a',
                    'other_actor_ref':'b','origin_act_ref':first,'erasure_act_ref':self_erasure,'max_age':4}
                def verdict(q,site='home'):
                    w=r.ledger.world()[1]
                    return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,site,[q]))
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                self.assertEqual(verdict(q)['status'],bad)
                # A distinct cultural window and actual independent erasure.
                self.assertEqual(r.step('b',requested_action='ERASE_OBJECT_MARK',object_ref=erase)['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile'];erasure=history(w)[4][erase]['b']['ordinary_object_act_ref']
                lineage=ordinary_erased_mark_origin(w,'tile',erasure)
                self.assertEqual(lineage['origin_act_ref'],first)
                self.assertEqual(lineage['origin_participant'],'a')
                self.assertEqual(lineage['erasure_participant'],'b')
                self.assertEqual(lineage['erased_form'],'circle')
                self.assertEqual(ordinary_object_state(w,obj)['marks'][0],[])
                self.assertEqual(ordinary_object_state(w,obj)['mark_budget'],0)
                q={**q,'erasure_act_ref':erasure}
                self.assertEqual(verdict(q)['qualified_context_analyst_only'][0]['basis'],lineage)
                self.assertEqual(verdict({**q,'origin_act_ref':second})['status'],bad)
                self.assertEqual(verdict(q,'workshop')['status'],bad)
                with self.assertRaises(ValueError):verdict({**q,'origin_actor_ref':'b'})
                contacts=read_personally_received_cultural_contacts(r.ledger,'a',0,w['clock'])['contacts']
                own=[x for x in contacts if 'own_prior_mark_erasure_basis_analyst_only' in x]
                self.assertEqual(len(own),1)
                self.assertEqual(own[0]['prior_own_lived_participation_refs'],[])
                own_basis=own[0]['own_prior_mark_erasure_basis_analyst_only']
                self.assertEqual(own_basis['material_lineage'],lineage)
                self.assertEqual(own_basis['own_prior_lived_participation_ref'],
                    personally_lived_drop_in_participation(w,r.ledger.actor('a')[1],'evening')[0]['id'])
                self.assertTrue(own_basis['not_actor_recognition_of_own_mark_or_new_end'])
                self.assertFalse(read_personally_received_cultural_contacts(r.ledger,'c',0,w['clock'])['contacts'])
                corrupted=deepcopy(w)
                next(e for e in corrupted['public_history'] if e.get('ordinary_object_act_ref')==first)['status']='BLOCKED'
                with self.assertRaises(ValueError):ordinary_erased_mark_origin(corrupted,'tile',erasure)
                # The new material circumstance may qualify a later sourcefree
                # sign, not itself a particular acquired wish or a new mark.
                snapshot=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                denied=r.offer_contingent_world_notice(proposal(w,'home',[{**q,'origin_act_ref':second}]))
                self.assertEqual(denied['status'],bad)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snapshot)
                result=r.offer_contingent_world_notice(proposal(w,'home',[q]))
                self.assertEqual(result['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(r.ledger.actors(),snapshot[1])
                cue=r.ledger.world()[1]['cues'][-1]
                self.assertNotIn('qualified_context_analyst_only',cue)
                self.assertNotIn('origin_act_ref',cue)
                self.assertEqual(ordinary_erased_mark_origin(r.ledger.world()[1],'tile',erasure),lineage)
                self.assertEqual(verdict({**q,'max_age':0})['status'],bad)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertEqual(ordinary_erased_mark_origin(r.ledger.world()[1],'tile',erasure),lineage)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
