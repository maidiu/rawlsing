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

if __name__=='__main__':unittest.main()
