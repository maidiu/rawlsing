"""Dependent movement connects objective places, household care and work.
Controlled injected actions are not claimed as psychologically authored.
"""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import POLICY,CARE_POLICY,route_available
from test_h37_m2_food_production_household import household,semantic

def mobility_world():
    w,people=household(inputs=8,initial_food=3)
    w['ordinary_route_network']={'source_ref':'authored-street-network','policy':POLICY,'edges':[
        {'id':f'{a}-{b}','origin':a,'destination':b,'first_clock':0,'last_clock':end,
         'modes':['ACTOR','HUMAN','DEPENDENT','OBJECT']} for a,b,end in
        [('home','workshop',12),('workshop','home',1000),('home','hall',1000),('hall','home',1000)]]}
    w['dependent_mobility_authorities']={'nadia':{'id':'household-care','source_ref':'authored-care-arrangement','policy':CARE_POLICY,
        'caregivers':['mother','father'],'max_age_days':365,'first_clock':0,'last_clock':1000}}
    w['neighbor_routes']={'home':['workshop','hall'],'workshop':['home'],'hall':['home']}
    people[2]['location']='home';w['holdings']={'mother':{'food':2}}
    return w,people

class DependentMobility(unittest.TestCase):
    def test_household_travel_and_actual_nourishment(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=mobility_world();r.ledger.initialize(w,people)
                start=r.ledger.actor('mother')[1]['body']['rest']
                result=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                self.assertEqual(result['status'],'PERFORMED');w=r.ledger.world()[1]
                self.assertEqual(w['positions']['mother'],'workshop');self.assertEqual(w['positions']['nadia'],'workshop')
                self.assertEqual(r.ledger.actor('nadia')[1]['location'],'workshop')
                self.assertLess(r.ledger.actor('mother')[1]['body']['rest'],start-.13)
                self.assertEqual(w['ordinary_mobility_history'][0]['dependent'],'nadia')
                self.assertEqual(w['public_history'][-1]['actor'],'mother');self.assertNotIn('ordinary_mobility_ref',w['public_history'][-1])
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                self.assertEqual(r.step('neighbor',requested_action='SING')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['positions']['nadia'],'home');self.assertEqual(len(w['ordinary_mobility_history']),3)
                self.assertFalse(any(e['actor']=='nadia' and e['action']=='MOVE' for e in w['public_history']))
                self.assertEqual(w['accounts']['father'],.25);self.assertEqual(w['sites']['workshop']['food'],5.)
                r.background(20,[]);w=r.ledger.world()[1];self.assertGreaterEqual(r.ledger.actor('nadia')[1]['age_days'],20)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'BLOCKED')
                self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home')
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
    def test_distinct_authority_motor_and_site_admission(self):
        for reason in ('authority','access','mature','route'):
            with self.subTest(reason=reason),tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
                try:
                    w,people=mobility_world()
                    if reason=='authority':w['dependent_mobility_authorities']['nadia']['caregivers']=['father']
                    if reason=='access':w['sites']['workshop'].update(access='controlled',admitted=['mother'])
                    if reason=='mature':people[-1]['body']['motor']=.5
                    if reason=='route':w['ordinary_route_network']['edges'][0]['modes']=['ACTOR','HUMAN']
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'BLOCKED')
                    self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home');self.assertFalse(r.ledger.world()[1].get('ordinary_mobility_history'))
                    if reason=='mature':self.assertEqual(r.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_actual_relocation_changes_which_history_can_continue(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=mobility_world();people[0]['projects'].append({'id':'care','object':'nurture child','means':['CARE'],'status':'active'})
                r.ledger.initialize(w,people)
                def process(actor,kind,loc,recipient=None):
                    ref=r.register_historical_routine_source({'kind':kind,'actor':actor,'location':loc,
                        'start_clock':0,'end_clock':30,'max_hours_per_active_day':1,
                        'description':'qualified continuing situated activity'})['source_ref']
                    row={'kind':kind,'actor':actor,'location':loc,'source_ref':ref,'hours_per_active_day':1.,
                         'provisional_exposure_fraction':1.,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                    if recipient:row['recipient']=recipient
                    return row
                processes=[process('mother','QUALIFIED_REPRODUCTIVE_CARE','home','nadia'),
                           process('father','QUALIFIED_REPRODUCTIVE_CARE','workshop','nadia'),
                           process('father','QUALIFIED_WAGE_LABOR','workshop')]
                r.background(1,processes);before=r.ledger.world()[1]
                self.assertEqual(before['historical_time_allocations'][-1]['situationally_withheld_processes'][0]['reason'],'RECIPIENT_ELSEWHERE')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                r.background(3,processes);after=r.ledger.world()[1]
                self.assertEqual(after['historical_time_allocations'][-1]['situationally_withheld_processes'][0]['reason'],'ACTOR_ELSEWHERE')
                self.assertEqual(after['reproductive_labor_periods'][-1]['giver'],'father')
                self.assertEqual(after['positions']['nadia'],'workshop');self.assertGreater(after['accounts']['father'],before['accounts']['father'])
                self.assertTrue(r.verify()['valid'])
                for alteration in ('edge','receipt','authority'):
                    broken=deepcopy(after)
                    if alteration=='edge':broken['ordinary_route_network']['edges'][0]['last_clock']=500
                    elif alteration=='receipt':broken['ordinary_mobility_history'][0]['destination']='hall'
                    else:broken['dependent_mobility_authorities'].pop('nadia')
                    with self.assertRaises(ValueError):route_available(broken,'workshop','home','ACTOR')
            finally:r.close()
if __name__=='__main__':unittest.main()
