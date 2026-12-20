"""Distinct optional restorative and cultural courses share one conserved release."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from um_sorok_organism.routine_sources import acquired_routine_processes,REST_RECOVERY_KIND
from test_h42_m2_dependent_care import fixture,do,offer
import test_h10_m2_historical_recovery as recovery_fixture

class PluralReleasedTime(unittest.TestCase):
    def test_rest_and_culture_share_finite_release_without_implicit_priority(self):
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','reverse','insufficient','rest_only'):
                r=recovery_fixture.HistoricalRecovery().runtime(Path(d)/mode)
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=40,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    for a in p:
                        if a['id']=='mother':a['projects'] += [{'id':'recovery','object':'ordinary bodily recovery','means':['REST'],'status':'active'},{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual(r.step('mother')['attempt'],'REST')
                    rests=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']==REST_RECOVERY_KIND];self.assertEqual(len(rests),1)
                    for _ in range(4):self.assertEqual(do(r,'mother','WORK')['status'],'PERFORMED')
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4 if mode=='insufficient' else 6),('mother','QUALIFIED_ROUTINE_PRACTICE',2)]:
                        src=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+20,'max_hours_per_active_day':h,'description':'qualified continuing course'})
                        q={'kind':kind,'actor':a,'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                        else:q.update(operation='SING',mode='SOLO_COMPONENT_PRACTICE',contingent_on_guardian_release=True)
                        if mode=='rest_only' and kind=='QUALIFIED_ROUTINE_PRACTICE':continue
                        rows.append(q)
                    rows.append({**rests[0],'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
                    before=r.ledger.world()[1];r.background(18,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    uses=release_time_use_history(w)
                    if mode in ('both','reverse'):
                        self.assertEqual(sorted(q['explicit_course_hours'] for q in uses.values()),[36.,72.]);self.assertTrue(all(q['gross_released_hours']==108. and q['total_explicit_course_hours']==108. and q['unused_released_hours']==0. and len(q['coallocated_course_claim_refs'])==2 for q in uses.values()))
                        self.assertEqual(alloc['rest_recovery_periods'][0]['actual_rest_recovery_model'],.108);self.assertEqual(alloc['supported_practice_doses'][0]['supported_hours'],36.)
                        results[mode]=(sorted(uses),r.ledger.actor('mother')[1]['body'])
                        bad=deepcopy(w);bad['historical_time_allocations'][-1]['guardian_release_time_uses'][0]['total_explicit_course_hours']=72.
                        with self.assertRaisesRegex(ValueError,'TIME_USE_DIVERGENCE'):release_time_use_history(bad)
                    elif mode=='rest_only':
                        self.assertEqual(len(uses),1);self.assertEqual(next(iter(uses.values()))['unused_released_hours'],36.);self.assertFalse(alloc['supported_practice_doses'])
                    else:
                        self.assertFalse(uses);self.assertFalse(alloc.get('rest_recovery_periods'));self.assertFalse(alloc['supported_practice_doses']);self.assertEqual(len([x for x in alloc['situationally_withheld_processes'] if x['reason']=='ACTUAL_GUARDIAN_RELEASE_INSUFFICIENT']),2)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['both'],results['reverse'])
