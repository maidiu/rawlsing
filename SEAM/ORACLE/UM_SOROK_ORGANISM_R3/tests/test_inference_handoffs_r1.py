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
        for profile in (SONNET,DEEP):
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
        self.assertEqual(results[0]["native"],results[1]["native"])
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
        from um_sorok_organism.inference_handoffs import expand_checkpoint_decisions
        import mii
        results=[]
        for base in (SONNET,DEEP):
            profile=replace(base,checkpoint_scaffold=True)
            with tempfile.TemporaryDirectory() as d:
                folder=Path(d);db=folder/"life.sqlite"
                rt,sid,catalog,_=joined.JoinedGenerationCourt.setup(self,db)
                first=joined.LifeCheckpoint(sid);second=joined.LifeCheckpoint(sid,resumed=True);l=Live()
                compressed=[];full=[]
                def hist(w):
                    r=body(w)
                    native=(first if len(first.requests)<4 else second).call(r)
                    ret=native["retrospective"];pros=native["prospective"]
                    semantic={"retrospective":None if ret is None else [v["interpretations"] for v in ret["impressions"]],
                              "prospective":None if pros is None else [
                                  {"principal":v["participants"][0],"operation":v["operation"],
                                   "circumstances":v["circumstances"],
                                   **({"span":v["interval"]["span"]} if v.get("interval") else {})}
                                  for v in pros]}
                    expanded=expand_checkpoint_decisions(r,semantic)
                    if pros:
                        for a,b in zip(pros,expanded["prospective"]):
                            self.assertEqual({k:v for k,v in a.items() if k!="event_id"},
                                             {k:v for k,v in b.items() if k!="event_id"})
                    self.assertEqual(expanded["retrospective"],ret)
                    self.assertIn("INSIDE circumstances",system(w))
                    self.assertNotIn("The retrospective object must",system(w))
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
                    self.assertTrue(all(x["checkpoint_response_abi"]=="SEMANTIC_DECISIONS_V1" for x in hp.usage_snapshot()["receipts"]))
                    self.assertLess(sum(compressed),sum(full))
                    results.append({"family":profile.family,"calls":7,"semantic_response_bytes":sum(compressed),
                        "native_response_bytes":sum(full),"native_state":digest({"actors":rt.ledger.actors(),
                            "world":rt.ledger.world(),"events":rt.ledger.events()})})
                finally:life.close();rt.close()
        self.assertEqual(results[0]["native_state"],results[1]["native_state"])
        print("HANDOFF_CHECKPOINT_SCAFFOLD "+canonical(results))

if __name__=="__main__":unittest.main()
