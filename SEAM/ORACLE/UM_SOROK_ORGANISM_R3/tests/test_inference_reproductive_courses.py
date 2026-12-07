"""Existing independent care offer + current received response compiler."""
import os,unittest
from unittest.mock import patch
from collections import Counter
from um_sorok_organism.types import copy
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.inference_handoffs import expand_live_principal_selection


def care_rule(action,source="mother",child="nadia",program="nursery"):
    return {"action":action,"option_match":{"grounds_status":"ACTOR_LOCAL_DEPENDENT_CARE_COURSE"},
            "received_care_offer":{"source_actor":source,"care_child_ref":child,"care_program_ref":program}}


class ReceivedCareCourt(unittest.TestCase):
    def test_fresh_actual_offer_or_no_response(self):
        op="ACCEPT_DEPENDENT_CARE";rule=care_rule(op)
        policy={"actions":[rule,{"action":"WAIT"}]};policy_check(policy)
        p={"actor":{"id":"neighbor"},"options":[{"action":op},{"action":"WAIT"}],"requesting_actor":None,
           "accessible":{"cues":[{"kind":"dependent_care_offer","private_to":"neighbor",
              "source_actor":"mother","care_child_ref":"nadia","care_program_ref":"nursery",
              "dependent_care_offer_ref":"actual-offer"}]},
           "practical_options":[{"operation":op,"option_id":"actual-option",
              "grounds_status":"ACTOR_LOCAL_DEPENDENT_CARE_COURSE","binding_status":"OWN_CARE_COURSE_NOT_ASSENT_OR_SUCCESS",
              "world_request":{"operation":op,"material_object_ref":"actual-offer","addressed_party_ref":"mother"}}]}
        def run(p):return ConditionalPolicy({"neighbor":policy}).propose("actor_attempt",p)
        self.assertEqual(run(p),{"task":"actor_attempt","practical_option_id":"actual-option"})
        # Same already constructed policy can bind a later independently
        # received offer; it never has to predict a native future handle.
        later=copy(p);later["accessible"]["cues"][0]["dependent_care_offer_ref"]="later"
        later["practical_options"][0]["world_request"]["material_object_ref"]="later"
        later["practical_options"][0]["option_id"]="later-option"
        self.assertEqual(run(later),{"task":"actor_attempt","practical_option_id":"later-option"})
        for change in ("foreign","unheard","ambiguous","expired","wrong_child","wrong_partner","requested","wrong_grant"):
            bad=copy(p)
            if change=="foreign":bad["accessible"]["cues"][0]["private_to"]="another"
            if change=="unheard":bad["accessible"]["cues"]=[]
            if change=="ambiguous":bad["accessible"]["cues"]*=2
            if change=="expired":bad["practical_options"]=[]
            if change=="wrong_child":bad["accessible"]["cues"][0]["care_child_ref"]="another"
            if change=="wrong_partner":bad["practical_options"][0]["world_request"]["addressed_party_ref"]="another"
            if change=="requested":bad["requesting_actor"]="mother"
            if change=="wrong_grant":bad["practical_options"][0]["world_request"]["material_object_ref"]="wrong"
            self.assertEqual(run(bad),{"task":"actor_attempt","action":"WAIT"})
        bad=copy(rule);bad["option_match"]["world_request"]={"material_object_ref":"predicted"}
        with self.assertRaises(ValueError):policy_check({"actions":[bad]})

    def test_existing_household_dependent_and_independent_care_courses(self):
        try:
            from h39_detached_dependent_selector import Selector as Travel
            from h40_detached_household_selector import Selector as Household
            from h42_detached_care_selector import Selector as Care
        except ImportError:
            if os.getenv("IE_REQUIRE_MATERIAL")=="1":raise
            self.skipTest("Exact material owner checkout required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose;counts=Counter()
        def bridge(self_provider,task,p):
            native=original(self_provider,task,p)
            if task!="actor_attempt" or "practical_option_id" not in native:return native
            rows=p["practical_options"]
            i,=[i for i,q in enumerate(rows) if q["option_id"]==native["practical_option_id"]]
            q=rows[i];op=q["operation"];a=p["actor"]["id"]
            req={"principal":a,"principal_packet":p,"peer_tips":{}}
            compact={"principal_selection":{"selection":{"roster":"practical_options","index":i}},
                     "principal_policy":{"formation":{"base":"NONE","rules":[]}}}
            lowered=expand_live_principal_selection(req,compact)
            self.assertEqual(ConditionalPolicy(lowered["policies"]).propose(task,p),native)
            if op in ("ACCEPT_DEPENDENT_CARE","DECLINE_DEPENDENT_CARE"):
                cue,=[c for c in p["accessible"]["cues"] if c.get("dependent_care_offer_ref")==q["world_request"]["material_object_ref"]]
                rule=care_rule(op,cue["source_actor"],cue["care_child_ref"],cue["care_program_ref"])
                policy={"actions":[rule,{"action":"WAIT"}]};policy_check(policy)
                compiled=ConditionalPolicy({a:policy}).propose(task,p)
                self.assertEqual(compiled,native);counts["fresh_offer"]+=1
            counts[op]+=1
            return native
        suite=unittest.TestSuite([Travel("test_actual_selected_care_travel_and_recipient_not_coauthor"),
            Household("test_actual_actor_selected_or_not_selected_contribution"),Care("test_independent_offer_and_response")])
        with patch.object(CallbackLLMProvider,"propose",bridge):
            result=unittest.TestResult();suite.run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual(counts["fresh_offer"],2)
        for op in ("CARRY_CHILD","CONTRIBUTE_HOUSEHOLD_CASH","OFFER_DEPENDENT_CARE","ACCEPT_DEPENDENT_CARE","DECLINE_DEPENDENT_CARE"):
            self.assertGreater(counts[op],0)
        print("REPRODUCTIVE_COURSE_SELECTION",dict(counts),flush=True)

if __name__=="__main__":unittest.main()
