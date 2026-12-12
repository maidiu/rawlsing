"""FH2 receiving: exact local source ABI, existing operational ceiling unchanged.
No private survey material, no provider calls, no substitute for actual FH2.
"""
import unittest
from copy import deepcopy
from um_sorok_organism.types import canonical,digest
from um_sorok_organism.live_psychological_llm import (
    compile_actor_source_envelope,expand_actor_source_envelope,ExplicitJSONLLMProvider)
from um_sorok_organism.inference_handoffs import _situated_pressures
from test_inference_handoffs_r1 import SONNET,DEEP,opts


def specimen(scale=3500):
    wider=[{"action":op,"basis":[ch*scale],
            "support_currents":[{"detail":ch*scale}],"opposed_currents":[],
            "psychodynamic_status":"QUALIFIED","not_issued_field":"original"}
            for op,ch in (("SIGNAL","a"),("REST","b"),("WAIT","c"))]
    for row in wider:
        row["practical_alternatives"]=[{"option_id":row["action"]+str(i),
            "recruitment_pressures":_situated_pressures(row)} for i in range(3)]
    issued=[deepcopy(wider[1]),deepcopy(wider[0])]
    issued[0].pop("not_issued_field")
    issued[0]["project_courses"]=[]
    issued[1]["practical_alternatives"]=issued[1]["practical_alternatives"][1:]
    return {"actor":{"id":"sourcefree-fh2"},"options":issued,
        "situated":{"candidate_actions":wider},
        "practical_options":[q for o in issued for q in o["practical_alternatives"]],
        "possible_end_trials":[]}


class FH2SourceReceiving(unittest.TestCase):
    def test_source_boundary_refuses_wire_grammar_and_expansion(self):
        from um_sorok_organism.live_psychological_llm import _expand_comparison_roster
        env=compile_actor_source_envelope(specimen(),diagnostic_max_source_bytes=512*1024)
        bad=deepcopy(env);bad["source"]["same_call_situated_rosters"]={}
        with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_GRAMMAR"):
            expand_actor_source_envelope(bad,diagnostic_max_source_bytes=512*1024)
        literal={"actor":"a","rehearsal_id":"r","memory_ref":"x","content":"z"*8192}
        variants=[{"literal":literal}]+[{"base_index":0,"rehearsal_id":"r"+str(i),
            "object_field":"relation_object","object":{"ref":"x"}} for i in range(30)]
        with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT"):
            _expand_comparison_roster({"actor":{"id":"a"}},{"ordered_comparison_rows":variants},max_bytes=128000)

    def test_exact_local_relay_and_context_preflight(self):
        from um_sorok_organism.live_psychological_llm import prepare_actor_source_relay,verify_actor_source_relay
        from um_sorok_organism.inference_lab import assess_compiled_context,BudgetStop
        p=specimen(3000)
        p["options"]=deepcopy(p["situated"]["candidate_actions"][:2])
        p["practical_options"]=[q for o in p["options"] for q in o["practical_alternatives"]]
        lock={"actor":p["actor"]["id"],"expanded_source_sha256":digest(p),
              "native_request_sha256":"a"*64,"checkpoint_sha256":"b"*64,"owner_head":"c"*40}
        r=prepare_actor_source_relay(p,**lock)
        self.assertGreater(r["expanded_source_bytes"],128000)
        self.assertLessEqual(r["complete_relay_carrier_bytes"],128000)
        self.assertEqual(verify_actor_source_relay(r["relay"],relay_sha256=r["relay_sha256"],**lock),p)
        self.assertEqual(r["transport_attempts"],0)
        self.assertEqual(r["model_context_qualification"],"UNMEASURED")
        with self.assertRaisesRegex(ValueError,"ACTOR_RELAY_BINDING"):
            verify_actor_source_relay(r["relay"],relay_sha256=r["relay_sha256"],**{**lock,"checkpoint_sha256":"d"*64})
        for profile in (SONNET,DEEP):
            w={"model":profile.model,"max_tokens":20,"messages":[{"role":"user","content":"sourcefree"}]}
            e={"model":profile.model,"endpoint_sha256":digest(profile.endpoint),"request_sha256":digest(w),
               "input_tokens":90,"grade":"EXACT_MODEL_INPUT_TOKENS","count_source":"sourcefree-mock"}
            args={"model":profile.model,"endpoint":profile.endpoint,"context_tokens":110,
                  "input_ceiling":100,"output_limit":20,"per_request_wire_limit":1000000,"completion_limit_field":"max_tokens"}
            self.assertEqual(assess_compiled_context(w,**args,evidence=e)["context_remaining_after_reservation"],0)
            with self.assertRaisesRegex(BudgetStop,"LAB_CONTEXT_WINDOW"):
                assess_compiled_context(w,**args,evidence={**e,"input_tokens":91})
        print("FH2_LOCAL_RELAY_RESOURCE",r["expanded_source_bytes"],r["complete_relay_carrier_bytes"],flush=True)

    def test_local_envelope_and_operational_refusal(self):
        packet=specimen();prior=deepcopy(packet)
        raw=len(canonical(packet).encode("utf-8"))
        self.assertGreater(raw,128000)
        bound=512*1024
        env=compile_actor_source_envelope(packet,diagnostic_max_source_bytes=bound)
        self.assertEqual(packet,prior)
        self.assertEqual(expand_actor_source_envelope(env,diagnostic_max_source_bytes=bound),packet)
        self.assertEqual(env["expanded_source_sha256"],digest(packet))
        self.assertLess(len(canonical(env).encode("utf-8")),raw)
        for k,v in (("actor","foreign"),("expanded_source_sha256","stale"),("abi","invented")):
            with self.subTest(k=k),self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE"):
                expand_actor_source_envelope({**deepcopy(env),k:v},diagnostic_max_source_bytes=bound)
        with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT"):
            compile_actor_source_envelope(packet,diagnostic_max_source_bytes=128000)
        for profile in (SONNET,DEEP):
            calls=[]
            def unexpected(wire):
                calls.append(wire);raise AssertionError("unexpected dispatch")
            provider=ExplicitJSONLLMProvider(**opts(profile),transport=unexpected,
                compact_exact_packet=True,compact_structured_packet=True)
            with self.assertRaisesRegex(ValueError,"REMOTE_MODEL_SOURCE_PACKET_TOO_LARGE"):
                provider.propose("actor_attempt",packet)
            self.assertEqual(calls,[])
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["attempts"],0)
        print("FH2_SOURCE_ABI_SOURCEFREE",raw,len(canonical(env).encode("utf-8")),flush=True)


if __name__=="__main__":unittest.main()
