"""SORACLE R3 — whole-source cultural mediation and material sign integrity.

Sourcefree code court, not empirical language science: world-owned artifact,
actual adult speech about that artifact, child audible experience, child own
different inspection, typed acquired conditional reference, later prospective
attention. Neither adult private meanings nor lexical comprehension appear.
"""
import copy
import tempfile
import unittest
from pathlib import Path

from um_sorok_organism.types import (
    adult,newborn,blank_world,AccessibleEncounter)
from um_sorok_organism.constitution import materialize
from um_sorok_organism.cultural_mediation import (
    conserve_personally_heard_reference,possible_cultural_object_inquiry,
    admit_cultural_reference,cultural_object_alternatives,
    choose_culturally_situated_object_inquiry,
    possible_reference_revision,admit_reference_revision)
from um_sorok_organism.development import admit,InvalidDevelopment
from um_sorok_organism.material_investments import retain_personal_object_encounter
from um_sorok_organism.runtime import ConstitutiveRuntime

SEED={"source_ref":"SOURCEFREE_FICTIONAL_PARENT_NOT_PYAT",
      "answers":{"fictional_instrument_field":"fictional_no_source_truth"},
      # Sourcefree parent has already acquired capacity to use SPEAK; no
      # questionnaire answer is assumed to endow the child with language.
      "fictional_seed":{"projects":[{
          "object":"participate in already acquired ordinary speech",
          "means":["SPEAK"],"priority":.2,"cue_terms":["home"]}]}}


def world_with_object():
    w=blank_world()
    w["positions"]={"nadia":"home","father":"home"}
    obj={"id":"artifact:a","kind":"WORKED_MATERIAL_ARTIFACT",
         "location":"home","visible":True,"owner":"father",
         "maker":"father","possessor":"father","condition":.7}
    w["material_objects"][obj["id"]]=obj
    return w


def heard_experience(child,w,event="objective:speech",cue_ref="audible:speech"):
    return {"actor":child["id"],"clock":w["clock"],
            "location":"home","ref":"private:heard:"+cue_ref,
            "own_action":None,"status":"OBSERVED","participated":False,
            "felt_enactment":None,"perceived_cues":[{
                "id":cue_ref,"clock":w["clock"],
                "kind":"performed_speak","source_actor":"father",
                "modality":"auditory","material_object_ref":"artifact:a",
                "actual_spoken_object_demonstration":True,
                "tags":["speak","public_object_reference"]}]}


def inspected_experience(child,w,clock,object_ref="artifact:a"):
    w["clock"]=clock
    return {"actor":child["id"],"clock":clock,"location":"home",
            "ref":"private:inspect:"+str(clock),
            "own_action":"INSPECT","status":"PERFORMED","participated":True,
            "felt_enactment":{"attempted_operation":"INSPECT",
                              "objective_result_not_inferred":True},
            "perceived_cues":[{
                "id":"private:cued_inspect:"+str(clock),
                "kind":"performed_inspect","source_actor":"nadia",
                "modality":"visual","material_object_ref":object_ref,
                "tags":["inspect","material_object"]}]}


def retain_detached_reference_witnesses(actor,heard,inspected,heard_event,inspected_event):
    """Explicit fixture-only receipt rows for the two authored experiences.
    
    The actual joined runtime court below independently supplies these
    receipts through the real owner. These rows are not ledger events.
    """
    retain_personal_object_encounter(actor,inspected,inspected_event)
    for exp,event in ((heard,heard_event),(inspected,inspected_event)):
        actor.setdefault("evidence_paths",[]).append({
            "event":event,"experience_ref":exp["ref"],
            "received_cue_refs":[q["id"] for q in exp["perceived_cues"]]})
    actor.setdefault("lived_genesis_episodes",[]).append({
        "actor":actor["id"],"event_ref":inspected_event,
        "experience_ref":inspected["ref"],
        "personally_perceived_sign_sources":[{"cue_ref":q["id"],
            "kind":q["kind"],"source_actor":q["source_actor"]}
            for q in inspected["perceived_cues"]]})


class SourceSpecificCulture(unittest.TestCase):
    def test_heard_other_then_personally_inspected_object_acquires_only_reference(self):
        n=newborn("nadia","Nadia");w=world_with_object();w["clock"]=1
        heard=heard_experience(n,w)
        self.assertEqual(len(conserve_personally_heard_reference(
            n,heard,"world:speech",w)),1)
        self.assertEqual(n["cultural_reference_practices"],[])
        self.assertEqual(n["body"]["language"],0.0)
        inspect=inspected_experience(n,w,2)
        proposals=possible_cultural_object_inquiry(n,inspect,"world:inspect")
        self.assertEqual(len(proposals),1)
        retain_detached_reference_witnesses(n,heard,inspect,"world:speech","world:inspect")
        effect=admit(n,inspect,"world:inspect",proposals)
        self.assertEqual(effect[0]["status"],
                         "ACQUIRED_SOURCEFREE_SITUATED_REFERENCE_NOT_WORD")
        acquired=n["cultural_reference_practices"]
        self.assertEqual(len(acquired),1)
        self.assertEqual(acquired[0]["source_event_refs"],
                         ["world:speech","world:inspect"])
        self.assertEqual(acquired[0]["status"],
                         "ACQUIRED_SITUATED_PUBLIC_OBJECT_REFERENCE")
        self.assertEqual(n["body"]["language"],0.0)
        self.assertEqual(n["self_model"],{})
        self.assertEqual(n["projects"],[])
        view=materialize(n,w)
        access=AccessibleEncounter(actor="nadia",world_clock=2,
            location="home",cues=[{"id":"visible:a",
                "kind":"material_object_present",
                "material_object_ref":"artifact:a"}],
            affordances=["INSPECT"],access_receipts=[])
        alternatives=cultural_object_alternatives(
            view,access,{"action":"INSPECT"})
        self.assertEqual(len(alternatives),1)
        self.assertEqual(alternatives[0]["world_request"][
            "material_object_ref"],"artifact:a")
        selected=choose_culturally_situated_object_inquiry([{
            "action":"INSPECT","practical_alternatives":alternatives}])
        self.assertEqual(selected["practical_option_id"],
                         alternatives[0]["option_id"])
        self.assertNotIn("lexical_word",str(acquired))

    def test_absent_or_unheard_source_cannot_confer_meaning(self):
        n=newborn("nadia","Nadia");w=world_with_object();w["clock"]=1
        received=heard_experience(n,w)
        w["material_objects"]["artifact:a"]["location"]="workshop"
        self.assertEqual(conserve_personally_heard_reference(
            n,received,"world:speech",w),[])
        self.assertEqual(n["cultural_demonstrations"],[])
        w["material_objects"]["artifact:a"]["location"]="home"
        received["perceived_cues"][0]["source_actor"]="nadia"
        self.assertEqual(conserve_personally_heard_reference(
            n,received,"world:speech",w),[])
        received["perceived_cues"][0]["source_actor"]="father"
        received["perceived_cues"][0]["actual_spoken_object_demonstration"]=False
        self.assertEqual(conserve_personally_heard_reference(
            n,received,"world:speech",w),[])

    def test_unrelated_object_or_single_event_is_not_a_cultural_skill(self):
        n=newborn("nadia","Nadia");w=world_with_object();w["clock"]=1
        seen=heard_experience(n,w)
        conserve_personally_heard_reference(n,seen,"world:speech",w)
        other=inspected_experience(n,w,2,object_ref="artifact:other")
        self.assertEqual(possible_cultural_object_inquiry(
            n,other,"world:inspect_other"),[])
        same=inspected_experience(n,w,1)
        self.assertEqual(possible_cultural_object_inquiry(
            n,same,"world:speech"),[])

    def test_model_forged_speaker_and_object_do_not_enter_actor(self):
        n=newborn("nadia","Nadia");w=world_with_object();w["clock"]=1
        spoken=heard_experience(n,w)
        conserve_personally_heard_reference(n,spoken,"world:speech",w)
        inspected=inspected_experience(n,w,2)
        proposal=possible_cultural_object_inquiry(
            n,inspected,"world:inspected")[0]
        for field,value in [("speaker_ref","invented_person"),
                            ("demonstration_ref","invented_episode"),
                            ("object_ref","artifact:invented"),
                            ("hypothesis","INNATE_FLUENT_LANGUAGE")]:
            bad=dict(proposal);bad[field]=value
            with self.assertRaises(InvalidDevelopment):
                admit(n,inspected,"world:inspected",[bad])
            self.assertEqual(n["cultural_reference_practices"],[])

    def test_later_failed_personal_inquiry_can_suspend_but_not_erase_history(self):
        n=newborn("nadia","Nadia");w=world_with_object();w["clock"]=1
        seen=heard_experience(n,w)
        conserve_personally_heard_reference(n,seen,"world:speech",w)
        own=inspected_experience(n,w,2)
        # Mirror runtime ordering: retain the personally exercised material
        # encounter before admitting the cultural practice. The detached
        # fixture is not itself a ledger-backed world execution.
        retain_detached_reference_witnesses(n,seen,own,"world:speech","world:inspect")
        admit(n,own,"world:inspect",possible_cultural_object_inquiry(
            n,own,"world:inspect"))
        original=copy.deepcopy(n["cultural_reference_practices"][0])
        access=AccessibleEncounter(actor="nadia",world_clock=2,
            location="home",cues=[{"id":"visible:a",
                "kind":"material_object_present",
                "material_object_ref":"artifact:a"}],
            affordances=["INSPECT"],access_receipts=[])
        alternatives=cultural_object_alternatives(
            materialize(n,w),access,{"action":"INSPECT"})
        selected=choose_culturally_situated_object_inquiry([{
            "action":"INSPECT","practical_alternatives":alternatives}])
        self.assertIsNotNone(selected)
        issued=[q for q in alternatives
                if q["option_id"]==selected["practical_option_id"]]
        self.assertEqual(len(issued),1)
        choice=issued[0]
        self.assertEqual(choice["cultural_reference_ref"],original["id"])
        self.assertEqual(choice["as_of_clock"],2)
        failed={"actor":"nadia","clock":3,"ref":"private:failed",
                "location":"home",
                "own_action":"INSPECT","status":"PARTIAL",
                "felt_enactment":{"attempted_operation":"INSPECT",
                                  "objective_result_not_inferred":True},
                "participated":True,"perceived_cues":[],
                "own_practical_selection":{"world_request":{
                    "operation":"INSPECT","material_object_ref":"artifact:a"}}}
        # Preserve the original incomplete fixture as a negative, even when
        # exactly one cultural practice points at the material object.
        before=copy.deepcopy(n)
        self.assertEqual(possible_reference_revision(
            n,failed,"world:lost_object"),[])
        qualified=copy.deepcopy(failed)
        qualified["own_practical_selection"]=copy.deepcopy(choice)
        revisions=possible_reference_revision(
            n,qualified,"world:lost_object")
        self.assertEqual(len(revisions),1)
        self.assertEqual(revisions[0]["practice_ref"],original["id"])
        # Exact choice, temporal identity, and both lived source records
        # are necessary. A same-object or forged proposal must not revise.
        for key,value in [("actor","father"),("as_of_clock",3),
                          ("cultural_reference_ref","invented"),
                          ("option_id","invented")]:
            with self.subTest(forged_selection=key):
                bad=copy.deepcopy(qualified)
                bad["own_practical_selection"][key]=value
                self.assertEqual(possible_reference_revision(
                    n,bad,"world:lost_object"),[])
        for key in ("cultural_demonstrations","object_encounters"):
            with self.subTest(severed_source=key):
                severed=copy.deepcopy(n)
                severed[key]=[]
                self.assertEqual(possible_reference_revision(
                    severed,qualified,"world:lost_object"),[])
        forged=dict(revisions[0],practice_ref="invented")
        with self.assertRaises(InvalidDevelopment):
            admit(n,qualified,"world:lost_object",[forged])
        self.assertEqual(n,before)
        admit(n,qualified,"world:lost_object",revisions)
        row=n["cultural_reference_practices"][0]
        self.assertEqual(row["status"],
                         "SUSPENDED_AFTER_FAILED_OBJECT_INQUIRY")
        self.assertEqual(row["source_event_refs"],
                         ["world:speech","world:inspect"])
        self.assertEqual(len(row["revisions"]),1)
        self.assertEqual(row["revisions"][0]["prior_status"],original["status"])
        self.assertEqual({k:v for k,v in row.items()
                          if k not in ("status","revisions")},
                         {k:v for k,v in original.items()
                          if k not in ("status","revisions")})



class JoinedNadiaWorld(unittest.TestCase):
    def test_father_actual_object_production_speech_nadia_personal_inspection(self):
        with tempfile.TemporaryDirectory() as directory:
            rt=ConstitutiveRuntime(str(Path(directory)/"culture.sqlite"))
            try:
                rt.initialize([
                    ("father","Father",SEED),("mother","Mother",SEED)])
                made=rt.step("father",requested_action="MAKE_OBJECT")
                self.assertEqual(made["status"],"PERFORMED")
                world=rt.ledger.world("w1")[1]
                self.assertEqual(len(world["material_objects"]),1)
                obj=next(iter(world["material_objects"]))
                said=rt.step("father",requested_action="SPEAK",object_ref=obj)
                self.assertEqual(said["status"],"PERFORMED")
                after_speech=rt.snapshot("nadia")
                self.assertEqual(len(after_speech["cultural_demonstrations"]),1)
                self.assertEqual(after_speech["cultural_reference_practices"],[])
                self.assertEqual(after_speech["body"]["language"],0.)
                proposal=rt.situated("nadia")
                inspect=[x for x in proposal["candidate_actions"]
                         if x["action"]=="INSPECT"]
                self.assertEqual(len(inspect),1)
                practice_options=[x for x in inspect[0]["practical_alternatives"]
                    if x.get("grounds_status")==(
                        "UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE")]
                self.assertEqual(len(practice_options),1)
                self.assertEqual(practice_options[0]["world_request"][
                    "material_object_ref"],obj)
                # Unlike a researcher-forced INSPECT, Nadia's subsequent
                # operation is now chosen by HER situated actor policy
                # because she personally heard this speaker/thing relation.
                inspected=rt.step("nadia")
                self.assertEqual(inspected["attempt"],"INSPECT")
                self.assertEqual(inspected["status"],"PERFORMED")
                self.assertEqual(inspected["selection_grade"],
                                 "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE")
                after=rt.snapshot("nadia")
                self.assertEqual(len(after["cultural_reference_practices"]),1)
                self.assertEqual(after["cultural_reference_practices"][0][
                    "object_ref"],obj)
                self.assertEqual(world["material_objects"][obj]["owner"],"father")
                # Actual native history, read-only source cuts. Keep generic
                # physical inquiry and any genuinely independent source.
                from um_sorok_organism.constitution import actor_access,compose
                from dataclasses import asdict
                from um_sorok_organism.cultural_mediation import _reference_ancestry
                actor=rt.ledger.actor("nadia")[1];now=rt.ledger.world()[1]
                record,=actor["cultural_reference_practices"]
                def current(a):
                    view=materialize(a,now);access=actor_access(a,now)
                    actual=asdict(compose(view,access))
                    return [q for o in actual["candidate_actions"]
                            if o["action"]=="INSPECT"
                            for q in o.get("practical_alternatives",[])]
                def acquired(rows):
                    return [q for q in rows if q.get("grounds_status")==
                            "ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE"
                            and q.get("cultural_reference_ref")==record["id"]]
                good=current(actor)
                self.assertTrue(_reference_ancestry(actor,"nadia",record["id"],now["clock"]+1))
                self.assertEqual(len(acquired(good)),1)
                for cut in ("demonstration","investigation","path"):
                    bad=copy.deepcopy(actor)
                    if cut=="demonstration":
                        bad["cultural_demonstrations"]=[d for d in bad["cultural_demonstrations"]
                            if d["id"]!=record["source_demonstration_ref"]]
                    elif cut=="investigation":
                        bad["object_encounters"]=[e for e in bad["object_encounters"]
                            if e.get("perceived_cue_ref")!=record["source_investigation_ref"]]
                    else:
                        bad["evidence_paths"]=[p for p in bad["evidence_paths"]
                            if p.get("event")!=record["source_event_refs"][0]]
                    self.assertIsNone(_reference_ancestry(bad,"nadia",record["id"],now["clock"]+1))
                    options=current(bad)
                    self.assertFalse(acquired(options),cut)
                    self.assertFalse(any(q.get("source_demonstration_ref")==record["source_demonstration_ref"]
                                         for q in options),cut)
                    self.assertTrue(any(q.get("grounds_status")=="EXPLORATORY_OR_UNRESOLVED_PROJECT_END"
                                        for q in options),cut)
                self.assertEqual(rt.ledger.actor("nadia")[1],actor)
                self.assertTrue(rt.verify()["valid"])
            finally:
                rt.close()

    def test_unspoken_artifact_does_not_create_nadia_cultural_references(self):
        with tempfile.TemporaryDirectory() as directory:
            rt=ConstitutiveRuntime(str(Path(directory)/"no_speech.sqlite"))
            try:
                rt.initialize([
                    ("father","Father",SEED),("mother","Mother",SEED)])
                made=rt.step("father",requested_action="MAKE_OBJECT")
                self.assertEqual(made["status"],"PERFORMED")
                obj=next(iter(rt.ledger.world("w1")[1]["material_objects"]))
                rt.step("father",requested_action="REST")
                rt.step("nadia",requested_action="INSPECT",object_ref=obj)
                self.assertEqual(rt.snapshot("nadia")[
                    "cultural_reference_practices"],[])
                self.assertEqual(rt.snapshot("nadia")[
                    "cultural_demonstrations"],[])
                self.assertTrue(rt.verify()["valid"])
            finally:rt.close()

if __name__=="__main__":
    unittest.main()
