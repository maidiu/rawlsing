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
        self.assertEqual(exercised_power_instructions("development",{},indexed=True),"")
        self.assertEqual(exercised_power_instructions("developmental_checkpoint",{"mode":"TERMINAL"}),"")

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
