"""Noninstrumental practice through ordinary public life; no programmed task preference."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.organism import eligible
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (POLICY,occasion_terms,drop_in_ref,
    personally_lived_drop_in_participation,charters)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class OpenBodilyExploration(unittest.TestCase):
    def test_ordinary_practice_is_actual_bodily_activity_not_shared_purpose(self):
        w=repeated();p=w['ordinary_occasion_charters']['evening'];p['activity']='PRACTICE'
        w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
        w['public_notices'][0]['public_text']='Open bodily practice; participation is optional.'
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                a=adult('a','A');a['body']['motor']=.5
                r.ledger.initialize(w,[a,adult('b','B'),newborn('c','C')])
                # Actual newborn capacity, not a conventional age prohibition.
                child=r.ledger.actor('c')[1]
                self.assertTrue(eligible(child['body'],'PRACTICE')[0])
                weak=deepcopy(child['body']);weak['motor']=.14
                self.assertFalse(eligible(weak,'PRACTICE')[0])
                r.background(4);w=r.ledger.world()[1]
                before=r.ledger.actor('a')[1]
                proposal={'offer_id':'open','at_world_clock':4,'location':'home','kind':'ordinary_contact',
                    'tags':['practice'],'description':'An open practice window.','required_actor_locations':{},
                    'required_context':[{'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'PRACTICE'}]}
                v=qualify_contingent_world_notice(w,r.ledger.actors(),proposal)
                self.assertEqual(v['qualified_context_analyst_only'][0]['basis']['active_window_ref'],drop_in_ref('evening',4))
                self.assertEqual(r.step('a',requested_action='PRACTICE',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                self.assertGreater(a['body']['motor'],before['body']['motor'])
                self.assertEqual(len(personally_lived_drop_in_participation(w,a,'evening')),1)
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('b')[1],'evening'),[])
                self.assertEqual(a['projects'],[])
                self.assertEqual(a['possible_ends'],[])
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'),[])
                r.background(2);r.background(4)
                before=r.ledger.actor('c')[1]
                self.assertEqual(r.step('c',requested_action='PRACTICE',object_ref=drop_in_ref('evening',11))['status'],'PERFORMED')
                c=r.ledger.actor('c')[1];w=r.ledger.world()[1]
                self.assertGreater(c['body']['motor'],before['body']['motor'])
                self.assertEqual(len(personally_lived_drop_in_participation(w,c,'evening')),1)
                self.assertEqual(c['projects'],[])
                self.assertEqual(c['possible_ends'],[])
                self.assertTrue(r.verify()['valid'])
                bad=deepcopy(w);p=bad['ordinary_occasion_charters']['evening'];p['policy']=POLICY
                del p['series_interval'];del p['series_occurrences'];del p['public_notice_ref']
                with self.assertRaises(ValueError):charters(bad)
            finally:r.close()
