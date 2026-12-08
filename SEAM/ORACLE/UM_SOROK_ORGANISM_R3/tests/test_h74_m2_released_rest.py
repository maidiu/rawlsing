"""Actual acquired rest becomes available through supported delegated care."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from um_sorok_organism.routine_sources import acquired_routine_processes,REST_RECOVERY_KIND
from test_h42_m2_dependent_care import fixture,do,offer
from test_h10_m2_historical_recovery import HistoricalRecovery

class ReleasedRest(unittest.TestCase):
    def test_actual_acquired_rest_then_later_care(self):
        with tempfile.TemporaryDirectory() as d:
            for support in (True,False):
                db=Path(d)/str(support);r=HistoricalRecovery().runtime(db)
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=40,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    for a in p:
                        if a['id']=='mother':a['projects'] += [{'id':'recovery','object':'ordinary bodily recovery','means':['REST'],'status':'active'},{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual(r.step('mother')['attempt'],'REST')
                    rests=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']==REST_RECOVERY_KIND];self.assertEqual(len(rests),1)
                    for _ in range(4):self.assertEqual(do(r,'mother','WORK')['status'],'PERFORMED')
                    start=r.ledger.world()[1]['clock'];self.assertLess(r.ledger.actor('mother')[1]['body']['rest'],.125);rows=[]
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+20,'max_hours_per_active_day':h,'description':'qualified continuing care'})
                        q={'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if a=='mother' or support:rows.append(q)
                    rows.append({**rests[0],'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
                    before=r.ledger.world()[1];r.background(18,rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];self.assertEqual(w['public_history'],before['public_history'])
                    self.assertEqual(bool(release_time_use_history(w)),support);self.assertEqual(bool(alloc.get('rest_recovery_periods')),support)
                    if support:
                        e=alloc['rest_recovery_periods'][0];self.assertEqual(e['actual_rest_recovery_model'],.108);self.assertGreaterEqual(r.ledger.actor('mother')[1]['body']['rest'],.125)
                        bad=deepcopy(w);bad['historical_time_allocations'][-1]['rest_recovery_periods'][0]['actual_rest_recovery_model']=.9
                        with self.assertRaisesRegex(ValueError,'ACTUAL_RECOVERY'):release_time_use_history(bad)
                    else:self.assertLess(r.ledger.actor('mother')[1]['body']['rest'],.125)
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=HistoricalRecovery().runtime(db)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    if support:self.assertEqual(do(r,'mother','CARE','nadia')['status'],'PERFORMED')
                    else:
                        with self.assertRaisesRegex(ValueError,'FATIGUE'):do(r,'mother','CARE','nadia')
                        self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
