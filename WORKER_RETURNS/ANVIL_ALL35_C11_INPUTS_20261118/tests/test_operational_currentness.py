"""Operational metadata/selection court; no respondent bodies or grants."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "resolve_config.py"
sp = importlib.util.spec_from_file_location("resolver", P)
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
A, B, C, D = (x * 40 for x in "abcd")
SCOPE = {"source_id": "SRC02", "operation": "source-to-C11", "mode": "construct"}
SPEC = {"source_id": "SRC02", "identity": {"source_sha256": "source"},
        "metadata_pin": {"file_sha256": "file", "canonical_sha256": "canonical"}}
CLOSURE = {"implementation_sha": A, "entrypoint": "existing.py",
           "source_sha256": "source", "base_file_sha256": "file",
           "base_canonical_sha256": "canonical", "runtime_config_sha256": "runtime",
           "dependencies": {"adapter": D}}
KEY = "SRC02:construct"

def state():
    return {"development_frontiers": {"1": {"head": A}},
            "operational_selection": {KEY: {"closure": copy.deepcopy(CLOSURE), "owner_receipt": "owner"}},
            "qualification": {KEY: [{"closure": copy.deepcopy(CLOSURE), "scope": KEY,
              "status": "INDEPENDENTLY_REVIEWED", "verdict": "ACCEPT_SCOPED",
              "source_class": "ORIGINAL_SOURCE", "receipt": "review"}]},
            "protected_baseline": {"head": C}}

def event(kind="development", head=B, pr=1, scope=SCOPE):
    return {"kind": kind, "pr": pr, "head": head, "predecessor": A,
            "component": "S-C11", "scope": scope, "dependencies": {"adapter": D},
            "delta": "material change", "evidence": "exact return"}

def plan(st=None, live=None, events=()):
    return m.check_selection(SPEC, state() if st is None else st,
                             {"1": A} if live is None else live, list(events), "construct")

class Court(unittest.TestCase):
    def test_actual_index_and_aliases(self):
        index = m.load_metadata_index(m.git_bytes(m.INDEX_COMMIT, m.INDEX_PATH))
        self.assertEqual(len(index), 35)
        self.assertEqual(m.source_id("Afro5", index), "SRC02")
        self.assertEqual(m.source_id("ArabBar1", index), "SRC04")
        self.assertEqual(m.source_id("WVS7", index), "SRC35")
        self.assertEqual(m.source_id("World Values Survey Wave 7", index), "SRC35")
        self.assertTrue(all(not m.metadata_spec(r)["original_source_bodies_read"] for r in index.values()))
        with self.assertRaises(m.ResolveRefusal):
            m.load_metadata_index(b"{}")

    def test_parallel_and_registered_head_does_not_replace_selection(self):
        p = plan(live={"1": B, "2": C}, events=[event(), event(head=C, pr=2)])
        self.assertEqual(p["operational_selection"]["closure"]["implementation_sha"], A)
        self.assertEqual(p["protected_baseline"]["head"], C)
        self.assertEqual(p["development_frontiers"]["2"]["observed_head"], C)
        self.assertEqual(p["holds"], ["LIVE_EXISTING_OWNER_AUTHORITY_CHECK_REQUIRED"])

    def test_unregistered_drift(self):
        self.assertIn("UNREGISTERED_RELEVANT_HEAD:1:" + B, plan(live={"1": B})["holds"])

    def test_wrong_predecessor(self):
        e = event(); e["predecessor"] = C
        self.assertIn("UNREGISTERED_RELEVANT_HEAD:1:" + B, plan(live={"1": B}, events=[e])["holds"])

    def test_failed_selected_and_dependency_immediately_hold(self):
        for head in (A, D):
            for kind in ("test_fail", "defect", "rejected", "superseded"):
                p = plan(events=[event(kind, head)])
                self.assertIn(f"ADVERSE_EVIDENCE:{kind}:{head}", p["holds"])

    def test_failed_parallel_preserved_not_selected(self):
        p = plan(live={"1": B}, events=[event(), event("test_fail")])
        self.assertEqual(len(p["development_frontiers"]["1"]["registration"]), 2)
        self.assertFalse(any(h.startswith("ADVERSE_EVIDENCE") for h in p["holds"]))

    def test_stale_config_and_dependency(self):
        st = state(); st["operational_selection"][KEY]["closure"]["base_file_sha256"] = "old"
        self.assertIn("STALE_OR_FOREIGN_METADATA_PIN", plan(st)["holds"])
        st = state(); st["operational_selection"][KEY]["closure"]["dependencies"]["adapter"] = C
        self.assertIn("EXACT_COMPATIBLE_QUALIFICATION_NOT_ESTABLISHED", plan(st)["holds"])

    def test_stale_review_and_sourcefree_promotion(self):
        st = state(); st["qualification"][KEY][0]["closure"]["implementation_sha"] = B
        self.assertIn("EXACT_COMPATIBLE_QUALIFICATION_NOT_ESTABLISHED", plan(st)["holds"])
        st = state(); st["qualification"][KEY][0]["source_class"] = "TEST_ONLY"
        self.assertIn("EXACT_COMPATIBLE_QUALIFICATION_NOT_ESTABLISHED", plan(st)["holds"])
        self.assertFalse(plan(st)["execution_authorized"])

    def test_unreceived_latest_and_test_pass_do_not_select(self):
        st = state(); st["operational_selection"] = {}; st["qualification"] = {}
        p = plan(st, {"1": B}, [event(), event("test_pass")])
        self.assertIsNone(p["operational_selection"])
        self.assertIn("OWNER_SELECTED_OPERATIONAL_CLOSURE_NOT_ESTABLISHED", p["holds"])
        self.assertFalse(p["execution_authorized"])

    def test_report_is_never_independent_review(self):
        e = event("review"); e["evidence_status"] = "INDEPENDENTLY_REVIEWED"
        c = {"author_association": "OWNER", "body": m.EVENT_PREFIX + json.dumps(e),
             "html_url": "https://github.com/maidiu/rawlsing/pull/1#issuecomment-1"}
        self.assertEqual(m.parse_return(c, 1)[0]["evidence_status"], "AUTHOR_REPORTED")
        c["author_association"] = "NONE"
        self.assertEqual(m.parse_return(c, 1), [])

class TrialCourt(unittest.TestCase):
    def test_no_production_promotion_or_unissued_trial(self):
        st = {"development_frontiers": {}, "operational_selection": {},
              "protected_baseline": {"head": C}}
        p = m.selected_trial(st, {}, [], "source-to-C11", Path("."), lambda _: False)
        self.assertFalse(p["execution_authorized"])
        self.assertFalse(p["production_certified"])
        st["operational_selection"]["TEST_ONLY:testonly"] = {
            "selection_class": "CERTIFIED_PRODUCTION", "closure": {"source_class": "TEST_ONLY"}}
        p = m.selected_trial(st, {}, [], "source-to-C11", Path("."), lambda _: True)
        self.assertIn("TEST_ONLY_CANNOT_BECOME_PRODUCTION", p["holds"])
        self.assertFalse(p["execution_authorized"])

class OwnerDispatchCourt(unittest.TestCase):
    def test_no_owner_dispatch_or_stale_pin_never_supplies_command(self):
        st = state()
        st["operational_selection"][KEY]["selection_class"] = "PROVISIONAL_OWNER_DISPATCH"
        p = m.selected_owner_dispatch(SPEC, st, {}, [], "construct", Path("."), Path("."), lambda *_: False)
        self.assertEqual(p["status"], "HQ_CURRENTNESS_HOLD")
        self.assertFalse(p["invocation_available"])
        self.assertNotIn("invocation_plan", p)
        self.assertFalse(p["execution_authorized"])

class ContinuousChainCourt(unittest.TestCase):
    def test_two_registered_rounds_without_receiving_and_duplicate_crosspost(self):
        first = event(head=B)
        second = event(head=C); second["predecessor"] = B
        p = plan(live={"1": C}, events=[first, second, copy.deepcopy(second)])
        self.assertFalse(any(h.startswith("UNREGISTERED") for h in p["holds"]))
        self.assertEqual(p["operational_selection"]["closure"]["implementation_sha"], A)
        self.assertEqual(len(p["development_frontiers"]["1"]["registered_history"]), 1)

    def test_conflicting_chain_and_missing_intermediate_hold(self):
        first = event(head=B)
        second = event(head=C); second["predecessor"] = B
        conflicting = copy.deepcopy(second); conflicting["predecessor"] = D
        for events in ([second], [first, second, conflicting]):
            p = plan(live={"1": C}, events=events)
            self.assertIn("UNREGISTERED_RELEVANT_HEAD:1:" + C, p["holds"])

class SuccessionCourt(unittest.TestCase):
    def test_target_and_protected_drift_are_not_newest_wins(self):
        r = {"observed_target": A, "protected_baseline": B}
        self.assertEqual(m.succession_view("S-I03", r, A, B)["status"], "BOUNDED_SUCCESSION_TARGET_CURRENT")
        p = m.succession_view("S-I03", r, C, B)
        self.assertEqual(p["status"], "HQ_CURRENTNESS_HOLD")
        self.assertIn("SUCCESSION_TARGET_DRIFT:" + C, p["holds"])
        self.assertFalse(p["execution_authorized"])
        self.assertFalse(m.succession_view("S-I03", r, A, B)["production_certified"])

    def test_tracked_branch_drift_preserves_reference_and_refuses_promotion(self):
        r = {"observed_target": A, "protected_baseline": B,
             "tracked_development_branches": {"codex/wvs": C},
             "golddust": {"priority": "GOLDDUST", "reference": {
                 "physical_head": A, "logical_head": B, "original_grade": "OWNER_REPORTED"},
                 "common_executor": {"status": "NOT_SELECTED"},
                 "paused": {"disposition": "PAUSED"}}}
        p = m.succession_view("S-C11", r, A, B, {"codex/wvs": C})
        self.assertEqual(p["status"], "BOUNDED_SUCCESSION_TARGET_CURRENT")
        self.assertEqual(p["common_executor"]["status"], "NOT_SELECTED")
        for observed in ({}, {"codex/wvs": D}, {"codex/wvs": "bad"}):
            p = m.succession_view("S-C11", r, A, B, observed)
            self.assertEqual(p["status"], "HQ_CURRENTNESS_HOLD")
            self.assertTrue(any(h.startswith("SUCCESSION_DEVELOPMENT_BRANCH_DRIFT:") for h in p["holds"]))
            self.assertEqual(p["immutable_execution_reference"]["logical_head"], B)
            self.assertFalse(p["execution_authorized"])
            self.assertFalse(p["production_certified"])

    def test_completed_owner_receipt_cannot_fall_through_to_rerun(self):
        st = state()
        st["operational_selection"][KEY]["selection_class"] = "PROVISIONAL_OWNER_DISPATCH"
        st["operational_selection"][KEY]["completion"] = {"head": A}
        p = m.selected_owner_dispatch(SPEC, st, {}, [], "construct", Path("."), Path("."), lambda *_: False, lambda *_: False)
        self.assertIn("OWNER_COMPLETION_RECEIPT_NOT_VERIFIED", p["holds"])
        self.assertNotIn("invocation_plan", p)
        self.assertFalse(p["execution_authorized"])


class PhasedOwnerCourt(unittest.TestCase):
    def test_selected_phase_only_and_no_new_grant(self):
        import tempfile
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):
                return subprocess.check_output(["git","-C",tmp,*args],text=True,stderr=subprocess.PIPE).strip()
            git("init","-q")
            git("config","user.name","fixture")
            git("config","user.email","fixture@example.invalid")
            entry="tools/pyat_src04_original_preparation.py"
            (root/"tools").mkdir()
            (root/entry).write_text("# fixture\n")
            git("add",entry);git("commit","-qm","fixture")
            head,tree,blob=git("rev-parse","HEAD"),git("rev-parse","HEAD^{tree}"),git("rev-parse","HEAD:"+entry)
            st=state()
            st["operational_selection"]={}
            p={"path":str(root/"provider.py"),"sha256":"f"*64}
            c=copy.deepcopy(CLOSURE)
            c.update(implementation_sha=head,tree_sha=tree,entrypoint=entry,entrypoint_blob=blob,
                dependencies={"whole_checkout_tree":tree},runtime_config_sha256="e"*64,
                source_class="ORIGINAL_SOURCE",operation="source-to-C11",
                owner_gate="fixture",host_scope="TEST_ONLY",execution_protocol=m.PHASED_PROTOCOL,
                phases=["prepare","reopen"],phase_providers={"prepare":p,"reopen":p},owner_phase_provider=p,
                bound_identity={"source_id":SPEC["source_id"],"qualified_config_file_sha256":"d"*64,
                    "qualified_config_canonical_sha256":"e"*64,"partition_variable":"country",
                    "carrier_directory":str(root/"carriers")})
            key=SPEC["source_id"]+":prepare"
            st["operational_selection"][key]={"closure":c,"owner_receipt":{"fixture":True},
                "selection_class":"PROVISIONAL_OWNER_DISPATCH",
                "selection_authority":"EXISTING_CONSTRUCTION_OWNER_DISPATCH__REPORTED_NOT_NEW_GRANT"}
            calls=[]
            def phase_reader(sel,*_):
                calls.append(sel)
                return {"phase":"reopen","holds":[],"inputs":{
                    "profile_file":str(root/"profile.json"),"profile_sha256":"a"*64,
                    "partition_plan":str(root/"reopen.json"),"partition_plan_sha256":"b"*64}}
            def plan(owner=True,protected=C,events=()):
                return m.selected_owner_dispatch(SPEC,st,{},list(events),"prepare",root,root,
                    lambda *_:owner,phase_reader=phase_reader,protected_reader=lambda:protected)
            a=plan()
            self.assertEqual(a["holds"],[])
            self.assertTrue(a["invocation_ready"])
            self.assertEqual(a["invocation_plan"][0]["phase"],"reopen")
            self.assertIn("--require-whole-wave",a["invocation_plan"][0]["argv"])
            self.assertFalse(a["execution_authorized"])
            self.assertFalse(a["production_certified"])
            self.assertEqual(len(calls),1)
            for owner,protected,events in ((False,C,()),(True,B,()),(True,C,(event("defect",head,scope={"source_id":SPEC["source_id"],"mode":"prepare","operation":"source-to-C11"}),))):
                a=plan(owner,protected,events)
                self.assertTrue(a["holds"])
                self.assertNotIn("invocation_plan",a)
                self.assertFalse(a["invocation_ready"])
            self.assertEqual(len(calls),1)
            a=m.selected_owner_dispatch(SPEC,st,{},[],"prepare",root,root,lambda *_:True,
                phase_reader=lambda *_:{"phase":"reopen","holds":["NO_INDEPENDENT_PIN"]},
                protected_reader=lambda:C)
            self.assertIn("OWNER_PHASE_HOLD:NO_INDEPENDENT_PIN",a["holds"])
            self.assertNotIn("invocation_plan",a)
            a=m.selected_owner_dispatch(SPEC,st,{},[],"prepare",root,root,lambda *_:True,
                phase_reader=lambda *_:{"phase":"reopen","holds":[],"inputs":{"argv":["sh"]}},
                protected_reader=lambda:C)
            self.assertIn("GOLDDUST_OWNER_PHASE_INPUTS_INVALID",a["holds"])
            self.assertNotIn("invocation_plan",a)



    def test_phased_owner_selection_receipt_binds_exact_closure_and_body(self):
        from unittest.mock import patch
        c={"execution_protocol":m.PHASED_PROTOCOL,"implementation_sha":A,"phases":["prepare","reopen"]}
        closure_sha=m.sha_bytes(json.dumps(c,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
        body="Owner selection fixture only\n"+m.OWNER_PHASE_MARKER+closure_sha
        comment={"id":123,"user":{"login":"maidiu"},"author_association":"OWNER",
                 "updated_at":"fixture","body":body}
        receipt={"comment_id":123,"author":"maidiu","updated_at":"fixture",
                 "closure_sha256":closure_sha,"body_sha256":m.sha_bytes(body.encode())}
        with patch.object(m,"gh_json",return_value=comment):
            self.assertTrue(m.current_owner_dispatch(receipt,c))
            self.assertFalse(m.current_owner_dispatch(receipt,c|{"implementation_sha":B}))
        for wrong in (comment|{"body":body+"\nchanged"},comment|{"author_association":"MEMBER"},
                      comment|{"updated_at":"changed"}):
            with patch.object(m,"gh_json",return_value=wrong):
                self.assertFalse(m.current_owner_dispatch(receipt,c))



class SupplementarySourceCourt(unittest.TestCase):
    @staticmethod
    def record():
        return {"identity": {"source_id": "SRC36", "identity_class": "ORIGINAL_SOURCE",
                "source_sha256": "c36c80babbd299858010911231ee6fd3486902ff9446eb65c4ee10ee01cfbb59",
                "family": "Arab Barometer", "wave": "IX",
                "source_artifact_id": "ArabBarometer_WaveIX_English_Dataset_NOV_2026.sav"},
                "declared_shape": {"rows":11264,"columns":844,"physical_slots":844,"partitions":9},
                "metadata_pin": {"file_sha256":"a"*64,"canonical_sha256":"b"*64},
                "admission_status":"CANDIDATE","source_identity_receipt":"TEST_ONLY"}
    def state(self, record=None):
        return {"source_specific":{"SRC36":{"supplementary_metadata":self.record() if record is None else record}},
                "development_frontiers":{}, "operational_selection":{}, "qualification":{},
                "protected_baseline":{"head":C}}
    def test_supplementary_separate_from_original35(self):
        ix = m.load_metadata_index(m.git_bytes(m.INDEX_COMMIT,m.INDEX_PATH))
        for name in ("SRC36","ArabBar9","Arab Barometer Wave IX"):
            spec = m.supplementary_source_spec(name,self.state())
            self.assertEqual(spec["source_id"],"SRC36")
            self.assertEqual(spec["supplementary_admission_status"],"CANDIDATE")
            self.assertFalse(spec["original_source_bodies_read"])
        self.assertEqual(list(ix),[f"SRC{i:02d}" for i in range(1,36)])
        for name in ("SRC37","SRC07","ArabBar8"):
            with self.assertRaises(m.ResolveRefusal):
                m.supplementary_source_spec(name,self.state())
        with self.assertRaises(m.ResolveRefusal):
            m.supplementary_source_spec("SRC36",{})
    def test_exact_source_geometry_and_pins(self):
        for key,value in (("source_id","SRC07"),("wave","VIII"),("source_sha256","0"*64),
                          ("identity_class","TEST_ONLY"),("source_artifact_id","foreign.sav")):
            r=self.record();r["identity"][key]=value
            with self.assertRaises(m.ResolveRefusal):
                m.supplementary_source_spec("SRC36",self.state(r))
        for key,value in (("rows",11263),("columns",1211),("physical_slots",843),("partitions",10)):
            r=self.record();r["declared_shape"][key]=value
            with self.assertRaises(m.ResolveRefusal):
                m.supplementary_source_spec("SRC36",self.state(r))
        for key,value in (("admission_status","READY"),("source_identity_receipt",""),("metadata_pin",{})):
            r=self.record();r[key]=value
            with self.assertRaises(m.ResolveRefusal):
                m.supplementary_source_spec("SRC36",self.state(r))
    def test_candidate_cannot_dispatch_and_received_is_not_selection(self):
        from unittest.mock import patch
        from contextlib import redirect_stdout
        import io
        for status in ("CANDIDATE","RECEIVED"):
            r=self.record();r["admission_status"]=status;st=self.state(r)
            out=io.StringIO()
            with patch.object(m,"load_metadata_index",return_value={}), patch.object(m,"git_bytes",return_value=b""), \
                 patch.object(m,"load_operation_state",return_value=st), patch.object(m,"read_live",return_value=({},[])), \
                 patch.object(m,"gh_json",return_value={"commit":{"sha":C}}), \
                 patch.object(m,"selected_owner_dispatch") as dispatch, \
                 patch("sys.argv",["resolve_config.py","--operation","source-to-C11","--source","SRC36","--mode","prepare"]), redirect_stdout(out):
                self.assertEqual(m.operational_main(),2)
                dispatch.assert_not_called()
            result=json.loads(out.getvalue())
            self.assertFalse(result["execution_authorized"])
            self.assertIn("SRC36_SOURCE_IDENTITY_ADMISSION_NOT_RECEIVED" if status=="CANDIDATE" else
                          "OWNER_SELECTED_OPERATIONAL_CLOSURE_NOT_ESTABLISHED",result["holds"])

if __name__ == "__main__":
    unittest.main()
