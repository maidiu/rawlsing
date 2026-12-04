from __future__ import annotations

import dataclasses
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd
import pyreadstat

from rawlsing_next.pre553_r157_projection_adapter import (
    canonical_config_hash,
    load_source_config,
)
from rawlsing_next.pre553_source_mapping_metadata import (
    COMPILER_ID,
    compile_source_mapping_successor,
    serialize_source_config,
)
from rawlsing_next.tests.test_pyat940_s1b_support import make_config
from tools.pyat_src35_wvs7_local_c11 import (
    LOCAL_CONSTRUCTION_PURPOSE,
    LOCAL_CONSUMER_USE,
    LOCAL_SEMANTIC_SCOPE,
    REQUIRED_OPERATIONS,
    RETENTION_LIMITS,
    RunnerPaths,
    RunnerPolicy,
    _load_context,
    _sha256_file,
    supervise,
)


class WVS7LocalC11RunnerSourcefreeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="src35-c11-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.source = self.base / "fixture.sav"
        self.config_path = self.base / "config.json"
        self.codebook = self.base / "codebook.csv"
        self.decision_path = self.base / "decision.json"
        self.output = self.base / "private" / "estate"
        self.events = self.base / "events.jsonl"

        frame = pd.DataFrame({
            "q101": [1.0, 7.0, 1.0, 7.0, 0.0, 1.0],
            "country": [1.0, 2.0, 1.0, 2.0, 1.0, 2.0],
        })
        pyreadstat.write_sav(frame, str(self.source))
        source_sha = _sha256_file(self.source)
        # 7.0 is present in the physical source but deliberately absent from
        # the response-value map, matching a genuinely unlabelled observed
        # WVS7 value. Preparation must preserve it as INVALID_UNRESOLVED.
        document = make_config(
            source_format="SAV", active_source_sha256=source_sha,
            row_count=len(frame), keyed=True, values=(0.0, 1.0),
            original=True,
        )
        # This fixture has observations but deliberately no promoted
        # source/routing/coordinate interpretation authority. Keep the
        # fixture's mapping authority only for its own canonical test values.
        for snapshot in document["authority"]["snapshots"]:
            if snapshot["authority_id"] not in {
                "S1B-MAPPING-AUTH", "S1B-REPLAY-AUTH",
            }:
                snapshot["typed_state"] = "DEFER"
                snapshot["decision_state"] = "DEFER"
        self.config_path.write_text(json.dumps(document, sort_keys=True) + "\n")
        loaded = load_source_config(self.config_path)
        config_file_sha = _sha256_file(self.config_path)
        config_canonical_sha = canonical_config_hash(loaded)
        self.codebook.write_text("sourcefree fixture\n")
        codebook_sha = _sha256_file(self.codebook)

        self.policy = RunnerPolicy(
            source_id=loaded.source_id,
            source_sha256=source_sha,
            source_bytes=self.source.stat().st_size,
            source_rows=len(frame),
            source_columns=len(frame.columns),
            source_path=str(self.source),
            config_path=str(self.config_path),
            config_file_sha256=config_file_sha,
            config_canonical_sha256=config_canonical_sha,
            config_blob_sha=None,
            codebook_path=str(self.codebook),
            codebook_sha256=codebook_sha,
            decision_path=str(self.decision_path),
            country_variable="country",
            default_private_output=str(self.output),
        )
        self._write_decision()

    def _write_decision(self, *, revoked: bool = False) -> None:
        document = {
            "schema": self.policy.decision_schema,
            "issuer": self.policy.decision_issuer,
            "decision": self.policy.decision_value,
            "currentness": self.policy.decision_currentness,
            "revoked": revoked,
            "revoked_at": None,
            "revocation_state": None,
            "host": "sourcefree-fixture-host",
            "issued_at": "SOURCEFREE_TEST_ONLY",
            "source": {
                "source_id": self.policy.source_id,
                "sha256": self.policy.source_sha256,
                "bytes": self.policy.source_bytes,
                "rows": self.policy.source_rows,
                "columns": self.policy.source_columns,
                "path": self.policy.source_path,
            },
            "configuration": {
                "file_sha256": self.policy.config_file_sha256,
                "canonical_sha256": self.policy.config_canonical_sha256,
                "blob_sha": None,
            },
            "codebook": {
                "path": self.policy.codebook_path,
                "sha256": self.policy.codebook_sha256,
            },
            "authorized_operations": list(REQUIRED_OPERATIONS),
            "retention_export_limits": dict(RETENTION_LIMITS),
        }
        self.decision_path.write_text(json.dumps(document, sort_keys=True) + "\n")
        self.decision_path.chmod(0o600)

    def test_full_restartable_path_preserves_held_states_and_artifact_bytes(self) -> None:
        paths = RunnerPaths.from_root(self.output)
        first = supervise("construct", self.policy, paths, sample_seconds=0.05)
        self.assertEqual(first["exit_code"], 0, first)
        self.assertEqual(first["source_rows_processed"], 6)
        progress = self.output / "progress.jsonl"
        rows = [json.loads(line) for line in progress.read_text().splitlines()]
        self.assertTrue(any(row.get("phase") == "SOURCE_SCAN_PROGRESS" for row in rows))

        # Re-running construction reuses the exact receipts and carrier bytes.
        carriers_before = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (self.output / "countries").glob("*.sqlite")
        }
        second = supervise("construct", self.policy, paths, sample_seconds=0.05)
        self.assertEqual(second["exit_code"], 0, second)
        carriers_after = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (self.output / "countries").glob("*.sqlite")
        }
        self.assertEqual(carriers_after, carriers_before)

        prepared = supervise("prepare", self.policy, paths, sample_seconds=0.05)
        self.assertEqual(prepared["exit_code"], 0, prepared)
        reopened = supervise("reopen", self.policy, paths, sample_seconds=0.05)
        self.assertEqual(reopened["exit_code"], 0, reopened)
        summary = json.loads((self.output / "reopen_summary.json").read_text())
        self.assertEqual(summary["source_rows"], 6)
        self.assertFalse(summary["analysis_authority_issued"])
        self.assertFalse(summary["query_executed"])
        for authority_id in (
            "S1B-SOURCE-AUTH", "S1B-TOPOLOGY-AUTH", "S1B-COORD-AUTH",
            "S1B-ROUTING-AUTH", "S1B-PROJECTION-AUTH",
        ):
            self.assertEqual(summary["authority_states"][authority_id], "DEFER")
        headers_before = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (self.output / "preparations").glob("*.headers.gz")
        }
        reopened_again = supervise("reopen", self.policy, paths, sample_seconds=0.05)
        self.assertEqual(reopened_again["exit_code"], 0, reopened_again)
        headers_after = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (self.output / "preparations").glob("*.headers.gz")
        }
        self.assertEqual(headers_after, headers_before)

    def _mapping_successor_policy(self) -> RunnerPolicy:
        parent = json.loads(self.config_path.read_text())
        row = {
            "source": "World Values Survey",
            "wave": "Wave 7",
            "var_name": "q101",
            "native_value_labels_json": json.dumps({
                "1.0": "one", "7.0": "DK",
            }),
            "native_missing_kind": "none",
            "native_missing_values_json": "[]",
            "native_missing_declarations_json": json.dumps({
                "raw_type": 0, "kind": "none", "values": [],
            }),
            "special_state_dispositions_json": "{}",
            "csv_only_labels_json": "[]",
            "native_source_issues_json": "[]",
        }
        country_row = {
            "source": "World Values Survey",
            "wave": "Wave 7",
            "var_name": "country",
            "native_value_labels_json": "{}",
            "native_missing_kind": "none",
            "native_missing_values_json": "[]",
            "native_missing_declarations_json": json.dumps({
                "raw_type": 0, "kind": "none", "values": [],
            }),
            "special_state_dispositions_json": "{}",
            "csv_only_labels_json": "[]",
            "native_source_issues_json": "[]",
        }
        successor = compile_source_mapping_successor(
            parent,
            [row, country_row],
            codebook_sha256=self.policy.codebook_sha256,
            parent_file_sha256=self.policy.config_file_sha256,
            expected_parent_file_sha256=self.policy.config_file_sha256,
            expected_parent_canonical_sha256=self.policy.config_canonical_sha256,
            expected_source_id=self.policy.source_id,
            expected_source_sha256=self.policy.source_sha256,
            expected_codebook_sha256=self.policy.codebook_sha256,
        )
        successor_path = self.base / "successor.json"
        successor_path.write_bytes(serialize_source_config(successor.document))
        derivation_path = self.base / "successor.derivation.json"
        derivation_path.write_text(
            json.dumps(successor.derivation, indent=2, sort_keys=True) + "\n"
        )
        return dataclasses.replace(
            self.policy,
            config_successor_path=str(successor_path),
            config_successor_file_sha256=hashlib.sha256(
                successor_path.read_bytes()).hexdigest(),
            config_successor_canonical_sha256=successor.canonical_sha256,
            mapping_compiler_id=COMPILER_ID,
            mapping_compilation_id=successor.derivation["mapping_compilation_id"],
            mapping_derivation_path=str(derivation_path),
            mapping_derivation_sha256=hashlib.sha256(
                derivation_path.read_bytes()).hexdigest(),
        )

    def test_mapping_successor_chain_is_proved_and_unresolved_reopens(self) -> None:
        policy = self._mapping_successor_policy()
        paths = RunnerPaths.from_root(self.output)
        context = _load_context(policy, paths)
        self.assertIsNot(context.config, context.parent_config)
        self.assertEqual(
            context.config_chain["successor"]["mapping_compiler_id"],
            COMPILER_ID,
        )
        built = supervise("construct", policy, paths, sample_seconds=0.05)
        self.assertEqual(built["exit_code"], 0, built)
        prepared = supervise("prepare", policy, paths, sample_seconds=0.05)
        self.assertEqual(prepared["exit_code"], 0, prepared)
        reopened = supervise("reopen", policy, paths, sample_seconds=0.05)
        self.assertEqual(reopened["exit_code"], 0, reopened)
        summary = json.loads((self.output / "reopen_summary.json").read_text())
        self.assertEqual(summary["source_rows"], 6)
        self.assertEqual(
            summary["config_file_sha256"], policy.config_successor_file_sha256,
        )
        self.assertEqual(
            summary["config_parent_file_sha256"], policy.config_file_sha256,
        )
        self.assertEqual(summary["mapping_compiler_id"], COMPILER_ID)
        # The unlabelled observed 7 values were carried, not refused.
        receipts = list((self.output / "prepare_receipts").glob("*.prepare.json"))
        self.assertEqual(len(receipts), 2)
        original = Path(policy.config_successor_path).read_bytes()
        Path(policy.config_successor_path).write_bytes(original + b" ")
        with self.assertRaises(Exception):
            _load_context(policy, RunnerPaths.from_root(self.output))

    def test_decision_revocation_changed_config_and_source_refuse(self) -> None:
        context = _load_context(self.policy, RunnerPaths.from_root(self.output))
        self._write_decision(revoked=True)
        with self.assertRaises(Exception):
            context.resolver.require_current()

        self._write_decision()
        context = _load_context(self.policy, RunnerPaths.from_root(self.output))
        original_config = self.config_path.read_bytes()
        self.config_path.write_bytes(original_config + b" ")
        with self.assertRaises(Exception):
            context.resolver.require_current()

        self.config_path.write_bytes(original_config)
        context = _load_context(self.policy, RunnerPaths.from_root(self.output))
        original_source = self.source.read_bytes()
        self.source.write_bytes(original_source + b"x")
        with self.assertRaises(Exception):
            context.resolver.require_current()



class GoldDustBoundProfileReceivingTests(unittest.TestCase):
    """B: exercise the actual common dispatcher, not the legacy WVS wrapper.

    Every source and authority callback in this class is generated TEST ONLY.
    No original survey, real grant, or original-source query is used.
    """
    def test_provider_executes_exact_pinned_source_not_stale_pyc(self):
        import os
        import py_compile
        from tools.pyat_src04_original_preparation import load_provider
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "provider.py"
            stale = b'def bind_construction(**kw): return "STALE"\n'
            fresh = b'def bind_construction(**kw): return "FRESH"\n'
            # Both byte strings have identical length and timestamp.
            path.write_bytes(stale)
            os.utime(path, (1700000000, 1700000000))
            py_compile.compile(str(path), doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
            path.write_bytes(fresh)
            os.utime(path, (1700000000, 1700000000))
            pin = hashlib.sha256(fresh).hexdigest()
            provider = load_provider(path, pin, entrypoint="bind_construction")
            self.assertEqual(provider.bind_construction(), "FRESH")
            with self.assertRaisesRegex(RuntimeError, "INDEPENDENT_PROVIDER_SHA_MISMATCH"):
                load_provider(path, hashlib.sha256(stale).hexdigest(),
                              entrypoint="bind_construction")

    def test_common_roster_rejects_same_width_wrong_inventory_and_mixed_metadata(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from rawlsing_next import pre553_country_numeric_carrier as carrier
        from tools.pyat_src04_original_preparation import authenticate_carrier_roster
        config = SimpleNamespace(active_source_sha256="a"*64, active_row_count=2,
            document={"physical_slots":[{"ordinal":1,"name":"x"},{"ordinal":2,"name":"country"}],
                      "respondents":{}})
        def receipt(value, metadata):
            return carrier.CountryReceipt("a"*64, metadata, 2, "country",
                carrier.canonical_json(carrier._CODEC.encode(float(value))), 1, "c"*64, 1)
        class Reader:
            variables={1:"x",2:"country"}
            def __init__(self,path,receipt,*,require_current):
                self.path=path
                require_current()
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def row_ordinals(self):return (self.path,)
        pairs=[(1,receipt(1,"b"*64)),(2,receipt(2,"b"*64))]
        with patch.object(carrier,"CountryReader",Reader):
            index,_=authenticate_carrier_roster(config,pairs,partition_variable="country",
                        source_current=lambda:True)
            self.assertEqual(len(index),2)
            Reader.variables={1:"not-x",2:"country"}
            with self.assertRaisesRegex(RuntimeError,"COUNTRY_PHYSICAL_INVENTORY_MISMATCH"):
                authenticate_carrier_roster(config,pairs,partition_variable="country",
                                            source_current=lambda:True)
            Reader.variables={1:"x",2:"country"}
            with self.assertRaisesRegex(RuntimeError,"COUNTRY_SOURCE_METADATA_DIGEST_MISMATCH"):
                authenticate_carrier_roster(config,[pairs[0],(2,receipt(2,"d"*64))],
                                            partition_variable="country",source_current=lambda:True)
            calls=iter((True,None,True))
            with self.assertRaisesRegex(RuntimeError,"SOURCE_NOT_CURRENT"):
                authenticate_carrier_roster(config,pairs,partition_variable="country",
                                            source_current=lambda:next(calls))

    def test_common_profile_fresh_process_prepare_reopen_on_generated_sav_and_dta(self):
        import subprocess
        import sys
        from rawlsing_next.pre553_country_numeric_carrier import build_country_set
        from rawlsing_next.pre553_physical_decoder import decode_sav, decode_dta
        from tools.pyat_src04_original_preparation import digest
        repo=Path(__file__).resolve().parents[2]
        head=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
        for ext,writer,decoder in (("sav",pyreadstat.write_sav,decode_sav),
                                   ("dta",pyreadstat.write_dta,decode_dta)):
            with self.subTest(format=ext), tempfile.TemporaryDirectory(prefix="golddust-bound-fixture-") as tmp:
                root=Path(tmp)
                source=root/f"fixture.{ext}"
                writer(pd.DataFrame({"q101":[1.,7.,0.,1.,7.,0.],
                                     "country":[1.,2.,1.,2.,1.,2.]}),str(source))
                config_path=root/"config.json"
                config=make_config(source_format=ext.upper(), active_source_sha256=digest(source),
                    row_count=6,keyed=True,values=(0.,1.),original=True,routing_state="ROUTING_UNKNOWN")
                # Fixture's only positive mapping/replay claims are synthetic.
                for snapshot in config["authority"]["snapshots"]:
                    if snapshot["authority_id"] not in {"S1B-MAPPING-AUTH","S1B-REPLAY-AUTH"}:
                        snapshot["typed_state"]=snapshot["decision_state"]="DEFER"
                config_path.write_text(json.dumps(config,sort_keys=True)+"\n")
                cfg=load_source_config(config_path)
                from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt
                carrier_dir=root/"carriers"
                physical_custody=root/"physical-custody"
                physical_plan=root/"physical-plan.json"
                plan={"schema":"GOLDDUST_BOUND_PHYSICAL_INPUTS@1","source_id":cfg.source_id,
                    "source_path":str(source),"qualified_config_path":str(config_path),
                    "qualified_config_file_sha256":digest(config_path),
                    "qualified_config_canonical_sha256":canonical_config_hash(cfg),
                    "partition_variable":"country","carrier_directory":str(carrier_dir),
                    "receipt_directory":str(physical_custody),
                    "retained_index_path":None,"retained_index_sha256":None}
                physical_provider=root/"physical-provider.py"
                physical_provider.write_text(
                    'import dataclasses\n'
                    'from pathlib import Path\n'
                    'from rawlsing_next.pre553_r157_projection_adapter import source_read_request_from_config,IssuedSourceReadDecision\n'
                    'def bind_physical(*,plan,plan_sha256,config):\n'
                    '    request=source_read_request_from_config(config,host="TEST_ONLY",purpose="TEST_ONLY",consumer_use="TEST_ONLY",semantic_use_scope=("TEST_ONLY",))\n'
                    '    witness=request.metadata_freeze_refs[0]\n'
                    '    decision=IssuedSourceReadDecision(**vars(request),decision_ref=witness,source_permission_refs=(witness,),effective_interval="TEST_ONLY",currentness="CURRENT_GRANTED",revocation_ref=None,retention_export_limits={"retention":"TEST_ONLY"})\n'
                    '    class Resolver:\n'
                    '        def resolve_current(self,actual):\n'
                    '            assert actual==request\n'
                    '            return dataclasses.replace(decision,currentness="REVOKED") if Path(__file__).with_name("physical-revoked").exists() else decision\n'
                    '    return request,Resolver(),lambda: True\n')
                def physical(doc,ok=True):
                    physical_plan.write_text(json.dumps(doc,sort_keys=True))
                    p=subprocess.run([sys.executable,"-m","tools.pyat_src04_original_preparation",
                        "build-physical","--expected-head",head,"--physical-plan",str(physical_plan),
                        "--physical-plan-sha256",digest(physical_plan),"--construction-provider",str(physical_provider),
                        "--construction-provider-sha256",digest(physical_provider)],
                        cwd=repo,text=True,capture_output=True,timeout=120)
                    if ok:self.assertEqual(p.returncode,0,p.stdout+p.stderr)
                    else:self.assertNotEqual(p.returncode,0,p.stdout+p.stderr)
                    return p
                (root/"physical-revoked").touch()
                self.assertIn("SOURCE_READ_NOT_CURRENT",physical(plan,ok=False).stderr)
                self.assertFalse(carrier_dir.exists())
                (root/"physical-revoked").unlink()
                self.assertIn("BOUND_PHYSICAL_OUTPUT_ALIASES_INPUT",
                    physical(plan|{"receipt_directory":str(root)},ok=False).stderr)
                self.assertFalse(carrier_dir.exists())
                result=json.loads(physical(plan).stdout.splitlines()[-1])
                self.assertEqual((result["countries"],result["source_rows"]),(2,6))
                index=physical_custody/"country_receipts.json"
                self.assertEqual(result["receipt_index_sha256"],digest(index))
                pairs=[(carrier_dir/item["path"],CountryReceipt(**item["receipt"]))
                       for item in json.loads(index.read_text())["receipts"]]
                self.assertEqual(len(pairs),2)
                self.assertEqual(sum(r.country_rows for _,r in pairs),6)
                before_physical={p:digest(p) for p,_ in pairs}
                resumed=json.loads(physical(plan|{"receipt_directory":str(root/"physical-resume"),
                    "retained_index_path":str(index),"retained_index_sha256":digest(index)}).stdout.splitlines()[-1])
                self.assertEqual(resumed["reused_countries"],2)
                self.assertEqual(before_physical,{p:digest(p) for p,_ in pairs})
                # A: independently exercise partial, not just complete, retained estate.
                import shutil
                partial_root=root/"partial-carriers"
                partial_root.mkdir(mode=0o700)
                first=sorted(json.loads(index.read_text())["receipts"],key=lambda x:x["path"])[0]
                first_path=partial_root/first["path"]
                shutil.copyfile(carrier_dir/first["path"],first_path)
                first_path.chmod(0o600)
                first_bytes=digest(first_path)
                partial_index=root/"partial-index.json"
                partial_index.write_text(json.dumps({"receipts":[first]},sort_keys=True))
                partial_plan=plan|{"carrier_directory":str(partial_root),
                    "receipt_directory":str(root/"partial-resume"),
                    "retained_index_path":str(partial_index),
                    "retained_index_sha256":digest(partial_index)}
                resumed=json.loads(physical(partial_plan).stdout.splitlines()[-1])
                self.assertEqual((resumed["reused_countries"],resumed["countries"],resumed["source_rows"]),(1,2,6))
                self.assertEqual(digest(first_path),first_bytes)
                new_index=root/"partial-resume"/"country_receipts.json"
                new_entries=json.loads(new_index.read_text())["receipts"]
                self.assertEqual(len(new_entries),2)
                self.assertIn(first,new_entries)
                for item in new_entries:
                    self.assertEqual(digest(partial_root/item["path"]),item["receipt"]["sha256"])
                # A partial index is not permission to adopt an unreceipted file.
                rejected=physical(partial_plan|{"receipt_directory":str(root/"partial-refuse")},ok=False)
                self.assertIn("BOUND_PHYSICAL_UNRECEIPTED_OR_MISSING_CARRIER",rejected.stderr)
                # A missing partition is not silently discarded or assigned.
                held_source=root/f"held.{ext}"
                writer(pd.DataFrame({"q101":[1.,7.,0.,1.,7.,0.],
                                     "country":[1.,2.,float("nan"),2.,1.,2.]}),str(held_source))
                held_config=make_config(source_format=ext.upper(),active_source_sha256=digest(held_source),
                    row_count=6,keyed=True,values=(0.,1.),original=True,routing_state="ROUTING_UNKNOWN")
                for snapshot in held_config["authority"]["snapshots"]:
                    if snapshot["authority_id"] not in {"S1B-MAPPING-AUTH","S1B-REPLAY-AUTH"}:
                        snapshot["typed_state"]=snapshot["decision_state"]="DEFER"
                held_config_path=root/"held-config.json"
                held_config_path.write_text(json.dumps(held_config,sort_keys=True)+"\n")
                held_cfg=load_source_config(held_config_path)
                held_root=root/"held-carriers"
                held_custody=root/"held-custody"
                held_plan=plan|{"source_path":str(held_source),
                    "source_id":held_cfg.source_id,"qualified_config_path":str(held_config_path),
                    "qualified_config_file_sha256":digest(held_config_path),
                    "qualified_config_canonical_sha256":canonical_config_hash(held_cfg),
                    "carrier_directory":str(held_root),"receipt_directory":str(held_custody)}
                rejected=physical(held_plan,ok=False)
                self.assertIn("HELD_UNPARTITIONED_SOURCE_ROWS",rejected.stderr)
                held=json.loads((held_custody/"held_partition.receipt.json").read_text())
                self.assertEqual(held["phase"],"HELD_UNPARTITIONED_SOURCE_ROWS")
                self.assertEqual(sum(held["held"].values()),1)
                self.assertEqual(held["source_rows"],6)
                self.assertEqual(list(held_root.iterdir()),[])
                self.assertFalse((held_custody/"country_receipts.json").exists())
                profile={"schema":"GOLDDUST_BOUND_SOURCE_INPUTS@1","source_id":cfg.source_id,
                    "qualified_config_path":str(config_path),"qualified_config_file_sha256":digest(config_path),
                    "qualified_config_canonical_sha256":canonical_config_hash(cfg),
                    "receipt_index_path":str(index),"receipt_index_sha256":digest(index),
                    "carrier_directory":str(carrier_dir),"partition_variable":"country"}
                profile_path=root/"profile.json"
                profile_path.write_text(json.dumps(profile,sort_keys=True))
                provider=root/"sourcefree_provider.py"
                provider.write_text(
                    'from pathlib import Path\n'
                    'def bind_construction(*,profile,profile_sha256,config):\n'
                    '    assert profile_sha256 == '+repr(digest(profile_path))+'\n'
                    '    assert config.active_source_sha256 == '+repr(digest(source))+'\n'
                    '    def current(): return not Path(__file__).with_name("revoked").exists()\n'
                    '    def retention(**kw):\n'
                    '        assert kw["receipt"].source_sha256 == config.active_source_sha256\n'
                    '        assert kw["projection"].expected_source_sha256 == config.active_source_sha256\n'
                    '        return current\n'
                    '    return current,retention\n')
                selected=pairs[0][1]
                pin=root/"custody"/"pin.json"
                prep=root/"preparation"
                args=["--expected-head",head,"--profile-file",str(profile_path),"--profile-sha256",digest(profile_path),
                      "--construction-provider",str(provider),"--construction-provider-sha256",digest(provider),
                      "--partition-key",selected.country_key,"--private-output",str(prep),"--pin-file",str(pin)]
                def call(phase,*extra,ok=True):
                    p=subprocess.run([sys.executable,"-m","tools.pyat_src04_original_preparation",phase,*args,*extra],
                                     cwd=repo,text=True,capture_output=True,timeout=120)
                    if ok:self.assertEqual(p.returncode,0,p.stdout+p.stderr)
                    else:self.assertNotEqual(p.returncode,0,p.stdout+p.stderr)
                    return p
                before={p:digest(p) for p,_ in pairs}
                self.assertIn("WHOLE_WAVE_REQUIRES_PINNED_BATCH_PLAN",
                    call("prepare","--require-whole-wave",ok=False).stderr)
                self.assertFalse(prep.exists())
                result=json.loads(call("prepare").stdout.splitlines()[-1])
                self.assertEqual(result["phase"],"I02_PREPARE_EXECUTED__NO_INVESTIGATION")
                prepare_receipt=prep/"prepare.receipt.json"
                receipts=["--pin-sha256",digest(pin),"--save-receipt-sha256",digest(prepare_receipt)]
                call("reopen","--pin-sha256","0"*64,"--save-receipt-sha256",digest(prepare_receipt),ok=False)
                # Independently pinned but inconsistent receipt must not be accepted.
                old_bytes=prepare_receipt.read_bytes()
                altered=json.loads(old_bytes);altered["pin_sha256"]="f"*64
                prepare_receipt.write_text(json.dumps(altered,sort_keys=True))
                rejected=call("reopen","--pin-sha256",digest(pin),"--save-receipt-sha256",
                              digest(prepare_receipt),ok=False)
                self.assertIn("PREPARATION_RECEIPT_PIN_BINDING_MISMATCH",rejected.stderr)
                prepare_receipt.write_bytes(old_bytes)
                (root/"revoked").touch()
                rejected=call("reopen",*receipts,ok=False)
                self.assertIn("BOUND_SOURCE_AUTHORITY_NOT_CURRENT",rejected.stderr)
                (root/"revoked").unlink()
                reopened=json.loads(call("reopen",*receipts).stdout.splitlines()[-1])
                self.assertEqual(result["release_identity"],reopened["release_identity"])
                self.assertEqual(result["preparation_sha256"],reopened["preparation_sha256"])
                self.assertEqual(result["pin_sha256"],reopened["pin_sha256"])
                self.assertEqual(before,{p:digest(p) for p,_ in pairs})
                self.assertFalse(reopened["investigation_executed"])

                # Same common CLI now prepares and reopens a complete two-country
                # wave from one independently pinned execution plan per phase.
                # The source and provider are still generated TEST_ONLY.
                common=args[:args.index("--partition-key")]
                plan_path=root/"partition-plan.json"
                entries=[{"partition_key":r.country_key,
                          "private_output":str(root/f"batch-{i}"),
                          "pin_file":str(root/"batch-custody"/f"pin-{i}.json"),
                          "pin_sha256":None,"save_receipt_sha256":None}
                         for i,(_,r) in enumerate(pairs)]
                def batch(phase,items,ok=True):
                    plan_path.write_text(json.dumps({"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1",
                        "profile_sha256":digest(profile_path),"phase":phase,"partitions":items},sort_keys=True))
                    p=subprocess.run([sys.executable,"-m","tools.pyat_src04_original_preparation",phase,*common,
                        "--partition-plan",str(plan_path),"--partition-plan-sha256",digest(plan_path),
                        "--require-whole-wave"],
                        cwd=repo,text=True,capture_output=True,timeout=120)
                    if ok:self.assertEqual(p.returncode,0,p.stdout+p.stderr)
                    else:self.assertNotEqual(p.returncode,0,p.stdout+p.stderr)
                    return p
                # Exact actual metadata-only preparation court uses both native parsers.
                from tools.pyat_src04_original_preparation import inspect_bound_inputs
                plan_path.write_text(json.dumps({"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1",
                    "profile_sha256":digest(profile_path),"phase":"prepare","partitions":entries},sort_keys=True))
                inspection=inspect_bound_inputs(profile_path,digest(profile_path),plan_path,digest(plan_path))
                self.assertEqual((inspection["partitions"],inspection["rows"]),(2,6))
                self.assertFalse(inspection["physical_bytes_authenticated"])
                stale=json.loads(plan_path.read_text());stale["profile_sha256"]="0"*64
                stale_path=root/"stale-plan.json";stale_path.write_text(json.dumps(stale))
                with self.assertRaisesRegex(RuntimeError,"BOUND_PARTITION_PLAN_SCOPE_MISMATCH"):
                    inspect_bound_inputs(profile_path,digest(profile_path),stale_path,digest(stale_path))
                self.assertIn("WHOLE_WAVE_PLAN_DOES_NOT_COVER_AUTHENTICATED_ROSTER",
                    batch("prepare",entries[:1],ok=False).stderr)
                self.assertFalse(Path(entries[0]["private_output"]).exists())
                overlapping=[entries[0],entries[1]|{"private_output":entries[0]["private_output"]}]
                self.assertIn("OVERLAPPING_BOUND_PARTITION_CUSTODY",batch("prepare",overlapping,ok=False).stderr)
                nested_pins=[entries[0],entries[1]|{"pin_file":str(Path(entries[0]["pin_file"])/"nested.json")}]
                self.assertIn("OVERLAPPING_BOUND_PARTITION_CUSTODY",batch("prepare",nested_pins,ok=False).stderr)
                invalid_later=[entries[0],entries[1]|{"private_output":str(carrier_dir/"forbidden")}]
                self.assertIn("PRIVATE_PREPARATION_MUST_NOT_REPLACE_EXISTING_INPUTS",batch("prepare",invalid_later,ok=False).stderr)
                self.assertFalse(Path(entries[0]["private_output"]).exists())
                self.assertFalse(Path(entries[0]["pin_file"]).exists())
                alias_later=[entries[0],entries[1]|{"pin_file":str(config_path)}]
                self.assertIn("PRIVATE_PREPARATION_MUST_NOT_REPLACE_EXISTING_INPUTS",batch("prepare",alias_later,ok=False).stderr)
                self.assertFalse(Path(entries[0]["private_output"]).exists())
                result=json.loads(batch("prepare",entries).stdout.splitlines()[-1])
                self.assertEqual((result["partition_count"],result["rows"]),(2,6))
                prior=[]
                for item in entries:
                    prep_receipt=Path(item["private_output"])/"prepare.receipt.json"
                    prior.append(json.loads(prep_receipt.read_text()))
                    item["pin_sha256"]=digest(Path(item["pin_file"]))
                    item["save_receipt_sha256"]=digest(prep_receipt)
                result=json.loads(batch("reopen",entries).stdout.splitlines()[-1])
                self.assertEqual((result["partition_count"],result["rows"]),(2,6))
                for i,item in enumerate(entries):
                    reopened=json.loads((Path(item["private_output"])/"reopen.receipt.json").read_text())
                    self.assertEqual(prior[i]["release_identity"],reopened["release_identity"])
                    self.assertEqual(prior[i]["pin_sha256"],reopened["pin_sha256"])
                    self.assertEqual(prior[i]["preparation_sha256"],reopened["preparation_sha256"])
                self.assertEqual(before,{p:digest(p) for p,_ in pairs})


                # A whole-wave phase can fail after a completed partition.
                # Exercise actual partial preparation/reopen and explicit owner
                # custody recovery without replacing any prior receipt or pin.
                recovery=[{"partition_key":r.country_key,
                    "private_output":str(root/f"recovery-{i}"),
                    "pin_file":str(root/"recovery-custody"/f"pin-{i}.json"),
                    "pin_sha256":None,"save_receipt_sha256":None}
                    for i,(_,r) in enumerate(pairs)]
                later=Path(recovery[1]["private_output"])
                later.mkdir(mode=0o700)
                blocker=later/"prepare.receipt.json"
                blocker.write_text("TEST_ONLY_UNRECEIPTED")
                first=Path(recovery[0]["private_output"])
                self.assertIn("UNRECEIPTED_OR_ALREADY_EXISTING_PREPARATION",
                    batch("prepare",recovery,ok=False).stderr)
                self.assertTrue((first/"prepare.receipt.json").is_file())
                self.assertEqual(blocker.read_text(),"TEST_ONLY_UNRECEIPTED")
                blocker.unlink()  # remove only the deliberately created fixture obstruction
                retained={p:digest(p) for p in first.iterdir()}
                retained[Path(recovery[0]["pin_file"])]=digest(Path(recovery[0]["pin_file"]))
                self.assertIn("UNRECEIPTED_OR_ALREADY_EXISTING_PREPARATION",
                    batch("prepare",recovery,ok=False).stderr)
                recovery[0]["pin_sha256"]=retained[Path(recovery[0]["pin_file"])]
                self.assertIn("EXACT_PAIRED_RETAINED_PREPARATION_PINS_REQUIRED",
                    batch("prepare",recovery,ok=False).stderr)
                recovery[0]["save_receipt_sha256"]=retained[first/"prepare.receipt.json"]
                wrong=[recovery[0]|{"pin_sha256":"0"*64},recovery[1]]
                self.assertIn("INDEPENDENT_FILE_PIN_MISMATCH",batch("prepare",wrong,ok=False).stderr)
                self.assertFalse((later/"prepare.receipt.json").exists())
                resumed=json.loads(batch("prepare",recovery).stdout.splitlines()[-1])
                self.assertEqual((resumed["new_receipts"],resumed["retained_receipts_revalidated"]),(1,1))
                self.assertEqual(retained,{p:digest(p) for p in retained})
                for item in recovery:
                    item["pin_sha256"]=digest(Path(item["pin_file"]))
                    item["save_receipt_sha256"]=digest(Path(item["private_output"])/"prepare.receipt.json")
                blocker=later/"reopen.receipt.json"
                blocker.write_text("TEST_ONLY_UNRECEIPTED")
                self.assertIn("REOPEN_RECEIPT_ALREADY_EXISTS",batch("reopen",recovery,ok=False).stderr)
                self.assertTrue((first/"reopen.receipt.json").is_file())
                self.assertEqual(blocker.read_text(),"TEST_ONLY_UNRECEIPTED")
                blocker.unlink()
                retained[first/"reopen.receipt.json"]=digest(first/"reopen.receipt.json")
                self.assertIn("REOPEN_RECEIPT_ALREADY_EXISTS",batch("reopen",recovery,ok=False).stderr)
                recovery[0]["reopen_receipt_sha256"]=retained[first/"reopen.receipt.json"]
                wrong=[recovery[0]|{"reopen_receipt_sha256":"0"*64},recovery[1]]
                self.assertIn("INDEPENDENT_FILE_PIN_MISMATCH",batch("reopen",wrong,ok=False).stderr)
                self.assertFalse((later/"reopen.receipt.json").exists())
                resumed=json.loads(batch("reopen",recovery).stdout.splitlines()[-1])
                self.assertEqual((resumed["new_receipts"],resumed["retained_receipts_revalidated"]),(1,1))
                self.assertEqual(retained,{p:digest(p) for p in retained})
                self.assertEqual(before,{p:digest(p) for p,_ in pairs})


                # One operator invocation, actual separate prepare and reopen processes.
                # The generated TEST_ONLY custodian fixture supplies successor pins
                # after prepare. No production permission or independent native issuer.
                from tools.golddust import dispatch, PHASED_PROTOCOL, RUNNER
                phase_entries=[{"partition_key":r.country_key,
                    "private_output":str(root/f"operator-{i}"),
                    "pin_file":str(root/"operator-custody"/f"pin-{i}.json"),
                    "pin_sha256":None,"save_receipt_sha256":None}
                    for i,(_,r) in enumerate(pairs)]
                selected={"owner_receipt":{"grade":"GENERATED_TEST_ONLY"},
                    "closure":{"implementation_sha":head,"entrypoint":"tools/pyat_src04_original_preparation.py",
                    "source_class":"ORIGINAL_SOURCE","operation":"source-to-C11",
                    "execution_protocol":PHASED_PROTOCOL,"phases":["prepare","reopen"],
                    "bound_identity":{k:profile[k] for k in ("source_id","qualified_config_file_sha256",
                        "qualified_config_canonical_sha256","partition_variable","carrier_directory")},
                    "phase_providers":{phase:{"path":str(provider),"sha256":digest(provider)}
                                       for phase in ("prepare","reopen")}}}
                def owner_plan(phase):
                    path=root/f"operator-{phase}.json"
                    path.write_text(json.dumps({"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1",
                        "profile_sha256":digest(profile_path),"phase":phase,"partitions":phase_entries},sort_keys=True))
                    return {"source_id":cfg.source_id,"invocation_ready":True,"invocation_available":True,
                        "holds":[],"selection_class":"PROVISIONAL_OWNER_DISPATCH",
                        "native_authority":"INCUMBENT_OWNER_GATE_REQUIRED","operational_selection":selected,
                        "invocation_plan":[{"phase":phase,"cwd":str(repo),
                            "argv":[sys.executable,"-m",RUNNER,phase,*common,"--partition-plan",str(path),
                                    "--partition-plan-sha256",digest(path),"--require-whole-wave"]}]}
                def fixture_custodian():
                    for item in phase_entries:
                        item["pin_sha256"]=digest(Path(item["pin_file"]))
                        item["save_receipt_sha256"]=digest(Path(item["private_output"])/"prepare.receipt.json")
                    return owner_plan("reopen")
                outcome,code=dispatch(owner_plan("prepare"),repo,resolve_next=fixture_custodian)
                self.assertEqual(code,0,outcome)
                self.assertEqual(outcome["completed_phases"],["prepare","reopen"])
                for item in phase_entries:
                    p=Path(item["private_output"])
                    a=json.loads((p/"prepare.receipt.json").read_text())
                    b=json.loads((p/"reopen.receipt.json").read_text())
                    self.assertEqual(a["release_identity"],b["release_identity"])
                    self.assertEqual(a["preparation_sha256"],b["preparation_sha256"])
                self.assertEqual(before,{p:digest(p) for p,_ in pairs})


                # End-to-end owner-phased physical entrance. The fixture custodian
                # observes each produced receipt then independently supplies the
                # next pinned plan. No survey-specific runtime or real grant.
                full_root=root/"operator-full-carriers"
                full_custody=root/"operator-full-physical-custody"
                full_index=full_custody/"country_receipts.json"
                full_physical=root/"operator-full-physical.json"
                full_plan=plan|{"carrier_directory":str(full_root),"receipt_directory":str(full_custody)}
                full_physical.write_text(json.dumps(full_plan,sort_keys=True))
                full_provider=root/"operator-full-provider.py"
                full_provider.write_text(provider.read_text().replace(
                    'assert profile_sha256 == '+repr(digest(profile_path)),
                    'assert profile["carrier_directory"] == '+repr(str(full_root))))
                selected_full={"owner_receipt":{"grade":"GENERATED_TEST_ONLY"},
                    "closure":{"implementation_sha":head,"entrypoint":"tools/pyat_src04_original_preparation.py",
                    "source_class":"ORIGINAL_SOURCE","operation":"source-to-C11",
                    "execution_protocol":PHASED_PROTOCOL,"phases":["build-physical","prepare","reopen"],
                    "bound_identity":{k:full_plan[k] for k in ("source_id","qualified_config_file_sha256",
                        "qualified_config_canonical_sha256","partition_variable","carrier_directory")},
                    "phase_providers":{"build-physical":{"path":str(physical_provider),"sha256":digest(physical_provider)},
                        **{phase:{"path":str(full_provider),"sha256":digest(full_provider)}
                           for phase in ("prepare","reopen")}}}}
                def full_dispatch_plan(phase,argv):
                    return {"source_id":cfg.source_id,"invocation_ready":True,"invocation_available":True,
                        "holds":[],"selection_class":"PROVISIONAL_OWNER_DISPATCH",
                        "native_authority":"INCUMBENT_OWNER_GATE_REQUIRED","operational_selection":selected_full,
                        "invocation_plan":[{"phase":phase,"cwd":str(repo),
                            "argv":[sys.executable,"-m",RUNNER,phase,"--expected-head",head,*argv]}]}
                full_start=full_dispatch_plan("build-physical",["--physical-plan",str(full_physical),
                    "--physical-plan-sha256",digest(full_physical),"--construction-provider",str(physical_provider),
                    "--construction-provider-sha256",digest(physical_provider)])
                # The synthetic independent custodian holds the digest inventory;
                # the actual common helper, not the fixture, constructs every
                # successive pinned profile/partition plan.
                from tools.pyat_src04_original_preparation import (
                    resolve_owner_bound_phase,materialize_owner_plan,inspect_bound_inputs)
                full_entries=[]
                held_file=root/"fixture-independently-held.json"
                held_file.write_text("{}")
                owner_plan_root=root/"owner-derived-plans"
                owner_digest_root=root/"owner-held-receipt-digests"
                import os
                automatic=(ext=="sav" and bool(os.environ.get("GOLDDUST_JOINED_RESOLVER")))
                full_outputs=root/"operator-full-outputs"
                full_pins=root/"operator-full-pins"
                def fixture_observe(*,include_preparations):
                    pins=json.loads(held_file.read_text())
                    if full_index.is_file():
                        if not automatic:pins[str(full_index)]=digest(full_index)
                        if not full_entries:
                            for item in json.loads(full_index.read_text())["receipts"]:
                                key=item["receipt"]["country_key"]
                                country=hashlib.sha256(key.encode()).hexdigest()
                                full_entries.append({"partition_key":key,
                                    "private_output":str(full_outputs/country),
                                    "pin_file":str(full_pins/(country+".json"))})
                    if include_preparations:
                        for item in full_entries:
                            for p in (Path(item["pin_file"]),Path(item["private_output"])/"prepare.receipt.json"):
                                if p.is_file() and not automatic:
                                    pins[str(p)]=digest(p)
                    held_file.write_text(json.dumps(pins,sort_keys=True))
                def pure_owner_phase():
                    def current():return not (root/"revoked").exists()
                    return resolve_owner_bound_phase(selection=selected_full,current_owner=current,
                        held_sha256=lambda p:json.loads(held_file.read_text()).get(str(p)),
                        materialize_derived=lambda k,d:materialize_owner_plan(owner_plan_root,k,d,current_owner=current),
                        physical_plan_path=full_physical,physical_plan_sha256=digest(full_physical),
                        preparation_root=full_outputs,pin_root=full_pins)
                def raw_dispatch(p):
                    phase=p["phase"]
                    provider_pin=selected_full["closure"]["phase_providers"][phase]
                    args=["--construction-provider",provider_pin["path"],
                          "--construction-provider-sha256",provider_pin["sha256"]]
                    for k,v in p["inputs"].items():args += ["--"+k.replace("_","-"),v]
                    if phase!="build-physical":args.append("--require-whole-wave")
                    return full_dispatch_plan(phase,args)
                # Exact incumbent resolver source is fetched separately by CI.
                # Its real provider subprocess calls the common helper. The
                # owner-held receipt inventory alone is a TEST_ONLY fixture.
                import os, importlib.util
                resolver_path=os.environ.get("GOLDDUST_JOINED_RESOLVER")
                if resolver_path:
                    spec=importlib.util.spec_from_file_location("golddust_joined_resolver",resolver_path)
                    resolver=importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(resolver)
                    full_provider.write_text(full_provider.read_text()+
                        '\ndef resolve_golddust_phase(*,selection,local_root):\n'
                        '    import json\n'
                        '    from tools.pyat_src04_original_preparation import resolve_owner_bound_phase,materialize_owner_plan,read_owner_held_digest\n'
                        '    def current(): return not Path('+repr(str(root/"revoked"))+').exists()\n'
                        '    try:\n'
                        '        return resolve_owner_bound_phase(selection=selection,current_owner=current,\n'
                        '            held_sha256='+('lambda p:read_owner_held_digest(Path('+repr(str(owner_digest_root))+'),p,current_owner=current)' if automatic else 'lambda p:json.loads(Path('+repr(str(held_file))+').read_text()).get(str(p))')+',\n'
                        '            materialize_derived=lambda k,d:materialize_owner_plan(Path('+repr(str(owner_plan_root))+'),k,d,current_owner=current),\n'
                        '            physical_plan_path=Path('+repr(str(full_physical))+'),physical_plan_sha256='+repr(digest(full_physical))+',\n'
                        '            preparation_root=Path('+repr(str(full_outputs))+'),pin_root=Path('+repr(str(full_pins))+'))\n'
                        '    except RuntimeError as exc: return {"holds":[str(exc)]}\n')
                    if automatic:
                        full_provider.write_text(full_provider.read_text()+
                            '\ndef receive_golddust_phase(*,selection,phase,inputs,observed):\n'
                            '    from tools.pyat_src04_original_preparation import receive_owner_completed_phase,hold_owner_digest\n'
                            '    def current(): return not Path('+repr(str(root/"revoked"))+').exists()\n'
                            '    return receive_owner_completed_phase(selection=selection,phase=phase,inputs=inputs,observed=observed,\n'
                            '        current_owner=current,hold_digest=lambda p,s:hold_owner_digest(Path('+repr(str(owner_digest_root))+'),p,s,current_owner=current))\n')
                        selected_full["closure"]["automatic_receipt_intake"]=True
                    for phase in ("prepare","reopen"):
                        selected_full["closure"]["phase_providers"][phase]["sha256"]=digest(full_provider)
                    c=selected_full["closure"]
                    def git(*args):
                        return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
                    c.update(tree_sha=git("rev-parse","HEAD^{tree}"),
                        entrypoint_blob=git("rev-parse","HEAD:"+c["entrypoint"]),
                        dependencies={"whole_checkout_tree":git("rev-parse","HEAD^{tree}")},
                        source_sha256=cfg.active_source_sha256,
                        base_file_sha256=digest(config_path),
                        base_canonical_sha256=canonical_config_hash(cfg),
                        runtime_config_sha256=canonical_config_hash(cfg),
                        owner_gate="TEST_ONLY",host_scope="TEST_ONLY",
                        owner_phase_provider=c["phase_providers"]["prepare"])
                    selected_full.update(selection_class="PROVISIONAL_OWNER_DISPATCH",
                        selection_authority="EXISTING_CONSTRUCTION_OWNER_DISPATCH__REPORTED_NOT_NEW_GRANT")
                    source_spec={"source_id":cfg.source_id,
                        "identity":{"source_sha256":cfg.active_source_sha256},
                        "metadata_pin":{"file_sha256":digest(config_path),
                                        "canonical_sha256":canonical_config_hash(cfg)}}
                    state={"development_frontiers":{},"protected_baseline":{"head":"a"*40},
                           "operational_selection":{cfg.source_id+":prepare":selected_full}}
                    def joined():
                        result=resolver.selected_owner_dispatch(source_spec,state,{},[],"prepare",
                            repo,root,lambda *_:True,protected_reader=lambda:"a"*40)
                        self.assertFalse(result["execution_authorized"])
                        self.assertFalse(result["production_certified"])
                        return source_spec|result
                    next_plan=joined
                else:
                    next_plan=lambda:raw_dispatch(pure_owner_phase())
                full_start=next_plan()
                self.assertEqual(full_start["invocation_plan"][0]["phase"],"build-physical")
                def successor():
                    fixture_observe(include_preparations=True)
                    return next_plan()
                if ext=="dta" and resolver_path:
                    # Independent fixture intake is delayed after prepare.
                    # The same common helper refuses unheld producer artifacts.
                    def delayed():
                        if full_entries:
                            held=next_plan()
                            self.assertIn("OWNER_PHASE_HOLD:UNRECEIPTED_PREPARATION_AWAITING_OWNER_CUSTODY",
                                          held["holds"])
                            return held
                        return successor()
                    held,code=dispatch(full_start,repo,resolve_next=delayed)
                    self.assertEqual(code,2,held)
                    self.assertEqual(held["completed_phases"],["build-physical","prepare"])
                    self.assertEqual(held["awaiting_phase"],"reopen")
                    retained={p:digest(p) for p in full_root.iterdir()}
                    retained.update({Path(item["pin_file"]):digest(Path(item["pin_file"]))
                                     for item in full_entries})
                    retained.update({Path(item["private_output"])/"prepare.receipt.json":
                                     digest(Path(item["private_output"])/"prepare.receipt.json")
                                     for item in full_entries})
                    resumed=successor()
                    import copy
                    outcome,code=dispatch(copy.deepcopy(resumed),repo,
                        resolve_next=lambda:self.fail("terminal reopen must not resolve another phase"))
                    self.assertEqual(code,0,outcome)
                    self.assertEqual(outcome["completed_phases"],["reopen"])
                    self.assertEqual(outcome["prior_phases_not_executed_here"],["build-physical","prepare"])
                    self.assertEqual(retained,{p:digest(p) for p in retained})
                else:
                    outcome,code=dispatch(full_start,repo,resolve_next=successor)
                    self.assertEqual(code,0,outcome)
                    self.assertEqual(outcome["completed_phases"],["build-physical","prepare","reopen"])
                self.assertEqual(len(full_entries),2)
                if automatic:
                    # The real selected provider subprocess received index,
                    # two preparation pins/receipts and two reopen receipts.
                    from tools.pyat_src04_original_preparation import read_owner_held_digest
                    self.assertEqual(len(list(owner_digest_root.glob("*.sha256"))),7)
                    self.assertEqual(read_owner_held_digest(owner_digest_root,full_index,
                        current_owner=lambda:True),digest(full_index))
                    for item in full_entries:
                        for path in (Path(item["pin_file"]),
                                     Path(item["private_output"])/"prepare.receipt.json",
                                     Path(item["private_output"])/"reopen.receipt.json"):
                            self.assertEqual(read_owner_held_digest(owner_digest_root,path,
                                current_owner=lambda:True),digest(path))
                    self.assertEqual(json.loads(held_file.read_text()),{})
                for item in full_entries:
                    p=Path(item["private_output"])
                    a=json.loads((p/"prepare.receipt.json").read_text())
                    b=json.loads((p/"reopen.receipt.json").read_text())
                    self.assertEqual(a["release_identity"],b["release_identity"])
                    self.assertEqual(a["preparation_sha256"],b["preparation_sha256"])
                self.assertEqual(before,{p:digest(p) for p,_ in pairs})


if __name__ == "__main__":
    unittest.main()
