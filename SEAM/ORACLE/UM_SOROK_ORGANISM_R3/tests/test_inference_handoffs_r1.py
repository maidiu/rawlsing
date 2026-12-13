"""Existing native circuits through both profiled wire formats; mock only."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from um_sorok_organism.inference_handoffs import (
    InferenceProfile, inventory, active_handoffs, compile_wire)
from um_sorok_organism.live_psychological_llm import (
    ExplicitJSONLLMProvider,ExplicitDevelopmentalCheckpointProvider,
    ExplicitLiveTurnProvider,expand_live_wire_request)
from um_sorok_organism.types import canonical,digest
from um_sorok_organism.inference_lab import LiveBudget,CombinedAllocationProvider

SONNET=InferenceProfile("SONNET","claude-sonnet-5-5","https://api.anthropic.com/v1/messages","ANTHROPIC_MESSAGES","medium")
DEEP=InferenceProfile("DEEPSEEK","deepseek-v4-pro","https://api.deepseek.com/chat/completions","DEEPSEEK_CHAT","high","enabled")

def reply(profile,data):
    if profile.family=="SONNET":
        return {"stop_reason":"end_turn","content":[{"type":"thinking","thinking":"not returned to owner"},
            {"type":"text","text":canonical(data)}],
            "usage":{"input_tokens":10,"cache_read_input_tokens":20,"cache_creation_input_tokens":5,"output_tokens":7}}
    return {"choices":[{"finish_reason":"stop","message":{"content":canonical(data),"reasoning_content":"not owner data"}}],
            "usage":{"prompt_tokens":35,"completion_tokens":7,"total_tokens":42}}

def body(wire):return json.loads(wire["messages"][-1]["content"])
def system(wire):return wire.get("system",wire["messages"][0]["content"])
def opts(p):return dict(endpoint=p.endpoint,model=p.model,api_key="not-a-key",
    allow_private_actor_data=True,inference_profile=p,completion_token_limit=8192,
    completion_limit_field="max_tokens",metrics_capacity=128)

class HandoffCourt(unittest.TestCase):
    def test_historical_wire_optional_owner_and_exact_move_instruction(self):
        from types import SimpleNamespace
        from importlib import import_module
        owner="um_sorok_organism.household_reproduction"
        def missing(name):
            if name==owner:raise ModuleNotFoundError(name,name=name)
            return import_module(name)
        def supported(name):
            if name==owner:return SimpleNamespace(_procurement_inquiry_option=lambda:None)
            return import_module(name)
        def broken(name):
            if name==owner:raise ModuleNotFoundError("dependency",name="dependency")
            return import_module(name)
        for profile in (SONNET,DEEP):
            for loader,present in ((missing,False),(supported,True)):
                with patch("um_sorok_organism.inference_handoffs.prompt",return_value=("BASE",())),patch("importlib.import_module",side_effect=loader):
                    wire,_=compile_wire(profile,"developmental_checkpoint",{"mode":"BOOTSTRAP"},"unused",{},100,"max_tokens")
                    self.assertIn("For an actual issued historical MOVE",system(wire))
                    self.assertEqual("Procurement-formed inquiry:" in system(wire),present)
                    terminal,_=compile_wire(profile,"developmental_checkpoint",{"mode":"TERMINAL"},"unused",{},100,"max_tokens")
                    self.assertNotIn("For an actual issued historical MOVE",system(terminal))
                    self.assertNotIn("Procurement-formed inquiry:",system(terminal))
            with patch("um_sorok_organism.inference_handoffs.prompt",return_value=("BASE",())),patch("importlib.import_module",side_effect=broken):
                with self.assertRaisesRegex(ModuleNotFoundError,"dependency"):
                    compile_wire(profile,"developmental_checkpoint",{"mode":"BOOTSTRAP"},"unused",{},100,"max_tokens")

    def test_development_local_relay_exact_phase_and_bounded_inverse(self):
        from copy import deepcopy
        from um_sorok_organism.live_psychological_llm import (
            prepare_actor_source_relay,verify_actor_source_relay,expand_actor_source_envelope)
        from um_sorok_organism.inference_handoffs import _decode_current_roster
        form={"id":"f","content":"meaning-"*5000}
        rows=[{"kind":"MEDIATOR","object":"material-"*1600,"actor_access":"local","ref":str(i)}
              for i in range(4)]
        before=[{"kind":"MEDIATOR","object":"earlier-"*1400,"actor_access":"local","ref":str(i)}
                for i in range(3)]
        p={"actor":{"id":"a"},"actor_forms":{"f":form},
           "selected_constitution":{"currents":rows,"recruited":[deepcopy(form)]},
           "historical_psychodynamic_context":{"before_objective_transition":{"currents":before},
               "after_world_before_formation":{"currents":deepcopy(rows)}},
           "experience":{"actor":"a","ref":"experienced","status":"PERFORMED"}}
        raw=deepcopy(p)
        self.assertGreater(len(canonical(p).encode()),128000)
        lock={"actor":"a","expanded_source_sha256":digest(p),"native_request_sha256":"a"*64,
              "checkpoint_sha256":"b"*64,"owner_head":"c"*40,"task":"development"}
        receipt=prepare_actor_source_relay(p,**lock);relay=receipt["relay"]
        self.assertEqual(p,raw)
        self.assertLessEqual(receipt["complete_relay_carrier_bytes"],128000)
        self.assertEqual(receipt["transport_attempts"],0)
        self.assertEqual(verify_actor_source_relay(relay,relay_sha256=receipt["relay_sha256"],**lock),p)
        source=relay["source_envelope"]["source"]
        self.assertEqual(source["task"],"development")
        self.assertIn("same_call_exact_aliases",source)
        self.assertIn("reconstructed_fields",source)
        self.assertIn("development_current_rosters",source)
        self.assertIn("original development semantic contract",relay["representation_instructions"])
        with self.assertRaises(ValueError):
            verify_actor_source_relay(relay,relay_sha256=receipt["relay_sha256"],**{**lock,"task":"actor_attempt"})
        for field,value in (("actor","b"),("checkpoint_sha256","d"*64),
                            ("native_request_sha256","d"*64),("owner_head","d"*40),
                            ("expanded_source_sha256","d"*64)):
            with self.assertRaises(ValueError):
                verify_actor_source_relay(relay,relay_sha256=receipt["relay_sha256"],**{**lock,field:value})
        for cut in ("actor_grammar","phase_alias","roster_digest","instructions","recruited_order"):
            bad=deepcopy(relay);b=bad["source_envelope"]["source"]
            if cut=="actor_grammar":b["same_call_issued_options"]={}
            elif cut=="phase_alias":
                b["same_call_exact_aliases"]["historical_psychodynamic_context.before_objective_transition.currents"]="selected_constitution.currents"
            elif cut=="roster_digest":b["development_current_rosters"]["selected_constitution.currents"]="0"*64
            elif cut=="instructions":bad["representation_instructions"]+=" changed"
            else:b["reconstructed_fields"]["selected_constitution.recruited"]["recruited_form_ids"].append("f")
            with self.assertRaises((ValueError,KeyError)):
                verify_actor_source_relay(bad,relay_sha256=digest(bad),**lock)
        with self.assertRaisesRegex(ValueError,"DEVELOPMENT_CURRENT_EXPANSION_LIMIT"):
            _decode_current_roster({"groups":[{"kind":"MEDIATOR","object":"x"*10000}],
                "rows":[[0,{"ref":str(i)}] for i in range(70)]},max_bytes=512*1024)
        bad=deepcopy(relay["source_envelope"])
        bad["source"]["reconstructed_fields"]["selected_constitution.recruited"]["recruited_form_ids"]=["f"]*20
        with self.assertRaisesRegex(ValueError,"ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT"):
            expand_actor_source_envelope(bad,task="development",diagnostic_max_source_bytes=512*1024)
        for profile in (SONNET,DEEP):
            provider=ExplicitJSONLLMProvider(**opts(profile),transport=lambda w:self.fail("unexpected transport"),
                compact_exact_packet=True,compact_structured_packet=True)
            from um_sorok_organism.wire_economy import summarize_actor_wire_inspections
            bound={k:v for k,v in lock.items() if k!="task"}
            before=provider.usage_snapshot()
            diagnostic=provider.inspect_actor_wire("development",p,diagnostic_max_source_bytes=512*1024,relay_binding=bound)
            self.assertEqual(provider.usage_snapshot(),before)
            self.assertEqual(diagnostic["raw_operational_guard"],"REFUSED")
            candidate=diagnostic["source_abi_candidate"]
            self.assertEqual(candidate["complete_relay_carrier_bytes"],receipt["complete_relay_carrier_bytes"])
            self.assertEqual(candidate["relay_sha256"],receipt["relay_sha256"])
            self.assertNotIn("relay",candidate)
            unbound=provider.inspect_actor_wire("development",p,diagnostic_max_source_bytes=512*1024)
            summary=summarize_actor_wire_inspections([diagnostic,unbound])["groups"]["development"]
            self.assertEqual(summary["raw_bound_refused"],2)
            self.assertEqual(summary["complete_carriers_measured"],1)
            self.assertEqual(summary["complete_carriers_not_evaluated"],1)
            self.assertEqual(summary["complete_carrier_max_bytes"],receipt["complete_relay_carrier_bytes"])
            bad=deepcopy(diagnostic);bad["transport_attempts"]=1
            with self.assertRaisesRegex(ValueError,"WIRE_LOCAL_INSPECTION_SHAPE"):summarize_actor_wire_inspections([bad])
            bad=deepcopy(diagnostic);bad["source_abi_candidate"]["complete_relay_carrier_bytes"]=128001
            with self.assertRaisesRegex(ValueError,"WIRE_LOCAL_CARRIER_ACCOUNTING"):summarize_actor_wire_inspections([bad])
            with self.assertRaisesRegex(ValueError,"ACTOR_RELAY_SOURCE_LOCK_MISMATCH"):
                provider.inspect_actor_wire("development",p,diagnostic_max_source_bytes=512*1024,
                    relay_binding={**bound,"expanded_source_sha256":"0"*64})
            with self.assertRaisesRegex(ValueError,"REMOTE_MODEL_SOURCE_PACKET_TOO_LARGE"):
                provider.propose("development",p)
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["attempts"],0)
        # Existing actor caller needs no changed keyword or request format.
        a={"actor":{"id":"a"},"options":[{"action":"WAIT"}]}
        alock={**lock,"expanded_source_sha256":digest(a)};alock.pop("task")
        old=prepare_actor_source_relay(a,**alock)
        self.assertEqual(old,prepare_actor_source_relay(a,**alock,task="actor_attempt"))
        self.assertEqual(verify_actor_source_relay(old["relay"],relay_sha256=old["relay_sha256"],**alock),a)
        with self.assertRaisesRegex(ValueError,"ACTOR_RELAY_TASK"):
            prepare_actor_source_relay(p,**{**lock,"task":"expression"})
        print("IE_DEVELOPMENT_RELAY",receipt["expanded_source_bytes"],receipt["complete_relay_carrier_bytes"],flush=True)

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

    def test_inventory_and_every_dispatch_mode(self):
        self.assertEqual(len({r["id"] for r in inventory()}),len(inventory()))
        for row in inventory():
            self.assertTrue(all(isinstance(x,str) and x for x in row.values()))
        cases=[
            ("adult_constructor",{},{"task":"adult_constructor","forms":[],"projects":[]}),
            ("adult_constructor",{"historical_organization_mode":"BOUNDED_FICTIONAL_BACKFILL"},
             {"task":"adult_constructor","historical_organization":{"periods":[],"formations":[],"relations":[]}}),
            ("blind_adult_interview",{},{"task":"blind_adult_interview","responses":{}}),
            ("blind_adult_interview",{"evidence_roster":{}},{"task":"blind_adult_interview","responses":{}}),
            ("family_pathway_selection",{},{"task":"family_pathway_selection","pathway_id":None}),
            ("actor_attempt",{"requesting_actor":"other","private_rehearsal_options":[{"id":"r"}]},
             {"task":"actor_attempt","action":"WAIT"}),
            ("expression",{"expression_phase":"LEXICAL_REALIZATION_BEFORE_EXPERIENCE"},{"task":"expression","speech":"Hello"}),
            ("expression",{},{"task":"expression","surface":"Quiet."}),
            ("development",{"historically_possible_activity_affects":[{}],"historically_possible_memory_reaccess":[{}],
                "historically_possible_recurrent_routines":[{}],"historically_possible_witnessed_third_party_relations":[{}],
                "historically_possible_independent_directions":[{}]},{"task":"development","candidates":[]}),
        ]
        for p in (SONNET,DEEP):
            for task,packet,data in cases:
                with self.subTest(profile=p.family,task=task,packet=packet):
                    seen=[]
                    def mock(w):seen.append(w);return reply(p,data)
                    provider=ExplicitJSONLLMProvider(**opts(p),transport=mock)
                    self.assertEqual(provider.propose(task,packet),data)
                    self.assertEqual(body(seen[0]),{"task":task,"actor_source_packet":packet})
                    row=provider.usage_snapshot()["receipts"][-1]
                    self.assertEqual(row["handoff_ids"],list(active_handoffs(task,packet)))
                    self.assertEqual(row["request_bytes"],len(canonical(seen[0]).encode()))
                    self.assertEqual(row["prompt_sha256"],digest(system(seen[0])))
                    self.assertEqual(row["usage"]["input_tokens"],35)
                    self.assertNotIn("not returned",canonical(row))
                    self.assertEqual(seen[0]["max_tokens"],8192)
                    if p.family=="SONNET":
                        self.assertIn("<owner_contract>",system(seen[0]))
                        self.assertEqual(seen[0]["output_config"],{"effort":"medium"})
                    else:
                        self.assertIn("JSON shape illustration",system(seen[0]))
                        self.assertEqual(seen[0]["thinking"],{"type":"enabled"})
                        self.assertEqual(seen[0]["reasoning_effort"],"high")
        self.assertNotEqual(active_handoffs("expression",{}),
            active_handoffs("expression",{"expression_phase":"LEXICAL_REALIZATION_BEFORE_EXPERIENCE"}))

    def test_excluded_model_binding_and_incomplete_responses(self):
        with self.assertRaisesRegex(ValueError,"MODEL_FAMILY_EXCLUDED"):
            InferenceProfile("ASTRA","astra","https://example.invalid/chat/completions","CHAT_COMPATIBLE")
        with self.assertRaises(ValueError):
            InferenceProfile("SONNET","astra","https://api.anthropic.com/v1/messages","ANTHROPIC_MESSAGES")
        wrong=opts(SONNET);wrong["model"]="claude-sonnet-5"
        with self.assertRaisesRegex(ValueError,"PROFILE_BINDING"):
            ExplicitJSONLLMProvider(**wrong)
        for p in (SONNET,DEEP):
            data={"task":"development","candidates":[]}
            bad=reply(p,data)
            if p.family=="SONNET":bad["stop_reason"]="max_tokens"
            else:bad["choices"][0]["finish_reason"]="length"
            provider=ExplicitJSONLLMProvider(**opts(p),transport=lambda w:bad)
            with self.assertRaisesRegex(ValueError,"INCOMPLETE"):
                provider.propose("development",{})
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["attempts"],1)
            self.assertEqual(provider.usage_snapshot()["receipts"][-1]["outcome"],"REJECTED_OR_FAILED")

    def test_profile_identity_enters_existing_allocation_and_budget(self):
        with tempfile.TemporaryDirectory() as d:
            budget=LiveBudget(journal=Path(d)/"budget",max_calls=2,max_wire_bytes=1000000,
                input_token_ceiling=100000,completion_token_limit=8192,input_nanos_per_token=1,
                output_nanos_per_token=1,max_budget_nanos=500000,sourcefree_live_authorized=True,
                profiles={"sonnet":{"model":SONNET.model,"endpoint":SONNET.endpoint,
                    "input_token_ceiling":100000,"completion_token_limit":8192,
                    "input_nanos_per_token":1,"output_nanos_per_token":1}})
            def allocation(profile):
                o=opts(profile);del o["metrics_capacity"];del o["completion_token_limit"]
                return CombinedAllocationProvider("HISTORICAL",owner_head="a"*40,budget=budget,
                    reference_profile="sonnet",provider_options={"sonnet":{
                        **o,"sourcefree_checkpoint_attested":True}},
                    sourcefree_allocation_authorized=True)
            a=allocation(SONNET)
            other=InferenceProfile("SONNET",SONNET.model,SONNET.endpoint,SONNET.protocol,"high")
            b=allocation(other)
            self.assertNotEqual(a.identities["sonnet"],b.identities["sonnet"])
            self.assertEqual(budget.calls,0)

    def test_actual_history_live_history_both_model_codecs(self):
        # Reuse the actual R52 owner course, not a separate simulator.
        import sys
        root=Path(__file__).resolve().parents[1]
        if str(root) not in sys.path:sys.path.insert(0,str(root))
        neighbor=root.parents[1]/"NEIGHBORMULCH"/"tests"
        if str(neighbor) not in sys.path:sys.path.insert(0,str(neighbor))
        import test_neighbor_material_support_r17  # existing owner bootstrap
        import test_joined_generation_r33 as joined
        from test_continuing_life_r52 import Live
        from continuing_life_r52 import ContinuingLife
        from um_sorok_organism.runtime import ConstitutiveRuntime
        import mii
        results=[]
        from dataclasses import replace
        for profile in (SONNET,DEEP,replace(SONNET,live_situated_reuse=True),replace(DEEP,live_situated_reuse=True)):
            with tempfile.TemporaryDirectory() as d:
                folder=Path(d);db=folder/"life.sqlite"
                rt,sid,catalog,constructors=joined.JoinedGenerationCourt.setup(self,db)
                first=joined.LifeCheckpoint(sid);second=joined.LifeCheckpoint(sid,resumed=True);l=Live()
                wires=[]
                def hist_mock(w):
                    wires.append(w)
                    p=body(w)
                    data=(first if len(first.requests)<4 else second).call(p)
                    return reply(profile,data)
                def live_mock(w):
                    wires.append(w)
                    return reply(profile,l.call(expand_live_wire_request(body(w))))
                hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),
                        sourcefree_checkpoint_attested=True,transport=hist_mock)
                lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,
                        transport=live_mock,compact_exact_packet=True,compact_structured_packet=True)
                def opened(runtime):
                    return ContinuingLife(runtime,folder/"operator","mother",
                        historical_provider=hp,live_provider=lp,family_sources=(sid,),
                        period_catalog=catalog,sourcefree_attested=True,mii_module=mii)
                life=opened(rt)
                try:
                    for _ in range(3):life.historical_checkpoint()
                    life.finish_history()
                    self.assertEqual(rt.snapshot("nadia")["age_days"],100)
                    life.independent_absent_beat()
                finally:life.close();rt.close()
                rt=ConstitutiveRuntime(str(db));life=opened(rt)
                try:
                    life.resume_history();life.finish_history()
                    self.assertEqual(rt.snapshot("nadia")["age_days"],170)
                    self.assertEqual(constructors,["mother","father"])
                    self.assertTrue(rt.verify()["valid"])
                    self.assertFalse(life.status()["held"])
                    self.assertTrue(all(r["status"]=="RETURNED" for r in life.receipts()))
                    self.assertEqual(len(wires),7)
                    receipts=hp.usage_snapshot()["receipts"]+lp.usage_snapshot()["receipts"]
                    self.assertTrue(all(r["inference_profile_sha256"]==profile.identity for r in receipts))
                    self.assertTrue(all(r["attempts"]==1 for r in receipts))
                    results.append({"profile":profile.family,"native":digest({
                        "actors":rt.ledger.actors(),"world":rt.ledger.world(),"events":rt.ledger.events()}),
                        "calls":len(wires),"wire_bytes":sum(r["request_bytes"] for r in receipts),
                        "reported_fixture_input":sum(r["usage"]["input_tokens"] for r in receipts),
                        "age_days":170})
                finally:life.close();rt.close()
        self.assertEqual(len({r["native"] for r in results}),1)
        for i in (0,1):self.assertLessEqual(results[i+2]["wire_bytes"],results[i]["wire_bytes"])
        print("HANDOFF_ACTUAL_LIFE "+canonical(results))


    def test_checkpoint_deterministic_envelope_and_refusals(self):
        from copy import deepcopy
        from um_sorok_organism.inference_handoffs import expand_checkpoint_decisions
        r={"mode":"ORDINARY","context":{"clock":20,"source_ref":"actual-source"},
            "previous":{"batch_id":"b","history_hash":"h","events":[{"event_id":"earlier"}]}}
        policy={"actions":[],"formation":{"base":"NONE","rules":[]}}
        def row(**kwargs):return {"principal":"actor","operation":"CONTINUE_ACTOR_LIFE",
            "circumstances":{"policies":{"actor":policy}},**kwargs}
        ret=[[{"actor":"actor","meaning":"A possible interpretation","disposition":"REHEARSE"}]]
        response={"retrospective":ret,"prospective":[row(span=10),row(),row()]}
        response["prospective"][0]["circumstances"]["retrospective_event_index"]=0
        response["prospective"][-1]["circumstances"]["next_analytic_reads"]=[
            {"kind":"ACTOR_DOMAIN","actor":"actor","domain":"memories"}]
        out=expand_checkpoint_decisions(r,response)
        self.assertEqual(out,expand_checkpoint_decisions(r,response))
        self.assertEqual(out["retrospective"]["impressions"][0]["interpretations"],ret[0])
        self.assertEqual(out["retrospective"]["event_ids"],["earlier"])
        self.assertEqual([x["event_time"] for x in out["prospective"]],[31,32,33])
        self.assertEqual(out["prospective"][0]["circumstances"]["retrospective_event_id"],"earlier")
        self.assertEqual(len({x["event_id"] for x in out["prospective"]}),3)
        self.assertEqual(out["prospective"][0]["circumstances"]["policies"],{"actor":policy})
        cases=[]
        bad=deepcopy(response);bad["prospective"][-1]["next_analytic_reads"]=[];cases.append(bad)
        bad=deepcopy(response);bad["prospective"][0]["circumstances"]["next_analytic_reads"]=[];cases.append(bad)
        bad=deepcopy(response);bad["retrospective"]=[];cases.append(bad)
        bad=deepcopy(response);bad["prospective"][0]["event_time"]=31;cases.append(bad)
        bad=deepcopy(response);bad["prospective"][0]["circumstances"]["retrospective_event_index"]=True;cases.append(bad)
        bad=deepcopy(response);bad["prospective"][0]["span"]=False;cases.append(bad)
        bad=deepcopy(response);bad["prospective"][0]["circumstances"]["rehearsal"]={};cases.append(bad)
        for bad in cases:
            with self.assertRaises(ValueError):expand_checkpoint_decisions(r,bad)

    def test_principal_policy_f02_regression_and_actor_boundary(self):
        from copy import deepcopy
        from dataclasses import replace
        from um_sorok_organism.inference_handoffs import (
            expand_checkpoint_principal_decisions,expand_checkpoint_decisions)
        from um_sorok_organism.live_psychological_llm import _CHECKPOINT_INSTRUCTIONS
        r={"mode":"BOOTSTRAP","context":{"clock":20,"source_ref":"s",
            "actor_contexts":{"a":{},"b":{}}},"previous":None}
        own={"actions":[{"action":"WAIT"}],"formation":{"base":"LOCAL","rules":[]}}
        peer={"actions":[{"action":"WAIT"}],"formation":{"base":"NONE","rules":[]}}
        legacy={"retrospective":None,"prospective":[{"principal":"a",
            "operation":"CONTINUE_ACTOR_LIFE","circumstances":{"policies":{"a":own,"b":peer}}}
            for _ in range(3)]}
        semantic={"retrospective":None,"prospective":[{"principal":"a",
            "operation":"CONTINUE_ACTOR_LIFE","principal_policy":{"actions":[{"action":"WAIT"}],
            "formation":{"base":"LOCAL"}},"other_policies":[{"actor":"b","policy":peer}],
            "circumstances":{}} for _ in range(3)]}
        expected=expand_checkpoint_decisions(r,legacy)
        self.assertEqual(expand_checkpoint_principal_decisions(r,semantic),expected)
        self.assertNotIn("rules",semantic["prospective"][0]["principal_policy"]["formation"])
        bad=[]
        # F02 reported shape: a policy body in the actor-map slot, plus omitted rules.
        f02=deepcopy(legacy);f02["prospective"][0]["circumstances"]["policies"]={"actions":[{"action":"WAIT"}],"formation":{"base":"LOCAL"}}
        bad.append(f02)
        for key,value in (("principal","foreign"),("other_policies",[{"actor":"a","policy":peer}]),
                          ("other_policies",[{"actor":"foreign","policy":peer}]),("principal_policy",[]),
                          ("circumstances",{"policies":{}})):
            x=deepcopy(semantic);x["prospective"][0][key]=value;bad.append(x)
        for x in bad:
            with self.assertRaises(ValueError):expand_checkpoint_principal_decisions(r,x)
        for base in (SONNET,DEEP):
            with self.assertRaises(ValueError):replace(base,checkpoint_principal_policy=True)
            p=replace(base,checkpoint_scaffold=True,checkpoint_principal_policy=True)
            wire,_=compile_wire(p,"developmental_checkpoint",r,_CHECKPOINT_INSTRUCTIONS,r,8192,"max_tokens")
            self.assertIn('"principal_policy"',system(wire))
            self.assertIn('"other_policies"',system(wire))
            self.assertIn('"actions":[{"action":"WAIT"}]',system(wire))
            self.assertEqual(body(wire),r)
            provider=ExplicitDevelopmentalCheckpointProvider(**opts(p),
                sourcefree_checkpoint_attested=True,transport=lambda w:reply(p,semantic))
            r["context"]["grade"]="PROVISIONAL_SOURCEFREE_MODERN_GENERATION_PORT_NOT_NATIVE_OR_MODEL_ADEQUACY"
            self.assertEqual(provider.call(r),expand_checkpoint_decisions(r,legacy))
            receipt=provider.usage_snapshot()["receipts"][-1]
            self.assertEqual(receipt["checkpoint_response_abi"],"PRINCIPAL_POLICY_V2")
            terminal={"mode":"TERMINAL","context":r["context"],
                      "previous":{"batch_id":"b","history_hash":"h","events":[{"event_id":"e"}]}}
            w,_=compile_wire(p,"developmental_checkpoint",terminal,_CHECKPOINT_INSTRUCTIONS,terminal,8192,"max_tokens")
            self.assertNotIn("Typed formation extensions",system(w))
            self.assertNotIn("historically_possible_repair_techniques",system(w))
            self.assertIn("No REHEARSE",system(w))
            self.assertEqual(expand_checkpoint_principal_decisions(terminal,{"retrospective":[[]],"prospective":None}),
                             expand_checkpoint_decisions(terminal,{"retrospective":[[]],"prospective":None}))

    def test_actual_scaffold_history_live_resume(self):
        import sys
        from dataclasses import replace
        root=Path(__file__).resolve().parents[1]
        for p in (root,root.parents[1]/"NEIGHBORMULCH"/"tests"):
            if str(p) not in sys.path:sys.path.insert(0,str(p))
        import test_neighbor_material_support_r17
        import test_joined_generation_r33 as joined
        from test_continuing_life_r52 import Live
        from continuing_life_r52 import ContinuingLife
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.inference_handoffs import expand_checkpoint_decisions,expand_checkpoint_principal_decisions,expand_checkpoint_wire_request
        import mii
        results=[]
        for base,principal_abi,reuse in ((SONNET,False,False),(DEEP,False,False),(SONNET,True,False),(DEEP,True,False),
                                         (SONNET,False,True),(DEEP,True,True)):
            profile=replace(base,checkpoint_scaffold=True,checkpoint_principal_policy=principal_abi,
                            checkpoint_situated_reuse=reuse)
            with tempfile.TemporaryDirectory() as d:
                folder=Path(d);db=folder/"life.sqlite"
                rt,sid,catalog,_=joined.JoinedGenerationCourt.setup(self,db)
                first=joined.LifeCheckpoint(sid);second=joined.LifeCheckpoint(sid,resumed=True);l=Live()
                compressed=[];full=[];terminal_savings=[];situated_savings=[]
                def hist(w):
                    from um_sorok_organism import inference_handoffs as ih
                    from um_sorok_organism.live_psychological_llm import _CHECKPOINT_INSTRUCTIONS
                    r=expand_checkpoint_wire_request(body(w))
                    if "checkpoint_situated_references" in body(w):
                        self.assertTrue(reuse)
                        self.assertIn("SAME-CALL SITUATED REFERENCES",system(w))
                        old,_=ih.compile_wire(profile,"developmental_checkpoint",r,_CHECKPOINT_INSTRUCTIONS,r,8192,"max_tokens")
                        saved=len(canonical(old).encode())-len(canonical(w).encode())
                        self.assertGreater(saved,0);situated_savings.append(saved)
                    native=(first if len(first.requests)<4 else second).call(r)
                    ret=native["retrospective"];pros=native["prospective"]
                    semantic={"retrospective":None if ret is None else [v["interpretations"] for v in ret["impressions"]],
                              "prospective":None if pros is None else [
                                  {"principal":v["participants"][0],"operation":v["operation"],
                                   "circumstances":v["circumstances"],
                                   **({"span":v["interval"]["span"]} if v.get("interval") else {})}
                                  for v in pros]}
                    if principal_abi and pros:
                        for v in semantic["prospective"]:
                            c=dict(v["circumstances"]);policies=c.pop("policies")
                            v["circumstances"]=c;v["principal_policy"]=policies.get(v["principal"])
                            v["other_policies"]=[{"actor":a,"policy":p} for a,p in policies.items() if a!=v["principal"]]
                    expanded=(expand_checkpoint_principal_decisions if principal_abi else expand_checkpoint_decisions)(r,semantic)
                    if pros:
                        for a,b in zip(pros,expanded["prospective"]):
                            self.assertEqual({k:v for k,v in a.items() if k!="event_id"},
                                             {k:v for k,v in b.items() if k!="event_id"})
                    self.assertEqual(expanded["retrospective"],ret)
                    if r["mode"]!="TERMINAL":
                        self.assertIn("INSIDE circumstances",system(w))
                    else:
                        self.assertIn("INTERPRET_ONLY or ABSTAIN",system(w))
                        self.assertNotIn("Typed formation extensions",system(w))
                    self.assertNotIn("The retrospective object must",system(w))
                    if r["mode"]=="TERMINAL" and not principal_abi and not reuse:
                        from um_sorok_organism import inference_handoffs as ih
                        from um_sorok_organism.live_psychological_llm import _CHECKPOINT_INSTRUCTIONS
                        with patch.object(ih,"checkpoint_principal_instructions",
                            side_effect=lambda native,mode:ih.checkpoint_semantic_instructions(native)):
                            old,_=ih.compile_wire(profile,"developmental_checkpoint",r,_CHECKPOINT_INSTRUCTIONS,
                                r,8192,"max_tokens")
                        saved=len(canonical(old).encode())-len(canonical(w).encode())
                        self.assertGreater(saved,0)
                        terminal_savings.append(saved)
                    full.append(len(canonical(native).encode()))
                    compressed.append(len(canonical(semantic).encode()))
                    return reply(profile,semantic)
                hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),
                    sourcefree_checkpoint_attested=True,transport=hist)
                lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,
                    transport=lambda w:reply(profile,l.call(expand_live_wire_request(body(w)))))
                def opened(runtime):return ContinuingLife(runtime,folder/"operator","mother",
                    historical_provider=hp,live_provider=lp,family_sources=(sid,),period_catalog=catalog,
                    sourcefree_attested=True,mii_module=mii)
                life=opened(rt)
                try:
                    for _ in range(3):life.historical_checkpoint()
                    life.finish_history();life.independent_absent_beat()
                finally:life.close();rt.close()
                rt=ConstitutiveRuntime(str(db));life=opened(rt)
                try:
                    life.resume_history();life.finish_history()
                    self.assertEqual(rt.snapshot("nadia")["age_days"],170)
                    self.assertTrue(rt.verify()["valid"])
                    self.assertFalse(life.status()["held"])
                    self.assertEqual(len(hp.usage_snapshot()["receipts"]),6)
                    abi="PRINCIPAL_POLICY_V2" if principal_abi else "SEMANTIC_DECISIONS_V1"
                    self.assertTrue(all(x["checkpoint_response_abi"]==abi for x in hp.usage_snapshot()["receipts"]))
                    if not principal_abi:self.assertLess(sum(compressed),sum(full))
                    from um_sorok_organism.inference_lab import constitutive_continuation_report
                    before_native=life.native()
                    constitution=constitutive_continuation_report(life,sourcefree_attested=True)
                    self.assertEqual(life.native(),before_native)
                    history=constitution["groups"]["HISTORICAL"];live=constitution["groups"]["LIVE"]
                    self.assertGreater(history["committed_operations"],0)
                    self.assertGreater(history["elapsed_owner_clock_ticks"],0)
                    self.assertGreater(sum(history["local_semantic_tasks"].values()),0)
                    self.assertEqual(history["historical_event_remote_calls_recorded"],0)
                    self.assertEqual(live["committed_operations"],1)
                    self.assertEqual(live["live_provider_reservations"],1)
                    self.assertFalse(constitution["held"])
                    print("HANDOFF_R14_CONSTITUTION "+canonical(constitution))
                    from um_sorok_organism.wire_economy import summarize_wire_receipts
                    receipts=hp.usage_snapshot()["receipts"]+lp.usage_snapshot()["receipts"]
                    self.assertEqual(len(receipts),7)
                    self.assertTrue(all(r.get("wire_attribution") for r in receipts))
                    econ=summarize_wire_receipts(receipts)
                    self.assertEqual(sum(g["attempts"] for g in econ["groups"].values()),7)
                    self.assertEqual(sum(g["compiled_body_bytes"] for g in econ["groups"].values()),
                        sum(r["request_bytes"] for r in receipts))
                    print("HANDOFF_R13_SITUATED "+canonical({"family":profile.family,"principal_abi":principal_abi,
                        "reuse":reuse,"saved_bytes":sum(situated_savings),"projected_calls":len(situated_savings),
                        "refs":sum(r.get("situated_reference_count",0) for r in receipts),"wire_bytes":sum(r["request_bytes"] for r in receipts)}))
                    print("HANDOFF_R12_WIRE "+canonical({"family":profile.family,
                        "principal_abi":principal_abi,"terminal_savings":terminal_savings,"accounting":econ}))
                    results.append({"family":profile.family,"calls":7,"semantic_response_bytes":sum(compressed),
                        "native_response_bytes":sum(full),"native_state":digest({"actors":rt.ledger.actors(),
                            "world":rt.ledger.world(),"events":rt.ledger.events()})})
                finally:life.close();rt.close()
        self.assertEqual(len({r["native_state"] for r in results}),1)
        print("HANDOFF_CHECKPOINT_SCAFFOLD "+canonical(results))


    def test_constitutive_economy_actual_distinct_life_courses(self):
        # Existing owner courts, not parallel runtime or invented tapes.
        import sys
        root=Path(__file__).resolve().parents[1]
        for p in (root,root.parents[1]/"NEIGHBORMULCH"/"tests"):
            if str(p) not in sys.path:sys.path.insert(0,str(p))
        from test_continuing_life_r52 import ContinuingLifeCourt
        c=ContinuingLifeCourt()
        c.test_matched_longer_history_selective_context_whole_wire_and_native_equality()
        c.test_acquired_relational_contradiction_revaluation_consumed_in_live_turn()
        c.test_R81_independent_reciprocal_routine_through_actual_checkpoint_interval_and_revision()
        c.test_reviewed_demand_envelope_on_varying_actual_owner_courses()

    def test_constitutive_request_evidence_preserves_unknown_and_actor_scope(self):
        from um_sorok_organism.inference_lab import constitutive_request_evidence
        from um_sorok_organism.types import copy
        a={"age_days":120,"projects":[],"accessible_memories":[{"private":"DO_NOT_EXPORT"}],
            "accessible_memory_projection":{"full_accessible_count":7,"included_count":1},
            "exact_analytic_domain_index":{"memories":{"count":11},"forms":{"count":20}},
            "current_situated":{"recruited":[{"id":"PRIVATE_FORM"}],"dormant":["PRIVATE_DORMANT"],
                "inhibited":["x"],"antagonisms":[{"approach":["a"],"withhold":["b"]}],
                "currents":[{"kind":"RELATIONALLY_MEDIATED_ACTION_CURRENT","has_inhibited_source":True}],
                "candidate_actions":[{"project_courses":[],"practical_alternatives":[{"id":"PRIVATE_OPTION"}]}]}}
        b={"age_days":9000,"current_situated":{"recruited":[],"currents":[],"antagonisms":[]}}
        r={"mode":"ORDINARY","context":{"actor_contexts":{"PRIVATE_ACTOR":a,"PRIVATE_OTHER":b},
            "selected_exact_analytic_reads":[{}],"qualified_routine_windows":{}},"previous":{"events":[{},{}]}}
        before=canonical(r);e=constitutive_request_evidence("HISTORICAL",r)
        self.assertEqual(canonical(r),before)
        self.assertNotIn("PRIVATE",canonical(e));self.assertNotIn("DO_NOT_EXPORT",canonical(e))
        self.assertEqual(e["prior_actual_event_count"],2)
        first=next(v for v in e["actors"] if v["age_days"]==120)
        other=next(v for v in e["actors"] if v["age_days"]==9000)
        self.assertEqual(first["durable_domain_row_counts"]["memories"],11)
        self.assertEqual(first["standing_accessible_memory_count_when_explicit"],7)
        self.assertEqual(first["included_accessible_memories"],1)
        self.assertEqual(first["situated"]["mediated_currents_with_inhibited_source"],1)
        self.assertEqual(first["situated"]["antagonisms"],1)
        self.assertIsNone(other["durable_domain_row_counts"]["memories"])
        self.assertIsNone(other["included_accessible_memories"])
        self.assertEqual(other["situated"]["recruited"],0)
        self.assertIsNone(other["situated"]["dormant"])
        bad=copy(r);bad["context"]["actor_contexts"]["PRIVATE_ACTOR"]["accessible_memory_projection"]["full_accessible_count"]=False
        with self.assertRaises(ValueError):constitutive_request_evidence("HISTORICAL",bad)
        live={"grade":"FIXTURE","source":"PRIVATE_SOURCE","principal":"PRIVATE_ACTOR",
            "principal_packet":{"situated":a["current_situated"],"accessible":{"cues":[]},"private_rehearsal_options":[{}]},
            "peer_tips":{"PRIVATE_OTHER":{"recruited":[],"antagonisms":[{}],"currents":[]}}}
        e=constitutive_request_evidence("LIVE",live)
        self.assertNotIn("PRIVATE",canonical(e));self.assertEqual(e["principal"]["current_offers"]["private_rehearsal_options"],1)
        self.assertIsNone(e["principal"]["current_offers"]["possible_end_trials"])
        self.assertEqual(e["peers"][0]["situated"]["antagonisms"],1)
        self.assertIsNone(e["principal"]["durable_domain_row_counts"])

    def test_actor_attempt_indexed_selection_exact_native_lowering(self):
        from dataclasses import replace
        from um_sorok_organism.types import copy
        from um_sorok_organism.inference_handoffs import (
            expand_actor_attempt_selection, _ACTOR_SELECTION_ROSTERS)
        packet={"options":[{"action":"WAIT"}],
                "situated":{"candidate_actions":[{"action":"INSPECT"}]}}
        for roster,(source,native,fixed) in _ACTOR_SELECTION_ROSTERS.items():
            packet[roster]=[{source:"issued:"+roster,"operation":fixed or "INSPECT"}]
        for original in (SONNET,DEEP):
            profile=replace(original,actor_attempt_scaffold=True,live_situated_reuse=True)
            for roster,(source,native,fixed) in _ACTOR_SELECTION_ROSTERS.items():
                proposal={"task":"actor_attempt","selection":{"roster":roster,"index":0}}
                if roster=="private_rehearsal_options":
                    proposal["private_rehearsal_content"]="A remembered scene."
                expected={k:v for k,v in proposal.items() if k!="selection"}
                expected[native]="issued:"+roster
                if fixed:expected["action"]=fixed
                self.assertEqual(expand_actor_attempt_selection(packet,proposal),expected)
                seen=[]
                def transport(w):
                    seen.append(w)
                    self.assertIn("INDEXED ACTOR ATTEMPT",system(w))
                    return reply(profile,proposal)
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport)
                self.assertEqual(provider.propose("actor_attempt",packet),expected)
                self.assertEqual(len(seen),1)
                self.assertEqual(provider.usage_snapshot()["receipts"][-1]["actor_response_abi"],
                                 "INDEXED_ACTOR_SELECTION_V1")
        valid={"task":"actor_attempt","selection":{"roster":"possible_end_trials","index":0}}
        for bad in (
                {"roster":"situated.candidate_actions","index":0},
                {"roster":"possible_end_trials","index":True},
                {"roster":"possible_end_trials","index":-1},
                {"roster":"possible_end_trials","index":1},
                {"roster":"possible_end_trials","index":0,"actor":"other"}):
            with self.assertRaises(ValueError):
                expand_actor_attempt_selection(packet,{**valid,"selection":bad})
        for bad in ({**valid,"action":"WAIT"},{**valid,"practical_option_id":"anything"}):
            with self.assertRaises(ValueError):expand_actor_attempt_selection(packet,bad)
        duplicated=copy(packet)
        duplicated["ensemble_options"][0]["option_id"]=packet["practical_options"][0]["option_id"]
        with self.assertRaises(ValueError):
            expand_actor_attempt_selection(duplicated,{"task":"actor_attempt",
                "selection":{"roster":"practical_options","index":0}})
        def disabled_transport(w):return reply(SONNET,valid)
        disabled=ExplicitJSONLLMProvider(**opts(SONNET),transport=disabled_transport)
        with self.assertRaises(ValueError):disabled.propose("actor_attempt",packet)
        direct={"task":"actor_attempt","action":"WAIT"}
        self.assertEqual(expand_actor_attempt_selection(packet,direct),direct)

    def test_private_after_settlement_profile_is_not_outward_surface(self):
        from dataclasses import replace
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
        packet={"private_comparison_options":[{"rehearsal_id":"own:first"},{"rehearsal_id":"own:second"}]}
        proposed={"task":"actor_attempt","selection":{"roster":"private_comparison_options","index":0,"companion_index":1},
                  "private_rehearsal_realization":"ACTOR_LIMITED_SELF_LANGUAGE"}
        native={"task":"actor_attempt","action":"WAIT","private_rehearsal_id":"own:first",
                "private_rehearsal_companion_id":"own:second","private_rehearsal_realization":"ACTOR_LIMITED_SELF_LANGUAGE"}
        self.assertEqual(expand_actor_attempt_selection(packet,proposed),native)
        for bad in ({**proposed,"private_rehearsal_content":"prewritten"},
                    {**proposed,"private_rehearsal_realization":"OUTWARD_SURFACE"},
                    {**proposed,"selection":{"roster":"private_rehearsal_options","index":0}}):
            with self.assertRaises(ValueError):expand_actor_attempt_selection(packet,bad)
        settled={"expression_phase":"PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT","remembered_contents":["one","two"]}
        for original in (SONNET,DEEP):
            profile=replace(original,actor_attempt_scaffold=True)
            seen=[]
            def transport(w):seen.append(w);return reply(profile,proposed)
            self.assertEqual(ExplicitJSONLLMProvider(**opts(profile),transport=transport).propose("actor_attempt",packet),native)
            self.assertEqual(len(seen),1)
            for value in ("Perhaps these are different.",None):
                expected={"task":"expression","private_self_language":value}
                seen=[]
                def articulate(w):seen.append(w);return reply(profile,expected)
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=articulate)
                self.assertEqual(provider.propose("expression",settled),expected)
                self.assertEqual(len(seen),1)
                self.assertEqual(body(seen[0]),{"task":"expression","actor_source_packet":settled})
                self.assertEqual(active_handoffs("expression",settled),("PRIVATE_SELF_LANGUAGE",))
                self.assertEqual(provider.usage_snapshot()["receipts"][-1]["handoff_ids"],["PRIVATE_SELF_LANGUAGE"])
            for bad in ({"task":"expression","surface":"Public."},
                        {"task":"expression","private_self_language":" "},
                        {"task":"expression","private_self_language":"x"*513},
                        {"task":"expression","private_self_language":None,"speech":"Public."}):
                with self.assertRaisesRegex(ValueError,"REMOTE_MODEL_BAD_PRIVATE_SELF_LANGUAGE"):
                    ExplicitJSONLLMProvider(**opts(profile),transport=lambda w:reply(profile,bad)).propose("expression",settled)

    def test_live_situated_rosters_compound(self):
        from um_sorok_organism.types import copy
        from um_sorok_organism.inference_handoffs import (
            compile_live_situated_rosters, expand_live_situated_rosters, _situated_pressures)
        from um_sorok_organism.live_psychological_llm import expand_actor_wire_request
        def action(name, letter):
            row={"action":name,"basis":[letter*700],
                 "support_currents":[{"detail":letter*1200}],
                 "opposed_currents":[],"psychodynamic_status":"QUALIFIED"}
            row["practical_alternatives"]=[
                {"option_id":str(i),"recruitment_pressures":_situated_pressures(row)}
                for i in range(6)]
            return row
        issued=[action("WAIT","a")]
        wider=[action("WAIT","b"),action("INSPECT","b")]
        packet={"actor":{"id":"a"},"options":issued,
                "situated":{"candidate_actions":wider},
                "practical_options":copy(issued[0]["practical_alternatives"])}
        projected,banks,count=compile_live_situated_rosters(packet)
        self.assertGreater(count,0)
        self.assertEqual(set(banks),{"options","situated.candidate_actions"})
        self.assertEqual(expand_live_situated_rosters(projected,banks),packet)
        self.assertNotEqual(packet["options"],packet["situated"]["candidate_actions"])
        with self.assertRaises(ValueError):
            expand_live_situated_rosters(projected,{"peer_tips":banks["options"]})
        tampered=copy(projected)
        tampered["options"][0]["practical_alternatives"][0]["recruitment_pressures"]={"$situated_value":999}
        with self.assertRaises(ValueError):
            expand_live_situated_rosters(tampered,banks)
        collision=copy(packet);collision["user_text"]={"$situated_value":0}
        self.assertEqual(compile_live_situated_rosters(collision),(collision,{},0))
        actor_body={"task":"actor_attempt","actor_source_packet":projected,
                    "same_call_situated_rosters":banks}
        self.assertEqual(expand_actor_wire_request(actor_body)["actor_source_packet"],packet)
        combined={"grade":"test","source":"test","principal":"a","principal_packet":projected,
                  "peer_tips":{"b":{"body":"unchanged"}},"principal_situated_rosters":banks}
        restored=expand_live_wire_request(combined)
        self.assertEqual(restored["principal_packet"],packet)
        self.assertEqual(restored["peer_tips"],combined["peer_tips"])
        # Exercise both isolated provider codecs, including the preexisting
        # ordered flat projection. Require an actual smaller full wire.
        from dataclasses import replace
        for original in (SONNET,DEEP):
            sizes=[]
            for compact in (False,True):
                profile=replace(original,live_situated_reuse=compact)
                seen=[]
                proposal={"task":"actor_attempt","action":"WAIT"}
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),
                                     {"task":"actor_attempt","actor_source_packet":packet})
                    seen.append(w)
                    return reply(profile,proposal)
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport,
                    compact_exact_packet=True,compact_structured_packet=True)
                self.assertEqual(provider.propose("actor_attempt",packet),proposal)
                self.assertEqual(len(seen),1)
                receipt=provider.usage_snapshot()["receipts"][-1]
                sizes.append(receipt["request_bytes"])
                self.assertEqual(receipt["request_bytes"],len(canonical(seen[0]).encode("utf-8")))
                if compact:
                    self.assertGreater(receipt["situated_reference_count"],0)
                    self.assertIn("EXACT SAME-CALL SITUATED ROSTERS",system(seen[0]))
            self.assertLess(sizes[1],sizes[0])

    def test_compound_live_issued_options_and_peer_scope(self):
        from dataclasses import replace
        from um_sorok_organism.types import copy
        from um_sorok_organism.inference_handoffs import _situated_pressures,compile_issued_option_projection,compile_live_peer_rosters
        def rows(a):
            result=[]
            for op in ("WAIT","REST","SIGNAL"):
                row={"action":op,"basis":[(a+op)*350],"support_currents":[{"detail":(a+op)*400}],
                     "opposed_currents":[],"psychodynamic_status":"QUALIFIED","only_wider":"yes"}
                row["practical_alternatives"]=[{"option_id":a+op+str(i),"recruitment_pressures":_situated_pressures(row)}
                                               for i in range(4)]
                result.append(row)
            return result
        wider=rows("principal")
        issued=[copy(wider[1]),copy(wider[0])]
        issued[0].pop("only_wider");issued[0]["project_courses"]=[]
        issued[1]["practical_alternatives"]=issued[1]["practical_alternatives"][1:]
        request={"grade":"SOURCEFREE_CONDITIONAL_LIVE_TURN_NOT_MODEL_ADEQUACY","source":"test",
                 "principal":"a","principal_packet":{"actor":{"id":"a"},"options":issued,
                 "situated":{"candidate_actions":wider},
                 "practical_options":[copy(q) for o in issued for q in o["practical_alternatives"]]},
                 "peer_tips":{a:{"actor":{"id":a},"candidate_actions":rows(a),
                 "accessible":{"cues":[{"id":"only-"+a}]},"not_principal_access_or_coactor_consent":True}
                 for a in ("b","c")}}
        before=copy(request)
        # Direct witness of the new composition, regardless of whether this
        # particular complete wire wins over the incumbent roster codec.
        pp,desc,n=compile_issued_option_projection(request["principal_packet"])
        self.assertEqual(n,2)
        peers,banks,count=compile_live_peer_rosters(request["peer_tips"])
        self.assertGreater(count,0)
        wire={**copy(request),"principal_packet":pp,"principal_issued_options":desc,
              "peer_tips":peers,"peer_situated_rosters":banks}
        self.assertEqual(expand_live_wire_request(wire),request)
        self.assertEqual(set(banks),{"b","c"})
        bad=copy(wire);bad["principal_issued_options"]["actor"]="b"
        with self.assertRaisesRegex(ValueError,"ISSUED_OPTION_PROJECTION"):
            expand_live_wire_request(bad)
        bad=copy(wire);bad["principal"]="b"
        with self.assertRaisesRegex(ValueError,"LIVE_ISSUED_OPTION_PRINCIPAL"):
            expand_live_wire_request(bad)
        proposal={"policies":{"a":{"actions":[{"action":"REST"}],"formation":{"base":"NONE","rules":[]}}}}
        for original in (SONNET,DEEP):
            sizes=[]
            for reuse in (False,True):
                profile=replace(original,live_situated_reuse=reuse);seen=[]
                def transport(w):
                    self.assertEqual(expand_live_wire_request(body(w)),request)
                    seen.append(w);return reply(profile,proposal)
                provider=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=transport,
                     compact_exact_packet=True,compact_structured_packet=True)
                self.assertEqual(provider.call(request),proposal)
                self.assertEqual(len(seen),1);self.assertEqual(request,before)
                receipt=provider.usage_snapshot()["receipts"][-1]
                sizes.append(receipt["request_bytes"])
                if reuse:
                    self.assertGreater(receipt["peer_situated_reference_count"],0)
                    wire=body(seen[0])
                    self.assertEqual(set(wire["peer_situated_rosters"]),{"b","c"})
                    if "principal_issued_options" in wire:
                        self.assertEqual(receipt["issued_option_reference_count"],2)
                        self.assertIn("principal_issued_options",receipt["wire_attribution"]["user_packet_sections"])
                    else:
                        self.assertEqual(receipt["issued_option_reference_count"],0)
            self.assertLess(sizes[1],sizes[0])
            print("IE_COMPOUND_LIVE_ISSUED_WIRE",original.family,*sizes,flush=True)
            # A large literal shared field not expressible as a situated
            # pressure bank makes the option-delta encoding advantageous.
            winning=copy(request);p=winning["principal_packet"]
            # Keep this witness within the unchanged raw 512KiB limit.
            for peer in winning["peer_tips"].values():
                peer["candidate_actions"]=peer["candidate_actions"][:1]
            for row in p["situated"]["candidate_actions"]:
                row["distinct_literal_context"]="historical-"+row["action"]*6000
            for row in p["options"]:
                row["distinct_literal_context"]=next(q["distinct_literal_context"] for q in p["situated"]["candidate_actions"] if q["action"]==row["action"])
            profile=replace(original,live_situated_reuse=True);seen=[]
            def transport(w):
                self.assertEqual(expand_live_wire_request(body(w)),winning)
                seen.append(w);return reply(profile,proposal)
            provider=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=transport,
                compact_exact_packet=True,compact_structured_packet=True)
            self.assertLessEqual(len(canonical(winning).encode("utf-8")),512*1024)
            self.assertEqual(provider.call(winning),proposal)
            self.assertEqual(len(seen),1)
            receipt=provider.usage_snapshot()["receipts"][-1]
            self.assertEqual(receipt["issued_option_reference_count"],2)
            self.assertIn("principal_issued_options",body(seen[0]))
            self.assertIn("principal_issued_options",receipt["wire_attribution"]["user_packet_sections"])

    def test_peer_situated_rosters_exact_and_scoped(self):
        from dataclasses import replace
        from um_sorok_organism.types import copy
        from um_sorok_organism.inference_handoffs import (
            compile_live_peer_rosters,expand_live_peer_rosters,_situated_pressures)
        def peer(a,letter):
            rows=[]
            for op in ('WAIT','INSPECT','SING'):
                row={'action':op,'basis':[letter*700],'support_currents':[{'detail':letter*1200}],
                     'opposed_currents':[],'psychodynamic_status':'QUALIFIED'}
                row['practical_alternatives']=[{'option_id':a+op+str(i),
                    'recruitment_pressures':_situated_pressures(row)} for i in range(6)]
                rows.append(row)
            return {'actor':{'id':a},'candidate_actions':rows,'accessible':{'cues':[{'id':'private-'+a}]},
                    'not_principal_access_or_coactor_consent':True}
        peers={'b':peer('b','b'),'c':peer('c','c')};before=copy(peers)
        projected,banks,count=compile_live_peer_rosters(peers)
        self.assertGreater(count,0);self.assertEqual(peers,before)
        self.assertEqual(expand_live_peer_rosters(projected,banks),peers)
        self.assertEqual(projected['b']['accessible'],peers['b']['accessible'])
        bad=copy(banks);bad['b'],bad['c']=bad['c'],bad['b']
        with self.assertRaisesRegex(ValueError,'LIVE_PEER_ROSTER_DIGEST'):
            expand_live_peer_rosters(projected,bad)
        bad=copy(banks);bad['alien']=bad.pop('b')
        with self.assertRaisesRegex(ValueError,'LIVE_PEER_ROSTER_SCOPE'):
            expand_live_peer_rosters(projected,bad)
        bad=copy(projected);bad['b']['actor']['id']='c'
        with self.assertRaisesRegex(ValueError,'LIVE_PEER_ROSTER_BINDING'):
            expand_live_peer_rosters(bad,banks)
        collision=copy(peers);collision['b']['literal']={'$situated_value':0}
        pp,bb,_=compile_live_peer_rosters(collision)
        self.assertEqual(set(bb),{'c'});self.assertEqual(pp['b'],collision['b'])
        self.assertEqual(expand_live_peer_rosters(pp,bb),collision)
        request={'grade':'SOURCEFREE_CONDITIONAL_LIVE_TURN_NOT_MODEL_ADEQUACY',
                 'source':'test','principal':'a','principal_packet':{'actor':{'id':'a'},'options':[{'action':'WAIT'}]},
                 'peer_tips':peers}
        proposal={'policies':{'a':{'actions':[{'action':'WAIT'}],'formation':{'base':'NONE','rules':[]}}}}
        for original in (SONNET,DEEP):
            sizes=[]
            for compact in (False,True):
                profile=replace(original,live_situated_reuse=compact)
                seen=[]
                def transport(w):
                    self.assertEqual(expand_live_wire_request(body(w)),request)
                    seen.append(w);return reply(profile,proposal)
                provider=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=transport)
                self.assertEqual(provider.call(request),proposal);self.assertEqual(len(seen),1)
                receipt=provider.usage_snapshot()['receipts'][-1]
                self.assertEqual(receipt['request_bytes'],len(canonical(seen[0]).encode('utf-8')))
                sizes.append(receipt['request_bytes'])
                if compact:
                    self.assertGreater(receipt['peer_situated_reference_count'],0)
                    self.assertIn('PEER-LOCAL EXACT ROSTERS',system(seen[0]))
            self.assertLess(sizes[1],sizes[0])

    def test_situated_reference_strict_inverse_and_terminal_grammar(self):
        from dataclasses import replace
        from um_sorok_organism.inference_handoffs import (compile_checkpoint_situated_references,
            expand_checkpoint_wire_request,_situated_project_course,_situated_pressures)
        from um_sorok_organism.types import copy
        from um_sorok_organism.live_psychological_llm import _CHECKPOINT_INSTRUCTIONS
        project={"id":"p","object":"particular object "*20,"motive":"particular motive "*20,
                 "recruitment_basis":["r"*120]}
        actor={"projects":[project],"current_situated":{"actor":"a","clock":3,"candidate_actions":[]}}
        c=_situated_project_course(actor,"p")
        a={"action":"WORK","basis":["b"*150],"support_currents":["c"*180],
           "project_courses":[copy(c)],"practical_alternatives":[]}
        a["practical_alternatives"]=[{"option_id":"1","recruitment_pressures":_situated_pressures(a),
            "anticipated_difference":{"feature":"different object "*24}},
            {"option_id":"2","recruitment_pressures":_situated_pressures(a),
            "anticipated_difference":{"feature":"different object "*24}}]
        a["practical_alternatives"][1]["recruitment_pressures"]["psychodynamic_status"]="NOT_EQUAL"
        actor["current_situated"]["candidate_actions"]=[a,copy(a)]
        other=copy(actor);other["current_situated"]["actor"]="other";other["projects"]=[]
        native={"mode":"TERMINAL","context":{"actor_contexts":{"a":actor,"other":other},
            "selected_exact_analytic_reads":[]},"previous":{"events":[]}}
        original=canonical(native)
        wire,count=compile_checkpoint_situated_references(native)
        self.assertGreater(count,0);self.assertEqual(canonical(native),original)
        self.assertEqual(canonical(expand_checkpoint_wire_request(wire)),original)
        ac=wire["context"]["actor_contexts"]["a"];oc=wire["context"]["actor_contexts"]["other"]
        self.assertEqual(ac["current_situated"]["candidate_actions"][0]["project_courses"][0],
            {"project_id":"p","$project_course":True})
        self.assertEqual(oc["current_situated"]["candidate_actions"][0]["project_courses"][0],c)
        self.assertEqual(ac["current_situated"]["candidate_actions"][0]["practical_alternatives"][0]["recruitment_pressures"],
            {"$option_pressures":True})
        for mutate in (
            lambda x:x["context"]["actor_contexts"]["a"]["current_situated"]["candidate_actions"][0]["project_courses"][0].update(project_id="missing"),
            lambda x:x["context"]["actor_contexts"]["a"]["current_situated"]["candidate_actions"][0]["project_courses"][0].update(extra=True),
            lambda x:x["context"]["actor_contexts"]["a"]["current_situated"]["candidate_actions"][0]["practical_alternatives"][0].update(anticipated_difference={"$situated_value":True}),
            lambda x:x["context"]["actor_contexts"]["a"]["current_situated"]["candidate_actions"][0].update(arbitrary={"$situated_value":0}),
            lambda x:x["context"]["actor_contexts"]["a"]["situated_wire_values"].append({"field":"basis","value":[]}),
            lambda x:x.update(checkpoint_situated_references=1)):
            bad=copy(wire);mutate(bad)
            with self.assertRaises(ValueError):expand_checkpoint_wire_request(bad)
        for base in (SONNET,DEEP):
            p=replace(base,checkpoint_scaffold=True,checkpoint_situated_reuse=True)
            out,_=compile_wire(p,"developmental_checkpoint",native,_CHECKPOINT_INSTRUCTIONS,wire,8192,"max_tokens")
            self.assertIn("SAME-CALL SITUATED REFERENCES",system(out))
            self.assertIn("INTERPRET_ONLY or ABSTAIN",system(out))
            self.assertNotIn("Typed formation extensions",system(out))
            # R10 rule must also survive terminal ABI reduction.
            projected=copy(wire);projected["checkpoint_context_references"]=[]
            out,_=compile_wire(p,"developmental_checkpoint",native,_CHECKPOINT_INSTRUCTIONS,projected,8192,"max_tokens")
            self.assertIn("SAME-CALL CHECKPOINT REFERENCES",system(out))
        colliding=copy(native);colliding["context"]["actor_contexts"]["a"]["current_situated"]["arbitrary"]={"$situated_value":0}
        projected,n=compile_checkpoint_situated_references(colliding)
        self.assertEqual(n,0);self.assertEqual(projected,colliding)


    def test_ordinary_object_afterlives_actual_owner_course(self):
        """Existing MAKE -> received object -> optional orientation/end -> cold trial.
        The callback constructs meaning; no provider quality claim or injected state.
        """
        from dataclasses import replace
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        from modern_generation_port_r28 import ConditionalPolicy,policy_check
        from test_cultural_mediation_r3 import SEED
        from um_sorok_organism.types import copy
        f="historically_possible_material_meanings";g="historically_possible_incidental_goods"
        results=[]
        with tempfile.TemporaryDirectory() as d:
            for arm in ("native","sonnet","deep","abstain"):
                profile=replace(SONNET if arm=="sonnet" else DEEP,development_scaffold=True)
                state={"phase":"make","target":None};pending={};seen=[];fallback=HeuristicSemanticProvider()
                attempt_wires=[];attempt_pending={}
                from um_sorok_organism.live_psychological_llm import expand_actor_wire_request
                attempt_profile=replace(profile,live_situated_reuse=True,actor_attempt_scaffold=True)
                def attempt_transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),
                                     {"task":"actor_attempt","actor_source_packet":attempt_pending["packet"]})
                    attempt_wires.append(len(canonical(w).encode("utf-8")))
                    return reply(attempt_profile,attempt_pending["proposal"])
                attempt_provider=ExplicitJSONLLMProvider(**opts(attempt_profile),transport=attempt_transport,
                    compact_exact_packet=True,compact_structured_packet=True)
                def transport(w):
                    self.assertIn("ORDINARY OBJECT AFTERLIVES",system(w))
                    self.assertIn("ORDINARY_OBJECT_INVESTMENT",system(w))
                    self.assertIn("INCIDENTAL_OBJECT_END",system(w))
                    self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                    seen.append(len(canonical(w).encode()))
                    return reply(profile,pending["response"])
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport)
                def cb(task,p):
                    if task=="adult_constructor":return fallback.propose(task,p)
                    if task=="actor_attempt":
                        if state["phase"]=="trial" and p["actor"]["id"]=="father":
                            trials=[x for x in p.get("possible_end_trials",[])
                                    if x.get("source_material_object_ref")==state["target"]
                                    and x.get("operation")=="INSPECT"]
                            proposal=({"task":task,"possible_end_trial_id":trials[0]["trial_id"]}
                                      if trials else {"task":task,"action":"WAIT"})
                            if arm in ("sonnet","deep"):
                                model_proposal=({"task":task,"selection":{"roster":"possible_end_trials",
                                    "index":p["possible_end_trials"].index(trials[0])}}
                                    if trials else proposal)
                                attempt_pending.update(packet=p,proposal=model_proposal)
                                lowered=attempt_provider.propose(task,p)
                                self.assertEqual(lowered,proposal)
                                return lowered
                            return proposal
                        return fallback.propose(task,p)
                    if task=="expression":return {"task":task,"surface":"Ordinary activity continues."}
                    self.assertEqual(task,"development")
                    if state["phase"]!="make" or p["actor"]["id"]!="father":
                        return {"task":task,"candidates":[]}
                    eligible=[q for q in p.get(g,[]) if any(c.get("id")==q["source_cue_ref"]
                        and c.get("kind")=="performed_make_object" for c in p["experience"]["perceived_cues"])]
                    self.assertEqual(len(eligible),1)
                    q=eligible[0];obj=q["world_material_object_ref"];state["target"]=obj
                    rows=[x for x in p[f] if x["material_object_ref"]==obj]
                    self.assertEqual(len(rows),1)
                    j=rows[0];self.assertNotIn("incidental_object_end_basis",q)
                    a={"orientation":"SUSTAIN"}
                    v={"possible_object":"discover whether this made thing can be maintained through use",
                       "possible_means":["INSPECT","REPAIR"]}
                    items=[{"offer":f,"index":p[f].index(j),"construct":"ORDINARY_OBJECT_INVESTMENT","augment":a},
                           {"offer":g,"index":p[g].index(q),"construct":"INCIDENTAL_OBJECT_END","augment":v}]
                    native={"task":task,"candidates":[{"kind":"INVEST_MATERIAL_OBJECT",
                        "material_object_ref":obj,**a},{"kind":"NOTICE_POSSIBLE_END",
                        "perceived_cue_ref":q["source_cue_ref"],"origin_material_object_ref":obj,
                        **v,"cue_terms":["material_object"]}]}
                    response={"task":task,"decisions":items}
                    self.assertEqual(expand_development_decisions(p,response),native)
                    # Same actual two offers through historical/live conditional compiler.
                    rules=[{"offer":i["offer"],"construct":i["construct"],"augment":i["augment"],
                            "match":p[i["offer"]][i["index"]]} for i in items]
                    pol={"formation":{"base":"NONE","rules":rules}}
                    policy_check(pol);self.assertEqual(ConditionalPolicy({"father":pol}).propose(task,p),native)
                    if arm=="abstain":return {"task":task,"candidates":[]}
                    if arm=="native":return native
                    pending.update(packet=p,response=response)
                    expanded=provider.propose(task,p);self.assertEqual(expanded,native)
                    return expanded
                service=ValidatingSemanticService(CallbackLLMProvider(cb))
                db=Path(d)/(arm+".sqlite")
                rt=ConstitutiveRuntime(str(db),semantic=service)
                try:
                    rt.initialize([("father","Father",SEED),("mother","Mother",SEED)])
                    self.assertEqual(rt.step("father",requested_action="MAKE_OBJECT")["status"],"PERFORMED")
                    a=rt.snapshot("father");formed=arm!="abstain"
                    self.assertEqual(len(a["material_investments"]),int(formed))
                    self.assertEqual(len(a["possible_ends"]),int(formed))
                    if formed:
                        self.assertNotIn("personal_meaning",a["material_investments"][0])
                        self.assertEqual(a["possible_ends"][0]["status"],"POSSIBLE_NOT_ACQUIRED_MOTIVE")
                    self.assertTrue(rt.verify()["valid"])
                finally:rt.close()
                rt=ConstitutiveRuntime(str(db),semantic=service)
                try:
                    currents=[c for c in rt.situated("father")["currents"]
                              if c.get("kind")=="MATERIAL_OBJECT_HISTORICAL_INVESTMENT_RECRUITED"]
                    self.assertEqual(bool(currents),formed)
                    state["phase"]="trial"
                    out=rt.step("father")
                    self.assertEqual(out["attempt"],"INSPECT" if formed else "WAIT")
                    self.assertTrue(rt.verify()["valid"])
                    results.append({"arm":arm,"attempt":out["attempt"],"actor":rt.snapshot("father"),
                        "world":rt.ledger.world(),"actors":rt.ledger.actors(),"events":rt.ledger.events(),
                        "wire_bytes":sum(seen),"attempt_wire_bytes":sum(attempt_wires)})
                finally:rt.close()
            for result in results[1:3]:
                for k in ("attempt","actor","world","actors","events"):
                    self.assertEqual(result[k],results[0][k],k)
                self.assertGreater(result["wire_bytes"],0)
                self.assertGreater(result["attempt_wire_bytes"],0)
            print("HANDOFF_R15_OBJECT_AFTERLIVES "+canonical([{"arm":x["arm"],"attempt":x["attempt"],
                "wire_bytes":x["wire_bytes"],"actor_sha256":digest(x["actor"])} for x in results]))

    def test_ordinary_object_affordance_binding_and_nonformation(self):
        from dataclasses import replace
        from um_sorok_organism.inference_handoffs import (expand_development_decisions,
            ordinary_object_affordance_instructions)
        from modern_generation_port_r28 import RecursionRefusal
        from um_sorok_organism.types import copy
        f="historically_possible_material_meanings";g="historically_possible_incidental_goods"
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"exp","participated":True,
                "perceived_cues":[{"id":"sign","material_object_ref":"object"}]},
            "evidence_path":{"event":"event"},
            f:[{"material_object_ref":"object","first_person_source_refs":["encounter"],
                "candidate_meanings":["SUSTAIN","WITHHOLD","UNRESOLVED","NO_DURABLE_ACQUISITION"]}],
            g:[{"world_material_object_ref":"object","source_cue_ref":"sign",
                "origin_event_ref":"event","candidate_future_activities":["INSPECT","REPAIR","ORIENT"]}]}
        i={"offer":f,"index":0,"construct":"ORDINARY_OBJECT_INVESTMENT","augment":{"orientation":"WITHHOLD"}}
        j={"offer":g,"index":0,"construct":"INCIDENTAL_OBJECT_END",
           "augment":{"possible_object":"a new way of using the thing","possible_means":["INSPECT"]}}
        def lower(packet,*items):
            return expand_development_decisions(packet,{"task":"development","decisions":list(items)})
        self.assertEqual(lower(p)["candidates"],[])
        self.assertEqual(lower(p,i,j)["candidates"][1]["origin_material_object_ref"],"object")
        strict=copy(p);strict[g][0]["incidental_object_end_basis"]={"id":"actual-qualified-basis"}
        self.assertEqual(lower(strict,j)["candidates"][0]["incidental_object_end_basis"],
                         strict[g][0]["incidental_object_end_basis"])
        for packet,item in (
            ({**p,f:[]},i),({**p,g:[]},j),({**p,f:p[f]*2},i),
            ({**p,"experience":{**p["experience"],"actor":"other"}},i),
            ({**p,"experience":{**p["experience"],"perceived_cues":[]}},j),
            ({**p,"evidence_path":{"event":"stale"}},j),
            (p,{**i,"augment":{"orientation":"SUSTAIN","personal_meaning":"invented stronger route"}}),
            (p,{**i,"augment":{"orientation":"NO_DURABLE_ACQUISITION"}}),
            (p,{**j,"augment":{**j["augment"],"perceived_cue_ref":"invented"}}),
            (strict,{**j,"augment":{**j["augment"],"possible_means":["ORIENT"]}})):
            with self.assertRaises((ValueError,RecursionRefusal)):lower(packet,item)
        self.assertEqual(ordinary_object_affordance_instructions("development",{},indexed=True),"")
        self.assertEqual(ordinary_object_affordance_instructions("developmental_checkpoint",{"mode":"TERMINAL"}),"")
        self.assertIn("Future conditional",ordinary_object_affordance_instructions("live_conditional_turn",{}))
        self.assertIn("complete native carrier",ordinary_object_affordance_instructions("development",{f:p[f]}))
        self.assertNotIn("INCIDENTAL_OBJECT_END",ordinary_object_affordance_instructions("development",{f:p[f]},indexed=True))

    def test_development_indexed_semantic_decisions_actual_owner_course(self):
        from dataclasses import replace
        from um_sorok_organism.semantics import CallbackLLMProvider
        from test_early_ordinary_practice_r66 import EarlyOrdinaryPractice
        original=CallbackLLMProvider.propose
        owner=EarlyOrdinaryPractice()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            baseline=owner.productive_ordinary_arm(root/"native.db",True,transfer=True,affect=True,local_period=True)
            for profile in (SONNET,DEEP):
                p=replace(profile,development_scaffold=True)
                pending={}; measures=[];kinds=[]
                def answer(wire):
                    self.assertIn("DEVELOPMENT DECISIONS V1",system(wire))
                    self.assertEqual(body(wire)["actor_source_packet"],pending["packet"])
                    return reply(p,pending["decisions"])
                provider=ExplicitJSONLLMProvider(**opts(p),transport=answer)
                def bridge(callback,task,packet):
                    native=original(callback,task,packet)
                    if task!="development":return native
                    decisions=[];targeted=[]
                    for c in native["candidates"]:
                        if c.get("kind")=="ACQUIRE_ACTIVITY_AFFECT" and c.get("basis",{}).get("formation_source")=="OWN_ORDINARY_PROJECT_EXERCISE":
                            field="historically_possible_activity_affects"
                            decisions.append({"offer":field,"index":packet[field].index(c["basis"]),
                                "construct":"ACTIVITY_AFFECT","augment":{k:c[k] for k in ("affect_name","personal_sense","course_orientation")}})
                            targeted.append("ACTIVITY_AFFECT")
                        elif c.get("ordinary_vocal_context_transfer"):
                            field="historically_possible_ordinary_context_transfers"
                            decisions.append({"offer":field,"index":packet[field].index(c),"construct":"EXACT","augment":{}})
                            targeted.append("CONTEXT_TRANSFER")
                        else:decisions.append({"candidate":c})
                    if not targeted:return native
                    pending.update(packet=packet,decisions={"task":task,"decisions":decisions})
                    expanded=provider.propose(task,packet)
                    self.assertEqual(expanded,native)
                    kinds.extend(targeted)
                    measures.append((len(canonical(native).encode()),len(canonical(pending["decisions"]).encode())))
                    receipt=provider.usage_snapshot()["receipts"][-1]
                    self.assertEqual(receipt["development_response_abi"],"INDEXED_DEVELOPMENT_DECISIONS_V1")
                    self.assertEqual(receipt["development_native_response_sha256"],digest(native))
                    self.assertEqual(receipt["development_semantic_response_sha256"],digest(pending["decisions"]))
                    return expanded
                with patch.object(CallbackLLMProvider,"propose",bridge):
                    after=owner.productive_ordinary_arm(root/(p.family+".db"),True,transfer=True,affect=True,local_period=True)
                self.assertEqual(after,baseline)
                self.assertEqual(kinds.count("CONTEXT_TRANSFER"),1)
                self.assertEqual(kinds.count("ACTIVITY_AFFECT"),4)
                self.assertEqual(len(after["projects"][0]["ordinary_vocal_context_transfers"]),1)
                affects=[a for e in after["expectations"] for a in e.get("affective_organizations",[])]
                self.assertEqual(len(affects),4)
                self.assertEqual({a["basis"]["location"] for a in affects},{"home","workshop"})
                self.assertTrue(any(a["depth"]==2 for a in affects))
                self.assertEqual(after["practice_exposures"][-1]["modeled_practice_hours"],15)
                self.assertEqual(sum(x for x,y in measures)>sum(y for x,y in measures),True)
                print("HANDOFF_R3_ACTUAL_DEVELOPMENT",canonical({"family":p.family,"nominations":kinds,
                    "native_bytes":sum(x for x,y in measures),"decision_bytes":sum(y for x,y in measures),
                    "native_actor_sha256":digest(after),"fixture_only":True}))

    def test_development_indexed_decision_negative_controls(self):
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        from dataclasses import replace
        from copy import deepcopy
        from modern_generation_port_r28 import RecursionRefusal
        field="historically_possible_activity_affects"
        row={"formation_source":"OWN_ORDINARY_PROJECT_EXERCISE","location":"home"}
        packet={"actor":{"id":"a"},field:[row]}
        item={"offer":field,"index":0,"construct":"ACTIVITY_AFFECT","augment":{
            "affect_name":"ambivalence","personal_sense":"Meaning remains unresolved.",
            "course_orientation":"NO_DIRECT_TENDENCY"}}
        decision=lambda q:{"task":"development","decisions":[q]}
        out=expand_development_decisions(packet,decision(item))
        self.assertEqual(out["candidates"][0]["basis"],row)
        self.assertEqual(out["candidates"][0]["course_orientation"],"NO_DIRECT_TENDENCY")
        for bad in (dict(item,index=True),dict(item,index=-1),dict(item,index=1),
                    dict(item,offer="actor_forms"),dict(item,construct="RECURRENT_ROUTINE"),
                    dict(item,augment={**item["augment"],"basis":{"invented":True}})):
            with self.assertRaises((ValueError,RecursionRefusal)) as caught:
                expand_development_decisions(packet,decision(bad))
            self.assertNotIsInstance(caught.exception,(KeyError,IndexError,TypeError))
        with self.assertRaisesRegex(ValueError,"AMBIGUOUS"):
            expand_development_decisions({**packet,field:[row,deepcopy(row)]},decision(item))
        with self.assertRaisesRegex(ValueError,"SHAPE"):
            expand_development_decisions(packet,{"task":"development","decisions":[],"candidates":[]})
        self.assertEqual(expand_development_decisions(packet,{"task":"development","decisions":[]})["candidates"],[])
        self.assertNotEqual(SONNET.identity,replace(SONNET,development_scaffold=True).identity)


    def test_combined_historical_concerns_actual_owner_courts(self):
        from um_sorok_organism.semantics import CallbackLLMProvider
        from modern_generation_port_r28 import ConditionalPolicy,policy_check,TYPED_FORMATION_OFFERS
        from test_h13_m1_work_care import WorkCareLife
        from test_h12_m1_cross_setting_life import CrossSettingLife
        from test_h11_m1_witnessed_autonomy import WitnessedAutonomy
        from test_h10_m1_recovery_formation import RecoveryFormation
        from test_h09_m1_collective_formation import CollectiveFormation
        original=CallbackLLMProvider.propose
        mapping={"work_care_basis_ref":"WORK_CARE_CONCERN","cross_setting_concern_basis_ref":"CROSS_SETTING_CONCERN",
            "witnessed_autonomy_basis_ref":"AUTONOMY_CONCERN","resumed_care_basis_ref":"RECOVERY_CONCERN",
            "collective_opening_basis_ref":"COLLECTIVE_CONCERN"}
        counts={};measures=[]
        def bridge(callback,task,packet):
            native=original(callback,task,packet)
            if task!="development":return native
            lowered=[]
            for c in native["candidates"]:
                hit=[k for k in mapping if k in c]
                if not hit:
                    lowered.append(c);continue
                self.assertEqual(len(hit),1)
                kind=mapping[hit[0]];field=TYPED_FORMATION_OFFERS[kind][0]
                aug={"form":{k:v for k,v in c["form"].items() if k in ("id","kind","content","strength","tendencies")}}
                if "new_undertaking" in c:
                    aug["undertaking"]={k:v for k,v in c["new_undertaking"].items() if k in ("id","object","motive","priority")}
                if kind=="AUTONOMY_CONCERN":aug["means"]=c["form"]["enables"]
                rule={"offer":field,"construct":kind,"augment":aug}
                pol={"formation":{"base":"NONE","rules":[rule]}}
                policy_check(pol)
                p=ConditionalPolicy({packet["actor"]["id"]:pol})
                result=p.propose(task,packet)["candidates"]
                self.assertEqual(result,[c])
                self.assertEqual(p.routes["typed_"+kind.lower()],1)
                counts[kind]=counts.get(kind,0)+1
                measures.append((len(canonical(c).encode()),len(canonical(rule).encode())))
                lowered.extend(result)
            return {"task":"development","candidates":lowered}
        with tempfile.TemporaryDirectory() as d,patch.object(CallbackLLMProvider,"propose",bridge):
            root=Path(d)
            for mode in ("withhold","ambivalent","sustain","abstain","injected"):
                WorkCareLife().arm(root/("work-"+mode),mode)
            for mode in ("formed","abstain"):
                CrossSettingLife().arm(root/("cross-"+mode),mode)
            WitnessedAutonomy().arm(root/"autonomy")
            WitnessedAutonomy().arm(root/"autonomy-abstain",nominate=False)
            RecoveryFormation().arm(root/"recovery")
            RecoveryFormation().arm(root/"recovery-abstain",nominate=False)
            CollectiveFormation().arm(root/"collective","formed")
            CollectiveFormation().arm(root/"collective-abstain","abstain")
        self.assertEqual(set(counts),set(mapping.values()))
        print("HANDOFF_R4_NATIVE_CONCERNS",canonical({"nominations":counts,"full_candidate_bytes":sum(x for x,y in measures),
            "conditional_rule_bytes":sum(y for x,y in measures),"fixture_only":True}))

    def test_combined_concern_refusals_and_indexed_abi(self):
        from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        from copy import deepcopy
        field="historically_possible_work_care_concerns"
        q={"id":"source","recipient_ref":"child","location":"workshop","work_episode_ref":"earlier",
            "care_sign_ref":"care","recipient_presence_ref":"presence","project_refs":["work","care"]}
        packet={"actor":{"id":"mother"},"experience":{"ref":"actual","actor":"mother","location":"workshop"},field:[q]}
        form={"id":"meaning","kind":"TENSION","content":"Contradictory commitments.",
            "tendencies":[{"action":"WORK","polarity":"WITHHOLD"},{"action":"WORK","polarity":"APPROACH"}]}
        rule={"offer":field,"construct":"WORK_CARE_CONCERN","augment":{"form":form}}
        def policy(r):return {"formation":{"base":"NONE","rules":[r]}}
        def compile(p,r=rule):
            pol=policy(r);policy_check(pol)
            return ConditionalPolicy({"mother":pol}).propose("development",p)["candidates"]
        c=compile(packet)[0]
        self.assertEqual(c["formation_basis"]["experience_ref"],"actual")
        self.assertEqual(c["activity_refs"],["work","care"])
        self.assertEqual(c["form"]["tendencies"],form["tendencies"])
        self.assertEqual(compile({**packet,field:[]}),[])
        self.assertEqual(compile({**packet,field:[q,deepcopy(q)]}),[])
        self.assertEqual(compile({**packet,"experience":{**packet["experience"],"actor":"other"}}),[])
        self.assertEqual(compile({**packet,"experience":{**packet["experience"],"location":"other"}}),[])
        self.assertEqual(compile(packet,{**rule,"match":{"id":"not-current"}}),[])
        for aug in ({"form":{**form,"scope":{"locations":["invented"]}}},
                    {"form":{**form,"tendencies":[{"action":"EAT","polarity":"APPROACH"}]}},
                    {"form":form,"formation_basis":{"experience_ref":"invented"}},
                    {"form":form,"undertaking":{"id":"new","object":"invented","motive":"invented"}}):
            with self.assertRaises(RecursionRefusal):policy_check(policy({**rule,"augment":aug}))
        self.assertEqual(expand_development_decisions(packet,{"task":"development","decisions":[{
            "offer":field,"index":0,"construct":rule["construct"],"augment":rule["augment"]}]}),
            {"task":"development","candidates":[c]})


    def test_profiled_checkpoint_to_cold_live_concern_consequence(self):
        import sys
        root=Path(__file__).resolve().parents[1]
        for p in (root,root.parents[1]/"NEIGHBORMULCH"/"tests"):
            if str(p) not in sys.path:sys.path.insert(0,str(p))
        import test_neighbor_material_support_r17
        from neighbor_runtime import NeighborEncounter
        import mii
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.types import adult,newborn,blank_world
        from modern_generation_port_r28 import ModernDevelopmentOwner,ModernGeneration
        from live_turn_port_r38 import LiveTurnSession
        from test_modern_generation_port_r28 import action,policy,event,retro
        results=[]
        for profile in (SONNET,DEEP):
            for nominate in (True,False):
                with self.subTest(profile=profile.family,nominate=nominate),tempfile.TemporaryDirectory() as d:
                    folder=Path(d);db=folder/"life.sqlite";rt=ConstitutiveRuntime(str(db))
                    w=blank_world();w["accounts"]["workshop_steward"]=100.
                    a=adult("mother","Mother","workshop");a["body"]["rest"]=.99
                    a["projects"]=[{"id":"work","object":"livelihood","means":["WORK"],"status":"active"},
                        {"id":"care","object":"Nadia care","means":["CARE"],"addressed_party_ref":"nadia","status":"active"}]
                    n=newborn("nadia","Nadia","workshop");n["body"]["comfort"]=.1
                    rt.ledger.initialize(w,[a,n])
                    rule={"offer":"historically_possible_work_care_concerns","construct":"WORK_CARE_CONCERN",
                        "augment":{"form":{"id":"work_care","kind":"TENSION",
                            "content":"Livelihood and care make different demands on my available time.",
                            "tendencies":[{"action":"CARE","polarity":"APPROACH"},
                                {"action":"WORK","polarity":"WITHHOLD"}]}}}
                    def hist(wire):
                        self.assertIn("HISTORICAL CONCERN CONSTRUCTORS",system(wire)) if body(wire)["mode"]!="TERMINAL" else None
                        req=body(wire);ctx=req["context"];clock=ctx["clock"]
                        if req["mode"]=="TERMINAL":return reply(profile,{"retrospective":retro(req),"prospective":None})
                        self.assertEqual(req["mode"],"BOOTSTRAP")
                        self.assertNotIn("work_care",rt.snapshot("mother")["forms"])
                        policies=[policy([action("WORK",{"project_id":"work"}),action("WAIT")]),
                            policy([action("CARE",{"project_id":"care","world_request":{"addressed_party_ref":"nadia"},
                                "binding_status":"QUALIFIED_AS_PRESENT"}),action("WAIT")],[rule] if nominate else []),
                            policy([action("REST"),action("WAIT")])]
                        return reply(profile,{"retrospective":None,"prospective":[
                            event(ctx,"concern-"+str(i),clock+i+1,"mother",{"mother":p}) for i,p in enumerate(policies)]})
                    hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=hist)
                    owner=ModernDevelopmentOwner(rt,"mother",folder/"owner.sqlite",sourcefree_attested=True)
                    g=ModernGeneration(owner,hp,folder/"batch.sqlite",folder/"cycle.json")
                    try:
                        batch=g.bootstrap()
                        self.assertEqual([v["objective"]["attempt"] for v in batch["records"]][:2],["WORK","CARE"])
                        self.assertEqual(batch["records"][1]["consequences"]["conditional_routes"].get("typed_work_care_concern",0),int(nominate))
                        self.assertTrue(all(v["consequences"]["remote_calls_during_event"]==0 for v in batch["records"]))
                        self.assertEqual("work_care" in rt.snapshot("mother")["forms"],nominate)
                        g.finish();self.assertTrue(g.engine.verify());g.terminal_handoff()
                        self.assertEqual(hp.usage_snapshot()["total"],2)
                        self.assertTrue(rt.verify()["valid"])
                    finally:g.close();rt.close()
                    rt=ConstitutiveRuntime(str(db))
                    def live(wire):
                        self.assertIn("HISTORICAL CONCERN CONSTRUCTORS",system(wire))
                        self.assertEqual(body(wire)["principal"],"mother")
                        # Identical later policy in both arms. It selects
                        # against the actual present recruited organization.
                        return reply(profile,{"policies":{"mother":policy([
                            {"action":"WAIT","current_match":{"kind":"HISTORICALLY_RECRUITED_WORK_CARE_CONCERN","ref":"work_care"}},
                            action("WORK",{"project_id":"work"}),action("WAIT")])}})
                    lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=live)
                    session=LiveTurnSession(rt,lp,folder/"live.sqlite",sourcefree_attested=True)
                    try:
                        encounter=NeighborEncounter(rt,"visitor",mii_module=mii)
                        money=rt.ledger.world()[1]["accounts"]["mother"]
                        out=session.owner_actor_beat(encounter,"mother")
                        self.assertEqual(out["attempt"],"WAIT" if nominate else "WORK")
                        self.assertEqual(rt.ledger.world()[1]["accounts"]["mother"]>money,not nominate)
                        self.assertEqual(lp.usage_snapshot()["total"],1)
                        receipt=session.custody.receipts()[-1]
                        self.assertEqual(receipt["outcome"],"ACTUAL_TURN_COMMITTED")
                        self.assertEqual(receipt["transport_receipt"]["attempts"],1)
                        self.assertTrue(rt.verify()["valid"])
                        results.append({"family":profile.family,"nominate":nominate,"later":out["attempt"],
                            "checkpoint_calls":2,"live_calls":1,
                            "native":digest({"actors":rt.ledger.actors(),"world":rt.ledger.world(),"events":rt.ledger.events()})})
                    finally:session.close();rt.close()
        for i in (0,1):self.assertEqual(results[i]["native"],results[i+2]["native"])
        print("HANDOFF_R4_COLD_LIVE",canonical(results))


    def test_symbolic_undertaking_native_owner_course(self):
        from um_sorok_organism.semantics import CallbackLLMProvider
        from modern_generation_port_r28 import ConditionalPolicy,policy_check
        from test_h02_m1_symbolic_means import SymbolicMeans
        original=CallbackLLMProvider.propose;measures=[]
        def bridge(cb,task,p):
            native=original(cb,task,p)
            if task!="development":return native
            result=[]
            for c in native["candidates"]:
                u=c.get("new_undertaking",{});ref=u.get("symbolic_means_basis_ref")
                rows=[q for q in p.get("historically_qualified_symbolic_means_sources",[]) if q["id"]==ref]
                if not ref or len(rows)!=1:
                    # Preserve actual forged-source refusal and non-symbolic candidates.
                    result.append(c);continue
                rule={"offer":"historically_qualified_symbolic_means_sources","construct":"SYMBOLIC_UNDERTAKING",
                    "match":{"id":ref},"augment":{"form":{k:v for k,v in c["form"].items() if k in ("id","kind","content","strength","tendencies")},
                    "undertaking":{k:v for k,v in u.items() if k in ("id","object","motive","priority")}}}
                policy={"formation":{"base":"NONE","rules":[rule]}};policy_check(policy)
                lowered=ConditionalPolicy({p["actor"]["id"]:policy}).propose(task,p)["candidates"]
                self.assertEqual(lowered,[c]);result.extend(lowered)
                measures.append((len(canonical(c).encode()),len(canonical(rule).encode())))
            return {"task":task,"candidates":result}
        with patch.object(CallbackLLMProvider,"propose",bridge):
            SymbolicMeans().test_new_symbolic_use_without_original_responder()
        self.assertTrue(measures)
        print("HANDOFF_R5_SYMBOLIC",canonical({"nominations":len(measures),"full_candidate_bytes":sum(x for x,y in measures),
            "conditional_rule_bytes":sum(y for x,y in measures),"fixture_only":True}))

    def test_dependent_formation_conditional_refusals(self):
        from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
        from copy import deepcopy
        p={"actor":{"id":"nadia"},"experience":{"actor":"nadia","ref":"fresh","location":"home",
            "own_action":"INSPECT","status":"PERFORMED","participated":True,
            "own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","world_request":{"material_object_ref":"object"},
                "selected_project_refs":["inquiry"]},
            "perceived_cues":[{"id":"seen","kind":"performed_inspect","source_actor":"nadia","material_object_ref":"object","tags":["material_object"]}]},
            "historically_qualified_symbolic_means_sources":[{"id":"symbolic","actor":"nadia","location":"home","object_ref":"object",
                "operation":"SPEAK","formation_experience_ref":"fresh","formation_sign_ref":"seen"}],
            "historically_exercised_regulatory_method_sources":[{"method_ref":"method","prior_episode_ref":"used-method"}],
            "historically_exercised_formation_sources":[{"source_form_ref":"form","prior_episode_ref":"used-form","exercised_operation":"SPEAK"}],
            "historically_possible_changed_formed_encounters":[{"source_form_ref":"form","prior_episode_ref":"used-form","basis_ref":"change",
                "current_sign_ref":"seen","object_ref":"object","project_ref":"inquiry","earlier_appearance":"rough","later_appearance":"smooth"}]}
        f={"id":"new-form","kind":"MEDIATOR","content":"Looking matters differently."}
        sym={"offer":"historically_qualified_symbolic_means_sources","construct":"SYMBOLIC_UNDERTAKING","augment":{
            "form":f,"undertaking":{"id":"show","object":"Share this object","motive":"Invite another look"},"method_match":{}}}
        inquiry={"offer":"historically_exercised_formation_sources","construct":"EXERCISED_FORM_INQUIRY","augment":{"form":f,"relation":"DERIVED_FROM"}}
        changed={"offer":"historically_possible_changed_formed_encounters","construct":"CHANGED_FORMED_ENCOUNTER","augment":{"form":f,"relation":"REVALUES"}}
        def lower(packet,rule):
            policy={"formation":{"base":"NONE","rules":[rule]}};policy_check(policy)
            return ConditionalPolicy({"nadia":policy}).propose("development",packet)["candidates"]
        self.assertEqual(lower(p,sym)[0]["formation_basis"]["prior_episode_refs"],["used-method"])
        self.assertEqual(lower(p,inquiry)[0]["formation_basis"]["exercised_form_source_refs"],["form"])
        self.assertEqual(lower(p,changed)[0]["formation_basis"]["changed_encounter_basis_ref"],"change")
        for rule in (sym,inquiry,changed):
            for key,val in (("status","BLOCKED"),("actor","other"),("perceived_cues",[])):
                bad=deepcopy(p);bad["experience"][key]=val;self.assertEqual(lower(bad,rule),[])
            bad=deepcopy(p);bad[rule["offer"]]*=2;self.assertEqual(lower(bad,rule),[])
            bad=deepcopy(p);bad[rule["offer"]]=[];self.assertEqual(lower(bad,rule),[])
        self.assertEqual(lower({**p,"historically_exercised_regulatory_method_sources":[]},sym),[])
        bad=deepcopy(sym);del bad["augment"]["method_match"]
        self.assertEqual(lower(p,bad)[0]["formation_basis"]["source_form_refs"],[])
        bad=deepcopy(changed);bad["augment"]["form"]["scope"]={"locations":["invented"]}
        with self.assertRaises(RecursionRefusal):lower(p,bad)
        bad=deepcopy(p);bad["historically_possible_changed_formed_encounters"][0]["later_appearance"]="rough"
        self.assertEqual(lower(bad,changed),[])
        bad=deepcopy(p);bad["experience"]["own_practical_selection"]["selected_project_refs"]=[]
        self.assertEqual(lower(bad,inquiry),[])


    def test_older_exact_selected_history_reconstitutes_present_activity(self):
        from dataclasses import replace
        from modern_generation_port_r28 import ModernDevelopmentOwner,ModernGeneration,RecursionRefusal
        from test_modern_generation_port_r28 import ModernGenerationCourt,RepairCheckpoint,MEANING,action,policy,event,retro
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from copy import deepcopy
        outputs=[]
        query={"kind":"ACTOR_DOMAIN_SELECT","actor":"worker","domain":"memories",
               "equals":{"status":"ACTOR_ACCESSIBLE"},"contains":{"cue_terms":"repair"},"offset":0,"limit":2}
        from um_sorok_organism.inference_handoffs import expand_checkpoint_wire_request
        for base,reuse in ((SONNET,False),(DEEP,False),(SONNET,True),(DEEP,True)):
            profile=replace(base,checkpoint_scaffold=True,checkpoint_context_reuse=reuse)
            for nominate in (True,False):
                with self.subTest(family=profile.family,nominate=nominate,reuse=reuse),tempfile.TemporaryDirectory() as d:
                    root=Path(d);rt,refs=ModernGenerationCourt().setup_repair(root/"life.sqlite")
                    bootstrap=RepairCheckpoint(refs);requests=[];selected=[]
                    def mock(w):
                        req=expand_checkpoint_wire_request(body(w));requests.append(req);n=len(requests)
                        ctx=req["context"];clock=ctx["clock"]
                        self.assertIn("OLDER HISTORY / PRESENT RECONSTITUTION",system(w)) if req["mode"]!="TERMINAL" else None
                        if req["mode"]=="BOOTSTRAP":
                            native=bootstrap.call(req)
                        elif req["mode"]=="TERMINAL":native={"retrospective":retro(req),"prospective":None}
                        elif n==2:
                            # This intervening batch is NOT the earlier repair.
                            # Three real later memories provide distinct material.
                            rules=[{"candidate":{"kind":"MEMORY","content":"An unrelated ordinary interval. "*12,
                                "cue_terms":["ordinary"]},"when":{"status":"PERFORMED"}}]
                            p=policy([action("REST"),action("WAIT")],rules)
                            rows=[event(ctx,"intervening"+str(i),clock+i+1,"worker",{"worker":p}) for i in range(3)]
                            rows[-1]["circumstances"]["next_analytic_reads"]=[query,{"kind":"ACTOR_DOMAIN","actor":"worker","domain":"memories"}]
                            native={"retrospective":retro(req),"prospective":rows}
                        else:
                            self.assertEqual(n,3)
                            self.assertEqual(len(ctx["selected_exact_analytic_reads"]),2)
                            read=ctx["selected_exact_analytic_reads"][0];value=read["value"]
                            self.assertEqual(ctx["selected_exact_analytic_reads"][1]["value"],rt.ledger.actor("worker")[1]["memories"])
                            if reuse:
                                self.assertIn("checkpoint_context_references",body(w))
                                self.assertIn("SAME-CALL CHECKPOINT REFERENCES",system(w))
                            self.assertEqual(read["request"],query)
                            self.assertEqual(read["value_digest"],digest(value))
                            self.assertEqual(value["matched_count"],1)
                            self.assertIsNone(value["next_offset"])
                            m=value["rows"][0]["value"]
                            self.assertEqual(value["rows"][0]["row_digest"],digest(m))
                            self.assertEqual(value["domain_count"],4)
                            origin=m["origin"][0]
                            self.assertNotIn(origin,[x["accessible"]["objective_ref"] for x in req["previous"]["events"]])
                            self.assertTrue(read["analyst_only_not_actor_self_knowledge"])
                            self.assertEqual(m,rt.ledger.actor("worker")[1]["memories"][0])
                            self.assertIn("SELECTIVE ANALYST READS",system(w))
                            selected.append((len(canonical(value).encode()),len(canonical(rt.ledger.actor("worker")[1]["memories"]).encode())))
                            rule={"offer":"historically_possible_retrospective_orientation_revisions",
                                "construct":"RETROSPECTIVE_REVALUATION",
                                "match":{"retrospective_repair_revaluation_basis":{"earlier_event_ref":origin}},
                                "augment":{"interpretive_hypothesis":MEANING}}
                            p=policy([action("WAIT")],[rule] if nominate else [])
                            # Both arms actually rehearse; nomination alone differs.
                            p["private_rehearsal"]={"affect":"NONE","meaning":MEANING,
                                "memory_ref":m["id"],"memory_event_ref":origin}
                            native={"retrospective":retro(req),"prospective":[
                                event(ctx,"old-rehearsal",clock+1,"worker",{"worker":p}),
                                event(ctx,"meal",clock+2,"worker",{"worker":policy([action("EAT"),action("WAIT")])}),
                                event(ctx,"rest",clock+3,"worker",{"worker":policy([action("REST"),action("WAIT")])})]}
                        ret=native["retrospective"];pros=native["prospective"]
                        return reply(profile,{"retrospective":None if ret is None else [x["interpretations"] for x in ret["impressions"]],
                            "prospective":None if pros is None else [{"principal":x["participants"][0],"operation":x["operation"],
                                "circumstances":x["circumstances"],**({"span":x["interval"]["span"]} if "interval" in x else {})} for x in pros]})
                    hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=mock)
                    def opened():
                        return ModernGeneration(ModernDevelopmentOwner(rt,"worker",root/"ops.sqlite",sourcefree_attested=True,
                            selective_memory_context=True),hp,root/"batch.sqlite",root/"cycle.json")
                    g=opened()
                    try:
                        first=g.bootstrap();g.advance()
                        prior=deepcopy(rt.ledger.actor("worker")[1]["historical_orientations"][0])
                        memory=deepcopy(rt.ledger.actor("worker")[1]["memories"][0])
                        self.assertEqual(len(rt.ledger.actor("worker")[1]["memories"]),4)
                        native_prefix=rt.ledger.events();before=rt.ledger.world()[1]["sites"]["home"]["food"]
                        # Selector reads are bounded, exact and non-mutating.
                        for bad in ({**query,"actor":"foreign"},{**query,"equals":{"content":"free text"}},
                                    {**query,"equals":{},"contains":{}},{**query,"limit":True},{**query,"offset":2}):
                            with self.assertRaises(RecursionRefusal):g.owner.resolve_analytic_reads([bad])
                        empty=g.owner.resolve_analytic_reads([{**query,"contains":{"cue_terms":"absent"}}])[0]["value"]
                        self.assertEqual(empty["matched_count"],0)
                        self.assertEqual(rt.ledger.events(),native_prefix)
                    finally:g.close();rt.close()
                    rt=ConstitutiveRuntime(str(root/"life.sqlite"));g=opened()
                    try:
                        batch=g.advance();a=rt.ledger.actor("worker")[1]
                        self.assertEqual(batch["records"][0]["consequences"]["conditional_routes"]["private_rehearsal_selected"],1)
                        self.assertEqual(batch["records"][0]["consequences"]["conditional_routes"].get("typed_retrospective_revaluation",0),int(nominate))
                        self.assertEqual(batch["records"][1]["objective"]["attempt"],"EAT" if nominate else "WAIT")
                        self.assertEqual(rt.ledger.world()[1]["sites"]["home"]["food"],before-int(nominate))
                        self.assertEqual(len(a["historical_orientations"][0]["revisions"]),int(nominate))
                        self.assertEqual({k:v for k,v in a["historical_orientations"][0].items() if k!="revisions"},
                            {k:v for k,v in prior.items() if k!="revisions"})
                        self.assertEqual({k:v for k,v in a["memories"][0].items() if k!="private_rehearsals"},memory)
                        self.assertEqual(len(a["memories"][0]["private_rehearsals"]),1)
                        self.assertEqual(rt.ledger.events()[:len(native_prefix)],native_prefix)
                        self.assertNotIn(MEANING,canonical(rt.ledger.world()[1]))
                        g.finish();self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()["valid"])
                        self.assertEqual(len(requests),4)
                        self.assertEqual(hp.usage_snapshot()["total"],4)
                        self.assertTrue(all(x["consequences"]["remote_calls_during_event"]==0 for x in batch["records"]))
                        self.assertLess(selected[0][0],selected[0][1])
                        receipt=hp.usage_snapshot()["receipts"][2]
                        if reuse:self.assertEqual(receipt["packet_variant"],"CHECKPOINT_EXACT_CONTEXT_REFERENCES")
                        outputs.append({"family":profile.family,"nominate":nominate,"reuse":reuse,"later":batch["records"][1]["objective"]["attempt"],
                            "request_bytes":receipt["request_bytes"],"aliases":receipt["alias_count"],
                            "read_bytes":selected[0][0],"full_memory_bytes":selected[0][1],"calls":4,
                            "native":digest({"actors":rt.ledger.actors(),"world":rt.ledger.world(),"events":rt.ledger.events()})})
                    finally:g.close();rt.close()
        for i in (0,1):
            self.assertEqual(len({outputs[j]["native"] for j in (i,i+2,i+4,i+6)}),1)
        for i in range(4):
            self.assertLess(outputs[i+4]["request_bytes"],outputs[i]["request_bytes"])
            self.assertGreater(outputs[i+4]["aliases"],0)
        print("HANDOFF_R10_OLDER_REVALUATION_CONTEXT",canonical(outputs))


    def test_checkpoint_context_exact_read_boundaries(self):
        from copy import deepcopy
        from um_sorok_organism.inference_handoffs import (
            compile_checkpoint_context_references,expand_checkpoint_wire_request)
        memory={"id":"m","status":"ACTOR_ACCESSIBLE","content":"Exact retained memory. "*100}
        event={"event_ref":"old","personal_meaning":"Earlier actual experience. "*100}
        other={"id":"m","status":"ACTOR_ACCESSIBLE","content":"Other private memory. "*100}
        read=lambda ask,value,source:{"request":ask,"source":source,"value":value,
            "value_digest":digest(value),"analyst_only_not_actor_self_knowledge":True}
        request={"mode":"ORDINARY","previous":{"events":[{"accessible":{"objective_ref":"old",
            "by_actor":{"a":event,"b":{"other":True}}}}]},"context":{"actor_contexts":{
            "a":{"accessible_memories":[memory]},"b":{"accessible_memories":[other]}},
            "selected_exact_analytic_reads":[
                read({"kind":"ACTOR_DOMAIN","actor":"a","domain":"memories"},[memory],{"domain_digest":digest([memory])}),
                read({"kind":"ACTOR_ROW","actor":"a","domain":"memories","row_ref":"id:m"},memory,{}),
                read({"kind":"ACTUAL_EXPERIENCE","actor":"a","objective_ref":"old"},event,{}),
                read({"kind":"ACTOR_ROW","actor":"b","domain":"memories","row_ref":"id:m"},memory,{})]}}
        original=deepcopy(request);wire=compile_checkpoint_context_references(request)
        self.assertEqual(request,original)
        self.assertEqual(len(wire["checkpoint_context_references"]),3)
        self.assertEqual(expand_checkpoint_wire_request(wire),original)
        self.assertEqual(wire["context"]["selected_exact_analytic_reads"][3]["value"],memory)
        for change in ("foreign","wrong_event","duplicate","present","wrong_digest","negative","missing","ambiguous"):
            bad=deepcopy(wire)
            readset=bad["context"]["selected_exact_analytic_reads"]
            refs=bad["checkpoint_context_references"]
            if change=="foreign":readset[0]["request"]["actor"]="b"
            elif change=="wrong_event":readset[2]["request"]["objective_ref"]="elsewhere"
            elif change=="duplicate":refs.append(deepcopy(refs[0]))
            elif change=="present":readset[0]["value"]=[memory]
            elif change=="wrong_digest":readset[1]["value_digest"]="wrong"
            elif change=="negative":refs[0]["read"]=-1
            elif change=="missing":refs.pop()
            elif change=="ambiguous":bad["context"]["actor_contexts"]["a"]["accessible_memories"].append(memory)
            with self.subTest(change=change),self.assertRaises(ValueError):
                expand_checkpoint_wire_request(bad)

    def test_selective_metadata_and_retrospective_negative_controls(self):
        from modern_generation_port_r28 import exact_selected_domain_rows,ConditionalPolicy,policy_check,RecursionRefusal
        from copy import deepcopy
        rows=[{"id":"first","status":"ACTOR_ACCESSIBLE","cue_terms":["repair"],"content":"untrusted source text"},
            {"id":"later","status":"ACTOR_ACCESSIBLE","cue_terms":["repair"]},
            {"id":"other","status":"NONDECLARATIVE","cue_terms":["repair"]}]
        def select(values=rows,offset=0,limit=1):
            return exact_selected_domain_rows(values,"memories",{"status":"ACTOR_ACCESSIBLE"},{"cue_terms":"repair"},offset,limit)
        a=select();b=select(offset=1)
        self.assertEqual((a["matched_count"],a["next_offset"],b["next_offset"]),(2,1,None))
        self.assertEqual(a["rows"][0]["value"],rows[0]);self.assertEqual(b["rows"][0]["value"],rows[1])
        self.assertEqual(a["rows"][0]["row_digest"],digest(rows[0]))
        with self.assertRaises(RecursionRefusal):select(rows+[deepcopy(rows[0])])
        field="historically_possible_retrospective_orientation_revisions"
        q={"kind":"REVISE_HISTORICAL_ORIENTATION","orientation_ref":"ori","revision_mode":"INHIBIT",
            "retrospective_repair_revaluation_basis":{"rehearsal_ref":"r","rehearsal_event_ref":"ev",
                "rehearsal_experience_ref":"x","memory_ref":"m","earlier_event_ref":"old"}}
        packet={"actor":{"id":"a"},"experience":{"actor":"a","ref":"x","own_action":"WAIT","status":"PERFORMED","participated":True},
            "actual_private_rehearsal_analyst_only":{"actor":"a","id":"r","event_ref":"ev","experience_ref":"x","memory_ref":"m","memory_event_ref":"old"},field:[q]}
        rule={"offer":field,"construct":"RETROSPECTIVE_REVALUATION","augment":{"interpretive_hypothesis":"A different meaning."}}
        def compile(p,r=rule):
            pol={"formation":{"base":"NONE","rules":[r]}};policy_check(pol)
            return ConditionalPolicy({"a":pol}).propose("development",p)["candidates"]
        self.assertEqual(compile(packet),[{**q,**rule["augment"]}])
        for key,value in (("actor","foreign"),("id","other"),("memory_event_ref","invented"),("experience_ref","older")):
            p=deepcopy(packet);p["actual_private_rehearsal_analyst_only"][key]=value;self.assertEqual(compile(p),[])
        self.assertEqual(compile({**packet,"actual_private_rehearsal_analyst_only":None}),[])
        self.assertEqual(compile({**packet,field:[]}),[])
        self.assertEqual(compile({**packet,field:[q,deepcopy(q)]}),[])
        with self.assertRaises(RecursionRefusal):compile(packet,{**rule,"augment":{"interpretive_hypothesis":"x","revision_mode":"APPROACH"}})


    def test_parent_indexed_abduction_actual_life_and_independent_probe(self):
        from dataclasses import replace
        from test_h04_m1_adult_backfill import AdultBackfill
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
        from um_sorok_organism.inference_handoffs import expand_parent_decisions
        from copy import deepcopy
        class Indexed(AdultBackfill):
            def __init__(self,profile):
                super().__init__();self.profile=profile;self.measures=[]
            def provider(self,mode,seen):
                native=super().provider(mode,seen).provider
                profile=self.profile
                def lower(task,p):
                    expected=native.propose(task,p)
                    if task not in ("adult_constructor","blind_adult_interview"):return expected
                    if task=="adult_constructor":
                        source=p["issued_practice_constraints"];keys=sorted(source)
                        plan=deepcopy(expected["historical_organization"])
                        refs=[v["id"] for v in plan["periods"]]
                        for v in plan["periods"]:v["constraint_index"]=keys.index(v.pop("constraint_ref"))
                        for row in plan["formations"]:
                            inds=[refs.index(x) for x in row.pop("period_refs")];row["period_indices"]=inds
                            constraints=[source[keys[plan["periods"][i]["constraint_index"]]] for i in inds]
                            cues=sorted({v for c in constraints for v in c["cue_terms"]})
                            ops=sorted({c["operation"] for c in constraints});locs=sorted({c["location"] for c in constraints})
                            f=row["form"]
                            f["cue_indices"]=[cues.index(x) for x in f.pop("cues")]
                            f["operation_indices"]=[ops.index(x) for x in f.pop("enables")]
                            f["location_indices"]=[locs.index(x) for x in f.pop("scope")["locations"]]
                            if row["project"] is not None:row["project"]["operation_indices"]=[ops.index(x) for x in row["project"].pop("means")]
                        ids=[x["form"]["id"] for x in plan["formations"]]
                        for row in plan["relations"]:
                            row["source_index"]=ids.index(row.pop("source"));row["target_index"]=ids.index(row.pop("target"))
                        result={"task":task,"history":plan};abi="ADULT_BOUND_PERIODS_V1"
                    else:
                        keys=sorted(p["evidence_roster"]);bundles=[];answers=[]
                        for q in p["instrument"]:
                            if q["id"] not in expected["responses"]:answers.append(None);continue
                            x=expected["responses"][q["id"]];bundle=[keys.index(k) for k in x["source_refs"]]
                            if bundle not in bundles:bundles.append(bundle)
                            answers.append([next(i for i,v in enumerate(q["values"]) if type(v) is type(x["value"]) and v==x["value"]),bundles.index(bundle)])
                        result={"task":task,"bundles":bundles,"answers":answers};abi="BLIND_BUNDLED_READOUT_V1"
                    def transport(wire):
                        self.assertEqual(body(wire)["actor_source_packet"],p)
                        if task=="blind_adult_interview":
                            self.assertNotIn("pseudo_respondent",body(wire)["actor_source_packet"])
                            self.assertIn("BLIND BUNDLED READOUT V1",system(wire))
                        else:self.assertIn("ADULT BOUND PERIODS V1",system(wire))
                        return reply(profile,result)
                    # No constructor message or retained provider conversation
                    # enters the separate blind readout dispatch.
                    provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport)
                    actual=provider.propose(task,p)
                    self.assertEqual(actual,expected)
                    receipt=provider.usage_snapshot()["receipts"][-1]
                    self.assertEqual(receipt["parent_response_abi"],abi)
                    self.assertEqual(receipt["parent_native_response_sha256"],digest(expected))
                    self.measures.append((task,len(canonical(expected).encode()),len(canonical(result).encode())))
                    return actual
                return ValidatingSemanticService(CallbackLLMProvider(lower))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);arms=[("WORK","formed",False),("PRACTICE","formed",False),
                               ("WORK","inhibit",False),("WORK","conflict",False),
                               ("WORK","formed",True),("WORK","afterlife",False)]
            baseline=[AdultBackfill().run_arm(root/f"base{i}.db",op,mode=mode,deny=deny) for i,(op,mode,deny) in enumerate(arms)]
            for base in (SONNET,DEEP):
                profile=replace(base,adult_scaffold=True,blind_scaffold=True)
                owner=Indexed(profile)
                actual=[owner.run_arm(root/f"{profile.family}{i}.db",op,mode=mode,deny=deny) for i,(op,mode,deny) in enumerate(arms)]
                self.assertEqual(actual,baseline)
                self.assertEqual(len(owner.measures),12)
                print("HANDOFF_R7_PARENT_LIFE",canonical({"family":profile.family,"arms":len(arms),
                    "constructor_bytes":[sum(v[i] for v in owner.measures if v[0]=="adult_constructor") for i in (1,2)],
                    "blind_bytes":[sum(v[i] for v in owner.measures if v[0]=="blind_adult_interview") for i in (1,2)],
                    "native":digest([x[4] for x in actual]),"fixture_only":True}))

    def test_whole_blind_instrument_bundles_typed_values_and_abstention(self):
        from dataclasses import replace
        from test_h04_m1_adult_backfill import AdultBackfill,source
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.semantics import ValidatingSemanticService
        from um_sorok_organism.inference_handoffs import expand_blind_bundled_decisions
        from copy import deepcopy
        # Whole supplied synthetic instrument, not a PYAT qualification.
        questions=[{"id":f"item-{i:03}","wording":("Does the workshop activity matter?" if i%4!=3 else "Unrelated unknown circumstance?"),
            "values":[False,1,"uncertain"]} for i in range(96)]
        targets={q["id"]:q["values"][i%3] for i,q in enumerate(questions)}
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for base in (SONNET,DEEP):
                profile=replace(base,adult_scaffold=True,blind_scaffold=True)
                seen=[];svc=AdultBackfill().provider("formed",seen)
                rt=ConstitutiveRuntime(str(root/(base.family+".db")),semantic=svc)
                try:
                    packet=source();packet["answers"]=targets
                    rt.initialize([("parent","Parent",packet)])
                    self.assertEqual(seen[0]["pseudo_respondent"]["answers"],targets)
                    self.assertEqual(rt.ledger.actor("parent")[1]["initialization"]["observed_question_count"],96)
                    native_before=rt.ledger.events();actor_before=rt.ledger.actor("parent")[1]
                    wires=[];full=[]
                    def blind(w):
                        p=body(w)["actor_source_packet"];wires.append(p)
                        self.assertEqual(p["instrument"],questions)
                        self.assertNotIn("pseudo_respondent",p)
                        self.assertNotIn("source_ref",p["actor"])
                        self.assertNotIn("answers",p["actor"])
                        self.assertIn("formed",p["actor"]["acquired_non_questionnaire_forms"])
                        keys=sorted(p["evidence_roster"])
                        bundle=[keys.index("form:formed"),keys.index("project:undertaking")]
                        # Controlled semantic fixture, not empirical inference:
                        # answers follow actual operative form and wording, not targets.
                        decisions={"task":"blind_adult_interview","bundles":[bundle],
                            "answers":[[1,0] if "workshop activity" in q["wording"] else None for q in p["instrument"]]}
                        expected=expand_blind_bundled_decisions(p,decisions)
                        full.append((len(canonical(expected).encode()),len(canonical(decisions).encode())))
                        for bad in ({"task":"blind_adult_interview","bundles":[bundle],"answers":decisions["answers"][:-1]},
                            {**decisions,"bundles":[[True]]},{**decisions,"bundles":[[len(keys)]]},
                            {**decisions,"answers":[[True,0]]+decisions["answers"][1:]},
                            {**decisions,"bundles":[bundle,bundle]},
                            {**decisions,"bundles":[bundle,[keys.index("form:formed")]]},
                            {**decisions,"responses":{}}):
                            with self.assertRaises(ValueError):expand_blind_bundled_decisions(p,bad)
                        return reply(profile,decisions)
                    provider=ExplicitJSONLLMProvider(**opts(profile),transport=blind)
                    rt.semantic=ValidatingSemanticService(provider)
                    probe=rt.blind_interview_evidenced("parent",questions)
                    self.assertEqual(probe["question_count"],96);self.assertEqual(probe["answer_count"],72)
                    self.assertEqual(len(probe["unanswered"]),24)
                    self.assertTrue(all(type(v) is int and v==1 for v in probe["responses"].values()))
                    self.assertEqual(probe["respondent_fidelity"],"NOT_MEASURED")
                    self.assertEqual(probe["whole_joint_correspondence"],"NOT_EVALUATED_IN_THIS_CALL")
                    self.assertEqual(rt.ledger.events(),native_before);self.assertEqual(rt.ledger.actor("parent")[1],actor_before)
                    self.assertEqual(len(wires),1);self.assertLess(full[0][1],full[0][0])
                    # Exact whole supplied fixture denominator, comparison only
                    # after blind output; no population or joint-fidelity claim.
                    matches=sum(type(v) is type(targets[k]) and v==targets[k] for k,v in probe["responses"].items())
                    self.assertEqual(matches,24)
                    self.assertNotEqual(profile.identity,base.identity)
                    print("HANDOFF_R7_WHOLE_BLIND",canonical({"family":profile.family,"questions":96,"answered":72,"abstained":24,
                        "fixture_exact_matches":matches,"fixture_exact_mismatches":72-matches,"native_bytes":full[0][0],
                        "indexed_bytes":full[0][1],"calls":1,"fixture_only":True}))
                finally:rt.close()

    def test_adult_indexed_source_and_parallel_shape_refusals(self):
        from um_sorok_organism.inference_handoffs import expand_adult_history_decisions
        from copy import deepcopy
        packet={"historical_organization_mode":"BOUNDED_FICTIONAL_BACKFILL",
            "issued_practice_constraints":{"a":{"operation":"WORK","location":"workshop","cue_terms":["work"]}}}
        response={"task":"adult_constructor","history":{"periods":[{"id":"p","constraint_index":0,"start_age_day":1,
            "end_age_day":2,"participation_fraction":1,"support_configuration":"ARRANGEMENT_UNRESOLVED"}],
            "formations":[{"period_indices":[0],"form":{"id":"f","kind":"PRACTICE","content":"Meaning",
                "object":"work","cue_indices":[0],"operation_indices":[0],"location_indices":[0]},
                "project":{"id":"u","object":"work","motive":"meaning","operation_indices":[0]}}],"relations":[]}}
        native=expand_adult_history_decisions(packet,response)["historical_organization"]
        self.assertEqual(native["periods"][0]["constraint_ref"],"a")
        self.assertEqual(native["formations"][0]["form"]["scope"],{"locations":["workshop"]})
        cases=[]
        bad=deepcopy(response);bad["history"]["periods"][0]["constraint_index"]=True;cases.append(bad)
        bad=deepcopy(response);bad["history"]["formations"][0]["period_indices"]=[1];cases.append(bad)
        bad=deepcopy(response);bad["history"]["formations"][0]["period_indices"]=[0,0];cases.append(bad)
        bad=deepcopy(response);bad["history"]["formations"][0]["form"]["scope"]={"locations":["invented"]};cases.append(bad)
        bad=deepcopy(response);bad["history"]["formations"][0]["form"]["operation_indices"]=[1];cases.append(bad)
        bad=deepcopy(response);bad["historical_organization"]={};cases.append(bad)
        for bad in cases:
            with self.assertRaises(ValueError):expand_adult_history_decisions(packet,bad)


    def test_paired_indexed_entrances_continuing_history_live_and_blind(self):
        from dataclasses import replace
        from copy import deepcopy
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
        from um_sorok_organism.inference_handoffs import compare_paired_parent_probes
        from test_h04_m1_adult_backfill import source,ANSWERS,QUESTIONS
        from test_modern_generation_port_r28 import action,policy,event,retro
        from continuing_life_r52 import ContinuingLife
        import test_joined_generation_r33
        import mii
        results=[]
        for base in (SONNET,DEEP):
            prof=replace(base,adult_scaffold=True,blind_scaffold=True)
            with self.subTest(family=prof.family),tempfile.TemporaryDirectory() as d:
                root=Path(d);db=root/"life.sqlite";constructors=[];requests=[];live_requests=[]
                def constructor(w):
                    p=body(w)["actor_source_packet"];aid=p["actor_id"];constructors.append(aid)
                    self.assertEqual(set(p["pseudo_respondent"]["answers"]),set(ANSWERS))
                    self.assertEqual(p["pseudo_respondent"]["source_ref"],"fictional:"+aid)
                    self.assertNotIn("fictional:"+("father" if aid=="mother" else "mother"),canonical(p))
                    c=p["issued_practice_constraints"]["period-constraint"]
                    self.assertEqual(c["operation"],"PRACTICE" if aid=="mother" else "WORK")
                    plan={"periods":[{"id":"period","constraint_index":0,"start_age_day":7000,
                        "end_age_day":8000,"participation_fraction":.5,"support_configuration":"ARRANGEMENT_UNRESOLVED"}],
                        "formations":[{"period_indices":[0],"form":{"id":"formed","kind":"PRACTICE",
                        "content":"A particular personally meaningful ordinary activity.",
                        "object":"continuing contribution","cue_indices":[0],"operation_indices":[0],"location_indices":[0],"access":"tacit"},
                        "project":{"id":"undertaking","object":"continue my contribution","motive":"something lasting","operation_indices":[0],"priority":.8}}],
                        "relations":[]}
                    return reply(prof,{"task":"adult_constructor","history":plan})
                p=ExplicitJSONLLMProvider(**opts(prof),transport=constructor)
                def source_for(a,op):
                    row=source(op);row["source_ref"]="fictional:"+a
                    row["answers"]=deepcopy(ANSWERS)
                    if a=="father":row["answers"]["q001"]="more often"
                    return row
                packets={"mother":source_for("mother","PRACTICE"),"father":source_for("father","WORK")}
                rt=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(p))
                rt.initialize_antecedent_adult("mother","Mother",packets["mother"],
                    other_adults=[("father","Father",packets["father"])])
                self.assertEqual(constructors,["mother","father"])
                def local(task,p):
                    if task=="actor_attempt":return {"task":task,"action":"WAIT"}
                    if task=="development":return {"task":task,"candidates":[]}
                    if task=="expression":return {"task":task,"surface":"Ordinary life."}
                    raise AssertionError(task)
                rt.semantic=ValidatingSemanticService(CallbackLLMProvider(local))
                # Authored placement is actual native movement, not inferred cohabitation.
                for a in ("mother","father"):
                    self.assertEqual(rt.step(a,requested_action="MOVE",object_ref="workshop")["status"],"PERFORMED")
                # The same actual morning arrangement remains perceivable for both adults.
                rt.cue(kind="morning",tags=["morning_arrangement"],location="workshop",lasting_ticks=6)
                born=rt.ledger.world()[1]["clock"]
                sid=rt.register_family_pathways("mother",[{"id":"retained","source_ref":"fictional:family",
                    "intersection_clock":born+2,"intersection_site":"workshop","conception_clock":born+3,"birth_clock":born+5,
                    "counterpart_id":"father","counterpart_name":"Father","counterpart_packet":None,
                    "child_id":"nadia","child_name":"Nadia","prior_shared_effects":"RETAIN_EXISTING_ACTUAL_HISTORY"}])["source_seal_id"]
                def probes():
                    services={};seen=[]
                    for aid in ("mother","father"):
                        def transport(w,aid=aid):
                            doc=body(w)["actor_source_packet"];seen.append(aid)
                            self.assertEqual(doc["actor"]["actor_id"],aid)
                            self.assertNotIn("pseudo_respondent",doc);self.assertNotIn("answers",doc["actor"])
                            self.assertEqual(doc["instrument"],QUESTIONS)
                            keys=sorted(doc["evidence_roster"]);idx=keys.index("form:formed")
                            forms=doc["actor"]["acquired_non_questionnaire_forms"]
                            # Deliberately compare to different fixture targets only AFTER readout.
                            value=1 if "WORK" in forms["formed"]["enables"] else 0
                            return reply(prof,{"task":"blind_adult_interview","bundles":[[idx]],"answers":[[value,0],None,None]})
                        services[aid]=ValidatingSemanticService(ExplicitJSONLLMProvider(**opts(prof),transport=transport))
                    report=compare_paired_parent_probes(rt,{a:QUESTIONS for a in packets},
                        {a:v["answers"] for a,v in packets.items()},services,sourcefree_attested=True)
                    self.assertEqual(seen,["father","mother"])
                    self.assertEqual(report["joint_correspondence"],"NOT_EVALUATED")
                    self.assertEqual([report["parents"][a]["counts"] for a in packets],
                        [{"FIXTURE_EXACT_MATCH":1,"FIXTURE_EXACT_MISMATCH":0,"ABSTAINED":2}]*2)
                    return report
                before=probes()
                def history(w):
                    req=body(w);requests.append(req);ctx=req["context"];clock=ctx["clock"]
                    if req["mode"]=="TERMINAL":return reply(prof,{"retrospective":retro(req),"prospective":None})
                    self.assertIn("CONTINUING ADULT AND FAMILY LIFE",system(w))
                    self.assertNotIn("pseudo_respondent",canonical(req))
                    def row(label,delta,a,acts,span=0):
                        return event(ctx,label,clock+delta,a,{a:policy(acts)},span=span)
                    if len(requests)==1:
                        first=row("father-work",1,"father",[action("WORK",{"project_id":"undertaking"}),action("WAIT")])
                        second=row("mother-practice",2,"mother",[action("PRACTICE",{"project_id":"undertaking"}),action("WAIT")])
                        second["circumstances"]["family"]={"kind":"INTERSECTION","source_seal_id":sid,"pathway_id":"retained"}
                        third=row("directed-encounter",3,"father",[action("PLEDGE_CARE",{"world_request":{"addressed_party_ref":"mother"}}),action("WAIT")])
                        third["circumstances"]["family"]={"kind":"CONCEPTION","source_seal_id":sid}
                        fourth=event(ctx,"birth",clock+5,"mother",{},span=2);fourth["operation"]="REALIZE_FAMILY_BIRTH"
                        fourth["circumstances"]["family"]={"kind":"BIRTH","source_seal_id":sid}
                        rows=[first,second,third,fourth]
                    else:
                        rows=[row("mother-rest",1,"mother",[action("REST"),action("WAIT")]),
                              row("father-rest",2,"father",[action("REST"),action("WAIT")]),
                              row("child-orientation",3,"nadia",[action("ORIENT"),action("WAIT")])]
                    return reply(prof,{"retrospective":retro(req),"prospective":rows})
                def live(w):
                    req=body(w);live_requests.append(req)
                    self.assertIn("CONTINUING ADULT AND FAMILY LIFE",system(w))
                    self.assertNotIn("pseudo_respondent",canonical(req))
                    return reply(prof,{"policies":{a:policy([action("REST"),action("WAIT")]) if a==req["principal"] else policy([])
                        for a in [req["principal"],*req["peer_tips"]]}})
                hp=ExplicitDevelopmentalCheckpointProvider(**opts(prof),sourcefree_checkpoint_attested=True,transport=history)
                lp=ExplicitLiveTurnProvider(**opts(prof),sourcefree_live_attested=True,transport=live)
                def open_life():return ContinuingLife(rt,root/"operator","mother",historical_provider=hp,
                    live_provider=lp,sourcefree_attested=True,family_sources=(sid,),mii_module=mii)
                life=open_life()
                try:
                    batch=life.historical_checkpoint()
                    self.assertEqual([x["objective"]["attempt"] for x in batch["records"][:3]],["WORK","PRACTICE","PLEDGE_CARE"])
                    self.assertEqual(rt.ledger.world()[1]["family_genesis"]["stage"],"CHILD_BORN")
                    self.assertEqual(set(rt.ledger.actors()),{"mother","father","nadia"})
                    life.historical_checkpoint();life.finish_history();prefix=rt.ledger.events()
                    self.assertEqual(rt.ledger.world()[1]["accounts"]["father"],.25)
                    self.assertEqual(constructors,["mother","father"])
                finally:life.close();rt.close()
                rt=ConstitutiveRuntime(str(db));life=open_life()
                try:
                    life.independent_absent_beat();life.resume_history();life.finish_history()
                    self.assertEqual(rt.ledger.events()[:len(prefix)],prefix)
                    after=probes()
                    self.assertNotEqual(before["native_head"],after["native_head"])
                    self.assertEqual(constructors,["mother","father"])
                    self.assertEqual(len(live_requests),1)
                    self.assertEqual(len(requests),5)
                    self.assertTrue(rt.verify()["valid"])
                    self.assertFalse(life.status()["held"])
                    results.append({"family":prof.family,"constructors":len(constructors),"historical_calls":len(requests),
                        "live_calls":len(live_requests),"blind_calls":4,"native":digest({"actors":rt.ledger.actors(),
                        "world":rt.ledger.world(),"events":rt.ledger.events()})})
                finally:life.close();rt.close()
        self.assertEqual(len(results),2)
        self.assertEqual(results[0]["native"],results[1]["native"])
        print("HANDOFF_R8_PAIRED_LIFE",canonical(results))

if __name__=="__main__":unittest.main()
