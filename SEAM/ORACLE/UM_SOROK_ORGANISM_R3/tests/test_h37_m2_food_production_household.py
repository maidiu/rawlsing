"""A continuing economy of production, wage, purchase and household life.
All rates and semantic choices are provisional, not historical calibration.
"""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_provisioning import FOOD_PRODUCTION_POLICY, food_production_contract


def household(world_id='w1', *, inputs=8, initial_food=1, active=0):
    w=blank_world(world_id);w['sites']['workshop'].update(stock=inputs,food=initial_food,food_price=.25,
        food_production={'id':'foodworks','source_ref':'authored-food-production','controller':'workshop_steward',
            'policy':FOOD_PRODUCTION_POLICY,'effective_from':active,'units_per_work_beat':2.,'units_per_work_hour':.25})
    w['sites']['home']['food']=0.;w['accounts'].update(workshop_steward=10.,mother=1.,father=0.,neighbor=0.)
    people=[adult('father','Father','workshop'),adult('neighbor','Neighbor','workshop'),adult('mother','Mother','workshop'),newborn('nadia','Nadia','home')]
    for a in people[:2]:a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
    people[2]['projects']=[{'id':'shopping','object':'household food','means':['BUY_FOOD'],'status':'active'},
        {'id':'care','object':'child care','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
    people[-1]['body']['nutrition']=.3
    return w,people


def semantic(state):
    def model(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='actor_attempt':
            who=p['actor']['id'];op={'mother':'BUY_FOOD','father':'WORK','neighbor':'WORK'}.get(who,'WAIT')
            if p.get('requesting_actor'):return {'task':task,'action':'REFUSE'}
            if state.get('op'):op=state['op']
            for q in p.get('practical_options',[]):
                if q.get('operation')==op and q.get('project_id') in ('shopping','work','care') and not q.get('selected_feeding_source'):
                    return {'task':task,'practical_option_id':q['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if state.get('acquire') and p['actor']['id']=='mother':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='BUY_FOOD':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                          'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
            return {'task':task,'candidates':[]}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(model))


def wage_source(rt,who,start,end,hours):
    ref=rt.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':who,'location':'workshop',
        'start_clock':start,'end_clock':end,'max_hours_per_active_day':hours,'description':'qualified continuing livelihood'})['source_ref']
    return {'kind':'QUALIFIED_WAGE_LABOR','actor':who,'location':'workshop','source_ref':ref,
            'hours_per_active_day':float(hours),'provisional_exposure_fraction':1.}

class FoodProductionHousehold(unittest.TestCase):
    def test_detailed_production_wages_and_actual_household_provision(self):
        with tempfile.TemporaryDirectory() as d:
            for inputs in (2,0):
                state={};db=Path(d)/str(inputs);r=ConstitutiveRuntime(str(db),semantic=semantic(state))
                try:
                    w,people=household(inputs=inputs,initial_food=0);r.ledger.initialize(w,people)
                    cash=sum(w['accounts'].values());x=r.step('father');self.assertEqual(x['attempt'],'WORK');self.assertEqual(x['status'],'PERFORMED')
                    after=r.ledger.world()[1];claim=after['material_claims'][-1];prod=claim['food_production']
                    self.assertEqual(prod['stock_input_consumed'],inputs);self.assertEqual(prod['food_output_units'],inputs)
                    self.assertEqual(prod['input_shortfall_units'],2-inputs);self.assertEqual(after['sites']['workshop']['stock'],0)
                    self.assertEqual(after['sites']['workshop']['food'],inputs);self.assertEqual(claim['goods_produced'],0)
                    self.assertEqual(after['accounts']['father'],.25);self.assertEqual(sum(after['accounts'].values()),cash)
                    self.assertEqual(after['public_history'][-1]['material_claim_ref'],1)
                    if inputs:
                        self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    else:self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'BLOCKED')
                    self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1]['body']['nutrition']
                    feed=r.step('mother',requested_action='FEED',target='nadia')
                    self.assertEqual(feed['status'],'PERFORMED' if inputs else 'BLOCKED')
                    self.assertEqual(len(r.ledger.world()[1]['material_feeding_events']),int(bool(inputs)))
                    if inputs:self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],n)
                    snap=(r.ledger.world()[1],r.ledger.actors());self.assertTrue(r.verify()['valid'])
                    for mutation in ('changed','missing'):
                        broken=deepcopy(snap[0]);site=broken['sites']['workshop']
                        if mutation=='changed':site['food_production']['units_per_work_hour']=.5
                        else:site.pop('food_production')
                        with self.assertRaises(ValueError):food_production_contract(broken,'workshop')
                finally:r.close()
                cold=ConstitutiveRuntime(str(db),semantic=semantic(state))
                try:self.assertEqual((cold.ledger.world()[1],cold.ledger.actors()),snap);self.assertTrue(cold.verify()['valid'])
                finally:cold.close()
    def test_aggregate_production_and_purchases_do_not_retrofinance(self):
        with tempfile.TemporaryDirectory() as d:
            outputs=[]
            for reverse in (False,True):
                state={'acquire':True};r=ConstitutiveRuntime(str(Path(d)/str(reverse)),semantic=semantic(state))
                try:
                    w,people=household(inputs=3,initial_food=3);w['accounts']['mother']=2.;r.ledger.initialize(w,people)
                    for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    state['acquire']=False
                    start=r.ledger.world()[1]['clock'];end=start+10
                    from um_sorok_organism.routine_sources import acquired_routine_processes
                    ps=acquired_routine_processes(r.ledger.world()[1]);self.assertEqual(len(ps),1)
                    workers=[wage_source(r,a,start,end,4) for a in ('father','neighbor')]
                    # Two days, simultaneous labor demand of four units from
                    # three input units. Purchase must see pre-production stock.
                    processes=[*workers,*ps];processes=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in processes]
                    if reverse:processes.reverse()
                    r.background(2,processes);w=r.ledger.world()[1]
                    self.assertEqual(w['material_purchase_periods'][-1]['purchased_food_units'],0)
                    rows=w['wage_labor_periods'];self.assertEqual(len(rows),2)
                    self.assertEqual([q['food_production']['food_output_units'] for q in rows],[1.5,1.5])
                    self.assertEqual(w['sites']['workshop']['stock'],0);self.assertEqual(w['sites']['workshop']['food'],3)
                    self.assertEqual(w['accounts']['father'],.25);self.assertEqual(w['accounts']['neighbor'],.25)
                    # Only the next period can purchase earlier output. Wage
                    # claims continue even when actual material input is gone.
                    r.background(2,processes);w=r.ledger.world()[1]
                    self.assertEqual(w['material_purchase_periods'][-1]['purchased_food_units'],2)
                    self.assertEqual(w['sites']['workshop']['food'],1);self.assertEqual(w['sites']['workshop']['stock'],0)
                    self.assertEqual([q['food_production']['food_output_units'] for q in w['wage_labor_periods'][-2:]],[0.,0.])
                    self.assertEqual(w['accounts']['father'],.5);self.assertEqual(w['accounts']['neighbor'],.5)
                    self.assertEqual(w['holdings']['mother']['food'],5)
                    self.assertTrue(r.verify()['valid']);outputs.append((w['accounts'],w['sites'],w['wage_labor_periods'],{k:v['body'] for k,v in r.ledger.actors().items()}))
                finally:r.close()
            self.assertEqual(outputs[0],outputs[1])
    def test_activation_boundary_and_legacy_unqualified_output(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'cut'),semantic=semantic({}))
            try:
                w,people=household(active=3);r.ledger.initialize(w,people);p=wage_source(r,'father',0,9,4)
                snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                with self.assertRaisesRegex(ValueError,'FOOD_PRODUCTION_SPLIT_AT_CHARTER_ACTIVATION'):r.background(5,[p])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                a=r.advance_to_discontinuity(horizon=5,processes=[p]);self.assertEqual(a['historical_discontinuity']['kind'],'FOOD_PRODUCTION_CHARTER_ACTIVATES')
                self.assertEqual(r.ledger.world()[1]['clock'],3);self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],8)
                self.assertEqual(r.ledger.world()[1]['wage_labor_periods'][-1]['physical_goods_output'],'NOT_INFERRED_WITHOUT_MATERIAL_PRODUCTION_MODEL')
                r.background(2,[p]);w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],6);self.assertEqual(w['sites']['workshop']['food'],3)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
