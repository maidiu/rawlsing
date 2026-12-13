"""R23 actual expressive reentry course: private actor and visitor boundaries."""
import tempfile
from pathlib import Path
import unittest

from inference_lab_surface_r23 import capture_surface, verify_surface
from um_sorok_organism.inference_lab import save_report, load_workload, _local_read
from um_sorok_organism.inference_lab_campaign import build_plan
from um_sorok_organism.types import canonical, copy, digest

HEAD="a"*40

class SurfaceIntakeR23(unittest.TestCase):
    def test_actual_acquired_and_unheard_unacquired_unaddressed(self):
        results={}
        for arm in ("acquired","unheard","unacquired","unaddressed"):
            doc,witness,r=capture_surface(HEAD,arm)
            results[arm]=r
            self.assertEqual(r["visitor_surface_semantic_calls"],0)
            self.assertEqual(r["network_calls"],0)
            self.assertIsNone(r["provider_tokens"])
            self.assertGreater(r["expression_calls"],0)
            self.assertEqual(len(r["F_E_wire_bytes"]),2)
            self.assertEqual(r["course_outcome"]["heard"],arm!="unheard")
            if arm=="acquired":
                with tempfile.TemporaryDirectory() as tmp:
                    p=Path(tmp);save_report(p/"w",doc);save_report(p/"v",witness)
                    self.assertEqual(verify_surface(load_workload(p/"w"),_local_read(p/"v"),
                                                   source_head=HEAD),r)
                    self.assertEqual((p/"v").stat().st_mode&0o777,0o600)
                bad=copy(doc);row=bad["payload"]["rows"][r["target_expression_seq"]]
                row["proposal"]["surface"]="invented words"
                row["proposal_digest"]=digest(row["proposal"]);bad["sha256"]=digest(bad["payload"])
                with self.assertRaisesRegex(ValueError,"EXPRESSION_EVENT_MISMATCH"):
                    verify_surface(bad,witness,source_head=HEAD)
                if doc["payload"]["rows"][r["target_expression_seq"]]["packet"].get("expression_phase")=="RETROSPECTIVE_ACTOR_SURFACE":
                    for field,value in (("expression_phase","PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT"),
                                        ("surface_is_fallible_not_operative_history_or_new_world_act",False)):
                        bad=copy(doc);row=bad["payload"]["rows"][r["target_expression_seq"]]
                        row["packet"][field]=value
                        row["packet_digest"]=digest(row["packet"]);bad["sha256"]=digest(bad["payload"])
                        with self.assertRaises(ValueError):
                            verify_surface(bad,witness,source_head=HEAD)
                bad=copy(witness);bad["surfaces"][0]["view"]["mandatory"]=[]
                with self.assertRaisesRegex(ValueError,"WITNESS_BINDING"):
                    verify_surface(doc,bad,source_head=HEAD)
                with self.assertRaisesRegex(ValueError,"SURFACE_OWNER_QUALIFICATION"):
                    build_plan(doc,{},sequence_ids=[r["target_expression_seq"]])
        a,b,c,d=(results[x] for x in ("acquired","unheard","unacquired","unaddressed"))
        self.assertEqual(a["course_outcome"]["cadence"],"HALTING")
        self.assertEqual(a["course_outcome"]["cadence"],b["course_outcome"]["cadence"])
        self.assertIsNone(c["course_outcome"]["cadence"])
        self.assertTrue(a["course_outcome"]["formed"])
        self.assertTrue(b["course_outcome"]["formed"])
        self.assertFalse(d["course_outcome"]["formed"])
        print("INFERENCE_LAB_R23 "+canonical({k:{x:y for x,y in v.items()
            if x not in ("source_head","workload_sha256","witness_sha256")}
            for k,v in results.items()}))

    def test_profile_partition_and_historical_abi_identity(self):
        import inference_lab_surface_r23 as surface
        # Every recognized profile is classified exactly once; no arbitrary
        # profile can be supplied as an alternate expression grammar.
        self.assertEqual(surface.SOURCE_PROFILES,
            surface.LEGACY_EXPRESSION_PROFILES+surface.TYPED_RETROSPECTIVE_PROFILES)
        self.assertTrue(all(q not in surface.TYPED_RETROSPECTIVE_PROFILES for q in surface.LEGACY_EXPRESSION_PROFILES))
        self.assertEqual(surface.LEGACY_EXPRESSION_PROFILES,(surface.PINS,surface.JOINED_PINS,surface.COUNTER_PINS,surface.PURCHASE_PINS,surface.ENSEMBLE_PINS,surface.PLURAL_PINS,surface.PLURAL_OPT_IN_PINS,surface.H06_JOINED_PINS,surface.H16_JOINED_PINS,surface.C03_JOINED_PINS,surface.C07_JOINED_PINS,surface.C09_JOINED_PINS,surface.C13_JOINED_PINS,surface.C15_JOINED_PINS,surface.C16_JOINED_PINS,surface.C17_JOINED_PINS,surface.C19_JOINED_PINS,surface.C20_JOINED_PINS,surface.C24_JOINED_PINS,surface.C26_JOINED_PINS,surface.C28_JOINED_PINS,surface.C30_JOINED_PINS,surface.C32_JOINED_PINS,surface.C35_JOINED_PINS,surface.C38_JOINED_PINS,surface.C41_JOINED_PINS,surface.C42_JOINED_PINS,surface.C44_JOINED_PINS,surface.C48_JOINED_PINS,surface.C54_JOINED_PINS,surface.C54_CONSOLIDATED_PINS,surface.C54_CARE_RESPONSE_PINS,surface.C56_PROSPECTIVE_CARE_PINS,surface.C62_COACTIVATION_COENACTMENT_PINS,surface.C64_JOINT_AFTERLIFE_PINS,surface.C66_OPEN_MATERIAL_PINS,surface.C67_OPEN_SOCIAL_PINS,surface.C68_BIRTH_CARE_PINS,surface.C69_RECURSIVE_MATERIAL_PINS,))
        self.assertEqual(surface.TYPED_RETROSPECTIVE_PROFILES,(surface.C71_RECEIVED_EVENT_PINS,surface.C72_ORIGINARY_CONTEXT_PINS,surface.C73_SELECTED_MATERIAL_PINS,surface.C77_ORDINARY_TAKEUP_PINS,surface.C80_MATERIAL_CARE_PINS,surface.C81_EXERCISED_CARE_PINS,surface.C82_RESTORATIVE_CARE_PINS,surface.C83_MATERIAL_VARIATION_PINS,surface.C86_VOCAL_LIVELIHOOD_PINS,surface.C87_REMUNERATED_CULTURAL_PINS,surface.C_R23_A193_PINS,surface.C_R23_C6B7_PINS,surface.C_R23_0972_PINS,surface.C_R23_7F58_PINS,surface.C_R23_6791_PINS,surface.C_R23_HA39_PINS,surface.M2_H359_PINS,surface.M2_H381_PINS,surface.M2_H395_PINS,surface.M2_H401_PINS,surface.C_R23_H396_FOOD_PINS,surface.C_R23_M1_PRIVATE_PINS,surface.C_R23_HB_CARRIER_PINS,))
        self.assertEqual(len({canonical(q) for q in surface.SOURCE_PROFILES}),len(surface.SOURCE_PROFILES))

    def test_successor_typed_expression_profiles(self):
        from unittest.mock import patch
        import inference_lab_surface_r23 as surface
        actual=surface.source_pins()
        for target in (surface.C_R23_A193_PINS,surface.C_R23_C6B7_PINS,surface.C_R23_0972_PINS,surface.C_R23_7F58_PINS,surface.C_R23_6791_PINS,surface.M2_H359_PINS,surface.M2_H381_PINS,surface.M2_H395_PINS,surface.M2_H401_PINS,surface.C_R23_H396_FOOD_PINS,surface.C_R23_M1_PRIVATE_PINS,surface.C_R23_HB_CARRIER_PINS):
            self.assertEqual(set(target),set(surface.PINS))
            self.assertIn(target,surface.SOURCE_PROFILES)
            for key in target:
                bad={**target,key:"0"*40}
                def hash_object(args,*,text):
                    return bad[Path(args[-1]).relative_to(surface.REPO).as_posix()]+chr(10)
                with patch.object(surface.subprocess,"check_output",side_effect=hash_object):
                    with self.assertRaisesRegex(ValueError,"R23_INHERITED_SOURCE_DRIFT"):
                        surface.capture_surface(HEAD)
        if actual in (surface.C_R23_A193_PINS,surface.C_R23_C6B7_PINS,surface.C_R23_0972_PINS,surface.C_R23_7F58_PINS,surface.M2_H359_PINS,surface.M2_H381_PINS,surface.M2_H395_PINS,surface.M2_H401_PINS,surface.C_R23_H396_FOOD_PINS,surface.C_R23_M1_PRIVATE_PINS,surface.C_R23_HB_CARRIER_PINS):
            doc,witness,report=surface.capture_surface(HEAD)
            self.assertEqual(witness["source_pins"],actual)
            for row in doc["payload"]["rows"]:
                self.assertEqual(row["packet"]["expression_phase"],"RETROSPECTIVE_ACTOR_SURFACE")
                self.assertIs(row["packet"]["surface_is_fallible_not_operative_history_or_new_world_act"],True)
            self.assertEqual(report["visitor_surface_semantic_calls"],0)
            self.assertEqual(report["network_calls"],0)

    def test_exact_complete_source_profile_and_unknown_mixed_refusals(self):
        from unittest.mock import patch
        from pathlib import Path
        import inference_lab_surface_r23 as surface
        # Check actual checkout bytes, not a claimed set of individual hashes.
        actual=surface.source_pins()
        self.assertIn(actual,surface.SOURCE_PROFILES)
        self.assertEqual(len(actual),5)
        runtime=surface.R3+"/um_sorok_organism/runtime.py"
        neighbor=surface.NEIGHBOR+"/neighbor_runtime.py"
        mixed={**surface.H06_JOINED_PINS,runtime:surface.PLURAL_OPT_IN_PINS[runtime]}
        reverse={**surface.H06_JOINED_PINS,neighbor:surface.PLURAL_OPT_IN_PINS[neighbor]}
        unknown={**surface.H06_JOINED_PINS,runtime:"0"*40}
        self.assertNotIn(mixed,surface.SOURCE_PROFILES)
        self.assertNotIn(reverse,surface.SOURCE_PROFILES)
        # Individually recognized H06/H16 blobs do not authorize hybrids.
        h16_h06_runtime={**surface.H16_JOINED_PINS,runtime:surface.H06_JOINED_PINS[runtime]}
        h16_h06_neighbor={**surface.H16_JOINED_PINS,neighbor:surface.H06_JOINED_PINS[neighbor]}
        h16_old_runtime={**surface.H16_JOINED_PINS,runtime:surface.PLURAL_OPT_IN_PINS[runtime]}
        h16_old_neighbor={**surface.H16_JOINED_PINS,neighbor:surface.PLURAL_OPT_IN_PINS[neighbor]}
        negatives=(mixed,reverse,unknown,h16_h06_runtime,h16_h06_neighbor,
                   h16_old_runtime,h16_old_neighbor,
                   {**surface.C03_JOINED_PINS,neighbor:surface.H06_JOINED_PINS[neighbor]},
                   {**surface.C03_JOINED_PINS,runtime:"0"*40},
                   {**surface.H06_JOINED_PINS,runtime:surface.C03_JOINED_PINS[runtime]},
                   {**surface.C07_JOINED_PINS,neighbor:surface.H06_JOINED_PINS[neighbor]},
                   {**surface.C07_JOINED_PINS,runtime:"0"*40},
                   {**surface.H06_JOINED_PINS,runtime:surface.C07_JOINED_PINS[runtime]},
                   {**surface.C09_JOINED_PINS,neighbor:surface.H06_JOINED_PINS[neighbor]},
                   {**surface.C09_JOINED_PINS,runtime:"0"*40},
                   {**surface.H06_JOINED_PINS,runtime:surface.C09_JOINED_PINS[runtime]},
                   {**surface.C13_JOINED_PINS,neighbor:surface.H06_JOINED_PINS[neighbor]},
                   {**surface.C13_JOINED_PINS,runtime:"0"*40},
                   {**surface.H06_JOINED_PINS,runtime:surface.C13_JOINED_PINS[runtime]},
                   {**surface.C15_JOINED_PINS,runtime:surface.H06_JOINED_PINS[runtime]},
                   {**surface.C15_JOINED_PINS,neighbor:"0"*40},
                   {**surface.H06_JOINED_PINS,neighbor:surface.C15_JOINED_PINS[neighbor]},
                   {**surface.C16_JOINED_PINS,runtime:surface.C15_JOINED_PINS[runtime]},
                   {**surface.C16_JOINED_PINS,neighbor:surface.C15_JOINED_PINS[neighbor]},
                   {**surface.C16_JOINED_PINS,runtime:"0"*40},
                   {**surface.C17_JOINED_PINS,runtime:surface.C15_JOINED_PINS[runtime]},
                   {**surface.C17_JOINED_PINS,neighbor:"0"*40},
                   {**surface.C15_JOINED_PINS,neighbor:surface.C17_JOINED_PINS[neighbor]},
                   {**surface.C19_JOINED_PINS,runtime:surface.C17_JOINED_PINS[runtime]},
                   {**surface.C19_JOINED_PINS,neighbor:surface.C17_JOINED_PINS[neighbor]},
                   {**surface.C19_JOINED_PINS,runtime:"0"*40},
                   {**surface.C20_JOINED_PINS,runtime:surface.C19_JOINED_PINS[runtime]},
                   {**surface.C20_JOINED_PINS,neighbor:surface.C19_JOINED_PINS[neighbor]},
                   {**surface.C20_JOINED_PINS,runtime:"0"*40},
                    {**surface.C24_JOINED_PINS,neighbor:surface.C19_JOINED_PINS[neighbor]},
                    {**surface.C19_JOINED_PINS,runtime:surface.C24_JOINED_PINS[runtime]},
                    {**surface.C24_JOINED_PINS,runtime:"0"*40},
                    {**surface.C26_JOINED_PINS,runtime:surface.C24_JOINED_PINS[runtime]},
                    {**surface.C26_JOINED_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C24_JOINED_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C26_JOINED_PINS,neighbor:"0"*40},
                    {**surface.C28_JOINED_PINS,runtime:surface.C26_JOINED_PINS[runtime]},
                    {**surface.C28_JOINED_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C26_JOINED_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C28_JOINED_PINS,neighbor:"0"*40},
                    {**surface.C30_JOINED_PINS,runtime:surface.C26_JOINED_PINS[runtime]},
                    {**surface.C30_JOINED_PINS,neighbor:"0"*40},
                    {**surface.C32_JOINED_PINS,runtime:surface.C28_JOINED_PINS[runtime],
                     neighbor:surface.C19_JOINED_PINS[neighbor]},
                    {**surface.C32_JOINED_PINS,neighbor:"0"*40},
                    {**surface.C35_JOINED_PINS,runtime:surface.C32_JOINED_PINS[runtime]},
                    {**surface.C35_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C35_JOINED_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C32_JOINED_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C38_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C38_JOINED_PINS,runtime:"0"*40},
                    {**surface.C41_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C41_JOINED_PINS,runtime:"0"*40},
                    {**surface.C42_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C42_JOINED_PINS,runtime:"0"*40},
                    {**surface.C44_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C44_JOINED_PINS,runtime:"0"*40},
                    {**surface.C48_JOINED_PINS,runtime:"0"*40},
                    {**surface.C48_JOINED_PINS,neighbor:"0"*40},
                    {**surface.C54_JOINED_PINS,runtime:"0"*40},
                    {**surface.C54_JOINED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C54_JOINED_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C32_JOINED_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C54_CONSOLIDATED_PINS,runtime:"0"*40},
                    {**surface.C54_CONSOLIDATED_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C54_CARE_RESPONSE_PINS,runtime:"0"*40},
                    {**surface.C54_CARE_RESPONSE_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C56_PROSPECTIVE_CARE_PINS,runtime:"0"*40},
                    {**surface.C56_PROSPECTIVE_CARE_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C62_COACTIVATION_COENACTMENT_PINS,runtime:surface.C56_PROSPECTIVE_CARE_PINS[runtime]},
                    {**surface.C62_COACTIVATION_COENACTMENT_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C62_COACTIVATION_COENACTMENT_PINS,runtime:"0"*40},
                    {**surface.C62_COACTIVATION_COENACTMENT_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C64_JOINT_AFTERLIFE_PINS,runtime:"0"*40},
                    {**surface.C64_JOINT_AFTERLIFE_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C64_JOINT_AFTERLIFE_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C66_OPEN_MATERIAL_PINS,runtime:"0"*40},
                    {**surface.C66_OPEN_MATERIAL_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C66_OPEN_MATERIAL_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C67_OPEN_SOCIAL_PINS,runtime:"0"*40},
                    {**surface.C67_OPEN_SOCIAL_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C67_OPEN_SOCIAL_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C68_BIRTH_CARE_PINS,runtime:"0"*40},
                    {**surface.C68_BIRTH_CARE_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C68_BIRTH_CARE_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C69_RECURSIVE_MATERIAL_PINS,runtime:"0"*40},
                    {**surface.C69_RECURSIVE_MATERIAL_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C69_RECURSIVE_MATERIAL_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C71_RECEIVED_EVENT_PINS,runtime:"0"*40},
                    {**surface.C71_RECEIVED_EVENT_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C71_RECEIVED_EVENT_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C72_ORIGINARY_CONTEXT_PINS,runtime:"0"*40},
                    {**surface.C72_ORIGINARY_CONTEXT_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C72_ORIGINARY_CONTEXT_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C73_SELECTED_MATERIAL_PINS,runtime:"0"*40},
                    {**surface.C73_SELECTED_MATERIAL_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C73_SELECTED_MATERIAL_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C77_ORDINARY_TAKEUP_PINS,runtime:"0"*40},
                    {**surface.C77_ORDINARY_TAKEUP_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C77_ORDINARY_TAKEUP_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C80_MATERIAL_CARE_PINS,runtime:"0"*40},
                    {**surface.C80_MATERIAL_CARE_PINS,neighbor:surface.C32_JOINED_PINS[neighbor]},
                    {**surface.C80_MATERIAL_CARE_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C80_MATERIAL_CARE_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C80_MATERIAL_CARE_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C81_EXERCISED_CARE_PINS,runtime:"0"*40},
                    {**surface.C81_EXERCISED_CARE_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C81_EXERCISED_CARE_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C81_EXERCISED_CARE_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C82_RESTORATIVE_CARE_PINS,runtime:"0"*40},
                    {**surface.C82_RESTORATIVE_CARE_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C82_RESTORATIVE_CARE_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C82_RESTORATIVE_CARE_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C83_MATERIAL_VARIATION_PINS,runtime:"0"*40},
                    {**surface.C83_MATERIAL_VARIATION_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C83_MATERIAL_VARIATION_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C83_MATERIAL_VARIATION_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C86_VOCAL_LIVELIHOOD_PINS,runtime:"0"*40},
                    {**surface.C86_VOCAL_LIVELIHOOD_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C86_VOCAL_LIVELIHOOD_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C86_VOCAL_LIVELIHOOD_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]},
                    {**surface.C87_REMUNERATED_CULTURAL_PINS,runtime:"0"*40},
                    {**surface.C87_REMUNERATED_CULTURAL_PINS,neighbor:surface.C77_ORDINARY_TAKEUP_PINS[neighbor]},
                    {**surface.C87_REMUNERATED_CULTURAL_PINS,runtime:surface.C77_ORDINARY_TAKEUP_PINS[runtime]},
                    {**surface.C87_REMUNERATED_CULTURAL_PINS,surface.R3+"/um_sorok_organism/semantics.py":surface.C56_PROSPECTIVE_CARE_PINS[surface.R3+"/um_sorok_organism/semantics.py"]})
        # C28 and C32 share all pins except runtime. Substituting C28's
        # runtime therefore recreates an explicitly authorized historical
        # tuple, not a hybrid. Preserve that positive identity separately.
        self.assertEqual({**surface.C32_JOINED_PINS,runtime:surface.C28_JOINED_PINS[runtime]},
                         surface.C28_JOINED_PINS)
        for bad in negatives:
            self.assertNotIn(bad,surface.SOURCE_PROFILES)
            def hash_object(args,*,text):
                path=Path(args[-1]).relative_to(surface.REPO).as_posix()
                self.assertTrue(text)
                return bad[path]+chr(10)
            with patch.object(surface.subprocess,"check_output",side_effect=hash_object):
                with self.assertRaisesRegex(ValueError,"R23_INHERITED_SOURCE_DRIFT"):
                    surface.capture_surface(HEAD)
        # Historical complete tuples remain accepted by the same guard.
        for approved in surface.SOURCE_PROFILES:
            def hash_object(args,*,text):
                return approved[Path(args[-1]).relative_to(surface.REPO).as_posix()]+chr(10)
            with patch.object(surface.subprocess,"check_output",side_effect=hash_object):
                self.assertEqual(surface.source_pins(),approved)
        print("R23_PROFILE_GUARD "+canonical({"actual":actual,"negative_cases":len(negatives),
                                              "complete_profiles":len(surface.SOURCE_PROFILES)}))


if __name__=="__main__":unittest.main()
