"""Changing objective livelihood conditions; no imported biography or price psychology."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import POLICY, history, phase_at, settle_boundary
from um_sorok_organism.routine_sources import acquired_routine_processes
from test_h37_m2_food_production_household import household, semantic, wage_source


def changing_world(*, aggregate=False):
    w,people=household(initial_food=20,inputs=20)
    w['accounts']['mother']=3.25 if aggregate else 1.25
    a,b,c=(5,7,9) if aggregate else (2,4,6)
    w['institutional_lifecycle_charters']={'workshop':{
        'id':'market-course','policy':POLICY,'source_ref':'fictional-independent-market-history',
        'controller':'workshop_steward','operations':['BUY_FOOD','WORK'],
        'restrict_entry':False,'restrict_supply':False,'opening_food_price':.25,
        'transitions':[
            {'id':'dearer','clock':a,'state':'OPERATING','food_price':.75 if aggregate else 2.,
             'notice':{'location':'workshop','public_text':'The price of food has changed.','visible_days':5}},
            {'id':'closed','clock':b,'state':'SUSPENDED'},
            {'id':'reopened','clock':c,'state':'OPERATING','food_price':.25 if aggregate else .5}]}}
    return w,people


class ChangingPriceLife(unittest.TestCase):
    def test_micro_price_closure_reopening_and_independent_wage(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life')
            r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=changing_world()
                r.ledger.initialize(w,people);cash=sum(w['accounts'].values())
                for _ in range(2):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['clock'],2);self.assertEqual(w['sites']['workshop']['food_price'],2.)
                self.assertEqual(phase_at(w,'workshop')['transition_ref'],None)
                self.assertEqual([x['price_paid'] for x in w['material_claims'] if x.get('kind')=='FOOD_PURCHASE'],[.25,.25])
                self.assertEqual(r.ledger.actor('mother')[1].get('notice_exposures',[]),[])
                self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'BLOCKED')
                self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],2.)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['accounts']['father'],.25)
                self.assertEqual(phase_at(w,'workshop')['transition_ref'],'closed')
                self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'BLOCKED')
                r.step('father',requested_action='REST')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],6)
                self.assertEqual(phase_at(w,'workshop')['transition_ref'],'reopened')
                self.assertEqual(r.step('mother')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual([x['price_paid'] for x in w['material_claims'] if x.get('kind')=='FOOD_PURCHASE'],[.25,.25,.5])
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertEqual(w['accounts']['mother'],.25)
                self.assertEqual(w['holdings']['mother']['food'],3.)
                self.assertEqual([x['clock'] for x in history(w)],[2,4,6])
                self.assertEqual([(x['prior_food_price'],x['food_price']) for x in history(w) if 'food_price' in x],[(.25,2.),(2.,.5)])
                self.assertEqual(settle_boundary(deepcopy(w)),[])
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                for variant in ('price','prior_price','missing','changed_schedule'):
                    bad=deepcopy(w)
                    if variant=='price':bad['sites']['workshop']['food_price']=.25
                    elif variant=='prior_price':bad['institutional_lifecycle_history'][0]['prior_food_price']=0.
                    elif variant=='missing':bad['institutional_lifecycle_history'].pop(0)
                    else:bad['institutional_lifecycle_charters']['workshop']['transitions'][0]['food_price']=3.
                    with self.assertRaises(ValueError):history(bad)
            finally:r.close()
            cold=ConstitutiveRuntime(db,semantic=semantic({}))
            try:self.assertEqual((cold.ledger.world()[1],cold.ledger.actors()),snap);self.assertTrue(cold.verify()['valid'])
            finally:cold.close()

    def test_aggregate_uses_old_terms_until_boundary_and_never_purchases_through_closure(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({'acquire':True}))
            try:
                w,people=changing_world(aggregate=True);cash=sum(w['accounts'].values());r.ledger.initialize(w,people)
                for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                ps=acquired_routine_processes(w);self.assertEqual(len(ps),1)
                workers=[wage_source(r,'father',3,20,4)]
                processes=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in [*workers,*ps]]
                before=r.ledger.world()[1]
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_INSTITUTIONAL_LIFECYCLE'):
                    r.background(3,processes)
                self.assertEqual(r.ledger.world()[1],before)
                out=r.continue_mixed_history(11,cadence_origin=0,ordinary_span=30,detail_beats=1,period_processes=processes)
                self.assertEqual(out['status'],'MODELED_HISTORY_CUT_REACHED')
                w=r.ledger.world()[1];rows=w['material_purchase_periods']
                # Other actual boundaries (e.g. the inherited renewal cadence)
                # may subdivide a price regime. Conserve complete, nonoverlapping
                # coverage and settled resources, not a test-authored partition.
                expected={3:.25,4:.25,5:.75,6:.75,9:.25,10:.25}
                covered={}
                for row in rows:
                    start,end=row['start_clock'],row['end_clock']
                    self.assertLess(start,end)
                    for day in range(start,end):
                        self.assertNotIn(day,covered);covered[day]=row['unit_price_model']
                    self.assertAlmostEqual(row['purchased_food_units'],end-start)
                    self.assertAlmostEqual(row['actual_paid_model'],(end-start)*row['unit_price_model'])
                self.assertEqual(covered,expected)
                self.assertAlmostEqual(sum(x['actual_paid_model'] for x in rows),2.5)
                self.assertAlmostEqual(sum(x['purchased_food_units'] for x in rows),6.)
                self.assertEqual(w['accounts']['mother'],0.)
                self.assertEqual(w['holdings']['mother']['food'],9.)
                self.assertEqual(w['sites']['workshop']['food_price'],.25)
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertEqual([x['clock'] for x in history(w)],[5,7,9])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_invalid_price_sources_rejected_without_mutation(self):
        for change in ('missing_opening','wrong_opening','bool','subtick','same_price','negative','infinite','missing_change'):
            with self.subTest(change=change):
                w,_=changing_world()
                c=w['institutional_lifecycle_charters']['workshop'];t=c['transitions'][0]
                if change=='missing_opening':del c['opening_food_price']
                elif change=='wrong_opening':c['opening_food_price']=1.
                elif change=='bool':t['food_price']=True
                elif change=='subtick':t['food_price']=.000001
                elif change=='same_price':t['food_price']=.25
                elif change=='negative':t['food_price']=-1.
                elif change=='infinite':t['food_price']=float('inf')
                else:del t['food_price']
                from um_sorok_organism.institutional_lifecycle import charters
                with self.assertRaises(ValueError):charters(w)


if __name__=='__main__':unittest.main()
