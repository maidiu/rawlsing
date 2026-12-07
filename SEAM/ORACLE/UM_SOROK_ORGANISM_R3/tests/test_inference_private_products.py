"""H47/H48 recursive private products, independent accessibility and exact nominations."""
import os,unittest
from unittest.mock import patch
from collections import Counter
from um_sorok_organism.types import copy,digest,stable_id
from um_sorok_organism.inference_handoffs import expand_development_decisions
from modern_generation_port_r28 import ConditionalPolicy,policy_check

class PrivateProductCourt(unittest.TestCase):
    def test_actual_product_not_rewritten(self):
        rec={"id":"r","actor":"a","event_ref":"e","experience_ref":"x","clock":8,"location":"home",
             "private_activity_not_new_world_event":True,"no_new_perception_skill_or_permission":True,
             "imagined_content":"A private possibility.","comparison_sources":[{"option":{"memory_ref":"m"}},{"option":{"memory_ref":"n"}}]}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"x","clock":8,"location":"home",
             "own_action":"WAIT","status":"PERFORMED","participated":True},"evidence_path":{"event":"e"},
             "actual_private_rehearsal_analyst_only":rec,
             "historically_possible_private_product_memory":{"kind":"MEMORY","private_product_ref":"r","content":rec["imagined_content"]}}
        rule={"receipt_construct":"PRIVATE_PRODUCT_MEMORY","augment":{"cue_terms":["wait"]}}
        def lower(p,rule=rule):return expand_development_decisions(p,{"task":"development","decisions":[rule]})["candidates"]
        self.assertEqual(lower(p),[{**p["historically_possible_private_product_memory"],"cue_terms":["wait"]}])
        for k in ("foreign","different","absent","single","blocked"):
            bad=copy(p)
            if k=="foreign":bad["actual_private_rehearsal_analyst_only"]["actor"]="b"
            if k=="different":bad["historically_possible_private_product_memory"]["content"]="Invented."
            if k=="absent":bad.pop("historically_possible_private_product_memory")
            if k=="single":bad["actual_private_rehearsal_analyst_only"]["comparison_sources"].pop()
            if k=="blocked":bad["experience"]["status"]="BLOCKED"
            with self.assertRaises(ValueError):lower(bad)
        with self.assertRaises(ValueError):lower(p,{**rule,"augment":{"cue_terms":[],"content":"Altered"}})
        field="historically_possible_memory_access_decreases"
        p[field]=[{"kind":"ACCESS_DECREASE","basis":{"actor":"a","memory_ref":"m",
            "current_event_ref":"e","current_experience_ref":"x","current_clock":8,
            "private_product_origin_digest":"old","comparison_ref":"r","comparison_digest":digest(rec),
            "comparison_source_digest":digest(rec["comparison_sources"][0])}}]
        item={"offer":field,"index":0,"construct":"EXACT","augment":{}}
        self.assertEqual(lower(p,item),p[field])
        bad=copy(p);bad[field][0]["basis"]["comparison_source_digest"]="wrong"
        with self.assertRaises(ValueError):lower(bad,item)
        with self.assertRaises(ValueError):policy_check({"formation":{"base":"NONE","rules":[{"offer":field,"augment":{"revision":"new"}}]}})

    def test_distinct_citation_order_and_differentiation(self):
        a="a";ev="now";ex="x";clock=9
        opts=[{"actor":a,"location":"home","as_of_clock":8,"memory_ref":"m"+str(i),
               "memory_event_ref":"event"+str(i),"memory_experience_ref":"exp"+str(i),
               "rehearsal_id":"option"+str(i)} for i in range(2)]
        rec={"id":"r","actor":a,"event_ref":ev,"experience_ref":ex,"location":"home","clock":clock,
             "private_activity_not_new_world_event":True,"no_new_perception_skill_or_permission":True,
             "comparison_sources":[{"option":q,"memory_digest":"m","path_digest":"p","episode_digest":"e"} for q in opts]}
        p={"actor":{"id":a},"actor_forms":{"old":{"actor":a},"other":{"actor":a}},
           "experience":{"actor":a,"ref":ex,"clock":clock,"location":"home","own_action":"WAIT",
              "status":"PERFORMED","participated":True,"own_practical_selection":{
              "status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]}},
           "evidence_path":{"event":ev},"actual_private_rehearsal_analyst_only":rec}
        rule={"private_construct":"RECONSTITUTE_RELATION","augment":{"operation":"DIFFERENTIATE",
              "form":{"id":"new","kind":"TENSION","content":"Ambivalence","cues":["object"]},
              "source_relations":[{"source_form_ref":"old","relation":"INHIBITS"}],
              "source_form_refs":["old","other"],"source_order":[1,0]}}
        def lower(r):return expand_development_decisions(p,{"task":"development","decisions":[r]})["candidates"]
        c,=lower(rule)
        self.assertEqual(c["kind"],"DIFFERENTIATE")
        self.assertEqual(c["formation_basis"]["prior_episode_refs"],[stable_id(
            "personally_lived_genesis_episode",{"actor":a,"event":opts[i]["memory_event_ref"],
            "experience":opts[i]["memory_experience_ref"]}) for i in (1,0)])
        self.assertEqual(c["formation_basis"]["source_form_refs"],["old","other"])
        self.assertEqual(c["source_links"],[{"source_form_ref":"old","relation":"INHIBITS","direction":"FROM_NEW_FORM"}])
        self.assertEqual(c["form"]["enables"],[])
        for key,val in (("source_order",[False,1]),("source_order",[0,0]),
                        ("source_form_refs",["other"]),("operation","ADD_PROJECT")):
            bad=copy(rule);bad["augment"][key]=val
            with self.assertRaises(ValueError):lower(bad)

    def test_actual_recursive_private_products_and_access(self):
        try:
            from h47_h35_private_products_probe import Court
            from test_h48_m1_private_product_access import PrivateProductAccess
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
                offer=p.get("historically_possible_private_product_memory")
                if c.get("private_product_ref") and offer and {k:v for k,v in c.items() if k!="cue_terms"}==offer:
                    items.append({"receipt_construct":"PRIVATE_PRODUCT_MEMORY","augment":{"cue_terms":c["cue_terms"]}})
                    counts["product"]+=1;continue
                basis=c.get("formation_basis",{});rec=p.get("actual_private_rehearsal_analyst_only") or {}
                if c["kind"] in ("ADD_FORM","DIFFERENTIATE") and basis.get("private_comparison_ref")==rec.get("id") and rec.get("comparison_sources"):
                    a=p["actor"]["id"]
                    ids=[stable_id("personally_lived_genesis_episode",{"actor":a,"event":q["option"]["memory_event_ref"],
                          "experience":q["option"]["memory_experience_ref"]}) for q in rec["comparison_sources"]]
                    prior=basis.get("prior_episode_refs",[])
                    if len(ids)==len(prior)==2 and set(ids)==set(prior) and c["form"].get("enables")==[]:
                        item={"private_construct":"RECONSTITUTE_RELATION","augment":{
                            "operation":c["kind"],"form":{k:v for k,v in c["form"].items() if k not in ("enables","scope")},
                            "source_form_refs":basis["source_form_refs"],"source_order":[ids.index(q) for q in prior],
                            "source_relations":[{k:v for k,v in q.items() if k!="direction"} for q in c["source_links"]]}}
                        items.append(item);counts["graph_"+c["kind"]]+=1;continue
                field={"ACCESS_DECREASE":"historically_possible_memory_access_decreases","ACCESS_RESTORE":"historically_possible_memory_reaccess"}.get(c["kind"])
                if field:
                    rows=[i for i,q in enumerate(p.get(field,[])) if q==c]
                    if len(rows)==1:
                        items.append({"offer":field,"index":rows[0],"construct":"EXACT","augment":{}})
                        counts[c["kind"]]+=1;continue
                    counts["hostile_native"]+=1
                items.append({"candidate":c})
            out=expand_development_decisions(p,{"task":task,"decisions":items})
            self.assertEqual(out,native);return out
        suite=unittest.TestSuite([Court("test_course"),PrivateProductAccess("test_continuing_product_access_and_activity")])
        with patch.object(CallbackLLMProvider,"propose",bridge):
            result=unittest.TestResult();suite.run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        for k in ("product","ACCESS_DECREASE","ACCESS_RESTORE","hostile_native","graph_DIFFERENTIATE"):self.assertGreater(counts[k],0,k)
        print("PRIVATE_PRODUCT_ACCESS",dict(counts),flush=True)
