"""Sourcefree sustained reproductive renewal, not automatically generated meals.

Actual R66 continuing life, existing allocation, mixed history, cash/stock,
practice and bodily owners. All temporal/model values provisional.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import blank_world,adult,newborn
from um_sorok_organism.material_conjunction import (admit_authored_structural_history,
    reproduction_settlement_limits,practice_nutrition_model)
from um_sorok_organism.continuity_clock import (qualify_mixed_history_schedule,
    qualified_recurrent_interval)
from um_sorok_organism.ordinary_life import passage
import test_h19_m2_nourished_continuation as inherited
MODEL=inherited.MODEL
early=inherited.early


class ReproductionRenewal(unittest.TestCase):
    def set_policy(self,rt,*,origin,expiry,interval=4,deny_from=None,threshold=.25):
        spec=inherited.NourishedContinuation().policy_spec(minimum=threshold)
        spec['practice_nutrition_support']['home']['settlement_rhythm']={
            'from_clock':origin,'through_clock':expiry,'interval_days':interval}
        if deny_from is not None:
            spec['rules']=[{'id':'independent-food-restriction','operation':'FEED',
                'location':'home','source_ref':'fiction:food-restriction','effective_from':deny_from,
                'effective_until':None,'all_of':[{'kind':'CURRENT_SITE','equals':'workshop'}]}]
        v,w=rt.ledger.world();rt.ledger.seal_source(MODEL['source_ref'],'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
        v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
        rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_SITE_CONDITION',None,
                         {'source_ref':MODEL['source_ref'],'not_actor_experience':True})

    def care_rows(self,rt,days,*,origin='SHARED_SITE_FOOD',daily=.5,actor='mother'):
        start=rt.ledger.world()[1]['clock'];rows=[]
        for kind,hours in [('QUALIFIED_MATERIAL_FEEDING',2.),('QUALIFIED_REPRODUCTIVE_CARE',2.)]:
            ref=rt.register_historical_routine_source({'kind':kind,'actor':actor,'location':'home',
                'start_clock':start,'end_clock':start+days,'max_hours_per_active_day':hours,
                'description':'Bounded continuing independently qualified material care'})['source_ref']
            row={'kind':kind,'actor':actor,'recipient':'nadia','location':'home','source_ref':ref,
                 'hours_per_active_day':hours,'provisional_exposure_fraction':1.}
            if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin=origin,food_units_per_active_day=daily)
            rows.append(row)
        return rows

    def actual_child(self,db,*,deny=False):
        fixture=inherited.NourishedContinuation();early.EarlyOrdinaryPractice().productive_ordinary_arm(
            db,True,transfer=True,affect=True,private=True,antecedent=True)
        stage={'nadia':'SING','mother':'FEED','father':'WORK','acquire':True}
        rt=fixture.runtime(db,stage)
        try:
            child=rt.ledger.actor('nadia')[1];self.assertLess(child['body']['nutrition'],.05)
            projects={p['id'] for p in child['projects']}
            # Actual inherited historical life, no installed child project or body reset.
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            self.assertEqual(rt.step('mother',requested_action='EAT')['status'],'PERFORMED')
            self.assertEqual(rt.step('father',requested_action='REST')['status'],'PERFORMED')
            self.assertEqual(rt.step('father')['attempt'],'WORK')
            for _ in range(2):
                r=rt.step('nadia',requested_action='SIGNAL',target='mother');self.assertEqual(r['coactor'],'FEED')
            for _ in range(3):
                self.assertEqual(rt.step('nadia')['attempt'],'SING')
            self.assertEqual(len(fixture.sing_rows(rt)),1)
            start=rt.ledger.world()[1]['clock'];self.set_policy(rt,origin=start,expiry=start+20,deny_from=start if deny else None)
            rows=self.care_rows(rt,20)
            w=rt.ledger.world()[1];opening=w['sites']['home']['food'];before_body=rt.ledger.actor('nadia')[1]['body'];cash_before=w['accounts']['father']
            self.assertLess(before_body['nutrition'],.25)
            # The father's continuing material labor remains separate from child/mother.
            wr=rt.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'father','location':'workshop',
                'start_clock':start,'end_clock':start+20,'max_hours_per_active_day':4.,'description':'Continuing livelihood'})['source_ref']
            rows.append({'kind':'QUALIFIED_WAGE_LABOR','actor':'father','location':'workshop','source_ref':wr,
                         'hours_per_active_day':4.,'provisional_exposure_fraction':1.})
            # A direct oversized unordered interval cannot bypass the source boundary.
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_REPRODUCTION_SETTLEMENT'):
                rt.background(5,[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in rows]+fixture.sing_rows(rt))
            self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
            # Stop mid-rhythm, cold continue. The original authored phase stays.
            first=rt.continue_mixed_history(start+8,cadence_origin=start,ordinary_span=30,detail_beats=1,period_processes=rows)
            self.assertEqual(first['status'],'MODELED_HISTORY_CUT_REACHED');print('first segments',[(x['from_clock']-start,x['through_clock']-start,x.get('discontinuity')) for x in first['segments']],flush=True)
            self.assertEqual(first['independent_actor_beats'],0)
            snap=(rt.ledger.world()[1],rt.ledger.actors());self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=fixture.runtime(db,stage)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snap)
            result=rt.continue_mixed_history(start+20,cadence_origin=start,ordinary_span=30,detail_beats=1,period_processes=rows)
            self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED');print('second segments',[(x['from_clock']-start,x['through_clock']-start,x.get('discontinuity')) for x in result['segments']],flush=True)
            self.assertEqual(result['independent_actor_beats'],0)
            w=rt.ledger.world()[1];child=rt.ledger.actor('nadia')[1]
            periods=[p for p in w['historical_periods'] if p['start']>=start]
            print('periods',[(p['start']-start,p['end']-start) for p in periods],flush=True)
            self.assertEqual([(p['start']-start,p['end']-start) for p in periods],[(0,1),(1,4),(4,8),(8,12),(12,16),(16,20)])
            self.assertEqual(first['segments'][0]['discontinuity'],'PUBLIC_SIGN_EXPIRES')
            doses=[p['supported_practice_doses'][0] for p in periods]
            self.assertEqual(doses[0]['supported_hours'],0.)
            self.assertEqual([d['supported_hours'] for d in doses],[0.]*6 if deny else [0.,0.,0.,4.,4.,4.])
            self.assertEqual([bool(d.get('actual_practice_exposure_ref')) for d in doses],[False]*6 if deny else [False,False,False,True,True,True])
            for p,d in zip(periods,doses):
                self.assertGreaterEqual(p['material_reproduction_settlement_limits'][0]['next_boundary'],p['end'])
                self.assertEqual(d['required_nutrition_support'][0]['end_provision_not_retroactive'],True)
                self.assertTrue(d['no_individual_practice_events_or_competence_inferred'])
            delivered=[r for r in w['material_provisioning_periods'] if r['start_clock']>=start]
            consumed=sum(r['consumed_food_units'] for r in delivered)
            self.assertEqual(consumed,0. if deny else min(opening,10.))
            self.assertAlmostEqual(w['sites']['home']['food'],opening-consumed)
            if not deny:self.assertTrue(any(r['consumed_food_units']<r['requested_food_units'] for r in delivered))
            self.assertEqual({p['id'] for p in child['projects']},projects)
            self.assertGreater(w['accounts']['father'],cash_before)
            self.assertEqual(len(fixture.sing_rows(rt)),1)
            self.assertTrue(rt.verify()['valid'])
            print('H20 actual child',dict(deny=deny,opening=before_body['nutrition'],final=child['body']['nutrition'],rest=child['body']['rest'],hours=[d['supported_hours'] for d in doses],food=[r['consumed_food_units'] for r in delivered],father_cash=w['accounts']['father']),flush=True)
            # Actual subsequent exercise; not automatically a new psychological power.
            self.assertEqual(rt.step('nadia')['attempt'],'SING')
            # Actual adult economic activity returns to the household. No
            # wage credit, future purchase or food transfer is inferred.
            stage['father']='BUY_FOOD';before=rt.ledger.world()[1]
            purchase=rt.step('father',requested_action='BUY_FOOD');self.assertEqual((purchase['attempt'],purchase['status']),('BUY_FOOD','PERFORMED'),purchase)
            after=rt.ledger.world()[1]
            self.assertEqual(after['accounts']['father'],before['accounts']['father']-1.)
            self.assertEqual(after['sites']['workshop']['food'],before['sites']['workshop']['food']-1.)
            self.assertEqual(after['holdings']['father']['food'],1.)
            self.assertEqual(rt.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            stage['father']='FEED';before_n=rt.ledger.actor('nadia')[1]['body']['nutrition']
            feeding=rt.step('nadia',requested_action='SIGNAL',target='father');print('H20 father response',feeding.get('coactor'),feeding['status'],flush=True)
            self.assertEqual(feeding['coactor'],'FEED',feeding)
            self.assertEqual(feeding['status'],'PARTIAL' if deny else 'PERFORMED')
            end=rt.ledger.world()[1];self.assertEqual(end['holdings']['father']['food'],1. if deny else 0.)
            if deny:
                self.assertLessEqual(rt.ledger.actor('nadia')[1]['body']['nutrition'],before_n)
            else:
                self.assertGreater(rt.ledger.actor('nadia')[1]['body']['nutrition'],before_n)
                self.assertEqual(end['material_feeding_events'][-1]['giver'],'father')
                self.assertEqual(end['material_feeding_events'][-1]['recipient'],'nadia')
                self.assertEqual(end['material_feeding_events'][-1]['food_source'],'GIVER_HELD_FOOD')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_twenty_day_continuing_child_and_independent_food_restriction(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.actual_child(p/'fed');self.actual_child(p/'denied',deny=True)

    def test_original_phase_expiry_direct_discontinuity_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            rt=inherited.NourishedContinuation().runtime(Path(d)/'db',{'nadia':'SIGNAL'})
            try:
                a=adult('mother','Mother');a['projects']=[{'id':'care','object':'care','means':['CARE','FEED'],'status':'active'}]
                rt.ledger.initialize(blank_world(),[a,newborn('nadia','Nadia')]);self.set_policy(rt,origin=2,expiry=11,interval=4)
                rows=self.care_rows(rt,20);w=rt.ledger.world()[1];schedule=qualify_mixed_history_schedule(w,rows)
                self.assertEqual(qualified_recurrent_interval(w,schedule,0,20)[0],2)
                # Earlier shorter intervals cannot reset the authored phase.
                self.assertEqual(qualified_recurrent_interval(w,schedule,3,20)[0],6)
                self.assertEqual(qualified_recurrent_interval(w,schedule,7,20)[0],10)
                self.assertEqual(qualified_recurrent_interval(w,schedule,10,20)[0],11)
                self.assertEqual(qualified_recurrent_interval(w,schedule,11,20)[0],20)
                for mutation in ('removed','altered'):
                    broken=deepcopy(w)
                    if mutation=='removed':del broken['sites']['home']['practice_nutrition_support']
                    else:broken['sites']['home']['practice_nutrition_support']['settlement_rhythm']['interval_days']=1
                    with self.assertRaisesRegex(ValueError,'PRACTICE_NUTRITION_MODEL_SOURCE_DIVERGENCE'):
                        qualified_recurrent_interval(broken,schedule,0,20)
                outcome=rt.advance_to_discontinuity(horizon=10,processes=rows)
                self.assertEqual(outcome['historical_discontinuity']['kind'],'MATERIAL_REPRODUCTION_SETTLEMENT_BOUNDARY')
                self.assertEqual(outcome['historical_discontinuity']['at'],2)
                self.assertIsNone(outcome['high_resolution_actor_event'])
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_independent_site_admission_preserves_prior_premise_and_refuses_retroactivity(self):
        w=blank_world();fixture=inherited.NourishedContinuation();spec=fixture.policy_spec();spec['practice_nutrition_support']['home']['settlement_rhythm']={'from_clock':0,'through_clock':20,'interval_days':4}
        admit_authored_structural_history(w,{'nadia'},spec);home=practice_nutrition_model(w,'home');w['clock']=5
        second=fixture.policy_spec();second['source_ref']='fiction:other-site';second['practice_nutrition_support']={'workshop':{**MODEL,'source_ref':'fiction:workshop-nutrition','settlement_rhythm':{'from_clock':5,'through_clock':25,'interval_days':3}}}
        invalid=deepcopy(second);invalid['practice_nutrition_support']['workshop']['settlement_rhythm']['from_clock']=4
        before=deepcopy(w)
        with self.assertRaisesRegex(ValueError,'REPRODUCTION_SETTLEMENT_RHYTHM_RETROACTIVE'):
            admit_authored_structural_history(w,{'nadia'},invalid)
        self.assertEqual(w,before)
        admit_authored_structural_history(w,{'nadia'},second)
        self.assertEqual(practice_nutrition_model(w,'home'),home)
        self.assertEqual(practice_nutrition_model(w,'workshop')['source_ref'],'fiction:workshop-nutrition')
        rows=[{'kind':'QUALIFIED_MATERIAL_FEEDING','location':'home','source_ref':'a'},
              {'kind':'QUALIFIED_FOOD_PURCHASE','location':'workshop','source_ref':'b'}]
        self.assertEqual([r['next_boundary'] for r in reproduction_settlement_limits(w,rows,6)],[8,8])
        self.assertEqual(reproduction_settlement_limits(w,[],6),[])

if __name__=='__main__':unittest.main()
