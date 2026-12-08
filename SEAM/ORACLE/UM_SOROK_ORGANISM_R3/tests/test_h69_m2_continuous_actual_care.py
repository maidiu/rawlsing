"""Recent bodily care survives lawful continuous grant succession, not a gap."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import active_grant
from um_sorok_organism.ordinary_mobility import SUPERVISION_POLICY,departure_release,route_available
from test_h42_m2_dependent_care import fixture,offer,do,semantic

class ContinuingCareRelease(unittest.TestCase):
    def test_actual_care_not_erased_by_renewal_nor_transferred_across_gap(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('renew','end_then_new'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=semantic({}))
                try:
                    w,p=fixture();w['dependent_mobility_authorities']['nadia'].update(caregivers=['mother'],supervised_departure={'policy':SUPERVISION_POLICY,'max_care_age_beats':12});w['dependent_care_programs']['nursery'].update(duration=8,renewal_window=4)
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o);g=active_grant(r.ledger.world()[1],'neighbor','nadia');do(r,'neighbor','CARE','nadia');care=r.ledger.world()[1]['social_reproductive_labor'][-1]['id'];r.background(g['end_clock']-3-r.ledger.world()[1]['clock'],[])
                    if mode=='end_then_new':self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=g['id'])['status'],'PERFORMED')
                    _,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED');w=r.ledger.world()[1];current=active_grant(w,'neighbor','nadia');self.assertNotEqual(current['id'],g['id'])
                    release=departure_release(w,r.ledger.actors(),'mother','home')
                    if mode=='renew':
                        self.assertEqual((release[0]['care_ref'],release[0]['grant_ref']),(care,current['id']));self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');w=r.ledger.world()[1];self.assertEqual(w['ordinary_mobility_history'][-1]['care_release'],release);self.assertTrue(route_available(w,'home','workshop','ACTOR')[0]);self.assertEqual(len(w['social_reproductive_labor']),1)
                        bad=deepcopy(w);bad['social_reproductive_labor']=[]
                        with self.assertRaisesRegex(ValueError,'CARE_RELEASE_ACTUAL_CARE_DIVERGENCE'):route_available(bad,'home','workshop','ACTOR')
                    else:
                        self.assertIsNone(release);self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
