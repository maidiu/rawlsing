"""H04: independent material circulation changes historical wage claims.

Actual runtime, ledger and cold reopen. Fictional opt-in institution, not
universal payroll law. No assertion about receipt of private account facts.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.labor_dependency import (
    ARREARS_POLICY,settle_arrears_from_sale,_uncommitted_paid_wage)


class WageReproduction(unittest.TestCase):
    def runtime(self,path,acquire_purchase=False):
        def model(task,p):
            if task=='development':
                choices=p.get('historically_possible_recurrent_routines',[])
                if acquire_purchase and choices and p['actor']['id']=='buyer':
                    for choice in choices:
                        if choice['basis']['operation']=='BUY_FOOD':
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                                'basis':choice['basis'],'window_days':4,'hours_per_active_day':1.,
                                'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if acquire_purchase and p['actor']['id']=='buyer':
                    for o in p.get('practical_options',[]):
                        if o.get('operation')=='BUY_FOOD' and o.get('project_id')=='shopping':
                            return {'task':task,'practical_option_id':o['option_id']}
                return {'task':task,'action':'REST'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(path),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def establish(self,rt,enabled,*,mother_cash=0.):
        w=blank_world();w['sites']['workshop'].update(food=9,food_price=.25)
        w['sites']['home']['food']=0.
        w['accounts'].update(workshop_steward=0.,buyer=2.)
        # Separate household and enterprise. The workers own no goods or cash.
        for who in ('mother','father'):w['accounts'][who]=0.
        w['accounts']['mother']=mother_cash
        a=adult('mother','Mother','workshop');b=adult('father','Father','workshop')
        buyer=adult('buyer','Buyer','workshop');n=newborn('nadia','Nadia')
        for person in (a,b):person['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
        buyer['projects']=[{'id':'shopping','object':'weekly food','means':['BUY_FOOD'],'status':'active'}]
        rt.ledger.initialize(w,[a,b,buyer,n])
        spec={'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'h04:work',
              'site':'workshop','controller':'workshop_steward','eligible_workers':['mother','father'],'delegates':['buyer']}
        if enabled:spec['arrears_repayment_policy']=ARREARS_POLICY
        registered=rt.register_sourcefree_work_regime(spec)
        for who in ('mother','father'):
            self.assertEqual(rt.step(who,requested_action='INSPECT',object_ref=registered['terms_notice_ref'])['status'],'PERFORMED')
            self.assertEqual(rt.step(who,requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
        return registered

    def make_debt(self,rt,*,days=1):
        start=rt.ledger.world()[1]['clock']
        source=rt.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'mother',
            'location':'workshop','start_clock':start,'end_clock':start+days,
            'max_hours_per_active_day':8,'description':'explicit sourcefree continuing work'})['source_ref']
        p={'kind':'QUALIFIED_WAGE_LABOR','actor':'mother','location':'workshop','source_ref':source,
           'hours_per_active_day':8.,'provisional_exposure_fraction':1.}
        rt.background(days,[p])
        self.assertEqual(rt.step('father',requested_action='WORK')['status'],'PERFORMED')

    def arm(self,path,enabled):
        rt=self.runtime(path)
        try:
            self.establish(rt,enabled);self.make_debt(rt)
            w=rt.ledger.world()[1];debts=deepcopy(w['wage_arrears']);cash=sum(w['accounts'].values())
            self.assertEqual(sorted(d['amount'] for d in debts),[.25,.25])
            self.assertEqual(w['accounts']['mother'],0.)
            self.assertEqual(rt.step('mother',requested_action='WITHDRAW_FROM_WAGE_WORK')['status'],'PERFORMED')
            self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            prior=rt.ledger.actor('mother')[1]
            self.assertEqual(rt.step('buyer',requested_action='BUY_FOOD')['status'],'PERFORMED')
            w=rt.ledger.world()[1];self.assertEqual(w['wage_arrears'],debts)
            self.assertEqual(w['accounts']['mother'],.125 if enabled else 0.)
            self.assertEqual(w['accounts']['father'],.125 if enabled else 0.)
            self.assertEqual(sum(w['accounts'].values()),cash)
            self.assertEqual(rt.ledger.actor('mother')[1],prior)
            if enabled:
                self.assertEqual(w['wage_arrears_settlements'][0]['paid_total'],.25)
                self.assertEqual({p['liability_ref'] for p in w['wage_arrears_settlements'][0]['payments']},{d['id'] for d in debts})
                self.assertEqual(_uncommitted_paid_wage(w,w['work_regimes']['workshop'],'mother','workshop'),.125)
            else:self.assertFalse(w.get('wage_arrears_settlements'))
            self.assertTrue(rt.verify()['valid']);before=(w,rt.ledger.actors())
        finally:rt.close()
        rt=self.runtime(path)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),before)
            self.assertEqual(rt.step('buyer',requested_action='BUY_FOOD')['status'],'PERFORMED')
            w=rt.ledger.world()[1]
            self.assertEqual(w['accounts']['mother'],.25 if enabled else 0.)
            self.assertEqual(w['accounts']['father'],.25 if enabled else 0.)
            # No double-payment when independent third sale settles.
            self.assertEqual(rt.step('buyer',requested_action='BUY_FOOD')['status'],'PERFORMED')
            w=rt.ledger.world()[1]
            if enabled:self.assertEqual([x['paid_total'] for x in w['wage_arrears_settlements']],[.25,.25,0.])
            self.assertEqual(w['wage_arrears'],debts)
            self.assertEqual(sum(w['accounts'].values()),cash)
            rt.step('mother',requested_action='MOVE',object_ref='workshop')
            bought=rt.step('mother',requested_action='BUY_FOOD')
            self.assertEqual(bought['status'],'PERFORMED' if enabled else 'BLOCKED')
            if enabled:self.assertEqual(rt.ledger.world()[1]['holdings']['mother']['food'],1.)
            rt.step('mother',requested_action='MOVE',object_ref='home')
            # Same attempted feeding in both arms; no preexisting pantry stock.
            rt.step('mother',requested_action='REST')
            feed=rt.step('mother',requested_action='FEED',target='nadia')
            self.assertEqual(feed['status'],'PERFORMED' if enabled else 'BLOCKED')
            final=rt.ledger.world()[1]
            self.assertEqual(final['holdings'].get('mother',{}).get('food',0),0.)
            self.assertEqual(len(final['material_feeding_events']),int(enabled))
            self.assertTrue(rt.verify()['valid'])
            return rt.ledger.world()[1],rt.ledger.actor('nadia')[1]
        finally:rt.close()

    def test_material_circulation_after_unpaid_work_and_absence(self):
        with tempfile.TemporaryDirectory() as d:
            paid,n=self.arm(Path(d)/'paid.db',True)
            unpaid,u=self.arm(Path(d)/'unpaid.db',False)
            self.assertEqual(len(paid['wage_arrears']),len(unpaid['wage_arrears']))
            self.assertGreater(n['body']['nutrition'],u['body']['nutrition'])

    def test_actual_lived_shopping_routine_repays_at_boundary(self):
        from um_sorok_organism.routine_sources import acquired_routine_processes
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'period.db',acquire_purchase=True)
            try:
                self.establish(rt,True);self.make_debt(rt,days=4)
                for _ in range(3):
                    self.assertEqual(rt.step('buyer')['attempt'],'BUY_FOOD')
                w=rt.ledger.world()[1];self.assertEqual(w['accounts']['mother'],.6)
                self.assertEqual(w['accounts']['father'],.15)
                rows=[p for p in acquired_routine_processes(w) if p['kind']=='QUALIFIED_FOOD_PURCHASE']
                self.assertEqual(len(rows),1)
                prior=deepcopy(w['wage_arrears']);opening=sum(w['accounts'].values())
                rt.background(2,[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in rows])
                w=rt.ledger.world()[1];purchase=w['material_purchase_periods'][-1];payment=w['wage_arrears_settlements'][-1]
                self.assertEqual(purchase['actual_paid_model'],.5)
                self.assertEqual(payment['purchase_period_ref'],purchase['id'])
                self.assertEqual(payment['clock'],purchase['end_clock'])
                self.assertEqual(payment['paid_total'],.5)
                self.assertEqual(w['accounts']['mother'],1.)
                self.assertEqual(w['accounts']['father'],.25)
                self.assertEqual(w['wage_arrears'],prior)
                self.assertEqual(sum(w['accounts'].values()),opening)
                self.assertEqual(_uncommitted_paid_wage(w,w['work_regimes']['workshop'],'mother','workshop'),1.)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_unrepresentable_credit_aborts_sale_atomically(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'precision.db')
            try:
                self.establish(rt,True,mother_cash=1e20);self.make_debt(rt)
                before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                with self.assertRaisesRegex(ValueError,'ARREARS_WORKER_DELTA'):
                    rt.step('buyer',requested_action='BUY_FOOD')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_replayed_and_forged_source_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'life.db')
            try:
                self.establish(rt,True);self.make_debt(rt)
                rt.step('buyer',requested_action='BUY_FOOD')
                w=rt.ledger.world()[1];s=w['wage_arrears_settlements'][0]
                old=deepcopy(w);w['clock']-=1
                prior=deepcopy(w)
                with self.assertRaisesRegex(ValueError,'ALREADY_SETTLED'):
                    settle_arrears_from_sale(w,micro_claim_index=s['micro_claim_index'])
                self.assertEqual(w,prior)
                w=deepcopy(old);w['clock']-=1;w['wage_arrears'][0]['amount']=1.
                prior=deepcopy(w)
                with self.assertRaisesRegex(ValueError,'UNQUALIFIED_ARREARS_LIABILITY'):
                    settle_arrears_from_sale(w,micro_claim_index=s['micro_claim_index'])
                self.assertEqual(w,prior)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
