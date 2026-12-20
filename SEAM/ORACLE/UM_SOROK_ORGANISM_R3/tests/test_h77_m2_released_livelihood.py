"""Released care time can enter independently settled livelihood work."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,history
from um_sorok_organism.care_compensation import POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer,semantic

class ReleasedLivelihood(unittest.TestCase):
    def test_actual_release_and_shared_cash_not_guaranteed_wage(self):
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','reverse','no_care','no_choice'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=semantic({}))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]},care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.5,'per_supported_hour':.25});w['accounts']['workshop_steward']=.5
                    for a in p:
                        if a['id']=='mother':a['projects'].append({'id':'work','object':'livelihood','means':['WORK'],'status':'active'})
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4),('mother','QUALIFIED_WAGE_LABOR',4)]:
                        src=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified continuing course'})
                        q={'kind':kind,'actor':a,'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                        else:q['contingent_on_guardian_release']=True
                        if (mode=='no_care' and a=='neighbor') or (mode=='no_choice' and kind=='QUALIFIED_WAGE_LABOR'):continue
                        rows.append(q)
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.);self.assertEqual(sum(w['accounts'].values()),sum(before['accounts'].values()))
                    uses=release_time_use_history(w)
                    if mode in ('both','reverse'):
                        u=next(iter(uses.values()));v=w['wage_labor_periods'][-1];q=next(c['care_compensation'] for c in w['reproductive_labor_periods'] if c['giver']=='neighbor')
                        self.assertEqual((u['explicit_course_hours'],v['modeled_labor_hours']),(8.,8.));self.assertEqual(q['simultaneous_claim_count'],2);self.assertGreater(v['actual_paid_model'],0.);self.assertLess(v['actual_paid_model'],v['wage_due_sourcefree_model']);self.assertAlmostEqual(q['paid']+v['actual_paid_model'],.5)
                        bad=deepcopy(w);bad['wage_labor_periods'][-1]['modeled_labor_hours']=99.
                        with self.assertRaisesRegex(ValueError,'ACTUAL_WAGE'):release_time_use_history(bad)
                        results[mode]=(u,w['accounts'],v['actual_paid_model'],q['paid'])
                    else:self.assertFalse(uses);self.assertFalse(w.get('wage_labor_periods'))
                    history(w);self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['both'],results['reverse'])
