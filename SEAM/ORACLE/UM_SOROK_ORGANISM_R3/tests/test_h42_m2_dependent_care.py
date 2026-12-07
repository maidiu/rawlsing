"""Finite distinct caregiver authorization and actual dependent care across time."""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import POLICY,history,active_grant
from um_sorok_organism.ordinary_mobility import route_available
from um_sorok_organism.types import newborn
from test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic


def fixture(second=False):
    w,people=mobility_world();people[3]['body']['nutrition']=.3
    people[1]['projects']=[{'id':'care','object':'care for children','means':['CARE','FEED','CARRY_CHILD'],'status':'active'}]
    w['holdings']['neighbor']={'food':2}
    w['dependent_care_programs']={'nursery':{'id':'nursery','policy':POLICY,'source_ref':'authored-childcare-institution',
        'site':'workshop','providers':['neighbor'],'permitted_destinations':['workshop','home'],'places':1,'offer_window':5,'duration':8}}
    if second:
        people.append(newborn('second','Second','workshop'));w['dependent_mobility_authorities']['second']=deepcopy(w['dependent_mobility_authorities']['nadia']);w['dependent_mobility_authorities']['second']['id']='second-care'
    return w,people

def do(r,who,op,target=None,obj=None):return r.step(who,requested_action=op,target=target,object_ref=obj)
def offer(r,child='nadia'):
    x=do(r,'mother','OFFER_DEPENDENT_CARE','neighbor',child);return x,r.ledger.world()[1]['dependent_care_history'][-1]['id']
def registered(r,kind,actor,site,recipient=None):
    start=r.ledger.world()[1]['clock'];p=r.register_historical_routine_source({'kind':kind,'actor':actor,'location':site,'start_clock':start,'end_clock':start+30,'max_hours_per_active_day':1,'description':'qualified situated activity'})
    row={'kind':kind,'actor':actor,'location':site,'source_ref':p['source_ref'],'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
    if recipient:row['recipient']=recipient
    return row

class DependentCare(unittest.TestCase):
    def test_actual_handoff_care_transport_expiry_and_independent_household(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','FEED','nadia')['status'],'BLOCKED')
                x,o=offer(r);self.assertEqual(x['status'],'PERFORMED');self.assertIsNone(active_grant(r.ledger.world()[1],'neighbor','nadia'))
                self.assertEqual(do(r,'father','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                w=r.ledger.world()[1];grant=active_grant(w,'neighbor','nadia');self.assertIsNotNone(grant)
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED')
                self.assertEqual(do(r,'father','WORK')['status'],'PERFORMED')
                before=r.ledger.actor('nadia')[1]['body']['nutrition'];self.assertEqual(do(r,'neighbor','FEED','nadia')['status'],'PERFORMED');self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                self.assertEqual(do(r,'neighbor','CARRY_CHILD','nadia','home')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['positions']['nadia'],'home');self.assertEqual(w['ordinary_mobility_history'][-1]['delegation_ref'],grant['id'])
                p=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','home','nadia');remain=grant['end_clock']-w['clock'];self.assertGreater(remain,0)
                snap=r.ledger.world();
                with self.assertRaisesRegex(ValueError,'SPLIT_AT_DEPENDENT_CARE_WINDOW'):r.background(remain+1,[p])
                self.assertEqual(r.ledger.world(),snap);r.background(remain,[p]);w=r.ledger.world()[1];self.assertIsNone(active_grant(w,'neighbor','nadia'));self.assertEqual(w['reproductive_labor_periods'][-1]['giver'],'neighbor')
                count=len(w['reproductive_labor_periods']);r.background(1,[p]);w=r.ledger.world()[1];self.assertEqual(len(w['reproductive_labor_periods']),count)
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','CARRY_CHILD','nadia','hall')['status'],'BLOCKED')
                self.assertEqual(do(r,'mother','CARE','nadia')['status'],'PERFORMED')
                self.assertFalse(any(x['actor']=='nadia' and x['action']=='MOVE' for x in r.ledger.world()[1]['public_history']))
                self.assertTrue(r.verify()['valid']);snap=r.ledger.world()
                bad=deepcopy(snap[1]);bad['dependent_care_history']=bad['dependent_care_history'][:1]
                with self.assertRaises(ValueError):route_available(bad,'home','hall','ACTOR')
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual(r.ledger.world(),snap);self.assertTrue(r.verify()['valid']);r.close()
    def test_finite_place_decline_and_explicit_ending(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=fixture(True);r.ledger.initialize(w,people);self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                x,o=offer(r);self.assertEqual(x['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','DECLINE_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'BLOCKED')
                x,o=offer(r);self.assertEqual(x['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED');g=active_grant(r.ledger.world()[1],'neighbor','nadia')
                x,o2=offer(r,'second');self.assertEqual(x['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o2)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=g['id'])['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o2)['status'],'PERFORMED')
                self.assertIsNone(active_grant(r.ledger.world()[1],'neighbor','nadia'));self.assertIsNotNone(active_grant(r.ledger.world()[1],'neighbor','second'))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
