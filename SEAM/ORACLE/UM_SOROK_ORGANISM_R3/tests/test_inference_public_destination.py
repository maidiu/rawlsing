"""Particular received public names are not interchangeable historical grounds."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection
from um_sorok_organism.types import stable_id

GROUND="PERSONALLY_INSPECTED_PUBLIC_DESTINATION"

def lower(p,i):
    s={"selection":{"roster":"practical_options","index":i}}
    native=expand_actor_attempt_selection(p,{"task":"actor_attempt",**s})
    result=expand_live_principal_selection({"principal":p["actor"]["id"],"principal_packet":p,"peer_tips":{}},
                                           {"principal_selection":s,"principal_policy":{}})
    return native,result["policies"]

class PublicDestinationInference(unittest.TestCase):
    def test_exact_source_and_unrelated_fallback(self):
        from um_sorok_organism import practical_inquiry
        constructor=getattr(practical_inquiry,"public_destination_option",None)
        if not callable(constructor):
            if os.getenv("IE_REQUIRE_PUBLIC_DESTINATION")=="1":self.fail("missing native owner")
            self.skipTest("exact public destination owner required")
        def row(notice,event):
            src={"notice_ref":notice,"clock":3,"received_at_site":"home","destination_ref":"hall",
                 "event_ref":event,"experience_ref":"own-"+event,"perceived_cue_ref":"cue-"+event,
                 "exposure_digest":"a"*64,"participation_digest":"b"*64,"episode_digest":"c"*64}
            basis={"actor":"a","event":event,"experience":src["experience_ref"]}
            src.update(exposure_ref=stable_id("encountered_public_notice",{"actor":"a","event":event,
                        "notice":notice,"received_cue":src["perceived_cue_ref"]}),
                       participation_ref=stable_id("participation",{**basis,"operation":"INSPECT"}),
                       episode_ref=stable_id("personally_lived_genesis_episode",basis))
            return constructor("a",9,"home",src)
        def packet(rows):
            return {"actor":{"id":"a"},"accessible":{"actor":"a","world_clock":9,"location":"home"},
                "situated":{"actor":"a","clock":9,"currents":[],
                            "candidate_actions":[{"action":"MOVE","practical_alternatives":[]}]},
                "options":[{"action":"MOVE","practical_alternatives":deepcopy(rows)},
                           {"action":"WAIT","practical_alternatives":[]}],"practical_options":deepcopy(rows)}
        one,two=row("notice-one","e1"),row("notice-two","e2")
        p=packet([one,two]);prior=deepcopy(p)
        native,policies=lower(p,0)
        self.assertEqual(native,{"task":"actor_attempt","practical_option_id":one["option_id"]})
        source=policies["a"]["actions"][0]["option_match"]["received_destination_source"]
        self.assertEqual(source,{k:one["received_destination_source"][k] for k in ("notice_ref","destination_ref","exposure_ref")})
        self.assertEqual(ConditionalPolicy(policies).propose("actor_attempt",p),native)
        self.assertEqual(p,prior)
        self.assertEqual(ConditionalPolicy(policies).propose("actor_attempt",packet([two]))["action"],"WAIT")
        for cut in ("actor","clock","nested","duplicate","forged_exposure"):
            bad=deepcopy(p)
            if cut=="actor":bad["accessible"]["actor"]="foreign"
            elif cut=="clock":bad["accessible"]["world_clock"]+=1
            elif cut=="nested":bad["situated"]["candidate_actions"]=[]
            elif cut=="duplicate":bad["practical_options"].append(deepcopy(one))
            else:
                src={**one["received_destination_source"],"exposure_ref":"forged"}
                bad=packet([constructor("a",9,"home",src),two])
            expected=("ACTOR_INDEX_AMBIGUOUS_ID" if cut=="duplicate"
                      else "ACTOR_INDEX_HISTORICAL_DESTINATION_UNBOUND")
            with self.assertRaisesRegex(ValueError,expected):lower(bad,0)

    def test_actual_public_notice_move_retains_original_native_choice(self):
        try:
            from test_ha_public_destination import PublicDestinationNative
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_PUBLIC_DESTINATION")=="1":raise
            self.skipTest("exact public destination owner required")
        original=CallbackLLMProvider.propose;outer=self;seen=[]
        def bridge(provider,task,p):
            response=original(provider,task,p)
            if task!="actor_attempt":return response
            indices=[i for i,row in enumerate(p["practical_options"]) if row.get("grounds_status")==GROUND
                     and row.get("option_id")==response.get("practical_option_id")]
            if not indices:return response
            outer.assertEqual(len(indices),1)
            native,policies=lower(p,indices[0])
            outer.assertEqual(native,response)
            outer.assertEqual(ConditionalPolicy(policies).propose(task,p),native)
            seen.append(p["practical_options"][indices[0]]["received_destination_source"]["notice_ref"])
            return native
        with patch.object(CallbackLLMProvider,"propose",bridge):
            PublicDestinationNative().test_unread_decline_block_arrive_and_form()
        self.assertGreaterEqual(len(seen),2)
        print("IE_PUBLIC_DESTINATION_ACTUAL",len(seen),flush=True)
