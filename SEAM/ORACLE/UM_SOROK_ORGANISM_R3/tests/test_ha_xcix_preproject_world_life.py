"""Native ordinary-life continuation and copied-world severance court."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import test_early_ordinary_practice_r66 as early
from um_sorok_organism.types import newborn, adult, blank_world
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import world_qualified_formation_view
from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness


class PreprojectWorldLife(unittest.TestCase):
    def test_actual_signal_ordinary_period_and_current_read(self):
        with TemporaryDirectory() as d:
            fixture=early.EarlyOrdinaryPractice()
            stage={'action':'SIGNAL'}
            rt=fixture.runtime(Path(d)/'world.db',stage)
            try:
                rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),adult('mother','Mother')])
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                source=fixture.source(rt,'SIGNAL',fixture.anchor(rt,'SIGNAL'),100)
                result=rt.background(100-fixture.child(rt)['age_days'],[source])['period']
                ref,=result['qualified_aggregate_practice_refs']
                a=fixture.child(rt);w=rt.ledger.world()[1];before=deepcopy(a)
                self.assertIsNotNone(settled_aggregate_practice_witness(w,a,ref))
                def read(world):
                    c=materialize(a,world)
                    self.assertEqual(a,before)
                    situated=compose(c,actor_access(a,world))
                    rows=[q for q in situated.candidate_actions if q['action']=='PRACTICE']
                    return c,rows
                c,rows=read(w)
                self.assertIn(ref,c.qualified_aggregate_practice_world_refs)
                self.assertTrue(any(ref in q.get('practical_aggregate_sources',[]) for q in rows))
                self.assertIn(ref,world_qualified_formation_view(w,a)['qualified_aggregate_practice_world_refs'])
                cut=deepcopy(w)
                cut['historical_time_allocations']=[q for q in cut['historical_time_allocations'] if q['id']!=result['qualified_material_time_allocation_ref']]
                self.assertIsNone(settled_aggregate_practice_witness(cut,a,ref))
                c,rows=read(cut)
                self.assertNotIn(ref,c.qualified_aggregate_practice_world_refs)
                self.assertNotIn(ref,[q['id'] for q in c.practice_exposures])
                self.assertFalse(any(ref in q.get('practical_aggregate_sources',[]) for q in rows))
                self.assertNotIn(ref,[q['id'] for q in world_qualified_formation_view(cut,a)['practice_exposures']])
                self.assertEqual(c.body,before['body'])
                self.assertEqual(fixture.child(rt),before)
                stage['action']='PRACTICE'
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()


if __name__=='__main__':unittest.main()
