"""A life can outlive its initially authored institutional schedule."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import (SUCCESSION_POLICY,history,next_boundary,
    post_sourcefree_lifecycle_transition)
from tests.test_h413_changing_price_life import changing_world
from test_h37_m2_food_production_household import semantic


def revision(w,*,source='new-market-terms',ident='independent-price-rise',prior='reopened',price=4.,delay=2):
    return {'policy':SUCCESSION_POLICY,'source_ref':source,'site':'workshop',
        'controller':'workshop_steward','charter_ref':'market-course','at_world_clock':w['clock'],
        'predecessor_transition_ref':prior,'transition':{'id':ident,'clock':w['clock']+delay,
        'state':'OPERATING','food_price':price,
        'notice':{'location':'workshop','public_text':'Food price '+str(price),'visible_days':4}}}


class LifecycleSuccession(unittest.TestCase):
    def test_actual_new_terms_condition_later_livelihood_not_prior_history(self):
        for arm in ('unchanged','new_terms'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=semantic({}))
                try:
                    w,p=changing_world();w['accounts']['mother']=3.
                    r.ledger.initialize(w,p);total=sum(w['accounts'].values())
                    for _ in range(2):self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                    for _ in range(4):self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                    before=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                    self.assertEqual(before['clock'],6);prefix=deepcopy(history(before))
                    if arm=='new_terms':
                        q=revision(before);post=r.post_sourcefree_lifecycle_transition(q)
                        self.assertEqual(post['status'],'POSTED_SOURCEFREE')
                        w=r.ledger.world()[1]
                        self.assertEqual(r.ledger.actors(),actors);self.assertEqual(history(w),prefix)
                        self.assertEqual(w['sites'],before['sites'])
                        self.assertEqual(w['material_claims'],before['material_claims'])
                        self.assertEqual(w['public_notices'],before['public_notices'])
                        self.assertEqual(next_boundary(w,10)['at'],8)
                        self.assertEqual(r.post_sourcefree_lifecycle_transition(q)['status'],'ALREADY_POSTED')
                        with self.assertRaisesRegex(ValueError,'LIFECYCLE_SUCCESSION_CONFLICTING_REPLAY'):
                            r.post_sourcefree_lifecycle_transition({**q,'controller':'other'})
                        self.assertEqual(r.ledger.world()[1],w)
                        with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_INSTITUTIONAL_LIFECYCLE'):
                            r.background(3,[])
                        self.assertEqual(r.ledger.world()[1],w)
                    for _ in range(2):self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual(w['clock'],8);self.assertEqual(w['accounts']['mother'],1.5)
                    self.assertEqual([x['price_paid'] for x in w['material_claims'] if x.get('kind')=='FOOD_PURCHASE'],[.25,.25,.5,.5])
                    self.assertEqual(history(w)[:3],prefix)
                    self.assertEqual(w['sites']['workshop']['food_price'],4. if arm=='new_terms' else .5)
                    self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'BLOCKED' if arm=='new_terms' else 'PERFORMED')
                    if arm=='new_terms':
                        w=r.ledger.world()[1];h=history(w)
                        self.assertEqual(h[-1]['lifecycle_successor_ref'],post['successor']['id'])
                        self.assertEqual(h[-1]['source_ref'],'new-market-terms')
                        self.assertEqual(w['accounts']['mother'],1.5)
                        self.assertFalse(r.ledger.actor('mother')[1].get('notice_exposures',[]))
                        q=revision(w,source='later-relief',ident='independent-price-fall',prior='independent-price-rise',price=.25,delay=1)
                        self.assertEqual(r.post_sourcefree_lifecycle_transition(q)['status'],'POSTED_SOURCEFREE')
                        self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                        self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                        w=r.ledger.world()[1];self.assertEqual(w['accounts']['mother'],1.25)
                        self.assertEqual([x['clock'] for x in history(w)],[2,4,6,8,10])
                        self.assertEqual(history(w)[:4],h)
                        bad=deepcopy(w);bad['institutional_lifecycle_successions'].pop(0)
                        with self.assertRaises(ValueError):history(bad)
                    w=r.ledger.world()[1];self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    self.assertEqual(w['institutional_lifecycle_charters'],before['institutional_lifecycle_charters'])
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=semantic({}))
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_bad_prospective_sources_leave_world_unchanged(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=changing_world();r.ledger.initialize(w,p);w=r.ledger.world()[1]
                q=revision(w,delay=8)
                for variant in ({**q,'controller':'other'},{**q,'predecessor_transition_ref':'dearer'},
                    {**q,'at_world_clock':1},{**q,'transition':{**q['transition'],'clock':4}},
                    {**q,'transition':{**q['transition'],'food_price':-1}},
                    {**q,'transition':{**q['transition'],'id':'reopened'}}):
                    bad=deepcopy(w)
                    with self.assertRaises(ValueError):post_sourcefree_lifecycle_transition(bad,variant)
                    self.assertEqual(bad,w)
            finally:r.close()

if __name__=='__main__':unittest.main()
