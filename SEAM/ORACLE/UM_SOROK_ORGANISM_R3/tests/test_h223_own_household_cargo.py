"""H223: existing household practical owner consumes an actual own purchase.

The material delivery remains independent. This is an owner-level binding
witness, not evidence of spontaneous recruitment of the operation.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.household_reproduction import (
    personally_lived_household_activity,household_practical_alternatives,
    qualifies_own_cargo_selection)

class OwnCargoContinuation(unittest.TestCase):
    def test_actual_purchase_remains_a_particular_delivery_means_not_a_project(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=semantic({})
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w,people=household_world()
                # Retain actual economic and relational world; no preinstalled
                # household undertaking in this shopper's psychology.
                for a in people:
                    if a['id']=='mother':a['projects']=[]
                r.ledger.initialize(w,people)
                def step(who,op,obj=None):
                    return r.step(who,requested_action=op,object_ref=obj)
                def options(actor_id='mother',strip=False):
                    w=r.ledger.world()[1];a=deepcopy(r.ledger.actor(actor_id)[1])
                    if strip:a['evidence_paths']=[]
                    return household_practical_alternatives(w,a,actor_access(a,w),
                         {'action':'DELIVER_HOUSEHOLD_FOOD','practical_alternatives':[]})
                self.assertFalse(options())
                self.assertEqual(step('father','WORK')['status'],'PERFORMED')
                self.assertEqual(step('father','MOVE','home')['status'],'PERFORMED')
                self.assertEqual(step('father','CONTRIBUTE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                self.assertFalse(options())
                self.assertEqual(step('mother','MOVE','workshop')['status'],'PERFORMED')
                self.assertEqual(step('mother','BUY_HOUSEHOLD_FOOD','household')['status'],'PERFORMED')
                self.assertFalse(options())
                self.assertEqual(step('mother','MOVE','home')['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                own=personally_lived_household_activity(w,a,'household')
                self.assertEqual([q['operation'] for q in own],['BUY_HOUSEHOLD_FOOD'])
                self.assertFalse(a['projects'])
                opts=options();self.assertEqual(len(opts),1)
                self.assertEqual(opts[0]['own_purchase_refs'],[own[0]['id']])
                self.assertEqual(opts[0]['world_request']['material_object_ref'],'household')
                self.assertIsNone(opts[0]['project_id'])
                def gate(row, option_id=None, projects=(), trial=None, requester=None,
                         op='DELIVER_HOUSEHOLD_FOOD', actor=None):
                    local=a if actor is None else actor
                    return qualifies_own_cargo_selection(w,local,actor_access(local,w),
                          op,row,option_id,projects,trial,requester)
                row=opts[0];oid=row['option_id']
                self.assertTrue(gate(row,oid))
                self.assertFalse(gate(row))
                self.assertFalse(gate(row,'foreign-id'))
                self.assertFalse(gate(row,oid,projects=('invented',)))
                self.assertFalse(gate(row,oid,trial={}))
                self.assertFalse(gate(row,oid,requester='father'))
                self.assertFalse(gate(row,oid,op='BUY_HOUSEHOLD_FOOD'))
                stale=deepcopy(row);stale['as_of_clock']-=1
                self.assertFalse(gate(stale,oid))
                forged=deepcopy(row);forged['own_purchase_refs']=['foreign']
                self.assertFalse(gate(forged,oid))
                stripped=deepcopy(a);stripped['evidence_paths']=[]
                self.assertFalse(gate(row,oid,actor=stripped))
                self.assertFalse(gate(row,oid,actor=r.ledger.actor('father')[1]))
                self.assertFalse(options(strip=True));self.assertFalse(options('father'))
                self.assertNotIn('cash_paid',str(opts[0]))
                self.assertEqual(step('mother','DELIVER_HOUSEHOLD_FOOD','household')['status'],'PERFORMED')
                self.assertFalse(options())
                w=r.ledger.world()[1]
                self.assertEqual([q['operation'] for q in personally_lived_household_activity(w,r.ledger.actor('mother')[1],'household')],
                                 ['BUY_HOUSEHOLD_FOOD','DELIVER_HOUSEHOLD_FOOD'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
