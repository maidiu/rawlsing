"""Exact C77 ordinary-course source -> conditional end -> trial -> continuing project."""
import os,unittest
from copy import deepcopy
from unittest.mock import patch
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal

class OrdinaryCourseCompiler(unittest.TestCase):
    def test_actual_c77_native_course_afterlife(self):
        try:
            from tests import test_h151_joined_ordinary_takeup as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"end":0,"trial":0,"takeup":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p);aid=p.get("actor",{}).get("id")
                if task=="actor_attempt" and native.get("possible_end_trial_id"):
                    row,=[q for q in p["possible_end_trials"] if q["trial_id"]==native["possible_end_trial_id"]]
                    if not row.get("ordinary_course_basis_ref"):return native
                    rule={"action":row["operation"],"pool":"possible_end_trials","ordinary_course_trial":True,
                          "option_match":{"hypothesized_difference":row["hypothesized_difference"]}}
                    pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol)
                    out=ConditionalPolicy({aid:pol}).propose(task,p);outer.assertEqual(out,native)
                    bad=deepcopy(p);bad["possible_end_trials"]*=2
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["action"],"WAIT")
                    counts["trial"]+=1
                    return out
                if task!="development":return native
                for c in native["candidates"]:
                    if c.get("kind")=="NOTICE_POSSIBLE_END" and "ordinary_course_end_basis" in c:
                        q=c["ordinary_course_end_basis"]
                        rule={"offer":"historically_possible_ordinary_course_ends","construct":"ORDINARY_COURSE_END",
                              "match":{"id":q["id"]},"augment":{k:c[k] for k in ("possible_object","cue_terms")}}
                        kind="end"
                    elif c.get("kind")=="TAKE_UP_POSSIBLE_END" and "ordinary_course_takeup_basis" in c:
                        if c not in p.get("historically_possible_ordinary_course_takeups",[]):
                            return native # original native forged-candidate arm
                        rule={"offer":"historically_possible_ordinary_course_takeups","construct":"ORDINARY_COURSE_TAKEUP",
                              "match":{"possible_end_ref":c["possible_end_ref"]},"augment":{}}
                        kind="takeup"
                    else:continue
                    pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                    out=ConditionalPolicy({aid:pol}).propose(task,p)
                    outer.assertEqual(out["candidates"],[c]);counts[kind]+=1
                    bad=deepcopy(p);bad["experience"]["perceived_cues"]=[]
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["candidates"],[])
                    bad=deepcopy(p);bad[rule["offer"]]*=2
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["candidates"],[])
                    return out
                return native
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult()
            owner.OrdinaryTakeup("test_actual_recruitment_not_automatic_or_retroactive").run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["end"],0);self.assertGreater(counts["trial"],0)
        self.assertEqual(counts["takeup"],1)
        print("IE_ORDINARY_COURSE_AFTERLIFE",counts,flush=True)

    def test_typed_policy_rejects_invented_course_basis_and_unscoped_trial(self):
        for rule in ({"offer":"historically_possible_ordinary_course_ends","augment":{}},
                     {"offer":"historically_possible_ordinary_course_takeups","construct":"ORDINARY_COURSE_TAKEUP",
                      "augment":{"ordinary_course_takeup_basis":{}}}):
            with self.assertRaises(RecursionRefusal):policy_check({"formation":{"base":"NONE","rules":[rule]}})
        with self.assertRaises(RecursionRefusal):policy_check({"actions":[
            {"action":"SING","option_match":{"ordinary_course_basis_ref":"future"}}]})

    def test_actual_c77_coactivation_and_reconstitution(self):
        try:
            from tests import test_pod37_coactivation_motif as original
            from tests import test_pod40_temporal_mediation as temporal
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"motif":0,"revision":0,"native_adverse":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="development":return native
                for c in native["candidates"]:
                    if "coactivation_basis_ref" in c:
                        field="historically_possible_coactivation_motifs";ref=c["coactivation_basis_ref"]
                        rows=[q for q in p.get(field,[]) if q["id"]==ref]
                        motif=c["motif"]
                        rule={"offer":field,"construct":"COACTIVATION_MOTIF","match":{"id":ref},
                              "augment":{"source_forms":motif["source_forms"],"effect":motif["effects"][0]}}
                        kind="motif"
                    elif "coactivation_revision_basis_ref" in c:
                        field="historically_possible_coactivation_revisions";ref=c["coactivation_revision_basis_ref"]
                        rows=[q for q in p.get(field,[]) if q["basis_ref"]==ref]
                        rule={"offer":field,"construct":"COACTIVATION_REVISION","match":{"basis_ref":ref},
                              "augment":{k:c[k] for k in ("new_relation","new_polarity")}}
                        kind="revision"
                    else:continue
                    pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                    aid=p["actor"]["id"];out=ConditionalPolicy({aid:pol}).propose(task,p)
                    if not rows:
                        outer.assertEqual(out["candidates"],[]);counts["native_adverse"]+=1
                        return native
                    outer.assertEqual(out["candidates"],[c]);counts[kind]+=1
                    bad=deepcopy(p);bad["evidence_path"].pop("situated_coactivation_analytic_only",None)
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["candidates"],[])
                    bad=deepcopy(p);bad[field]*=2
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["candidates"],[])
                    return out
                return native
        for owner,case,name in ((original,original.CoactivationMotif,"test_optional_actual_conjunction_changes_later_operation"),
                                (temporal,temporal.TemporalMediation,"test_reconstitution_keeps_old_valid_prefix")):
            with patch.object(owner,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();case(name).run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["motif"],0);self.assertEqual(counts["revision"],2)
        self.assertEqual(counts["native_adverse"],2)
        print("IE_COACTIVATION_AFTERLIFE",counts,flush=True)

    def test_actual_c77_joint_course_preserves_native_witness(self):
        try:
            from tests import test_pod42_coenactment_formation as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts=[];outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or "relational_coenactment_ref" not in native:return native
                q,=[x for o in p["options"] for x in o.get("relational_coenactments",[])
                     if x["id"]==native["relational_coenactment_ref"]]
                rule={"action":q["operation"],"relational_coenactment_match":{
                    "direct_form_ref":q["direct_form_ref"],"motif_ref":q["motif_ref"],"location":q["location"]}}
                pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol);aid=p["actor"]["id"]
                out=ConditionalPolicy({aid:pol}).propose(task,p);outer.assertEqual(out,native)
                for mutate in ("stale","foreign","no_current","no_situated","duplicate"):
                    bad=deepcopy(p)
                    if mutate=="stale":bad["accessible"]["world_clock"]-=1
                    if mutate=="foreign":bad["requesting_actor"]="other"
                    if mutate=="no_current":bad["situated"]["currents"]=[]
                    if mutate=="no_situated":bad["situated"]["candidate_actions"]=[]
                    if mutate=="duplicate":
                        for o in bad["options"]:
                            if o.get("relational_coenactments"):o["relational_coenactments"]*=2
                    outer.assertEqual(ConditionalPolicy({aid:pol}).propose(task,bad)["action"],"WAIT")
                counts.append(q["id"]);return out
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult()
            owner.CoenactmentFormation("test_joint_exercise_becomes_optional_new_formation").run(result)
        self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertEqual(len(counts),3)
        print("IE_RELATIONAL_COENACTMENT",len(counts),flush=True)

    def test_actual_c77_receiving_formation_afterlife(self):
        try:
            from tests import test_pod34_aggregate_formation as aggregate
            from tests import test_pod42_coenactment_formation as joint
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"aggregate":0,"joint":0,"forged":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="development":return native
                for c in native["candidates"]:
                    b=c.get("formation_basis",{})
                    for key,kind,offer,count in (
                        ("aggregate_practice_basis_ref","AGGREGATE_PRACTICE_FORMATION","historically_possible_aggregate_practice_formations","aggregate"),
                        ("coenactment_formation_basis_ref","COENACTMENT_FORMATION","historically_possible_coenactment_formations","joint")):
                        if key not in b:continue
                        v={"form":{k:x for k,x in c["form"].items() if k not in ("enables","scope")}}
                        if "aggregate_recruitment_mode" in b:v["aggregate_recruitment_mode"]=b["aggregate_recruitment_mode"]
                        rule={"offer":offer,"construct":kind,"match":{"id":b[key]},"augment":v}
                        pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                        cp=ConditionalPolicy({p["actor"]["id"]:pol})
                        out=cp.propose(task,p)
                        if not any(q["id"]==b[key] for q in p.get(offer,[])):
                            outer.assertEqual(out["candidates"],[]);counts["forged"]+=1
                            return native
                        outer.assertEqual(out["candidates"],[c])
                        bad=deepcopy(p);bad["experience"]["perceived_cues"]=[]
                        outer.assertEqual(cp.propose(task,bad)["candidates"],[])
                        bad=deepcopy(p);bad[offer]*=2
                        outer.assertEqual(cp.propose(task,bad)["candidates"],[])
                        counts[count]+=1
                        return out
                return native
        for owner,cls in ((aggregate,aggregate.AggregateFormation),(joint,joint.CoenactmentFormation)):
            with patch.object(owner,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult()
                unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreaterEqual(counts["aggregate"],4)
        self.assertGreaterEqual(counts["joint"],1)
        self.assertEqual(counts["forged"],2)

    def test_selective_coactivation_ancestry_preserves_effect_versions(self):
        from modern_generation_port_r28 import exact_selected_domain_rows
        from um_sorok_organism.types import copy
        motif={"id":"motif","coactivation_origin":{"earlier_receipt_ref":"prior","current_receipt_ref":"later"},
               "coactivation_effect_revisions":[{"id":"r1","basis":{"event_ref":"event1","receipt_ref":"receipt1"},"new_effect":{"polarity":"APPROACH"}},
                                                {"id":"r2","basis":{"event_ref":"event2","receipt_ref":"receipt2"},"new_effect":{"polarity":"WITHHOLD"}}]}
        other={"id":"other","coactivation_origin":{"earlier_receipt_ref":"else"}}
        for equals,contains in (({"coactivation_origin.earlier_receipt_ref":"prior"},{}),
                                ({},{"coactivation_effect_revisions.basis.event_ref":"event1"}),
                                ({},{"coactivation_effect_revisions.basis.receipt_ref":"receipt2"}),
                                ({},{"coactivation_effect_revisions.id":"r1"})):
            selected=exact_selected_domain_rows([motif,other],"relational_motifs",equals,contains,0,8)
            self.assertEqual(selected["matched_count"],1)
            self.assertEqual(selected["rows"][0]["value"],motif)
            self.assertTrue(selected["exact_predicate_not_relevance_or_actor_access"])
        self.assertEqual(exact_selected_domain_rows([other],"relational_motifs",{},
            {"coactivation_effect_revisions.basis.receipt_ref":"receipt2"},0,8)["matched_count"],0)
        path={"event":"event1","situated_coactivation_analytic_only":{"id":"receipt1"},
              "pre_world_operative_policy_witness_analytic_only":{"relational_coenactment":{"id":"joint","motif_ref":"motif"}}}
        for k,v in (("situated_coactivation_analytic_only.id","receipt1"),
                    ("pre_world_operative_policy_witness_analytic_only.relational_coenactment.id","joint"),
                    ("pre_world_operative_policy_witness_analytic_only.relational_coenactment.motif_ref","motif")):
            self.assertEqual(exact_selected_domain_rows([path],"evidence_paths",{k:v},{},0,8)["rows"][0]["value"],path)
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows([motif],"relational_motifs",{},
            {"coactivation_effect_revisions.new_effect.polarity":"APPROACH"},0,8)
        with self.assertRaises(RecursionRefusal):exact_selected_domain_rows([motif,copy(motif)],"relational_motifs",
            {"coactivation_origin.current_receipt_ref":"later"},{},0,8)

    def test_actual_c77_selected_material_concern(self):
        try:
            from tests import test_pod52_joined_material_concern as owner
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"matched":0,"forged":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p);ref=native.get("material_exercise_investment_ref")
                if task!="actor_attempt" or ref is None:return native
                q,=[q for q in p["practical_options"] if q["option_id"]==native["practical_option_id"]]
                rule={"action":q["operation"],"material_concern_match":{
                    "material_object_ref":q["world_request"]["material_object_ref"],"investment_ref":ref}}
                pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol)
                cp=ConditionalPolicy({p["actor"]["id"]:pol});out=cp.propose(task,p)
                if not any(c["investment_ref"]==ref for c in q["material_exercise_choices"]):
                    outer.assertEqual(out["action"],"WAIT");counts["forged"]+=1
                    return native
                outer.assertEqual(out,native);counts["matched"]+=1
                for mutate in ("stale","duplicate","other","unqualified"):
                    bad=deepcopy(p)
                    if mutate=="stale":bad["accessible"]["world_clock"]-=1
                    if mutate=="duplicate":bad["practical_options"].append(deepcopy(q))
                    if mutate=="other":bad["requesting_actor"]="other"
                    if mutate=="unqualified":
                        for a in bad["practical_options"]:
                            if a["option_id"]==q["option_id"]:a["material_exercise_choices"]=[]
                    outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                return out
        with patch.object(owner,"CallbackLLMProvider",Compiled):
            result=unittest.TestResult()
            owner.JoinedMaterialConcern("test_selected_concern_can_revise_without_eliminating_other_concern").run(result)
            self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreaterEqual(counts["matched"],1);self.assertEqual(counts["forged"],1)

    def test_actual_c77_open_material_meaning_and_revision(self):
        try:
            from tests import test_pod43_open_material_meaning as owner
            from tests import test_pod52_joined_material_concern as joint
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"meaning":0,"revision":0,"forged":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="development":return native
                rules=[];forged=False
                for c in native["candidates"]:
                    if "open_material_basis_ref" in c:
                        key="open_material_basis_ref";construct="OPEN_MATERIAL_MEANING"
                        offer="historically_possible_open_material_meanings";count="meaning"
                    elif "material_revision_basis_ref" in c:
                        key="material_revision_basis_ref";construct="MATERIAL_CONCERN_REVISION"
                        offer="historically_possible_open_material_revisions";count="revision"
                    else:return native
                    rows=[q for q in p.get(offer,[]) if q["basis_ref"]==c[key]]
                    if not rows:forged=True;counts["forged"]+=1
                    else:counts[count]+=1
                    rules.append({"offer":offer,"construct":construct,
                                  "match":{"basis_ref":c[key],"material_object_ref":c["material_object_ref"]},
                                  "augment":{k:c[k] for k in ("orientation","personal_meaning")}})
                if not rules:return native
                pol={"formation":{"base":"NONE","rules":rules}};policy_check(pol)
                cp=ConditionalPolicy({p["actor"]["id"]:pol});out=cp.propose(task,p)
                if forged:
                    outer.assertEqual(out["candidates"],[])
                    return native
                outer.assertEqual(out,native)
                bad=deepcopy(p);bad["experience"]["perceived_cues"]=[]
                outer.assertEqual(cp.propose(task,bad)["candidates"],[])
                bad=deepcopy(p)
                for field in {r["offer"] for r in rules}:bad[field]*=2
                outer.assertEqual(cp.propose(task,bad)["candidates"],[])
                return out
        for module,cls in ((owner,owner.OpenMaterialMeaning),(joint,joint.JoinedMaterialConcern)):
            with patch.object(module,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["meaning"],2);self.assertGreater(counts["revision"],1)
        self.assertGreaterEqual(counts["forged"],2)

    def test_actual_c77_open_correspondence_across_particulars(self):
        try:
            from tests import test_pod43_open_material_meaning as material
            from tests import test_pod44_open_social_correspondence as social
            from um_sorok_organism.semantics import CallbackLLMProvider
        except ImportError:
            if os.getenv("IE_REQUIRE_C77")=="1":raise
            self.skipTest("exact C77 owner checkout required")
        counts={"INSPECT":0,"SIGNAL":0};outer=self
        class Compiled(CallbackLLMProvider):
            def propose(self,task,p):
                native=super().propose(task,p)
                if task!="actor_attempt" or not native.get("possible_end_trial_id"):return native
                rows=[q for q in p["possible_end_trials"] if q["trial_id"]==native["possible_end_trial_id"]]
                if len(rows)!=1 or not rows[0].get("open_situated_correspondence_basis"):return native
                q=rows[0];b=q["open_situated_correspondence_basis"];op=q["operation"]
                key="current_material_object_ref" if op=="INSPECT" else "current_other_ref"
                rule={"action":op,"open_correspondence_match":{key:b[key],"possible_end_ref":q["possible_end_ref"]}}
                pol={"actions":[rule,{"action":"WAIT"}]};policy_check(pol)
                cp=ConditionalPolicy({p["actor"]["id"]:pol});out=cp.propose(task,p)
                outer.assertEqual(out,native);counts[op]+=1
                for mutate in ("duplicate","missing_sign","foreign","stale"):
                    bad=deepcopy(p)
                    if mutate=="duplicate":bad["possible_end_trials"].append(deepcopy(q))
                    if mutate=="missing_sign":bad["accessible"]["cues"]=[]
                    if mutate=="foreign":bad["requesting_actor"]="other"
                    if mutate=="stale":bad["accessible"]["world_clock"]-=1
                    outer.assertEqual(cp.propose(task,bad)["action"],"WAIT")
                return out
        for mod,cls in ((material,material.OpenMaterialMeaning),(social,social.OpenSocialCorrespondence)):
            with patch.object(mod,"CallbackLLMProvider",Compiled):
                result=unittest.TestResult();unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
                self.assertTrue(result.wasSuccessful(),str(result.errors+result.failures))
        self.assertGreater(counts["INSPECT"],0);self.assertGreater(counts["SIGNAL"],0)
