"""Separate pre/post current rosters, never a phase or psychological merge."""
import unittest
from um_sorok_organism.types import canonical,copy
from um_sorok_organism.inference_handoffs import compile_development_current_rosters,expand_development_current_rosters
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from test_inference_handoffs_r1 import SONNET,DEEP,opts,reply,body,system


class DevelopmentCurrentWireCourt(unittest.TestCase):
    def packet(self):
        def currents(orientation):
            rows=[{'kind':'LIVED_AFFECT_CURRENT','ref':f'form-{i}',
                   'grade':'SOURCEFREE_RESEARCH_PROVISIONAL','orientation':orientation,
                   'directly_recruited':True,'not_public_self_knowledge':True,
                   'relation_object':None,'depth':i%3} for i in range(22)]
            rows.insert(1,{'kind':'DISTINCT_OPAQUE_CURRENT','detail':'not shared'})
            return rows
        after=currents('APPROACH');before=currents('WITHHOLD')
        return {'actor':{'id':'a'},'actor_forms':{},'selected_constitution':{'currents':after},
                'historical_psychodynamic_context':{'before_objective_transition':{'currents':before},
                    'after_world_before_formation':{'currents':copy(after)}}}

    def test_exact_two_phase_and_tamper(self):
        p=self.packet();original=copy(p);encoded,banks,n=compile_development_current_rosters(p)
        self.assertEqual(n,44);self.assertEqual(p,original)
        self.assertEqual(expand_development_current_rosters(encoded,banks),p)
        paths=list(banks);bad=copy(banks);bad[paths[0]],bad[paths[1]]=bad[paths[1]],bad[paths[0]]
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_DIGEST'):
            expand_development_current_rosters(encoded,bad)
        bad=copy(encoded);bad['actor']['id']='foreign'
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_DIGEST'):
            expand_development_current_rosters(bad,banks)
        bad=copy(encoded);bad['selected_constitution']['currents']['rows'][0][1]['kind']='MEDIATOR'
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_ROW'):
            expand_development_current_rosters(bad,banks)
        bad=copy(encoded);bad['selected_constitution']['currents']['rows'][0][0]=True
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_ROW'):
            expand_development_current_rosters(bad,banks)
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_PATH'):
            expand_development_current_rosters(encoded,{'peer_tips':banks[paths[0]]})
        with self.assertRaisesRegex(ValueError,'DEVELOPMENT_CURRENT_PHASE'):
            expand_actor_wire_request({'task':'actor_attempt','actor_source_packet':encoded,'development_current_rosters':banks})

    def test_actual_full_compiler_with_aliases_and_guard(self):
        p=self.packet();sizes=[]
        for profile in (SONNET,DEEP):
            sizes=[]
            for enabled in (False,True):
                seen=[]
                def transport(w):
                    b=body(w);self.assertEqual(expand_actor_wire_request(b),{'task':'development','actor_source_packet':p})
                    seen.append(w);return reply(profile,{'task':'development','candidates':[]})
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport,compact_exact_packet=True,compact_structured_packet=enabled)
                report=provider.inspect_actor_wire('development',p,diagnostic_max_source_bytes=128000)
                self.assertEqual(provider.propose('development',p),{'task':'development','candidates':[]})
                self.assertEqual(len(seen),1)
                receipt=provider.usage_snapshot()['receipts'][-1];sizes.append(receipt['request_bytes'])
                self.assertEqual(report['wire_attribution'],receipt['wire_attribution'])
                if enabled:
                    self.assertEqual(receipt['development_current_reference_count'],44)
                    self.assertIn('EXACT DEVELOPMENT CURRENT ROSTERS',system(seen[0]))
                    self.assertIn('same_call_exact_aliases',body(seen[0]))
                    self.assertIn('development_current_rosters',body(seen[0]))
            self.assertLess(sizes[1],sizes[0])

    def test_legacy_structured_consumer_retains_two_transform_abi(self):
        import json
        from um_sorok_organism.live_psychological_llm import _expand_exact_aliases,_expand_structured_fields
        p=self.packet();seen=[]
        def legacy_transport(wire):
            b=json.loads(wire['messages'][1]['content']);task=b['task']
            self.assertNotIn('development_current_rosters',b)
            packet=_expand_exact_aliases(task,b['actor_source_packet'],b.get('same_call_exact_aliases',{}))
            packet=_expand_structured_fields(task,packet,b.get('reconstructed_fields',{}))
            self.assertEqual(canonical(packet),canonical(p));seen.append(task)
            return {'choices':[{'message':{'content':canonical({'task':task,'candidates':[]})}}]}
        provider=ExplicitJSONLLMProvider(endpoint='https://example.invalid/chat/completions',
            model='legacy-fixture',api_key='not-a-key',allow_private_actor_data=True,
            transport=legacy_transport,compact_exact_packet=True,compact_structured_packet=True,
            metrics_capacity=1)
        self.assertEqual(provider.propose('development',p),{'task':'development','candidates':[]})
        self.assertEqual(seen,['development'])
