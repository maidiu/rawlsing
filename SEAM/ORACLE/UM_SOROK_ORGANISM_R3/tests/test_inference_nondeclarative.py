"""H44 actual preverbal and later private activity, existing selection owner."""
import os,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from collections import Counter
from um_sorok_organism.types import copy,digest
from um_sorok_organism.inference_handoffs import expand_development_decisions,expand_actor_attempt_selection,expand_live_principal_selection
from modern_generation_port_r28 import ConditionalPolicy,policy_check


class NondeclarativeSelectionCourt(unittest.TestCase):
    def test_actual_unique_source_selectors(self):
        def row(ident,event,form):
            return {"actor":"a","rehearsal_id":ident,"as_of_clock":8,"location":"home",
                    "carrier_operation":"WAIT","not_current_perception_or_inner_speech":True,
                    "source":{"actor":"a","event_ref":event,"form_ref":form,"clock":3}}
        p={"actor":{"id":"a"},"requesting_actor":None,"options":[{"action":"WAIT"}],
            "nondeclarative_representation_options":[row("x","one","affect"),row("y","two","form")],
            "mature_nondeclarative_companion_options":[{"actor":"a","as_of_clock":8,"location":"home",
                "companion_id":"z","form_ref":"later","later_memory_not_early_trace_recollection":True,
                "memory_option":{"actor":"a","memory_ref":"m","memory_event_ref":"three"}}]}
        r={"primary":{"form_ref":"affect"},"companion":{"form_ref":"form"}}
        def run(p,r=r):
            pol={"nondeclarative_representation":r,"actions":[{"action":"WAIT"}]};policy_check(pol)
            return ConditionalPolicy({"a":pol}).propose("actor_attempt",p)
        self.assertEqual(run(p),{"task":"actor_attempt","action":"WAIT","nondeclarative_rehearsal_id":"x","nondeclarative_companion_id":"y"})
        mixed={"primary":{"form_ref":"affect"},"mature_companion":{"form_ref":"later"}}
        self.assertEqual(run(p,mixed),{"task":"actor_attempt","action":"WAIT","nondeclarative_rehearsal_id":"x","mature_nondeclarative_companion_id":"z"})
        for kind in ("same","foreign","duplicate","absent","requested"):
            bad=copy(p)
            if kind=="same":bad["nondeclarative_representation_options"][1]["source"]["event_ref"]="one"
            if kind=="foreign":bad["nondeclarative_representation_options"][0]["actor"]="b"
            if kind=="duplicate":bad["nondeclarative_representation_options"]*=2
            if kind=="absent":bad["nondeclarative_representation_options"]=[]
            if kind=="requested":bad["requesting_actor"]="b"
            self.assertEqual(run(bad),{"task":"actor_attempt","action":"WAIT"})
        bad=copy(p);bad["mature_nondeclarative_companion_options"]=[]
        self.assertEqual(run(bad,mixed),{"task":"actor_attempt","action":"WAIT"})
        with self.assertRaises(ValueError):run(p,{**mixed,"companion":{"form_ref":"form"}})
        with self.assertRaises(ValueError):run(p,{**r,"meaning":"invented words"})

    def test_private_representation_motif_and_memory(self):
        a="a";event="now";site="home";ex="e";clock=9
        rec={"actor":a,"event_ref":event,"experience_ref":ex,"location":site,"clock":clock,"id":"actual",
             "private_activity_not_new_world_event":True,"no_inner_speech_or_verified_memory":True,
             "representation_sources":[{"actor":a,"source":{"actor":a,"event_ref":"one","form_ref":"affect","source_kind":"TYPED_AFFECT"}},
                                       {"actor":a,"source":{"actor":a,"event_ref":"two","form_ref":"form","source_kind":"ACQUIRED_FORM"}}]}
        field="historically_possible_affective_motifs"
        basis={"actor":a,"event_ref":event,"experience_ref":ex,"location":site,"clock":clock,
               "source_kind":"NONDECLARATIVE_REPRESENTATION","representation_ref":"actual","representation_digest":digest(rec),
               "source_forms":["affect","form"],"mediated_action":"INSPECT","not_conscious_reason_or_permission":True}
        p={"actor":{"id":a},"experience":{"actor":a,"ref":ex,"location":site,"clock":clock,
            "own_action":"WAIT","status":"PERFORMED","participated":True,"perceived_cues":[]},
            "evidence_path":{"event":event},"actual_private_rehearsal_analyst_only":rec,
            field:[{"kind":"ACQUIRE_RELATIONAL_MOTIF","basis_ref":"issued","basis":basis}]}
        items=[{"offer":field,"index":0,"construct":"AFFECTIVE_MOTIF","augment":{"relation":"SUPPORTS","polarity":"APPROACH"}},
               {"offer":field,"index":0,"construct":"PRIVATE_MOTIF_MEMORY","augment":{"content":"The earlier private activity."}}]
        def lower(p):return expand_development_decisions(p,{"task":"development","decisions":items})["candidates"]
        c,m=lower(p)
        self.assertEqual(c["motif"]["source_forms"],["affect","form"])
        self.assertEqual(m,{"kind":"MEMORY","content":"The earlier private activity.","cue_terms":[],"private_motif_memory_basis_ref":"issued"})
        for change in ("no_rec","forged_digest","wrong_refs","not_performed","same_origin"):
            bad=copy(p)
            if change=="no_rec":bad.pop("actual_private_rehearsal_analyst_only")
            if change=="forged_digest":bad[field][0]["basis"]["representation_digest"]="wrong"
            if change=="wrong_refs":bad[field][0]["basis"]["source_forms"].reverse()
            if change=="not_performed":bad["experience"]["status"]="BLOCKED"
            if change=="same_origin":
                r=bad["actual_private_rehearsal_analyst_only"];r["representation_sources"][1]["source"]["event_ref"]="one"
                bad[field][0]["basis"]["representation_digest"]=digest(r)
            with self.assertRaises(ValueError):lower(bad)
        pol={"formation":{"base":"NONE","rules":[{"offer":field,"construct":i["construct"],"augment":i["augment"]} for i in items]}}
        policy_check(pol);self.assertEqual(ConditionalPolicy({a:pol}).propose("development",p)["candidates"],[c,m])

    def test_actual_h44_whole_life(self):
        try:
            import h44_ag24_life_probe as owner
        except ImportError:
            if os.getenv("IE_REQUIRE_MATERIAL")=="1":raise
            self.skipTest("Exact H44 owner checkout required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        from um_sorok_organism.runtime import ConstitutiveRuntime
        original=CallbackLLMProvider.propose;original_step=ConstitutiveRuntime.step;counts=Counter()
        injected={"armed":False,"sent":False}
        def bridge(self_provider,task,p):
            native=original(self_provider,task,p)
            if task=="development":
                field="historically_possible_affective_motifs";rows=p.get(field,[]);items=[]
                for c in native["candidates"]:
                    ref=c.get("affective_motif_basis_ref") or c.get("private_motif_memory_basis_ref")
                    ids=[i for i,q in enumerate(rows) if q.get("basis_ref")==ref
                         and q.get("basis",{}).get("source_kind")=="NONDECLARATIVE_REPRESENTATION"] if ref else []
                    if len(ids)!=1:
                        items.append({"candidate":c});continue
                    if c.get("kind")=="ACQUIRE_RELATIONAL_MOTIF":
                        kind="AFFECTIVE_MOTIF";v={k:c["motif"]["effects"][0][k] for k in ("relation","polarity")}
                    elif c.get("kind")=="MEMORY":
                        kind="PRIVATE_MOTIF_MEMORY";v={"content":c["content"]}
                    else:items.append({"candidate":c});continue
                    items.append({"offer":field,"index":ids[0],"construct":kind,"augment":v});counts[kind]+=1
                out=expand_development_decisions(p,{"task":task,"decisions":items})
                self.assertEqual(out,native);return out
            if task!="actor_attempt" or "nondeclarative_rehearsal_id" not in native:return native
            rows=p["nondeclarative_representation_options"]
            # The inherited H44 fixture actually exercises a forged memory
            # basis, but never arms ctl["forge"] for the selection branch.
            # Exercise the real native selection refusal once at the first
            # actual valid private occasion, not merely a fabricated packet.
            if injected["armed"] and not injected["sent"]:
                injected["sent"]=True
                return {**native,"nondeclarative_rehearsal_id":"IE_UNISSUED_PRIVATE_SELECTION"}
            def selector(ident):
                matches=[q for q in rows if q["rehearsal_id"]==ident]
                if len(matches)!=1:return None
                return {k:matches[0]["source"][k] for k in ("trace_ref","form_ref","event_ref")}
            primary=selector(native["nondeclarative_rehearsal_id"])
            if primary is None:counts["native_forgery"]+=1;return native
            rule={"primary":primary}
            if "nondeclarative_companion_id" in native:
                other=selector(native["nondeclarative_companion_id"])
                if other is None:counts["native_forgery"]+=1;return native
                rule["companion"]=other
            if "mature_nondeclarative_companion_id" in native:
                matches=[q for q in p.get("mature_nondeclarative_companion_options",[])
                         if q["companion_id"]==native["mature_nondeclarative_companion_id"]]
                if len(matches)!=1:counts["native_forgery"]+=1;return native
                q=matches[0];rule["mature_companion"]={"form_ref":q["form_ref"],
                    "memory_event_ref":q["memory_option"]["memory_event_ref"]}
            policy={"nondeclarative_representation":rule};policy_check(policy)
            out=ConditionalPolicy({p["actor"]["id"]:policy}).propose(task,p)
            self.assertEqual(out,native)
            selection={"roster":"nondeclarative_representation_options",
                "index":next(i for i,q in enumerate(rows) if q["rehearsal_id"]==native["nondeclarative_rehearsal_id"])}
            if "nondeclarative_companion_id" in native:
                selection["companion_index"]=next(i for i,q in enumerate(rows) if q["rehearsal_id"]==native["nondeclarative_companion_id"])
            if "mature_nondeclarative_companion_id" in native:
                selection["mature_companion_index"]=next(i for i,q in enumerate(p["mature_nondeclarative_companion_options"])
                    if q["companion_id"]==native["mature_nondeclarative_companion_id"])
            self.assertEqual(expand_actor_attempt_selection(p,{"task":task,"selection":selection}),native)
            req={"principal":p["actor"]["id"],"principal_packet":p,"peer_tips":{}}
            compact={"principal_selection":{"selection":selection},"principal_policy":{"formation":{"base":"NONE","rules":[]}}}
            lowered=expand_live_principal_selection(req,compact)
            self.assertEqual(ConditionalPolicy(lowered["policies"]).propose(task,p),native)
            counts["indexed"]+=1
            counts["mixed" if "mature_companion" in rule else "paired" if "companion" in rule else "single"]+=1
            return out
        def checked_step(rt,*args,**kwargs):
            if counts["native_forgery"] or injected["armed"]:return original_step(rt,*args,**kwargs)
            injected.update(armed=True,sent=False)
            before=(rt.ledger.world(),rt.ledger.actors(),rt.ledger.events())
            try:
                return original_step(rt,*args,**kwargs)
            except ValueError as exc:
                if not injected["sent"]:raise
                self.assertIn("NONDECLARATIVE_UNISSUED_OR_CONFLICTING_SELECTION",str(exc))
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.ledger.events()))
                counts["native_forgery"]+=1
            finally:injected["armed"]=False
            # TEST ONLY: deliberately rejected source never committed; now
            # run the original fixture's valid actual selection at same state.
            return original_step(rt,*args,**kwargs)
        with tempfile.TemporaryDirectory() as d,patch.object(CallbackLLMProvider,"propose",bridge),patch.object(ConstitutiveRuntime,"step",checked_step):
            for mode in ("both","oppose","no_comparison"):
                with self.subTest(mode=mode):owner.WholeLife().arm(Path(d)/mode,mode)
        self.assertGreater(counts["paired"],0);self.assertGreater(counts["mixed"],0)
        self.assertEqual(counts["indexed"],counts["paired"]+counts["mixed"]+counts["single"])
        self.assertGreater(counts["native_forgery"],0)
        self.assertGreater(counts["AFFECTIVE_MOTIF"],0);self.assertGreater(counts["PRIVATE_MOTIF_MEMORY"],0)
        print("NONDECLARATIVE_WHOLE_LIFE",dict(counts),flush=True)

if __name__=="__main__":unittest.main()
