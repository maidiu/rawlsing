"""Simultaneous wage and reproductive labor claims share finite institutional money."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.care_compensation import POLICY
from um_sorok_organism.dependent_care import history
from test_h42_m2_dependent_care import fixture,offer,do,semantic,registered
from test_h37_m2_food_production_household import wage_source

class CareLivelihoodPool(unittest.TestCase):
    def test_shared_pool_and_actual_supported_hours(self):
        with tempfile.TemporaryDirectory() as d:
            results=[]
            for reverse in (False,True):
                r=ConstitutiveRuntime(str(Path(d)/str(reverse)),semantic=semantic({}))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.5,'per_supported_hour':.25});w['accounts']['workshop_steward']=.5
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    start=r.ledger.world()[1]['clock'];care=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia');work=wage_source(r,'father',start,start+20,8)
                    before=r.ledger.world()[1];rows=[care,work];r.background(2,list(reversed(rows)) if reverse else rows);w=r.ledger.world()[1]
                    c=w['reproductive_labor_periods'][-1];q=c['care_compensation'];v=w['wage_labor_periods'][-1]
                    self.assertEqual((c['modeled_labor_hours'],q['due'],q['paid'],v['actual_paid_model']),(2.,.5,.25,.25));self.assertEqual(q['simultaneous_claim_count'],2)
                    self.assertEqual(w['accounts']['workshop_steward'],0.);self.assertEqual(sum(w['accounts'].values()),sum(before['accounts'].values()));self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(w['historical_periods'][-1]['care_compensation_period_refs'],[q['id']]);history(w)
                    bad=deepcopy(w);bad['wage_labor_periods'][-1]['actual_paid_model']=.5
                    with self.assertRaisesRegex(ValueError,'SHARED_ALLOCATION'):history(bad)
                    bad=deepcopy(w);bad['reproductive_labor_periods'][-1].pop('care_compensation')
                    with self.assertRaisesRegex(ValueError,'MISSING_PERIOD'):history(bad)
                    self.assertTrue(r.verify()['valid']);results.append((w['accounts'],q['paid'],v['actual_paid_model']))
                finally:r.close()
            self.assertEqual(results[0],results[1])
