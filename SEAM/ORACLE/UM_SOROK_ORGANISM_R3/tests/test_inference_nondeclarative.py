"""H44 actual preverbal and later private activity, existing selection owner."""
import os,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from collections import Counter
from um_sorok_organism.types import copy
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

    def test_actual_h44_whole_life(self):
        try:
            import h44_ag24_life_probe as owner
        except ImportError:
            if os.getenv("IE_REQUIRE_MATERIAL")=="1":raise
            self.skipTest("Exact H44 owner checkout required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose;counts=Counter()
        def bridge(self_provider,task,p):
            native=original(self_provider,task,p)
            if task!="actor_attempt" or "nondeclarative_rehearsal_id" not in native:return native
            rows=p["nondeclarative_representation_options"]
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
            counts["mixed" if "mature_companion" in rule else "paired" if "companion" in rule else "single"]+=1
            return out
        with tempfile.TemporaryDirectory() as d,patch.object(CallbackLLMProvider,"propose",bridge):
            for mode in ("both","oppose","no_comparison"):
                with self.subTest(mode=mode):owner.WholeLife().arm(Path(d)/mode,mode)
        self.assertGreater(counts["paired"],0);self.assertGreater(counts["mixed"],0)
        self.assertGreater(counts["native_forgery"],0)
        print("NONDECLARATIVE_WHOLE_LIFE",dict(counts),flush=True)

if __name__=="__main__":unittest.main()
