"""Released time supports optional independently sourced solo cultural activity."""
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from test_h42_m2_dependent_care import fixture,do,offer,semantic

class ReleasedCareTime(unittest.TestCase):
    def test_optional_activity_only_when_actual_care_releases_time(self):
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('supported','reverse','no_provider','no_choice','not_substitutable'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=semantic({}))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery']['duration']=20
                    if mode!='not_substitutable':w['dependent_care_programs']['nursery']['supplemental_guardian_care']={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]}
                    for a in p:
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4),('mother','QUALIFIED_ROUTINE_PRACTICE',4)]:
                        sr=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'particular qualified ordinary course'})
                        q={'kind':kind,'actor':a,'location':'workshop','source_ref':sr['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                        else:q.update(operation='SING',mode='SOLO_COMPONENT_PRACTICE',contingent_on_guardian_release=True)
                        if (mode=='no_provider' and a=='neighbor') or (mode=='no_choice' and kind=='QUALIFIED_ROUTINE_PRACTICE'):continue
                        rows.append(q)
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1]
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    if mode in ('supported','reverse'):
                        q=alloc['guardian_release_time_uses'][0];self.assertEqual((q['gross_released_hours'],q['explicit_course_hours'],q['unused_released_hours']),(8.,8.,0.));self.assertEqual(alloc['supported_practice_doses'][0]['supported_hours'],8.);self.assertEqual(w['historical_periods'][-1]['guardian_release_time_use_refs'],[q['id']])
                        results[mode]=q
                    else:self.assertFalse(alloc.get('guardian_release_time_uses'));self.assertFalse(alloc['supported_practice_doses'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['supported'],results['reverse'])
