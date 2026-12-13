"""Native finite earned-only household authorization and actual due settlement."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.standing_earned import PLEDGE,WITHDRAW,BASIS,SLICES,REVIEW as REVIEW_STANDING,REVIEW_SIGN,qualified_settlement_review_sign
from um_sorok_organism.earned_household_cash import RESERVE,history
from um_sorok_organism.earned_payment_review import REVIEW,POLICY
from um_sorok_organism.household_reproduction import _history,next_household_boundary
from um_sorok_organism.labor_dependency import _uncommitted_paid_wage
from test_h453_compressed_earned_means import service
from test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import wage_source

class StandingEarnedHousehold(unittest.TestCase):
    def test_fixed_due_earned_only_and_partition_invariance(self):
        results={}
        for cash,split in ((0.,False),(.25,False),(1.,False),(1.,True)):
            with self.subTest(cash=cash,split=split),TemporaryDirectory() as d:
                state={'op':None};r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=service(state))
                try:
                    w,people=household_world()
                    w['accounts']['father']=.75
                    w['accounts']['workshop_steward']=cash
                    w['sites']['workshop']['earned_payment_review_policy']=POLICY
                    c=w['household_reproduction_charters']['household']
                    c.update(earned_standing_worksite='workshop',standing_interval=5,standing_count=3)
                    total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                    reg=r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
                        'source_ref':'future-earned-household','site':'workshop','controller':'workshop_steward',
                        'eligible_workers':['father'],'delegates':['father']})
                    def act(who,op,**kw):self.assertEqual(r.step(who,requested_action=op,**kw)['status'],'PERFORMED')
                    def choose(op,expected=None):
                        state.update(op=op,kind=None);x=r.step('father')
                        self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    act('father','INSPECT',object_ref=reg['terms_notice_ref'])
                    act('father','ACCEPT_WORK_TERMS')
                    act('father','MOVE',object_ref='home')
                    choose(PLEDGE)
                    w=r.ledger.world()[1];pledge=w['household_support_history'][-1]
                    self.assertEqual(pledge['kind'],PLEDGE)
                    self.assertEqual(w['accounts']['household-purse'],0.)
                    self.assertEqual(w['accounts']['father'],.75)
                    due=pledge['first_due']
                    self.assertEqual(next_household_boundary(w,20)['at'],due)
                    act('father','MOVE',object_ref='workshop')
                    start=r.ledger.world()[1]['clock']
                    p=wage_source(r,'father',start,start+20,4)
                    self.assertEqual(due-start,4)
                    with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_HOUSEHOLD_CONTRIBUTION'):r.background(5,[p])
                    if split:
                        r.background(2,[p]);self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0.)
                        r.background(2,[p])
                    else:r.background(4,[p])
                    w=r.ledger.world()[1];row=w['household_support_history'][-1]
                    actual=min(cash,.5);paid=min(actual,.25)
                    self.assertEqual(row['clock'],due)
                    self.assertEqual((row['cash_paid'],row['cash_unfunded']),(paid,.25-paid))
                    self.assertEqual(row[BASIS]['eligible_paid'],actual)
                    self.assertEqual(sum(x['amount'] for x in row[SLICES]),paid)
                    self.assertEqual(w['accounts']['household-purse'],paid)
                    self.assertEqual(w['accounts']['father'],.75+actual-paid)
                    self.assertEqual(_uncommitted_paid_wage(w,w['work_regimes']['workshop'],'father','workshop'),actual-paid)
                    self.assertFalse(any(e['action']=='WORK' for e in w['public_history']))
                    self.assertEqual(len([q for q in w['household_support_history'] if q['kind']=='STANDING_CASH_SETTLEMENT']),1)
                    bad=deepcopy(w);bad['historical_time_allocations'][0]['wage_period_refs']=[]
                    with self.assertRaises(ValueError):_history(bad)
                    results[(cash,split)]=(w['accounts']['household-purse'],w['accounts']['father'],row['cash_unfunded'])
                    # With no new paid labor, another due cut cannot draw
                    # old personal cash or recycle the preceding wage.
                    r.background(5,[]);w=r.ledger.world()[1]
                    self.assertEqual(w['household_support_history'][-1]['cash_paid'],0.)
                    self.assertEqual(w['household_support_history'][-1]['cash_unfunded'],.25)
                    self.assertEqual(w['accounts']['household-purse'],paid)
                    choose(WITHDRAW)
                    w=r.ledger.world()[1];self.assertIsNone(next_household_boundary(w,10))
                    r.background(8,[]);w=r.ledger.world()[1]
                    self.assertEqual(len([q for q in w['household_support_history'] if q['kind']=='STANDING_CASH_SETTLEMENT']),2)
                    self.assertEqual(w['accounts']['household-purse'],paid)
                    self.assertFalse(any(q['kind']==REVIEW_SIGN for q in w['cues']))
                    # Objective due settlements do not become autobiographical
                    # acts or received signs during compression.
                    self.assertFalse(any(q['action']==REVIEW_STANDING for q in w['public_history']))
                    act('father','MOVE',object_ref='home')
                    choose(REVIEW_STANDING)
                    from um_sorok_organism.constitution import actor_access
                    from um_sorok_organism.runtime import actor_received_sign_surface
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    sign=next(q for q in actor_access(a,w).cues if q['kind']==REVIEW_SIGN)
                    self.assertTrue(qualified_settlement_review_sign(w,a,sign,'home'))
                    self.assertFalse(qualified_settlement_review_sign(w,r.ledger.actor('mother')[1],sign,'home'))
                    self.assertFalse(any(q['kind']==REVIEW_SIGN for q in actor_access(r.ledger.actor('mother')[1],w).cues))
                    self.assertEqual([(q['paid'],q['unfunded']) for q in sign['reviewed_settlements']],[(paid,.25-paid),(0.,.25)])
                    self.assertTrue(any(sign['id'] in p.get('received_cue_refs',[]) for p in a['evidence_paths']))
                    surface=actor_received_sign_surface(sign)['own_standing_contribution_results']
                    self.assertEqual(set(surface[0]),{'clock','requested','paid','unfunded'})
                    self.assertFalse(qualified_settlement_review_sign(w,a,{**sign,'id':'forged'},'home'))
                    bad=deepcopy(w);bad['household_support_history'][-3]['cash_paid']=99.
                    with self.assertRaises(ValueError):history(bad)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total);self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(results[(1.,False)],results[(1.,True)])

if __name__=='__main__':unittest.main()
