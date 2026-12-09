"""C83 exact owner cultural marking through current conditional and indexed selection."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

class C83MaterialCulture(unittest.TestCase):
    def test_independent_posted_mark_and_erasure(self):
        try:
            from tests import test_h170_actor_selected_marking as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C83")=="1":raise
            self.skipTest("exact C83 owner required")
        outer=self;seen=set()
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or "practical_option_id" not in native:return native
                q,=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                if q.get("grounds_status")!="ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION":return native
                op=q["operation"];aid=p["actor"]["id"]
                m={k:q[k] for k in ("occasion_notice_ref","occasion_basis")}
                m["request_ref"]=q["world_request"]["material_object_ref"]
                if op=="MARK_OBJECT":m["activity_mark_form"]=q["occasion_terms"]["activity_mark_form"]
                pol={"actions":[{"action":op,"posted_occasion_match":m},{"action":"WAIT"}]};policy_check(pol)
                cp=ConditionalPolicy({aid:pol});out=cp.propose(task,p)
                outer.assertEqual(out,native)
                ix={"roster":"practical_options","index":p["practical_options"].index(q)}
                outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,"selection":ix}),native)
                live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                    {"principal_selection":{"selection":ix},"principal_policy":{}})
                outer.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),native)
                if op=="MARK_OBJECT":
                    wrong=deepcopy(pol);wrong["actions"][0]["posted_occasion_match"]["activity_mark_form"]="not-posted"
                    outer.assertEqual(ConditionalPolicy({aid:wrong}).propose(task,p)["action"],"WAIT")
                seen.add(op);return out
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult();owner.ActorSelectedMarking("test_personal_read_and_independent_selection").run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual(seen,{"INSPECT","MARK_OBJECT","ERASE_OBJECT_MARK"})
