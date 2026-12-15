"""C81 exact owner continuation through the specialist economy compiler."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

class C81HistoricalLife(unittest.TestCase):
    def test_posted_material_play_in_actual_continuing_life(self):
        try:
            from tests import test_h163_actor_selected_material_play as selected
            from tests import test_h164_continuing_life_material_play as continuing
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        outer=self;counts={"read":0,"participation":0}
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or "practical_option_id" not in native:return native
                rows=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                if len(rows)!=1:return native
                q=rows[0];op=q["operation"]
                if not q.get("occasion_notice_ref") or q.get("grounds_status")!="ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION":return native
                m={k:q[k] for k in ("occasion_notice_ref","occasion_basis")}
                if q.get("occasion_terms",{}).get("activity_object_ref"):m["activity_object_ref"]=q["occasion_terms"]["activity_object_ref"]
                rule={"action":op,"posted_occasion_match":m}
                pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol)
                aid=p["actor"]["id"];cp=ConditionalPolicy({aid:pol})
                out=cp.propose(task,p);outer.assertEqual(out,native)
                selection={"roster":"practical_options","index":p["practical_options"].index(q)}
                outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,"selection":selection}),native)
                live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                    {"principal_selection":{"selection":selection},"principal_policy":{}})
                outer.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),native)
                for cut in ("stale","foreign","duplicate","no_read","missing_situated_operation","missing_planning_row"):
                    bad=deepcopy(p)
                    if cut=="stale":bad["accessible"]["world_clock"]-=1
                    elif cut=="foreign":bad["requesting_actor"]="other"
                    elif cut=="duplicate":bad["practical_options"].append(deepcopy(q))
                    elif cut=="missing_situated_operation":
                        bad["situated"]["candidate_actions"]=[o for o in bad["situated"]["candidate_actions"] if o.get("action")!=op]
                    elif cut=="missing_planning_row":
                        for o in bad["options"]:o["practical_alternatives"]=[v for v in o.get("practical_alternatives",[]) if v.get("option_id")!=q["option_id"]]
                    else:
                        for alt in bad["practical_options"]:
                            if alt["option_id"]==q["option_id"]:alt["occasion_basis"]="UNRECEIVED"
                    outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                counts["read" if m["occasion_basis"]=="VISIBLE_PUBLIC_NOTICE_NOT_YET_READ" else "participation"]+=1
                return out
        for mod,cls in ((selected,selected.ActorSelectedPlay),(continuing,continuing.ContinuingLifeMaterialPlay)):
            with patch.object(mod,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreaterEqual(counts["read"],2);self.assertGreaterEqual(counts["participation"],2)
        print("IE_C81_POSTED_OCCASIONS",counts,flush=True)

    def test_native_mixed_history_and_received_material_contact_reads(self):
        try:
            from tests.test_h162_material_play import play_world
            from tests.test_h130_ordinary_cultural_series import model
            from um_sorok_organism.ordinary_occasions import drop_in_ref,read_personally_received_cultural_contacts
            from um_sorok_organism.ordinary_life import read_actor_lived_course
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.types import adult
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
        from modern_generation_port_r28 import ModernDevelopmentOwner
        with TemporaryDirectory() as d:
            rt=ConstitutiveRuntime(str(Path(d)/"life"),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                rt.ledger.initialize(play_world(),[adult("a","A"),adult("b","B"),adult("c","C","workshop")])
                rt.background(4);ref=drop_in_ref("evening",4)
                for aid in ("a","b"):
                    self.assertEqual(rt.step(aid,requested_action="TURN_OBJECT",object_ref=ref)["status"],"PERFORMED")
                owner=ModernDevelopmentOwner(rt,"a",Path(d)/"receipt",sourcefree_attested=True)
                prior=owner.snapshot()
                asks=[dict(kind=kind,actor=aid,start_clock=0,end_clock=6,maximum_segments=32)
                      for kind in ("ACTOR_LIVED_COURSE","ACTOR_CULTURAL_CONTACTS") for aid in ("a","b","c")]
                rows=owner.resolve_analytic_reads(asks)
                self.assertEqual(owner.context(asks)["selected_exact_analytic_reads"],rows)
                for ask,row in zip(asks,rows):
                    reader=read_actor_lived_course if ask["kind"]=="ACTOR_LIVED_COURSE" else read_personally_received_cultural_contacts
                    self.assertEqual(row["value"],reader(rt.ledger,ask["actor"],0,6,maximum_segments=32))
                    self.assertTrue(row["analyst_only_not_actor_self_knowledge"])
                    self.assertEqual(row["source"]["native_ledger_cut"],prior.state_hash)
                a,b,c=[x["value"]["contacts"] for x in rows[3:]]
                self.assertEqual(a[0]["received_material_change"]["surface_as_received"]["hue"],"red")
                self.assertEqual(b[0]["received_material_change"]["surface_as_received"]["hue"],"blue")
                self.assertFalse(c)
                old=owner.resolve_analytic_reads([dict(asks[3],end_clock=5)])[0]["value"]
                self.assertFalse(old["contacts"])
                for bad in (dict(asks[0],actor="not-actor"),dict(asks[0],end_clock=7),
                            dict(asks[0],maximum_segments=257),dict(asks[0],start_clock=6),
                            dict(asks[0],maximum_segments=1)):
                    with self.assertRaises(RecursionRefusal):owner.resolve_analytic_reads([bad])
                self.assertEqual(owner.snapshot(),prior);self.assertTrue(rt.verify()["valid"])
            finally:rt.close()

    def test_originary_material_conditioning_survives_both_profiled_wires(self):
        try:
            from tests import test_h138_detached_contextual_adult_entrance as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        from dataclasses import replace
        from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
        from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider
        from um_sorok_organism.types import stable_id
        outer=self
        for original in (SONNET,DEEP):
            profile=replace(original,adult_scaffold=True,blind_scaffold=True)
            seen={}
            class Compiled(CallbackLLMProvider):
                def propose(self,task,p):
                    native=super().propose(task,p)
                    if task!="adult_constructor":return native
                    aid=p["actor_id"];ctx=p["originary_material_context"]
                    outer.assertEqual(ctx["actor"],aid)
                    outer.assertEqual(ctx["id"],stable_id("originary_adult_material_context",{k:v for k,v in ctx.items() if k!="id"}))
                    outer.assertTrue(ctx["not_personal_memory_or_past_experience"])
                    outer.assertTrue(ctx["not_other_private_constitution_or_empirical_causal_law"])
                    outer.assertNotIn(aid,seen)
                    def mock(w):
                        # Adult construction uses the literal task envelope, not the actor/development inverse.
                        outer.assertEqual(body(w),{"task":task,"actor_source_packet":p})
                        outer.assertIn("originary_material_context",system(w))
                        outer.assertIn("fictional conditioning",system(w))
                        return reply(profile,native)
                    provider=ExplicitJSONLLMProvider(**opts(profile),transport=mock,
                        compact_exact_packet=True,compact_structured_packet=True)
                    result=provider.propose(task,p)
                    outer.assertEqual(result,native)
                    outer.assertEqual(provider.usage_snapshot()["total"],1)
                    seen[aid]=deepcopy(ctx)
                    return result
            with patch.object(owner,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult()
                owner.ContextualAdultEntrance("test_same_constructor_materially_differentiated_not_a_trait_transmission").run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
            self.assertGreaterEqual(len(seen),2)
            self.assertNotEqual(seen["mother"]["id"],seen["father"]["id"])
            self.assertNotIn("father",str(seen["mother"]))
            print("IE_C81_ORIGINARY_PROFILE",profile.family,len(seen),flush=True)

    def test_historical_solicitation_after_nonresponse_and_reopening(self):
        try:
            from tests import test_ag104r_care_wire as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        outer=self;seen=[]
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or "practical_option_id" not in native:return native
                rows=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                if len(rows)!=1 or rows[0].get("grounds_status")!="HISTORICALLY_ACQUIRED_CO_REGULATION":return native
                q=rows[0];aid=p["actor"]["id"]
                m={"caregiver_ref":q["world_request"]["addressed_party_ref"],"orientation_ref":q["origin_orientation_ref"],
                   "reopened_after_actual_contradiction":q["reopened_after_actual_contradiction"]}
                pol={"actions":[{"action":"SIGNAL","care_orientation_match":m},{"action":"WAIT"}]}
                policy_check(pol);cp=ConditionalPolicy({aid:pol});out=cp.propose(task,p)
                expected={k:v for k,v in native.items() if k!="action"}
                outer.assertEqual(out,expected)
                ix={"roster":"practical_options","index":p["practical_options"].index(q)}
                outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,"selection":ix}),expected)
                live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                    {"principal_selection":{"selection":ix},"principal_policy":{}})
                outer.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),expected)
                for cut in ("stale","foreign","duplicate","missing_copresence"):
                    bad=deepcopy(p)
                    if cut=="stale":bad["accessible"]["world_clock"]-=1
                    elif cut=="foreign":bad["requesting_actor"]="other"
                    elif cut=="duplicate":bad["practical_options"].append(deepcopy(q))
                    else:bad["accessible"]["cues"]=[c for c in bad["accessible"]["cues"] if c.get("source_actor")!=m["caregiver_ref"]]
                    outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                seen.append(m)
                return out
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult()
            owner.CareWire("test_actual_contradiction_revision_and_renewed_care").run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertTrue(any(x["reopened_after_actual_contradiction"] for x in seen))
        self.assertTrue(any(not x["reopened_after_actual_contradiction"] for x in seen))
        from modern_generation_port_r28 import bind_checkpoint_care_sources,analytic_domain_metadata
        from types import SimpleNamespace
        rows=owner.CareWire().arm()["actors"]["nadia"]["co_regulation_orientations"]
        row=rows[0];aid="nadia"
        req={"context":{"actor_contexts":{aid:{"exact_analytic_domain_index":{"co_regulation_orientations":analytic_domain_metadata(rows)}}}}}
        response={"prospective":[{"circumstances":{"policies":{aid:{"actions":[{"action":"SIGNAL","care_orientation_match":{
            "caregiver_ref":row["caregiver_ref"],"orientation_ref":row["id"]}}]}}}}]}
        cache={aid:{"co_regulation_orientations":rows}}
        self.assertEqual(bind_checkpoint_care_sources(req,response,SimpleNamespace(),cache),1)
        bad=deepcopy(response);bad["prospective"][0]["circumstances"]["policies"][aid]["actions"][0]["care_orientation_match"]["orientation_ref"]="not-issued"
        with self.assertRaises(RecursionRefusal):bind_checkpoint_care_sources(req,bad,SimpleNamespace(),cache)
        print("IE_C81_CARE_SOLICITATION",len(seen),flush=True)

    def test_selective_care_and_material_history_reads(self):
        try:
            from tests import test_ag104r_care_wire as owner
        except ImportError:
            if os.getenv("IE_REQUIRE_C81")=="1":raise
            self.skipTest("exact C81 owner required")
        from modern_generation_port_r28 import exact_selected_domain_rows,digest
        rows=owner.CareWire().arm()["actors"]["nadia"]["co_regulation_orientations"]
        row=rows[0];snap=deepcopy(rows)
        for member,ref in (("source_care_period_refs",row["source_care_period_refs"][0]),
                           ("response_history.id",row["response_history"][0]["id"]),
                           ("response_history.event_ref",row["response_history"][0]["event_ref"])):
            result=exact_selected_domain_rows(rows,"co_regulation_orientations",{"caregiver_ref":row["caregiver_ref"]},{member:ref},0,8)
            self.assertEqual(result["matched_count"],1)
            self.assertEqual(result["rows"][0]["value"],row)
            self.assertEqual(result["rows"][0]["row_digest"],digest(row))
        self.assertEqual(rows,snap)
        self.assertEqual(exact_selected_domain_rows(rows,"co_regulation_orientations",{},{"response_history.id":"missing"},0,8)["matched_count"],0)
        # Structural read test, not a simulated material admission.
        material=[{"id":"first","actor":"a","material_object_ref":"pot","orientation":"SUSTAIN"},
                  {"id":"later","actor":"a","material_object_ref":"pot","orientation":"WITHHOLD",
                   "material_revision_basis":{"prior_investment_ref":"first","later_inspection":{"event_ref":"inspect"}}}]
        result=exact_selected_domain_rows(material,"material_investments",{"material_revision_basis.prior_investment_ref":"first","material_revision_basis.later_inspection.event_ref":"inspect"},{},0,8)
        self.assertEqual(result["rows"][0]["value"],material[1])
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows(rows+rows,"co_regulation_orientations",{"id":row["id"]},{},0,8)
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows(rows,"co_regulation_orientations",{"response_history.0.id":row["id"]},{},0,8)
