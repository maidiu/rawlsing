"""Actual supported delegated care conserves finite substitutable guardian effort."""
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from test_h42_m2_dependent_care import fixture,do,offer,semantic,registered

class SupplementalGuardianCare(unittest.TestCase):
    def test_actual_support_not_grant_alone_and_order_independence(self):
        with tempfile.TemporaryDirectory() as d:
            result={}
            for mode in ('supported','reverse','no_provider_process','not_substitutable'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=semantic({}))
                try:
                    w,p=fixture();program=w['dependent_care_programs']['nursery'];program['duration']=20
                    if mode!='not_substitutable':program['supplemental_guardian_care']={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]}
                    for a in p:
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    m=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','mother','workshop','nadia');n=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia');rows=[m] if mode=='no_provider_process' else [m,n]
                    before=r.ledger.world()[1];r.background(4,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];care={x['giver']:x for x in w['reproductive_labor_periods']}
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],1.)
                    if mode in ('supported','reverse'):
                        q=alloc['supplemental_guardian_care_releases'][0];self.assertEqual((q['reserved_guardian_hours'],q['released_guardian_hours_not_reallocated'],q['remaining_guardian_hours']),(4.,4.,0.));self.assertEqual(care['mother']['modeled_labor_hours'],0.);self.assertEqual(care['neighbor']['modeled_labor_hours'],4.);self.assertEqual(w['historical_periods'][-1]['supplemental_guardian_care_release_refs'],[q['id']]);self.assertEqual(care['mother']['supplemental_guardian_care_release_ref'],q['id'])
                    else:
                        self.assertNotIn('supplemental_guardian_care_releases',alloc);self.assertEqual(care['mother']['modeled_labor_hours'],4.)
                    result[mode]=(r.ledger.actor('mother')[1]['body']['rest'],r.ledger.actor('nadia')[1]['body']['comfort'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(result['supported'],result['reverse']);self.assertGreater(result['supported'][0],result['not_substitutable'][0]);self.assertEqual(result['supported'][1],result['no_provider_process'][1])

    def test_supported_dose_caps_release_not_nominal_provider_hours(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                for a in p:
                    if a['id']=='neighbor':a['body']['rest']=.08;a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                start=r.ledger.world()[1]['clock'];rows=[]
                for a in ('mother','neighbor'):
                    src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+20,'max_hours_per_active_day':16,'description':'substitutable care effort'})
                    rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':16.,'provisional_exposure_fraction':1.,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'})
                r.background(18,rows);w=r.ledger.world()[1];q=w['historical_time_allocations'][-1]['supplemental_guardian_care_releases'][0];care={x['giver']:x for x in w['reproductive_labor_periods']}
                self.assertGreater(q['released_guardian_hours_not_reallocated'],0.);self.assertLess(q['released_guardian_hours_not_reallocated'],288.);self.assertLessEqual(q['released_guardian_hours_not_reallocated'],care['neighbor']['modeled_labor_hours']);self.assertAlmostEqual(q['released_guardian_hours_not_reallocated']+q['remaining_guardian_hours'],288.);self.assertAlmostEqual(care['mother']['proposed_labor_hours'],q['remaining_guardian_hours'],places=3);self.assertTrue(r.verify()['valid'])
            finally:r.close()
