"""The household is a materially reproduced social relation, not a shared mind."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.household_reproduction import POLICY,_history,next_household_boundary,settle_household_boundary
from test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK

def household_world():
    w,people=mobility_world();w['accounts'].update({'household-purse':0.,'mother':1.,'father':0.})
    w['household_reproduction_charters']={'household':{'id':'household','policy':POLICY,'source_ref':'authored-household-association',
        'site':'home','purse':'household-purse','members':['mother','father','nadia'],'contributors':['mother','father'],
        'shoppers':['mother'],'markets':['workshop'],'cash_unit':.25,'standing_interval':3,'standing_count':4}}
    w['holdings']={'mother':{'food':0},'father':{'food':1}};w['sites']['workshop']['food']=0;w['sites']['workshop']['stock']=8
    return w,people

def act(r,who,op,**kw):return r.step(who,requested_action=op,object_ref='household',**kw)

class HouseholdReproduction(unittest.TestCase):
    def test_actual_wage_contribution_purchase_transport_delivery_and_feeding(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=household_world();r.ledger.initialize(w,people);total=sum(w['accounts'].values())
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(act(r,'father','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                self.assertEqual(act(r,'father','CONTRIBUTE_HOUSEHOLD_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['father'],0);self.assertEqual(w['accounts']['household-purse'],.25);self.assertEqual(w['sites']['home']['food'],1)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(act(r,'mother','BUY_HOUSEHOLD_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],0);self.assertEqual(w['holdings']['mother']['food'],0)
                self.assertEqual(_history(w)[-1][('household','mother')],1);self.assertEqual(w['sites']['home']['food'],1)
                self.assertEqual(r.step('mother',requested_action='EAT')['status'],'BLOCKED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(act(r,'mother','DELIVER_HOUSEHOLD_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],2);self.assertEqual(_history(w)[-1][('household','mother')],0)
                self.assertEqual(act(r,'mother','DELIVER_HOUSEHOLD_FOOD')['status'],'BLOCKED')
                before=r.ledger.actor('nadia')[1]['body']['nutrition'];self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],1);self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                self.assertEqual(r.step('neighbor',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('neighbor',requested_action='EAT')['status'],'BLOCKED')
                self.assertEqual(act(r,'neighbor','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(sum(w['accounts'].values()),total);self.assertEqual(w['sites']['home']['food'],1)
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                for defect in ('purchase','charter','history'):
                    b=deepcopy(w)
                    if defect=='purchase':b['material_claims'][-1]['buyer']='mother'
                    elif defect=='charter':b['household_reproduction_charters']['household']['cash_unit']=.5
                    else:b['household_support_history'][-1]['location']='hall'
                    with self.assertRaises(ValueError):_history(b)
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);r.close()
    def test_standing_transfer_is_distinct_from_wage_and_can_be_withdrawn(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=household_world();people[0]['location']='home';w['accounts']['father']=.1;r.ledger.initialize(w,people)
                self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0)
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,30,4)
                snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_HOUSEHOLD_CONTRIBUTION'):r.background(8,[p])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                while r.ledger.world()[1]['clock']<4:r.advance_to_discontinuity(horizon=4-r.ledger.world()[1]['clock'],processes=[p])
                w=r.ledger.world()[1];self.assertEqual(w['clock'],4)
                self.assertEqual(w['accounts']['household-purse'],.25);self.assertEqual(w['household_support_history'][-1]['cash_paid'],.25)
                self.assertEqual(w['household_support_history'][-1]['kind'],'STANDING_CASH_SETTLEMENT');self.assertEqual(len(w['public_history']),2)
                self.assertEqual(settle_household_boundary(deepcopy(w)),[])
                self.assertEqual(act(r,'father','WITHDRAW_HOUSEHOLD_PLEDGE')['status'],'PERFORMED')
                r.background(8,[p]);w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],.25)
                self.assertEqual(len([x for x in w['household_support_history'] if x['kind']=='STANDING_CASH_SETTLEMENT']),1)
                self.assertGreater(w['accounts']['father'],.1);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_competing_contributions_use_same_actual_cash_and_record_shortfalls(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=household_world();w['accounts']['mother']=.3;w['accounts']['second-purse']=0.
                w['sites']['hall'].update(shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1',access='public')
                c=deepcopy(w['household_reproduction_charters']['household']);c.update(id='second',source_ref='second-household',site='hall',purse='second-purse',standing_interval=2)
                w['household_reproduction_charters']['second']=c;r.ledger.initialize(w,people)
                self.assertEqual(act(r,'mother','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                # Start second authorization on clock 3; first and second due
                # times overlap at 7, not through invented consent or debt.
                r.step('mother',requested_action='MOVE',object_ref='hall')
                self.assertEqual(r.step('mother',requested_action='PLEDGE_HOUSEHOLD_CASH',object_ref='second')['status'],'PERFORMED')
                r.background(1,[]);r.background(1,[]);r.background(2,[])
                w=r.ledger.world()[1];rows=[x for x in w['household_support_history'] if x['kind']=='STANDING_CASH_SETTLEMENT']
                self.assertEqual(len(rows),4);self.assertEqual(w['accounts']['mother'],0.)
                self.assertAlmostEqual(sum(x['cash_paid'] for x in rows),.3);self.assertAlmostEqual(sum(x['cash_unfunded'] for x in rows),.7)
                self.assertEqual(len(w['public_history']),3);self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
