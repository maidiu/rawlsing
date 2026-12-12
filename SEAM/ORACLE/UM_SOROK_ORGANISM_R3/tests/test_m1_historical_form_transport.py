"""Exact compact transport of project-free historical exercise.

Synthetic current-roster contracts, not a claim of actual lived formation.
Native runtime history and independent settlement are covered separately.
"""
import unittest
from copy import deepcopy

from modern_generation_port_r28 import (
    ConditionalPolicy, policy_check, current_historical_form_exercises,
    exercised_power_meaning_check, exercised_power_candidate,
)
from um_sorok_organism.inference_handoffs import (
    expand_actor_attempt_selection, expand_live_principal_selection,
)
from um_sorok_organism.types import stable_id,digest


def packet():
    actor="a";clock=11;op="REST";fid="formed-quiet";location="home"
    basis={"qualified_operations":[op],"event":"old"}
    form={"id":fid,"actor":actor,"origin":["old"],"enables":[op],"historical_formation":basis}
    ident=stable_id("practical_option",{"actor":actor,"clock":clock,"action":op,"project_ref":None})
    b={"actor":actor,"as_of_clock":clock,"location":location,"operation":op,
       "option_ref":ident,"source_form_ref":fid,"source_form_origin":form["origin"],
       "formation_digest":digest(basis),"not_a_causal_self_explanation":True}
    q={"id":stable_id("project_free_formation_exercise",b),**b}
    alt={"actor":actor,"as_of_clock":clock,"operation":op,"option_id":ident,"project_id":None,
         "binding_status":"UNATTRIBUTED_OPERATION","grounds_status":"EXPLORATORY_OR_UNRESOLVED_PROJECT_END",
         "world_request":{"operation":op,"addressed_party_ref":None,"material_object_ref":None},
         "historical_form_exercise_choices":[q]}
    p={"actor":{"id":actor},"accessible":{"actor":actor,"world_clock":clock,"location":location},
       "situated":{"actor":actor,"clock":clock,"recruited":[form]},
       "requesting_actor":None,"options":[{"action":op,"basis":[fid],"practical_alternatives":[deepcopy(alt)]},
                                         {"action":"WAIT","basis":[]}],
       "practical_options":[alt]}
    return p,alt,q


class HistoricalFormTransport(unittest.TestCase):
    def test_exact_current_and_conditional(self):
        p,a,q=packet();source=q["source_form_ref"]
        expected={"task":"actor_attempt","practical_option_id":a["option_id"],"historical_form_exercise_ref":q["id"]}
        response={"task":"actor_attempt","selection":{"roster":"practical_options","index":0,"exercise_index":0}}
        self.assertEqual(current_historical_form_exercises(p,"a",[a],source),[(a,q)])
        self.assertEqual(expand_actor_attempt_selection(p,response),expected)
        policy={"actions":[{"action":"REST","pool":"practical_options","option_match":{"operation":"REST"},
                            "historical_form_exercise_source_ref":source},{"action":"WAIT"}]}
        policy_check(policy)
        self.assertEqual(ConditionalPolicy({"a":policy}).propose("actor_attempt",p),expected)
        req={"principal":"a","principal_packet":p,"peer_tips":{}}
        live=expand_live_principal_selection(req,{"principal_selection":{"selection":response["selection"]},"principal_policy":{}})
        self.assertEqual(ConditionalPolicy(live["policies"]).propose("actor_attempt",p),expected)
        fresh=deepcopy(p);fresh["situated"]["recruited"]=[]
        self.assertEqual(ConditionalPolicy({"a":policy}).propose("actor_attempt",fresh),{"task":"actor_attempt","action":"WAIT"})

    def test_refusals(self):
        for defect in ("clock","foreign","duplicate","cut","rebound","requested","flat_only","changed_basis"):
            with self.subTest(defect=defect):
                p,a,q=packet()
                if defect=="clock":p["accessible"]["world_clock"]+=1
                elif defect=="foreign":q["actor"]="b";p["options"][0]["practical_alternatives"]=[deepcopy(a)]
                elif defect=="duplicate":a["historical_form_exercise_choices"].append(deepcopy(q));p["options"][0]["practical_alternatives"]=[deepcopy(a)]
                elif defect=="cut":p["situated"]["recruited"]=[]
                elif defect=="rebound":a["world_request"]["material_object_ref"]="other";p["options"][0]["practical_alternatives"]=[deepcopy(a)]
                elif defect=="requested":p["requesting_actor"]="b"
                elif defect=="flat_only":p["options"][0]["practical_alternatives"]=[]
                else:p["situated"]["recruited"][0]["historical_formation"]["event"]="forged"
                self.assertEqual(current_historical_form_exercises(p,"a",[a],q["source_form_ref"]),[])
                with self.assertRaises(ValueError):
                    expand_actor_attempt_selection(p,{"task":"actor_attempt","selection":{"roster":"practical_options","index":0,"exercise_index":0}})
        p,a,q=packet()
        for extra in ({"action":"ORIENT"},{"project_id":"p"},{"historical_form_exercise_ref":q["id"]}):
            with self.assertRaises(ValueError):
                expand_actor_attempt_selection(p,{"task":"actor_attempt","selection":{"roster":"practical_options","index":0,"exercise_index":0},**extra})
        # An ordinary option selection does not mint a historical election.
        self.assertEqual(expand_actor_attempt_selection(p,{"task":"actor_attempt","selection":{"roster":"practical_options","index":0}}),
                         {"task":"actor_attempt","practical_option_id":a["option_id"]})

    def test_distinct_receiving_formation(self):
        kind="EXERCISED_MATERIAL_CONCERN_FORMATION"
        p={"actor":{"id":"a"},"evidence_path":{"event":"now"},
           "experience":{"actor":"a","ref":"e","clock":9,"location":"home","status":"PERFORMED",
                         "participated":True,"own_action":"REST","own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]},
                         "perceived_cues":[{"id":"s","kind":"performed_rest","source_actor":"a"}]}}
        q={"id":"offer","prior_episode_ref":"prior","source_investment_ref":"old","source_operation":"TURN_OBJECT",
           "receiving_operation":"REST","receiving_location":"home","current_sign_refs":["s"]}
        v={"form":{"id":"f","kind":"PRACTICE","content":"Quiet as a distinct concern","cues":["performed_rest"],
                   "enables":["REST"],"scope":{"locations":["home"]}},"receiving_signs":[{"id":"s"}]}
        exercised_power_meaning_check(kind,v)
        c=exercised_power_candidate(kind,q,v,p)
        self.assertEqual(c["formation_basis"],{"experience_ref":"e","cue_refs":["s"],"source_form_refs":[],
                          "prior_episode_refs":["prior"],"exercised_material_concern_ref":"offer"})
        self.assertIsNone(exercised_power_candidate(kind,{**q,"current_sign_refs":["unreceived"]},v,p))
        self.assertIsNone(exercised_power_candidate(kind,{**q,"source_operation":"REST"},v,p))
        bad=deepcopy(v);bad["form"]["enables"].append("ORIENT")
        self.assertIsNone(exercised_power_candidate(kind,q,bad,p))
        source={"source_form_ref":"prior-form","prior_episode_ref":"prior","exercised_operation":"ORIENT",
                "actual_use_kind":"EXPLICIT_PROJECT_FREE_FORM_EXERCISE",
                "optional_historical_ingredient_not_current_permission_or_self_account":True}
        c=exercised_power_candidate("EXERCISED_FORM_CONTINUATION",source,v,p)
        self.assertEqual(c["formation_basis"]["exercised_form_source_refs"],["prior-form"])
        self.assertIsNone(exercised_power_candidate("EXERCISED_FORM_CONTINUATION",{**source,"exercised_operation":"REST"},v,p))


if __name__=="__main__":unittest.main()
