"""Exact continuation of actual acquired material courses, R2g owner overlay.
No new native psychology, scripted outcome or private packet. The callback
selects the same sourcefree owner-issued option through two existing compilers.
"""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import stable_id,digest
from modern_generation_port_r28 import (ConditionalPolicy,policy_check,
    received_course_selector,current_received_course_options,bind_checkpoint_expectation_sources)
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection,expand_development_decisions

def specimen(kind="REENTRY",op="TURN_OBJECT"):
    obj="tile" if op=="TURN_OBJECT" else None
    basis={"actor":"a","as_of_clock":9,"location":"home","operation":op,"object_ref":obj,
           "expectation_ref":"own","not_a_conscious_reason_or_current_permission":True,
           {"ORDINARY":"received_course","INTERRUPTION":"interrupted_response_basis","REENTRY":"reentry_basis"}[kind]:{"actual_source":"own-history"}}
    q={"actor":"a","as_of_clock":9,"operation":op,"project_id":None,
       "grounds_status":"ACQUIRED_RECEIVED_COURSE_CONTINUATION","received_course_continuation":basis,
       "world_request":{"operation":op,"addressed_party_ref":None,"material_object_ref":obj},
       "option_id":stable_id("received_course_practical_option",basis)}
    current={"kind":"HISTORICALLY_ACQUIRED_INTERRUPTED_COURSE_CURRENT" if kind=="INTERRUPTION" else "HISTORICALLY_ACQUIRED_RECEIVED_COURSE_CURRENT",
             "expectation_ref":"own","operation":op,"option_ref":q["option_id"],"possible_not_necessary_action":True}
    return {"actor":{"id":"a"},"accessible":{"actor":"a","world_clock":9,"location":"home"},
            "situated":{"actor":"a","clock":9,"currents":[current],"candidate_actions":[{"action":op,"practical_alternatives":[deepcopy(q)]}]},
            "options":[{"action":op,"practical_alternatives":[deepcopy(q)]}],"practical_options":[q]}

class ReceivedCourse(unittest.TestCase):
    def test_current_and_checkpoint_identity(self):
        from types import SimpleNamespace
        for kind,op in (("ORDINARY","WAIT"),("ORDINARY","TURN_OBJECT"),("INTERRUPTION","TURN_OBJECT"),("REENTRY","TURN_OBJECT")):
            p=specimen(kind,op);row=p["practical_options"][0];m=received_course_selector(row)
            policy={"actions":[{"action":op,"received_course_match":m},{"action":"WAIT"}]};policy_check(policy)
            expected={"task":"actor_attempt","practical_option_id":row["option_id"]}
            ix={"selection":{"roster":"practical_options","index":0}}
            self.assertEqual(ConditionalPolicy({"a":policy}).propose("actor_attempt",p),expected)
            self.assertEqual(expand_actor_attempt_selection(p,{"task":"actor_attempt",**ix}),expected)
            live=expand_live_principal_selection({"principal":"a","principal_packet":p,"peer_tips":{}},{"principal_selection":ix,"principal_policy":{}})
            self.assertEqual(live["policies"]["a"]["actions"],policy["actions"][:1])
            for cut in ("requesting","clock","current","nested","duplicate","foreign","wrong_kind","wrong_source"):
                bad=deepcopy(p);mm=deepcopy(m)
                if cut=="requesting":bad["requesting_actor"]="b"
                elif cut=="clock":bad["accessible"]["world_clock"]+=1
                elif cut=="current":bad["situated"]["currents"]=[]
                elif cut=="nested":bad["options"][0]["practical_alternatives"]=[]
                elif cut=="duplicate":bad["practical_options"].append(deepcopy(row))
                elif cut=="foreign":bad["actor"]["id"]="b"
                elif cut=="wrong_kind":mm["course_kind"]="ORDINARY" if kind!="ORDINARY" else "REENTRY"
                else:mm["expectation_ref"]="other"
                self.assertEqual(current_received_course_options(bad,"a",op,mm),[],cut)
            rows=[{"id":"own","actor":"a","acquisition":"PREPROJECT_RECEIVED_INTERRUPTION_RESPONSE" if kind=="INTERRUPTION" else "PREPROJECT_RECEIVED_ACTION_EFFECT_COURSE"}]
            owner=SimpleNamespace(rt=SimpleNamespace(ledger=SimpleNamespace(actor=lambda aid:(None,{"expectations":rows}))))
            req={"context":{"actor_contexts":{"a":{"exact_analytic_domain_index":{"expectations":{"digest":digest(rows),"count":1}}}}}}
            res={"prospective":[{"circumstances":{"policies":{"a":policy}}}]}
            self.assertEqual(bind_checkpoint_expectation_sources(req,res,owner),1)
            rows[0]["acquisition"]="UNRELATED"
            req["context"]["actor_contexts"]["a"]["exact_analytic_domain_index"]["expectations"]["digest"]=digest(rows)
            with self.assertRaisesRegex(ValueError,"GEN_CHECKPOINT_RECEIVED_COURSE_NOT_ISSUED"):
                bind_checkpoint_expectation_sources(req,res,owner)
    def test_actual_owner_continuation_and_reentry(self):
        try:
            import hb187_interruption as interruption
            import hb188_reentry as reentry
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_R2G")=="1":raise
            self.skipTest("exact R2g owner required; mandatory named overlay")
        original=CallbackLLMProvider.propose;outer=self;seen=[];formations=[]
        def compile(provider,task,p):
            native=original(provider,task,p)
            if task=="development" and native.get("candidates"):
                field="historically_possible_received_course_anticipations";offers=p.get(field,[])
                cs=native["candidates"]
                if all(c in offers for c in cs):
                    decisions=[{"offer":field,"index":offers.index(c),"construct":"EXACT","augment":{}} for c in cs]
                    actual=expand_development_decisions(p,{"task":task,"decisions":decisions})
                    outer.assertEqual(actual,native);formations.extend(cs);return actual
            if task!="actor_attempt" or not native.get("practical_option_id"):return native
            ix=next((i for i,q in enumerate(p["practical_options"]) if q["option_id"]==native["practical_option_id"]),None)
            if ix is None:return native
            row=p["practical_options"][ix]
            if row.get("grounds_status")!="ACQUIRED_RECEIVED_COURSE_CONTINUATION":return native
            m=received_course_selector(row);outer.assertIsNotNone(m)
            select={"selection":{"roster":"practical_options","index":ix}}
            outer.assertEqual(expand_actor_attempt_selection(p,{"task":task,**select}),native)
            lowered=expand_live_principal_selection({"principal":p["actor"]["id"],"principal_packet":p,"peer_tips":{}},
                {"principal_selection":select,"principal_policy":{}})
            compiled=ConditionalPolicy(lowered["policies"]).propose(task,p)
            outer.assertEqual(compiled,native);seen.append(m["course_kind"]);return compiled
        with patch.object(CallbackLLMProvider,"propose",compile):
            a=interruption.arm("answer");b=reentry.arm("renewed")
        self.assertTrue(a["continued"] and b["further_use"])
        self.assertEqual(set(seen),{"ORDINARY","INTERRUPTION","REENTRY"})
        self.assertTrue(any("interrupted_response_basis" in c for c in formations))
        print("IE_R2G_NATIVE_COURSE",seen,"formation_count",len(formations),flush=True)
