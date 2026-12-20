"""Compound material household reproduction and finite residential access."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.residential_tenure import POLICY,residence_history,residence_entry_allowed
from test_h40_m2_household_reproduction import household_world,act
from test_h37_m2_food_production_household import semantic,wage_source


def housing_world():
    w,people=household_world();w['accounts']['housing-coop']=0.
    w['institutions']['housing-coop']={'residential_sites':['home']}
    w['ordinary_route_network']['edges'][0]['last_clock']=1000
    w['residential_tenure_terms']={'home-tenure':dict(id='home-tenure',policy=POLICY,source_ref='authored-housing-terms',household='household',site='home',office='workshop',provider='housing-coop',visitors=['visitor'],application_from=0,application_through=1000,duration=24,interval=8,rent=.25)}
    return w,people


def tenure(r,op='TAKE_RESIDENCE',who='father'):
    return r.step(who,requested_action=op,object_ref='home-tenure')

class ResidentialContinuity(unittest.TestCase):
    def test_wage_food_rent_and_access_have_distinct_histories(self):
        for funded in (False,True):
            with self.subTest(funded=funded),tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
                try:
                    w,people=housing_world();r.ledger.initialize(w,people);cash=sum(w['accounts'].values())
                    self.assertEqual(tenure(r)['status'],'BLOCKED')
                    self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                    self.assertEqual(tenure(r)['status'],'PERFORMED');w=r.ledger.world()[1]
                    s=residence_history(w)[1]['home-tenure'];due=s['next_due'];self.assertEqual(w['accounts']['housing-coop'],.25)
                    self.assertTrue(residence_entry_allowed(w,'visitor','home'));self.assertFalse(residence_entry_allowed(w,'neighbor','home'))
                    self.assertEqual(r.step('neighbor',requested_action='MOVE',object_ref='home')['status'],'BLOCKED')
                    if funded:
                        self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                        self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                        self.assertEqual(act(r,'father','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                        self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    w=r.ledger.world()[1];history=deepcopy(w['public_history']);positions=deepcopy(w['positions']);food=w['sites']['home']['food'];now=w['clock']
                    self.assertLess(now,due)
                    with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_RESIDENTIAL_SETTLEMENT'):r.background(due-now+1,[])
                    self.assertEqual(r.ledger.world()[1],w)
                    while r.ledger.world()[1]['clock']<due:r.advance_to_discontinuity(horizon=due-r.ledger.world()[1]['clock'],processes=[])
                    w=r.ledger.world()[1];state=residence_history(w)[1]['home-tenure'];self.assertEqual(state['status'],'ACTIVE' if funded else 'UNFUNDED_LAPSE')
                    self.assertEqual(w['accounts']['housing-coop'],.5 if funded else .25);self.assertEqual(w['accounts']['household-purse'],0)
                    self.assertEqual(w['positions'],positions);self.assertEqual(w['sites']['home']['food'],food);self.assertEqual(w['public_history'],history)
                    self.assertEqual(residence_entry_allowed(w,'visitor','home'),funded);self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED' if funded else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['positions']['nadia'],'home');self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                    broken=deepcopy(w);broken['public_history']=[x for x in broken['public_history'] if x.get('residential_tenure_ref') is None]
                    with self.assertRaisesRegex(ValueError,'RESIDENCE_ACTUAL_AUTHORIZATION_MISSING'):residence_history(broken)
                    broken=deepcopy(w);broken['residential_tenure_terms']['home-tenure']['rent']=.5
                    with self.assertRaises(ValueError):residence_history(broken)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
    def test_actual_release_and_fixed_term_expiry_do_not_relocate_child(self):
        for release in (False,True):
            with self.subTest(release=release),tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
                try:
                    w,people=housing_world();r.ledger.initialize(w,people)
                    for _ in range(3):self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                    self.assertEqual(tenure(r)['status'],'PERFORMED');w=r.ledger.world()[1];end=residence_history(w)[1]['home-tenure']['lease']['end_clock']
                    if release:
                        self.assertEqual(tenure(r,'RELEASE_RESIDENCE','mother')['status'],'BLOCKED')
                        self.assertEqual(tenure(r,'RELEASE_RESIDENCE')['status'],'PERFORMED')
                    while r.ledger.world()[1]['clock']<end:r.advance_to_discontinuity(horizon=end-r.ledger.world()[1]['clock'],processes=[])
                    w=r.ledger.world()[1];s=residence_history(w)[1]['home-tenure'];self.assertEqual(s['status'],'RELEASED' if release else 'EXPIRED')
                    self.assertEqual(w['accounts']['housing-coop'],.25 if release else .75);self.assertEqual(w['positions']['nadia'],'home');self.assertFalse(residence_entry_allowed(w,'father','home'))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
