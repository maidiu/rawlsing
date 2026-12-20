"""Existing H45/H46 owner graph and renewed formative source courses."""
import os,unittest
from collections import Counter
from unittest.mock import patch
from um_sorok_organism.inference_handoffs import InferenceProfile, expand_development_decisions, prompt
from um_sorok_organism.types import copy
from modern_generation_port_r28 import current_nondeclarative_sources

class NondeclarativeGraphCourt(unittest.TestCase):
    def test_native_and_indexed_graph_prompt_routes(self):
        packet={"actor":{"id":"a"},"actual_private_rehearsal_analyst_only":{
            "representation_sources":[{"actor":"a","source":{"form_ref":"f"}}]}}
        kwargs={"family":"DEEPSEEK","model":"deepseek-chat",
            "endpoint":"https://api.deepseek.com/chat/completions","protocol":"DEEPSEEK_CHAT"}
        native,native_briefs=prompt(InferenceProfile(**kwargs),"development",packet,"")
        indexed,indexed_briefs=prompt(InferenceProfile(**kwargs,development_scaffold=True),"development",packet,"")
        self.assertEqual(native_briefs,indexed_briefs)
        self.assertIn("Optional native ADD_FORM or DIFFERENTIATE candidate",native)
        self.assertIn("use native REVALUE_RELATION with exact reconstitution_basis_ref",native)
        self.assertNotIn("private_construct:RECONSTITUTE_NONDECLARATIVE",native)
        self.assertIn("private_construct:RECONSTITUTE_NONDECLARATIVE",indexed)
        self.assertNotIn("Optional native ADD_FORM or DIFFERENTIATE candidate",indexed)

    def test_actual_source_not_invented_episode(self):
        a="a";rec={"id":"r","actor":a,"event_ref":"now","experience_ref":"x","clock":10,"location":"home",
            "private_activity_not_new_world_event":True,"no_inner_speech_or_verified_memory":True,
            "representation_sources":[{"actor":a,"source":{"actor":a,"form_ref":"f","event_ref":"old"}},
                                      {"actor":a,"source":{"actor":a,"form_ref":"g","event_ref":"older"}}]}
        p={"actor":{"id":a},"actor_forms":{"f":{"actor":a},"g":{"actor":a}},
           "experience":{"actor":a,"ref":"x","own_action":"WAIT","status":"PERFORMED","participated":True,
               "clock":10,"location":"home","own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]}},
           "evidence_path":{"event":"now"},"actual_private_rehearsal_analyst_only":rec}
        item={"private_construct":"RECONSTITUTE_NONDECLARATIVE","augment":{"operation":"DIFFERENTIATE",
              "form":{"id":"new","kind":"MEDIATOR","content":"A changed significance","cues":["blue"],"access":"tacit"},
              "source_form_refs":["f","g"],"source_relations":[{"source_form_ref":"g","relation":"INHIBITS"}]}}
        def lower(p,item=item):return expand_development_decisions(p,{"task":"development","decisions":[item]})["candidates"]
        c,=lower(p);self.assertEqual(c["kind"],"DIFFERENTIATE")
        self.assertEqual(c["formation_basis"],{"experience_ref":"x","cue_refs":[],"prior_episode_refs":[],
            "source_form_refs":["f","g"],"nondeclarative_representation_ref":"r"})
        self.assertEqual(c["form"]["enables"],[])
        for change in ("foreign","absent","same_origin","blocked","unrepresented","invented_means"):
            bad=copy(p);i=copy(item)
            if change=="foreign":bad["actual_private_rehearsal_analyst_only"]["actor"]="b"
            if change=="absent":bad.pop("actual_private_rehearsal_analyst_only")
            if change=="same_origin":bad["actual_private_rehearsal_analyst_only"]["representation_sources"][1]["source"]["event_ref"]="old"
            if change=="blocked":bad["experience"]["status"]="BLOCKED"
            if change=="unrepresented":i["augment"]["source_form_refs"]=["f","unrepresented"]
            if change=="invented_means":i["augment"]["form"]["enables"]=["INSPECT"]
            with self.assertRaises(ValueError):lower(bad,i)

    def test_h45_h46_actual_graph_and_revision(self):
        try:
            from test_h45_m1_general_nondeclarative_reconstitution import GeneralNondeclarativeReconstitution
        except ImportError:
            if os.getenv("IE_REQUIRE_H48")=="1":raise
            self.skipTest("Exact H48 owner overlay required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose;counts=Counter()
        def bridge(service,task,p):
            native=original(service,task,p)
            if task!="development":return native
            items=[]
            for c in native["candidates"]:
                basis=c.get("formation_basis",{});rec=p.get("actual_private_rehearsal_analyst_only") or {}
                if c["kind"] in ("ADD_FORM","DIFFERENTIATE") and basis.get("nondeclarative_representation_ref") is not None:
                    if basis["nondeclarative_representation_ref"]!=rec.get("id") or c["form"]["enables"]:
                        items.append({"candidate":c});counts["hostile_native"]+=1;continue
                    item={"private_construct":"RECONSTITUTE_NONDECLARATIVE","augment":{"operation":c["kind"],
                        "form":{k:v for k,v in c["form"].items() if k not in ("enables","scope")},
                        "source_form_refs":basis["source_form_refs"],
                        "source_relations":[{k:v for k,v in q.items() if k!="direction"} for q in c["source_links"]]}}
                    # The owner court deliberately supplies an unrepresented
                    # target and requires its original native refusal reason.
                    # Test the compact refusal separately on the actual packet,
                    # then preserve the native hostile proposal and rollback.
                    current=current_nondeclarative_sources(p)
                    self.assertIsNotNone(current)
                    _,pairs=current
                    if not set(basis["source_form_refs"])<={f for f,_ in pairs}:
                        with self.assertRaises(ValueError):
                            expand_development_decisions(p,{"task":task,"decisions":[item]})
                        counts["unrepresented_compact_refusal"]+=1
                        items.append({"candidate":c});counts["hostile_native"]+=1;continue
                    counts["graph"]+=1;items.append(item);continue
                if c["kind"]=="REVALUE_RELATION":
                    field="historically_possible_reconstitutive_relation_revisions"
                    rows=[i for i,q in enumerate(p.get(field,[])) if q["basis_ref"]==c["reconstitution_basis_ref"]
                          and q["basis"].get("situated_relation_witness",{}).get("kind")=="RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES"]
                    if len(rows)==1:
                        items.append({"offer":field,"index":rows[0],"construct":"RECONSTITUTIVE_RELATION_REVISION",
                            "augment":{"new_relation":c["new_relation"]}});counts["revision"]+=1;continue
                items.append({"candidate":c})
            out=expand_development_decisions(p,{"task":task,"decisions":items})
            self.assertEqual(out,native);return out
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(GeneralNondeclarativeReconstitution)
        with patch.object(CallbackLLMProvider,"propose",bridge):
            result=unittest.TestResult();suite.run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["graph"],0);self.assertGreater(counts["revision"],0)
        self.assertGreater(counts["unrepresented_compact_refusal"],0)
        self.assertGreaterEqual(counts["hostile_native"],3)
        print("NONDECLARATIVE_GRAPH",dict(counts),flush=True)
