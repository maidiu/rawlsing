import unittest
from um_sorok_organism.types import canonical
from um_sorok_organism.wire_economy import wire_attribution,summarize_wire_receipts,FIELDS

class WireCourt(unittest.TestCase):
    def fixture(self):
        p={"context":{"actor_contexts":{"PRIVATE_ID":{"current_situated":{"private":"λ\n"},
            "accessible_memories":["private memory"]}},"selected_exact_analytic_reads":[]},
            "previous":{"events":[{"private":"x"}]}}
        u=canonical(p)
        return p,({"system":"text\nλ","messages":[{"role":"user","content":u}]},
                   {"messages":[{"role":"system","content":"text\nλ"},{"role":"user","content":u}]})
    def test_exact_nested_and_privacy(self):
        p,ws=self.fixture()
        for w in ws:
            a=wire_attribution(w)
            self.assertEqual(a["request_body_bytes"],len(canonical(w).encode()))
            self.assertEqual(sum(a[k] for k in FIELDS),a["request_body_bytes"])
            self.assertEqual(sum(a["user_packet_sections"].values()),a["user_utf8_bytes"])
            self.assertEqual(sum(a["nested_value_sections"]["context.actor_contexts"].values()),
                len(canonical(p["context"]["actor_contexts"]).encode()))
            self.assertNotIn("PRIVATE_ID",canonical(a))
            self.assertNotIn("private memory",canonical(a))
    def test_attempts_and_unknown_not_conflated(self):
        _,ws=self.fixture();a=wire_attribution(ws[0])
        row={"task":"developmental_checkpoint","checkpoint_mode":"ORDINARY","transport":"HTTPS",
             "wire_attribution":a,"request_bytes":a["request_body_bytes"],"attempts":1}
        result=summarize_wire_receipts([row,{**row,"attempts":0,"budget_disposition":"PREFLIGHT_REFUSED"},
            {**row,"wire_attribution":None}])["groups"]["developmental_checkpoint/ORDINARY/HTTPS"]
        self.assertEqual(result["attempts"],2)
        self.assertEqual(result["unattributed"],1)
        self.assertEqual(result["preflight_refused"],1)
        self.assertEqual(result["compiled_body_bytes"],2*a["request_body_bytes"])
        self.assertEqual(result["attempted_body_bytes"],a["request_body_bytes"])
    def test_malformed_receipt_and_unknown_shape(self):
        _,ws=self.fixture();a=wire_attribution(ws[0])
        with self.assertRaises(ValueError):
            summarize_wire_receipts([{"wire_attribution":a,"request_bytes":1,"attempts":1}])
        self.assertEqual(wire_attribution({"messages":[]})["grade"],"UNCLASSIFIED")
    def test_noncanonical_no_false_sections(self):
        a=wire_attribution({"system":"x","messages":[{"role":"user","content":"{ \"context\": 1 }"}]})
        self.assertNotIn("user_packet_sections",a)
