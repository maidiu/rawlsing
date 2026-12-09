"""Reuse exact C56 native election and H95 acquired own meal, not a new settlement."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from modern_generation_port_r28 import (ConditionalPolicy, ModernDevelopmentOwner,
    bind_course_election, policy_check, supports_course_election, RecursionRefusal,
    CheckpointProvider, ModernGeneration)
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

    def test_whole_response_preflight_refuses_later_unsupported_election(self):
        def surface(i,when,pol,interval=None):
            return {"event_id":str(i),"event_time":when,"operation":"CONTINUE_ACTOR_LIFE",
                    "source_refs":["native"],"participants":["mother"],
                    "circumstances":{"policies":{"mother":pol}},"interval":interval}
        request={"mode":"BOOTSTRAP","previous":None,"context":{"clock":0}}
        response={"retrospective":None,"prospective":[surface(1,1,{}),
            surface(2,4,{"course_election":[SELECTOR]},{"mode":"ACTUAL","span":2}),
            surface(3,5,{})]}
        with self.assertRaisesRegex(RecursionRefusal,"GEN_NATIVE_COURSE_ELECTION_UNAVAILABLE"):
            CheckpointProvider.bind(request,deepcopy(response))
        request["context"]["native_course_election_max_span"]=30
        self.assertEqual(CheckpointProvider.bind(request,deepcopy(response)),response)
        bad=deepcopy(response);bad["prospective"][1]["circumstances"]["policies"]["mother"]["course_election"]=[dict(SELECTOR,option_id="invented")]
        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_ELECTION_SELECTOR"):
            CheckpointProvider.bind(request,bad)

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
        for mode,stock in [("full",2),("empty",0),("abstain",2),("overbooked",2),("batch",2),("batch-empty",0)]:
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                root=Path(d);rt=ConstitutiveRuntime(str(root/"native.sqlite"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                owner=None;generation=None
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
                    if mode in ("batch","batch-empty"):
                        calls=[]
                        class MockCheckpoint:
                            def call(self,req):
                                calls.append(req["mode"])
                                if req["mode"]=="BOOTSTRAP":
                                    self_outer.assertEqual(req["context"]["native_course_election_max_span"],30)
                                    return {"retrospective":None,"prospective":[proposal.document(),
                                        EventProposal("later-1",before.clock+4,"CONTINUE_ACTOR_LIFE",
                                            (owner.source_ref,),("mother",),{"policies":{"mother":{"actions":[{"action":"WAIT"}],"formation":{"base":"NONE","rules":[]}}}}).document(),
                                        EventProposal("later-2",before.clock+5,"CONTINUE_ACTOR_LIFE",
                                            (owner.source_ref,),("mother",),{"policies":{"mother":{"actions":[{"action":"WAIT"}],"formation":{"base":"NONE","rules":[]}}}}).document()]}
                                prev=req["previous"]
                                history=req["context"]["prior_course_results_analyst_only"]
                                self_outer.assertEqual(history["history_hash"],prev["history_hash"])
                                item,=history["events"];self_outer.assertEqual(item["event_id"],"ordinary")
                                period,=item["periods"]
                                own,=period["by_actor"]["mother"]["outcomes"]
                                self_outer.assertEqual(own["status"],"ELECTED_AND_ALLOCATED")
                                self_outer.assertEqual(own["actual_own_material_delivery"]["consumed_food_units"],stock)
                                self_outer.assertNotIn("prior_course_results_analyst_only",str(prev))
                                self_outer.assertNotIn("interval_course_results_analyst_only",str(prev))
                                ids=[e["event_id"] for e in prev["events"]]
                                return {"retrospective":{"batch_id":prev["batch_id"],"history_hash":prev["history_hash"],
                                         "event_ids":ids,"impressions":[{"event_id":i,"interpretations":[]} for i in ids]},
                                        "prospective":None}
                        self_outer=self
                        generation=ModernGeneration(owner,MockCheckpoint(),root/"batch.sqlite",root/"cycle.json")
                        batch=generation.bootstrap()
                        row=batch["records"][0];objective=row["objective"];consequences=row["consequences"]
                        self.assertEqual(len(batch["records"]),3)
                        generation.finish();generation.terminal_handoff()
                        self.assertTrue(generation.engine.verify());self.assertEqual(calls,["BOOTSTRAP","TERMINAL"])
                    else:
                        out=owner.realize("ordinary-operation",proposal,before)
                        objective=out.objective;consequences=out.consequences
                    actual=objective["interval"];settled,=actual["prospective_course_material_settlements"]
                    status,=settled["outcomes"]
                    self.assertEqual(status["status"],"NOT_ELECTED" if mode=="abstain" else
                                     "ELECTED_BUT_WITHHELD" if mode=="overbooked" else "ELECTED_AND_ALLOCATED")
                    self.assertEqual(consequences["local_semantic_tasks"]["prospective_course_election"],1)
                    self.assertEqual(consequences["remote_calls_during_event"],0)
                    projected,=objective["interval_course_results_analyst_only"]
                    own,=projected["by_actor"]["mother"]["outcomes"]
                    self.assertEqual(own["status"],status["status"])
                    self.assertEqual(projected["period_ref"],actual["period"]["id"])
                    self.assertEqual(projected["native_receipt"],actual["receipt"])
                    self.assertTrue(projected["analyst_only_not_experienced_occurrence"])
                    if mode in ("full","empty","batch","batch-empty"):
                        self.assertEqual(own["actual_own_material_delivery"]["consumed_food_units"],stock)
                    else:self.assertNotIn("actual_own_material_delivery",own)
                    after=rt.ledger.world()[1]
                    if mode in ("full","empty","batch","batch-empty"):
                        meal,=after["material_self_meal_periods"];self.assertEqual(meal["consumed_food_units"],stock)
                        self.assertEqual(actual["period"]["processes"][0]["ordinary_own_course_option_ref"],option["option"]["option_id"])
                    else:
                        self.assertFalse(after.get("material_self_meal_periods"))
                        self.assertEqual(after["holdings"]["mother"]["food"],stock)
                    if mode not in ("batch","batch-empty"):self.assertEqual(owner.realize("ordinary-operation",proposal,before),out)
                    self.assertTrue(rt.verify()["valid"])
                finally:
                    if generation:generation.close()
                    elif owner:owner.close()
                    rt.close()
