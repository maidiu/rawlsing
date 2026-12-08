"""C54: one continuing material/relational/developmental history.
Actual labor, separate consent, finite funds, care, mobility, bodily possibility,
child activity and optional formation. Authored premises/controlled choices;
not autonomous behavior, live generation or empirical calibration.
"""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from modern_generation_port_r28 import ConditionalPolicy, policy_check, current_received_care_offer, current_bodily_support_options
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY, history as body_history
from um_sorok_organism.material_provisioning import RECOVERY_PRODUCTION_POLICY
from um_sorok_organism.ordinary_mobility import SUPERVISION_POLICY
from um_sorok_organism.dependent_care import active_grant, history as care_history
from um_sorok_organism.care_compensation import POLICY, statement_notice_ref
from um_sorok_organism.organism import eligible
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.inference_handoffs import expand_live_principal_selection
from test_h42_m2_dependent_care import fixture, do, offer

TERMS="RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING"
class ReciprocalMaterialLife(unittest.TestCase):
    def arm(self,mode):
        ctl={"phase":"response","end":None}
        served=mode not in ("grant_only","declined")
        produced=mode!="no_input"
        funded=mode!="unfunded"
        support=served and produced and funded and mode!="abstain"
        formed=support and mode!="nonformation"
        def cb(task,p):
            aid=p.get("actor",{}).get("id")
            if task=="expression":return {"task":task,"surface":"Ordinary life."}
            if task=="actor_attempt":
                if aid=="neighbor" and ctl["phase"]=="response":
                    op="DECLINE_DEPENDENT_CARE" if mode=="declined" else "ACCEPT_DEPENDENT_CARE"
                    rule={"action":op,"pool":"practical_options","option_match":{"grounds_status":"ACTOR_LOCAL_DEPENDENT_CARE_COURSE","binding_status":TERMS,"project_id":None},
                          "received_care_offer":{"source_actor":"mother","care_child_ref":"nadia","care_program_ref":"nursery"}}
                    policy={"actions":[rule]};policy_check(policy)
                    rows=[q for q in p["practical_options"] if q.get("binding_status")==TERMS and q["operation"]==op]
                    qualified=current_received_care_offer(p,rule,aid,rows)
                    self.assertEqual(len(qualified),1)
                    q=qualified[0]
                    self.assertEqual(q["care_offer_terms"]["compensation"]["per_act"],.5)
                    self.assertNotIn("payer_opening",str(q))
                    bad=deepcopy(q);bad["care_offer_terms"]["compensation"]["per_act"]=99
                    self.assertEqual(current_received_care_offer(p,rule,aid,[bad]),[])
                    bad=deepcopy(q);bad["as_of_clock"]-=1
                    self.assertEqual(current_received_care_offer(p,rule,aid,[bad]),[])
                    bad=deepcopy(p);bad["practical_options"].append(deepcopy(q))
                    self.assertEqual(current_received_care_offer(bad,rule,aid,[q]),[])
                    want={"task":task,"practical_option_id":q["option_id"]}
                    self.assertEqual(ConditionalPolicy({aid:policy}).propose(task,p),want)
                    response={"principal_selection":{"selection":{"roster":"practical_options","index":p["practical_options"].index(q)}},"principal_policy":{"formation":{"base":"NONE","rules":[]}}}
                    compiled=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},response)["policies"]
                    self.assertEqual(ConditionalPolicy(compiled).propose(task,p),want)
                    return want
                if aid=="neighbor" and ctl["phase"]=="support":
                    rows=[q for q in p["practical_options"] if q.get("operation")=="USE_BODILY_SUPPORT" and q.get("world_request",{}).get("addressed_party_ref")=="nadia"]
                    good=current_bodily_support_options(p,aid,rows)
                    self.assertEqual(len(good),int(produced))
                    if good and mode!="abstain":
                        q=good[0];selection={"roster":"practical_options","index":p["practical_options"].index(q)}
                        response={"principal_selection":{"selection":selection},"principal_policy":{"formation":{"base":"NONE","rules":[]}}}
                        compiled=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},response)["policies"]
                        return ConditionalPolicy(compiled).propose(task,p)
                    return {"task":task,"action":"WAIT"}
                if aid=="neighbor" and ctl["phase"]=="inquiry":
                    rows=[q for q in p["practical_options"] if q.get("grounds_status")=="ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE" and q["world_request"]["material_object_ref"]==ctl["notice"]]
                    self.assertEqual(len(rows),1)
                    q=rows[0];self.assertIsNone(q["project_id"])
                    self.assertNotIn("Own care compensation statements",str(q))
                    response={"principal_selection":{"selection":{"roster":"practical_options","index":p["practical_options"].index(q)}},"principal_policy":{"formation":{"base":"NONE","rules":[]}}}
                    compiled=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},response)["policies"]
                    return ConditionalPolicy(compiled).propose(task,p)
                if aid=="nadia" and ctl["phase"]=="trial":
                    q=[v for v in p.get("possible_end_trials",[]) if v.get("operation")=="EAT" and v.get("possible_end_ref")==ctl["end"]]
                    self.assertEqual(len(q),1)
                    return {"task":task,"possible_end_trial_id":q[0]["trial_id"]}
                if aid=="nadia" and ctl["phase"] in ("notice","takeup"):
                    q=[v for v in p["practical_options"] if v.get("operation")=="EAT" and v.get("project_id") is None and v.get("world_request",{}).get("addressed_party_ref") is None and v.get("world_request",{}).get("material_object_ref") is None and not v.get("selected_self_meal_source")]
                    return {"task":task,"practical_option_id":q[0]["option_id"]} if q else {"task":task,"action":"WAIT"}
                return {"task":task,"action":"WAIT"}
            if task=="development":
                c=[];ex=p["experience"]
                if aid=="nadia" and ctl["phase"]=="notice":
                    signs=[v for v in ex.get("perceived_cues",[]) if v.get("kind")=="performed_eat" and v.get("source_actor")==aid]
                    if signs:c=[{"kind":"NOTICE_POSSIBLE_END","perceived_cue_ref":signs[0]["id"],"possible_object":"Obtain nourishment through my own eating","possible_means":["EAT"],"cue_terms":["own_food_available"]}]
                elif aid=="nadia" and ctl["phase"]=="takeup" and formed:
                    if ex.get("own_action")=="EAT" and ex.get("status")=="PERFORMED":
                        ends=[e for e in p["actor_possible_ends"] if e["id"]==ctl["end"] and e["status"]=="POSSIBLE_NOT_ACQUIRED_MOTIVE"]
                        self.assertEqual(len(ends),1)
                        e=ends[0];trials=[t for t in e.get("trial_history",[]) if t["operation"]=="EAT" and t["actor_experienced_status"]=="PERFORMED"]
                        self.assertEqual(len(trials),1)
                        self.assertNotEqual(trials[0]["experience_ref"],ex["ref"])
                        sel=ex.get("own_practical_selection") or {}
                        self.assertEqual(sel.get("selected_project_refs"),[])
                        self.assertIsNone(sel.get("possible_end_trial"))
                        signs=[z for z in ex.get("perceived_cues",[]) if z["kind"]=="performed_eat" and z.get("source_actor")==aid]
                        self.assertEqual(len(signs),1)
                        c=[{"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":e["id"],"means":["EAT"],"priority":.32,"later_perceived_cue_ref":signs[0]["id"]}]
                return {"task":task,"candidates":c}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"life");r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,people=fixture();s=w["sites"]["workshop"];s.pop("food_production")
                s.update(stock=float(produced),recovery_stock=0.)
                s["recovery_production"]={"id":"support-work","source_ref":"authored-material-conversion","controller":"workshop_steward","policy":RECOVERY_PRODUCTION_POLICY,"effective_from":0,"units_per_work_beat":1.,"units_per_work_hour":1.}
                s["bodily_support"]={"id":"warm-recovery","source_ref":"authored-material-support","policy":REPLENISH_POLICY,"controller":"workshop_steward","opening_stock":0.,"unit_price":.25,"illness_relief_per_use":0.,"replenishment":{"rest":.4,"comfort":.4},"dependent_support":True,"publicly_present":True}
                w["dependent_mobility_authorities"]["nadia"].update(caregivers=["mother"],supervised_departure={"policy":SUPERVISION_POLICY,"max_care_age_beats":4})
                program=w["dependent_care_programs"]["nursery"];ref=statement_notice_ref(program)
                program.update(duration=20,care_compensation={"policy":POLICY,"payer":"workshop_steward","per_act":.5,"statement_notice_ref":ref})
                w["public_notices"]=[{"id":ref,"location":"workshop","public":True,"effective_from":0,"origin_rule_ref":program["id"],"public_text":"Own care compensation statements.","public_terms":["care_compensation_inquiry"]}]
                w["accounts"].update(workshop_steward=.75 if funded else .25,neighbor=0.)
                w["sites"]["hall"]["access"]="public";w["holdings"]["nadia"]={"food":8}
                for a in people:a["projects"]=[]
                next(a for a in people if a["id"]=="nadia")["body"].update(rest=.03,comfort=.1,nutrition=.3)
                r.ledger.initialize(w,people)
                def world():return r.ledger.world()[1]
                def child():return r.ledger.actor("nadia")[1]
                cash=sum(w["accounts"].values())
                self.assertEqual(do(r,"father","WORK")["status"],"PERFORMED")
                self.assertEqual(world()["material_claims"][-1]["recovery_production"]["recovery_output_units"],int(produced))
                self.assertEqual(world()["accounts"]["father"],.25)
                self.assertEqual(do(r,"mother","CARRY_CHILD","nadia","workshop")["status"],"PERFORMED")
                _,o=offer(r);x=r.step("neighbor")
                self.assertEqual((x["attempt"],x["status"]),("DECLINE_DEPENDENT_CARE" if mode=="declined" else "ACCEPT_DEPENDENT_CARE","PERFORMED"))
                self.assertEqual(bool(active_grant(world(),"neighbor","nadia")),mode!="declined")
                self.assertEqual(world()["accounts"]["neighbor"],0.)
                self.assertEqual(do(r,"mother","MOVE",obj="home")["status"],"BLOCKED")
                if served:
                    self.assertEqual(do(r,"neighbor","CARE","nadia")["status"],"PERFORMED")
                    cr=world()["social_reproductive_labor"][-1];pay=cr["care_compensation"]
                    self.assertEqual(pay["paid"],.5 if funded else 0.)
                    self.assertEqual(do(r,"mother","MOVE",obj="home")["status"],"PERFORMED")
                    self.assertEqual(world()["ordinary_mobility_history"][-1]["care_release"][0]["care_ref"],cr["id"])
                    self.assertEqual(do(r,"mother","MOVE",obj="hall")["status"],"PERFORMED")
                    self.assertEqual(do(r,"mother","SING")["status"],"PERFORMED")
                    self.assertFalse(eligible(child()["body"],"EAT")[0])
                    ctl["phase"]="support";x=r.step("neighbor")
                    expected=("USE_BODILY_SUPPORT","PERFORMED" if funded else "BLOCKED") if produced and mode!="abstain" else ("WAIT","PERFORMED")
                    self.assertEqual((x["attempt"],x["status"]),expected)
                    if support:
                        q=world()["bodily_material_history"][-1]
                        self.assertEqual((q["actor"],q["recipient"],q["paid"]),("neighbor","nadia",.25))
                    ctl.update(phase="inquiry",notice=ref)
                    snap=r.ledger.world()
                    with self.assertRaisesRegex(ValueError,"PUBLIC_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND"):
                        r.step("neighbor",object_ref=ref)
                    self.assertEqual(r.ledger.world(),snap)
                    self.assertEqual(r.step("neighbor")["status"],"PERFORMED")
                    cues=actor_access(r.ledger.actor("neighbor")[1],world()).cues
                    q=[c["own_care_compensation_statement"] for c in cues if "own_care_compensation_statement" in c]
                    self.assertEqual(len(q),1);self.assertEqual(q[0]["paid"],"0.50000" if funded else "0.00000")
                    self.assertFalse(any("own_care_compensation_statement" in c for c in actor_access(r.ledger.actor("father")[1],world()).cues))
                ctl["phase"]="notice";x=r.step("nadia")
                self.assertEqual((x["attempt"],x["status"]),("EAT" if support else "WAIT","PERFORMED"))
                self.assertEqual(len(child()["possible_ends"]),int(support))
                if support:
                    ctl.update(phase="trial",end=child()["possible_ends"][0]["id"])
                    self.assertEqual(r.step("nadia")["status"],"PERFORMED")
                    ctl["phase"]="takeup";self.assertEqual(r.step("nadia")["status"],"PERFORMED")
                self.assertEqual(len(child()["projects"]),int(formed))
                self.assertEqual(world()["holdings"]["nadia"]["food"],5 if support else 8)
                self.assertEqual(world()["sites"]["workshop"]["recovery_stock"],int(produced and not support))
                self.assertAlmostEqual(sum(world()["accounts"].values()),cash)
                self.assertEqual(world()["positions"]["nadia"],"workshop")
                care_history(world());body_history(world())
                self.assertTrue(r.verify()["valid"]);snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                r.close();r=ConstitutiveRuntime(db,semantic=svc)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertTrue(r.verify()["valid"])
            finally:r.close()

    def test_first_meal_is_local_optional_and_bodily_conditioned(self):
        for mode in ("available","empty","other_stock","no_vision","exhausted","abstain"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                def cb(task,p):
                    if task=="expression":return {"task":task,"surface":"Ordinary life."}
                    if task=="development":return {"task":task,"candidates":[]}
                    if task=="actor_attempt":
                        q=[v for v in p["practical_options"] if v.get("operation")=="EAT" and v.get("project_id") is None]
                        self.assertEqual(bool(q),mode in ("available","abstain"))
                        if q and mode!="abstain":return {"task":task,"practical_option_id":q[0]["option_id"]}
                        return {"task":task,"action":"WAIT"}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/"life"),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,people=fixture();a=next(x for x in people if x["id"]=="nadia")
                    a["body"].update(rest=.03 if mode=="exhausted" else .78,sensor=0. if mode=="no_vision" else .4,nutrition=.3)
                    w["holdings"]["nadia"]={"food":0 if mode in ("empty","other_stock") else 8}
                    w["holdings"]["mother"]={"food":17 if mode=="other_stock" else 0}
                    r.ledger.initialize(w,people);before=r.ledger.world()[1]
                    cues=actor_access(r.ledger.actor("nadia")[1],before).cues
                    own=[c for c in cues if c.get("kind")=="own_food_available"]
                    self.assertEqual(bool(own),mode in ("available","exhausted","abstain"))
                    for c in own:
                        self.assertNotIn("quantity",c);self.assertNotIn("food_units",c)
                    x=r.step("nadia");after=r.ledger.world()[1]
                    self.assertEqual((x["attempt"],x["status"]),("EAT" if mode=="available" else "WAIT","PERFORMED"))
                    self.assertEqual(after["holdings"]["nadia"]["food"],before["holdings"]["nadia"]["food"]-int(mode=="available"))
                    self.assertEqual(after["holdings"]["mother"],before["holdings"]["mother"])
                    self.assertFalse(r.ledger.actor("nadia")[1]["projects"])
                    self.assertTrue(r.verify()["valid"])
                finally:r.close()

    def test_joint_labor_care_time_and_developmental_possibility(self):
        for mode in ("full","unfunded","no_input","abstain","nonformation","grant_only","declined"):
            with self.subTest(mode=mode):self.arm(mode)
