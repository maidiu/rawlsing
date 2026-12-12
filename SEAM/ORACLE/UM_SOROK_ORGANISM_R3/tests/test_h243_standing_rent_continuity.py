"""H243–245: actual cultural wages, standing household finance, and
independent finite housing continuity, with lawful nonpayment and no eviction.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from tests.test_h38_m2_institutional_supply import contract,WORK,HALL
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,stable_id
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.labor_dependency import SUPPLY_ARREARS_POLICY
from um_sorok_organism.household_reproduction import (POLICY,personally_lived_household_activity,
    same_boundary_supply_repayment_and_standing_support)
from um_sorok_organism.residential_tenure import (POLICY as TENURE,residence_history,
    residence_entry_allowed,actual_residential_rent_boundary,same_boundary_standing_support_and_rent,
    feasible_residential_application,actual_residential_reentry_after_lapse,read_lived_residential_reentry)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class StandingRentContinuity(unittest.TestCase):
    def test_independent_actual_boundary_rent_reentry_and_lapse(self):
        for opt_in in (False,True):
            with self.subTest(opt_in=opt_in),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(neutral))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,spec=paid_habitat(.1);w['accounts'].update(a=0.,b=.5,hall_board=.2,
                        household_purse=0.,housing_coop=0.)
                    w['institutions']['housing_coop']={'residential_sites':['home']}
                    w['household_reproduction_charters']={'family':{'id':'family','policy':POLICY,
                        'source_ref':'fictional household association','site':'home','purse':'household_purse',
                        'members':['a','b','nadia'],'contributors':['a','b'],'shoppers':['b'],'markets':['workshop'],
                        'cash_unit':.25,'standing_interval':4,'standing_count':1}}
                    w['residential_tenure_terms']={'home-tenure':{'id':'home-tenure','policy':TENURE,
                        'source_ref':'finite fictional housing terms','household':'family','site':'home',
                        'office':'workshop','provider':'housing_coop','visitors':[],
                        'application_from':0,'application_through':30,'duration':20,'interval':10,'rent':.25}}
                    w['institutional_supply_contracts']=[contract('hall-input',WORK,HALL,first=12,last=12,units=1,price=.2)]
                    if opt_in:spec['institutional_supply_arrears_policy']=SUPPLY_ARREARS_POLICY
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B'),newborn('nadia','Nadia')])
                    refs=r.register_sourcefree_work_regime(spec);cash=sum(r.ledger.world()[1]['accounts'].values())
                    def step(who,op,obj=None):
                        return r.step(who,requested_action=op,object_ref=obj)
                    self.assertEqual(step('b','CONTRIBUTE_HOUSEHOLD_CASH','family')['status'],'PERFORMED')
                    self.assertEqual(step('a','TAKE_RESIDENCE','home-tenure')['status'],'PERFORMED')
                    w=r.ledger.world()[1];lease=w['residential_tenure_history'][-1]
                    self.assertEqual(lease['clock'],2);self.assertEqual(w['accounts']['housing_coop'],.25)
                    self.assertEqual(w['accounts']['household_purse'],0.)
                    for n in (refs['terms_notice_ref'],'song-notice'):
                        self.assertEqual(step('a','INSPECT',n)['status'],'PERFORMED')
                    self.assertEqual(step('a','ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    window=drop_in_ref('song',2)
                    self.assertEqual(step('a','SING',window)['status'],'PERFORMED')
                    self.assertEqual(step('a','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(step('a','PLEDGE_HOUSEHOLD_CASH','family')['status'],'PERFORMED')
                    self.assertEqual(step('a','MOVE','workshop')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],9)
                    self.assertEqual(w['household_support_history'][-1]['first_due'],12)
                    self.assertEqual(residence_history(w)[1]['home-tenure']['next_due'],12)
                    original=deepcopy(history(w)[4][window]['a'])
                    positions=deepcopy(w['positions']);public=deepcopy(w['public_history']);food=w['sites']['home']['food']
                    r.background(3);w=r.ledger.world()[1]
                    self.assertEqual(w['clock'],12);self.assertEqual(w['positions'],positions)
                    self.assertEqual(w['public_history'],public);self.assertEqual(w['sites']['home']['food'],food)
                    standing=w['household_support_history'][-1];rent=w['residential_tenure_history'][-1]
                    self.assertEqual(standing['cash_paid'],.25 if opt_in else .1)
                    self.assertEqual(rent['kind'],'RENT_PAID' if opt_in else 'RENT_UNFUNDED')
                    self.assertEqual(w['accounts']['household_purse'],0. if opt_in else .1)
                    self.assertEqual(w['accounts']['housing_coop'],.5 if opt_in else .25)
                    actual=actual_residential_rent_boundary(w,'home-tenure',rent['id'])
                    self.assertEqual(actual['actual_transfer_analyst_only']['payer_opening'],standing['cash_paid'])
                    effect=same_boundary_standing_support_and_rent(w,'home-tenure',rent['id'],standing['id'])
                    self.assertEqual(effect['local_rent_payment_difference'],.25 if opt_in else 0.)
                    self.assertEqual(effect['fixed_purse_minus_this_transfer'],0.)
                    self.assertTrue(effect['not_current_entitlement_actual_eviction_or_actor_knowledge'])
                    if opt_in:
                        wage=w['wage_arrears_settlements'][-1]
                        upstream=same_boundary_supply_repayment_and_standing_support(w,'family',standing['id'],'workshop',wage['id'])
                        self.assertEqual(upstream['local_allocation_difference'],.15)
                    q={'kind':'RECENT_STANDING_RENT_EFFECT','terms_ref':'home-tenure',
                       'rent_ref':rent['id'],'standing_ref':standing['id'],'max_age':2,'minimum':.25}
                    self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[q]))['status'],
                        'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if opt_in else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    bad=deepcopy(w);r0=bad['residential_tenure_history'][-1]
                    r0['rent_transfer_basis']['payer_closing']=.6
                    r0['id']=stable_id('residential_tenure',{k:v for k,v in r0.items() if k!='id'})
                    with self.assertRaises(ValueError):residence_history(bad)
                    self.assertEqual(residence_entry_allowed(w,'a','home'),opt_in)
                    self.assertEqual(step('a','MOVE','home')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['positions']['nadia'],'home')
                    self.assertEqual(w['positions']['b'],'home')
                    self.assertEqual(w['positions']['a'],'home' if opt_in else 'workshop')
                    self.assertEqual(same_boundary_standing_support_and_rent(w,'home-tenure',rent['id'],standing['id']),effect)
                    self.assertEqual([x['operation'] for x in personally_lived_household_activity(
                        w,r.ledger.actor('a')[1],'family')],['PLEDGE_HOUSEHOLD_CASH'])
                    self.assertEqual(history(w)[4][window]['a'],original)
                    if not opt_in:
                        # Independent household Other contributes anew. This
                        # is a fresh actual entitlement, not resurrected old
                        # authorization or inferred obligation to restore.
                        self.assertEqual(w['clock'],13)
                        self.assertIsNone(feasible_residential_application(w,r.ledger.actors(),'workshop','a','home-tenure'))
                        self.assertEqual(step('b','CONTRIBUTE_HOUSEHOLD_CASH','family')['status'],'PERFORMED')
                        w=r.ledger.world()[1];self.assertEqual(w['accounts']['household_purse'],.35)
                        pred={'kind':'ACTOR_FEASIBLE_RESIDENTIAL_APPLICATION','actor_ref':'a','terms_ref':'home-tenure'}
                        qualified=qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'workshop',[pred]))
                        self.assertEqual(qualified['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                        self.assertEqual(qualified['qualified_context_analyst_only'][0]['basis']['prior_entitlement_status'],'UNFUNDED_LAPSE')
                        self.assertFalse(residence_entry_allowed(w,'a','home'))
                        self.assertEqual(step('a','TAKE_RESIDENCE','home-tenure')['status'],'PERFORMED')
                        w=r.ledger.world()[1];new_lease=w['residential_tenure_history'][-1]
                        self.assertNotEqual(new_lease['id'],lease['id'])
                        self.assertTrue(residence_entry_allowed(w,'a','home'))
                        self.assertEqual(w['positions']['a'],'workshop')
                        self.assertIsNone(feasible_residential_application(w,r.ledger.actors(),'workshop','a','home-tenure'))
                        self.assertEqual(step('a','MOVE','home')['status'],'PERFORMED')
                        w=r.ledger.world()[1];self.assertEqual(w['clock'],16)
                        actual_reentry=actual_residential_reentry_after_lapse(w,'home-tenure',rent['id'],new_lease['id'],'a',13,16)
                        self.assertTrue(actual_reentry['not_eviction_or_exclusive_cause_or_current_entitlement'])
                        lived=read_lived_residential_reentry(r.ledger,'home-tenure',rent['id'],new_lease['id'],'a',13,16)
                        self.assertEqual(lived['actual_world_course_analyst_only'],actual_reentry)
                        self.assertEqual([(x['own_operation'],x['own_status']) for x in lived['qualified_own_movement_receipts']],
                            [('MOVE','BLOCKED'),('MOVE','PERFORMED')])
                        self.assertEqual(w['positions']['nadia'],'home')
                        self.assertEqual(w['positions']['a'],'home')
                        self.assertEqual(w['accounts']['household_purse'],.1)
                        self.assertEqual(same_boundary_standing_support_and_rent(w,'home-tenure',rent['id'],standing['id']),effect)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
