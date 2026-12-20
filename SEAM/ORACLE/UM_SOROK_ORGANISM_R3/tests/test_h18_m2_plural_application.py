"""Objective particular course applications survive changed contributors."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.ordinary_life import resolve_plural_practice_application
import test_h12_m2_distributed_practice as fixture

class PluralApplication(unittest.TestCase):
    def test_separate_historical_applications_and_severed_binding(self):
        with tempfile.TemporaryDirectory() as d:
            rt=fixture.DistributedPractice().runtime(Path(d)/'db')
            try:
                fixture.DistributedPractice().establish(rt)
                def period():
                    rows=[{**x,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for x in acquired_routine_processes(rt.ledger.world()[1])]
                    return rt.background(1,rows)['period']
                p1=period();w=rt.ledger.world()[1];old=next(x for x in p1['processes'] if x['actor']=='nadia' and x['coactivity_group']==['a','b','nadia']);other=next(x for x in p1['processes'] if x['actor']=='nadia' and x['coactivity_group']==['c','d','nadia'])
                a=resolve_plural_practice_application(w,p1['id'],old['source_ref']);b=resolve_plural_practice_application(w,p1['id'],other['source_ref']);self.assertNotEqual(a['group_ref'],b['group_ref']);self.assertEqual(a['roster'],['a','b','nadia']);self.assertEqual(a['own_supported_hours'],4.)
                self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED');p2=period();w=rt.ledger.world()[1]
                self.assertIsNone(resolve_plural_practice_application(w,p2['id'],old['source_ref']));self.assertEqual(resolve_plural_practice_application(w,p1['id'],old['source_ref']),a)
                self.assertEqual(resolve_plural_practice_application(w,p2['id'],other['source_ref'])['roster'],b['roster'])
                for mode in ('anchor','claim','dose','member'):
                    bad=deepcopy(w);p=next(q for q in bad['historical_periods'] if q['id']==p1['id']);alloc=next(q for q in bad['historical_time_allocations'] if q['id']==p['qualified_material_time_allocation_ref'])
                    if mode=='anchor':bad['routine_source_registry'][old['source_ref']]['basis_event_refs'][0]='forged'
                    elif mode=='claim':alloc['simultaneous_body_reserve_claims']=[c for c in alloc['simultaneous_body_reserve_claims'] if c['source_ref']!=old['source_ref']]
                    elif mode=='dose':p['supported_practice_doses'][0]['supported_hours']+=1
                    else:next(q for q in p['processes'] if q['source_ref']==old['source_ref'])['matched_group_source_refs']=[]
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PLURAL_APPLICATION_'):resolve_plural_practice_application(bad,p1['id'],old['source_ref'])
                    self.assertEqual(bad,before)
                self.assertTrue(rt.verify()['valid']);self.assertEqual(rt.ledger.world()[1],w)
            finally:rt.close()

if __name__=='__main__':unittest.main()
