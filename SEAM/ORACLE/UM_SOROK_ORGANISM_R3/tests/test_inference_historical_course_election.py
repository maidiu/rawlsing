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
    def test_exact_analyst_course_afterlife_conservation(self):
        from modern_generation_port_r28 import checkpoint_course_afterlives
        from developmental_recursion.contracts import digest
        row={"chain_hash":"cut","by_actor":{"a":{"outcomes":[{"status":"ELECTED_BUT_WITHHELD"}]}}}
        records=[{"event_id":"empty","objective":{},"readset":[]},
                 {"event_id":"e","objective":{"interval_course_results_analyst_only":[row]},"readset":["cut"]}]
        history={"batch_id":"b","records":records,"history_hash":digest(records)}
        out=checkpoint_course_afterlives(history)
        self.assertEqual(out["events"],[{"event_id":"e","periods":[row]}])
        self.assertTrue(out["not_actor_access_or_observed_daily_occurrences"])
        out["events"][0]["periods"][0]["chain_hash"]="changed"
        self.assertEqual(row["chain_hash"],"cut")
        self.assertIsNone(checkpoint_course_afterlives({"batch_id":"b","records":records[:1],"history_hash":digest(records[:1])}))
        bad=deepcopy(history);bad["records"][1]["readset"]=[]
        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_HISTORY_DIVERGENCE"):
            checkpoint_course_afterlives(bad)
        bad["history_hash"]=digest(bad["records"])
        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_HISTORY_UNBOUND"):
            checkpoint_course_afterlives(bad)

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

    def test_received_delivery_distinguishes_nonrequest_shortfall_and_fulfillment(self):
        from modern_generation_port_r28 import received_material_delivery_state
        for op,requested,actual in (("EAT","requested_food_units","consumed_food_units"),
                                    ("FEED","requested_food_units","consumed_food_units"),
                                    ("BUY_FOOD","requested_food_units","purchased_food_units"),
                                    ("WORK","wage_due_sourcefree_model","actual_paid_model")):
            for n,k,state in ((0,0,"NO_REQUEST"),(2,0,"NONE_DELIVERED"),
                              (2,1,"PARTIAL_DELIVERY"),(2,2,"FULL_DELIVERY")):
                c={"operation":op,"status":"ELECTED_AND_ALLOCATED",
                   "own_material_delivery":{requested:n,actual:k}}
                self.assertEqual(received_material_delivery_state(c),state)
                for bad in (True,-1,float("inf"),n+1):
                    forged=deepcopy(c);forged["own_material_delivery"][actual]=bad
                    with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIVED_DELIVERY"):
                        received_material_delivery_state(forged)
                c.pop("own_material_delivery")
                self.assertIsNone(received_material_delivery_state(c))
        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIVED_DELIVERY_SELECTOR"):
            policy_check({"course_election":[dict(SELECTOR,received_course_match={
                "status":"ELECTED_BUT_WITHHELD","material_delivery":"NONE_DELIVERED"})]})

    def test_latest_received_period_not_latest_matching_outcome(self):
        q={"actor":"mother","option_id":"fresh","source_ref":"s","project_ref":"own-meals",
           "operation":"EAT","start_clock":20,"days":2}
        def receipt(ref,start,actual,inspected):
            return {"statement_cue_ref":"cue"+ref,"statement_event_ref":"event"+ref,
                    "statement_experience_ref":"exp"+ref,"statement_participation_ref":"part"+ref,
                    "inspected_at_clock":inspected,"not_current_perception_or_motive":True,
                    "course":{"source_ref":"s","operation":"EAT","status":"ELECTED_AND_ALLOCATED",
                              "start_clock":start,"end_clock":start+2,"elected_course_ref":ref,
                              "own_material_delivery":{"requested_food_units":2,"consumed_food_units":actual}}}
        old=receipt("old",2,0,18);new=receipt("new",10,2,13)
        row={"scope":"ORDINARY_OWN","option":q,"own_received_course_history":[new,old]}
        p={"actor":{"id":"mother"},"clock":20,"days":2,"options":[row]}
        def match(**fields):
            return bind_course_election("mother",p,[dict(SELECTOR,received_course_match={
                "status":"ELECTED_AND_ALLOCATED",**fields})])
        self.assertEqual(match(material_delivery="NONE_DELIVERED"),["fresh"])
        self.assertEqual(match(material_delivery="NONE_DELIVERED",recency="LATEST_SETTLED_RECEIVED"),[])
        self.assertEqual(match(material_delivery="FULL_DELIVERY",recency="LATEST_SETTLED_RECEIVED"),["fresh"])
        self.assertEqual(match(elected_course_ref="old"),["fresh"])
        row["own_received_course_history"].append(deepcopy(new))
        self.assertEqual(match(recency="LATEST_SETTLED_RECEIVED"),[])
        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIVED_RECENCY"):
            match(recency="latest_world")
        row["own_received_course_history"]=[old]
        self.assertEqual(match(material_delivery="NONE_DELIVERED",recency="LATEST_SETTLED_RECEIVED"),["fresh"])

    def test_actual_received_meal_delivery_conditions_later_election(self):
        if not supports_course_election(ConstitutiveRuntime):
            self.skipTest("exact native C56 owner required")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.prospective_course_selection import prospective_course_packet
        from um_sorok_organism.prospective_course_statement import notice_ref
        for stock,expected,inspect in ((2,"FULL_DELIVERY",True),(1,"PARTIAL_DELIVERY",True),
                                      (0,"NONE_DELIVERED",True),(0,"NONE_DELIVERED",False)):
            with self.subTest(stock=stock,inspect=inspect),TemporaryDirectory() as d:
                phase="acquire";seen=[]
                selector=dict(SELECTOR,received_course_match={"status":"ELECTED_AND_ALLOCATED","material_delivery":expected})
                def model(task,p):
                    if task=="actor_attempt":
                        if phase=="inspect":
                            if inspect:
                                q,=[x for x in p["practical_options"] if x.get("grounds_status")=="ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK"]
                                return {"task":task,"practical_option_id":q["option_id"]}
                            return {"task":task,"action":"WAIT"}
                        q=[x for x in p["practical_options"] if x["operation"]=="EAT" and x.get("project_id")=="own-meals"
                           and x.get("selected_self_meal_source") in (None,"GIVER_HELD_FOOD")]
                        return {"task":task,"practical_option_id":q[0]["option_id"]} if q else {"task":task,"action":"WAIT"}
                    if task=="development":
                        for q in p.get("historically_possible_recurrent_routines",[]):
                            if phase=="acquire" and q["basis"]["operation"]=="EAT":
                                return {"task":task,"candidates":[{"kind":"ACQUIRE_RECURRENT_ROUTINE","basis":q["basis"],
                                    "window_days":90,"hours_per_active_day":1.,"provisional_exposure_fraction":1.,"food_units_per_active_day":1.}]}
                        return {"task":task,"candidates":[]}
                    if task=="prospective_course_election":
                        if phase=="later":
                            result=ConditionalPolicy({"mother":{"course_election":[selector]}}).propose(task,p)
                            seen.append(result)
                            return result
                        return {"task":task,"selected_option_ids":[q["option"]["option_id"] for q in p["options"]]}
                    if task=="expression":return {"task":task,"surface":"Ordinary life."}
                    raise AssertionError(task)
                rt=ConstitutiveRuntime(str(Path(d)/"native.db"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=stock+3
                    desk=notice_ref("home");w["sites"]["home"]["prospective_course_statement_notice_ref"]=desk
                    w["public_notices"]=[{"id":desk,"location":"home","public":True,"origin_rule_ref":"home",
                                         "public_text":"Own course statements.","public_terms":["own_course_inquiry"]}]
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    for _ in range(3):self.assertEqual(rt.step("mother")["attempt"],"EAT")
                    phase="initial";first=rt.background(2,[],electing_actor_ids=["mother"])
                    settled,=first["prospective_course_material_settlements"];outcome,=settled["outcomes"]
                    self.assertEqual(outcome["status"],"ELECTED_AND_ALLOCATED")
                    self.assertEqual(rt.ledger.world()[1]["material_self_meal_periods"][-1]["consumed_food_units"],stock)
                    def packet():
                        return prospective_course_packet(rt.ledger.world()[1],rt.ledger.actor("mother")[1],2)
                    self.assertEqual(bind_course_election("mother",packet(),[selector]),[])
                    source=outcome["source_ref"];cut_before=rt.ledger.world()[1]["clock"]
                    phase="inspect";self.assertEqual(rt.step("mother")["attempt"],"INSPECT" if inspect else "WAIT")
                    p=packet();q,=p["options"]
                    cut_after=rt.ledger.world()[1]["clock"]
                    with TemporaryDirectory() as journal:
                        owner=ModernDevelopmentOwner(rt,"mother",Path(journal)/"reads.db",sourcefree_attested=True)
                        try:
                            ask={"kind":"ACTOR_COURSE_HISTORY","actor":"mother","source_ref":source,"as_of_clock":cut_after}
                            prior=owner.snapshot()
                            now,old=owner.resolve_analytic_reads([ask,dict(ask,as_of_clock=cut_before)])
                            self.assertEqual(now["value"]["rows"],q.get("own_received_course_history",[]))
                            self.assertEqual(old["value"]["rows"],[])
                            self.assertEqual(now["source"]["current_state"],prior.state_hash)
                            self.assertEqual(now["source"]["domain_digest"],owner.context()["actor_contexts"]["mother"]["exact_analytic_domain_index"]["projects"]["digest"])
                            ctx=owner.context([ask])
                            self.assertEqual(ctx["selected_exact_analytic_reads"],[now])
                            from modern_generation_port_r28 import bind_checkpoint_course_sources
                            def bind(sel,context=ctx):
                                return bind_checkpoint_course_sources({"context":context},{"prospective":[
                                    {"circumstances":{"policies":{"mother":{"course_election":[sel]}}}}]},owner)
                            named=dict(selector,source_ref=source)
                            self.assertEqual(bind(named),1) # unnamed future receipt may still occur
                            explicit=deepcopy(named)
                            explicit["received_course_match"]["elected_course_ref"]=outcome["option_id"]
                            if inspect:
                                receipt,=now["value"]["rows"]
                                explicit["received_course_match"]["statement_event_ref"]=receipt["statement_event_ref"]
                                self.assertEqual(bind(explicit),1)
                                forged=deepcopy(ctx)
                                forged["selected_exact_analytic_reads"][0]["value"]["rows"]=[]
                                with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIPT_READ_DIVERGENCE"):
                                    bind(explicit,forged)
                            else:
                                with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIPT_NOT_ISSUED"):
                                    bind(explicit)
                            wrong=deepcopy(explicit);wrong["received_course_match"]["elected_course_ref"]="forged"
                            with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIPT_NOT_ISSUED"):
                                bind(wrong)
                            del explicit["source_ref"]
                            with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_RECEIPT_SOURCE_REQUIRED"):
                                bind(explicit)
                            self.assertEqual(owner.snapshot(),prior)
                            for bad in (dict(ask,actor="father"),dict(ask,source_ref="unknown")):
                                with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_SOURCE_NOT_ISSUED"):
                                    owner.resolve_analytic_reads([bad])
                            with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_ANALYTIC_READ"):
                                owner.resolve_analytic_reads([dict(ask,as_of_clock=cut_after+1)])
                        finally:owner.close()
                    self.assertEqual(bind_course_election("mother",p,[selector]),[q["option"]["option_id"]] if inspect else [])
                    wrong=deepcopy(selector);wrong["received_course_match"]["material_delivery"]="NONE_DELIVERED" if expected!="NONE_DELIVERED" else "FULL_DELIVERY"
                    self.assertEqual(bind_course_election("mother",p,[wrong]),[])
                    phase="later";result=rt.background(2,[],electing_actor_ids=["mother"])
                    settle,=result["prospective_course_material_settlements"];later,=settle["outcomes"]
                    self.assertEqual(later["status"],"ELECTED_AND_ALLOCATED" if inspect else "NOT_ELECTED")
                    self.assertEqual(len(seen),1)
                    if inspect:
                        # A later actual period changes the archive but not
                        # the actor's received history before another inquiry.
                        latest=deepcopy(selector);latest["received_course_match"]["recency"]="LATEST_SETTLED_RECEIVED"
                        p=packet();q,=p["options"]
                        self.assertEqual(bind_course_election("mother",p,[latest]),[q["option"]["option_id"]])
                        old_ref=q["own_received_course_history"][-1]["course"]["elected_course_ref"]
                        phase="inspect";self.assertEqual(rt.step("mother")["attempt"],"INSPECT")
                        p=packet();q,=p["options"]
                        self.assertEqual(len(q["own_received_course_history"]),2)
                        self.assertEqual(bind_course_election("mother",p,[latest]),
                            [q["option"]["option_id"]] if stock==0 else [])
                        old=deepcopy(selector);old["received_course_match"]["elected_course_ref"]=old_ref
                        self.assertEqual(bind_course_election("mother",p,[old]),[q["option"]["option_id"]])
                    self.assertTrue(rt.verify()["valid"])
                finally:rt.close()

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

    def test_actual_meal_source_conditional_and_live_index(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection
        for source in ("GIVER_HELD_FOOD","SHARED_SITE_FOOD"):
            with self.subTest(source=source),TemporaryDirectory() as d:
                self_test=self;seen=[]
                def model(task,p):
                    if task=="actor_attempt":
                        if p["actor"]["id"]!="mother":return {"task":task,"action":"WAIT"}
                        rows=[q for q in p["practical_options"] if q.get("project_id")=="own-meals"
                              and q.get("selected_self_meal_source")==source]
                        q,=rows;idx={"selection":{"roster":"practical_options","index":p["practical_options"].index(q)}}
                        expected={"task":task,"practical_option_id":q["option_id"]}
                        self_test.assertEqual(expand_actor_attempt_selection(p,{"task":task,**idx}),expected)
                        live=expand_live_principal_selection({"principal":"mother","principal_packet":p,"peer_tips":{}},
                            {"principal_selection":idx,"principal_policy":{}})
                        self_test.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),expected)
                        bad=deepcopy(p);bad["situated"]["candidate_actions"]=[]
                        with self_test.assertRaisesRegex(ValueError,"FOOD_SOURCE_UNBOUND"):
                            expand_actor_attempt_selection(bad,{"task":task,**idx})
                        seen.append(q["option_id"]);return expected
                    if task=="development":return {"task":task,"candidates":[]}
                    if task=="expression":return {"task":task,"surface":"A meal."}
                    raise AssertionError(task)
                rt=ConstitutiveRuntime(str(Path(d)/"native.db"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=2
                    w["sites"]["home"].update(food=3,shared_household_food=True,provisioning_rule="PROPORTIONAL_DECLARED_CLAIMS_R1")
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    self.assertEqual(rt.step("mother")["attempt"],"EAT")
                    after=rt.ledger.world()[1]
                    self.assertEqual(after["holdings"]["mother"]["food"],1 if source=="GIVER_HELD_FOOD" else 2)
                    self.assertEqual(after["sites"]["home"]["food"],3 if source=="GIVER_HELD_FOOD" else 2)
                    self.assertEqual(len(seen),1);self.assertTrue(rt.verify()["valid"])
                finally:rt.close()

    def test_acquire_then_elect_within_one_checkpoint(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.prospective_course_selection import prospective_course_packet
        for acquire in (True,False):
            with self.subTest(acquire=acquire),TemporaryDirectory() as d:
                root=Path(d);rt=ConstitutiveRuntime(str(root/"native.db"))
                gen=None;owner=None
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=5
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    self.assertFalse(prospective_course_packet(rt.ledger.world()[1],rt.ledger.actor("mother")[1],2)["options"])
                    owner=ModernDevelopmentOwner(rt,"mother",root/"owner.db",sourcefree_attested=True)
                    before=owner.snapshot()
                    eat={"actions":[{"action":"EAT","option_match":{"project_id":"own-meals","selected_self_meal_source":"GIVER_HELD_FOOD"}},
                         {"action":"EAT","option_match":{"project_id":"own-meals","grounds_status":"AVAILABLE_SINGLE_PROJECT_COURSE"}}],
                         "formation":{"base":"NONE","rules":[{"offer":"historically_possible_recurrent_routines",
                           "construct":"RECURRENT_ROUTINE","match":{"basis":{"operation":"EAT","project_ref":"own-meals"}},
                           "augment":{"window_days":90,"hours_per_active_day":1.,"provisional_exposure_fraction":1.,
                                      "food_units_per_active_day":1.}}] if acquire else []}}
                    later={"actions":[{"action":"WAIT"}],"formation":{"base":"NONE","rules":[]},"course_election":[SELECTOR]}
                    events=[EventProposal(str(i),before.clock+i,"CONTINUE_ACTOR_LIFE",(owner.source_ref,),("mother",),
                            {"policies":{"mother":eat}}).document() for i in (1,2,3)]
                    events.append(EventProposal("future-course",before.clock+6,"CONTINUE_ACTOR_LIFE",(owner.source_ref,),("mother",),
                            {"policies":{"mother":later}},{"mode":"ACTUAL","span":2}).document())
                    class Mock:
                        def call(self,request):
                            return {"retrospective":None,"prospective":events}
                    gen=ModernGeneration(owner,Mock(),root/"batch.sqlite",root/"cycle.json")
                    batch=gen.bootstrap()
                    self.assertEqual(len(batch["records"]),4)
                    final=batch["records"][-1]["objective"]["interval"]
                    election,=final["prospective_course_policy_elections"]
                    self.assertEqual(len(election["selected_option_ids"]),int(acquire))
                    w=rt.ledger.world()[1]
                    self.assertEqual(w["holdings"]["mother"]["food"],0 if acquire else 2)
                    self.assertTrue(rt.verify()["valid"])
                finally:
                    if gen:gen.close()
                    elif owner:owner.close()
                    rt.close()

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
        for mode,stock in [("full",2),("empty",0),("abstain",2),("overbooked",2),("batch",2),("batch-empty",0),("batch-sonnet",2),("batch-deep",0)]:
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
                    ctx=owner.context();self.assertEqual(ctx["native_course_election_max_span"],30)
                    named=dict(SELECTOR,source_ref=option["option"]["source_ref"])
                    from modern_generation_port_r28 import bind_checkpoint_course_sources
                    def source_response(selector,actor="mother"):
                        return {"prospective":[{"circumstances":{"policies":{actor:{"course_election":[selector]}}}}]}
                    req={"context":ctx}
                    self.assertEqual(bind_checkpoint_course_sources(req,source_response(named),owner),1)
                    for bad in (dict(named,source_ref="forged"),dict(named,project_ref="other"),dict(named,operation="REST"),dict(named,location="elsewhere")):
                        with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_SOURCE_NOT_ISSUED"):
                            bind_checkpoint_course_sources(req,source_response(bad),owner)
                    with self.assertRaisesRegex(RecursionRefusal,"GEN_COURSE_SOURCE_NOT_ISSUED"):
                        bind_checkpoint_course_sources(req,source_response(named,"father"),owner)
                    pol={"course_election":[] if mode=="abstain" else [named],"actions":[{"action":"WAIT"}],
                         "formation":{"base":"NONE","rules":[]}}
                    proposal=EventProposal("ordinary",before.clock+3,"CONTINUE_ACTOR_LIFE",(owner.source_ref,),("mother",),
                                          {"policies":{"mother":pol},"period_ref":"baseline"},{"mode":"ACTUAL","span":2})
                    if mode in ("batch","batch-empty","batch-sonnet","batch-deep"):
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
                                item,=history["events"];self_outer.assertEqual(item["event_id"],prev["events"][0]["event_id"])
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
                        mock=MockCheckpoint();provider=mock
                        if mode in ("batch-sonnet","batch-deep"):
                            from dataclasses import replace
                            from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
                            from um_sorok_organism.inference_handoffs import expand_checkpoint_wire_request
                            from um_sorok_organism.live_psychological_llm import ExplicitDevelopmentalCheckpointProvider
                            profile=replace(SONNET if mode=="batch-sonnet" else DEEP,
                                            checkpoint_scaffold=True,checkpoint_principal_policy=mode=="batch-deep",
                                            checkpoint_context_reuse=True,checkpoint_situated_reuse=True)
                            def transport(wire):
                                req=expand_checkpoint_wire_request(body(wire))
                                native=mock.call(req);ret=native["retrospective"];pros=native["prospective"]
                                if pros is not None:
                                    self.assertIn("OPTIONAL NATIVE COURSE ELECTION",system(wire))
                                else:self.assertIn("ACTUAL AGGREGATE COURSE HISTORY",system(wire))
                                semantic=None
                                if pros is not None:
                                    semantic=[]
                                    for row in pros:
                                        principal=row["participants"][0];c=deepcopy(row["circumstances"])
                                        item={"principal":principal,"operation":row["operation"],"circumstances":c}
                                        if row.get("interval"):item["span"]=row["interval"]["span"]
                                        if profile.checkpoint_principal_policy:
                                            policies=c.pop("policies")
                                            item["principal_policy"]=policies.pop(principal,None)
                                            if policies:item["other_policies"]=[{"actor":a,"policy":p} for a,p in policies.items()]
                                        semantic.append(item)
                                return reply(profile,{"retrospective":None if ret is None else [i["interpretations"] for i in ret["impressions"]],
                                                      "prospective":semantic})
                            provider=ExplicitDevelopmentalCheckpointProvider(**opts(profile),
                                sourcefree_checkpoint_attested=True,transport=transport)
                        generation=ModernGeneration(owner,provider,root/"batch.sqlite",root/"cycle.json")
                        batch=generation.bootstrap()
                        row=batch["records"][0];objective=row["objective"];consequences=row["consequences"]
                        self.assertEqual(len(batch["records"]),3)
                        self.assertEqual(owner.checkpoint_receipts()[0]["prospective_course_source_count"],1)
                        generation.finish();handoff=generation.terminal_handoff()
                        self.assertTrue(generation.engine.verify());self.assertEqual(calls,["BOOTSTRAP","TERMINAL"])
                        if mode in ("batch-sonnet","batch-deep"):
                            receipts=provider.usage_snapshot()["receipts"]
                            self.assertEqual(len(receipts),2)
                            self.assertTrue(all(q["transport"]=="MOCK" and q["attempts"]==1 for q in receipts))
                            self.assertTrue(all(q["checkpoint_response_abi"]==("PRINCIPAL_POLICY_V2" if mode=="batch-deep" else "SEMANTIC_DECISIONS_V1") for q in receipts))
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
                    if mode in ("full","empty","batch","batch-empty","batch-sonnet","batch-deep"):
                        self.assertEqual(own["actual_own_material_delivery"]["consumed_food_units"],stock)
                    else:self.assertNotIn("actual_own_material_delivery",own)
                    after=rt.ledger.world()[1]
                    if mode in ("full","empty","batch","batch-empty","batch-sonnet","batch-deep"):
                        meal,=after["material_self_meal_periods"];self.assertEqual(meal["consumed_food_units"],stock)
                        self.assertEqual(actual["period"]["processes"][0]["ordinary_own_course_option_ref"],option["option"]["option_id"])
                    else:
                        self.assertFalse(after.get("material_self_meal_periods"))
                        self.assertEqual(after["holdings"]["mother"]["food"],stock)
                    if mode not in ("batch","batch-empty","batch-sonnet","batch-deep"):self.assertEqual(owner.realize("ordinary-operation",proposal,before),out)
                    if mode=="batch":
                        from modern_generation_port_r28 import link_actual_live_interval,validate_actual_live_link
                        # Actual existing native independent aggregate entry,
                        # using a local conditional policy, not a new live grant.
                        old=rt.semantic
                        try:
                            rt.semantic=ValidatingSemanticService(ConditionalPolicy({"mother":{"course_election":[named]}}))
                            live=rt.background(1,[],electing_actor_ids=["mother"])
                        finally:rt.semantic=old
                        link=link_actual_live_interval(rt,handoff,root/"cycle.json")
                        self.assertTrue(validate_actual_live_link(rt,link))
                        result,=link["course_results_analyst_only"]
                        self.assertEqual(result["native_receipt"],live["receipt"])
                        self.assertEqual(result["by_actor"]["mother"]["outcomes"][0]["actual_own_material_delivery"]["consumed_food_units"],0)
                        self.assertEqual(link["events"][0]["actor_accessible"],{})
                        for mutate in ("omit","delivery"):
                            bad=deepcopy(link)
                            if mutate=="omit":bad.pop("course_results_analyst_only")
                            else:bad["course_results_analyst_only"][0]["by_actor"]["mother"]["outcomes"][0]["actual_own_material_delivery"]["consumed_food_units"]=1
                            with self.assertRaisesRegex(RecursionRefusal,"GEN_LIVE_LINK_COURSE_RESULT_DIVERGENCE"):
                                validate_actual_live_link(rt,bad)
                        resumed=ModernDevelopmentOwner(rt,"mother",root/"resumed.sqlite",sourcefree_attested=True,continuity_link=link)
                        try:self.assertEqual(resumed.context()["prior_generation_and_live_ancestry"],link)
                        finally:resumed.close()
                    self.assertTrue(rt.verify()["valid"])
                finally:
                    if generation:generation.close()
                    elif owner:owner.close()
                    rt.close()

    def test_actual_election_on_qualified_continuity_cuts(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from test_h42_m2_dependent_care import fixture
        from um_sorok_organism.routine_sources import acquired_routine_processes
        from modern_generation_port_r28 import separate_dynamic_election_sources
        def model(task,p):
            if task=="actor_attempt":
                rows=[q for q in p["practical_options"] if q["operation"]=="EAT"
                      and q["project_id"]=="own-meals" and q.get("selected_self_meal_source") in (None,"GIVER_HELD_FOOD")]
                return {"task":task,"practical_option_id":rows[0]["option_id"]} if rows else {"task":task,"action":"WAIT"}
            if task=="development":
                for q in p.get("historically_possible_recurrent_routines",[]):
                    if q["basis"]["operation"]=="EAT":
                        return {"task":task,"candidates":[{"kind":"ACQUIRE_RECURRENT_ROUTINE","basis":q["basis"],
                          "window_days":90,"hours_per_active_day":1.,"provisional_exposure_fraction":1.,
                          "food_units_per_active_day":1.}]}
                return {"task":task,"candidates":[]}
            if task=="expression":return {"task":task,"surface":"Ordinary life."}
            raise AssertionError(task)
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                root=Path(d);rt=ConstitutiveRuntime(str(root/"native.db"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                owner=None
                try:
                    w,actors=fixture();w["holdings"]["mother"]["food"]=8
                    next(a for a in actors if a["id"]=="mother")["projects"].append(
                        {"id":"own-meals","object":"own nourishment","means":["EAT"],"status":"active"})
                    rt.ledger.initialize(w,actors)
                    for _ in range(3):self.assertEqual(rt.step("mother")["attempt"],"EAT")
                    # Force an independent sign expiry inside the aggregate
                    # surface; the native continuity owner must retain the cut.
                    rt.cue(kind="ordinary_contact",tags=["temporary"],lasting_ticks=1)
                    w=rt.ledger.world()[1];meal,=[q for q in acquired_routine_processes(w) if q["kind"]=="QUALIFIED_SELF_MEAL"]
                    people=rt.ledger.actors()
                    self.assertEqual(separate_dynamic_election_sources(w,people,1,[meal],set(),["mother"]),[])
                    self.assertEqual(separate_dynamic_election_sources(w,people,1,[meal],{meal["source_ref"]},["mother"]),[meal])
                    self.assertEqual(separate_dynamic_election_sources(w,people,1,[meal],set(),["father"]),[meal])
                    owner=ModernDevelopmentOwner(rt,"mother",root/"owner.db",sourcefree_attested=True,qualified_interval_cuts=True)
                    before=owner.snapshot();pol={"course_election":[SELECTOR] if elect else [],
                        "actions":[{"action":"WAIT"}],"formation":{"base":"NONE","rules":[]}}
                    proposal=EventProposal("cut",before.clock+5,"CONTINUE_ACTOR_LIFE",(owner.source_ref,),("mother",),
                        {"policies":{"mother":pol}},{"mode":"ACTUAL","span":4})
                    result=owner.realize("cut",proposal,before)
                    rows=result.objective["interval"]["segments"]
                    self.assertGreaterEqual(len(rows),2)
                    self.assertEqual(sum(q["period"]["end"]-q["period"]["start"] for q in rows),4)
                    for period in rows:
                        settlement,=period["prospective_course_material_settlements"]
                        outcome,=settlement["outcomes"]
                        self.assertEqual(outcome["status"],"ELECTED_AND_ALLOCATED" if elect else "NOT_ELECTED")
                        self.assertEqual(len([q for q in period["period"]["processes"] if q["source_ref"]==meal["source_ref"]]),int(elect))
                    after=rt.ledger.world()[1]
                    self.assertEqual(after["holdings"]["mother"]["food"],1 if elect else 5)
                    self.assertEqual(result.consequences["remote_calls_during_event"],0)
                    self.assertTrue(rt.verify()["valid"])
                    print("IE_CUT_ELECTION",{"elected":elect,"segments":len(rows),"food":after["holdings"]["mother"]["food"]},flush=True)
                finally:
                    if owner:owner.close()
                    rt.close()

    def test_actual_received_course_revision_through_existing_compiler(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from unittest.mock import patch
        import h94_detached_m1_received_course_revision as owner
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection
        counts={"election":0,"inquiry":0,"revision":0,"adverse":0}
        self_test=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p);aid=p.get("actor",{}).get("id")
                if task=="prospective_course_election":
                    refs=native["selected_option_ids"];rows=[q for q in p["options"] if q["option"]["option_id"] in refs]
                    if len(rows)!=len(refs):return native
                    selectors=[{"scope":q["scope"],**{k:q["option"][k] for k in ("project_ref","operation","source_ref")}} for q in rows]
                    for q,selector in zip(rows,selectors):
                        history=q.get("own_received_course_history",[])
                        if not history:continue
                        receipt=history[-1];course=receipt["course"]
                        guarded={**selector,"psychodynamic_status":q["psychodynamic_status"],
                                 "received_course_match":{"status":course["status"],"elected_course_ref":course["elected_course_ref"],
                                     "statement_event_ref":receipt["statement_event_ref"]}}
                        self_test.assertEqual(bind_course_election(aid,p,[guarded]),[q["option"]["option_id"]])
                        absent=deepcopy(p)
                        for row in absent["options"]:row.pop("own_received_course_history",None)
                        self_test.assertEqual(bind_course_election(aid,absent,[guarded]),[])
                        forged=deepcopy(guarded);forged["received_course_match"]["statement_event_ref"]="not-received"
                        self_test.assertEqual(bind_course_election(aid,p,[forged]),[])
                        counts["guarded"]=counts.get("guarded",0)+1
                    pol={"course_election":selectors};policy_check(pol)
                    out=ConditionalPolicy({aid:pol}).propose(task,p)
                    self_test.assertEqual(set(out["selected_option_ids"]),set(refs));counts["election"]+=1;return out
                if task=="actor_attempt":
                    rows=[q for q in p.get("practical_options",[]) if q["option_id"]==native.get("practical_option_id")
                          and q.get("grounds_status")=="ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK"]
                    if not rows:return native
                    q,=rows
                    pol={"actions":[{"action":"INSPECT","option_match":{"grounds_status":q["grounds_status"],
                        "world_request":q["world_request"]}},{"action":"WAIT"}]}
                    policy_check(pol);out=ConditionalPolicy({aid:pol}).propose(task,p)
                    self_test.assertEqual(out,native);counts["inquiry"]+=1
                    indexed={"selection":{"roster":"practical_options","index":p["practical_options"].index(q)}}
                    self_test.assertEqual(expand_actor_attempt_selection(p,{"task":task,**indexed}),native)
                    live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                         {"principal_selection":indexed,"principal_policy":{}})
                    self_test.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),native)
                    bad=deepcopy(p);bad["accessible"]["cues"]=[c for c in bad["accessible"]["cues"] if c.get("id")!=q["notice_presence_ref"]]
                    self_test.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad),{"task":task,"action":"WAIT"})
                    with self_test.assertRaisesRegex(ValueError,"COURSE_DESK_UNBOUND"):
                        expand_actor_attempt_selection(bad,{"task":task,**indexed})
                    return out
                if task=="development":
                    for c in native["candidates"]:
                        b=c.get("basis",{});s=b.get("own_course_statement_basis")
                        if c.get("kind")!="REVISE_RECURRENT_ROUTINE" or not s:continue
                        offers=p.get("historically_possible_routine_revisions",[])
                        rows=[q for q in offers if q["basis"]==b]
                        if not rows:
                            counts["adverse"]+=1;return native # retain actual native forged-basis arm
                        q,=rows
                        rule={"offer":"historically_possible_routine_revisions","construct":"RECURRENT_ROUTINE_REVISION",
                              "match":{"basis":{"routine_ref":b["routine_ref"],"own_course_statement_basis":{
                                  "course":{"source_ref":b["routine_ref"],"status":s["course"]["status"]}}}},
                              "augment":{k:v for k,v in c.items() if k not in ("kind","basis")}}
                        pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                        out=ConditionalPolicy({aid:pol}).propose(task,p)
                        self_test.assertEqual(out["candidates"],[c]);counts["revision"]+=1
                        bad=deepcopy(p);bad["experience"]["perceived_cues"]=[cue for cue in bad["experience"]["perceived_cues"] if cue.get("id")!=s["statement_cue_ref"]]
                        self_test.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["candidates"],[])
                        return out
                return native
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult()
            owner.DetachedReceivedCourseRevision("test_own_material_consequence_can_change_actual_acquired_course").run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["election"],0);self.assertGreater(counts["inquiry"],0)
        self.assertEqual(counts["revision"],2);self.assertEqual(counts["adverse"],1)
        self.assertGreater(counts.get("guarded",0),0)
        print("IE_RECEIVED_COURSE",counts,flush=True)

    def test_profiled_direct_election_exact_native_owner(self):
        if not __import__("inspect").signature(ConstitutiveRuntime.background).parameters.get("electing_actor_ids"):
            self.skipTest("exact native C56 owner required")
        from unittest.mock import patch
        import h95_detached_m1_ordinary_own_course as owner
        from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
        from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider
        from um_sorok_organism.inference_handoffs import active_handoffs
        task="prospective_course_election";self_test=self
        for profile in (SONNET,DEEP):
            seen=[]
            class ProfiledElection(CallbackLLMProvider):
                def __init__(self,callback):
                    super().__init__(callback)
                    self.profiled=ExplicitJSONLLMProvider(**opts(profile),transport=self.mock)
                    self.expected=None
                def mock(self,wire):
                    packet=self.expected
                    self_test.assertEqual(body(wire),{"task":task,"actor_source_packet":packet})
                    self_test.assertIn("zero to eight distinct exact",system(wire))
                    seen.append(packet["actor"]["id"])
                    return reply(profile,self.fn(task,packet))
                def propose(self,kind,packet):
                    if kind!=task:return super().propose(kind,packet)
                    self.expected=packet
                    result=self.profiled.propose(kind,packet)
                    receipt=self.profiled.usage_snapshot()["receipts"][-1]
                    self_test.assertEqual(receipt["handoff_ids"],list(active_handoffs(kind,packet)))
                    self_test.assertEqual(receipt["transport"],"MOCK")
                    self_test.assertEqual(receipt["attempts"],1)
                    return result
            with patch.object(owner,"CallbackLLMProvider",ProfiledElection):
                result=unittest.TestResult()
                owner.IndependentOrdinaryOwnCourse("test_own_acquired_meal_election_spends_ordinary_time_and_food").run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
            self.assertGreaterEqual(len(seen),4);self.assertTrue(all(a=="mother" for a in seen))
            packet={"actor":{"id":"mother"},"options":[{"option":{"option_id":"issued"}}]}
            provider=ExplicitJSONLLMProvider(**opts(profile),transport=lambda w:reply(profile,{"task":task,"selected_option_ids":["forged"]}))
            with self.assertRaisesRegex(ValueError,"REMOTE_MODEL_UNISSUED_PROSPECTIVE_COURSE"):
                provider.propose(task,packet)
