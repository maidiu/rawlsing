"""H240–242: an earlier actual cultural contribution can reproduce ordinary
life through independent circulation and a finite standing authorization.
No detailed adult contribution is invented at the aggregate boundary.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from tests.test_h38_m2_institutional_supply import contract,WORK,HALL
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.labor_dependency import SUPPLY_ARREARS_POLICY
from um_sorok_organism.household_reproduction import (POLICY,personally_lived_household_activity,
    actual_household_standing_settlement,same_boundary_supply_repayment_and_standing_support)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class SupplyStandingReproduction(unittest.TestCase):
    def test_actual_boundary_order_and_later_household_provision(self):
        for opt_in in (False,True):
            with self.subTest(opt_in=opt_in),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(neutral))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,spec=paid_habitat(.1);w['accounts'].update(a=0.,b=0.,hall_board=.2,household_purse=0.)
                    w['sites']['home']['food']=0
                    w['sites']['workshop']['food_price']=.25
                    w['household_reproduction_charters']={'family':{'id':'family','policy':POLICY,
                        'source_ref':'fictional household association','site':'home','purse':'household_purse',
                        'members':['a','b','nadia'],'contributors':['a'],'shoppers':['b'],'markets':['workshop'],
                        'cash_unit':.25,'standing_interval':6,'standing_count':2}}
                    w['institutional_supply_contracts']=[contract('hall-input',WORK,HALL,first=12,last=12,units=1,price=.2)]
                    if opt_in:spec['institutional_supply_arrears_policy']=SUPPLY_ARREARS_POLICY
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B'),newborn('nadia','Nadia')])
                    refs=r.register_sourcefree_work_regime(spec);total=sum(r.ledger.world()[1]['accounts'].values())
                    def step(who,op,obj=None,target=None):
                        return r.step(who,requested_action=op,object_ref=obj,target=target)
                    for n in (refs['terms_notice_ref'],'song-notice'):
                        self.assertEqual(step('a','INSPECT',n)['status'],'PERFORMED')
                    self.assertEqual(step('a','ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    window=drop_in_ref('song',2)
                    self.assertEqual(step('a','SING',window)['status'],'PERFORMED')
                    self.assertEqual(step('a','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(step('a','PLEDGE_HOUSEHOLD_CASH','family')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],6)
                    original=deepcopy(history(w)[4][window]['a'])
                    self.assertEqual(w['accounts']['a'],.1)
                    self.assertEqual(w['accounts']['household_purse'],0.)
                    self.assertEqual(w['household_support_history'][-1]['first_due'],12)
                    public=deepcopy(w['public_history']);r.background(6)
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],12)
                    self.assertEqual(w['public_history'],public)
                    row=w['household_support_history'][-1]
                    self.assertEqual(row['kind'],'STANDING_CASH_SETTLEMENT')
                    self.assertEqual(row['standing_payer_opening'],.25 if opt_in else .1)
                    self.assertEqual(row['cash_paid'],.25 if opt_in else .1)
                    self.assertEqual(row['cash_unfunded'],0. if opt_in else .15)
                    self.assertEqual(w['accounts']['a'],0.)
                    self.assertEqual(w['accounts']['household_purse'],row['cash_paid'])
                    self.assertEqual([q['operation'] for q in personally_lived_household_activity(
                        w,r.ledger.actor('a')[1],'family')],['PLEDGE_HOUSEHOLD_CASH'])
                    self.assertEqual(w['institutional_supply_history'][-1]['clock'],12)
                    self.assertEqual(len(w.get('wage_arrears_settlements',[])),int(opt_in))
                    if opt_in:
                        wage=w['wage_arrears_settlements'][-1]
                        basis=same_boundary_supply_repayment_and_standing_support(w,'family',row['id'],'workshop',wage['id'])
                        self.assertEqual(basis['local_allocation_difference'],.15)
                        self.assertEqual(basis['fixed_claim_allocation_minus_this_repayment'],.1)
                        self.assertEqual(basis['fixed_claim_pool_minus_this_repayment'],.1)
                        self.assertTrue(basis['not_traced_coins_or_exclusive_cause_or_alternate_life'])
                        q={'kind':'RECENT_SUPPLY_REPAYMENT_STANDING_EFFECT','household_ref':'family',
                            'household_settlement_ref':row['id'],'employment_site':'workshop',
                            'wage_settlement_ref':wage['id'],'max_age':2,'minimum':.15}
                        good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                        self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[q]))['status'],good)
                        self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[{**q,'minimum':.16}]))['status'],bad)
                        self.assertIsNone(same_boundary_supply_repayment_and_standing_support(w,'family',row['id'],'workshop','wrong'))
                    self.assertEqual(step('b','MOVE','workshop')['status'],'PERFORMED')
                    self.assertEqual(step('b','BUY_HOUSEHOLD_FOOD','family')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    self.assertEqual(step('b','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(step('b','DELIVER_HOUSEHOLD_FOOD','family')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],int(opt_in))
                    before=r.ledger.actor('nadia')[1]['body']['nutrition']
                    self.assertEqual(step('b','FEED',target='nadia')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],0)
                    if opt_in:
                        self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                        self.assertEqual(same_boundary_supply_repayment_and_standing_support(w,'family',row['id'],'workshop',wage['id']),basis)
                    self.assertEqual(history(w)[4][window]['a'],original)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
