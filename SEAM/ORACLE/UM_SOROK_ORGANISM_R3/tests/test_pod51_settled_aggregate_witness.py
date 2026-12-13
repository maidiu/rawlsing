"""POD51 actual incumbent ordinary-world settlement and read-only source cuts."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import blank_world,newborn
from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness

class SettledAggregateWitness(unittest.TestCase):
    def test_actual_period_and_independent_source_cuts(self):
        from test_early_ordinary_practice_r66 import EarlyOrdinaryPractice
        f=EarlyOrdinaryPractice();stage={'action':'SIGNAL'}
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'actual.db';rt=f.runtime(db,stage)
            try:
                rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),newborn('sibling','Sibling')]);rt.step('nadia')
                p=f.source(rt,'SIGNAL',f.anchor(rt,'SIGNAL'),100);period=rt.background(100,[p])['period']
                a=f.child(rt);w=rt.ledger.world()[1];ref=period['qualified_aggregate_practice_refs'][0]
                witness=settled_aggregate_practice_witness(w,a,ref);self.assertIsNotNone(witness)
                self.assertEqual(witness['period_ref'],period['id']);self.assertEqual(witness['dose_ref'],period['supported_practice_doses'][0]['id'])
                self.assertIsNone(settled_aggregate_practice_witness(w,rt.ledger.actor('sibling')[1],ref))
                for field in ('historical_periods','historical_time_allocations','routine_source_registry'):
                    cut=copy.deepcopy(w);cut[field]={} if field=='routine_source_registry' else []
                    self.assertIsNone(settled_aggregate_practice_witness(cut,a,ref),field)
                cut=copy.deepcopy(w);cut['historical_time_allocations'][-1]['simultaneous_body_reserve_claims']=[]
                self.assertIsNone(settled_aggregate_practice_witness(cut,a,ref))
                cut=copy.deepcopy(a);cut['practice_exposures'][0]['modeled_practice_hours']+=1
                self.assertIsNone(settled_aggregate_practice_witness(w,cut,ref))
                cut=copy.deepcopy(w);cut['historical_periods'][-1]['supported_practice_doses'][0]['supported_hours']=0
                self.assertIsNone(settled_aggregate_practice_witness(cut,a,ref))
                self.assertEqual(rt.ledger.actor('nadia')[1],a);self.assertEqual(rt.ledger.world()[1],w);self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            cold=f.runtime(db,stage)
            try:
                self.assertEqual(settled_aggregate_practice_witness(cold.ledger.world()[1],f.child(cold),ref),witness)
                self.assertTrue(cold.verify()['valid'])
            finally:cold.close()
