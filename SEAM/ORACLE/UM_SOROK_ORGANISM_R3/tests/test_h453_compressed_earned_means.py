"""Actual compressed wages are not invented work episodes or owed cash."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.earned_household_cash import RESERVE,REQUEST,OFFER,ACCEPT,GROUND,history
from um_sorok_organism.earned_payment_review import REVIEW,REVIEW_SIGN,POLICY,qualified_review_sign
from um_sorok_organism.constitution import actor_access
from test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import wage_source


def service(state):
    def cb(task,p):
        if task=='actor_attempt':
            opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND and q['operation']==state['op']]
            state['options']=deepcopy(opts)
            if state.get('kind'):opts=[q for q in opts if q['earned_cash_basis'].get('source_kind')==state['kind']]
            return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(cb))


class CompressedEarnedMeans(unittest.TestCase):
    def test_review_actual_aggregate_payment_without_invented_payday(self):
        for employer_cash in (0.,.25,10.):
            with self.subTest(employer_cash=employer_cash),TemporaryDirectory() as d:
                state={'op':None};r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=service(state))
                try:
                    w,people=household_world()
                    w['accounts']['workshop_steward']=employer_cash
                    w['sites']['workshop']['earned_payment_review_policy']=POLICY
                    total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                    p=wage_source(r,'father',0,10,4)
                    r.background(4,[p]);w=r.ledger.world()[1]
                    self.assertFalse(w['public_history'])
                    self.assertFalse(any(q['kind']==REVIEW_SIGN for q in w['cues']))
                    wage=w['wage_labor_periods'][0]
                    paid=wage['actual_paid_model'];due=wage['wage_due_sourcefree_model']
                    self.assertGreater(due,0);self.assertEqual(paid,min(employer_cash,due))
                    def choose(who,op,expected=None,kind=None):
                        state.update(op=op,kind=kind);x=r.step(who)
                        self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    choose('father',RESERVE,'WAIT')
                    choose('father',REVIEW)
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    review=next(q for q in actor_access(a,w).cues if q['kind']==REVIEW_SIGN)
                    self.assertTrue(qualified_review_sign(w,a,review,'workshop'))
                    self.assertFalse(qualified_review_sign(w,{**a,'id':'mother'},review,'workshop'))
                    self.assertEqual(len(review['reviewed_sources']),1)
                    s=review['reviewed_sources'][0]
                    self.assertEqual((s['paid'],s['due'],s['unpaid']),(paid,due,wage['wage_arrears']))
                    self.assertFalse(any(q['action']=='WORK' for q in w['public_history']))
                    bad=deepcopy(w);bad['historical_time_allocations'][0]['wage_period_refs']=[]
                    with self.assertRaises(ValueError):history(bad)
                    choose('father',RESERVE,RESERVE if paid else 'WAIT',kind='AGGREGATE_WAGE')
                    w=r.ledger.world()[1];lots,_,_,_,used=history(w)
                    self.assertEqual(len(lots),int(paid>0))
                    self.assertEqual(w['accounts']['father'],0.)
                    if paid:
                        lot=next(iter(lots.values()));escrow=lot['row']['escrow']
                        self.assertEqual(w['accounts'][escrow],paid)
                        self.assertTrue(lot['row']['designation_not_historical_cash_retention'])
                        choose('father',REVIEW);choose('father',RESERVE,'WAIT',kind='AGGREGATE_WAGE')
                        self.assertEqual(len(history(r.ledger.world()[1])[0]),1)
                        self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                        choose('mother',REQUEST);choose('father',OFFER);choose('mother',ACCEPT)
                        w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],.25)
                        self.assertEqual(w['accounts'][escrow],paid-.25)
                    self.assertAlmostEqual(sum(r.ledger.world()[1]['accounts'].values()),total)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_repaid_arrears_become_newly_available_earned_means(self):
        from um_sorok_organism.labor_dependency import ARREARS_POLICY
        from um_sorok_organism.earned_household_cash import RELEASE
        with TemporaryDirectory() as d:
            state={'op':None};r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=service(state))
            try:
                w,people=household_world()
                w['accounts']['workshop_steward']=.25
                w['sites']['workshop']['earned_payment_review_policy']=POLICY
                total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                reg=r.register_sourcefree_work_regime({
                    'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
                    'source_ref':'h455-authored-payroll-settlement',
                    'site':'workshop','controller':'workshop_steward',
                    'eligible_workers':['father'],'delegates':['father'],
                    'arrears_repayment_policy':ARREARS_POLICY})
                self.assertEqual(r.step('father',requested_action='INSPECT',object_ref=reg['terms_notice_ref'])['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                start=r.ledger.world()[1]['clock']
                p=wage_source(r,'father',start,start+10,4)
                r.background(4,[p])
                w=r.ledger.world()[1];wage=deepcopy(w['wage_labor_periods'][0])
                self.assertEqual((wage['actual_paid_model'],wage['wage_arrears']),(.25,.25))
                def choose(who,op,expected=None,kind=None):
                    state.update(op=op,kind=kind);x=r.step(who)
                    self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                choose('father',REVIEW);choose('father',RESERVE,kind='AGGREGATE_WAGE')
                w=r.ledger.world()[1];first=next(iter(history(w)[0].values()))['row']['escrow']
                self.assertEqual(w['accounts'][first],.25)
                choose('father',REVIEW)
                choose('father',RESERVE,'WAIT',kind='ACTUAL_ARREARS_REPAYMENT')
                self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['wage_labor_periods'][0],wage)
                settlement=w['wage_arrears_settlements'][0]
                self.assertEqual(settlement['paid_total'],.25)
                self.assertEqual(w['accounts']['father'],.25)
                choose('father',REVIEW)
                w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                sign=next(q for q in actor_access(a,w).cues if q['kind']==REVIEW_SIGN)
                self.assertEqual(len(sign['reviewed_sources']),1)
                src=sign['reviewed_sources'][0]
                self.assertEqual((src['source_kind'],src['paid'],src['source_ref']),('ACTUAL_ARREARS_REPAYMENT',.25,settlement['id']))
                self.assertFalse(any(q['action']=='WORK' for q in w['public_history']))
                choose('father',RESERVE,kind='ACTUAL_ARREARS_REPAYMENT')
                w=r.ledger.world()[1];lots=history(w)[0]
                self.assertEqual(len(lots),2)
                self.assertEqual({v['row']['wage_source']['source_kind'] for v in lots.values()},{'AGGREGATE_WAGE','ACTUAL_ARREARS_REPAYMENT'})
                self.assertEqual(sum(w['accounts'][v['row']['escrow']] for v in lots.values()),.5)
                self.assertEqual(w['accounts']['father'],0.)
                bad=deepcopy(w);bad['wage_arrears_settlements'][0]['payments'][0]['paid']=.5
                with self.assertRaises(ValueError):history(bad)
                choose('father',REVIEW)
                choose('father',RESERVE,'WAIT',kind='ACTUAL_ARREARS_REPAYMENT')
                self.assertEqual(len(history(r.ledger.world()[1])[0]),2)
                self.assertAlmostEqual(sum(r.ledger.world()[1]['accounts'].values()),total)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_household_earmark_and_collective_relief_share_earned_capacity(self):
        from um_sorok_organism.earned_household_cash import RELEASE
        from um_sorok_organism.labor_dependency import _uncommitted_paid_wage
        for arm in ('reserve_release','relief_first','household_transfer'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'op':None};r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=service(state))
                try:
                    w,people=household_world()
                    w['accounts']['father']=.5 # actual unearned initial funds
                    w['accounts']['workshop_steward']=.25
                    w['sites']['workshop']['earned_payment_review_policy']=POLICY
                    total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                    reg=r.register_sourcefree_work_regime({
                        'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
                        'source_ref':'h457-competing-earned-capacity',
                        'site':'workshop','controller':'workshop_steward',
                        'eligible_workers':['father'],'delegates':['father']})
                    self.assertEqual(r.step('father',requested_action='INSPECT',object_ref=reg['terms_notice_ref'])['status'],'PERFORMED')
                    self.assertEqual(r.step('father',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    start=r.ledger.world()[1]['clock']
                    p=wage_source(r,'father',start,start+10,4);r.background(2,[p])
                    w=r.ledger.world()[1]
                    self.assertEqual(w['wage_labor_periods'][0]['actual_paid_model'],.25)
                    self.assertEqual(w['accounts']['father'],.75)
                    def choose(who,op,status='PERFORMED'):
                        state.update(op=op,kind=None);x=r.step(who)
                        self.assertEqual((x['attempt'],x['status']),(op,status))
                    def relief(status):
                        self.assertEqual(r.step('father',requested_action='CONTRIBUTE_WAGE_RELIEF')['status'],status)
                    if arm=='relief_first':
                        relief('PERFORMED')
                        choose('father',REVIEW)
                        choose('father',RESERVE,'BLOCKED')
                        w=r.ledger.world()[1]
                        self.assertFalse(history(w)[0])
                        self.assertEqual(w['accounts']['father'],.5)
                        self.assertEqual(w['accounts'][reg['relief_pool_ref']],.25)
                    else:
                        choose('father',REVIEW);choose('father',RESERVE)
                        w=r.ledger.world()[1]
                        self.assertEqual(w['accounts']['father'],.5)
                        self.assertEqual(_uncommitted_paid_wage(w,w['work_regimes']['workshop'],'father','workshop'),0.)
                        if arm=='reserve_release':
                            relief('BLOCKED')
                            choose('father',RELEASE)
                            relief('PERFORMED')
                            w=r.ledger.world()[1]
                            self.assertEqual(w['accounts'][reg['relief_pool_ref']],.25)
                            self.assertEqual(w['accounts']['father'],.5)
                        else:
                            self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                            choose('mother',REQUEST);choose('father',OFFER);choose('mother',ACCEPT)
                            self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                            relief('BLOCKED')
                            w=r.ledger.world()[1]
                            self.assertEqual(w['accounts']['household-purse'],.25)
                            self.assertEqual(w['accounts'][reg['relief_pool_ref']],0.)
                            self.assertEqual(w['accounts']['father'],.5)
                    w=r.ledger.world()[1]
                    self.assertEqual(_uncommitted_paid_wage(w,w['work_regimes']['workshop'],'father','workshop'),0.)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
