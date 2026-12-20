"""Current principal selection only; actual R38 owns every world transition."""
import unittest,os
from unittest.mock import patch
from dataclasses import replace
from um_sorok_organism.types import copy
from um_sorok_organism.inference_handoffs import expand_live_principal_selection
from um_sorok_organism.live_psychological_llm import ExplicitLiveTurnProvider,expand_live_wire_request
from modern_generation_port_r28 import ConditionalPolicy,subset
from test_inference_handoffs_r1 import SONNET,DEEP,opts,reply,body,system


class LivePrincipalCourt(unittest.TestCase):
    def test_exact_current_selection_and_peer_scope(self):
        p={"actor":{"id":"a"},"options":[{"action":"ORIENT"},{"action":"WAIT"}],
           "requesting_actor":None,"correspondence_attention_options":[
               {"actor":"a","operation":"ORIENT","message_ref":"m","route_ref":"r","attention_id":"x"}]}
        req={"principal":"a","principal_packet":p,"peer_tips":{"b":{}}}
        response={"principal_selection":{"selection":{"roster":"correspondence_attention_options","index":0}},
                  "principal_policy":{"formation":{"base":"NONE","rules":[]}},
                  "other_policies":[{"actor":"b","policy":{"actions":[{"action":"WAIT"}]}}]}
        lowered=expand_live_principal_selection(req,response)
        self.assertEqual(ConditionalPolicy(lowered["policies"]).propose("actor_attempt",p),
            {"task":"actor_attempt","action":"ORIENT","correspondence_attention_id":"x"})
        for bad in (
                {**response,"policies":{}},
                {**response,"other_policies":[{"actor":"visitor","policy":{}}]},
                {**response,"other_policies":[{"actor":"b","policy":{}},{"actor":"b","policy":{}}]},
                {**response,"principal_policy":{"actions":[{"action":"WAIT"}]}}):
            with self.assertRaises(ValueError):expand_live_principal_selection(req,bad)
        bad=copy(req);bad["principal_packet"]["correspondence_attention_options"].append({
            **p["correspondence_attention_options"][0],"attention_id":"y"})
        with self.assertRaises(ValueError):expand_live_principal_selection(bad,response)
        bad=copy(req);bad["principal_packet"]["requesting_actor"]="b"
        with self.assertRaises(ValueError):expand_live_principal_selection(bad,response)
        bad=copy(response);bad["principal_selection"]["selection"]["index"]=True
        with self.assertRaises(ValueError):expand_live_principal_selection(req,bad)

    def test_owner_wire_accounting_distinguishes_missing_and_held(self):
        from um_sorok_organism.wire_economy import wire_attribution,summarize_owner_wire_receipts
        from um_sorok_organism.types import canonical
        secret="PRIVATE-HISTORY-SENTINEL"
        wire={"messages":[{"role":"system","content":"instruction"},{"role":"user","content":canonical({"principal_packet":{"private_rehearsal_options":[secret]}})}]}
        a=wire_attribution(wire)
        tr={"task":"live_conditional_turn","transport":"MOCK","attempts":1,"request_bytes":a["request_body_bytes"],
            "wire_attribution":a,"live_response_abi":"CURRENT_PRINCIPAL_SELECTION_V1","live_semantic_response_bytes":20}
        report=summarize_owner_wire_receipts([],[
            {"outcome":"HELD_OWNER_OR_PROVIDER","transport_receipt":tr},
            {"outcome":"ACTUAL_TURN_COMMITTED"}])
        self.assertNotIn(secret,canonical(report))
        groups=report["groups"]
        self.assertEqual(groups["live/OWNER_RETURNED"]["missing_transport"],1)
        g=groups["live/HELD_OR_OTHER"]
        self.assertEqual(g["response_lowering"]["CURRENT_PRINCIPAL_SELECTION_V1"]["unpaired_lengths"],1)
        self.assertEqual(next(iter(g["wire"]["groups"].values()))["attempted_body_bytes"],a["request_body_bytes"])

    def test_actual_r38_lexical_and_reciprocal_care(self):
        try:
            import test_live_turn_r38 as r38
        except ImportError:
            if os.environ.get("IE_REQUIRE_R38")=="1":raise
            self.skipTest("Existing R38 court dependencies unavailable")
        from collections import Counter
        for profile in (SONNET,DEEP):
            profile=replace(profile,live_principal_scaffold=True,live_situated_reuse=True)
            counts=Counter()
            def transport(callback):
                def mock(wire):
                    request=expand_live_wire_request(body(wire))
                    native=callback(request);principal=request["principal"]
                    policy=native["policies"][principal];packet=request["principal_packet"]
                    # Retain dynamic rank and direct policy paths. Use compact
                    # ABI only for an actual uniquely resolved simple choice.
                    for rule in policy.get("actions",[]):
                        if set(rule)-{"action","pool","option_match","speech_intent"} or "option_match" not in rule:
                            break
                        pool=rule.get("pool","practical_options")
                        if pool not in ("practical_options","addressed_lexical_options","ensemble_options","possible_end_trials"):
                            break
                        rows=[i for i,q in enumerate(packet.get(pool,[]))
                              if q.get("operation")==rule["action"] and subset(q,rule["option_match"])]
                        if len(rows)!=1:continue
                        compact={"principal_selection":{"selection":{"roster":pool,"index":rows[0]},
                                    **({"speech_intent":rule["speech_intent"]} if "speech_intent" in rule else {})},
                                 "principal_policy":{k:v for k,v in policy.items() if k in ("formation","expression")},
                                 "other_policies":[{"actor":a,"policy":p} for a,p in native["policies"].items() if a!=principal]}
                        lowered=expand_live_principal_selection(request,compact)
                        self.assertEqual(ConditionalPolicy(lowered["policies"]).propose("actor_attempt",packet),
                            ConditionalPolicy(native["policies"]).propose("actor_attempt",packet))
                        self.assertIn("CURRENT PRINCIPAL SELECTION ABI",system(wire))
                        counts[rule["action"]]+=1
                        return reply(profile,compact)
                    return reply(profile,native)
                return ExplicitLiveTurnProvider(**{**opts(profile),"metrics_capacity":1},
                    sourcefree_live_attested=True,transport=mock,
                    compact_exact_packet=True,compact_structured_packet=True)
            suite=unittest.TestSuite([
                r38.OneResponseLiveCourt("test_actual_live_lexical_revaluation_cold_selection_and_no_user_replay"),
                r38.OneResponseLiveCourt("test_actual_developmental_care_and_independent_refusal_in_one_response")])
            from um_sorok_organism.wire_economy import summarize_owner_wire_receipts
            base_session=r38.LiveTurnSession
            court=self
            class AuditedSession(base_session):
                def close(self):
                    try:
                        rows=self.custody.receipts()
                        for row in rows:
                            tr=row.get("transport_receipt")
                            if tr is None:continue
                            court.assertEqual(len(tr["request_sha256"]),64)
                            court.assertEqual(tr["wire_attribution"]["request_body_bytes"],tr["request_bytes"])
                            if tr.get("live_response_abi"):
                                court.assertGreater(tr["live_semantic_response_bytes"],0)
                                court.assertGreater(tr["live_native_response_bytes"],0)
                                counts["durable_abi"]+=1
                        report=summarize_owner_wire_receipts([],rows)
                        court.assertEqual(sum(g["owner_rows"] for g in report["groups"].values()),len(rows))
                    finally:super().close()
            with patch.object(r38,"transport",transport),patch.object(r38,"LiveTurnSession",AuditedSession):
                result=unittest.TestResult();suite.run(result)
            self.assertGreater(counts["durable_abi"],0)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
            self.assertGreaterEqual(counts["SPEAK"],2)
            self.assertGreaterEqual(counts["CARE"],2)
            print("CURRENT_PRINCIPAL_SELECTION",profile.family,dict(counts))


if __name__=="__main__":unittest.main()
