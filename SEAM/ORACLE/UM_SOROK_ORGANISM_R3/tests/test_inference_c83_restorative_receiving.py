"""Exact JOB95 receiving witness on the C90 owner; no new native history."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check

class RestorativeAffectReceiving(unittest.TestCase):
    def test_actual_recurrent_restorative_affect_through_both_compilers(self):
        try:
            from tests import test_pod73_aggregate_restorative_affect as first
            from tests import test_pod74_recurrent_restorative_affect as recurrent
            from um_sorok_organism.semantics import ValidatingSemanticService
        except ImportError:
            raise AssertionError("C90 exact native POD73/74 owner required")
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        original=ValidatingSemanticService.proposal
        outer=self;seen=[]
        field="historically_possible_lived_affects"
        def compiled(service,task,p):
            native=original(service,task,p)
            if task!="development":return native
            choices=[c for c in native["candidates"] if c.get("kind")=="ACQUIRE_ACTIVITY_AFFECT"
                     and c.get("basis",{}).get("source_kind")=="EXERCISED_PREPROJECT_RECOVERY"]
            if not choices:return native
            outer.assertEqual(len(choices),1)
            c=choices[0];q=c["basis"];outer.assertIn(q,p[field])
            v={k:c[k] for k in ("affect_name","personal_sense","course_orientation")}
            rule={"offer":field,"construct":"LIVED_FORM_AFFECT","match":{"source_kind":"EXERCISED_PREPROJECT_RECOVERY"},"augment":v}
            pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
            cp=ConditionalPolicy({p["actor"]["id"]:pol})
            out=cp.propose(task,p);outer.assertEqual(out,{"task":task,"candidates":[c]})
            response={"task":task,"decisions":[{"offer":field,"index":p[field].index(q),"construct":"LIVED_FORM_AFFECT","augment":v}]}
            outer.assertEqual(expand_development_decisions(p,response),out)
            for cut in ("witness","current_episode","received_sign","foreign","history","stale_event"):
                bad=deepcopy(p);row=bad[field][p[field].index(q)]
                if cut=="witness":bad["evidence_path"].pop("pre_world_operative_policy_witness_analytic_only")
                elif cut=="current_episode":bad["recent_personally_lived_genesis_witnesses_analyst_only"]=[]
                elif cut=="received_sign":bad["experience"]["perceived_cues"]=[]
                elif cut=="foreign":bad["experience"]["actor"]="other"
                elif cut=="history":row["preproject_recovery_exercise"]["relational_suspensions"]=[]
                else:row["current_event_ref"]="stale"
                outer.assertEqual(cp.propose(task,bad),{"task":task,"candidates":[]},cut)
                with outer.assertRaisesRegex(ValueError,"DEVELOPMENT_INDEXED_OFFER_UNMET"):
                    expand_development_decisions(bad,response)
            seen.append((q["current_event_ref"],len(q["preproject_recovery_exercise"]["relational_suspensions"][0].get("reopening_sources",[]))))
            # Return the compiled candidate for actual owner admission; do not
            # replace other independently nominated developments.
            return {**native,"candidates":[out["candidates"][0] if k==c else k for k in native["candidates"]]}
        with patch.object(ValidatingSemanticService,"proposal",compiled):
            for cls in (first.AggregateRecovery,recurrent.RecurrentAggregateRecovery):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual([n for _,n in seen],[0,0,1])
        self.assertNotEqual(seen[-2][0],seen[-1][0])
        print("IE_C83_RESTORATIVE_AFFECT",seen,flush=True)
