"""Actual material exercise -> meaning -> later native recruitment.
Existing H36/H41/H43 owner life courses, no fixture modification.
"""
import unittest,os
from unittest.mock import patch
from collections import Counter
from um_sorok_organism.types import copy
from um_sorok_organism.inference_handoffs import expand_development_decisions
from modern_generation_port_r28 import ConditionalPolicy,policy_check


class MaterialExerciseCourt(unittest.TestCase):
    def test_exact_current_sign(self):
        op="TURN_OBJECT";tag="material_surface:hue:blue"
        p={"actor":{"id":"a"},"actor_forms":{},"experience":{"actor":"a","ref":"e","own_action":op,
            "status":"PERFORMED","participated":True,"felt_enactment":{"attempted_operation":op},
            "own_practical_selection":{"actor":"a","status":"ACTOR_POLICY_PRACTICAL_ATTEMPT"},
            "perceived_cues":[{"id":"s","source_actor":"a","kind":"performed_turn_object",
                               "material_object_ref":"tile","tags":[tag]}]},
            "evidence_path":{"event":"event","experience_ref":"e","received_cue_refs":["s"]}}
        rule={"receipt_construct":"MATERIAL_EXERCISE_FORM","match":{"operation":op},
              "augment":{"form":{"id":"new","kind":"MEDIATOR","content":"Interesting blue.","cues":[tag]}}}
        def lower(p,rule=rule):return expand_development_decisions(p,{"task":"development","decisions":[rule]})["candidates"]
        c,=lower(p)
        self.assertEqual(c["form"]["enables"],[op])
        self.assertEqual(c["formation_basis"]["cue_refs"],["s"])
        for change in ("blocked","research_forced","foreign_sign","unreceived","wrong_tag","duplicated","already_formed"):
            bad=copy(p)
            if change=="blocked":bad["experience"]["status"]="BLOCKED"
            if change=="research_forced":bad["experience"]["own_practical_selection"]=None
            if change=="foreign_sign":bad["experience"]["perceived_cues"][0]["source_actor"]="b"
            if change=="unreceived":bad["evidence_path"]["received_cue_refs"]=[]
            if change=="wrong_tag":bad["experience"]["perceived_cues"][0]["tags"]=["material_surface:hue:red"]
            if change=="duplicated":bad["experience"]["perceived_cues"]*=2
            if change=="already_formed":bad["actor_forms"]["new"]={}
            with self.assertRaises(ValueError):lower(bad)
        bad=copy(rule);bad["augment"]["form"]["enables"]=["MAKE_OBJECT"]
        with self.assertRaises(ValueError):lower(p,bad)
        policy={"formation":{"base":"NONE","rules":[rule]}}
        policy_check(policy);self.assertEqual(ConditionalPolicy({"a":policy}).propose("development",p)["candidates"],[c])

    def test_recruited_form_is_a_guard_not_authority(self):
        form="surface-interest"
        rule={"action":"INSPECT","option_match":{"world_request":{"material_object_ref":"second"}},
              "recruited_form_ref":form}
        policy={"actions":[rule,{"action":"WAIT"}]}
        policy_check(policy)
        p={"actor":{"id":"a"},"requesting_actor":None,"options":[{"action":"INSPECT"},{"action":"WAIT"}],
           "practical_options":[{"operation":"INSPECT","option_id":"actual","world_request":{"material_object_ref":"second"}}],
           "situated":{"recruited":[{"id":form,"actor":"a"}]},"actor_forms":{form:{"actor":"a"}}}
        def run(p):return ConditionalPolicy({"a":policy}).propose("actor_attempt",p)
        self.assertEqual(run(p),{"task":"actor_attempt","practical_option_id":"actual"})
        for bad in ({**p,"situated":{"recruited":[]}},
                    {**p,"situated":{"recruited":[{"id":form,"actor":"b"}]}},
                    {**p,"situated":{"recruited":[{"id":form},{"id":form}]}},
                    {**p,"practical_options":[]},{**p,"requesting_actor":"b"}):
            self.assertEqual(run(bad),{"task":"actor_attempt","action":"WAIT"})
        with self.assertRaises(ValueError):policy_check({"actions":[{"action":"INSPECT","recruited_form_ref":form}]})

    def test_actual_material_life(self):
        try:
            from h36_detached_surface_history import SurfaceHistory
            from h36_detached_whole_ordinary_life import WholeOrdinaryLife
            from h41_detached_cultural_recruitment import CulturalRecruitment
            from h43_detached_cultural_household import CompoundSelector
        except ImportError:
            if os.environ.get("IE_REQUIRE_MATERIAL")=="1":raise
            self.skipTest("Exact current M1 owner overlay required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose;counts=Counter();guards=Counter()
        def bridge(self_provider,task,p):
            native=original(self_provider,task,p)
            if task=="actor_attempt":
                # The original material court independently selects the
                # first object; later the exact same fresh conditional rule
                # is allowed to recruit on a different object or abstain.
                if p.get("actor",{}).get("id")=="a":
                    rows=[q for q in p.get("practical_options",[]) if q.get("operation")=="INSPECT"
                          and q.get("world_request",{}).get("material_object_ref")=="second"]
                    if len(rows)==1 and (native.get("practical_option_id")==rows[0]["option_id"]
                                        or native.get("action")=="WAIT"):
                        policy={"actions":[{"action":"INSPECT","recruited_form_ref":"surface-interest",
                            "option_match":{"world_request":{"material_object_ref":"second"}}},{"action":"WAIT"}]}
                        out=ConditionalPolicy({"a":policy}).propose(task,p)
                        # This wrapper is scoped to the actual surface-history
                        # owner (see the separate suite below).
                        if scope["surface"]:
                            self.assertEqual(out,native);guards["selected" if "practical_option_id" in out else "abstained"]+=1
                            return out
                return native
            if task!="development":return native
            items=[]
            for c in native["candidates"]:
                f=c.get("form",{});e=p["experience"];op=e.get("own_action")
                if c["kind"]=="ADD_FORM" and op in ("INSPECT","TURN_OBJECT","MARK_OBJECT") and f.get("cues") and all(t.startswith("material_surface:") for t in f["cues"]):
                    rule={"receipt_construct":"MATERIAL_EXERCISE_FORM","match":{"operation":op},
                          "augment":{"form":{k:v for k,v in f.items() if k not in ("enables","scope")}}}
                    items.append(rule);counts[op]+=1
                else:items.append({"candidate":c})
            out=expand_development_decisions(p,{"task":task,"decisions":items})
            self.assertEqual(out,native);return out
        scope={"surface":True}
        suite=unittest.TestSuite([
            WholeOrdinaryLife("test_material_livelihood_and_child_curiosity_interconstitute"),
            CulturalRecruitment("test_historical_cultural_activity_is_optional_and_not_shared_meaning"),
            CompoundSelector("test_actual_production_care_child_formation_and_later_cultural_activity")])
        with patch.object(CallbackLLMProvider,"propose",bridge):
            result=unittest.TestResult()
            SurfaceHistory("test_lived_appearance_becomes_optional_cross_object_recruitment").run(result)
            scope["surface"]=False
            suite.run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual(set(counts),{"INSPECT","TURN_OBJECT","MARK_OBJECT"})
        self.assertGreater(guards["selected"],0);self.assertGreater(guards["abstained"],0)
        print("MATERIAL_RECRUITMENT_GUARD",dict(guards),flush=True)
        print("MATERIAL_EXERCISE_FORM",dict(counts),flush=True)


if __name__=="__main__":unittest.main()
