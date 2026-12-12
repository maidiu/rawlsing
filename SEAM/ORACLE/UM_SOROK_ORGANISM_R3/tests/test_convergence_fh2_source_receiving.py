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
