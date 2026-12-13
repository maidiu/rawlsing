"""Actual H433 cultural memory alternatives through existing posted-occasion compiler."""
from copy import deepcopy
import os,unittest
from unittest.mock import patch
from types import SimpleNamespace
from modern_generation_port_r28 import (ConditionalPolicy,policy_check,RecursionRefusal,digest,
    current_posted_occasion_options,posted_occasion_selector,bind_checkpoint_singing_memory_sources)
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

class ReceivedSingingMemoryIE(unittest.TestCase):
    def test_actual_independent_cultural_course_exact_memory_selection(self):
        try:
            from test_h429_cultural_meaning_recurrence import CulturalMeaningRecurrence
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_SINGING_MEMORY")=="1":raise
            self.skipTest("exact H433 native producer required")
        seen=[];original=CallbackLLMProvider.propose;outer=self
        def bridge(provider,task,p):
            out=original(provider,task,p)
            if task!="actor_attempt":return out
            hits=[(i,q) for i,q in enumerate(p.get("practical_options",[]))
                if q.get("option_id")==out.get("practical_option_id") and "received_singing_memory_choice" in q]
            if not hits:return out
            outer.assertEqual(len(hits),1)
            i,q=hits[0];aid=p["actor"]["id"]
            def lower(packet,index):
                s={"roster":"practical_options","index":index}
                native=expand_actor_attempt_selection(packet,{"task":"actor_attempt","selection":s})
                policies=expand_live_principal_selection({"principal":aid,"principal_packet":packet,"peer_tips":{}},
                    {"principal_selection":{"selection":s},"principal_policy":{}})["policies"]
                outer.assertEqual(ConditionalPolicy(policies).propose("actor_attempt",packet),native)
                return native,policies
            before=deepcopy(p);native,policies=lower(p,i)
            outer.assertEqual(native,out);outer.assertEqual(p,before)
            m=posted_occasion_selector(q);outer.assertEqual(policies[aid]["actions"],[{"action":"SING","posted_occasion_match":m}])
            generic={k:v for k,v in m.items() if k not in ("received_singing_memory_ref","received_singing_sign_ref")}
            base,=current_posted_occasion_options(p,aid,"SING",generic)
            bi=next(j for j,v in enumerate(p["practical_options"]) if v==base)
            outer.assertNotEqual(lower(p,bi)[0],native)
            outer.assertEqual(base["world_request"],q["world_request"])
            for cut in ("foreign","stale","missing_nested","missing_base","missing_coactor","duplicate"):
                bad=deepcopy(p)
                if cut=="foreign":bad["accessible"]["actor"]="foreign"
                elif cut=="stale":bad["accessible"]["world_clock"]+=1
                elif cut=="missing_nested":
                    for op in bad["options"]:
                        op["practical_alternatives"]=[v for v in op.get("practical_alternatives",[]) if v.get("option_id")!=q["option_id"]]
                elif cut=="missing_base":bad["practical_options"]=[v for v in bad["practical_options"] if v.get("option_id")!=base["option_id"]]
                elif cut=="missing_coactor":
                    ref=q["received_singing_memory_choice"]["source"]["present_coactor_cue_ref"]
                    bad["accessible"]["cues"]=[v for v in bad["accessible"]["cues"] if v.get("id")!=ref]
                else:bad["practical_options"].append(deepcopy(q))
                outer.assertEqual(current_posted_occasion_options(bad,aid,"SING",m),[],cut)
            wrong=deepcopy(m);wrong["received_singing_sign_ref"]="absent"
            outer.assertEqual(current_posted_occasion_options(p,aid,"SING",wrong),[])
            pol=ConditionalPolicy({aid:{"actions":[{"action":"SING","posted_occasion_match":wrong}]}})
            def fallback(task,packet):
                outer.assertFalse(any("received_singing_memory_choice" in v for v in packet["practical_options"]))
                outer.assertIn(base,packet["practical_options"])
                return {"task":task,"action":"WAIT"}
            with patch.object(pol.local,"propose",side_effect=fallback):
                outer.assertEqual(pol.propose("actor_attempt",p),{"task":"actor_attempt","action":"WAIT"})
            broken=deepcopy(m);broken.pop("received_singing_sign_ref")
            with outer.assertRaises(RecursionRefusal):policy_check({"actions":[{"action":"SING","posted_occasion_match":broken}]})
            if not seen:
                # Compare the predecessor with the same actual native packet.
                # The bank is local to each roster and the inverse is exact.
                from um_sorok_organism import inference_handoffs as ih
                fields={"personally_received_singing_contexts","occasion_terms","prior_own_lived_occasion_refs"}
                with patch.object(ih,"_SITUATED_SHARED_FIELDS",ih._SITUATED_SHARED_FIELDS-fields):
                    old,old_banks,old_count=ih.compile_live_situated_rosters(p)
                    outer.assertEqual(ih.expand_live_situated_rosters(old,old_banks),p)
                new,new_banks,new_count=ih.compile_live_situated_rosters(p)
                outer.assertEqual(ih.expand_live_situated_rosters(new,new_banks),p)
                outer.assertEqual(p,before)
                old_bytes=len(ih.canonical({"packet":old,"banks":old_banks}).encode("utf-8"))
                new_bytes=len(ih.canonical({"packet":new,"banks":new_banks}).encode("utf-8"))
                outer.assertGreater(new_count,old_count)
                outer.assertLess(new_bytes,old_bytes)
                outer.assertTrue(any(e["field"] in fields for bank in new_banks.values() for e in bank))
                print("IE_CULTURAL_ROSTER_BYTES",old_bytes,new_bytes,old_count,new_count)
            seen.append(True)
            return native
        with patch.object(CallbackLLMProvider,"propose",bridge):
            CulturalMeaningRecurrence().test_same_received_act_and_current_opportunity_distinct_meaning_and_choice()
        self.assertTrue(seen)

    def test_checkpoint_named_source_must_already_exist(self):
        try:from um_sorok_organism.reflective_regulation import received_event_memory_standing
        except ImportError:self.skipTest("native received-event memory owner required")
        actor={"id":"b","memories":[{"id":"m","received_event_memory":{"actor":"b","sign_ref":"s","sign_kind":"performed_sing"}}]}
        owner=SimpleNamespace(rt=SimpleNamespace(ledger=SimpleNamespace(actor=lambda aid:(0,actor))))
        request={"context":{"actor_contexts":{"b":{"exact_analytic_domain_index":{"memories":{"count":1,"digest":digest(actor["memories"])}}}}}}
        m={"occasion_notice_ref":"poster","occasion_basis":"OWN_INSPECTED_PUBLIC_TERMS","received_singing_memory_ref":"m","received_singing_sign_ref":"s"}
        resp={"prospective":[{"circumstances":{"policies":{"b":{"actions":[{"action":"SING","posted_occasion_match":m}]}}}}]}
        # Standing reader mocked only in this structural issuance test.
        with patch("um_sorok_organism.reflective_regulation.received_event_memory_standing",return_value=True):
            self.assertEqual(bind_checkpoint_singing_memory_sources(request,resp,owner),1)
            m["received_singing_sign_ref"]="forged"
            with self.assertRaisesRegex(RecursionRefusal,"GEN_CHECKPOINT_SINGING_MEMORY_NOT_ISSUED"):bind_checkpoint_singing_memory_sources(request,resp,owner)
            m["received_singing_sign_ref"]="s"
            request["context"]["actor_contexts"]["b"]["exact_analytic_domain_index"]["memories"]["digest"]="wrong"
            with self.assertRaisesRegex(RecursionRefusal,"GEN_CHECKPOINT_SINGING_MEMORY_DOMAIN_MOVED"):bind_checkpoint_singing_memory_sources(request,resp,owner)
