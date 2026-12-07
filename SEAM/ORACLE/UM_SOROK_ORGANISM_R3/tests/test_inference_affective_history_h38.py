"""Exact H38 owner-offer lowering, not a new formation or memory owner."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from um_sorok_organism.inference_handoffs import (
    expand_actor_attempt_selection, expand_development_decisions)
from um_sorok_organism.types import copy


def indexed(field,index,construct,augment):
    return {"offer":field,"index":index,"construct":construct,"augment":augment}


class AffectiveHistoryHandoffs(unittest.TestCase):
    def test_pair_and_motif_lowering_refusals(self):
        p={"private_comparison_options":[{"rehearsal_id":"a"},{"rehearsal_id":"b"}]}
        r={"task":"actor_attempt","selection":{"roster":"private_comparison_options","index":0,
            "companion_index":1},"private_rehearsal_content":"Two lived scenes."}
        self.assertEqual(expand_actor_attempt_selection(p,r),{"task":"actor_attempt","action":"WAIT",
            "private_rehearsal_id":"a","private_rehearsal_companion_id":"b",
            "private_rehearsal_content":"Two lived scenes."})
        for value in (True,-1,0,2):
            bad=copy(r);bad["selection"]["companion_index"]=value
            with self.assertRaises(ValueError):expand_actor_attempt_selection(p,bad)
        field="historically_possible_affective_motifs"
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"ex","location":"home","clock":8,
            "perceived_cues":[{"id":"sign"}]},"evidence_path":{"event":"ev"},"actual_private_rehearsal_analyst_only":
            {"id":"comp","actor":"a","experience_ref":"ex","event_ref":"ev","clock":8,"location":"home","comparison_sources":[{},{}]}}
        b={"actor":"a","experience_ref":"ex","event_ref":"ev","location":"home","clock":8}
        p[field]=[{"kind":"ACQUIRE_RELATIONAL_MOTIF","basis_ref":"origin",
                   "basis":{**b,"source_forms":["feeling","skill"],"mediated_action":"ORIENT","received_sign_ref":"sign",
                            "not_conscious_reason_or_permission":True}},
                  {"kind":"REORGANIZE_RELATIONAL_MOTIF","basis_ref":"revision",
                   "basis":{**b,"motif_ref":"motif","comparison_ref":"comp","not_self_known_motive_or_permission":True,
                            "previous_effect":{"relation":"INHIBITS","polarity":"WITHHOLD"}}}]
        aug={"new_relation":"SUPPORTS","new_polarity":"APPROACH"}
        initial={"relation":"SUPPORTS","polarity":"APPROACH"}
        c0=indexed(field,0,"AFFECTIVE_MOTIF",initial)
        c1=indexed(field,1,"AFFECTIVE_MOTIF_REVISION",aug)
        out=expand_development_decisions(p,{"task":"development","decisions":[c0,c1]})["candidates"]
        self.assertEqual(out[0]["motif"]["source_forms"],["feeling","skill"])
        self.assertEqual(out[1],{"kind":"REORGANIZE_RELATIONAL_MOTIF","motif_id":"motif",
            "affective_motif_revision_basis_ref":"revision",**aug})
        for bad in (indexed(field,0,"AFFECTIVE_MOTIF_REVISION",aug),
                    indexed(field,1,"AFFECTIVE_MOTIF",aug),
                    indexed(field,0,"AFFECTIVE_MOTIF",{**initial,"basis_ref":"foreign"})):
            with self.assertRaises(ValueError):
                expand_development_decisions(p,{"task":"development","decisions":[bad]})
        bad=copy(p);bad[field][0]["basis"]["actor"]="other"
        with self.assertRaises(ValueError):
            expand_development_decisions(bad,{"task":"development","decisions":[c0]})
        bad=copy(p);bad["actual_private_rehearsal_analyst_only"]["id"]="wrong"
        with self.assertRaises(ValueError):
            expand_development_decisions(bad,{"task":"development","decisions":[c1]})

    def test_conditional_comparison_and_attention_refusals(self):
        from modern_generation_port_r28 import ConditionalPolicy,policy_check,ATTENTION_POLICY_POOLS
        p={"actor":{"id":"a"},"options":[{"action":"WAIT"},{"action":"ORIENT"}],
           "requesting_actor":None,
           "private_comparison_options":[
               {"actor":"a","rehearsal_id":"1","memory_ref":"m1","memory_event_ref":"e1",
                "lived_affect_object":{"form_ref":"f1"}},
               {"actor":"a","rehearsal_id":"2","memory_ref":"m2","memory_event_ref":"e2"}]}
        comparison={"primary":{"object_kind":"LIVED_AFFECT","object_ref":"f1"},
                    "companion":{"object_kind":"MEMORY","memory_ref":"m2"},
                    "meaning":"An acquired feeling beside a distinct memory."}
        policy={"private_comparison":comparison,"actions":[{"action":"WAIT"}]}
        policy_check(policy)
        def run(p,policy=policy):
            return ConditionalPolicy({"a":policy}).propose("actor_attempt",p)
        self.assertEqual(run(p),{"task":"actor_attempt","action":"WAIT","private_rehearsal_id":"1",
                        "private_rehearsal_companion_id":"2","private_rehearsal_content":comparison["meaning"]})
        for change in ("same_origin","foreign","ambiguous","requested","unavailable"):
            bad=copy(p)
            if change=="same_origin":bad["private_comparison_options"][1]["memory_event_ref"]="e1"
            if change=="foreign":bad["private_comparison_options"][0]["actor"]="other"
            if change=="ambiguous":bad["private_comparison_options"].append({**bad["private_comparison_options"][0],"rehearsal_id":"3"})
            if change=="requested":bad["requesting_actor"]="other"
            if change=="unavailable":bad["private_comparison_options"]=[]
            self.assertEqual(run(bad),{"task":"actor_attempt","action":"WAIT"})
        for pool,(native,fields) in ATTENTION_POLICY_POOLS.items():
            field=sorted(fields)[0];rule={"action":"ORIENT","pool":pool,"option_match":{field:"match"}}
            q={"actor":"a","operation":"ORIENT","attention_id":"id",field:"match"}
            policy={"actions":[rule,{"action":"WAIT"}]};policy_check(policy)
            local={**p,pool:[q]}
            self.assertEqual(run(local,policy),{"task":"actor_attempt","action":"ORIENT",native:"id"})
            for invalid in ([q,{**q,"attention_id":"id2"}],[{**q,"actor":"other"}],[]):
                self.assertEqual(run({**local,pool:invalid},policy),{"task":"actor_attempt","action":"WAIT"})
            self.assertEqual(run({**local,"requesting_actor":"other"},policy),{"task":"actor_attempt","action":"WAIT"})
            with self.assertRaises(ValueError):policy_check({"actions":[{**rule,"project_id":"invented"}]})
        with self.assertRaises(ValueError):policy_check({"private_comparison":comparison,"private_rehearsal":{}})

    def test_actual_h38_two_person_life_courses(self):
        try:
            import h38_ag20_probe as probe
        except ImportError:
            if os.environ.get("R21_REQUIRE_H38")=="1":raise
            self.skipTest("Exact H38 owner checkout required")
        original=probe.CallbackLLMProvider
        seen={"comparison":0,"conditional_comparison":0,"conditional_attention":0,"affect":0,"acquisition":0,"revision":0,"forged":0}
        def factory(callback):
            def wrapped(task,p):
                native=callback(task,p)
                if task=="actor_attempt" and "private_rehearsal_companion_id" in native:
                    rows=p["private_comparison_options"]
                    primary,companion=[next(i for i,q in enumerate(rows) if q["rehearsal_id"]==native[k])
                        for k in ("private_rehearsal_id","private_rehearsal_companion_id")]
                    r={k:v for k,v in native.items() if k not in ("private_rehearsal_id","private_rehearsal_companion_id")}
                    r["selection"]={"roster":"private_comparison_options","index":primary,
                                    "companion_index":companion}
                    lowered=expand_actor_attempt_selection(p,r)
                    self.assertEqual(lowered,native);seen["comparison"]+=1
                    from modern_generation_port_r28 import ConditionalPolicy,policy_check,COMPARISON_OBJECTS
                    def match(q):
                        for kind,(field,key) in COMPARISON_OBJECTS.items():
                            if q.get(field) is not None:
                                obj=q[field] if key is None else q[field][key]
                                return {"object_kind":kind,"object_ref":obj,"memory_ref":q["memory_ref"]}
                        return {"object_kind":"MEMORY","memory_ref":q["memory_ref"]}
                    policy={"private_comparison":{"primary":match(rows[primary]),"companion":match(rows[companion]),
                        "meaning":native["private_rehearsal_content"]}}
                    policy_check(policy)
                    actual=ConditionalPolicy({p["actor"]["id"]:policy}).propose(task,p)
                    self.assertEqual(actual,native);seen["conditional_comparison"]+=1
                    return actual
                if task=="actor_attempt" and "focal_encounter_id" in native:
                    from modern_generation_port_r28 import ConditionalPolicy,policy_check
                    q=next(q for q in p["focal_encounter_options"] if q["attention_id"]==native["focal_encounter_id"])
                    policy={"actions":[{"action":"ORIENT","pool":"focal_encounter_options",
                        "option_match":{"counterpart_ref":q["counterpart_ref"],"encounter_kind":q["encounter_kind"]}}]}
                    policy_check(policy)
                    actual=ConditionalPolicy({p["actor"]["id"]:policy}).propose(task,p)
                    self.assertEqual(actual,native);seen["conditional_attention"]+=1
                    return actual
                if task!="development":return native
                decisions=[]
                for c in native["candidates"]:
                    if c["kind"]=="ACQUIRE_ACTIVITY_AFFECT" and c["basis"] in p.get("historically_possible_lived_affects",[]):
                        f="historically_possible_lived_affects";i=p[f].index(c["basis"])
                        decisions.append(indexed(f,i,"LIVED_FORM_AFFECT",
                            {k:c[k] for k in ("affect_name","personal_sense","course_orientation")}))
                        seen["affect"]+=1
                    elif "affective_motif_basis_ref" in c:
                        f="historically_possible_affective_motifs"
                        i=next(i for i,q in enumerate(p[f]) if q["basis_ref"]==c["affective_motif_basis_ref"])
                        effect=c["motif"]["effects"][0]
                        decisions.append(indexed(f,i,"AFFECTIVE_MOTIF",
                            {"relation":effect["relation"],"polarity":effect["polarity"]}))
                        seen["acquisition"]+=1
                    elif "affective_motif_revision_basis_ref" in c:
                        f="historically_possible_affective_motifs"
                        ids=[i for i,q in enumerate(p[f]) if q["basis_ref"]==c["affective_motif_revision_basis_ref"]]
                        if not ids:
                            # Preserve original owner-forgery adverse witness.
                            decisions.append({"candidate":c});seen["forged"]+=1
                            continue
                        decisions.append(indexed(f,ids[0],"AFFECTIVE_MOTIF_REVISION",
                            {k:c[k] for k in ("new_relation","new_polarity")}))
                        seen["revision"]+=1
                    else:decisions.append({"candidate":c})
                lowered=expand_development_decisions(p,{"task":"development","decisions":decisions})
                self.assertEqual(lowered,native)
                return lowered
            return original(wrapped)
        with tempfile.TemporaryDirectory() as d,patch.object(probe,"CallbackLLMProvider",side_effect=factory):
            for child in (False,True):
                for mode in ("twice","abstain","generic","no_comparison"):
                    with self.subTest(child=child,mode=mode):
                        probe.Compound().arm(Path(d)/f"{child}-{mode}",child,mode)
        for key in seen:self.assertGreater(seen[key],0,key)
        print("H38_EXACT_HANDOFF_COUNTS",seen)


if __name__=="__main__":unittest.main()
