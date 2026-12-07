"""Actual independent attention, memory, private possibility and trial.
Uses existing R26/R29 owner courts and one conditional compiler; no new runtime.
"""
import os
import unittest
from unittest.mock import patch
from um_sorok_organism.types import copy
from um_sorok_organism.inference_handoffs import (
    expand_actor_attempt_selection, expand_development_decisions)
from modern_generation_port_r28 import ConditionalPolicy,policy_check


class AttentionContinuity(unittest.TestCase):
    def test_unopened_and_unreceived_are_not_receipts(self):
        for kind,selected,native,key in (
            ("UNDERTAKING_MEMORY","undertaking_attention","undertaking_attention_ref",
             "actual_undertaking_attention_analyst_only"),
            ("CORRESPONDENCE_MEMORY","correspondence_attention","correspondence_attention_ref",
             "actual_correspondence_attention_analyst_only")):
            receipt={"actor":"a","attention_id":"actual"}
            p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"e","own_action":"ORIENT",
                "status":"PERFORMED","participated":True,"own_practical_selection":{selected:receipt},
                selected+"_receipt":receipt},key:receipt}
            item={"receipt_construct":kind,"augment":{"content":"A personally received sign.","cue_terms":["ordinary"]}}
            reply={"task":"development","decisions":[item]}
            out=expand_development_decisions(p,reply)
            self.assertEqual(out["candidates"],[{"kind":"MEMORY",native:"actual",**item["augment"]}])
            for failure in ("selection","receipt","foreign","different","blocked"):
                bad=copy(p)
                if failure=="selection":bad["experience"]["own_practical_selection"]={}
                if failure=="receipt":bad["experience"].pop(selected+"_receipt")
                if failure=="foreign":bad[key]["actor"]="other"
                if failure=="different":bad[key]["attention_id"]="stale"
                if failure=="blocked":bad["experience"]["status"]="BLOCKED"
                with self.assertRaises(ValueError):expand_development_decisions(bad,reply)

    def test_native_attention_to_memory_to_possible_end_and_trial(self):
        try:
            from test_neighbor_private_reception_r26 import PrivateReceptionR26
            from test_neighbor_correspondence_r29 import CorrespondenceR29
        except ImportError:
            if os.environ.get("IE_REQUIRE_H40")=="1":raise
            self.skipTest("Exact H40 owner checkout required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        from collections import Counter
        original=CallbackLLMProvider.propose
        counts=Counter()
        def bridge(service,task,p):
            native=original(service,task,p)
            if task=="actor_attempt":
                for field,pool,discriminant in (
                        ("undertaking_attention_id","undertaking_attention_options","commitment_ref"),
                        ("correspondence_attention_id","correspondence_attention_options","message_ref")):
                    if field not in native:continue
                    rows=p.get(pool,[]);matches=[i for i,q in enumerate(rows) if q["attention_id"]==native[field]]
                    if len(matches)!=1:
                        counts["native_forgery"]+=1;return native
                    i=matches[0];q=rows[i]
                    response={"task":task,"selection":{"roster":pool,"index":i}}
                    self.assertEqual(expand_actor_attempt_selection(p,response),native)
                    policy={"actions":[{"action":"ORIENT","pool":pool,
                                        "option_match":{discriminant:q[discriminant]}}]}
                    policy_check(policy)
                    out=ConditionalPolicy({p["actor"]["id"]:policy}).propose(task,p)
                    self.assertEqual(out,native);counts[field]+=1
                    return out
                if "private_rehearsal_id" in native:
                    rows=p["private_rehearsal_options"]
                    i=next(i for i,q in enumerate(rows) if q["rehearsal_id"]==native["private_rehearsal_id"])
                    response={k:v for k,v in native.items() if k!="private_rehearsal_id"}
                    response["selection"]={"roster":"private_rehearsal_options","index":i}
                    out=expand_actor_attempt_selection(p,response);self.assertEqual(out,native)
                    counts["private_rehearsal"]+=1;return out
                if "possible_end_trial_id" in native:
                    i=next(i for i,q in enumerate(p["possible_end_trials"]) if q["trial_id"]==native["possible_end_trial_id"])
                    out=expand_actor_attempt_selection(p,{"task":task,"selection":{"roster":"possible_end_trials","index":i}})
                    self.assertEqual(out,native);counts["trial"]+=1;return out
                return native
            if task!="development":return native
            items=[]
            for c in native["candidates"]:
                if c.get("kind")=="MEMORY" and "undertaking_attention_ref" in c:
                    kind="UNDERTAKING_MEMORY"
                elif c.get("kind")=="MEMORY" and "correspondence_attention_ref" in c:
                    kind="CORRESPONDENCE_MEMORY"
                elif c.get("kind")=="NOTICE_PRIVATE_POSSIBLE_END":
                    items.append({"private_construct":"NOTICE_END","augment":{"possible_object":c["possible_object"],
                        "means":c["possible_means"]}});counts["private_end"]+=1;continue
                else:items.append({"candidate":c});continue
                items.append({"receipt_construct":kind,"augment":{k:c[k] for k in ("content","cue_terms")}})
                counts[kind]+=1
            out=expand_development_decisions(p,{"task":"development","decisions":items})
            self.assertEqual(out,native)
            return out
        suite=unittest.TestSuite([
            PrivateReceptionR26("test_identical_human_undertaking_differential_private_afterlife"),
            CorrespondenceR29("test_delivery_opening_and_optional_private_afterlife"),
            CorrespondenceR29("test_revocation_and_no_unissued_open")])
        with patch.object(CallbackLLMProvider,"propose",bridge):
            result=unittest.TestResult();suite.run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        for k in ("undertaking_attention_id","correspondence_attention_id","UNDERTAKING_MEMORY",
                  "CORRESPONDENCE_MEMORY","private_rehearsal","private_end","trial","native_forgery"):
            self.assertGreater(counts[k],0,k)
        print("ATTENTION_CONTINUITY",dict(counts))


if __name__=="__main__":unittest.main()
