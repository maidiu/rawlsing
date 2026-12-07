"""Existing H36/H37 native owners through receipt-bound semantic compiler.

No psychology state injection, live provider claim or alternate runtime.
"""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from um_sorok_organism.types import copy
from um_sorok_organism.inference_handoffs import expand_development_decisions
from modern_generation_port_r28 import (ConditionalPolicy, policy_check,
    receipt_construct_candidate)


class PrivateReconstitutionH40(unittest.TestCase):
    def test_current_receipt_and_edge_source_binding(self):
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"now","location":"home",
            "own_action":"WAIT","status":"PERFORMED","participated":True},
           "actor_forms":{"old":{"actor":"a"}},
           "recent_personally_lived_genesis_witnesses_analyst_only":[
               {"actor":"a","event_ref":"e1","experience_ref":"x1","id":"ep1"},
               {"actor":"a","event_ref":"e2","experience_ref":"x2","id":"ep2"}],
           "actual_private_rehearsal_analyst_only":{"actor":"a","experience_ref":"now","id":"c",
               "location":"home","comparison_sources":[
                   {"option":{"actor":"a","memory_ref":"m1","memory_event_ref":"e1","memory_experience_ref":"x1"}},
                   {"option":{"actor":"a","memory_ref":"m2","memory_event_ref":"e2","memory_experience_ref":"x2"}}]}}
        rule={"receipt_construct":"PRIVATE_COMPARISON_FORM","augment":{
            "form":{"id":"new","kind":"MEDIATOR","content":"A different significance.","cues":["speech"]},
            "targets":[{"form_ref":"old","relation":"INHIBITS"}]}}
        response={"task":"development","decisions":[rule]}
        c=expand_development_decisions(p,response)["candidates"][0]
        self.assertEqual(c["formation_basis"],{"experience_ref":"now","cue_refs":[],
            "prior_episode_refs":["ep1","ep2"],"source_form_refs":["old"],"private_comparison_ref":"c"})
        self.assertEqual(c["form"]["enables"],[])
        self.assertEqual(c["form"]["scope"],{"locations":["home"]})
        for case in ("foreign","same_origin","old_absent","not_performed","no_receipt"):
            bad=copy(p)
            if case=="foreign":bad["actual_private_rehearsal_analyst_only"]["actor"]="other"
            if case=="same_origin":bad["actual_private_rehearsal_analyst_only"]["comparison_sources"][1]["option"]["memory_event_ref"]="e1"
            if case=="old_absent":bad["recent_personally_lived_genesis_witnesses_analyst_only"].pop()
            if case=="not_performed":bad["experience"]["status"]="BLOCKED"
            if case=="no_receipt":bad.pop("actual_private_rehearsal_analyst_only")
            with self.assertRaises(ValueError):expand_development_decisions(bad,response)
        bad=copy(rule);bad["augment"]["form"]["enables"]=["WORK"]
        with self.assertRaises(ValueError):expand_development_decisions(p,{"task":"development","decisions":[bad]})
        field="historically_possible_reconstitutive_relation_revisions"
        p[field]=[{"basis_ref":"r","basis":{"actor":"a","contexts":["home"],"relation_ref":"edge",
            "previous_relation":"SUPPORTS","current_receipt":{"experience_ref":"now","private_comparison_ref":"c"}},
            "allowed_relations":["INHIBITS"]}]
        item={"offer":field,"index":0,"construct":"RECONSTITUTIVE_EDGE_REVISION","augment":{"new_relation":"INHIBITS"}}
        self.assertEqual(expand_development_decisions(p,{"task":"development","decisions":[item]})["candidates"],
            [{"kind":"REVALUE_RELATION","relation_id":"edge","reconstitution_basis_ref":"r","new_relation":"INHIBITS"}])
        bad=copy(p);bad[field][0]["basis"]["current_receipt"]["private_comparison_ref"]="other"
        with self.assertRaises(ValueError):expand_development_decisions(bad,{"task":"development","decisions":[item]})

    def test_exact_h36_h37_native_courses(self):
        try:
            import test_h36_m1_private_psychic_reconstitution as h36
            import test_h37_m1_adult_private_reconstitution as h37
        except ImportError:
            if os.environ.get("IE_REQUIRE_H40")=="1":raise
            self.skipTest("Exact H40 owner checkout required")
        for module,cls,modes in ((h36,h36.PrivatePsychicReconstitution,("approach","withhold","abstain","no_private","forge","forged_wait")),
                                 (h37,h37.AdultPrivateReconstitution,("approach","withhold","abstain","unselected","unrelated"))):
            original=module.CallbackLLMProvider
            counts={"FOCAL_MEMORY":0,"PRIVATE_COMPARISON_FORM":0,"native_adverse":0}
            def factory(callback):
                def wrapped(task,p):
                    native=callback(task,p)
                    if task!="development":return native
                    rules=[]
                    for c in native["candidates"]:
                        rule=None
                        if c.get("kind")=="MEMORY" and c.get("focal_encounter_ref"):
                            rule={"receipt_construct":"FOCAL_MEMORY","augment":{
                                "content":c["content"],"cue_terms":c["cue_terms"]}}
                        elif c.get("kind")=="ADD_FORM" and c.get("formation_basis",{}).get("private_comparison_ref"):
                            f=c["form"]
                            rule={"receipt_construct":"PRIVATE_COMPARISON_FORM","augment":{
                                "form":{k:v for k,v in f.items() if k not in ("enables","scope")},
                                "targets":[{"form_ref":x["source_form_ref"],"relation":x["relation"]} for x in c["source_links"]]}}
                            rec=p.get("actual_private_rehearsal_analyst_only") or {}
                            if c["formation_basis"]["private_comparison_ref"]!=rec.get("id"):
                                rule=None;counts["native_adverse"]+=1
                            elif receipt_construct_candidate(rule,p)!=c:
                                # Owner negative controls deliberately cite
                                # a different prior origin; preserve the exact
                                # original proposal and refusal, not repair it.
                                if mode not in ("unrelated","unselected"):
                                    self.fail("Native positive receipt source mismatch")
                                rule=None;counts["native_adverse"]+=1
                        if rule is None:
                            rules.append({"candidate":c});continue
                        out=expand_development_decisions(p,{"task":"development","decisions":[rule]})
                        self.assertEqual(out["candidates"],[c])
                        counts[rule["receipt_construct"]]+=1
                        rules.append(rule)
                    lowered=expand_development_decisions(p,{"task":"development","decisions":rules})
                    self.assertEqual(lowered,native)
                    return lowered
                return original(wrapped)
            with tempfile.TemporaryDirectory() as d,patch.object(module,"CallbackLLMProvider",side_effect=factory):
                for mode in modes:
                    with self.subTest(owner=module.__name__,mode=mode):
                        cls().course(Path(d)/mode,mode)
            self.assertGreater(counts["FOCAL_MEMORY"],0)
            self.assertGreaterEqual(counts["PRIVATE_COMPARISON_FORM"],2)
            print("H40_PRIVATE_RECEIPT_HANDOFF",module.__name__,counts)


if __name__=="__main__":unittest.main()
