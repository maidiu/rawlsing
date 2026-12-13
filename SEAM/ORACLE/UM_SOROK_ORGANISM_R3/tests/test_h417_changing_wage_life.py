"""Independent changing earnings and affordability through real world settlement."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import POLICY, history, charters, phase_at
from um_sorok_organism.labor_dependency import register_work_regime
from test_h37_m2_food_production_household import household, semantic, wage_source


def changing_livelihood(*,scarce=False):
    w,people=household(initial_food=20,inputs=20)
    if scarce:w['accounts']['workshop_steward']=.5
    w['institutional_lifecycle_charters']={'workshop':{
        'id':'changing-livelihood','policy':POLICY,'source_ref':'authored-independent-work-market-course',
        'controller':'workshop_steward','operations':['BUY_FOOD','WORK'],
        'restrict_entry':False,'restrict_supply':False,'opening_food_price':.25,'opening_wage':.25,
        'transitions':[
            {'id':'wage-rise','clock':2,'state':'OPERATING','wage':.5,'food_price':.75},
            {'id':'suspension','clock':4,'state':'SUSPENDED'},
            {'id':'reopening','clock':6,'state':'OPERATING','wage':.125,'food_price':.25}]}}
    return w,people


class ChangingWages(unittest.TestCase):
    def test_independent_earned_cash_and_changed_price_at_actual_cut(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=changing_livelihood()
                r.ledger.initialize(w,people);cash=sum(w['accounts'].values())
                for _ in range(2):self.assertEqual(r.step('father')['status'],'PERFORMED')
                before=r.ledger.world()[1]
                self.assertEqual(before['accounts']['father'],.5)
                self.assertEqual(before['institutions']['workshop_steward']['wage'],.5)
                self.assertEqual(phase_at(before,'workshop')['transition_ref'],None)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                self.assertEqual(r.step('mother')['status'],'PERFORMED')
                # After three independently performed work beats the body
                # refuses further WORK before the institution is even queried.
                # Recovery must actually occur; do not bypass fatigue.
                cut=(r.ledger.world()[1],r.ledger.actors())
                with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):
                    r.step('father',requested_action='WORK')
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),cut)
                self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'BLOCKED')
                w=r.ledger.world()[1]
                self.assertEqual(w['clock'],6);self.assertEqual(w['institutions']['workshop_steward']['wage'],.125)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                w=r.ledger.world()[1];earned=[q for q in w['material_claims'] if q.get('worker')=='father']
                self.assertEqual([(q['clock'],q['wage_due'],q['wage']) for q in earned],[(0,.25,.25),(1,.25,.25),(2,.5,.5),(6,.125,.125)])
                self.assertEqual(earned[:2],[q for q in before['material_claims'] if q.get('worker')=='father'])
                self.assertEqual(w['accounts']['father'],1.125);self.assertEqual(w['accounts']['mother'],.25)
                self.assertEqual([q['price_paid'] for q in w['material_claims'] if q.get('kind')=='FOOD_PURCHASE'],[.75])
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertEqual([(q['prior_wage'],q['wage']) for q in history(w) if 'wage' in q],[(.25,.5),(.5,.125)])
                bad=deepcopy(w);bad['institutions']['workshop_steward']['wage']=.25
                with self.assertRaisesRegex(ValueError,'LIFECYCLE_WAGE_HISTORY_DIVERGENCE'):history(bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_simultaneous_compressed_labor_retains_owed_wages_even_when_cash_exhausted(self):
        with tempfile.TemporaryDirectory() as d:
            for scarce in (False,True):
                r=ConstitutiveRuntime(str(Path(d)/str(scarce)),semantic=semantic({}))
                try:
                    w,people=changing_livelihood(scarce=scarce);cash=sum(w['accounts'].values())
                    r.ledger.initialize(w,people)
                    processes=[wage_source(r,a,0,12,4) for a in ('father','neighbor')]
                    out=r.continue_mixed_history(8,ordinary_span=30,detail_beats=1,period_processes=processes)
                    self.assertEqual(out['status'],'MODELED_HISTORY_CUT_REACHED')
                    w=r.ledger.world()[1];rows=w['wage_labor_periods']
                    for actor in ('father','neighbor'):
                        paid=[q for q in rows if q['worker']==actor]
                        covered={}
                        for q in paid:
                            for day in range(q['start_clock'],q['end_clock']):
                                self.assertNotIn(day,covered);covered[day]=q['wage_due_sourcefree_model']/(q['end_clock']-q['start_clock'])
                        self.assertEqual(covered,{0:.125,1:.125,2:.25,3:.25,6:.0625,7:.0625})
                        self.assertAlmostEqual(sum(q['wage_due_sourcefree_model'] for q in paid),.875)
                        self.assertAlmostEqual(sum(q['actual_paid_model'] for q in paid),.25 if scarce else .875)
                        self.assertAlmostEqual(sum(q['wage_arrears'] for q in paid),.625 if scarce else 0.)
                        self.assertAlmostEqual(w['accounts'][actor],.25 if scarce else .875)
                    self.assertAlmostEqual(sum(q['amount'] for q in w.get('wage_arrears',[])),1.25 if scarce else 0.)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertEqual([q['clock'] for q in history(w)],[2,4,6])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_contracted_wage_not_amended_by_unaccepted_schedule(self):
        w,people=changing_livelihood();actors={x['id']:x for x in people}
        spec={'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'workshop','controller':'workshop_steward',
              'eligible_workers':['father'],'delegates':['neighbor'],'source_ref':'independent-contract'}
        before=deepcopy(w)
        with self.assertRaisesRegex(ValueError,'R19_WORK_REGIME_CHANGING_WAGE_REQUIRES_CONTRACT_SUCCESSION'):
            register_work_regime(w,actors,spec)
        self.assertEqual(w,before)
        for variant in ('zero','bool','same','no_opening','wrong_opening','existing_regime'):
            with self.subTest(variant=variant):
                bad,_=changing_livelihood();c=bad['institutional_lifecycle_charters']['workshop']
                if variant=='zero':c['transitions'][0]['wage']=0
                elif variant=='bool':c['transitions'][0]['wage']=True
                elif variant=='same':c['transitions'][0]['wage']=.25
                elif variant=='no_opening':del c['opening_wage']
                elif variant=='wrong_opening':c['opening_wage']=.5
                else:bad['work_regimes']={'workshop':{'id':'already-governed'}}
                with self.assertRaises(ValueError):charters(bad)


if __name__=='__main__':unittest.main()
