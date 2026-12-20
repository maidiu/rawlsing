"""Actual independent institutional circulation, not actor-authored transport.
The same clock/writer settles aggregate and actual encounter boundaries.
"""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.material_provisioning import (SUPPLY_POLICY,institutional_supply_contracts,
    settle_institutional_supply,next_institutional_supply_boundary)
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from test_h37_m2_food_production_household import household,semantic,wage_source


def contract(ref,seller,buyer,*,first=1,last=10,interval=2,units=4,price=1,commodity='stock'):
    return dict(id=ref,source_ref='authored:'+ref,policy=SUPPLY_POLICY,
                supplier_site=seller[0],supplier=seller[1],buyer_site=buyer[0],buyer=buyer[1],
                commodity=commodity,first_due=first,last_due=last,interval=interval,
                units_per_delivery=units,unit_price=price)

HALL=('hall','hall_board');WORK=('workshop','workshop_steward');MARKET=('market','market_board')

def supply_world(reverse=False):
    w=blank_world();w['sites']['hall']['stock']=3;w['sites']['workshop']['stock']=0
    w['sites']['market']={'food':0,'stock':0,'access':'public','controller':'market_board'}
    w['institutions']['market_board']={'controls':'market','wage':.25,'claims_output':True}
    w['accounts'].update(workshop_steward=3.,market_board=1.,hall_board=0.)
    w['institutional_supply_contracts']=[contract('work-input',HALL,WORK),contract('market-input',HALL,MARKET),
        contract('no-cascade',WORK,MARKET,units=4)]
    # Market cash must satisfy BOTH independent claims. It cannot spend the
    # same opening cash twice or use stock incoming to another supplier now.
    if reverse:w['institutional_supply_contracts'].reverse()
    return w

class InstitutionalSupply(unittest.TestCase):
    def test_concurrent_network_cash_stock_and_no_cascade(self):
        with tempfile.TemporaryDirectory() as d:
            final=[]
            for reverse in (False,True):
                r=ConstitutiveRuntime(str(Path(d)/str(reverse)),semantic=semantic({}))
                try:
                    w=supply_world(reverse);r.ledger.initialize(w,[adult('father','Father','workshop')]);opening_cash=sum(w['accounts'].values());opening_stock=sum(x['stock'] for x in w['sites'].values())
                    old=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    with self.assertRaisesRegex(ValueError,'SPLIT_AT_INSTITUTIONAL_SUPPLY'):r.background(4,[])
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),old)
                    receipt=r.advance_to_discontinuity(horizon=5,processes=[])
                    self.assertEqual(receipt['historical_discontinuity']['kind'],'INSTITUTIONAL_SUPPLY_BOUNDARY')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],1)
                    rows={q['contract_ref']:q for q in w['institutional_supply_history']}
                    self.assertEqual(rows['market-input']['cash_claim_budget'],.5)
                    self.assertEqual(rows['no-cascade']['cash_claim_budget'],.5)
                    self.assertEqual(rows['no-cascade']['delivered_units'],0)
                    self.assertEqual(rows['work-input']['delivered_units'],2.57142)
                    self.assertEqual(rows['market-input']['delivered_units'],.42858)
                    self.assertAlmostEqual(sum(w['accounts'].values()),opening_cash)
                    self.assertAlmostEqual(sum(x['stock'] for x in w['sites'].values()),opening_stock)
                    before=deepcopy(w);self.assertEqual(len(settle_institutional_supply(w)),3);self.assertEqual(w,before)
                    self.assertEqual(set(w['historical_periods'][-1]['institutional_supply_boundary_refs']),{x['id'] for x in rows.values()})
                    self.assertEqual(r.ledger.actor('father')[1]['participation_history'],[])
                    # Prior outgoing supply can use stock at a later boundary.
                    r.background(2,[]);w=r.ledger.world()[1];rows={q['contract_ref']:q for q in w['institutional_supply_history'] if q['clock']==3}
                    self.assertGreater(rows['no-cascade']['delivered_units'],0)
                    self.assertEqual(rows['market-input']['delivered_units'],0)
                    self.assertTrue(r.verify()['valid']);final.append((w['accounts'],w['sites'],w['institutional_supply_history']))
                    for mutation in ('missing','duplicate','charter','quantity','clock'):
                        bad=deepcopy(w)
                        if mutation=='missing':bad['institutional_supply_history'].pop(0)
                        elif mutation=='duplicate':bad['institutional_supply_history'].append(deepcopy(bad['institutional_supply_history'][0]))
                        elif mutation=='charter':bad['institutional_supply_contracts'][0]['unit_price']=2
                        elif mutation=='quantity':bad['institutional_supply_history'][0]['delivered_units']=99
                        else:bad['clock']+=2
                        with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                finally:r.close()
            self.assertEqual(final[0],final[1])
    def test_same_clock_work_cannot_consume_later_supply_and_external_cue_settles(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=semantic({}))
            try:
                w,people=household(inputs=0,initial_food=0);w['sites']['hall']['stock']=6
                w['institutional_supply_contracts']=[contract('renew-input',HALL,WORK,units=2,first=1,last=5,interval=2)]
                r.ledger.initialize(w,people);first=r.step('father');self.assertEqual(first['status'],'PERFORMED');w=r.ledger.world()[1]
                self.assertEqual(w['material_claims'][-1]['food_production']['food_output_units'],0)
                self.assertEqual(w['sites']['workshop']['stock'],2);self.assertEqual(w['sites']['workshop']['food'],0)
                self.assertEqual(r.step('father')['status'],'PERFORMED');w=r.ledger.world()[1]
                self.assertEqual(w['material_claims'][-1]['food_production']['food_output_units'],2);self.assertEqual(w['sites']['workshop']['stock'],0)
                # An external sign is not a fictional transport worker. It
                # advances the very same world and must not skip the boundary.
                r.cue(kind='ordinary_contact',tags=['ordinary'],location='home');w=r.ledger.world()[1]
                self.assertEqual(w['clock'],3);self.assertEqual(w['sites']['workshop']['stock'],2)
                self.assertEqual([x['clock'] for x in w['institutional_supply_history']],[1,3])
                self.assertEqual(r.step('mother')['status'],'PERFORMED');r.step('mother',requested_action='MOVE',object_ref='home')
                self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],4)
                before=r.ledger.actor('nadia')[1]['body']['nutrition'];self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                w=r.ledger.world()[1];self.assertEqual([x['clock'] for x in w['institutional_supply_history']],[1,3,5]);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=semantic({}))
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_exact_supply_and_wage_boundaries_across_long_historical_continuation(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'history'),semantic=semantic({}))
            try:
                w,people=household(inputs=0,initial_food=0);w['sites']['hall']['stock']=30
                w['accounts']['workshop_steward']=100.;w['institutional_supply_contracts']=[contract('history-input',HALL,WORK,units=3,first=5,last=30,interval=5)]
                r.ledger.initialize(w,people);source=wage_source(r,'father',0,30,4)
                result=r.continue_mixed_history(30,cadence_origin=0,ordinary_span=30,detail_beats=1,period_processes=[source]);self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED')
                w=r.ledger.world()[1];self.assertEqual([q['clock'] for q in w['institutional_supply_history']],[5,10,15,20,25,30])
                self.assertEqual([q['food_production']['food_output_units'] for q in w['wage_labor_periods']],[0.,3.,3.,3.,3.,3.])
                self.assertEqual(w['sites']['workshop']['food'],15.);self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(w['sites']['hall']['stock'],12.);self.assertEqual(w['accounts']['father'],3.75)
                self.assertEqual(r.ledger.actor('nadia')[1]['age_days'],30);self.assertEqual(len(w['public_history']),0)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
