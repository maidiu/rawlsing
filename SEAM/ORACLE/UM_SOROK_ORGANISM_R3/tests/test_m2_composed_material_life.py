"""Composition court: acquired practical selection meets independently changing world."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import SUCCESSION_POLICY,history
from um_sorok_organism.ordinary_route_interruptions import FARE_REVISION_POLICY
from tests.test_m2_artifact_departure import fixture
from tests import test_h07_m1_artifact_activity as actor_loan
from tests.test_h417_changing_wage_life import changing_livelihood
from test_h37_m2_food_production_household import semantic,wage_source


class ComposedMaterialLife(unittest.TestCase):
    def test_actual_selected_custody_course_can_meet_care_then_cash_obstruction_and_continue(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';stage={};r=actor_loan.ActorArtifactActivity().runtime(db,stage)
            try:
                w,p=fixture(supervised=True)
                for a in p:
                    if a['id'] in ('teacher','boarder'):a['location']='home'
                p.append(adult('witness','Witness','home'))
                w['accounts']['boarder']=.5
                w['ordinary_route_network']['edges'].append({
                    'id':'home-hall','origin':'home','destination':'hall','first_clock':0,'last_clock':100,'modes':['ACTOR']})
                r.ledger.initialize(w,p);cash=sum(w['accounts'].values())
                def step(a,op,**kw):return r.step(a,requested_action=op,**kw)['status']
                for a in ('teacher','boarder'):
                    # Initial location alone is not a personally lived site.
                    self.assertEqual(step(a,'REST'),'PERFORMED')
                    self.assertEqual(step(a,'MOVE',object_ref='hall'),'PERFORMED')
                    self.assertEqual(step(a,'REST'),'PERFORMED')
                self.assertEqual(step('teacher','MAKE_OBJECT'),'PERFORMED')
                obj=next(iter(r.ledger.world()[1]['material_objects']))
                stage.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder')
                self.assertEqual(r.step('teacher')['status'],'PERFORMED')
                stage.update(boarder='ACCEPT_ARTIFACT_LOAN',target='teacher')
                self.assertEqual(r.step('boarder')['status'],'PERFORMED')
                self.assertEqual(step('boarder','REST'),'PERFORMED')
                def carry():
                    stage.update(boarder='CARRY_ARTIFACT',target='home')
                    x=r.step('boarder');self.assertEqual(x['attempt'],'CARRY_ARTIFACT')
                    return x['status']
                self.assertEqual(carry(),'BLOCKED')  # another caregiver present, no actual contribution
                self.assertEqual(step('teacher','CARE',target='nadia'),'PERFORMED')
                def price(source,prior,amount):
                    w=r.ledger.world()[1];clock=w['clock'];people=deepcopy(r.ledger.actors())
                    q={'policy':FARE_REVISION_POLICY,'source_ref':source,'at_world_clock':clock,
                       'effective_clock':clock,'route_ref':'hall-home','provider':'transport_board',
                       'prior_fare_source_ref':prior,'amount':amount}
                    self.assertEqual(r.post_sourcefree_carrier_fare_revision(q)['status'],'POSTED_SOURCEFREE')
                    self.assertEqual(r.ledger.actors(),people)
                price('raised-hall-fare','fictional:fare',.75)
                self.assertEqual(step('boarder','REST'),'PERFORMED')
                before=deepcopy(r.ledger.world()[1])
                self.assertEqual(carry(),'BLOCKED')  # actual care has released departure, fare cannot be paid
                w=r.ledger.world()[1]
                self.assertEqual(w['material_objects'][obj],before['material_objects'][obj])
                self.assertEqual(w['ordinary_mobility_history'],before['ordinary_mobility_history'])
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertEqual(step('teacher','REST'),'PERFORMED')
                self.assertEqual(step('teacher','CARE',target='nadia'),'PERFORMED')
                price('lowered-hall-fare','raised-hall-fare',.25)
                self.assertEqual(step('boarder','REST'),'PERFORMED')
                self.assertEqual(carry(),'PERFORMED')
                w=r.ledger.world()[1];artifact=w['material_objects'][obj];cross=w['ordinary_mobility_history'][-1]
                self.assertEqual((artifact['owner'],artifact['possessor'],artifact['location']),('hall_board','boarder','home'))
                self.assertEqual(w['positions']['nadia'],'hall')
                self.assertEqual(cross['fare_settlement']['source_ref'],'lowered-hall-fare')
                self.assertEqual(cross['care_release'][0]['remaining_caregiver'],'teacher')
                self.assertEqual(w['accounts']['boarder'],.25)
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertFalse(r.ledger.actor('witness')[1]['cultural_reference_practices'])
                self.assertEqual(step('witness','INSPECT',object_ref=obj),'PERFORMED')
                a=r.ledger.actor('witness')[1]
                self.assertTrue(any(e.get('material_object_ref')==obj for e in a['object_encounters']))
                self.assertFalse(a['cultural_reference_practices'])
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
            finally:r.close()
            r=actor_loan.ActorArtifactActivity().runtime(db,stage)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_newly_posted_wage_terms_split_real_aggregate_labor_without_repricing_prefix(self):
        for arm in ('unchanged','new_wage'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
                try:
                    w,p=changing_livelihood();r.ledger.initialize(w,p);cash=sum(w['accounts'].values())
                    processes=[wage_source(r,a,0,12,4) for a in ('father','neighbor')]
                    def advance(t):
                        self.assertEqual(r.continue_mixed_history(t,ordinary_span=30,detail_beats=1,
                            period_processes=processes)['status'],'MODELED_HISTORY_CUT_REACHED')
                    advance(6);before=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                    if arm=='new_wage':
                        q={'policy':SUCCESSION_POLICY,'source_ref':'independent-later-wage',
                           'site':'workshop','controller':'workshop_steward','charter_ref':'changing-livelihood',
                           'at_world_clock':6,'predecessor_transition_ref':'reopening',
                           'transition':{'id':'later-wage','clock':8,'state':'OPERATING','wage':.5,'food_price':.75}}
                        self.assertEqual(r.post_sourcefree_lifecycle_transition(q)['status'],'POSTED_SOURCEFREE')
                        self.assertEqual(r.ledger.actors(),actors)
                        self.assertEqual(r.ledger.world()[1]['wage_labor_periods'],before['wage_labor_periods'])
                    advance(10);w=r.ledger.world()[1];rows=w['wage_labor_periods']
                    self.assertEqual(rows[:len(before['wage_labor_periods'])],before['wage_labor_periods'])
                    for actor in ('father','neighbor'):
                        covered={}
                        for row in rows:
                            if row['worker']!=actor:continue
                            for day in range(row['start_clock'],row['end_clock']):
                                self.assertNotIn(day,covered)
                                covered[day]=row['wage_due_sourcefree_model']/(row['end_clock']-row['start_clock'])
                        self.assertEqual(covered,{0:.125,1:.125,2:.25,3:.25,6:.0625,7:.0625,
                            8:.25 if arm=='new_wage' else .0625,9:.25 if arm=='new_wage' else .0625})
                        self.assertAlmostEqual(w['accounts'][actor],1.375 if arm=='new_wage' else 1.0)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertEqual(history(w)[:3],history(before))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
