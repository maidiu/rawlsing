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
    private_reconstitution_candidate)


class PrivateReconstitutionH40(unittest.TestCase):
    # Exact reconstitution and revision hostile fixtures now live in the
    # received R21-R25 court; this retains the independent focal-memory bridge.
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
            counts={"FOCAL_MEMORY":0,"RECONSTITUTE_RELATION":0,"native_adverse":0}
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
                            rule={"private_construct":"RECONSTITUTE_RELATION","augment":{
                                "form":{k:v for k,v in f.items() if k not in ("enables","scope")},
                                "source_relations":[{"source_form_ref":x["source_form_ref"],"relation":x["relation"]} for x in c["source_links"]]}}
                            rec=p.get("actual_private_rehearsal_analyst_only") or {}
                            if c["formation_basis"]["private_comparison_ref"]!=rec.get("id"):
                                rule=None;counts["native_adverse"]+=1
                            elif private_reconstitution_candidate(p,rule["augment"],{})!=c:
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
                        counts[rule.get("receipt_construct") or rule["private_construct"]]+=1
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
            self.assertGreaterEqual(counts["RECONSTITUTE_RELATION"],2)
            print("H40_PRIVATE_RECEIPT_HANDOFF",module.__name__,counts)


if __name__=="__main__":unittest.main()
