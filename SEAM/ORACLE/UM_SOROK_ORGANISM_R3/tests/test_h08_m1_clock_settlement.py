"""Both existing external notice clock paths must settle finite institutions."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.institutional_reproduction import finite_hall_state
import test_h08_m2_recurrent_institution as m2
import test_h05_m2_institutional_practice as hall

class ExternalNoticeClock(unittest.TestCase):
    def arm(self,kind):
        with tempfile.TemporaryDirectory() as d:
            f=m2.RecurrentInstitution();rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                f.setup_life(rt,3);f.sign(rt,'teacher');f.sign(rt,'boarder')
                expiry=finite_hall_state(f.w(rt))['active']['effective_until']+1
                rt.background(expiry-1-f.w(rt)['clock'],[])
                before=deepcopy(rt.ledger.actors());self.assertEqual(f.w(rt)['sites']['hall']['access'],'public')
                if kind=='fixture':rt.cue(kind='ordinary_notice',location='home')
                else:
                    p={'offer_id':'H08-clock','at_world_clock':expiry-1,'location':'home',
                       'kind':'offered_external_occurrence_sign','tags':['world_notice'],
                       'description':'A local sign.','required_actor_locations':{}}
                    r=rt.offer_contingent_world_notice(p);self.assertEqual(r['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                    n=rt.verify()['events'];self.assertEqual(rt.offer_contingent_world_notice(p)['status'],'ALREADY_ADMITTED_IN_THIS_WORLD');self.assertEqual(rt.verify()['events'],n)
                w=f.w(rt);self.assertEqual(w['clock'],expiry);self.assertIsNone(finite_hall_state(w)['active'])
                self.assertEqual(w['sites']['hall']['access'],'controlled','external notice failed to settle institution')
                self.assertEqual(before,rt.ledger.actors())
                self.assertEqual(f.act(rt,'other','MOVE',object_ref='hall'),'BLOCKED');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_fixture_cue_expiry(self):self.arm('fixture')
    def test_contingent_notice_expiry_and_replay(self):self.arm('contingent')
