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
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from neighbor_runtime import NeighborEncounter
        from copy import deepcopy
        import test_neighbor_material_support_r17 as inherited
        import mii
        from collections import Counter

        # Attributed specialist copy of exact owner R26 method at 388e075e,
        # one phase correction only. Original owner court remains untouched.
        # Failed run 47751909470 / job 146406459389 preserved.
        class UndertakingAbsentPhase(PrivateReceptionR26):
            def test_identical_human_undertaking_differential_private_afterlife(self):
                outcomes={}
                for attend in (True,False):
                    with self.subTest(attend=attend):
                        name='private'+str(attend)
                        rt,n,db=inherited.MaterialSupportR17.build(self,name)
                        stage='attend'
                        receipts=[]; rehearsals=[]
                        def policy(task,packet):
                            if task=='expression':
                                self.assertNotIn('undertaking_attention_receipt',packet['actor_accessible'])
                                return {'task':task,'surface':'An ordinary interval.'}
                            if task=='actor_attempt':
                                if stage=='attend':
                                    rows=packet['undertaking_attention_options']
                                    self.assertEqual(len(rows),1)
                                    self.assertEqual(rows[0]['source_kind'],'HUMAN_AUTHORED_NEIGHBOR')
                                    self.assertEqual(rows[0]['counterpart_ref'],'visitor')
                                    self.assertNotIn('status',rows[0])
                                    if attend:
                                        return {'task':task,'action':'ORIENT',
                                            'undertaking_attention_id':rows[0]['attention_id']}
                                    return {'task':task,'action':'ORIENT'}
                                if stage=='rehearse':
                                    rows=[x for x in packet['private_rehearsal_options']
                                          if x.get('undertaking_attention')]
                                    self.assertEqual(len(rows),int(attend))
                                    if rows:return {'task':task,'action':'WAIT',
                                        'private_rehearsal_id':rows[0]['rehearsal_id'],
                                        'private_rehearsal_content':'Perhaps I can rest without waiting.'}
                                if stage=='trial':
                                    rows=[x for x in packet['possible_end_trials']
                                          if x.get('private_rehearsal_ref')]
                                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                                return {'task':task,'action':'WAIT'}
                            if task=='development':
                                rec=packet.get('actual_undertaking_attention_analyst_only')
                                if rec:
                                    receipts.append(deepcopy(rec))
                                    return {'task':task,'candidates':[{'kind':'MEMORY',
                                        'undertaking_attention_ref':rec['attention_id'],
                                        'cue_terms':['future_offer'],
                                        'content':'The visitor undertook to offer food later.'}]}
                                rec=packet.get('actual_private_rehearsal_analyst_only')
                                if rec:
                                    rehearsals.append(deepcopy(rec))
                                    return {'task':task,'candidates':[{'kind':'NOTICE_PRIVATE_POSSIBLE_END',
                                        'rehearsal_ref':rec['id'],'possible_object':'rest without awaiting an offer',
                                        'possible_means':['REST']}]}
                                return {'task':task,'candidates':[]}
                            raise AssertionError(task)
                        service=ValidatingSemanticService(CallbackLLMProvider(policy))
                        rt.semantic=service
                        due=rt.ledger.world(name)[1]['clock']+6
                        initial=deepcopy(rt.ledger.actor('worker')[1])
                        promise=n.contribute('pledge','PLEDGE_OFFER',target_actor_ref='worker',due_clock=due)
                        self.assertEqual(promise['status'],'PERFORMED')
                        self.assertEqual(rt.ledger.actor('worker')[1],initial)
                        beat=n.continue_independent_life_during_visit(profile=n.new_private_profile())
                        self.assertEqual(beat['status'],'INDEPENDENT_ACTOR_WORLD_EVENT_COMMITTED')
                        actor=rt.ledger.actor('worker')[1]
                        self.assertEqual(len(receipts),int(attend))
                        self.assertEqual(len(actor['memories']),int(attend))
                        if attend:
                            rec=receipts[0]
                            self.assertEqual(rec['source_event_ref'],promise['event_ref'])
                            self.assertEqual(rec['commitment_ref'],promise['human_offer_commitment_ref'])
                            self.assertEqual(actor['memories'][0]['undertaking_attention'],rec)
                        self.assertNotIn('undertaking_attention',str(beat['visitor_surface']))
                        self.assertNotIn('The visitor undertook',str(beat['visitor_surface']))
                        self.assertEqual(n.own_food_commitments()[0]['status'],'PENDING')
                        dep=n.contribute('departure','LEAVE')
                        rt.close()
                        cold=ConstitutiveRuntime(db,world_id=name,semantic=service)
                        self.addCleanup(cold.close)
                        nn=NeighborEncounter(cold,'visitor',mii_module=mii)
                        # H40 may independently select a real actor beat while absent.
                        # The original R26 fixture incorrectly retains stage='attend'.
                        stage='absent'
                        nn.continue_absent_life_until(dep['event_ref'],due,max_segments=12)
                        self.assertEqual(nn.own_food_commitments()[0]['status'],'WINDOW_ELAPSED_WITHOUT_AUTHORED_OFFER')
                        self.assertEqual(cold.ledger.actor('worker')[1]['memories'],actor['memories'])
                        stage='rehearse'
                        nn.independent_actor_beat('worker')
                        self.assertEqual(len(rehearsals),int(attend))
                        own=cold.ledger.actor('worker')[1]
                        self.assertEqual(len(own['possible_ends']),int(attend))
                        if attend:
                            self.assertEqual(own['possible_ends'][0]['private_undertaking_attention'],receipts[0])
                        stage='trial'
                        outcomes[attend]=nn.independent_actor_beat('worker')['attempt']
                        world=cold.ledger.world(name)[1]
                        self.assertEqual(world['neighbor_user_events'][-1]['event_ref'],dep['event_ref'])
                        self.assertEqual(world['holdings']['visitor']['food'],2)
                        self.assertEqual(world['material_feeding_events'],[])
                        nn.contribute('return','MOVE',destination='workshop')
                        surface=nn.private_surface(nn.new_private_profile())
                        self.assertNotIn('private_rehearsal',str(surface))
                        self.assertNotIn('rest without awaiting',str(surface))
                        self.assertTrue(cold.verify()['valid'])
                self.assertEqual(outcomes,{True:'REST',False:'WAIT'})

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
            UndertakingAbsentPhase("test_identical_human_undertaking_differential_private_afterlife"),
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
