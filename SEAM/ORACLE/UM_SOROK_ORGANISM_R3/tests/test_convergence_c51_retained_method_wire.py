"""Actual H15 acquisition, fresh owner offer, retained meaning and reuse via R28/indexed wire."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_handoffs import expand_development_decisions
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from test_h15_m1_regulatory_method import RegulatoryMethod

FIELD="historically_possible_routine_revisions"
KIND="RECURRENT_ROUTINE_REVISION"

class RetainedMethodWire(unittest.TestCase):
    def test_actual_h15_reused_meaning_and_application_lowering(self):
        original=CallbackLLMProvider.propose
        observed=[]
        def bridge(provider,task,p):
            out=original(provider,task,p)
            if task!="development":return out
            for i,c in enumerate(out.get("candidates",[])):
                if c.get("kind")!="REVISE_RECURRENT_ROUTINE" or "regulatory_method_ref" not in c:continue
                if "interpretive_hypothesis" in c:continue
                if c.get("reuse_application_ref")=="forged" or ("reuse_application_ref" in c and "dose" in c):
                    continue # Owner's original hostile admission controls remain native.
                rows=p[FIELD];indices=[j for j,q in enumerate(rows) if q["basis"]==c["basis"]]
                self.assertEqual(len(indices),1);idx=indices[0];q=rows[idx]
                v={k:deepcopy(x) for k,x in c.items() if k not in ("kind","basis")}
                def lower(packet,augment):
                    return expand_development_decisions(packet,{"task":"development","decisions":[
                        {"offer":FIELD,"index":idx,"construct":KIND,"augment":augment}]})["candidates"][0]
                result=lower(p,v);self.assertEqual(result,c)
                if "reuse_application_ref" in c:
                    observed.append("application")
                    bad=deepcopy(p);bad[FIELD][idx]["historically_available_regulatory_methods"]=[]
                    with self.assertRaises(ValueError):lower(bad,v)
                    with self.assertRaises(ValueError):lower(p,{**v,"reuse_application_ref":"absent"})
                    with self.assertRaises(ValueError):lower(p,{**v,"mode":"RESIZE"})
                    m,=q["historically_available_regulatory_methods"]
                    # The actual owner offer can contain multiple applications.
                    if len(m.get("reusable_applications",[]))==1:
                        self.assertEqual(lower(p,{"reuse_available_application":True}),c)
                    bad=deepcopy(p);bad[FIELD][idx]["historically_available_regulatory_methods"]*=2
                    with self.assertRaises(ValueError):lower(bad,{"reuse_available_application":True})
                    with self.assertRaises(ValueError):lower(bad,v)
                else:
                    observed.append("meaning")
                    alt={k:x for k,x in v.items() if k!="regulatory_method_ref"}
                    alt["use_available_method"]=True
                    self.assertEqual(lower(p,alt),c)
                    bad=deepcopy(p);bad[FIELD][idx]["historically_available_regulatory_methods"]=[]
                    with self.assertRaises(ValueError):lower(bad,alt)
                out["candidates"][i]=result
            return out
        with patch.object(CallbackLLMProvider,"propose",bridge):
            RegulatoryMethod("test_acquired_method_reproduces_meaning_and_settled_parameterization").test_acquired_method_reproduces_meaning_and_settled_parameterization()
        self.assertIn("meaning",observed);self.assertIn("application",observed)
