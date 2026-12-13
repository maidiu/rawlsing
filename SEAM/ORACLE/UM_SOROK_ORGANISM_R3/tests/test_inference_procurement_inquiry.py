"""Recruited procurement history is not generic notice inspection."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,current_procurement_inquiry_options,RecursionRefusal
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

GROUND="RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE"

class ProcurementInference(unittest.TestCase):
    def test_actual_recruited_meaning_to_inquiry_to_further_formation(self):
        try:
            from test_ha_inspected_alternative_market import AlternativeMarketCourse
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_PROCUREMENT")=="1":raise
            self.skipTest("exact procurement native owner required")
        original=CallbackLLMProvider.propose;outer=self;seen=[]
        def bridge(provider,task,p):
            result=original(provider,task,p)
            if task!="actor_attempt":return result
            indices=[i for i,q in enumerate(p["practical_options"]) if q.get("grounds_status")==GROUND
                     and q.get("option_id")==result.get("practical_option_id")]
            if not indices:return result
            outer.assertEqual(len(indices),1);i=indices[0];row=p["practical_options"][i]
            sel={"selection":{"roster":"practical_options","index":i}}
            def lower(q):return expand_actor_attempt_selection(q,{"task":task,**sel})
            outer.assertEqual(lower(p),result)
            policies=expand_live_principal_selection({"principal":p["actor"]["id"],"principal_packet":p,"peer_tips":{}},
                {"principal_selection":sel,"principal_policy":{}})["policies"]
            outer.assertEqual(ConditionalPolicy(policies).propose(task,p),result)
            # A different explicit form/course cannot silently get this row.
            wrong=deepcopy(policies);wrong[p["actor"]["id"]]["actions"][0]["option_match"]["procurement_form_source"]["course_ref"]="unissued"
            fallback=ConditionalPolicy(wrong).propose(task,p)
            outer.assertNotEqual(fallback.get("practical_option_id"),row["option_id"])
            # A later explicit rule for the actual source is still lawful.
            wrong[p["actor"]["id"]]["actions"]+=deepcopy(policies[p["actor"]["id"]]["actions"])
            outer.assertEqual(ConditionalPolicy(wrong).propose(task,p),result)
            for cut in ("recruitment","notice","issued","clock","actor","duplicate","generic"):
                q=deepcopy(p)
                if cut=="recruitment":q["situated"]["recruited"]=[]
                elif cut=="notice":q["accessible"]["cues"]=[]
                elif cut=="issued":q["options"]=[]
                elif cut=="clock":q["accessible"]["world_clock"]+=1
                elif cut=="actor":q["accessible"]["actor"]="foreign"
                elif cut=="duplicate":q["practical_options"].append(deepcopy(row))
                else:
                    # Keep original index fixed: replace generic base in place.
                    for z in q["practical_options"]:
                        if z.get("grounds_status")=="ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE" and z.get("notice_presence_ref")==row["notice_presence_ref"]:
                            z["grounds_status"]="unissued"
                outer.assertEqual(current_procurement_inquiry_options(q,p["actor"]["id"],[row]),[],cut)
                with outer.assertRaises(ValueError):lower(q)
            seen.append(row["procurement_form_source"]["form_ref"])
            return result
        with patch.object(CallbackLLMProvider,"propose",bridge):
            AlternativeMarketCourse().test_actual_inspection_then_optional_alternative_purchase()
        self.assertGreaterEqual(len(seen),1)
        print("IE_PROCUREMENT_INQUIRY_ACTUAL",seen,flush=True)
