"""H216–218: independently repaid cultural labor opens household reproduction.

Actual wage, later material feasibility, contribution, independently chosen
shopping, delivery and nourishment remain distinct events. No earmarking of
fungible cash and no imposition of a family end.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from tests.test_h38_m2_institutional_supply import contract,HALL,WORK
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.labor_dependency import SUPPLY_ARREARS_POLICY,actual_own_service_repayment
from um_sorok_organism.household_reproduction import (POLICY,_history,feasible_household_cash_contribution,
    personally_lived_household_activity,household_practical_alternatives,actual_household_delivery_and_feeding)
from um_sorok_organism.material_provisioning import feasible_actor_feeding
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class WageHouseholdReproduction(unittest.TestCase):
    def test_actual_wages_cash_opening_and_separate_household_activity(self):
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
                        'cash_unit':.25,'standing_interval':3,'standing_count':4}}
                    w['institutional_supply_contracts']=[contract('hall-input',WORK,HALL,first=12,last=12,units=1,price=.2)]
                    if opt_in:spec['institutional_supply_arrears_policy']=SUPPLY_ARREARS_POLICY
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B'),newborn('nadia','Nadia')])
                    refs=r.register_sourcefree_work_regime(spec)
                    def step(who,op,obj=None,target=None):
                        return r.step(who,requested_action=op,object_ref=obj,target=target)
                    for n in (refs['terms_notice_ref'],'song-notice'):
                        self.assertEqual(step('a','INSPECT',n)['status'],'PERFORMED')
                    self.assertEqual(step('a','ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    window=drop_in_ref('song',2)
                    self.assertEqual(step('a','SING',window)['status'],'PERFORMED')
                    w=r.ledger.world()[1];original=deepcopy(history(w)[4][window]['a']);cash=sum(w['accounts'].values())
                    self.assertEqual(w['accounts']['a'],.1)
                    self.assertEqual(step('a','MOVE','home')['status'],'PERFORMED')
                    q={'kind':'ACTOR_FEASIBLE_HOUSEHOLD_CASH','actor_ref':'a','household_ref':'family'}
                    def verdict(rows):
                        w=r.ledger.world()[1]
                        return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',rows))
                    good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                    self.assertEqual(verdict([q])['status'],bad)
                    r.background(12-r.ledger.world()[1]['clock'])
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],12)
                    self.assertEqual(w['accounts']['a'],.25 if opt_in else .1)
                    self.assertEqual(verdict([q])['status'],good if opt_in else bad)
                    self.assertEqual(w['accounts']['household_purse'],0.)
                    self.assertEqual(w['sites']['home']['food'],0)
                    self.assertEqual(verdict([{**q,'actor_ref':'b'}])['status'],bad)
                    if opt_in:
                        settlement=w['wage_arrears_settlements'][0]
                        p={'kind':'RECENT_OWN_SERVICE_REPAYMENT','actor_ref':'a','employment_site':'workshop',
                            'settlement_ref':settlement['id'],'max_age':8,'minimum':.15}
                        v=verdict([p,q]);self.assertEqual(v['status'],good)
                        basis=v['qualified_context_analyst_only'][0]['basis']
                        self.assertEqual(basis['actual_own_paid'],.15)
                        self.assertTrue(basis['not_current_unspent_cash_or_earmark_or_actor_knowledge'])
                        self.assertIsNone(actual_own_service_repayment(w,'b','workshop',settlement['id']))
                        self.assertEqual(verdict([{**p,'minimum':.16},q])['status'],bad)
                        weak=deepcopy(r.ledger.actors());weak['a']['body']['rest']=0.
                        self.assertIsNone(feasible_household_cash_contribution(w,weak,'home','a','family'))
                        before=r.ledger.actors()
                        self.assertEqual(r.offer_contingent_world_notice(proposal(w,'home',[p,q]))['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                        self.assertEqual(r.ledger.actors(),before)
                        cue=r.ledger.world()[1]['cues'][-1]
                        self.assertNotIn('actual_own_paid',cue);self.assertNotIn('material_opening_analyst_only',cue)
                    self.assertEqual(step('a','CONTRIBUTE_HOUSEHOLD_CASH','family')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['household_purse'],.25 if opt_in else 0.)
                    self.assertEqual(verdict([q])['status'],bad)
                    if opt_in:
                        self.assertEqual(verdict([p])['status'],good) # repayment persists, spendability does not
                    food={'kind':'ACTOR_FEASIBLE_HOUSEHOLD_FOOD_STEP','actor_ref':'b','household_ref':'family',
                          'operation':'BUY_HOUSEHOLD_FOOD'}
                    delivery={**food,'operation':'DELIVER_HOUSEHOLD_FOOD'}
                    self.assertEqual(verdict([food])['status'],bad) # not at market
                    self.assertEqual(verdict([delivery])['status'],bad) # no cargo
                    self.assertEqual(step('b','MOVE','workshop')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    buy=qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'workshop',[food]))
                    self.assertEqual(buy['status'],good if opt_in else bad)
                    if opt_in:
                        actual=buy['qualified_context_analyst_only'][0]['basis']['material_opening_analyst_only']
                        self.assertEqual((actual['purse'],actual['cost']),(.25,.25))
                    self.assertEqual(step('b','BUY_HOUSEHOLD_FOOD','family')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],0)
                    self.assertEqual(_history(w)[-1].get(('family','b'),0),int(opt_in))
                    self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'workshop',[delivery]))['status'],bad)
                    self.assertEqual(step('b','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(verdict([delivery])['status'],good if opt_in else bad)
                    self.assertEqual(verdict([{**delivery,'actor_ref':'a'}])['status'],bad)
                    w=r.ledger.world()[1];b=r.ledger.actor('b')[1]
                    own=personally_lived_household_activity(w,b,'family')
                    self.assertEqual([q['operation'] for q in own],['BUY_HOUSEHOLD_FOOD'] if opt_in else [])
                    option={'action':'DELIVER_HOUSEHOLD_FOOD','practical_alternatives':[]}
                    alts=household_practical_alternatives(w,b,actor_access(b,w),option)
                    self.assertEqual(len(alts),int(opt_in))
                    if opt_in:
                        self.assertEqual(alts[0]['own_purchase_refs'],[own[0]['id']])
                        self.assertIsNone(alts[0]['project_id'])
                        self.assertNotIn('cash_paid',str(alts[0]))
                    stripped=deepcopy(b);stripped['evidence_paths']=[]
                    self.assertFalse(household_practical_alternatives(w,stripped,actor_access(stripped,w),option))
                    a=r.ledger.actor('a')[1]
                    self.assertFalse(household_practical_alternatives(w,a,actor_access(a,w),option))
                    self.assertEqual(step('b','DELIVER_HOUSEHOLD_FOOD','family')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];b=r.ledger.actor('b')[1]
                    self.assertFalse(household_practical_alternatives(w,b,actor_access(b,w),option))
                    self.assertEqual(verdict([delivery])['status'],bad)
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],int(opt_in))
                    feedq={'kind':'ACTOR_FEASIBLE_FEEDING','actor_ref':'b','recipient_ref':'nadia','food_source':'SHARED_SITE_FOOD'}
                    self.assertEqual(verdict([feedq])['status'],good if opt_in else bad)
                    self.assertEqual(verdict([{**feedq,'food_source':'GIVER_HELD_FOOD'}])['status'],bad)
                    if opt_in:
                        delivered=w['household_support_history'][-1]
                        weak=deepcopy(r.ledger.actors());weak['b']['body']['rest']=0.
                        self.assertIsNone(feasible_actor_feeding(w,weak,'home','b','nadia'))
                    before=r.ledger.actor('nadia')[1]['body']['nutrition']
                    self.assertEqual(step('b','FEED',target='nadia')['status'],'PERFORMED' if opt_in else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],0)
                    self.assertEqual(verdict([feedq])['status'],bad)
                    if opt_in:
                        self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                        feed=w['material_feeding_events'][-1]
                        actual=actual_household_delivery_and_feeding(w,'family',delivered['id'],feed['id'])
                        self.assertEqual(actual['nutrition_effect'],feed['nutrition_effect'])
                        self.assertTrue(actual['not_identical_food_unit_or_exclusive_causal_attribution'])
                        self.assertTrue(actual['not_personal_reception_or_motive_or_knowledge_of_chain'])
                        q3={'kind':'RECENT_HOUSEHOLD_DELIVERY_AND_FEEDING','household_ref':'family',
                            'delivery_ref':delivered['id'],'feeding_ref':feed['id'],'max_age':2}
                        self.assertEqual(verdict([q3])['qualified_context_analyst_only'][0]['basis'],actual)
                        self.assertEqual(verdict([{**q3,'delivery_ref':'not-actual'}])['status'],bad)
                        broken=deepcopy(w);broken['social_reproductive_labor']=[]
                        with self.assertRaises(ValueError):
                            actual_household_delivery_and_feeding(broken,'family',delivered['id'],feed['id'])
                        prior=r.ledger.actors()
                        self.assertEqual(r.offer_contingent_world_notice({**proposal(w,'home',[q3]),'offer_id':'actual-household-feeding'})['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                        self.assertEqual(r.ledger.actors(),prior)
                        w=r.ledger.world()[1]
                        self.assertNotIn('nutrition_effect',w['cues'][-1])
                        r.background(2);w=r.ledger.world()[1]
                        self.assertEqual(verdict([q3])['status'],bad)
                        self.assertEqual(actual_household_delivery_and_feeding(w,'family',delivered['id'],feed['id']),actual)
                    self.assertEqual(history(w)[4][window]['a'],original)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertFalse(r.ledger.actor('a')[1]['projects'])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
