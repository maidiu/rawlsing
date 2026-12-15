"""Existing raw guard and complete exact wire accounting, no remote calls."""
import unittest
from unittest.mock import patch
from um_sorok_organism.types import canonical,digest,copy
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider
from test_inference_handoffs_r1 import SONNET,DEEP,opts,reply


class ActorWireInspectionCourt(unittest.TestCase):
    def test_same_compiler_actual_dispatch_and_guard(self):
        form={'id':'f','content':'retained historically formed orientation '*1000}
        packet={'actor':{'id':'a'},'actor_forms':{'f':form},
                'selected_constitution':{'recruited':[form],'currents':[{'form':'f','detail':'particular current '*600}]},
                'historical_psychodynamic_context':{'after_world_before_formation':{'currents':[{'form':'f','detail':'particular current '*600}]}}}
        original=copy(packet)
        for profile in (SONNET,DEEP):
            sent=[]
            def transport(wire):
                sent.append(wire);return reply(profile,{'task':'development','candidates':[]})
            provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport,
                compact_exact_packet=True,compact_structured_packet=True)
            before=provider.usage_snapshot()
            report=provider.inspect_actor_wire('development',packet,diagnostic_max_source_bytes=200000)
            self.assertEqual(before,provider.usage_snapshot());self.assertEqual(sent,[])
            self.assertEqual(packet,original)
            self.assertEqual(report['raw_operational_guard'],'WITHIN_RAW_BOUND_ONLY')
            self.assertEqual(report['transport_attempts'],0)
            self.assertNotIn(form['content'],canonical(report))
            self.assertEqual(provider.propose('development',packet),{'task':'development','candidates':[]})
            self.assertEqual(len(sent),1);self.assertEqual(report['exact_wire_sha256'],digest(sent[0]))
            self.assertEqual(report['wire_attribution'],provider.usage_snapshot()['receipts'][-1]['wire_attribution'])
            large=copy(packet);large['actor_forms']['f']['content']+='new historical content '*5000
            large['selected_constitution']['recruited']=[large['actor_forms']['f']]
            before=provider.usage_snapshot()
            with self.assertRaisesRegex(ValueError,'ACTOR_WIRE_DIAGNOSTIC_SOURCE_LIMIT'):
                provider.inspect_actor_wire('development',large,diagnostic_max_source_bytes=128000)
            report=provider.inspect_actor_wire('development',large,diagnostic_max_source_bytes=512*1024)
            self.assertEqual(report['raw_operational_guard'],'REFUSED')
            self.assertEqual(before,provider.usage_snapshot())
            with self.assertRaisesRegex(ValueError,'REMOTE_MODEL_SOURCE_PACKET_TOO_LARGE'):
                provider.propose('development',large)
            self.assertEqual(len(sent),1)
            receipt=provider.usage_snapshot()['receipts'][-1]
            self.assertEqual(receipt['attempts'],0);self.assertIsNone(receipt['request_bytes'])

    def test_no_dispatch_or_diagnostic_bound_override(self):
        p=ExplicitJSONLLMProvider(**opts(DEEP),transport=lambda _:self.fail('dispatch'))
        with patch.object(p,'_compile_actor_wire',side_effect=AssertionError('compiled')):
            for bad in (True,0,512*1024+1,None):
                with self.assertRaisesRegex(ValueError,'ACTOR_WIRE_DIAGNOSTIC_BOUND'):
                    p.inspect_actor_wire('development',{},diagnostic_max_source_bytes=bad)
            with self.assertRaisesRegex(ValueError,'ACTOR_WIRE_DIAGNOSTIC_INPUT'):
                p.inspect_actor_wire('unknown',{},diagnostic_max_source_bytes=1000)
            with self.assertRaisesRegex(ValueError,'REMOTE_MODEL_SOURCE_PACKET_TOO_LARGE'):
                p.propose('development',{'large':'x'*128000})
        self.assertEqual(p.usage_snapshot()['receipts'][-1]['attempts'],0)
