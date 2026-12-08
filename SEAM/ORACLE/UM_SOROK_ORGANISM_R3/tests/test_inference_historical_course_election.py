"""Reuse exact C56 native election and H95 acquired own meal, not a new settlement."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from modern_generation_port_r28 import (ConditionalPolicy, ModernDevelopmentOwner,
    bind_course_election, policy_check, supports_course_election, RecursionRefusal)
from developmental_recursion.contracts import EventProposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService

SELECTOR={"scope":"ORDINARY_OWN","project_ref":"own-meals","operation":"EAT"}

class HistoricalElectionCourt(unittest.TestCase):
    def test_fresh_owned_offer_only(self):
        q={"actor":"mother","option_id":"fresh","source_ref":"s","project_ref":"own-meals",
           "operation":"EAT","start_clock":8,"days":2}
        packet={"actor":{"id":"mother"},"clock":8,"days":2,
                "options":[{"scope":"ORDINARY_OWN","option":q}]}
        self.assertEqual(bind_course_election("mother",packet,[SELECTOR]),["fresh"])
        self.assertEqual(bind_course_election("mother",packet,[]),[])
        self.assertEqual(bind_course_election("mother",packet,[dict(SELECTOR,source_ref="absent")]),[])
        with self.assertRaises(RecursionRefusal):policy_check({"course_election":[dict(SELECTOR,option_id="future")]})
        for key,value in [("actor","father"),("start_clock",7),("days",3)]:
            bad=deepcopy(packet);bad["options"][0]["option"][key]=value
            with self.assertRaises(RecursionRefusal):bind_course_election("mother",bad,[SELECTOR])
        bad=deepcopy(packet);bad["options"]*=2
        with self.assertRaises(RecursionRefusal):bind_course_election("mother",bad,[SELECTOR])
        bad=deepcopy(packet);other=deepcopy(bad["options"][0]);other["option"].update(option_id="second",source_ref="s2")
        bad["options"].append(other)
        self.assertEqual(bind_course_election("mother",bad,[SELECTOR]),[])
        with self.assertRaises(RecursionRefusal):
            bind_course_election("mother",packet,[SELECTOR,dict(SELECTOR,source_ref="s")])
        self.assertEqual(ConditionalPolicy({"mother":{"course_election":[SELECTOR]}}).propose("prospective_course_election",packet),
                         {"task":"prospective_course_election","selected_option_ids":["fresh"]})

    def test_actual_checkpoint_policy_period(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required; no simulated settlement")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.prospective_course_selection import prospective_course_packet
        def model(task,p):
            if task=="actor_attempt":
                for q in p["practical_options"]:
                    if q["operation"]=="EAT" and q["project_id"]=="own-meals" and q.get("selected_self_meal_source") in (None,"GIVER_HELD_FOOD"):
                        return {"task":task,"practical_option_id":q["option_id"]}
                return {"task":task,"action":"WAIT"}
            if task=="development":
                for q in p.get("historically_possible_recurrent_routines",[]):
                    if q["basis"]["operation"]=="EAT":
                        return {"task":task,"candidates":[{"kind":"ACQUIRE_RECURRENT_ROUTINE","basis":q["basis"],
                          "window_days":90,"hours_per_active_day":1.,"provisional_exposure_fraction":1.,
                          "food_units_per_active_day":1.}]}
                return {"task":task,"candidates":[]}
            if task=="expression":return {"task":task,"surface":"Ordinary life."}
            raise AssertionError(task)
        for mode,stock in [("full",2),("empty",0),("abstain",2),("overbooked",2)]:
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                root=Path(d);rt=ConstitutiveRuntime(str(root/"native.sqlite"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                owner=None
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=stock+3
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    for _ in range(3):self.assertEqual(rt.step("mother")["attempt"],"EAT")
                    w=rt.ledger.world()[1];packet=prospective_course_packet(w,rt.ledger.actor("mother")[1],2)
                    option,=packet["options"];self.assertEqual(option["scope"],"ORDINARY_OWN")
                    baseline=[]
                    if mode=="overbooked":
                        start=w["clock"];src=rt.register_historical_routine_source({"kind":"QUALIFIED_OTHER_OBLIGATION",
                          "actor":"mother","location":"home","start_clock":start,"end_clock":start+4,
                          "max_hours_per_active_day":16,"description":"independent obligation"})
                        baseline=[{"kind":"QUALIFIED_OTHER_OBLIGATION","actor":"mother","location":"home",
                            "source_ref":src["source_ref"],"hours_per_active_day":16.,"provisional_exposure_fraction":1.}]
                    owner=ModernDevelopmentOwner(rt,"mother",root/"owner.sqlite",sourcefree_attested=True,
                                                  period_catalog={"baseline":baseline})
                    before=owner.snapshot();self.assertTrue(supports_course_election(rt))
                    self.assertEqual(owner.context()["native_course_election_max_span"],30)
                    pol={"course_election":[] if mode=="abstain" else [SELECTOR],"actions":[{"action":"WAIT"}],
                         "formation":{"base":"NONE","rules":[]}}
                    proposal=EventProposal("ordinary",before.clock+3,"CONTINUE_ACTOR_LIFE",(owner.source_ref,),("mother",),
                                          {"policies":{"mother":pol},"period_ref":"baseline"},{"mode":"ACTUAL","span":2})
                    out=owner.realize("ordinary-operation",proposal,before)
                    actual=out.objective["interval"];settled,=actual["prospective_course_material_settlements"]
                    status,=settled["outcomes"]
                    self.assertEqual(status["status"],"NOT_ELECTED" if mode=="abstain" else
                                     "ELECTED_BUT_WITHHELD" if mode=="overbooked" else "ELECTED_AND_ALLOCATED")
                    self.assertEqual(out.consequences["local_semantic_tasks"]["prospective_course_election"],1)
                    self.assertEqual(out.consequences["remote_calls_during_event"],0)
                    after=rt.ledger.world()[1]
                    if mode in ("full","empty"):
                        meal,=after["material_self_meal_periods"];self.assertEqual(meal["consumed_food_units"],stock)
                        self.assertEqual(actual["period"]["processes"][0]["ordinary_own_course_option_ref"],option["option"]["option_id"])
                    else:
                        self.assertFalse(after.get("material_self_meal_periods"))
                        self.assertEqual(after["holdings"]["mother"]["food"],stock)
                    self.assertEqual(owner.realize("ordinary-operation",proposal,before),out)
                    self.assertTrue(rt.verify()["valid"])
                finally:
                    if owner:owner.close()
                    rt.close()
