"""R16 exact shared compiler; contemporary H34 actual owner contrast.
No paid model and no claim of live semantic adequacy.
"""
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from um_sorok_organism.inference_handoffs import (expand_development_decisions, exercised_power_instructions)
from um_sorok_organism.types import canonical,copy
from modern_generation_port_r28 import EXERCISED_POWER_SOURCE_FIELDS,ConditionalPolicy,policy_check,RecursionRefusal
from test_inference_handoffs_r1 import SONNET,DEEP,reply,system,body,opts
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider

class ExercisedPowerCourt(unittest.TestCase):
    def test_shared_source_binding(self):
        for kind,(field,basis) in EXERCISED_POWER_SOURCE_FIELDS.items():
            if kind in ("EXERCISED_FORM_CONTINUATION","EXERCISED_MATERIAL_CONCERN_FORMATION"):continue
            q={"id":"power","actor":"a","episode_ref":"episode","event_ref":"prior",
               "location":"home","as_of_clock":9}
            p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"new","status":"PERFORMED",
               "participated":True,"clock":9,"location":"home",
               "own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT"},
               "perceived_cues":[{"id":"sign","kind":"performed_rest","source_actor":"a"}]},
               "evidence_path":{"event":"current"},field:[q]}
            form={"id":"particular","kind":"MEDIATOR","content":"a new significance",
                  "cues":["rest"],"enables":["REST"],"scope":{"locations":["home"]},"access":"tacit"}
            item={"offer":field,"index":0,"construct":kind,
                  "augment":{"form":form,"receiving_signs":[{"kind":"performed_rest"}]}}
            def lower(x,i=item):return expand_development_decisions(x,{"task":"development","decisions":[i]})
            c=lower(p)["candidates"][0]
            self.assertEqual(c,{"kind":"ADD_FORM","form":form,"formation_basis":{"experience_ref":"new",
                "cue_refs":["sign"],"prior_episode_refs":["episode"],"source_form_refs":[],basis:"power"}})
            policy={"formation":{"base":"NONE","rules":[{"offer":field,"construct":kind,"augment":item["augment"]}]}}
            policy_check(policy);self.assertEqual(ConditionalPolicy({"a":policy}).propose("development",p)["candidates"],[c])
            self.assertIn(kind,exercised_power_instructions("development",p,indexed=True))
            for bad in (dict(q,actor="other"),dict(q,as_of_clock=8),dict(q,event_ref="current"),dict(q,location="elsewhere")):
                with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:[bad]})
            for bad in ([],[q,q]):
                with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:bad})
            for signs in ([],[{"kind":"not_received"}],[{"kind":"performed_rest"},{"id":"sign"}]):
                with self.assertRaises((ValueError,RecursionRefusal)):
                    lower(p,{**item,"augment":{**item["augment"],"receiving_signs":signs}})
            dup=copy(p);dup["experience"]["perceived_cues"].append({"id":"sign2","kind":"performed_rest"})
            with self.assertRaises((ValueError,RecursionRefusal)):lower(dup)
            with self.assertRaises((ValueError,RecursionRefusal)):
                lower(p,{**item,"augment":{**item["augment"],"formation_basis":{"invented":True}}})
            self.assertEqual(expand_development_decisions(p,{"task":"development","decisions":[]})["candidates"],[])
            new={"id":"new-end","object":"return to an occasion","motive":"particular significance","means":["REST"],"priority":.7}
            aug={**item["augment"],"new_undertaking":new}
            self.assertEqual(lower(p,{**item,"augment":aug})["candidates"][0]["new_undertaking"],new)
            for bad in ({**new,"means":["SPEAK"]},{**new,"priority":True},{**new,"addressed_party_ref":"other"},{**new,"means":["REST","REST"]}):
                with self.assertRaises((ValueError,RecursionRefusal)):
                    lower(p,{**item,"augment":{**aug,"new_undertaking":bad}})
        self.assertEqual(exercised_power_instructions("development",{},indexed=True),"")
        self.assertEqual(exercised_power_instructions("developmental_checkpoint",{"mode":"TERMINAL"}),"")

    def test_material_concern_distinct_receiving_activity_binding(self):
        # The material owner issues a distinct schema, not the older
        # actor/as_of_clock/episode_ref shared exercise receipt.
        kind="EXERCISED_MATERIAL_CONCERN_FORMATION"
        field,basis=EXERCISED_POWER_SOURCE_FIELDS[kind]
        q={"id":"material-power","source_investment_ref":"investment",
           "source_material_object_ref":"object","orientation":"SUSTAIN",
           "prior_episode_ref":"earlier","source_operation":"INSPECT",
           "source_location":"home","receiving_operation":"MAKE_OBJECT",
           "receiving_location":"workshop","current_sign_refs":["sign"],
           "not_transferred_skill_or_inferred_motive":True,"grade":"SOURCEFREE_TEST_ONLY"}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"new","status":"PERFORMED",
           "participated":True,"clock":9,"location":"workshop","own_action":"MAKE_OBJECT",
           "own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]},
           "perceived_cues":[{"id":"sign","kind":"performed_make_object","source_actor":"a"}]},
           "evidence_path":{"event":"current"},field:[q]}
        f={"id":"new-meaning","kind":"MEDIATOR","content":"Making can matter here",
           "cues":["make_object"],"enables":["MAKE_OBJECT"],"scope":{"locations":["workshop"]}}
        item={"offer":field,"index":0,"construct":kind,
              "augment":{"form":f,"receiving_signs":[{"id":"sign"}]}}
        def lower(x,i=item):return expand_development_decisions(x,{"task":"development","decisions":[i]})
        c=lower(p)["candidates"][0]
        self.assertEqual(c,{"kind":"ADD_FORM","form":f,"formation_basis":{
            "experience_ref":"new","cue_refs":["sign"],"prior_episode_refs":["earlier"],
            "source_form_refs":[],basis:"material-power"}})
        rule={"offer":field,"construct":kind,"match":q,"augment":item["augment"]}
        pol={"formation":{"base":"NONE","rules":[rule]}}
        policy_check(pol)
        self.assertEqual(ConditionalPolicy({"a":pol}).propose("development",p)["candidates"],[c])
        for bad in (dict(q,prior_episode_ref=""),dict(q,source_investment_ref=""),
                    dict(q,source_operation="MAKE_OBJECT"),dict(q,receiving_operation="REST"),
                    dict(q,receiving_location="elsewhere"),dict(q,current_sign_refs=[]),
                    dict(q,current_sign_refs=["unreceived"])):
            with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:[bad]})
        for rows in ([],[q,q]):
            with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:rows})
        bad=copy(p);bad["experience"]["own_practical_selection"]["selected_project_refs"]=["project"]
        with self.assertRaises((ValueError,RecursionRefusal)):lower(bad)
        for bad in ({**f,"enables":["INSPECT"]},{**f,"scope":{"locations":["home"]}}):
            with self.assertRaises((ValueError,RecursionRefusal)):
                lower(p,{**item,"augment":{**item["augment"],"form":bad}})
        new={"id":"forbidden","object":"a new end","motive":"a meaning","means":["MAKE_OBJECT"]}
        with self.assertRaises((ValueError,RecursionRefusal)):
            lower(p,{**item,"augment":{**item["augment"],"new_undertaking":new}})

    def test_material_concern_family_uses_its_own_receiving_contract(self):
        kind="EXERCISED_MATERIAL_CONCERN_FORMATION";field,basis=EXERCISED_POWER_SOURCE_FIELDS[kind]
        q={"id":"power","prior_episode_ref":"episode","source_investment_ref":"investment",
           "source_material_object_ref":"tile","orientation":"SUSTAIN","source_operation":"TURN_OBJECT",
           "source_location":"home","receiving_operation":"REST","receiving_location":"home",
           "current_sign_refs":["sign"],"not_transferred_skill_or_inferred_motive":True}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"new","status":"PERFORMED",
           "participated":True,"clock":9,"location":"home","own_action":"REST",
           "own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]},
           "perceived_cues":[{"id":"sign","kind":"performed_rest","source_actor":"a"}]},
           "evidence_path":{"event":"current"},field:[q]}
        f={"id":"particular","kind":"MEDIATOR","content":"A different quiet",
           "cues":["rest"],"enables":["REST"],"scope":{"locations":["home"]},"access":"tacit"}
        aug={"form":f,"receiving_signs":[{"id":"sign"}]}
        item={"offer":field,"index":0,"construct":kind,"augment":aug}
        def lower(x,i=item):return expand_development_decisions(x,{"task":"development","decisions":[i]})
        c=lower(p)["candidates"][0]
        self.assertEqual(c,{"kind":"ADD_FORM","form":f,"formation_basis":{"experience_ref":"new",
            "cue_refs":["sign"],"prior_episode_refs":["episode"],"source_form_refs":[],basis:"power"}})
        policy={"formation":{"base":"NONE","rules":[{"offer":field,"construct":kind,"augment":aug}]}}
        policy_check(policy)
        self.assertEqual(ConditionalPolicy({"a":policy}).propose("development",p)["candidates"],[c])
        self.assertIn(kind,exercised_power_instructions("development",p,indexed=True))
        for bad in (dict(q,receiving_location="elsewhere"),dict(q,source_operation="REST"),
                    dict(q,receiving_operation="SPEAK"),dict(q,current_sign_refs=["unreceived"]),
                    dict(q,prior_episode_ref=""),dict(q,source_investment_ref="")):
            with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:[bad]})
        for selection in ({"status":"EXTERNALLY_REQUESTED","selected_project_refs":[]},
                          {"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":["project"]},
                          {"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[],"possible_end_trial":"trial"}):
            bad=copy(p);bad["experience"]["own_practical_selection"]=selection
            with self.assertRaises((ValueError,RecursionRefusal)):lower(bad)
        for bad in ({**aug,"new_undertaking":{"id":"u","object":"o","motive":"m","means":["REST"]}},
                    {**aug,"form":{**f,"enables":["REST","SPEAK"]}},
                    {**aug,"form":{**f,"scope":{"locations":["elsewhere"]}}}):
            with self.assertRaises((ValueError,RecursionRefusal)):lower(p,{**item,"augment":bad})
        self.assertEqual(expand_development_decisions(p,{"task":"development","decisions":[]})["candidates"],[])

    def test_actual_H34_recursive_affect_owner(self):
        try:
            from test_h34_m1_recursive_affective_life import RecursiveAffectiveLife
        except ModuleNotFoundError as e:
            if e.name!="test_h34_m1_recursive_affective_life" or os.getenv("R16_REQUIRE_JOINED"):raise
            self.skipTest("H34 owner not in specialist ancestor; explicit fixed C16a integration job required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose;court=RecursiveAffectiveLife()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for domain,profile in (("expression",SONNET),("care",DEEP)):
                for mode in ("approach","withhold","abstain"):
                    baseline=court.arm(root/(domain+mode+"base.db"),domain,mode)
                    active=replace(profile,development_scaffold=True);pending={};counts=[]
                    def transport(w):
                        self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                        if pending["kind"]=="EXERCISED_AFFECT_FORMATION":
                            self.assertIn("EXERCISED POWERS IN NEW ACTIVITY",system(w))
                        return reply(active,pending["response"])
                    provider=ExplicitJSONLLMProvider(**opts(active),transport=transport)
                    def bridge(self_provider,task,p):
                        native=original(self_provider,task,p)
                        if task!="development":return native
                        items=[];kinds=[]
                        for c in native["candidates"]:
                            if c.get("kind")=="ACQUIRE_ACTIVITY_AFFECT":
                                f="historically_possible_activity_affects"
                                if c["basis"] not in p.get(f,[]):return native
                                i={"offer":f,"index":p[f].index(c["basis"]),"construct":"ACTIVITY_AFFECT",
                                   "augment":{k:c[k] for k in ("affect_name","personal_sense","course_orientation")}}
                            elif c.get("kind")=="ADD_FORM" and c.get("formation_basis",{}).get("exercised_affect_source_ref"):
                                f="historically_exercised_affect_sources";b=c["formation_basis"]
                                q,=[x for x in p[f] if x["id"]==b["exercised_affect_source_ref"]]
                                i={"offer":f,"index":p[f].index(q),"construct":"EXERCISED_AFFECT_FORMATION",
                                   "augment":{"form":c["form"],"receiving_signs":[{"id":x} for x in b["cue_refs"]]}}
                                # Also exercise the actual historical/live conditional compiler.
                                rule={"offer":f,"construct":i["construct"],"match":q,"augment":i["augment"]}
                                pol={"formation":{"base":"NONE","rules":[rule]}}
                                policy_check(pol)
                                self.assertEqual(ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)["candidates"],[c])
                            else:
                                items.append({"candidate":c});continue
                            items.append(i);kinds.append(i["construct"])
                        if not kinds:return native
                        response={"task":task,"decisions":items}
                        pending.update(packet=p,response=response,kind=kinds[-1])
                        out=provider.propose(task,p);self.assertEqual(out,native)
                        counts.extend(kinds)
                        return out
                    with patch.object(CallbackLLMProvider,"propose",bridge):
                        actual=court.arm(root/(domain+mode+"indexed.db"),domain,mode)
                    self.assertEqual(actual,baseline)
                    self.assertEqual(counts.count("ACTIVITY_AFFECT"),3 if mode=="abstain" else 4)
                    self.assertEqual(counts.count("EXERCISED_AFFECT_FORMATION"),int(mode=="approach"))
                    print("R16_JOINED_RECURSION "+canonical({"domain":domain,"mode":mode,
                          "native_result":actual,"indexed_constructs":counts}),flush=True)

    def test_actual_reciprocal_purpose_and_cultural_undertaking(self):
        try:
            from test_h26_m1_reciprocal_purpose import ReciprocalPurpose
            from test_convergence_c10_cultural_institutional import CulturalInstitutionalAfterlife
        except ModuleNotFoundError as e:
            if e.name not in ("test_h26_m1_reciprocal_purpose","test_convergence_c10_cultural_institutional") or os.getenv("R16_REQUIRE_JOINED"):raise
            self.skipTest("Current exercised-source owners required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        from um_sorok_organism.runtime import ConstitutiveRuntime
        original=CallbackLLMProvider.propose
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for kind,profile in (("EXERCISED_COREGULATION_FORMATION",SONNET),
                                 ("EXERCISED_CULTURAL_INQUIRY_FORMATION",DEEP)):
                field,basis=EXERCISED_POWER_SOURCE_FIELDS[kind]
                active=replace(profile,development_scaffold=True);pending={};counts=[]
                def transport(w):
                    self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                    self.assertIn(kind,system(w))
                    self.assertIn("new_undertaking",system(w))
                    return reply(active,pending["response"])
                provider=ExplicitJSONLLMProvider(**opts(active),transport=transport)
                def bridge(self_provider,task,p):
                    native=original(self_provider,task,p)
                    if task!="development":return native
                    items=[];local=[]
                    for c in native["candidates"]:
                        b=c.get("formation_basis",{})
                        if c.get("kind")!="ADD_FORM" or not b.get(basis) or "new_undertaking" not in c:
                            items.append({"candidate":c});continue
                        offers=[q for q in p.get(field,[]) if q["id"]==b[basis]]
                        if len(offers)!=1:
                            # Preserve the original owner's adversarial
                            # complete-candidate path, including forged refs.
                            items.append({"candidate":c});continue
                        q=offers[0]
                        aug={"form":c["form"],"receiving_signs":[{"id":x} for x in b["cue_refs"]],
                             "new_undertaking":c["new_undertaking"]}
                        item={"offer":field,"index":p[field].index(q),"construct":kind,"augment":aug}
                        rule={"offer":field,"construct":kind,"match":q,"augment":aug}
                        pol={"formation":{"base":"NONE","rules":[rule]}}
                        policy_check(pol)
                        self.assertEqual(ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)["candidates"],[c])
                        items.append(item);local.append(kind)
                    if not local:return native
                    pending.update(packet=p,response={"task":task,"decisions":items})
                    out=provider.propose(task,p);self.assertEqual(out,native)
                    counts.extend(local)
                    return out
                with patch.object(CallbackLLMProvider,"propose",bridge):
                    if kind=="EXERCISED_COREGULATION_FORMATION":
                        court=ReciprocalPurpose()
                        for mode in ("formed","abstain","blocked","injected","independent","independent_injected","forge"):
                            before=len(counts);court.arm(root/(mode+".db"),mode)
                            self.assertEqual(len(counts)-before,int(mode=="formed"))
                        result={"courses":7,"qualified_indexed":len(counts),"native_controls_preserved":True}
                    else:
                        court=CulturalInstitutionalAfterlife()
                        rows=[court.arm(root/f"hall-{places}-{admit}.db",places,admit)
                              for places,admit in ((2,True),(2,False),(1,False))]
                        self.assertEqual(rows[0]["before"],rows[1]["before"])
                        self.assertEqual(rows[0]["after"],rows[1]["after"])
                        self.assertEqual([x["later"] for x in rows],["PRACTICE","WAIT","WAIT"])
                        self.assertEqual(len(counts),3)
                        result={"courses":3,"qualified_indexed":len(counts),"later":[x["later"] for x in rows]}
                print("R17_RECIPROCAL_UNDERTAKING "+canonical({"kind":kind,**result}),flush=True)

    def test_formed_course_continuation_source_binding(self):
        kind="EXERCISED_FORM_CONTINUATION";field="historically_exercised_formation_sources"
        q={"source_form_ref":"home-care","prior_episode_ref":"earlier","exercised_operation":"CARE",
           "optional_historical_ingredient_not_current_permission_or_self_account":True,
           "source_location":"home","receiving_location":"workshop","requires_independently_exercised_receiving_means":True}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"new","status":"PERFORMED",
           "participated":True,"clock":9,"location":"workshop",
           "own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT"},
           "perceived_cues":[{"id":"sign","kind":"performed_make_object","source_actor":"a"}]},
           "evidence_path":{"event":"current"},field:[q]}
        f={"id":"next","kind":"MEDIATOR","content":"a different purpose","cues":["make_object"],
           "enables":["MAKE_OBJECT"],"scope":{"locations":["workshop"]}}
        u={"id":"purpose","object":"make usable things","motive":"particular meaning","means":["MAKE_OBJECT"]}
        item={"offer":field,"index":0,"construct":kind,"augment":{"form":f,"new_undertaking":u,
              "receiving_signs":[{"kind":"performed_make_object"}],"source_relation":"DERIVED_FROM"}}
        def lower(x,i=item):return expand_development_decisions(x,{"task":"development","decisions":[i]})
        c=lower(p)["candidates"][0]
        self.assertEqual(c,{"kind":"ADD_FORM","form":f,"new_undertaking":u,
            "formation_basis":{"experience_ref":"new","cue_refs":["sign"],"prior_episode_refs":["earlier"],
                "source_form_refs":["home-care"],"exercised_form_source_refs":["home-care"]},
            "source_links":[{"source_form_ref":"home-care","relation":"DERIVED_FROM"}]})
        for bad in (dict(q,actor="other"),dict(q,receiving_location="elsewhere"),dict(q,source_location="workshop"),
                    dict(q,requires_independently_exercised_receiving_means=False),dict(q,prior_episode_ref="")):
            with self.assertRaises((ValueError,RecursionRefusal)):lower({**p,field:[bad]})
        with self.assertRaises((ValueError,RecursionRefusal)):
            lower(p,{**item,"augment":{**item["augment"],"source_relation":"INHIBITS"}})

    def test_actual_formed_course_cross_setting_and_institutional_continuation(self):
        try:
            from test_h28_m1_cross_setting_formation import CrossSettingFormation
            from test_convergence_c10_cultural_institutional import CulturalInstitutionalAfterlife
        except ModuleNotFoundError as e:
            if e.name not in ("test_h28_m1_cross_setting_formation","test_convergence_c10_cultural_institutional") or os.getenv("R16_REQUIRE_JOINED"):raise
            self.skipTest("Current formed-course owner required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose
        field="historically_exercised_formation_sources";kind="EXERCISED_FORM_CONTINUATION"
        with tempfile.TemporaryDirectory() as d:
            for label,profile in (("cross-setting",SONNET),("institution",DEEP)):
                active=replace(profile,development_scaffold=True,development_offer_scoped_contracts=True)
                reference=replace(profile,development_scaffold=True);pending={};counts=[];matched=[]
                def transport(w):
                    self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                    self.assertIn(kind,system(w))
                    return reply(active,pending["response"])
                def reference_transport(w):
                    self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                    pending["reference_bytes"]=len(canonical(w).encode("utf-8"))
                    return reply(reference,pending["response"])
                def measured_transport(w):
                    pending["scoped_bytes"]=len(canonical(w).encode("utf-8"))
                    return transport(w)
                provider=ExplicitJSONLLMProvider(**opts(active),transport=measured_transport)
                reference_provider=ExplicitJSONLLMProvider(**opts(reference),transport=reference_transport)
                def bridge(self_provider,task,p):
                    native=original(self_provider,task,p)
                    if task!="development":return native
                    items=[];local=[]
                    for c in native["candidates"]:
                        b=c.get("formation_basis",{})
                        refs=b.get("exercised_form_source_refs",[])
                        if (c.get("kind")!="ADD_FORM" or len(refs)!=1 or
                                b.get("source_form_refs")!=refs or len(b.get("prior_episode_refs",[]))!=1):
                            items.append({"candidate":c});continue
                        rows=[q for q in p.get(field,[]) if q["source_form_ref"]==refs[0]
                              and q["prior_episode_ref"]==b["prior_episode_refs"][0]]
                        if len(rows)!=1:
                            items.append({"candidate":c});continue
                        links=c.get("source_links",[])
                        if links and links!=[{"source_form_ref":refs[0],"relation":"DERIVED_FROM"}]:
                            items.append({"candidate":c});continue
                        aug={"form":c["form"],"receiving_signs":[{"id":x} for x in b["cue_refs"]]}
                        if links:aug["source_relation"]="DERIVED_FROM"
                        if "new_undertaking" in c:aug["new_undertaking"]=c["new_undertaking"]
                        row=rows[0]
                        item={"offer":field,"index":p[field].index(row),"construct":kind,"augment":aug}
                        rule={"offer":field,"construct":kind,"match":row,"augment":aug}
                        pol={"formation":{"base":"NONE","rules":[rule]}}
                        policy_check(pol);self.assertEqual(ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)["candidates"],[c])
                        items.append(item);local.append("cross" if "source_location" in row else "local")
                    if not local:return native
                    pending.update(packet=p,response={"task":task,"decisions":items})
                    old=reference_provider.propose(task,p);self.assertEqual(old,native)
                    out=provider.propose(task,p);self.assertEqual(out,native)
                    self.assertLess(pending["scoped_bytes"],pending["reference_bytes"])
                    matched.append([pending["reference_bytes"],pending["scoped_bytes"]])
                    counts.extend(local)
                    return out
                with patch.object(CallbackLLMProvider,"propose",bridge):
                    if label=="cross-setting":
                        CrossSettingFormation().test_actual_cross_setting_new_purpose()
                        self.assertIn("cross",counts)
                    else:
                        c=CulturalInstitutionalAfterlife()
                        rows=[c.arm(Path(d)/f"r18-{places}-{admit}.db",places,admit)
                              for places,admit in ((2,True),(2,False),(1,False))]
                        self.assertEqual([x["later"] for x in rows],["PRACTICE","WAIT","WAIT"])
                        self.assertEqual(counts,["local"])
                print("R18_FORMED_COURSE "+canonical({"domain":label,"bound_sources":counts}),flush=True)
                print("R20_SCOPED_CONTRACTS "+canonical({"domain":label,"matched_calls":len(matched),
                    "reference_wire_bytes":sum(x[0] for x in matched),"scoped_wire_bytes":sum(x[1] for x in matched),
                    "saved_wire_bytes":sum(x[0]-x[1] for x in matched)}),flush=True)

    def test_scoped_supplemental_grammar_exact_issued_vocabulary(self):
        from um_sorok_organism.inference_handoffs import scoped_development_contracts,prompt
        from modern_generation_port_r28 import HISTORICAL_CONCERN_MEANS,DEPENDENT_FORMATION_OFFERS,TYPED_FORMATION_OFFERS
        with self.assertRaises(ValueError):replace(SONNET,development_offer_scoped_contracts=True)
        p=replace(SONNET,development_scaffold=True,development_offer_scoped_contracts=True)
        base=replace(SONNET,development_scaffold=True)
        self.assertEqual(scoped_development_contracts({}),"")
        for kind in (*HISTORICAL_CONCERN_MEANS,*DEPENDENT_FORMATION_OFFERS,"RETROSPECTIVE_REVALUATION"):
            field=TYPED_FORMATION_OFFERS[kind][0];packet={field:[{"source":"present"}]}
            brief=scoped_development_contracts(packet)
            self.assertIn(kind,brief)
            self.assertIn(field,brief)
            if kind=="CHANGED_FORMED_ENCOUNTER":self.assertIn("augment {form:",brief)
            for other in (*HISTORICAL_CONCERN_MEANS,*DEPENDENT_FORMATION_OFFERS,"RETROSPECTIVE_REVALUATION"):
                if other!=kind:self.assertNotIn(other,brief)
            instructions,ids=prompt(p,"development",packet,"INHERITED FULL NATIVE GRAMMAR")
            full,ids0=prompt(base,"development",packet,"INHERITED FULL NATIVE GRAMMAR")
            self.assertIn("INHERITED FULL NATIVE GRAMMAR",instructions)
            self.assertIn("complete native candidate",instructions)
            self.assertEqual(ids,ids0)
            self.assertLess(len(instructions.encode()),len(full.encode()))
        # Future policies must still receive all future typed constructions,
        # regardless of the currently available offers.
        future={"mode":"BOOTSTRAP","context":{"actor_contexts":{}}}
        for task,packet in (("developmental_checkpoint",future),("live_conditional_turn",{})):
            self.assertEqual(prompt(p,task,packet,"INCUMBENT"),prompt(base,task,packet,"INCUMBENT"))
