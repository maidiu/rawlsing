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


if __name__ == "__main__":
    unittest.main()
