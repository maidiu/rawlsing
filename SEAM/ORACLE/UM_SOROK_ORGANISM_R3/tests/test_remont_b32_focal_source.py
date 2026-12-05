"""B32: unrelated same-clock delivery cannot erase a personally accessible SAY."""
import sys,tempfile,unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,copy
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.storage import Conflict
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'NEIGHBORMULCH'))
from neighbor_runtime import NeighborEncounter


class FocalSource(unittest.TestCase):
    def arm(self,mode):
        seen=[];choose=False
        def policy(task,p):
            if task=='actor_attempt':
                if choose:seen.append(copy(p))
                opts=[o for o in p.get('focal_encounter_options',[])
                      if o.get('encounter_kind')=='DIRECTED_VISITOR_SPEECH']
                if choose and opts:return {'task':task,'action':'ORIENT','focal_encounter_id':opts[0]['attention_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'life.db');svc=ValidatingSemanticService(CallbackLLMProvider(policy))
            rt=ConstitutiveRuntime(path,semantic=svc)
            try:
                rt.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B')]);n=NeighborEncounter(rt,'human')
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},
                    'actor_conditions':{a:{'facing':'entrance','visual':True,'hearing':True,'light':'lit','sightline':'unobstructed','sound_path':'audible'} for a in ('a','b')}},request_id='geometry')
                n.configure_sourcefree_correspondence('channel','b','home',delay_ticks=1)
                mid=n.send_correspondence('request','channel','Unrelated message for B.')['message_ref']
                n.contribute('arrive','MOVE',destination='home')
                if mode=='before':self.assertEqual(n.settle_sourcefree_correspondence_delivery(mid),'DELIVERED')
                self.assertEqual(n.contribute('say','SAY',text='I heard your voice pause.',target_actor_ref='a')['status'],'PERFORMED')
                clock=rt.ledger.world()[1]['clock'];source=rt.ledger.latest_event()
                self.assertEqual(source['kind'],'NEIGHBOR_USER_CONTRIBUTION')
                ref=source['envelope']['payload']['user_event_ref']
                cues=lambda:[c for c in actor_access(rt.ledger.actor('a')[1],rt.ledger.world()[1]).cues if c.get('visitor_speech_addressed_to_recipient') is True]
                before=cues();self.assertTrue(before)
                if mode in ('after','tamper'):self.assertEqual(n.settle_sourcefree_correspondence_delivery(mid),'DELIVERED')
                self.assertEqual(rt.ledger.world()[1]['clock'],clock);self.assertEqual(cues(),before)
                if mode=='tamper':
                    self.assertEqual(rt.ledger.committed_neighbor_contribution_at_clock('w1',clock,ref),source)
                    self.assertIsNone(rt.ledger.committed_neighbor_contribution_at_clock('w1',clock,'wrong'))
                    self.assertIsNone(rt.ledger.committed_neighbor_contribution_at_clock('w1',clock+1,ref))
                    rt.ledger.conn.execute('UPDATE events SET payload=? WHERE eid=?',(source['envelope_bytes']+' ',source['id']))
                    with self.assertRaisesRegex(Conflict,'INVALID_COMMITTED_NEIGHBOR_SOURCE'):
                        rt.ledger.committed_neighbor_contribution_at_clock('w1',clock,ref)
                    rt.ledger.conn.execute('UPDATE events SET payload=? WHERE eid=?',(source['envelope_bytes'],source['id']))
                    self.assertTrue(rt.verify()['valid']);return
                if mode=='expired':rt.step('b',requested_action='WAIT')
                rt.close();rt=ConstitutiveRuntime(path,semantic=svc);choose=True
                who='b' if mode=='foreign' else 'a';result=rt.step(who)
                opts=[o for o in seen[-1].get('focal_encounter_options',[]) if o.get('encounter_kind')=='DIRECTED_VISITOR_SPEECH']
                if mode in ('expired','foreign'):
                    self.assertFalse(opts);self.assertEqual(result['attempt'],'WAIT')
                else:
                    self.assertEqual(len(opts),1);self.assertEqual(result['attempt'],'ORIENT')
                    self.assertEqual(opts[0]['source_ledger_ref'],source['id'])
                    self.assertEqual(opts[0]['source_user_event_ref'],ref)
                    self.assertEqual(opts[0]['outward_sign'],before[0])
                    evidence=rt.snapshot('a')['evidence_paths'][-1]['focal_encounter']
                    self.assertEqual(evidence['source_ledger_ref'],source['id'])
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_delivery_order(self):
        for mode in ('none','after','before'):
            with self.subTest(mode=mode):self.arm(mode)
    def test_no_cross_actor_or_clock_promotion(self):
        for mode in ('foreign','expired'):
            with self.subTest(mode=mode):self.arm(mode)
    def test_exact_row_refusal_and_restore(self):self.arm('tamper')

if __name__=='__main__':unittest.main()
