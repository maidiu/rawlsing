"""Actual care, not just a grant, can materially release another's mobility."""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import SUPERVISION_POLICY,departure_release,route_available
from um_sorok_organism.dependent_care import active_grant
from test_h42_m2_dependent_care import fixture,do,offer,semantic

class ActualCareDeparture(unittest.TestCase):
    def test_actual_care_releases_guardian_and_preserves_independent_action(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();w['dependent_mobility_authorities']['nadia']['caregivers']=['mother'];w['dependent_mobility_authorities']['nadia']['supervised_departure']={'policy':SUPERVISION_POLICY,'max_care_age_beats':4}
                w['dependent_care_programs']['nursery']['duration']=20;w['sites']['hall']['access']='public';r.ledger.initialize(w,p)
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'BLOCKED')
                x,o=offer(r);self.assertEqual(x['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];grant=active_grant(w,'neighbor','nadia');care=w['social_reproductive_labor'][-1]['id']
                self.assertEqual(departure_release(w,r.ledger.actors(),'mother','home')[0]['care_ref'],care)
                bad=deepcopy(w);bad['social_reproductive_labor']=[];self.assertIsNone(departure_release(bad,r.ledger.actors(),'mother','home'))
                bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('social_reproductive_labor_ref')!=care];self.assertIsNone(departure_release(bad,r.ledger.actors(),'mother','home'))
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');w=r.ledger.world()[1];basis=w['ordinary_mobility_history'][-1]['care_release'][0];self.assertEqual((basis['care_ref'],basis['grant_ref']),(care,grant['id']))
                self.assertEqual(do(r,'mother','MOVE',obj='hall')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','MOVE',obj='home')['status'],'BLOCKED')
                self.assertEqual(do(r,'father','WORK')['status'],'PERFORMED')
                bad=deepcopy(r.ledger.world()[1]);bad['social_reproductive_labor']=[]
                with self.assertRaisesRegex(ValueError,'CARE_RELEASE_ACTUAL_CARE_DIVERGENCE'):route_available(bad,'home','hall','ACTOR')
                self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'workshop');self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_expired_recent_care_does_not_release_and_can_be_renewed(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();w['dependent_mobility_authorities']['nadia'].update(caregivers=['mother'],supervised_departure={'policy':SUPERVISION_POLICY,'max_care_age_beats':2});w['dependent_care_programs']['nursery']['duration']=20
                r.ledger.initialize(w,p);self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');r.background(2,[])
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
