"""Exact R157 config to incumbent R17 packed-routing bridge.

Only indexed nonrespondent fixtures are executed. Original configs are read
as instrument documents, never as original source authorization or data.
"""
import hashlib
import json
import subprocess
import tempfile
import time
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from rawlsing_next import pre553_r157_projection_adapter as adapter
from rawlsing_next import pre553_source_backed_c11_facade as facade
from rawlsing_next import pre553_empirical_objects as objects

CUT="1924499ef52403a0f331b8aff9b7c7eff99bf1e2"
INDEX="source_pre553_validation/integration/SOURCE_LIBRARY_INDEX.json"
INDEX_BLOB="ce68c271e1039ee56d2e53941c05d34a38c0d531"


def git_bytes(path):
    return subprocess.check_output(["git","show",f"{CUT}:{path}"])


class R157RuleGrainBridge(unittest.TestCase):
    def test_src04_historical_source_local_attenuation(self):
        from tools.pyat_src04_original_preparation import source_local_slice
        doc={"physical_slots":[{"ordinal":1},{"ordinal":2},{"ordinal":3}],
             "authority":{"snapshots":[{"status":"DEFER"}]},
             "response_slots":[
                 {"slot":{"ordinal":1},"question_id":"a","values":[
                     {"raw_value":4,"response_state":"SUBSTANTIVE_RESPONSE",
                      "canonical_value":"4","transform_authority_ref":{"id":"held"},
                      "extra_authority_refs":[{"id":"held"}]}]},
                 {"slot":{"ordinal":2},"question_id":"b","values":[]}],
             "coordinate_slots":[{"slot":{"ordinal":3},"values":[]}],
             "questions":[{"question_id":"a","canonical_question_ref_or_typed_absence":{"id":"held"}},
                          {"question_id":"b","canonical_question_ref_or_typed_absence":{"id":"held"}}],
             "routing":[{"question_id":"a","state":"ROUTING_UNKNOWN"},{"question_id":"b","state":"ROUTING_UNKNOWN"}],
             "supported_scope":{"supported_question_ids":["a","b"]},"weight_slots":[]}
        before=json.dumps(doc,sort_keys=True)
        out,count=source_local_slice(doc,{1},{3})
        self.assertEqual(count,2)
        self.assertEqual(out["physical_slots"],doc["physical_slots"])
        self.assertEqual(out["authority"],doc["authority"])
        self.assertEqual(out["routing"],doc["routing"][:1])
        self.assertEqual(out["supported_scope"]["supported_question_ids"],["a"])
        self.assertEqual(out["questions"][0]["canonical_question_ref_or_typed_absence"],
                         {"typed_absence_state":"NOT_AUTHORIZED","detail":None})
        self.assertEqual(out["response_slots"][0]["values"][0],{
            "raw_value":4,"response_state":"SUBSTANTIVE_RESPONSE","canonical_value":None,
            "transform_authority_ref":None,"extra_authority_refs":[]})
        self.assertEqual(json.dumps(doc,sort_keys=True),before)
        with self.assertRaisesRegex(RuntimeError,"SLOT_SELECTION_MISMATCH"):
            source_local_slice(doc,{4},{3})
        doc["weight_slots"]=[{"unqualified":True}]
        with self.assertRaisesRegex(RuntimeError,"UNQUALIFIED_COORDINATE_OR_WEIGHT"):
            source_local_slice(doc,{1},{3})

    def test_actual_indexed_configs_and_fixture_releases(self):
        self.assertEqual(subprocess.check_output(
            ["git","rev-parse",f"{CUT}:{INDEX}"],text=True).strip(),INDEX_BLOB)
        raw=git_bytes(INDEX)
        index=json.loads(raw)
        by_id={r["source_id"]:r for r in index["sources"]}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            ix=root/INDEX;ix.parent.mkdir(parents=True);ix.write_bytes(raw)
            for sid in ("SRC04","SRC16","SRC35"):
                with self.subTest(source=sid):
                    row=by_id[sid]
                    for path_key,sha_key in (
                        ("original_config_path","original_config_file_sha256"),
                        ("fixture_config_path","fixture_config_file_sha256"),
                        ("fixture_path","fixture_file_sha256"),
                    ):
                        path=row[path_key];data=git_bytes(path)
                        self.assertEqual(hashlib.sha256(data).hexdigest(),row[sha_key])
                        dest=root/path;dest.parent.mkdir(parents=True,exist_ok=True)
                        dest.write_bytes(data)
                    library=adapter.SourceConfigLibrary(index_path=ix,root=root)
                    original=library.load_original(sid)
                    self.assertEqual(adapter.canonical_config_hash(original),
                                     row["original_config_canonical_sha256"])
                    config=library.load_fixture_config(sid)
                    stream=library.load_fixture_stream(sid)
                    keys=adapter._effective_row_native_keys(
                        config,stream=stream,incidence=None,explicit=None,batch_size=10000)
                    options=dict(source_sha256=stream.source_sha256,
                                 row_count=stream.row_count,row_native_keys=keys)
                    t=time.monotonic()
                    expanded=adapter.build_governed_c11_projection(config,**options)
                    expanded_seconds=time.monotonic()-t
                    t=time.monotonic()
                    packed=adapter.build_governed_c11_projection(
                        config,**options,packed_routing=True)
                    packed_seconds=time.monotonic()-t
                    self.assertIs(type(packed.routing),facade._PackedRoutingFacts)
                    self.assertEqual(tuple(packed.routing),expanded.routing)
                    self.assertEqual(packed.cache_identity,expanded.cache_identity)
                    selected=tuple(range(1,stream.row_count+1,2))
                    scoped=adapter.build_governed_c11_projection(
                        config,**options,packed_routing=True,country_row_ordinals=selected)
                    bindings=tuple(b for b in expanded.row_bindings if b.row_ordinal in selected)
                    refs={b.respondent_ref for b in bindings}
                    expected_respondents=tuple(x for x in expanded.respondents if x.ref in refs)
                    from rawlsing_next.pre553_empirical_objects import exact_ref
                    expected_routes=tuple(x for x in expanded.routing if exact_ref(x.scoped_respondent_ref) in refs)
                    self.assertEqual(scoped.row_bindings,bindings)
                    self.assertEqual(scoped.respondents,expected_respondents)
                    self.assertEqual(tuple(scoped.routing),expected_routes)
                    self.assertEqual(scoped.cache_identity,replace(expanded,row_bindings=bindings,
                        respondents=expected_respondents,routing=expected_routes).cache_identity)
                    with self.assertRaises(adapter.SourceConfigurationBindingError):
                        adapter.build_governed_c11_projection(config,**options,packed_routing=True,
                            country_row_ordinals=(1,1))
                    adapter.verify_config_projection_binding(config,packed,**options)
                    # Exact current producer and release identity. The
                    # historical fixture release is not assumed current ABI.
                    a=facade.build_validated_source_backed_c11_release_from_stream(stream,expanded)
                    b=facade.build_validated_source_backed_c11_release_from_stream(stream,packed)
                    self.assertEqual(a.release_ref,b.release_ref)
                    self.assertEqual(a.replay_manifest.ref,b.replay_manifest.ref)
                    self.assertEqual(a.source_release_manifest_hash,b.source_release_manifest_hash)
                    self.assertEqual(a.semantic_release_hash,b.semantic_release_hash)
                    # Existing config guard permits reordered identical
                    # routing, but refuses missing/duplicated incidences.
                    reversed_routes=facade._PackedRoutingFacts(reversed(expanded.routing))
                    adapter.verify_config_projection_binding(
                        config,replace(packed,routing=reversed_routes),**options)
                    self.assertGreater(len(expanded.routing),1)
                    bad=facade._PackedRoutingFacts(
                        (*expanded.routing[:-1],expanded.routing[0]))
                    with self.assertRaisesRegex(adapter.SourceConfigurationBindingError,
                                                "routing rules differ"):
                        adapter.verify_config_projection_binding(
                            config,replace(packed,routing=bad),**options)
                    print("R157_RULE_GRAIN_BRIDGE",json.dumps({
                        "source_id":sid,"original_config_sha":row["original_config_file_sha256"],
                        "original_routes":len(original.document["routing"]),
                        "fixture_rows":stream.row_count,"incidences":len(packed.routing),
                        "expanded_projection_seconds":expanded_seconds,
                        "packed_projection_seconds":packed_seconds,
                        "exact_ordered_routes_projection_and_release":True,
                        "reordered_accepted_duplicate_refused":True,
                        "grade":"INDEXED_SOURCEFREE_FIXTURE_NOT_ORIGINAL_COUNTRY_EXECUTION"
                    }),flush=True)


if __name__=="__main__":
    unittest.main()
