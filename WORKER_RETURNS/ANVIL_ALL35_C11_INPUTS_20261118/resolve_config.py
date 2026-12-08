#!/usr/bin/env python3
"""Resolve exact R157 SourceConfig revisions from the all-35 package bundles.

This is a consumer of the producer's one package format. It reads only the
immutable revision refs recorded in each bundle, materializes metadata through
the current parser, and verifies the config against the bundle's wave, source
SHA and shape. It never opens respondent/source body bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SRC04_REPAIR_COMMIT = "da23c65d1e211cb7e8ce416e98757f321b78d25e"
SRC04_REPAIR_PATH = "rawlsing_next/source_configuration/data/SRC04/source.config.repaired.v2.json"
SRC04_FILE_SHA = "5e107de4baf43f11a2a3e739e05481d8008de6f90951e86a170fb4d804ef3ff5"
SRC04_CANONICAL = "28630f26b491dcbce411667e3ad285ea42b40abf2d0176056a8a15d1ecad768d"
SRC04_PINS = {
    "v2-historical": {
        "id": "v2-historical",
        "commit": SRC04_REPAIR_COMMIT,
        "path": SRC04_REPAIR_PATH,
        "file_sha256": SRC04_FILE_SHA,
        "canonical_sha256": SRC04_CANONICAL,
        "status": "HISTORICAL_DEFAULT",
        "default_for_frozen_run": True,
    },
    "v3-accepted": {
        "id": "v3-accepted",
        "commit": "35bb18f8e347efa432ffd7d19af9cb419c1f529f",
        "path": "WORKER_RETURNS/ANVIL_SRC04_Q217_MAPPING_20261118/source.config.repaired.v3.json",
        "file_sha256": "f007afdc0cbcd58a3f856121e265a5069f2145cce6c9ce0c112aff1f9c7d7855",
        "canonical_sha256": "a3d3267cc37f7f6d2f6267d777c414f285be58ff5e7ea88b8bc9ac0d74c1269f",
        "status": "SELECTABLE_ACCEPTED",
        "default_for_frozen_run": False,
    },
}


def selected_pin(name):
    pin = SRC04_PINS.get(name)
    if pin is None:
        raise ResolveRefusal(f"UNKNOWN_SRC04_PIN:{name}")
    return pin


def bundle_src04_pin(sc):
    """Accept only v2 historical or v3 accepted bundle config pins."""
    for pin in SRC04_PINS.values():
        if (sc.get("revision_commit"), sc.get("revision_path", sc.get("path")),
                sc.get("file_sha256"), sc.get("canonical_sha256")) == (
                pin["commit"], pin["path"], pin["file_sha256"], pin["canonical_sha256"]):
            return pin
    raise ResolveRefusal("STALE_SRC04_CONFIG_REFUSED")


class ResolveRefusal(ValueError):
    pass


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_bytes(commit: str, path: str) -> bytes:
    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO), "show", f"{commit}:{path}"],
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as exc:
        raise ResolveRefusal(f"CONFIG_GIT_MATERIALIZATION_FAILED:{commit}:{path}") from exc


def shape(document):
    return {
        "rows": document["identity"]["source_row_count"],
        "columns": document["identity"]["source_column_count"],
        "original_items": document["identity"]["original_item_count"],
        "physical_slots": len(document["physical_slots"]),
        "questions": len(document["questions"]),
        "response_slots": len(document["response_slots"]),
        "coordinate_slots": len(document["coordinate_slots"]),
        "weight_slots": len(document["weight_slots"]),
        "routing_rules": len(document["routing"]),
    }


def expected_shape(bundle):
    c = bundle["counts"]
    return {
        "rows": bundle["declared_rows"],
        "columns": bundle["declared_columns"],
        "original_items": c["original_items"],
        "physical_slots": c["physical_slots"],
        "questions": c["questions"],
        "response_slots": c["response_slots"],
        "coordinate_slots": c["coordinate_slots"],
        "weight_slots": c["weight_slots"],
        "routing_rules": c["routing_rules"],
    }


def resolve_one(bundle_path: Path, out_dir: Path | None = None, *, src04_pin: str = "v2-historical"):
    bundle = json.loads(bundle_path.read_text())
    sid = bundle["source_id"]
    sc = bundle["source_config"]
    selected = None
    if sid == "SRC04":
        bundle_pin = bundle_src04_pin(sc)
        selected = selected_pin(src04_pin)
        commit = selected["commit"]
        path = selected["path"]
        expected_file_sha = selected["file_sha256"]
        expected_canonical = selected["canonical_sha256"]
    else:
        commit = sc["revision_commit"]
        path = sc.get("revision_path", sc["path"])
        expected_file_sha = sc["file_sha256"]
        expected_canonical = sc["canonical_sha256"]
    raw = git_bytes(commit, path)
    if sha_bytes(raw) != expected_file_sha:
        raise ResolveRefusal(f"CONFIG_FILE_SHA_MISMATCH:{sid}")
    with tempfile.TemporaryDirectory(prefix="anvil-config-resolve-") as tmp:
        staged = Path(tmp) / f"{sid}.config.json"
        staged.write_bytes(raw)
        from rawlsing_next.pre553_r157_projection_adapter import (
            canonical_config_hash, load_source_config,
        )
        config = load_source_config(staged)
        canonical = canonical_config_hash(config)
        d = config.document
        checks = {
            "source_id": config.source_id == sid == bundle["source_id"],
            "identity_class": config.identity_class == "ORIGINAL_SOURCE",
            "source_sha": config.active_source_sha256 == bundle["source_sha256"],
            "expected_source_sha": d["identity"]["expected_source_sha256"] == bundle["source_sha256"],
            "row_count": d["binding"]["row_count"] == bundle["declared_rows"],
            "wave": d["identity"]["wave"] == bundle["wave"],
            "shape": shape(d) == expected_shape(bundle),
            "canonical_sha": canonical == expected_canonical,
        }
        if not all(checks.values()):
            raise ResolveRefusal(f"CONFIG_BINDING_MISMATCH:{sid}:{json.dumps(checks, sort_keys=True)}")
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / f"{sid}.config.json").write_bytes(raw)
        return {
            "source_id": sid,
            "wave": d["identity"]["wave"],
            "revision_ref": f"{commit}:{path}",
            "file_sha256": expected_file_sha,
            "canonical_sha256": canonical,
            "declared_shape": shape(d),
            "checks": checks,
            "selected_pin": selected["id"] if selected else None,
            "selected_pin_status": selected["status"] if selected else None,
            "bundle_pin_accepted": bundle_pin["id"] if selected else None,
            "historical_default": bool(selected and selected["default_for_frozen_run"]),
            "config_materialized": True,
            "original_source_bodies_read": False,
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundles", default=str(HERE / "bundles"))
    ap.add_argument("--source-id")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out-dir")
    ap.add_argument("--src04-pin", choices=tuple(SRC04_PINS), default="v2-historical")
    args = ap.parse_args()
    bundles = Path(args.bundles)
    if args.all:
        paths = [bundles / f"SRC{i:02d}.json" for i in range(1, 36)]
        rows = [resolve_one(p, src04_pin=args.src04_pin) for p in paths]
        refs = {r["revision_ref"] for r in rows}
        if len(rows) != 35 or len(refs) != 35:
            raise ResolveRefusal("CONFIG_REVISION_COVERAGE_DRIFT")
        print(json.dumps({"status": "PASS", "resolved": len(rows), "distinct_revisions": len(refs), "rows": rows}, sort_keys=True))
        return 0
    if not args.source_id:
        raise SystemExit("--source-id or --all required")
    row = resolve_one(bundles / f"{args.source_id}.json", Path(args.out_dir) if args.out_dir else None, src04_pin=args.src04_pin)
    print(json.dumps(row, sort_keys=True))
    return 0



# G4 source-to-C11 operational consultation. Metadata and factual intake only;
# runtime authority remains with the existing source/construction owner.
INDEX_COMMIT = "ad3386b718fd9ace234a00dab3b32ee51039b77f"
INDEX_PATH = "WORKER_RETURNS/ANVIL_ALL35_R157_CONFIG_MATERIALIZATION_20261118/CONFIG_INDEX.json"
INDEX_SHA = "d6741f8e7d084f031d0b762f4f8b6465dc35eb73d7ab6ffc64598123174a1f27"
G4_SEAMS = "PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CURRENT_SEAM_STATES.jsonl"
COMPONENTS = {"ROADMAP:S01.2", "ROADMAP:S01.4", "ROADMAP:S03.1", "ROADMAP:S03.2", "S-C11", "S-I05", "ROADMAP:S04.3", "ROADMAP:S04.5", "ROADMAP:S06.1"}
G4_COMPONENTS = "PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/COMPONENT_STATUS.jsonl"
G4_PARITY = "PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/FUNCTION_PARITY.jsonl"
MODES = ("metadata", "testonly", "construct", "prepare", "query")
EVENT_PREFIX = "G4_CURRENTNESS_R1 "
PHASED_PROTOCOL = "GOLDDUST_PHASED_OWNER_DISPATCH@1"
OWNER_PHASE_MARKER = "GOLDDUST_OWNER_DISPATCH_R1 "


def exact_sha(s):
    return isinstance(s, str) and len(s) == 40 and all(c in "0123456789abcdef" for c in s)


def load_metadata_index(raw):
    if sha_bytes(raw) != INDEX_SHA:
        raise ResolveRefusal("CONFIG_INDEX_HASH_DRIFT")
    d = json.loads(raw)
    rows = d["rows"]
    ids = [r["source_id"] for r in rows]
    if (d.get("schema") != "ANVIL_ALL35_R157_CONFIG_INDEX@1"
            or ids != [f"SRC{i:02d}" for i in range(1, 36)]
            or len({r["source_config"]["revision_ref"] for r in rows}) != 35
            or any(r["identity"]["source_id"] != r["source_id"]
                   or not r["qualified_metadata"] for r in rows)):
        raise ResolveRefusal("CONFIG_INDEX_IDENTITY_OR_SCOPE_DRIFT")
    return {r["source_id"]: r for r in rows}


def source_id(name, index):
    key = "".join(c for c in name.lower() if c.isalnum())
    # Aliases are confirmed against pinned source metadata and existing owner evidence.
    alias = {"afro5": "SRC02", "afrobarometerround5": "SRC02",
             "arabbar1": "SRC04", "arabbarometerwave1": "SRC04",
             "wvs7": "SRC35", "worldvaluessurveywave7": "SRC35"}
    sid = alias.get(key, key.upper())
    if sid not in index:
        raise ResolveRefusal(f"UNKNOWN_SOURCE_ALIAS:{name}")
    return sid


def metadata_spec(row):
    return {"source_id": row["source_id"], "identity": row["identity"],
            "declared_shape": row["declared_shape"], "metadata_pin": row["source_config"],
            "metadata_status": "INDEXED_PIN_NOT_RUNTIME_SELECTION",
            "q2_input_status": row["q2_input_status"],
            "original_source_bodies_read": False}



# Supplementary source identity consultation lives in the existing S-C11
# source_specific record. The frozen all35 index is never widened or rewritten.
# This validates identity/metadata only; no configuration, grant or selection
# is created here. An explicit received record still needs current owner dispatch.
def supplementary_source_spec(name, state):
    if name.casefold() not in ("src36", "arabbar9", "arab barometer wave 9",
                               "arabbarometerwave9", "arab barometer wave ix"):
        raise ResolveRefusal(f"UNKNOWN_SOURCE_ALIAS:{name}")
    record = state.get("source_specific", {}).get("SRC36", {}).get("supplementary_metadata")
    if not isinstance(record, dict):
        raise ResolveRefusal("SRC36_SUPPLEMENTARY_METADATA_NOT_RECEIVED")
    identity = record.get("identity")
    expected = {"source_id": "SRC36", "identity_class": "ORIGINAL_SOURCE",
                "source_sha256": "c36c80babbd299858010911231ee6fd3486902ff9446eb65c4ee10ee01cfbb59",
                "family": "Arab Barometer", "wave": "IX",
                "source_artifact_id": "ArabBarometer_WaveIX_English_Dataset_NOV_2026.sav"}
    shape = record.get("declared_shape")
    pin = record.get("metadata_pin")
    status = record.get("admission_status")
    if (identity != expected or not isinstance(shape, dict)
            or shape.get("rows") != 11264 or shape.get("columns") != 844
            or shape.get("physical_slots") != 844 or shape.get("partitions") != 9
            or not isinstance(pin, dict)
            or not all(exact_digest(pin.get(k)) for k in ("file_sha256", "canonical_sha256"))
            or status not in ("CANDIDATE", "RECEIVED")
            or not isinstance(record.get("source_identity_receipt"), str)
            or not record["source_identity_receipt"].strip()):
        raise ResolveRefusal("SRC36_SUPPLEMENTARY_METADATA_IDENTITY_OR_PIN_MISMATCH")
    return {"source_id": "SRC36", "identity": dict(identity), "declared_shape": dict(shape),
            "metadata_pin": dict(pin), "metadata_status": "SUPPLEMENTARY_PIN_NOT_RUNTIME_SELECTION",
            "q2_input_status": "HELD", "original_source_bodies_read": False,
            "supplementary_admission_status": status,
            "source_identity_receipt": record["source_identity_receipt"]}


def scope_applies(scope, sid, mode, operation="source-to-C11"):
    return (scope.get("operation") in (operation, "*")
            and scope.get("source_id") in (sid, "*")
            and scope.get("mode") in (mode, "*"))


def parse_return(comment, pr, valid_components=None):
    # Comment authorship is not independent qualification or owner adoption.
    if comment.get("author_association") not in ("OWNER", "MEMBER", "COLLABORATOR"):
        return []
    result = []
    for line in comment.get("body", "").splitlines():
        if not line.startswith(EVENT_PREFIX):
            continue
        try:
            event = json.loads(line[len(EVENT_PREFIX):])
            if ((pr is not None and event["pr"] != pr) or not isinstance(event["pr"], int)
                    or not exact_sha(event["head"])
                    or not exact_sha(event["predecessor"])
                    or event["component"] not in (COMPONENTS if valid_components is None else valid_components)
                    or event["kind"] not in ("development", "test_pass", "test_fail",
                                              "defect", "rejected", "superseded",
                                              "review", "configuration", "authority")
                    or not isinstance(event["scope"], dict)
                    or not isinstance(event["dependencies"], dict)
                    or not all(exact_sha(v) for v in event["dependencies"].values())
                    or not event["evidence"] or not event["delta"]):
                continue
            result.append({**event, "evidence_status": "AUTHOR_REPORTED",
                           "comment_url": comment["html_url"],
                           "comment_body_sha256": sha_bytes(comment["body"].encode())})
        except (KeyError, TypeError, ValueError):
            continue
    return result


def registered_chain(previous, observed, events):
    """Traverse compact author-reported predecessor links between reconciliations.
    Duplicate cross-posts do not create contradictory ancestry; forks at the
    same HEAD do. GitHub observation is independent of author-reported ancestry.
    """
    links = {}
    for e in events:
        if e.get("kind") == "development":
            links.setdefault(e["head"], set()).add(e["predecessor"])
    if previous is None:
        return len(links.get(observed, ())) == 1
    cursor, seen = observed, set()
    while cursor != previous:
        if cursor in seen or len(links.get(cursor, ())) != 1:
            return False
        seen.add(cursor)
        cursor = next(iter(links[cursor]))
    return True


def frontier_view(state, live, events):
    holds = []
    frontiers = dict(state.get("development_frontiers", {}))
    for pr, observed in live.items():
        prior = frontiers.get(pr, {})
        history = [e for e in events if str(e["pr"]) == pr]
        reported = [e for e in history if e["head"] == observed]
        frontiers[pr] = {**prior, "observed_head": observed, "registration": reported,
                         "registered_history": [e for e in history if e["head"] != observed]}
        if prior.get("head") != observed and not registered_chain(prior.get("head"), observed, history):
            holds.append(f"UNREGISTERED_RELEVANT_HEAD:{pr}:{observed}")
    return frontiers, holds


def check_selection(spec, state, live, events, mode):
    sid = spec["source_id"]
    frontiers, holds = frontier_view(state, live, events)
    key = f"{sid}:{mode}"
    selection = state.get("operational_selection", {}).get(key)
    qualifications = state.get("qualification", {}).get(key, [])
    if not selection:
        holds.append("OWNER_SELECTED_OPERATIONAL_CLOSURE_NOT_ESTABLISHED")
    else:
        closure = selection.get("closure", {})
        head = closure.get("implementation_sha")
        meta = spec["metadata_pin"]
        if (closure.get("source_sha256") != spec["identity"]["source_sha256"]
                or closure.get("base_file_sha256") != meta["file_sha256"]
                or closure.get("base_canonical_sha256") != meta["canonical_sha256"]):
            holds.append("STALE_OR_FOREIGN_METADATA_PIN")
        if (not exact_sha(head) or not closure.get("entrypoint")
                or not closure.get("runtime_config_sha256")
                or not isinstance(closure.get("dependencies"), dict)
                or not closure.get("dependencies")
                or not all(exact_sha(v) for v in closure["dependencies"].values())
                or not selection.get("owner_receipt")):
            holds.append("INCOMPLETE_SELECTED_CLOSURE")
        grade = "TEST_ONLY" if mode == "testonly" else "ORIGINAL_SOURCE"
        matches = [q for q in qualifications if q.get("closure") == closure
                   and q.get("scope") == key and q.get("source_class") == grade
                   and q.get("status") == "INDEPENDENTLY_REVIEWED"
                   and q.get("verdict") == "ACCEPT_SCOPED" and q.get("receipt")]
        if not matches:
            holds.append("EXACT_COMPATIBLE_QUALIFICATION_NOT_ESTABLISHED")
        deps = closure.get("dependencies")
        affected = {head, *(v for v in (deps if isinstance(deps, dict) else {}).values() if exact_sha(v))}
        adverse = list(state.get("adverse_evidence", [])) + events
        for e in adverse:
            if (e.get("head") in affected and scope_applies(e.get("scope", {}), sid, mode)
                    and e.get("kind") in ("test_fail", "defect", "rejected", "superseded")):
                holds.append(f"ADVERSE_EVIDENCE:{e['kind']}:{e['head']}")
        # This is a read-only planner, not an authority verifier or dispatcher.
        # Even a structurally consistent selection must pass the incumbent
        # independently current source/retention/workload provider at execution.
        holds.append("LIVE_EXISTING_OWNER_AUTHORITY_CHECK_REQUIRED")
    return {"development_frontiers": frontiers, "qualification": qualifications,
            "operational_selection": selection,
            "protected_baseline": state.get("protected_baseline"),
            "source_specific": state.get("source_specific", {}).get(sid, {}),
            "holds": sorted(set(holds)), "execution_authorized": False}


def gh_json(endpoint, paginate=False):
    cmd = ["gh", "api", endpoint]
    if paginate:
        cmd += ["--paginate", "--slurp"]
    return json.loads(subprocess.check_output(cmd, stderr=subprocess.PIPE))


def read_live(state):
    observed, events = {}, []
    since = state["registration_since"]
    operation = state.get("operation", "source-to-C11")
    valid_components = state.get("_valid_components")
    # New PRs are registered at existing P0 operating register #1097.
    pages = gh_json(f"repos/maidiu/rawlsing/issues/1097/comments?since={since}&per_page=100", True)
    for page in pages:
        for c in page:
            events.extend(e for e in parse_return(c, None, valid_components)
                          if e["scope"].get("operation") in (operation, "*"))
    registered_prs = {str(e["pr"]) for e in events if e["kind"] == "development"}
    for pr in sorted(set(state["development_frontiers"]) | registered_prs):
        p = gh_json(f"repos/maidiu/rawlsing/pulls/{int(pr)}")
        head = p["head"]["sha"]
        if not exact_sha(head):
            raise ResolveRefusal("INVALID_LIVE_HEAD")
        observed[pr] = head
        pages = gh_json(f"repos/maidiu/rawlsing/issues/{int(pr)}/comments?since={since}&per_page=100", True)
        for page in pages:
            for c in page:
                events.extend(e for e in parse_return(c, int(pr), valid_components)
                              if e["scope"].get("operation") in (operation, "*"))
    return observed, events


def qualification_matches(selection, qualifications, key):
    """Evidence is separate from selection, and trial never implies certification."""
    c = selection.get("closure", {})
    return any(q.get("closure") == c and q.get("scope") == key
               and q.get("source_class") == c.get("source_class")
               and q.get("status") == "INDEPENDENTLY_REVIEWED"
               and q.get("verdict") == "ACCEPT_SCOPED" and q.get("receipt")
               for q in qualifications)


def selected_trial(state, live, events, operation, runtime_root, receipt_reader):
    """Common positive selection for sourcefree courts at existing owner entrypoints.
    No arbitrary commands from PR registration; no native authority is issued here.
    The selected immutable checkout binds the entire dependency tree.
    """
    frontiers, holds = frontier_view(state, live, events)
    key = "TEST_ONLY:testonly"
    sel = state.get("operational_selection", {}).get(key)
    quals = state.get("qualification", {}).get(key, [])
    result = {"development_frontiers": frontiers, "qualification": quals,
              "operational_selection": sel, "protected_baseline": state.get("protected_baseline"),
              "execution_authorized": False, "production_certified": False,
              "source_class": "TEST_ONLY", "operation": operation,
              "functional_succession": state.get("functional_succession"),
              "trial_is_contemporary_preference": False}
    if not sel:
        holds.append("OWNER_SELECTED_OPERATIONAL_CLOSURE_NOT_ESTABLISHED")
    else:
        c = sel.get("closure", {})
        receipt = sel.get("owner_receipt", {})
        classification = sel.get("selection_class")
        if classification not in ("PROVISIONAL_TRIAL", "CERTIFIED_PRODUCTION"):
            holds.append("EXPLICIT_SELECTION_CLASS_REQUIRED")
        if classification == "CERTIFIED_PRODUCTION":
            # A generated fixture is never a production execution grant.
            holds.append("TEST_ONLY_CANNOT_BECOME_PRODUCTION")
        if (sel.get("selection_authority") != "G4_WORKER_BOUNDED_TEST_UNDER_USER_COMMISSION"
                or c.get("source_class") != "TEST_ONLY" or c.get("operation") != operation):
            holds.append("TRIAL_SCOPE_OR_AUTHORITY_MISMATCH")
        if not isinstance(receipt, dict) or not receipt_reader(receipt):
            holds.append("CURRENT_BOUNDED_USER_COMMISSION_NOT_VERIFIED")
        head, tree = c.get("implementation_sha"), c.get("tree_sha")
        entry, node = c.get("entrypoint"), c.get("pytest_node")
        if (not exact_sha(head) or not exact_sha(tree) or not exact_sha(c.get("entrypoint_blob"))
                or c.get("dependencies") != {"whole_checkout_tree": tree}
                or not isinstance(entry, str) or not entry.startswith("rawlsing_next/tests/")
                or Path(entry).is_absolute() or ".." in Path(entry).parts
                or not entry.endswith(".py") or not isinstance(node, str)
                or not node.startswith("test_") or not node.isidentifier()):
            holds.append("INCOMPLETE_OR_INCOMPATIBLE_TRIAL_CLOSURE")
        else:
            try:
                def git(*args):
                    return subprocess.check_output(["git", "-C", str(runtime_root), *args],
                                                   stderr=subprocess.PIPE, text=True).strip()
                if git("rev-parse", "HEAD") != head or git("rev-parse", "HEAD^{tree}") != tree:
                    holds.append("SELECTED_RUNTIME_HEAD_OR_TREE_MISMATCH")
                if git("rev-parse", "HEAD:" + entry) != c["entrypoint_blob"]:
                    holds.append("SELECTED_ENTRYPOINT_BLOB_MISMATCH")
                if git("status", "--porcelain", "--untracked-files=all"):
                    holds.append("SELECTED_RUNTIME_WORKTREE_DIRTY")
            except (OSError, subprocess.CalledProcessError):
                holds.append("SELECTED_RUNTIME_CHECKOUT_UNAVAILABLE")
        affected = {head, tree}
        for e in list(state.get("adverse_evidence", [])) + events:
            if (e.get("head") in affected and scope_applies(e.get("scope", {}), "TEST_ONLY", "testonly", operation)
                    and e.get("kind") in ("test_fail", "defect", "rejected", "superseded")):
                holds.append(f"ADVERSE_EVIDENCE:{e['kind']}:{e['head']}")
        result["selection_class"] = classification
        result["independently_qualified_at_scope"] = qualification_matches(sel, quals, key)
        if not holds:
            result["execution_authorized"] = True
            result["command"] = {"cwd": str(Path(runtime_root).resolve()),
                "argv": ["python", "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                         entry + "::" + node],
                "environment": {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "."}}
    result["holds"] = sorted(set(holds))
    result["status"] = "PROVISIONAL_TRIAL_SELECTED" if result["execution_authorized"] else "HQ_CURRENTNESS_HOLD"
    return result


def current_trial_commission(receipt):
    # Narrow actual user commission for sourcefree engineering witness only.
    # Owner affiliation alone cannot authenticate a new scientific grant.
    if (receipt.get("comment_id") != 7250320512 or receipt.get("author") != "maidiu"
            or receipt.get("updated_at") != "2026-11-29T03:53:20Z"):
        return False
    try:
        c = gh_json("repos/maidiu/rawlsing/issues/comments/7250320512")
        return (c["user"]["login"] == receipt["author"] and c["author_association"] == "OWNER"
                and c["updated_at"] == receipt["updated_at"]
                and "exercise a second-family fixture through existing generic machinery where available" in c["body"]
                and "No new source/scientific permission or owner usurpation" in c["body"])
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError):
        return False


def load_operation_state(root, operation):
    """Existing G4 seam rows are the route index, not a second catalogue."""
    def rows(path):
        raw = subprocess.check_output(["git", "-C", str(root), "show", "HEAD:" + path],
                                      stderr=subprocess.PIPE)
        return list(map(json.loads, raw.splitlines()))
    seams = rows(G4_SEAMS)
    active = [(r, r["operational_currentness_r1"]) for r in seams
              if "operational_currentness_r1" in r]
    matches = [(r, s) for r, s in active
               if s.get("operation", "source-to-C11" if r["edge_id"] == "S-C11" else None) == operation]
    if len(matches) != 1:
        raise ResolveRefusal("OPERATION_SEAM_NOT_UNIQUE_OR_UNREGISTERED:" + operation)
    seam, selected = matches[0]
    state = dict(selected)
    state["operation"] = operation
    state["_valid_components"] = {r["edge_id"] for r in seams} | {r["id"] for r in rows(G4_COMPONENTS)}
    state["_seam_id"] = seam["edge_id"]
    state["functional_succession"] = seam.get("functional_succession_r3")
    return state


def trial_main(args):
    try:
        state = load_operation_state(args.g4_root, args.operation)
        live, events = read_live(state)
        plan = selected_trial(state, live, events, args.operation, args.runtime_root, current_trial_commission)
        current = gh_json("repos/maidiu/rawlsing/branches/integration/pre-main-reconciliation-r1")["commit"]["sha"]
        if current != state["protected_baseline"]["head"]:
            plan["holds"].append("PROTECTED_BASELINE_DRIFT:" + current)
            plan["execution_authorized"] = False
            plan["status"] = "HQ_CURRENTNESS_HOLD"
            plan.pop("command", None)
    except (OSError, subprocess.CalledProcessError, KeyError, StopIteration, ValueError, TypeError) as exc:
        plan = {"status": "HQ_CURRENTNESS_HOLD", "holds": ["LIVE_TRIAL_CLOSURE_UNAVAILABLE:" + type(exc).__name__],
                "execution_authorized": False, "production_certified": False}
    print(json.dumps(plan, sort_keys=True))
    return 0 if plan["execution_authorized"] else 2


def current_owner_dispatch(receipt, closure):
    """Recover an already issued owner dispatch; never authenticate a new grant."""
    if closure.get("execution_protocol") == PHASED_PROTOCOL:
        # This binds a user/owner selection, NOT a source-use or retention grant.
        # No native selection is made here. G4 must receive the actual decision.
        try:
            cid = receipt["comment_id"]
            if type(cid) is not int or cid <= 0 or receipt["author"] != "maidiu":
                return False
            c = gh_json(f"repos/maidiu/rawlsing/issues/comments/{cid}")
            closure_sha = sha_bytes(json.dumps(closure, sort_keys=True, separators=(",", ":"),
                                                allow_nan=False).encode("utf8"))
            marker = OWNER_PHASE_MARKER + closure_sha
            return (c["id"] == cid and c["user"]["login"] == receipt["author"]
                    and c["author_association"] == "OWNER"
                    and c["updated_at"] == receipt["updated_at"]
                    and sha_bytes(c["body"].encode("utf8")) == receipt["body_sha256"]
                    and receipt["closure_sha256"] == closure_sha
                    and c["body"].splitlines().count(marker) == 1)
        except (KeyError, OSError, ValueError, TypeError, subprocess.CalledProcessError):
            return False
    if (receipt.get("comment_id") != 7249405896 or receipt.get("author") != "maidiu"
            or receipt.get("updated_at") != "2026-11-29T02:24:14Z"):
        return False
    try:
        c = gh_json("repos/maidiu/rawlsing/issues/comments/7249405896")
        return (c["user"]["login"] == receipt["author"] and c["author_association"] == "OWNER"
                and c["updated_at"] == receipt["updated_at"]
                and closure["implementation_sha"] in c["body"]
                and "country8 construct" in c["body"]
                and "No new I03 until separately issued" in c["body"])
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError):
        return False


def current_owner_completion(receipt, closure):
    """Verify the exact public owner report, not local source data or execution authority."""
    try:
        cid = int(receipt["comment_id"])
        c = gh_json(f"repos/maidiu/rawlsing/issues/comments/{cid}")
        body = c["body"]
        return (receipt["grade"] == "USER_WORKER_REPORTED_EXECUTED_AT_SHA__PRIVATE_CUSTODY_NOT_INDEPENDENTLY_READ"
                and c["id"] == cid and c["html_url"] == receipt["url"]
                and c["user"]["login"] == receipt["author"]
                and c["author_association"] == "OWNER"
                and c["updated_at"] == receipt["updated_at"]
                and receipt["head"] == closure["implementation_sha"]
                and receipt["head"] in body and receipt["runtime_file_sha256"] in body
                and receipt["runtime_canonical_sha256"] == closure["runtime_config_sha256"]
                and receipt["runtime_canonical_sha256"] in body
                and receipt["countries"] == [1, 2, 3, 4, 6, 7, 8]
                and "For codes 1, 2, 3, 4, 6, 7, and 8, construct → prepare → fresh-process reopen all passed." in body
                and "release/replay identities matched per country" in body
                and receipt["original_i03"] is False and "No I03 query ran." in body)
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError):
        return False



def exact_digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def read_golddust_owner_phase(selection, runtime_root, local_root):
    """Ask the selected incumbent owner provider for independently held inputs.

    Only a read-only custody resolution callback is allowed here. It must not
    decode source data, construct carriers or issue source/retention permission.
    The native runner independently checks current source/retention at use.
    """
    provider = selection["closure"]["owner_phase_provider"]
    # Reuse the exact-byte provider loader of the common runtime, not importlib
    # cache resolution or a new loader. Only metadata is returned to this resolver.
    program = """
import json, sys
from tools.pyat_src04_original_preparation import load_provider
from pathlib import Path
request = json.load(sys.stdin)
provider = request["selection"]["closure"]["owner_phase_provider"]
adapter = load_provider(Path(provider["path"]), provider["sha256"], entrypoint="resolve_golddust_phase")
result = adapter.resolve_golddust_phase(selection=request["selection"], local_root=request["local_root"])
print(json.dumps(result, sort_keys=True, allow_nan=False))
"""
    result = subprocess.run([sys.executable, "-c", program], cwd=runtime_root,
        input=json.dumps({"selection": selection, "local_root": str(local_root)}),
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
        env=os.environ | {"PYTHONDONTWRITEBYTECODE":"1"}, check=True)
    return json.loads(result.stdout)


def selected_phased_owner_dispatch(spec, state, events, mode, runtime_root, local_root,
                                    selection, out, fatal, phase_reader=None,
                                    protected_reader=None):
    """Extend the incumbent selection only; never select a candidate ourselves."""
    c = selection["closure"]
    head, tree, entry = c.get("implementation_sha"), c.get("tree_sha"), c.get("entrypoint")
    deps, phases = c.get("dependencies"), c.get("phases")
    providers, resolver_provider = c.get("phase_providers"), c.get("owner_phase_provider")
    identity = c.get("bound_identity")
    sid = spec["source_id"]
    if (mode != "prepare" or entry != "tools/pyat_src04_original_preparation.py"
            or not exact_sha(head) or not exact_sha(tree) or not exact_sha(c.get("entrypoint_blob"))
            or not isinstance(deps, dict) or deps.get("whole_checkout_tree") != tree
            or not all(exact_sha(v) for v in deps.values())
            or not c.get("owner_gate") or not c.get("host_scope")
            or phases not in (["build-physical","prepare","reopen"], ["prepare","reopen"], ["reopen"])
            or not isinstance(identity, dict) or set(identity) != {"source_id",
                "qualified_config_file_sha256","qualified_config_canonical_sha256",
                "partition_variable","carrier_directory"}
            or identity.get("source_id") != sid
            or not exact_digest(identity.get("qualified_config_file_sha256"))
            or not exact_digest(identity.get("qualified_config_canonical_sha256"))
            or identity.get("qualified_config_canonical_sha256") != c.get("runtime_config_sha256")
            or not isinstance(identity.get("partition_variable"), str) or not identity["partition_variable"]
            or not isinstance(identity.get("carrier_directory"), str)
            or not Path(identity["carrier_directory"]).is_absolute()
            or not isinstance(providers, dict) or set(providers) != set(phases or ())
            or any(not isinstance(p, dict) or set(p) != {"path","sha256"}
                   or not isinstance(p["path"], str) or not Path(p["path"]).is_absolute()
                   or not exact_digest(p["sha256"]) for p in providers.values())
            or resolver_provider not in providers.values()):
        fatal.append("INCOMPLETE_GOLDDUST_PHASED_OWNER_CLOSURE")
    affected = {head, tree, *(deps.values() if isinstance(deps, dict) else [])}
    for e in list(state.get("adverse_evidence", [])) + events:
        if (e.get("head") in affected and scope_applies(e.get("scope", {}), sid, mode)
                and e.get("kind") in ("test_fail", "defect", "rejected", "superseded")):
            fatal.append(f"ADVERSE_EVIDENCE:{e['kind']}:{e['head']}")
    if "completion" in selection:
        fatal.append("GOLDDUST_COMPLETED_SELECTION_REQUIRES_EXISTING_OWNER_REUSE_DECISION")
    holds = list(fatal)
    if not holds:
        try:
            # Check protected currentness BEFORE invoking any host owner provider.
            protected_reader = protected_reader or (lambda: gh_json(
                "repos/maidiu/rawlsing/branches/integration/pre-main-reconciliation-r1")["commit"]["sha"])
            if protected_reader() != state["protected_baseline"]["head"]:
                holds.append("PROTECTED_BASELINE_DRIFT_BEFORE_PHASE_RESOLUTION")
            def git(*args):
                return subprocess.check_output(["git","-C",str(runtime_root),*args],
                                               stderr=subprocess.PIPE,text=True).strip()
            if git("rev-parse","HEAD") != head or git("rev-parse","HEAD^{tree}") != tree:
                holds.append("SELECTED_RUNTIME_HEAD_OR_TREE_MISMATCH")
            if git("rev-parse","HEAD:" + entry) != c["entrypoint_blob"]:
                holds.append("SELECTED_ENTRYPOINT_BLOB_MISMATCH")
            if git("status","--porcelain","--untracked-files=all"):
                holds.append("SELECTED_RUNTIME_WORKTREE_DIRTY")
            # No arbitrary shell or argv comes from the owner callback.
            # The callback returns only exact already authorized phase input pins.
            if not holds:
                p = (phase_reader or read_golddust_owner_phase)(selection,runtime_root,local_root)
                if not isinstance(p,dict) or not isinstance(p.get("holds"),list):
                    holds.append("GOLDDUST_OWNER_PHASE_PACKET_INVALID")
                elif p["holds"]:
                    holds.extend("OWNER_PHASE_HOLD:" + str(h) for h in p["holds"])
                else:
                    phase = p.get("phase")
                    inputs = p.get("inputs")
                    required = ({"physical_plan","physical_plan_sha256"} if phase == "build-physical"
                                else {"profile_file","profile_sha256","partition_plan","partition_plan_sha256"})
                    if (set(p) != {"phase","inputs","holds"} or phase not in phases
                            or not isinstance(inputs,dict) or set(inputs) != required
                            or any(not isinstance(v,str) or not v for v in inputs.values())
                            or any(not exact_digest(v) if k.endswith("_sha256")
                                   else not Path(v).is_absolute() for k,v in inputs.items())):
                        holds.append("GOLDDUST_OWNER_PHASE_INPUTS_INVALID")
                    else:
                        provider = providers[phase]
                        args = ["--expected-head",head,"--construction-provider",provider["path"],
                                "--construction-provider-sha256",provider["sha256"]]
                        for k in sorted(inputs):
                            args += ["--" + k.replace("_","-"),inputs[k]]
                        if phase != "build-physical":
                            args.append("--require-whole-wave")
                        out["invocation_plan"] = [{"phase":phase,"cwd":str(Path(runtime_root).resolve()),
                            "argv":["python","-m","tools.pyat_src04_original_preparation",phase,*args],
                            "requires":"Existing independently current native source/retention provider"}]
                        out["invocation_available"] = out["invocation_ready"] = True
        except (KeyError, OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
            holds.append("GOLDDUST_OWNER_PHASE_RESOLUTION_HELD:" + type(exc).__name__)
    out["holds"] = sorted(set(holds))
    out["status"] = "HQ_CURRENTNESS_HOLD" if holds else "PROVISIONAL_OWNER_DISPATCH_PLAN"
    # The old resolver's selection/authority distinction remains unchanged.
    out["execution_authorized"] = False
    out["production_certified"] = False
    return out


def selected_owner_dispatch(spec, state, live, events, mode, runtime_root, local_root, receipt_reader, completion_reader=current_owner_completion, *, phase_reader=None, protected_reader=None):
    """Expose the incumbent owner-gated trial, not a source-read decision.
    Selection, actual runtime authorization and production certification are separate.
    No private source bytes are opened by G4.
    """
    sid = spec["source_id"]
    frontiers, fatal = frontier_view(state, live, events)
    key = f"{sid}:{mode}"
    sel = state.get("operational_selection", {}).get(key)
    quals = state.get("qualification", {}).get(key, [])
    c = sel.get("closure", {}) if sel else {}
    receipt = sel.get("owner_receipt", {}) if sel else {}
    out = {"development_frontiers": frontiers, "qualification": quals,
           "operational_selection": sel, "protected_baseline": state.get("protected_baseline"),
           "source_specific": state.get("source_specific", {}).get(sid, {}),
           "selection_class": "PROVISIONAL_OWNER_DISPATCH", "execution_authorized": False,
           "production_certified": False, "native_authority": "INCUMBENT_OWNER_GATE_REQUIRED",
           "independently_qualified_at_scope": qualification_matches(sel or {}, quals, key),
           "invocation_available": False, "invocation_ready": False}
    meta = spec["metadata_pin"]
    if (not sel or sel.get("selection_class") != "PROVISIONAL_OWNER_DISPATCH"
            or sel.get("selection_authority") != "EXISTING_CONSTRUCTION_OWNER_DISPATCH__REPORTED_NOT_NEW_GRANT"
            or c.get("source_class") != "ORIGINAL_SOURCE" or c.get("operation") != "source-to-C11"
            or c.get("source_sha256") != spec["identity"]["source_sha256"]
            or c.get("base_file_sha256") != meta["file_sha256"]
            or c.get("base_canonical_sha256") != meta["canonical_sha256"]):
        fatal.append("STALE_OR_FOREIGN_OWNER_DISPATCH_CLOSURE")
    if not isinstance(receipt, dict) or not receipt_reader(receipt, c):
        fatal.append("CURRENT_EXISTING_OWNER_DISPATCH_NOT_VERIFIED")
    if c.get("execution_protocol") == PHASED_PROTOCOL:
        return selected_phased_owner_dispatch(spec,state,events,mode,runtime_root,local_root,
            sel,out,fatal,phase_reader=phase_reader,protected_reader=protected_reader)
    head, tree, entry = c.get("implementation_sha"), c.get("tree_sha"), c.get("entrypoint")
    deps = c.get("dependencies")
    inputs = c.get("inputs")
    flags = ("--config", "--qualified-runtime-config", "--codebook", "--binding-dir", "--physical-root")
    if (not exact_sha(head) or not exact_sha(tree) or not exact_sha(c.get("entrypoint_blob"))
            or not isinstance(deps, dict) or deps.get("whole_checkout_tree") != tree
            or not all(exact_sha(v) for v in deps.values())
            or not c.get("runtime_config_sha256") or not c.get("owner_gate")
            or not isinstance(entry, str) or not entry.startswith("tools/") or not entry.endswith(".py")
            or ".." in Path(entry).parts or c.get("phases") != ["preflight", "project", "construct"]
            or c.get("country") != 8 or not isinstance(inputs, dict) or set(inputs) != set(flags)
            or any(not isinstance(v, str) or Path(v).is_absolute() or ".." in Path(v).parts for v in inputs.values())):
        fatal.append("INCOMPLETE_OR_INCOMPATIBLE_OWNER_DISPATCH")
    affected = {head, tree, *(deps.values() if isinstance(deps, dict) else [])}
    for e in list(state.get("adverse_evidence", [])) + events:
        if (e.get("head") in affected and scope_applies(e.get("scope", {}), sid, mode)
                and e.get("kind") in ("test_fail", "defect", "rejected", "superseded")):
            fatal.append(f"ADVERSE_EVIDENCE:{e['kind']}:{e['head']}")
    holds = list(fatal)
    if sel and "completion" in sel:
        receipt = sel["completion"]
        if not isinstance(receipt, dict) or not completion_reader(receipt, c):
            holds.append("OWNER_COMPLETION_RECEIPT_NOT_VERIFIED")
        out["completion"] = receipt
        out["next_operation_holds"] = out["source_specific"].get("holds_by_mode", {}).get("query", [])
        out["functional_succession"] = state.get("functional_succession")
        out["holds"] = sorted(set(holds))
        out["status"] = ("HQ_CURRENTNESS_HOLD" if holds else
                         "OWNER_REPORTED_COMPLETED__REUSE_EXISTING_RELEASES")
        # Completed construction is not a fresh dispatch or permission to query.
        return out
    if not fatal:
        out["required_checkout"] = {"sha": head, "tree_sha": tree, "entrypoint_blob": c["entrypoint_blob"]}
        out["owner_gate"] = c["owner_gate"]
        out["host_scope"] = c["host_scope"]
        out["limitations"] = c["limitations"]
        try:
            def git(*args):
                return subprocess.check_output(["git", "-C", str(runtime_root), *args],
                                               stderr=subprocess.PIPE, text=True).strip()
            if git("rev-parse", "HEAD") != head or git("rev-parse", "HEAD^{tree}") != tree:
                holds.append("SELECTED_RUNTIME_HEAD_OR_TREE_MISMATCH")
            if git("rev-parse", "HEAD:" + entry) != c["entrypoint_blob"]:
                holds.append("SELECTED_ENTRYPOINT_BLOB_MISMATCH")
            if git("status", "--porcelain", "--untracked-files=all"):
                holds.append("SELECTED_RUNTIME_WORKTREE_DIRTY")
        except (OSError, subprocess.CalledProcessError):
            holds.append("SELECTED_RUNTIME_CHECKOUT_UNAVAILABLE")
        paths = {k: str((Path(local_root).expanduser() / inputs[k]).resolve()) for k in flags}
        out["required_local_inputs"] = paths
        for flag, path in paths.items():
            if not Path(path).exists():
                holds.append("LOCAL_CUSTODY_MISSING:" + flag)
        # Exact command templates are useful even before local custody is recovered.
        # The actual owner runner reauthenticates all input bytes and current source
        # authority; G4 cannot substitute this advisory existence check for it.
        args = ["--expected-head", head, "--country", str(c["country"])]
        for flag in flags:
            args += [flag, paths[flag]]
        out["invocation_plan"] = [
            {"cwd": str(Path(runtime_root).resolve()),
             "argv": ["python", "-m", entry[:-3].replace("/", "."), phase, *args],
             "phase": phase, "requires": "Existing MainMac supervisor; proceed only after previous phase passes"}
            for phase in c["phases"]]
        out["invocation_available"] = True
        out["invocation_ready"] = not holds
    out["holds"] = sorted(set(holds))
    out["status"] = ("HQ_CURRENTNESS_HOLD" if fatal else
                     "PROVISIONAL_OWNER_DISPATCH_PLAN" if not holds else
                     "PROVISIONAL_OWNER_DISPATCH_PLAN_LOCAL_HOLD")
    return out


def succession_record(root, identity):
    """Resolve only existing seam/component/parity identities; no parallel catalogue."""
    def rows(path):
        data = subprocess.check_output(["git", "-C", str(root), "show", "HEAD:" + path],
                                       stderr=subprocess.PIPE)
        return list(map(json.loads, data.splitlines()))
    seams = rows(G4_SEAMS)
    direct = [r for r in seams if r["edge_id"] == identity]
    if not direct:
        refs = [r.get("functional_succession_ref") for path, key in
                ((G4_COMPONENTS, "id"), (G4_PARITY, "obligation_id"))
                for r in rows(path) if r[key] == identity]
        refs = [r for r in refs if r]
        if len(refs) != 1:
            raise ResolveRefusal("SUCCESSION_IDENTITY_NOT_RECONCILED:" + identity)
        direct = [r for r in seams if r["edge_id"] == refs[0]["seam"]
                  and r.get("functional_succession_r3", {}).get("observed_target") == refs[0]["target"]]
    if len(direct) != 1 or not direct[0].get("functional_succession_r3"):
        raise ResolveRefusal("SUCCESSION_IDENTITY_NOT_RECONCILED:" + identity)
    return direct[0]["edge_id"], direct[0]["functional_succession_r3"]


def succession_view(seam, record, observed_head, protected_head, observed_branches=None):
    holds = []
    if record.get("observed_target") != observed_head:
        holds.append("SUCCESSION_TARGET_DRIFT:" + str(observed_head))
    if record.get("protected_baseline") != protected_head:
        holds.append("PROTECTED_BASELINE_DRIFT:" + str(protected_head))
    # A branch without a PR is still a development frontier. Drift is not
    # permission to replace the immutable successful reference.
    observed_branches = observed_branches or {}
    for branch, expected in record.get("tracked_development_branches", {}).items():
        actual = observed_branches.get(branch)
        if not exact_sha(expected) or not exact_sha(actual) or actual != expected:
            holds.append("SUCCESSION_DEVELOPMENT_BRANCH_DRIFT:" + branch + ":" + str(actual))
    result = {"status": "HQ_CURRENTNESS_HOLD" if holds else "BOUNDED_SUCCESSION_TARGET_CURRENT",
              "seam": seam, "record": record, "live_target_head": observed_head,
              "live_protected_head": protected_head, "holds": holds,
              "live_development_branches": observed_branches,
              "execution_authorized": False, "production_certified": False,
              "exhaustive_frontier_check": False}
    if "golddust" in record:
        g = record["golddust"]
        result["work_priority"] = g["priority"]
        result["immutable_execution_reference"] = {
            "physical_head": g["reference"]["physical_head"],
            "logical_head": g["reference"]["logical_head"],
            "grade": g["reference"]["original_grade"]}
        result["common_executor"] = g["common_executor"]
        result["paused_downstream"] = g["paused"]["disposition"]
    return result


def succession_main(args):
    try:
        seam, record = succession_record(args.g4_root, args.seam)
        head = gh_json(f"repos/maidiu/rawlsing/pulls/{int(record['target_pr'])}")["head"]["sha"]
        protected = gh_json("repos/maidiu/rawlsing/branches/integration/pre-main-reconciliation-r1")["commit"]["sha"]
        observed_branches = {branch: gh_json("repos/maidiu/rawlsing/branches/" + branch)["commit"]["sha"]
                             for branch in record.get("tracked_development_branches", {})}
        plan = succession_view(seam, record, head, protected, observed_branches)
    except (OSError, subprocess.CalledProcessError, KeyError, StopIteration, ValueError, TypeError) as exc:
        plan = {"status": "HQ_CURRENTNESS_HOLD", "holds": ["SUCCESSION_RECORD_UNAVAILABLE:" + str(exc)],
                "execution_authorized": False, "production_certified": False}
    print(json.dumps(plan, sort_keys=True))
    return 2 if plan["holds"] else 0


def operational_main():
    ap = argparse.ArgumentParser(description="G4 metadata and source-to-C11 selection consultation")
    ap.add_argument("--operation", required=True, help="Exact operation registered in existing G4 seam")
    ap.add_argument("--source")
    ap.add_argument("--seam", help="Existing G4 seam, component or parity identity for functional succession")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--mode", choices=MODES, default="metadata")
    ap.add_argument("--g4-root", type=Path, default=REPO)
    ap.add_argument("--runtime-root", type=Path, default=REPO)
    ap.add_argument("--local-root", type=Path, default=Path.home())
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args()
    if args.operation == "functional-succession":
        if not args.seam or args.source or args.all:
            raise ResolveRefusal("EXACT_G4_ID_REQUIRED")
        return succession_main(args)
    if args.seam:
        raise ResolveRefusal("SEAM_REQUIRES_FUNCTIONAL_SUCCESSION")
    if args.source == "TEST_ONLY" and args.mode == "testonly" and not args.all:
        return trial_main(args)
    if args.operation != "source-to-C11":
        raise ResolveRefusal("ONLY_EXPLICIT_TESTONLY_SELECTION_ESTABLISHED_FOR_OPERATION")
    index = load_metadata_index(git_bytes(INDEX_COMMIT, INDEX_PATH))
    if args.all:
        if args.mode != "metadata" or args.source:
            raise ResolveRefusal("ALL35_METADATA_ONLY")
        print(json.dumps({"status": "INDEX_PINS_RESOLVED", "resolved": 35,
                          "rows": [metadata_spec(row) for row in index.values()]}))
        return 0
    if not args.source:
        raise ResolveRefusal("SOURCE_REQUIRED")
    state = None
    try:
        sid = source_id(args.source, index)
        spec = metadata_spec(index[sid])
    except ResolveRefusal:
        if args.source.casefold() not in ("src36", "arabbar9", "arab barometer wave 9",
                                          "arabbarometerwave9", "arab barometer wave ix"):
            raise
        try:
            state = load_operation_state(args.g4_root, args.operation)
            spec = supplementary_source_spec(args.source, state)
        except (ResolveRefusal, OSError, subprocess.CalledProcessError, KeyError, ValueError, TypeError) as exc:
            print(json.dumps({"status": "HQ_CURRENTNESS_HOLD", "source_id": "SRC36",
                              "holds": [str(exc)], "execution_authorized": False,
                              "invocation_ready": False}, sort_keys=True))
            return 2
        sid = spec["source_id"]
        # Supplemental metadata is privately retained and pinned by the existing
        # owner, not materialized by the historical all35 bundle materializer.
        if args.out_dir:
            raise ResolveRefusal("SUPPLEMENTARY_CONFIG_REQUIRES_EXISTING_OWNER_CUSTODY")
        if args.mode != "metadata" and spec["supplementary_admission_status"] != "RECEIVED":
            print(json.dumps({"status": "HQ_CURRENTNESS_HOLD", **spec,
                              "holds": ["SRC36_SOURCE_IDENTITY_ADMISSION_NOT_RECEIVED"],
                              "execution_authorized": False, "invocation_ready": False}, sort_keys=True))
            return 2
    if args.out_dir:
        # Use the existing materializer; no alternate config parser.
        materialized = resolve_one(HERE / "bundles" / f"{sid}.json", args.out_dir)
        if materialized["file_sha256"] != spec["metadata_pin"]["file_sha256"]:
            raise ResolveRefusal("MATERIALIZED_METADATA_NOT_SELECTED_PIN")
        spec["materialization"] = materialized
    if args.mode == "metadata":
        print(json.dumps({"status": ("SUPPLEMENTARY_PIN_RESOLVED" if
                                     "supplementary_admission_status" in spec else "INDEX_PIN_RESOLVED"),
                          **spec}, sort_keys=True))
        return 0
    try:
        if state is None:
            state = load_operation_state(args.g4_root, args.operation)
        try:
            live, events = read_live(state)
            selection = state.get("operational_selection", {}).get(f"{sid}:{args.mode}", {})
            if selection.get("selection_class") == "PROVISIONAL_OWNER_DISPATCH":
                if ("supplementary_admission_status" in spec and
                        (args.mode != "prepare" or selection.get("closure", {}).get("execution_protocol") != PHASED_PROTOCOL)):
                    raise ResolveRefusal("SUPPLEMENTARY_SOURCE_REQUIRES_COMMON_PHASED_PREPARE")
                plan = selected_owner_dispatch(spec, state, live, events, args.mode, args.runtime_root, args.local_root, current_owner_dispatch)
            else:
                plan = check_selection(spec, state, live, events, args.mode)
            current = gh_json("repos/maidiu/rawlsing/branches/integration/pre-main-reconciliation-r1")["commit"]["sha"]
            if current != state["protected_baseline"]["head"]:
                plan["holds"].append("PROTECTED_BASELINE_DRIFT:" + current)
                if plan.get("selection_class") == "PROVISIONAL_OWNER_DISPATCH":
                    plan["status"] = "HQ_CURRENTNESS_HOLD"
                    plan["invocation_available"] = False
                    plan["invocation_ready"] = False
                    plan.pop("invocation_plan", None)
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as exc:
            plan = check_selection(spec, state, {}, [], args.mode)
            plan["holds"].append("LIVE_GITHUB_INTAKE_UNAVAILABLE:" + type(exc).__name__)
        if plan.get("selection_class") != "PROVISIONAL_OWNER_DISPATCH":
            plan["holds"].extend(plan["source_specific"].get("holds_by_mode", {}).get(args.mode, []))
        # Only check the source's own branch here; an unrelated changed candidate
        # cannot revoke the completed historical receipt of another source.
        branch = plan.get("source_specific", {}).get("development", {}).get("branch")
        expected = (state.get("functional_succession") or {}).get("tracked_development_branches", {}).get(branch)
        if branch:
            try:
                actual = gh_json("repos/maidiu/rawlsing/branches/" + branch)["commit"]["sha"]
                plan["source_development_observed_head"] = actual
                if not exact_sha(expected) or not exact_sha(actual) or actual != expected:
                    plan["holds"].append("SOURCE_DEVELOPMENT_BRANCH_DRIFT:" + branch + ":" + str(actual))
            except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as exc:
                plan["holds"].append("SOURCE_DEVELOPMENT_BRANCH_UNAVAILABLE:" + branch + ":" + type(exc).__name__)
            if any(h.startswith(("SOURCE_DEVELOPMENT_BRANCH_DRIFT:", "SOURCE_DEVELOPMENT_BRANCH_UNAVAILABLE:"))
                   for h in plan["holds"]):
                plan["status"] = "HQ_CURRENTNESS_HOLD"
                plan["execution_authorized"] = False
                plan["invocation_available"] = False
                plan["invocation_ready"] = False
                plan.pop("invocation_plan", None)
    except (OSError, subprocess.CalledProcessError, KeyError, StopIteration, ValueError) as exc:
        plan = {"holds": ["G4_OPERATIONAL_SEAM_RECORD_UNAVAILABLE:" + type(exc).__name__],
                "execution_authorized": False}
    print(json.dumps({"status": "HQ_CURRENTNESS_HOLD", **spec, **plan}, sort_keys=True))
    return 0 if (plan.get("invocation_ready") or plan.get("status") == "OWNER_REPORTED_COMPLETED__REUSE_EXISTING_RELEASES") else 2


if __name__ == "__main__":
    import sys
    raise SystemExit(operational_main() if "--operation" in sys.argv else main())
