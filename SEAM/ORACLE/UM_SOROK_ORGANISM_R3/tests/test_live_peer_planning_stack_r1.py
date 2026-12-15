"""Reuse actual pre-event compositions only on the native principal plan stack."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from um_sorok_organism import runtime as runtime_module
import live_turn_port_r38 as live
from live_turn_port_r38 import OneTurnPolicy,LiveTurnSession
from test_live_peer_current_read_r1 import setup


class PeerPlanningStackCourt(unittest.TestCase):
    def test_actual_same_stack_reuse(self):
        with TemporaryDirectory() as d:
            root=Path(d);states=[];counts=[]
            for enabled in (False,True):
                rt=setup(root/f'life{enabled}.sqlite');requests=[]
                class Provider:
                    def call(self,request):
                        requests.append(request)
                        return {'policies':{request['principal']:{'actions':[{'action':'REST'}],
                            'formation':{'base':'NONE','rules':[]}}}}
                session=LiveTurnSession(rt,Provider(),root/f'owner{enabled}.sqlite',sourcefree_attested=True)
                hook=OneTurnPolicy._owner_current_peer_read if enabled else None
                try:
                    with patch.object(OneTurnPolicy,'_owner_current_peer_read',hook), \
                        patch.object(runtime_module,'compose',wraps=runtime_module.compose) as native, \
                        patch.object(live,'compose',wraps=live.compose) as extra:
                        for i in range(2):session.continue_independent()
                    counts.append((native.call_count,extra.call_count))
                    self.assertTrue(rt.verify()['valid']);self.assertEqual(len(requests),2)
                    states.append((requests,rt.ledger.actors(),rt.ledger.world(),rt.ledger.events()))
                finally:session.close();rt.close()
            self.assertEqual(states[0],states[1]);self.assertEqual(counts[0][0],counts[1][0])
            self.assertGreater(counts[0][1],0);self.assertEqual(counts[1][1],0)
            print('native/duplicate peer compositions',counts)

    def test_scope_released_even_on_provider_failure(self):
        with TemporaryDirectory() as d:
            root=Path(d);rt=setup(root/'life.sqlite');seen=[]
            class Failing:
                def call(self,request):raise RuntimeError('CONTROLLED_TRANSPORT_REFUSAL')
            session=LiveTurnSession(rt,Failing(),root/'owner.sqlite',sourcefree_attested=True)
            original=OneTurnPolicy.peer_tips
            def observe(policy,*args):
                self.assertIsNotNone(policy._current_native_read)
                seen.append((policy,policy._current_native_read[2]))
                return original(policy,*args)
            try:
                before=rt.verify()
                with patch.object(OneTurnPolicy,'peer_tips',observe):
                    with self.assertRaisesRegex(RuntimeError,'CONTROLLED_TRANSPORT_REFUSAL'):
                        session.continue_independent()
                self.assertEqual(len(seen),1);self.assertIsNone(seen[0][0]._current_native_read)
                with self.assertRaisesRegex(ValueError,"LIVE_PEER_PROJECTION_NOT_CURRENT"):
                    seen[0][1]("b")
                self.assertEqual(rt.verify(),before)
                self.assertIn('HELD',session.custody.receipts()[-1]['outcome'])
            finally:session.close();rt.close()
