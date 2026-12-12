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

    def test_actual_opposed_variation_investments_through_same_compiler(self):
        try:
            from tests import test_h168_material_variation_investment as owner
            from tests import test_ag104r_material_variation_standing as standing
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C83")=="1":raise
            self.skipTest("exact C83 owner required")
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        outer=self;counts=[]
        field="historically_possible_material_meanings"
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="development" or not native["candidates"] or not all(
                        c.get("material_variation_basis") for c in native["candidates"]):return native
                rules=[];decisions=[]
                for c in native["candidates"]:
                    obj=c["material_object_ref"];q,=[q for q in p[field] if q["material_object_ref"]==obj]
                    a={"orientation":c["orientation"],"received_variation":True}
                    rules.append({"offer":field,"construct":"ORDINARY_OBJECT_INVESTMENT","match":{"material_object_ref":obj},"augment":a})
                    decisions.append({"offer":field,"index":p[field].index(q),"construct":"ORDINARY_OBJECT_INVESTMENT","augment":a})
                pol={"formation":{"base":"NONE","rules":rules}};policy_check(pol)
                cp=ConditionalPolicy({p["actor"]["id"]:pol});out=cp.propose(task,p)
                outer.assertEqual(out,native)
                outer.assertEqual(expand_development_decisions(p,{"task":task,"decisions":decisions}),native)
                for cut in ("no_course","one_event","unchanged_surface","no_visual","foreign"):
                    bad=deepcopy(p);row=next(q for q in bad[field] if q["material_object_ref"]==obj)
                    course=row["own_received_material_variation_course"]
                    if cut=="no_course":row.pop("own_received_material_variation_course")
                    elif cut=="one_event":
                        for x in course:x["event_ref"]=course[-1]["event_ref"]
                    elif cut=="unchanged_surface":
                        for x in course:x["received_material_variation"]["surface"]=course[-1]["received_material_variation"]["surface"]
                    elif cut=="no_visual":bad["experience"]["perceived_cues"]=[]
                    else:bad["experience"]["actor"]="other"
                    outer.assertEqual(cp.propose(task,bad),{"task":task,"candidates":[]})
                counts.append(len(out["candidates"]));return out
        for mod,cls in ((owner,owner.MaterialVariationInvestment),(standing,standing.VariationStanding)):
            with patch.object(mod,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreaterEqual(len(counts),2);self.assertTrue(all(n==2 for n in counts))
        print("IE_C83_OPPOSED_VARIATION",counts,flush=True)

    def test_actual_recurrent_restorative_affect_through_both_compilers(self):
        try:
            from tests import test_pod73_aggregate_restorative_affect as first
            from tests import test_pod74_recurrent_restorative_affect as recurrent
            from um_sorok_organism.semantics import ValidatingSemanticService
        except ImportError:
            if os.getenv("IE_REQUIRE_C83")=="1":raise
            self.skipTest("exact C83 owner required")
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        from um_sorok_organism.types import canonical
        original=ValidatingSemanticService.proposal
        outer=self;seen=[];care=[];solicitations=[];carrier_bytes=[]
        field="historically_possible_lived_affects"
        care_specs={
            "ACQUIRE_CO_REGULATION_ORIENTATION":("historically_possible_co_regulation","CARE_ORIENTATION",
                {"caregiver_ref":"caregiver_ref","current_perceived_cue_ref":"perceived_cue_ref"}),
            "REVISE_CO_REGULATION_ORIENTATION":("historically_possible_co_regulation_revision","CARE_REVISION",
                {"orientation_ref":"orientation_ref","recent_nonresponse_ref":"latest_response_ref"}),
            "REOPEN_CO_REGULATION_ORIENTATION":("historically_possible_reopened_care","CARE_REOPENING",
                {"orientation_ref":"orientation_ref","source_personally_lived_care_ref":"care_event_ref"}),
        }
        def sizes(kind,native,compact):
            carrier_bytes.append((kind,len(canonical(native).encode("utf-8")),len(canonical(compact).encode("utf-8"))))
        def compiled(service,task,p):
            native=original(service,task,p)
            if task=="actor_attempt" and "practical_option_id" in native:
                rows=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                if len(rows)!=1 or rows[0].get("grounds_status")!="HISTORICALLY_ACQUIRED_CO_REGULATION":return native
                q=rows[0];aid=p["actor"]["id"]
                m={"caregiver_ref":q["world_request"]["addressed_party_ref"],"orientation_ref":q["origin_orientation_ref"],
                   "reopened_after_actual_contradiction":q["reopened_after_actual_contradiction"]}
                pol={"actions":[{"action":"SIGNAL","care_orientation_match":m},{"action":"WAIT"}]};policy_check(pol)
                cp=ConditionalPolicy({aid:pol});out=cp.propose(task,p)
                # Sourcefree heuristic annotates a selection; its analytic
                # diagnostics are not a different operative attempt or motive.
                diagnostic_keys={"selection_grade","sourcefree_historical_contrast",
                                 "other_response_is_independently_settled","actor_moral_judgment_or_conscious_reason"}
                outer.assertFalse(set(native)-({"task","practical_option_id","action","project_id"}|diagnostic_keys))
                outer.assertEqual(native.get("action","SIGNAL"),"SIGNAL")
                outer.assertIsNone(native.get("project_id"))
                if diagnostic_keys.intersection(native):
                    outer.assertEqual(native["selection_grade"],"SOURCEFREE_PLURAL_RELATIONAL_ATTEMPT")
                    outer.assertIn(native["sourcefree_historical_contrast"],(
                        "ONE_CURRENTLY_QUALIFIED_RELATION","DISTINCT_ACTOR_LIVED_RECENT_RESPONSE_NOT_GLOBAL_GOOD_PARENT"))
                    outer.assertIs(native["other_response_is_independently_settled"],True)
                    outer.assertEqual(native["actor_moral_judgment_or_conscious_reason"],"NOT_INFERRED")
                outer.assertEqual(out,{"task":task,"practical_option_id":native["practical_option_id"]})
                ix={"roster":"practical_options","index":p["practical_options"].index(q)}
                compact={"task":task,"selection":ix}
                outer.assertEqual(expand_actor_attempt_selection(p,compact),out)
                live=expand_live_principal_selection({"principal":aid,"principal_packet":p,"peer_tips":{}},
                    {"principal_selection":{"selection":ix},"principal_policy":{}})
                outer.assertEqual(ConditionalPolicy(live["policies"]).propose(task,p),out)
                bad=deepcopy(p);bad["practical_options"].append(deepcopy(q))
                outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                solicitations.append(m);sizes("CARE_SOLICITATION",out,compact)
                return out
            if task!="development":return native
            actual=[]
            for c in native["candidates"]:
                spec=care_specs.get(c.get("kind"))
                if not spec:
                    actual.append(c);continue
                f,kind,keys=spec;m={k:c[v] for k,v in keys.items()}
                rows=[q for q in p.get(f,[]) if all(q.get(k)==v for k,v in m.items())]
                outer.assertEqual(len(rows),1);q=rows[0]
                rule={"offer":f,"construct":kind,"match":m,"augment":{}}
                pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                cp=ConditionalPolicy({p["actor"]["id"]:pol});out=cp.propose(task,p)
                outer.assertEqual(out,{"task":task,"candidates":[c]})
                compact={"task":task,"decisions":[{"offer":f,"index":p[f].index(q),"construct":kind,"augment":{}}]}
                outer.assertEqual(expand_development_decisions(p,compact),out)
                for cut in ("foreign","no_current_sign","ambiguous"):
                    bad=deepcopy(p)
                    if cut=="foreign":bad["experience"]["actor"]="other"
                    elif cut=="no_current_sign":bad["experience"]["perceived_cues"]=[]
                    else:bad[f].append(deepcopy(q))
                    outer.assertEqual(cp.propose(task,bad),{"task":task,"candidates":[]},cut)
                    with outer.assertRaisesRegex(ValueError,"DEVELOPMENT_(INDEXED_OFFER_UNMET|AMBIGUOUS_OFFER)"):
                        expand_development_decisions(bad,compact)
                actual.extend(out["candidates"]);care.append(kind);sizes(kind,out,compact)
            native={**native,"candidates":actual}
            choices=[c for c in native["candidates"] if c.get("kind")=="ACQUIRE_ACTIVITY_AFFECT"
                     and c.get("basis",{}).get("source_kind")=="EXERCISED_PREPROJECT_RECOVERY"]
            if not choices:return native
            outer.assertEqual(len(choices),1)
            c=choices[0];q=c["basis"];outer.assertIn(q,p[field])
            v={k:c[k] for k in ("affect_name","personal_sense","course_orientation")}
            rule={"offer":field,"construct":"LIVED_FORM_AFFECT","match":{"source_kind":"EXERCISED_PREPROJECT_RECOVERY"},"augment":v}
            pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
            cp=ConditionalPolicy({p["actor"]["id"]:pol})
            out=cp.propose(task,p);outer.assertEqual(out,{"task":task,"candidates":[c]})
            response={"task":task,"decisions":[{"offer":field,"index":p[field].index(q),"construct":"LIVED_FORM_AFFECT","augment":v}]}
            outer.assertEqual(expand_development_decisions(p,response),out)
            sizes("RESTORATIVE_AFFECT",out,response)
            for cut in ("witness","current_episode","received_sign","foreign","history","stale_event"):
                bad=deepcopy(p);row=bad[field][p[field].index(q)]
                if cut=="witness":bad["evidence_path"].pop("pre_world_operative_policy_witness_analytic_only")
                elif cut=="current_episode":bad["recent_personally_lived_genesis_witnesses_analyst_only"]=[]
                elif cut=="received_sign":bad["experience"]["perceived_cues"]=[]
                elif cut=="foreign":bad["experience"]["actor"]="other"
                elif cut=="history":row["preproject_recovery_exercise"]["relational_suspensions"]=[]
                else:row["current_event_ref"]="stale"
                outer.assertEqual(cp.propose(task,bad),{"task":task,"candidates":[]},cut)
                with outer.assertRaisesRegex(ValueError,"DEVELOPMENT_INDEXED_OFFER_UNMET"):
                    expand_development_decisions(bad,response)
            seen.append((q["current_event_ref"],len(q["preproject_recovery_exercise"]["relational_suspensions"][0].get("reopening_sources",[]))))
            # Return the compiled candidate for actual owner admission; do not
            # replace other independently nominated developments.
            return {**native,"candidates":[out["candidates"][0] if k==c else k for k in native["candidates"]]}
        with patch.object(ValidatingSemanticService,"proposal",compiled):
            for cls in (first.AggregateRecovery,recurrent.RecurrentAggregateRecovery):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual([n for _,n in seen],[0,0,1])
        self.assertNotEqual(seen[-2][0],seen[-1][0])
        self.assertEqual(care.count("CARE_ORIENTATION"),4)
        self.assertEqual(care.count("CARE_REVISION"),3)
        self.assertEqual(care.count("CARE_REOPENING"),3)
        # Earlier provisional solicitations are also native selections. The
        # recurrent arm explicitly issues two *new* calls after reopening.
        renewed=[m for m in solicitations if m["reopened_after_actual_contradiction"]]
        self.assertEqual(len(renewed),2)
        self.assertTrue(any(not m["reopened_after_actual_contradiction"] for m in solicitations))
        self.assertEqual(renewed[0]["orientation_ref"],renewed[1]["orientation_ref"])
        print("IE_C83_RESTORATIVE_AFFECT",seen,flush=True)
        print("IE_C83_RECURRENT_CARE_CHAIN",care,len(solicitations),flush=True)
        # Exact per-selection response JSON bytes, not a whole-turn, token,
        # provider usage, cost saving or quality measurement.
        print("IE_C83_SELECTION_RESPONSE_BYTES",carrier_bytes,flush=True)

    def test_actual_issued_option_projection_exact_and_guard_conserved(self):
        from dataclasses import replace
        from um_sorok_organism.inference_handoffs import compile_issued_option_projection,expand_issued_option_projection
        from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
        from um_sorok_organism.types import canonical
        from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,reply
        from um_sorok_organism.semantics import ValidatingSemanticService
        from tests import test_pod74_recurrent_restorative_affect as owner
        original=ValidatingSemanticService.proposal;captured=[]
        def capture(service,task,p):
            if task=="actor_attempt":captured.append(deepcopy(p))
            return original(service,task,p)
        with patch.object(ValidatingSemanticService,"proposal",capture):
            result=unittest.TestResult()
            unittest.defaultTestLoader.loadTestsFromTestCase(owner.RecurrentAggregateRecovery).run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertTrue(captured)
        sizes=[]
        for packet in captured:
            projected,descriptor,n=compile_issued_option_projection(packet)
            if n:
                self.assertEqual(canonical(expand_issued_option_projection(projected,descriptor)),canonical(packet))
                sizes.append((len(canonical(packet).encode()),len(canonical({"packet":projected,"projection":descriptor}).encode())))
        # Hermetic codec stress: distinct issued options, withheld action,
        # changed and added fields, separately ordered alternatives. This is
        # not the private FH2 source or a model-quality experiment.
        from um_sorok_organism.inference_handoffs import _situated_pressures
        def fixture(scale):
            base=[{"action":op,"basis":[ch*scale],"support_currents":[{"detail":ch*scale}],
                   "opposed_currents":[],"psychodynamic_status":"QUALIFIED","not_issued_field":"original"}
                  for op,ch in (("SIGNAL","a"),("REST","b"),("WAIT","c"))]
            for row in base:
                row["practical_alternatives"]=[{"option_id":row["action"]+str(i),"recruitment_pressures":_situated_pressures(row),
                    "world_request":{"material_object_ref":row["action"]+str(i)+("z"*scale)}} for i in range(3)]
            issued=[deepcopy(base[1]),deepcopy(base[0])]
            issued[0].pop("not_issued_field");issued[0]["eligible"]=True
            issued[1]["practical_alternatives"]=issued[1]["practical_alternatives"][1:]
            return {"actor":{"id":"sourcefree-a"},"options":issued,"situated":{"candidate_actions":base},
                    "practical_options":[q for o in issued for q in o["practical_alternatives"]],"possible_end_trials":[]}
        packet=fixture(700);snap=deepcopy(packet)
        projected,descriptor,n=compile_issued_option_projection(packet)
        self.assertEqual(n,2);self.assertEqual(expand_issued_option_projection(projected,descriptor),packet)
        self.assertEqual(packet,snap)
        for cut in ("foreign","source","binding","action","duplicate","omit"):
            bad=deepcopy(projected);d=deepcopy(descriptor)
            if cut=="foreign":bad["actor"]["id"]="foreign"
            elif cut=="source":bad["situated"]["candidate_actions"][0]["basis"]=["changed"]
            elif cut=="binding":d["binding"]="stale"
            elif cut=="action":d["rows"][0]["action"]="WAIT"
            elif cut=="duplicate":d["rows"].append(deepcopy(d["rows"][0]))
            else:d["rows"][0]["omit"].append("action")
            with self.assertRaisesRegex(ValueError,"ISSUED_OPTION_PROJECTION"):
                expand_issued_option_projection(bad,d)
        self.assertEqual(compile_issued_option_projection({**packet,"options":[]})[2],0)
        for original_profile in (SONNET,DEEP):
            full=[];compact=[]
            for reuse in (False,True):
                profile=replace(original_profile,live_situated_reuse=reuse)
                def mock(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{"task":"actor_attempt","actor_source_packet":packet})
                    (compact if reuse else full).append(len(canonical(w).encode()))
                    return reply(profile,{"task":"actor_attempt","action":"REST"})
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=mock,compact_exact_packet=True,compact_structured_packet=True)
                self.assertEqual(provider.propose("actor_attempt",packet),{"task":"actor_attempt","action":"REST"})
                if reuse:
                    receipt=provider.usage_snapshot()["receipts"][-1]
                    # Existing bank can be cheaper than the new encoding.
                    # Compare with that actual baseline, not a forced winner.
                    from unittest.mock import patch as mock_patch
                    prior=ExplicitJSONLLMProvider(**opts(profile),transport=lambda w:reply(profile,{"task":"actor_attempt","action":"REST"}),
                        compact_exact_packet=True,compact_structured_packet=True)
                    with mock_patch("um_sorok_organism.inference_handoffs.compile_issued_option_projection",
                                    side_effect=lambda p:(p,None,0)):
                        prior.propose("actor_attempt",packet)
                    self.assertLessEqual(receipt["request_bytes"],prior.usage_snapshot()["receipts"][-1]["request_bytes"])
                    if receipt["packet_variant"]=="ISSUED_OPTION_PROJECTION_EXACT":
                        self.assertEqual(receipt["issued_option_reference_count"],2)
                        self.assertIn("same_call_issued_options",receipt["wire_attribution"]["user_packet_sections"])
                    oversized=fixture(3000)
                    self.assertGreater(len(canonical(oversized).encode()),128000)
                    diagnostic=provider.inspect_actor_wire("actor_attempt",oversized,diagnostic_max_source_bytes=512*1024)
                    self.assertEqual(diagnostic["raw_operational_guard"],"REFUSED")
                    self.assertEqual(diagnostic["transport_attempts"],0)
                    from um_sorok_organism.live_psychological_llm import compile_actor_source_envelope,expand_actor_source_envelope
                    env=compile_actor_source_envelope(oversized,diagnostic_max_source_bytes=512*1024)
                    self.assertEqual(expand_actor_source_envelope(env,diagnostic_max_source_bytes=512*1024),oversized)
                    candidate=diagnostic["source_abi_candidate"]
                    self.assertLess(candidate["canonical_envelope_bytes"],candidate["expanded_source_bytes"])
                    self.assertEqual(candidate["canonical_envelope_bytes"],len(canonical(env).encode()))
                    self.assertTrue(candidate["operational_guard_applies_to_expanded_source"])
                    bad=deepcopy(env);bad["source"]["same_call_situated_rosters"]={}
                    with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_GRAMMAR"):
                        expand_actor_source_envelope(bad,diagnostic_max_source_bytes=512*1024)
                    from um_sorok_organism.live_psychological_llm import _expand_comparison_roster
                    literal={"actor":"a","rehearsal_id":"r","memory_ref":"x","content":"z"*8192}
                    variants=[{"literal":literal}]+[{"base_index":0,"rehearsal_id":"r"+str(i),
                        "object_field":"relation_object","object":{"ref":"x"}} for i in range(30)]
                    with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT"):
                        _expand_comparison_roster({"actor":{"id":"a"}},{"ordered_comparison_rows":variants},max_bytes=128000)
                    for key,value in (("actor","foreign"),("expanded_source_sha256","stale"),("abi","not-issued")):
                        bad={**deepcopy(env),key:value}
                        with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE"):
                            expand_actor_source_envelope(bad,diagnostic_max_source_bytes=512*1024)
                    with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT"):
                        compile_actor_source_envelope(oversized,diagnostic_max_source_bytes=128000)
                    from um_sorok_organism.live_psychological_llm import prepare_actor_source_relay,verify_actor_source_relay
                    from um_sorok_organism.types import digest
                    lock={"actor":oversized["actor"]["id"],"expanded_source_sha256":digest(oversized),
                          "native_request_sha256":"a"*64,"checkpoint_sha256":"b"*64,"owner_head":"c"*40}
                    # The exact local relay can refuse if its complete carrier
                    # is still oversized. Test positive with a smaller but
                    # still over-legacy-bound source (exactly equal rows).
                    relay_packet=deepcopy(oversized)
                    relay_packet["options"]=deepcopy(relay_packet["situated"]["candidate_actions"][:2])
                    relay_packet["practical_options"]=[q for o in relay_packet["options"] for q in o["practical_alternatives"]]
                    lock["expanded_source_sha256"]=digest(relay_packet)
                    relay=prepare_actor_source_relay(relay_packet,**lock)
                    self.assertEqual(verify_actor_source_relay(relay["relay"],relay_sha256=relay["relay_sha256"],**lock),relay_packet)
                    self.assertLessEqual(relay["complete_relay_carrier_bytes"],128000)
                    self.assertEqual(relay["transport_attempts"],0)
                    self.assertEqual(relay["model_context_qualification"],"UNMEASURED")
                    with self.assertRaisesRegex(ValueError,"ACTOR_RELAY_BINDING"):
                        verify_actor_source_relay(relay["relay"],relay_sha256=relay["relay_sha256"],**{**lock,"checkpoint_sha256":"d"*64})
                    print("IE_EXACT_SOURCE_ABI_CANDIDATE",profile.family,candidate,flush=True)
                    print("IE_LOCAL_RELAY_RESOURCE",relay["expanded_source_bytes"],relay["complete_relay_carrier_bytes"],flush=True)
                    with self.assertRaisesRegex(ValueError,"REMOTE_MODEL_SOURCE_PACKET_TOO_LARGE"):
                        provider.propose("actor_attempt",oversized)
                    self.assertEqual(provider.usage_snapshot()["receipts"][-1]["attempts"],0)
            self.assertLess(compact[0],full[0])
            print("IE_ISSUED_OPTION_WIRE",original_profile.family,full[0],compact[0],flush=True)
        print("IE_NATIVE_ISSUED_OPTION_PROJECTION",len(captured),sizes,flush=True)

    def test_exact_model_context_and_expenditure_preflight(self):
        from um_sorok_organism.inference_lab import assess_compiled_context,BudgetStop,BudgetedLiveProvider,LiveBudget
        from um_sorok_organism.types import digest,canonical
        from test_inference_handoffs_r1 import SONNET,opts
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch
        packet={"actor":{"id":"sourcefree"},"options":[{"action":"WAIT"}]}
        with TemporaryDirectory() as d:
            budget=LiveBudget(journal=Path(d)/"budget",max_calls=1,max_wire_bytes=1000000,
                input_token_ceiling=100,completion_token_limit=20,input_nanos_per_token=1,
                output_nanos_per_token=1,max_budget_nanos=120,sourcefree_live_authorized=True)
            options=opts(SONNET);options.pop("completion_token_limit")
            def evidence(w):
                return {"model":SONNET.model,"endpoint_sha256":digest(SONNET.endpoint),"request_sha256":digest(w),
                    "input_tokens":91,"grade":"EXACT_MODEL_INPUT_TOKENS","count_source":"sourcefree-mock-counter"}
            provider=BudgetedLiveProvider(**options,budget=budget,context_policy={"context_tokens":110,
                "per_request_wire_limit":1000000,"count_source":"sourcefree-mock-counter"},context_evidence=evidence)
            # Final compiled request's counted input plus full completion
            # reservation cannot fit. No reservation or physical transport.
            with patch.object(provider,"_request",side_effect=AssertionError("unexpected transport")):
                with self.assertRaisesRegex(BudgetStop,"LAB_CONTEXT_WINDOW"):provider.propose("actor_attempt",packet)
            self.assertEqual(budget.calls,0)
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["attempts"],0)
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["context_disposition"],"REFUSED")
            wire=provider._compile_actor_wire("actor_attempt",packet,None)
            kwargs={"model":SONNET.model,"endpoint":SONNET.endpoint,"context_tokens":110,
                    "input_ceiling":100,"output_limit":20,"per_request_wire_limit":1000000,
                    "completion_limit_field":"max_tokens"}
            e={**evidence(wire),"input_tokens":90}
            receipt=assess_compiled_context(wire,**kwargs,evidence=e)
            self.assertEqual(receipt["context_remaining_after_reservation"],0)
            for field,value in (("request_sha256","stale"),("endpoint_sha256","foreign"),("input_tokens",True)):
                with self.assertRaisesRegex(BudgetStop,"LAB_CONTEXT_COUNT_UNQUALIFIED"):
                    assess_compiled_context(wire,**kwargs,evidence={**e,field:value})
            with self.assertRaisesRegex(BudgetStop,"LAB_CONTEXT_WIRE_LIMIT"):
                assess_compiled_context(wire,**{**kwargs,"per_request_wire_limit":1},evidence=e)
            with self.assertRaisesRegex(BudgetStop,"LAB_CONTEXT_INPUT_CEILING"):
                assess_compiled_context(wire,**{**kwargs,"input_ceiling":89},evidence=e)
            self.assertEqual(budget.calls,0)
