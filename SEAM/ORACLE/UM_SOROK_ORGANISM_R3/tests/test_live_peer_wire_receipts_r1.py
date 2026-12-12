"""Actual continuing native life, exact wire reconstruction, durable byte accounting."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.live_psychological_llm import ExplicitLiveTurnProvider,expand_live_wire_request
from um_sorok_organism.wire_economy import summarize_owner_wire_receipts
from live_turn_port_r38 import LiveTurnSession
from test_inference_handoffs_r1 import SONNET,DEEP,reply,body,opts


class PeerWireReceiptCourt(unittest.TestCase):
    def test_cold_continuing_native_course(self):
        with TemporaryDirectory() as d:
            root=Path(d);states=[]
            for original in (SONNET,DEEP):
                sizes=[]
                for enabled in (False,True):
                    folder=root/f'{original.family}-{enabled}';folder.mkdir()
                    db=folder/'life.sqlite';custody=folder/'attempts.sqlite'
                    rt=ConstitutiveRuntime(str(db));actors=[adult(a,a) for a in ('a','b','c')]
                    # Fictional continuing projects enter via the existing native
                    # initializer, not an invented set of wire alternatives.
                    for a in actors:
                        a['projects']=[{'id':f'rest-{i}','object':f'rest course {i}',
                            'means':['REST'],'priority':.4+i/100,'status':'active'} for i in range(18)]
                    rt.ledger.initialize(blank_world(),actors)
                    rt.cue('a',tags=['private-b-sentinel'],private_to='b',lasting_ticks=20)
                    prof=replace(original,live_situated_reuse=enabled);requests=[];wires=[]
                    def mock(wire):
                        native=expand_live_wire_request(body(wire));requests.append(native);wires.append(wire)
                        return reply(prof,{'policies':{native['principal']:{'actions':[{'action':'REST'}],
                                      'formation':{'base':'NONE','rules':[]}}}})
                    provider=ExplicitLiveTurnProvider(**opts(prof),sourcefree_live_attested=True,
                        transport=mock,compact_exact_packet=True,compact_structured_packet=True)
                    for i in range(2):
                        session=LiveTurnSession(rt,provider,custody,sourcefree_attested=True)
                        try:
                            session.continue_independent();self.assertTrue(rt.verify()['valid'])
                            self.assertEqual(session.custody.receipts()[-1]['outcome'],'ACTUAL_TURN_COMMITTED')
                        finally:session.close();rt.close()
                        rt=ConstitutiveRuntime(str(db))
                    session=LiveTurnSession(rt,provider,custody,sourcefree_attested=True)
                    try:
                        rows=session.custody.receipts();metrics=provider.usage_snapshot()['receipts']
                        self.assertEqual(len(rows),len(requests));self.assertEqual(len(rows),2)
                        for row,metric,wire in zip(rows,metrics,wires):
                            tr=row['transport_receipt'];packet=body(wire);a=tr['wire_attribution']
                            self.assertEqual(tr['request_bytes'],len(canonical(wire).encode()))
                            self.assertEqual(sum(a['nested_value_sections']['peer_tips'].values()),
                                len(canonical(packet['peer_tips']).encode()))
                            if 'peer_situated_rosters' in packet:
                                self.assertEqual(tr['peer_situated_reference_count'],metric['peer_situated_reference_count'])
                                self.assertEqual(tr['peer_situated_bank_bytes'],len(canonical(packet['peer_situated_rosters']).encode()))
                                self.assertEqual(sum(a['nested_value_sections']['peer_situated_rosters'].values()),tr['peer_situated_bank_bytes'])
                        report=summarize_owner_wire_receipts([],rows)
                        group=report['groups']['live/OWNER_RETURNED']['wire']['groups']['live_conditional_turn/NOT_APPLICABLE/MOCK']
                        self.assertEqual(group['attempts'],2)
                        self.assertNotIn('private-b-sentinel',canonical(report))
                        sizes.append(group['attempted_body_bytes'])
                        if enabled:self.assertTrue(any(r['transport_receipt'].get('peer_situated_reference_count',0)>0 for r in rows))
                        states.append((requests,rt.ledger.actors(),rt.ledger.world(),rt.ledger.events()))
                    finally:session.close();rt.close()
                self.assertLess(sizes[1],sizes[0]);print(original.family,'actual native two-turn full request bytes',sizes)
            self.assertTrue(all(s==states[0] for s in states))
