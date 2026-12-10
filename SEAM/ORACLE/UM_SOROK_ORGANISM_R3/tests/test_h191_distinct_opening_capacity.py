"""H191: distinct independent lives share finite opportunities, not a group mind."""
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
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,occasion_terms

def habitat(places):
    w=world();p=w['ordinary_occasion_charters']['evening'];p['places']=places
    n=next(n for n in w['public_notices'] if n['id']==p['public_notice_ref'])
    n['ordinary_occasion_terms']=occasion_terms(p)
    return w

class DistinctOpeningCapacity(unittest.TestCase):
    def test_individual_options_do_not_entail_plural_opening(self):
        for places in (1,2):
            with self.subTest(places=places),TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    r.ledger.initialize(habitat(places),[adult(a,a.upper()) for a in ('a','b','c')])
                    r.background(4);w=r.ledger.world()[1];actors=r.ledger.actors()
                    individual={'kind':'ACTOR_FEASIBLE_DROP_IN','actor_ref':'a','program_ref':'evening','activity':'SING'}
                    distinct={'kind':'DISTINCT_FEASIBLE_DROP_IN_OPENINGS','actor_refs':['a','b'],
                        'program_ref':'evening','activity':'SING'}
                    def verdict(w,a,q):return qualify_contingent_world_notice(w,a,proposal(w,'home',[q]))
                    good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                    self.assertEqual(verdict(w,actors,individual)['status'],good)
                    self.assertEqual(verdict(w,actors,{**individual,'actor_ref':'b'})['status'],good)
                    snap=deepcopy((w,actors))
                    v=verdict(w,actors,distinct)
                    self.assertEqual(v['status'],good if places==2 else bad)
                    self.assertEqual((w,actors),snap)
                    for refs in (['a','a'],['b','a'],['a',{}],['a']):
                        with self.assertRaises(ValueError):verdict(w,actors,{**distinct,'actor_refs':refs})
                    if places==2:
                        b=v['qualified_context_analyst_only'][0]['basis']
                        self.assertEqual(b['remaining_places'],2)
                        self.assertGreaterEqual(b['remaining_opening_ticks'],2)
                        self.assertEqual([x['actor_ref'] for x in b['independent_feasibility_receipts']],['a','b'])
                        weak=deepcopy(actors);weak['b']['body']['motor']=0.
                        self.assertEqual(verdict(w,weak,distinct)['status'],bad)
                        # Last opening tick: two individual possibilities but
                        # insufficient time for distinct single-beat settlements.
                        last=deepcopy(w);last['clock']=b['active_window'][1]-1
                        self.assertEqual(verdict(last,actors,individual)['status'],good)
                        self.assertEqual(verdict(last,actors,{**individual,'actor_ref':'b'})['status'],good)
                        self.assertEqual(verdict(last,actors,distinct)['status'],bad)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    w=r.ledger.world()[1];actors=r.ledger.actors()
                    self.assertEqual(verdict(w,actors,distinct)['status'],bad)
                    self.assertEqual(verdict(w,actors,{**individual,'actor_ref':'b'})['status'],good if places==2 else bad)
                    self.assertEqual(set(history(w)[4][drop_in_ref('evening',4)]),{'a'})
                    self.assertFalse(actors['b']['projects']);self.assertTrue(r.verify()['valid'])
                finally:r.close()
