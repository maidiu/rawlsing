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
        for base in (SONNET,DEEP):
            profile=replace(base,checkpoint_scaffold=True)
            for nominate in (True,False):
                with self.subTest(family=profile.family,nominate=nominate),tempfile.TemporaryDirectory() as d:
                    root=Path(d);rt,refs=ModernGenerationCourt().setup_repair(root/"life.sqlite")
                    bootstrap=RepairCheckpoint(refs);requests=[];selected=[]
                    def mock(w):
                        req=body(w);requests.append(req);n=len(requests)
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
                            rows[-1]["circumstances"]["next_analytic_reads"]=[query]
                            native={"retrospective":retro(req),"prospective":rows}
                        else:
                            self.assertEqual(n,3)
                            self.assertEqual(len(ctx["selected_exact_analytic_reads"]),1)
                            read=ctx["selected_exact_analytic_reads"][0];value=read["value"]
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
                        outputs.append({"family":profile.family,"nominate":nominate,"later":batch["records"][1]["objective"]["attempt"],
                            "read_bytes":selected[0][0],"full_memory_bytes":selected[0][1],"calls":4,
                            "native":digest({"actors":rt.ledger.actors(),"world":rt.ledger.world(),"events":rt.ledger.events()})})
                    finally:g.close();rt.close()
        for i in (0,1):self.assertEqual(outputs[i]["native"],outputs[i+2]["native"])
        print("HANDOFF_R6_OLDER_REVALUATION",canonical(outputs))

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

if __name__=="__main__":unittest.main()
