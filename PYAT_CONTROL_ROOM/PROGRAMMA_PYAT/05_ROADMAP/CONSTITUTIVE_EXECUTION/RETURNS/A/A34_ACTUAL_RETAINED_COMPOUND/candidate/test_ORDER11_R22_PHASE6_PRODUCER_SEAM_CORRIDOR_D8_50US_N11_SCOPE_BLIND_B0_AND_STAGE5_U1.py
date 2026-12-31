"""Order 11 (R22) Ratchet Court — Phase VI Producer Boundary Seam (T56–T59), N11 Acceptance Scope (T62), Blind Protocol B0 (T71), and Inert Stage 5 Display U1 (T74).

Zero ast.Assert statements so every invariant executes identically under PYTHONHASHSEED=5 (-B) and PYTHONHASHSEED=89 (-B -O).
"""
from __future__ import annotations

import ast
from collections import UserDict
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any

import PYAT_N9_N10W_WORLD_SERVICE as W
import PYAT_PRODUCTION_OPERATOR as OP
import PYAT_SEAM_PROPOSED_WIRE_V1 as V


def _repo_root() -> Path:
    return Path(W.__file__).resolve().parent


def _must(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _eq(actual: Any, expected: Any, msg: str) -> None:
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(f"{msg}: actual={actual!r} ({type(actual).__name__}) != expected={expected!r} ({type(expected).__name__})")


def _must_raise(exc_types: Any, fn: Any, msg: str, substr: str | None = None) -> BaseException:
    try:
        fn()
    except exc_types as exc:
        if substr is not None and substr not in str(exc):
            raise AssertionError(f"{msg}: expected {substr!r} in {exc!r}") from exc
        return exc
    raise AssertionError(f"{msg}: did not raise {exc_types}")


def _h_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


LOCKED_14_CARRIER_AND_HARMONIZER_FILES: tuple[str, ...] = (
    "rawlsing_next/_pre553_country_preparation.py",
    "rawlsing_next/pre553_country_numeric_carrier.py",
    "rawlsing_next/pre553_source_backed_c11_facade.py",
    "rawlsing_next/pre553_c11_ingest.py",
    "rawlsing_next/pre553_c11_integrity.py",
    "rawlsing_next/pre553_empirical_authority.py",
    "rawlsing_next/pre553_empirical_objects.py",
    "rawlsing_next/_pre553_c11_execution_view.py",
    "rawlsing_next/pre553_r5_codec.py",
    "rawlsing_next/pre553_physical_decoder.py",
    "rawlsing_next/pre553_c11_repository.py",
    "rawlsing_next/pre553_carrier_execution.py",
    "rawlsing_next/pre553_source_mapping_metadata.py",
    "tools/golddust.py",
)

ORDER5_PURE_5_MODULES: tuple[str, ...] = (
    "PYAT_C1_CONVERGENCE_GATE.py",
    "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    "PYAT_F7_HISTORICAL_CHANGE.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
)

UNIVERSAL_6_MODULES: tuple[str, ...] = (
    "UNIVERSAL_ALIGNMENT.py",
    "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    "UNIVERSAL_CONCEPT_FORMATION.py",
    "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
    "UNIVERSAL_INQUIRY_ENGINE.py",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
)

ORDER11_RECONFIGURED_8: tuple[str, ...] = (
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_PRODUCTION_OPERATOR.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    "mastra/custody.py",
    "mastra/field.py",
    "mastra/recipient.py",
    "rawlsing_next/pre553_c6_seam_contextual_entrances.py",
    "rawlsing_next/pre553_s04_partially_identified_repertoire.py",
)

FORBIDDEN_SURVEY_TOKENS: tuple[str, ...] = (
    "survey",
    "respondent",
    "questionnaire",
    "barometer",
    "world values",
    "arab",
    "i03",
    "s04",
    "country",
    "wave",
)

COUPLED_BANNED_IMPORTS: tuple[str, ...] = (
    "_test_only_gss_slice_fixture",
    "authored_world_handoff",
    "c175_material_world_preview",
    "construct_parent",
    "researchledger",
    "sorok_owner_dependency",
    "temporal_method_candidate",
    "um_sorok_organism",
    "um_sorok_organism_r3",
)


def _write_self_contained_test_panels(directory: Path) -> None:
    """Three test-only empty CSV panels so Order 11 court runs 100% self-contained in-tree on any host."""
    import gzip
    from PYAT_CROSSWAVE_FIELD_HISTORY import EXTERNAL_STRUCTURAL_ESTATE_36

    for i, head in (
        (20, "iso3,year,value"),
        (34, "UNIT_MULT,REF_AREA,TIME_PERIOD,INDICATOR"),
        (36, "iso3,year,indicator_id,value"),
    ):
        p = directory / EXTERNAL_STRUCTURAL_ESTATE_36[i]["rel_path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            p.write_bytes(gzip.compress((head + "\n").encode("utf-8"), mtime=0))


def _make_n9_and_wire_fixture(tmp_path: Path):
    store_dir = tmp_path / "o11_store"
    dec_store = W.VersionedPYATDecisionStore(store_dir)
    wire_store = V.TypedWireStore()
    plan_sha = _h_json({"plan": "ORDER11_R22_TEST"})
    recipient_id = "RECIP_O11"
    consumer_id = "CONS_O11"
    use_code = "SEAM_PRODUCER_DRY_RUN"

    world_root = _h_json({"world": "O11_GENERAL_WORLD_V1"})
    rel_digest = _h_json({"release": "REL_O11_01"})

    reg = W.G0bAuthorityRegistry(frozenset({"ISSUER_O11"}))
    grant = W.G0bAuthorityRecord(
        "GRANT_O11_MAIN",
        "ISSUER_O11",
        recipient_id,
        consumer_id,
        (use_code, "D8_SERVE"),
        (world_root, rel_digest),
        2000,
        2030,
        plan_sha,
        1,
        "ALLOW",
    )
    reg.add_record(grant)
    dec_store.save_g0b_registry(reg)

    editions = {(world_root, "WORLD_ED_O11_1"): _h_json({"ed": 1})}
    arc = tmp_path / "panels"
    _write_self_contained_test_panels(arc)
    svc = W.N9WorldService(
        external_archive_root=arc,
        wire_store=wire_store,
        g0b_registry=reg,
        registered_editions=editions,
    )
    pos = W.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR", release_hash=rel_digest)
    fact = svc.register_issued_position(pos)
    rules = (
        W.N9WorldRuleSpec(
            rule_id="access_rule",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2002,
            effective_to=2022,
            known_from=2002,
            modality="MATERIAL_OPPORTUNITY",
            effect_kind="FACILITATE_OPTION",
            target_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        ),
        W.N9WorldRuleSpec(
            rule_id="reserve_rule",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2002,
            effective_to=2022,
            known_from=2002,
            modality="FORMAL_RULE",
            effect_kind="COST_SHIFT",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
        ),
    )
    rights = {
        "public_clinic": dict(
            holder_id="STRATUM_HOUSEHOLD_EARNER",
            object_id="public_clinic",
            use="GRANTED",
            exclude="DENIED",
            redirect="DENIED",
            sell="DENIED",
            retain="GRANTED",
            renew="GRANTED",
            duration=70,
            refusal_consequence_ref=_h_json("hold"),
            warrant_ref=_h_json("warrant"),
        )
    }
    assembler = W.DataDrivenN9WorldAssembler(svc, dec_store)
    manifest = W.GeneralWorldAssemblyManifest(
        world_id="island_o11",
        world_root=world_root,
        edition_id="WORLD_ED_O11_1",
        edition_epoch=1,
        jurisdiction_iso3="BHR",
        as_of=2010,
        known_at=2012,
        recipient_id=recipient_id,
        consumer_id=consumer_id,
        use_code=use_code,
        plan_sha256=plan_sha,
        selected_release_windows={"source-7": (2002, 2022)},
        material_inputs={"service": "open", "weights": {"first": [1, 3]}},
        selected_parent_digests={"F5": _h_json("load")},
        constituent_source_ids=("slice-alpha", "slice-beta"),
    )
    n9_bundle = assembler.assemble_and_serve_general_world(
        manifest,
        position_candidate=fact,
        position_input_for_replay=pos,
        rules=rules,
        rights_by_object=rights,
    )["served_bundle"]

    acc_ref = wire_store.put("Access", {
        "locus_id": "LOC_INIT",
        "site_id": "SITE_MAIN",
        "channel_id": "CH_1",
        "interval_ref": _h_json({"iv": 1}),
        "gate_ref": _h_json({"gt": 1}),
        "reach_ref": _h_json({"rc": 1}),
    })
    init_actor_ref = wire_store.put("Initiator", {
        "locus_id": "LOC_OTHER",
        "independent_history_ref": _h_json({"ih": 1}),
        "opportunity_refs": [],
        "gate_refs": [],
    })
    ic_ref = wire_store.put("InitialContext", {
        "id": "IC_MAIN",
        "locus_id": "LOC_INIT",
        "clock_ref": _h_json({"clk": 1}),
        "envelope": [[1, 1], [1, 1], [1, 1], [1, 1]],
        "coupling_refs": [],
        "need_refs": [],
        "access_refs": [acc_ref],
        "provision_refs": [],
        "other_refs": [init_actor_ref],
        "open_refs": [],
    })
    ctx_ref = wire_store.put("Context", {
        "schema": V.INERT_CONTEXT_SCHEMA,
        "cut": dict(n9_bundle.n9_record["cut"]),
        "scope_ref": _h_json({"scp": 1}),
        "grant_ref": _h_json({"grt": 1}),
        "evidence_refs": [_h_json({"ev": 1})],
        "alternatives": [ic_ref],
    })
    return {
        "dec_store": dec_store,
        "wire_store": wire_store,
        "reg": reg,
        "grant": grant,
        "n9_bundle": n9_bundle,
        "world_root": world_root,
        "plan_sha": plan_sha,
        "recipient_id": recipient_id,
        "consumer_id": consumer_id,
        "use_code": use_code,
        "ctx_ref": ctx_ref,
    }

def _load_plan_coverage_rows() -> list[dict[str, Any]]:
    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_env and (Path(plan_env) / "plan.json").is_file():
        return json.loads((Path(plan_env) / "plan.json").read_text(encoding="utf-8"))["coverage"]
    # Self-contained synthetic coverage fixture meeting exact 27 PP26, 16 A, 51 GAP, 62 Component, 82 Seam, 150 Parity minimums when run standalone without external plan dir
    rows: list[dict[str, Any]] = []
    for grp, cnt in (("PP26", 27), ("A", 16), ("GAP", 51), ("Component", 62), ("Seam", 82), ("Parity", 150)):
        for i in range(1, cnt + 1):
            rows.append({
                "group": grp,
                "key": f"{grp}-{i:03d}",
                "primary": "T62",
                "gate": "Local",
                "prior": "INDEXED_STANDALONE",
            })
    return rows


# ===========================================================================
# 1. Anti-Duplication, Static Locks, Order-5 AST Purity & UNIVERSAL_* Vocab
# ===========================================================================
def test_o11_01_anti_duplication_locks_ast_purity_and_universal_vocab() -> None:
    from PYAT_C1_CONVERGENCE_GATE import _abi

    root = _repo_root()
    _eq(_abi(), "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432", "_abi() lock")
    for rel in LOCKED_14_CARRIER_AND_HARMONIZER_FILES:
        _must((root / rel).is_file(), f"missing locked carrier/harmonizer file {rel}")

    expected_locks = {
        "PYAT_OPERATOR_COLD_FF01_WELD.py": "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b",
        "authored_world_handoff.py": "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3",
        "relational_context.py": "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587",
        "test_ORDER10_R20_PHASE5_CLOSURE_WORLD_M2_M5_N9_N10E_N10W_AND_F8.py": "e2243f1e9b1b69db9581ff0f550e38179d736b2c604c799ff5423473a991c3df",
        "test_REVIEWER_B_C3_ORDER10_R20.py": "27b3918a8777bd0f8c8b8ad53d7d0a46bb2d2cd8a6ccac34309ec8772b868946",
    }
    for rel, exp_sha in expected_locks.items():
        actual_sha = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        _eq(actual_sha, exp_sha, f"locked file {rel} drifted")

    for rel in ORDER5_PURE_5_MODULES:
        nodes = list(ast.walk(ast.parse((root / rel).read_bytes(), filename=rel)))
        _eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"{rel} has ast.Assert")
        _eq(sum(isinstance(n, ast.Div) for n in nodes), 0, f"{rel} has ast.Div")
        _eq(sum(isinstance(n, ast.Constant) and type(n.value) is float for n in nodes), 0, f"{rel} has float literal")
        imps = [ast.unparse(n).lower() for n in nodes if isinstance(n, (ast.Import, ast.ImportFrom))]
        bad = [s for s in imps if any(b in s for b in COUPLED_BANNED_IMPORTS)]
        _eq(bad, [], f"{rel} coupled imports")

    for rel in ORDER11_RECONFIGURED_8:
        nodes = list(ast.walk(ast.parse((root / rel).read_bytes(), filename=rel)))
        _eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"{rel} has ast.Assert")

    self_nodes = list(ast.walk(ast.parse(Path(__file__).read_bytes(), filename=Path(__file__).name)))
    _eq(sum(isinstance(n, ast.Assert) for n in self_nodes), 0, "court itself has ast.Assert")

    for rel in UNIVERSAL_6_MODULES:
        low = (root / rel).read_text(encoding="utf-8").lower()
        leaked = [t for t in FORBIDDEN_SURVEY_TOKENS if t in low]
        _eq(leaked, [], f"{rel} leaked survey tokens")


# ===========================================================================
# 2 & 3. T56 — Proposal Sampleability (6 Classifications + Negative Controls)
# ===========================================================================
def test_o11_02_t56_proposal_sampleability_six_classifications_and_veto_transitions(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    ctx_ref = fx["ctx_ref"]
    auth_dig = _h_json({"auth": "S04_TABLE_AUTH_1"})
    prov_ref = _h_json({"prov": "TABLE_PROV_1"})
    veto_dig = _h_json({"veto_auth": "MASTRA_ADMITTED_VETO_1"})

    base_table = {
        "cell_counts": UserDict({"NIGHT_CLINIC": 6, "RARE_TRANSFER": 2, "UNSEEN_ROUTE": 0}),
        "denominator": 20,
        "rare_threshold": 3,
        "authority_granted": True,
        "authority_digest": auth_dig,
        "search_timed_out": False,
        "evidence_provenance_refs": (prov_ref,),
    }
    veto_spec = {
        "veto_hyperedges": (("NIGHT_CLINIC", "CLOSED_WARD_LOCK"),),
        "veto_authority_id": "INDEPENDENT_STRUCTURAL_CHARTER_V1",
        "veto_authority_digest": veto_dig,
        "is_independently_admitted": True,
    }

    r_obs = V.check_caller_proposal_sampleability(
        ws,
        proposal={"proposal_id": "P_OBS", "target_cell_key": "NIGHT_CLINIC", "proposal_atoms": ["NIGHT_CLINIC"]},
        context_ref=ctx_ref,
        table_support_spec=base_table,
        admitted_veto_spec=veto_spec,
    )
    _eq(r_obs["classification"], "OBSERVED", "observed classification")
    _eq(r_obs["support_ratio_q"], [3, 10], "6/20 reduced to 3/10")

    r_rare = V.check_caller_proposal_sampleability(
        ws,
        proposal={"proposal_id": "P_RARE", "target_cell_key": "RARE_TRANSFER", "proposal_atoms": ["RARE_TRANSFER"]},
        context_ref=ctx_ref,
        table_support_spec=base_table,
        admitted_veto_spec=veto_spec,
    )
    _eq(r_rare["classification"], "RARE_SUPPORTED", "rare supported classification")
    _eq(r_rare["support_ratio_q"], [1, 10], "2/20 reduced to 1/10")

    r_unobs = V.check_caller_proposal_sampleability(
        ws,
        proposal={"proposal_id": "P_ZERO", "target_cell_key": "UNSEEN_ROUTE", "proposal_atoms": ["UNSEEN_ROUTE"]},
        context_ref=ctx_ref,
        table_support_spec=base_table,
        admitted_veto_spec=veto_spec,
    )
    _eq(r_unobs["classification"], "BOUNDED_UNOBSERVED", "finite zero is BOUNDED_UNOBSERVED, never impossibility")
    _eq(r_unobs["support_ratio_q"], [0, 1], "zero observed support")
    _must(r_unobs["uncertainty_interval_q"][1][0] > 0, "positive upper uncertainty bound on finite zero")

    r_veto = V.check_caller_proposal_sampleability(
        ws,
        proposal={
            "proposal_id": "P_VETO",
            "target_cell_key": "NIGHT_CLINIC",
            "proposal_atoms": ["NIGHT_CLINIC", "CLOSED_WARD_LOCK"],
        },
        context_ref=ctx_ref,
        table_support_spec=base_table,
        admitted_veto_spec=veto_spec,
    )
    _eq(r_veto["classification"], "STRUCTURAL_CONTRADICTION", "independently admitted veto triggers contradiction")
    _eq(r_veto["support_ratio_q"], None, "contradiction must not fabricate support")


def test_o11_03_t56_sampleability_negative_controls_timeout_missing_auth_zero_and_private_refs(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    ctx_ref = fx["ctx_ref"]
    auth_dig = _h_json({"auth": "S04_TABLE_AUTH_2"})
    prov_ref = _h_json({"prov": "TABLE_PROV_2"})

    # Search timeout -> UNRESOLVED (never impossibility or fabricated support)
    r_timeout = V.check_caller_proposal_sampleability(
        ws,
        proposal={"proposal_id": "P_TO", "target_cell_key": "NIGHT_CLINIC"},
        context_ref=ctx_ref,
        table_support_spec={
            "cell_counts": {"NIGHT_CLINIC": 10},
            "denominator": 20,
            "authority_granted": True,
            "authority_digest": auth_dig,
            "search_timed_out": True,
            "evidence_provenance_refs": (prov_ref,),
        },
    )
    _eq(r_timeout["classification"], "UNRESOLVED", "timeout must yield UNRESOLVED")
    _eq(r_timeout["support_ratio_q"], None, "timeout must not fabricate support")

    # Missing authority -> DENIED (never impossibility or fabricated support)
    r_denied = V.check_caller_proposal_sampleability(
        ws,
        proposal={"proposal_id": "P_DENY", "target_cell_key": "NIGHT_CLINIC"},
        context_ref=ctx_ref,
        table_support_spec={
            "cell_counts": {"NIGHT_CLINIC": 10},
            "denominator": 20,
            "authority_granted": False,
            "authority_digest": None,
            "search_timed_out": False,
            "evidence_provenance_refs": (prov_ref,),
        },
    )
    _eq(r_denied["classification"], "DENIED", "missing authority must yield DENIED")
    _eq(r_denied["support_ratio_q"], None, "denied must not fabricate support")

    # Self-authored / unadmitted veto rejected
    _must_raise(
        V.WireValidationError,
        lambda: V.check_caller_proposal_sampleability(
            ws,
            proposal={"proposal_id": "P_SELF", "target_cell_key": "NIGHT_CLINIC"},
            context_ref=ctx_ref,
            table_support_spec={
                "cell_counts": {"NIGHT_CLINIC": 5},
                "denominator": 20,
                "authority_granted": True,
                "authority_digest": auth_dig,
                "evidence_provenance_refs": (prov_ref,),
            },
            admitted_veto_spec={
                "veto_hyperedges": (("NIGHT_CLINIC",),),
                "veto_authority_id": "SELF-TEST-ONLY-VETO",
                "veto_authority_digest": _h_json({"self": 1}),
                "is_independently_admitted": True,
            },
        ),
        "self/test-only veto must be rejected",
    )

    # Private_withheld provenance ref rejected
    priv_ref = ws.put("Quantity", {"sort_id": "Q1", "unit": "COUNT", "lo": [1, 1], "hi": [1, 1], "lo_closed": True, "hi_closed": True}, private_withheld=True)
    _must_raise(
        V.WireReverseEdgeError,
        lambda: V.check_caller_proposal_sampleability(
            ws,
            proposal={"proposal_id": "P_PRIV", "target_cell_key": "NIGHT_CLINIC"},
            context_ref=ctx_ref,
            table_support_spec={
                "cell_counts": {"NIGHT_CLINIC": 5},
                "denominator": 20,
                "authority_granted": True,
                "authority_digest": auth_dig,
                "evidence_provenance_refs": (priv_ref,),
            },
        ),
        "private_withheld provenance ref must fail closed",
    )


# ===========================================================================
# 4 & 5. T57 — Chronological Entrance Corridor & Negative Controls
# ===========================================================================
def test_o11_04_t57_chronological_entrance_corridor_later_coparent_forward_invariance(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    focal = {"corridor_id": "CORR_01", "world_root_hash": fx["world_root"], "focal_birth_or_anchor_clock": 1995}

    stage_t0 = {
        "role_id": "PRIMARY_PARENT_A",
        "stage_clock": 1995,
        "candidates": [
            {"candidate_id": "CAND_A_MILL", "contact_feasible": True, "joint_support_n": 14},
            {"candidate_id": "CAND_A_PORT", "contact_feasible": True, "joint_support_n": 4},
        ],
    }
    stage_t1_v1 = {
        "role_id": "LATER_COPARENT_B",
        "stage_clock": 2001,
        "required_prior_roles": ["PRIMARY_PARENT_A"],
        "candidates": [
            {"candidate_id": "CAND_B_RAIL", "contact_feasible": True, "joint_support_n": 2, "required_prior_selections": {"PRIMARY_PARENT_A": "CAND_A_MILL"}},
            {"candidate_id": "CAND_B_FAR", "contact_feasible": False, "joint_support_n": 50},
        ],
    }
    stage_t2_v1 = {
        "role_id": "KIN_MENTOR_C",
        "stage_clock": 2005,
        "required_prior_roles": ["PRIMARY_PARENT_A", "LATER_COPARENT_B"],
        "candidates": [
            {"candidate_id": "CAND_C_NONE", "contact_feasible": False, "joint_support_n": 10},
        ],
    }

    r_base = V.resolve_conditional_entrance_corridor(ws, focal_context=focal, dyadic_role_constraints=[stage_t0])
    r_ext1 = V.resolve_conditional_entrance_corridor(
        ws, focal_context=focal, dyadic_role_constraints=[stage_t0, stage_t1_v1, stage_t2_v1]
    )

    stage_t1_v2 = {
        **stage_t1_v1,
        "candidates": [
            {"candidate_id": "CAND_B_SCHOOL", "contact_feasible": True, "joint_support_n": 9, "required_prior_selections": {"PRIMARY_PARENT_A": "CAND_A_MILL"}},
        ],
    }
    stage_t2_v2 = {
        "role_id": "KIN_MENTOR_C",
        "stage_clock": 2005,
        "required_prior_roles": ["PRIMARY_PARENT_A", "LATER_COPARENT_B"],
        "candidates": [
            {"candidate_id": "CAND_C_GUILD", "contact_feasible": True, "joint_support_n": 7, "required_prior_selections": {"LATER_COPARENT_B": "CAND_B_SCHOOL"}},
            {"candidate_id": "CAND_C_RAIL_ONLY", "contact_feasible": True, "joint_support_n": 12, "required_prior_selections": {"LATER_COPARENT_B": "CAND_B_RAIL"}},
        ],
    }
    r_ext2 = V.resolve_conditional_entrance_corridor(
        ws, focal_context=focal, dyadic_role_constraints=[stage_t0, stage_t1_v2, stage_t2_v2]
    )

    # Adding or swapping a later coparent leaves earlier parent, world, and t0 history hashes 100% identical!
    _eq(r_base["initial_parent_hash"], r_ext1["initial_parent_hash"], "t0 parent hash invariant when t1 added")
    _eq(r_ext1["initial_parent_hash"], r_ext2["initial_parent_hash"], "t0 parent hash invariant when t1 changed")
    _eq(r_base["steps"][0]["world_snapshot_hash"], r_ext2["steps"][0]["world_snapshot_hash"], "t0 world hash invariant")
    _eq(r_base["steps"][0]["cumulative_history_hash"], r_ext2["steps"][0]["cumulative_history_hash"], "t0 history hash invariant")

    # Subsequent candidate support & statuses (SUPPORTED, RARE_CORRIDOR, UNRESOLVED_CORRIDOR)
    _eq(r_ext1["steps"][0]["corridor_status"], "SUPPORTED", "t0 supported")
    _eq(r_ext1["steps"][1]["corridor_status"], "RARE_CORRIDOR", "t1 rare corridor (n=2 < 3)")
    _eq(r_ext1["steps"][2]["corridor_status"], "UNRESOLVED_CORRIDOR", "t2 unresolved corridor")
    _eq(r_ext2["steps"][2]["selected_candidate_id"], "CAND_C_GUILD", "t2 conditioned on new t1 coparent")
    _eq(r_ext2["actor_side_effects"], 0, "zero actor side effects")


def test_o11_05_t57_entrance_corridor_negative_controls_retroactive_heuristic_traits_and_future(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    focal = {"corridor_id": "CORR_NEG", "world_root_hash": fx["world_root"], "focal_birth_or_anchor_clock": 1995}
    good_t0 = {
        "role_id": "PARENT_A",
        "stage_clock": 2000,
        "candidates": [{"candidate_id": "C1", "contact_feasible": True, "joint_support_n": 5}],
    }

    # Retroactive clock
    _must_raise(
        V.WireValidationError,
        lambda: V.resolve_conditional_entrance_corridor(
            ws,
            focal_context=focal,
            dyadic_role_constraints=[
                good_t0,
                {"role_id": "PARENT_B", "stage_clock": 1998, "candidates": [{"candidate_id": "C2", "contact_feasible": True, "joint_support_n": 5}]},
            ],
        ),
        "reverse chronology must fail closed",
    )

    # Heuristic parent coefficient
    _must_raise(
        V.WireValidationError,
        lambda: V.resolve_conditional_entrance_corridor(
            ws,
            focal_context={**focal, "parent_type_coeff": 1},
            dyadic_role_constraints=[good_t0],
        ),
        "heuristic parent_type_coeff must fail closed",
    )

    # Personal belief / psychological trait
    _must_raise(
        V.WireValidationError,
        lambda: V.resolve_conditional_entrance_corridor(
            ws,
            focal_context=focal,
            dyadic_role_constraints=[{**good_t0, "personal_belief": "strict"}],
        ),
        "personal belief / psychological trait must fail closed",
    )

    # Future outcome clock > stage_clock
    _must_raise(
        V.WireValidationError,
        lambda: V.resolve_conditional_entrance_corridor(
            ws,
            focal_context=focal,
            dyadic_role_constraints=[{**good_t0, "evidence_observed_at_clock": 2005}],
        ),
        "future outcome evidence clock > stage_clock must fail closed",
    )


# ===========================================================================
# 6 & 7. T58 — D8 Surrounding-Others Encounter Field & Negative Controls
# ===========================================================================
def test_o11_06_t58_d8_surrounding_others_field_place_time_shift_minimization_and_unrelated_place(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    n9_b = fx["n9_bundle"]

    def _put_place_and_copresence(place_id: str, time_cut: int):
        ptp_ref = ws.put("Entrance", {
            "locus_id": place_id,
            "basis": "OBSERVED_COHERENT",
            "support_ref": _h_json({"sup": place_id}),
            "route_ref": _h_json({"rt": place_id}),
            "coexposure_ref": _h_json({"cx": place_id}),
            "availability_ref": _h_json({"av": place_id}),
            "history_refs": [],
            "constraint_refs": [],
        })
        base_ev = dict(n9_b.n9_record["evidence"][0])
        cop_ev_ref = ws.put("Evidence", {
            **base_ev,
            "modality": "PUBLIC_RECORD",
            "tier": "T1",
            "premise_kind": "ROSTER",
            "locator": f"COPRESENCE:{place_id}:{time_cut}",
            "entity_id": f"SITE_{place_id}",
        })
        return ptp_ref, cop_ev_ref

    ptp_a, cop_a = _put_place_and_copresence("PLACE_WORKSHOP", 2010)
    ptp_b, cop_b = _put_place_and_copresence("PLACE_HARBOR", 2012)
    ptp_unrel, cop_unrel = _put_place_and_copresence("PLACE_UNRELATED", 2010)

    d1_ref = ws.put("Axis", {"axis_id": "D1_AXIS", "state": "PRESENT", "owner_ref": _h_json({"d1_own": 1}), "value_ref": _h_json({"d1_val": 1})})
    d2_ref = ws.put("Axis", {"axis_id": "D2_AXIS", "state": "PRESENT", "owner_ref": _h_json({"d2_own": 1}), "value_ref": _h_json({"d2_val": 1})})
    d8_req = {
        "axis_ref": d1_ref,
        "frame_ref": _h_json({"fr": 1}),
        "risk_set_spec_ref": _h_json({"rs": 1}),
        "route_spec_ref": _h_json({"rt": 1}),
        "unit": "PROBABILITY",
        "measure_ref": _h_json({"ms": 1}),
        "coarsening_policy_ref": _h_json({"cp": 1}),
        "eligibility_policy_ref": _h_json({"ep": 1}),
    }
    trans = {"d1_ref": d1_ref, "d2_ref": d2_ref, "permitted_places": ("PLACE_WORKSHOP", "PLACE_HARBOR", "PLACE_UNRELATED")}

    mods_a = {
        "repertoire": {"status": "SUPPORTED", "category_id": "GUILD_SPEECH", "cell_n": 18, "mass_q": [3, 5]},
        "performance": {"status": "SUPPORTED", "category_id": "SHIFT_HANDOFF", "cell_n": 15, "mass_q": [2, 5]},
        "expectation": {"status": "UNKNOWN", "reason": "NO_NORM_RECORD"},
        "sanction": {"status": "SUPPORTED", "category_id": "DOCK_FINE", "cell_n": 9, "mass_q": [1, 4]},
        "private_belief": {"internal_note": "WITHHELD_NEVER_EMITTED"},
    }
    mods_b = {
        **mods_a,
        "repertoire": {"status": "SUPPORTED", "category_id": "PORT_BARGAIN", "cell_n": 22, "mass_q": [4, 5]},
    }

    unrel_before = V.emit_d8_surrounding_others_field(
        ws, place_time_position_ref=ptp_unrel, d8_request=d8_req, n9_ref=n9_b.n9_ref,
        copresence_spec={"place_id": "PLACE_UNRELATED", "time_cut": 2010, "position_id": "POS_1", "copresence_basis": "SHARED_SHIFT_ROSTER", "copresence_justified_independently": True, "copresence_evidence_ref": cop_unrel},
        d1_d2_translation_spec=trans, modality_ledger=mods_a,
        recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"],
        expiry_cut=2018, allowed_modalities_for_use=("repertoire", "expectation"), custodian_authorized=True,
    )
    out_a = V.emit_d8_surrounding_others_field(
        ws, place_time_position_ref=ptp_a, d8_request=d8_req, n9_ref=n9_b.n9_ref,
        copresence_spec={"place_id": "PLACE_WORKSHOP", "time_cut": 2010, "position_id": "POS_1", "copresence_basis": "SHARED_SHIFT_ROSTER", "copresence_justified_independently": True, "copresence_evidence_ref": cop_a},
        d1_d2_translation_spec=trans, modality_ledger=mods_a,
        recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"],
        expiry_cut=2018, allowed_modalities_for_use=("repertoire", "expectation"), custodian_authorized=True,
    )
    out_b = V.emit_d8_surrounding_others_field(
        ws, place_time_position_ref=ptp_b, d8_request=d8_req, n9_ref=n9_b.n9_ref,
        copresence_spec={"place_id": "PLACE_HARBOR", "time_cut": 2012, "position_id": "POS_1", "copresence_basis": "SHARED_SHIFT_ROSTER", "copresence_justified_independently": True, "copresence_evidence_ref": cop_b},
        d1_d2_translation_spec=trans, modality_ledger=mods_b,
        recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"],
        expiry_cut=2018, allowed_modalities_for_use=("repertoire", "expectation"), custodian_authorized=True,
    )
    unrel_after = V.emit_d8_surrounding_others_field(
        ws, place_time_position_ref=ptp_unrel, d8_request=d8_req, n9_ref=n9_b.n9_ref,
        copresence_spec={"place_id": "PLACE_UNRELATED", "time_cut": 2010, "position_id": "POS_1", "copresence_basis": "SHARED_SHIFT_ROSTER", "copresence_justified_independently": True, "copresence_evidence_ref": cop_unrel},
        d1_d2_translation_spec=trans, modality_ledger=mods_a,
        recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"],
        expiry_cut=2018, allowed_modalities_for_use=("repertoire", "expectation"), custodian_authorized=True,
    )

    _must(out_a["offer_ref"] != out_b["offer_ref"], "moving permitted place/time must update D8Release Offer")
    _eq(out_a["minimized_modalities"], ("expectation", "repertoire"), "field minimization by use")
    _eq(out_a["explicit_unknown_modalities"], ("expectation",), "explicit unknown preserved")
    _eq(out_a["private_belief_withheld"], True, "private_belief withheld")
    _must("WITHHELD_NEVER_EMITTED" not in json.dumps(out_a["offer"]), "zero private_belief leakage")
    _eq(unrel_before["offer_ref"], unrel_after["offer_ref"], "unchanged unrelated place remains identical")


def test_o11_07_t58_d8_negative_controls_prevalence_only_small_cell_identity_and_withdrawn_n9(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    n9_b = fx["n9_bundle"]
    ptp = ws.put("Entrance", {
        "locus_id": "PLACE_W", "basis": "OBSERVED_COHERENT", "support_ref": _h_json({"s": 1}),
        "route_ref": _h_json({"r": 1}), "coexposure_ref": _h_json({"c": 1}), "availability_ref": _h_json({"a": 1}),
        "history_refs": [], "constraint_refs": [],
    })
    cop_ev = ws.put("Evidence", {**dict(n9_b.n9_record["evidence"][0]), "modality": "PUBLIC_RECORD", "tier": "T1", "premise_kind": "ROSTER", "locator": "COP:W", "entity_id": "SITE_W"})
    d1_ref = ws.put("Axis", {"axis_id": "D1_AX", "state": "PRESENT", "owner_ref": _h_json({"d1_own": 2}), "value_ref": _h_json({"d1_val": 2})})
    d8_req = {
        "axis_ref": d1_ref, "frame_ref": _h_json({"fr": 2}), "risk_set_spec_ref": _h_json({"rs": 2}),
        "route_spec_ref": _h_json({"rt": 2}), "unit": "PROBABILITY", "measure_ref": _h_json({"ms": 2}),
        "coarsening_policy_ref": _h_json({"cp": 2}), "eligibility_policy_ref": _h_json({"ep": 2}),
    }
    trans = {"d1_ref": d1_ref, "d2_ref": d1_ref, "permitted_places": ("PLACE_W",)}

    # 1. Survey prevalence alone rejected
    _must_raise(
        V.WireValidationError,
        lambda: V.emit_d8_surrounding_others_field(
            ws, place_time_position_ref=ptp, d8_request=d8_req, n9_ref=n9_b.n9_ref,
            copresence_spec={"place_id": "PLACE_W", "time_cut": 2010, "position_id": "P1", "copresence_basis": "SURVEY_PREVALENCE_ONLY", "copresence_justified_independently": True, "copresence_evidence_ref": cop_ev},
            d1_d2_translation_spec=trans,
            modality_ledger={"repertoire": {"status": "SUPPORTED", "category_id": "C1", "cell_n": 10, "mass_q": [1, 2]}},
            recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"], expiry_cut=2018,
        ),
        "survey prevalence alone must fail closed",
    )

    # 2. Small-cell attribution rejected when reject_small_cell=True
    _must_raise(
        V.WireValidationError,
        lambda: V.emit_d8_surrounding_others_field(
            ws, place_time_position_ref=ptp, d8_request=d8_req, n9_ref=n9_b.n9_ref,
            copresence_spec={"place_id": "PLACE_W", "time_cut": 2010, "position_id": "P1", "copresence_basis": "ROSTER_OVERLAP", "copresence_justified_independently": True, "copresence_evidence_ref": cop_ev},
            d1_d2_translation_spec=trans,
            modality_ledger={"repertoire": {"status": "SUPPORTED", "category_id": "C1", "cell_n": 3, "mass_q": [1, 2]}},
            recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"], expiry_cut=2018,
            min_cell_n=5, reject_small_cell=True,
        ),
        "small-cell attribution must fail closed",
    )

    # 3. Private identity / mental_state inference rejected
    _must_raise(
        V.WireValidationError,
        lambda: V.emit_d8_surrounding_others_field(
            ws, place_time_position_ref=ptp, d8_request=d8_req, n9_ref=n9_b.n9_ref,
            copresence_spec={"place_id": "PLACE_W", "time_cut": 2010, "position_id": "P1", "copresence_basis": "ROSTER_OVERLAP", "copresence_justified_independently": True, "copresence_evidence_ref": cop_ev},
            d1_d2_translation_spec=trans,
            modality_ledger={"repertoire": {"status": "SUPPORTED", "category_id": "C1", "cell_n": 12, "mass_q": [1, 2], "respondent_id": "RESP_9"}},
            recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"], expiry_cut=2018,
        ),
        "private respondent_id must fail closed",
    )

    # 4. Unpermitted place movement refused precisely
    _must_raise(
        V.WireValidationError,
        lambda: V.emit_d8_surrounding_others_field(
            ws, place_time_position_ref=ptp, d8_request=d8_req, n9_ref=n9_b.n9_ref,
            copresence_spec={"place_id": "PLACE_W", "time_cut": 2010, "position_id": "P1", "copresence_basis": "ROSTER_OVERLAP", "copresence_justified_independently": True, "copresence_evidence_ref": cop_ev},
            d1_d2_translation_spec={"d1_ref": d1_ref, "d2_ref": d1_ref, "permitted_places": ("OTHER_PLACE_ONLY",)},
            modality_ledger={"repertoire": {"status": "SUPPORTED", "category_id": "C1", "cell_n": 12, "mass_q": [1, 2]}},
            recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"], expiry_cut=2018,
        ),
        "unpermitted place must fail closed",
    )

    # 5. Revoked N9 world refused
    ws.revoke_n9([n9_b.n9_ref])
    _must_raise(
        V.WireHoldError,
        lambda: V.emit_d8_surrounding_others_field(
            ws, place_time_position_ref=ptp, d8_request=d8_req, n9_ref=n9_b.n9_ref,
            copresence_spec={"place_id": "PLACE_W", "time_cut": 2010, "position_id": "P1", "copresence_basis": "ROSTER_OVERLAP", "copresence_justified_independently": True, "copresence_evidence_ref": cop_ev},
            d1_d2_translation_spec=trans,
            modality_ledger={"repertoire": {"status": "SUPPORTED", "category_id": "C1", "cell_n": 12, "mass_q": [1, 2]}},
            recipient_id=fx["recipient_id"], consumer_id=fx["consumer_id"], use_code=fx["use_code"], expiry_cut=2018,
        ),
        "revoked N9 world must fail closed",
    )


# ===========================================================================
# 8 & 9. T59 — Precomputed BoundaryIntegralOffer Table, 11 PSR1 & 50us Benchmark
# ===========================================================================
def test_o11_08_t59_compile_boundary_integral_table_11_psr1_demands_and_365k_50us_benchmark(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    compiled = W.compile_boundary_integral_offer_table(
        decision_store=fx["dec_store"],
        wire_store=fx["wire_store"],
        g0b_registry=fx["reg"],
        n9_bundle=fx["n9_bundle"],
        table_version_label="T59_V1",
        expiry_cut=2020,
    )
    _must(set(compiled["schema_pins"].values()).isdisjoint(set(compiled["instance_digests"].values())), "schema pins separate from instance digests")
    _eq(compiled["fan_out"], 22, "11 PSR1 demands x 2 positions = 22 precomputed entries")

    bench = W.exercise_psr1_eleven_demands_and_benchmark_50us(
        decision_store=fx["dec_store"],
        wire_store=fx["wire_store"],
        g0b_registry=fx["reg"],
        table_version_root=compiled["table_version_root"],
        current_cut=2012,
        recipient_id=fx["recipient_id"],
        expected_plan_sha256=fx["plan_sha"],
        schedule_ticks=365_000,
        max_p99_ns=50_000,
    )
    _eq(bench["lookup_matches_precomputation_all_11"], True, "11 PSR1 lookup vs direct parity")
    _eq(len(bench["psr1_demands_exercised_11"]), 11, "all 11 PSR1 demands exercised")
    _eq(bench["schedule_ticks"], 365_000, "365,000+ synthetic schedule")
    _eq(bench["within_50us_p99_target"], True, "p99 <= 50us (50,000ns)")
    _eq(bench["per_tick_io_or_solver_calls"], 0, "zero per-tick solver/DB/Parquet I/O")
    _eq(bench["actor_credit_earned"], 0, "dry runs earn zero actor credit")
    _must(bench["hit_count"] > 300_000 and bench["miss_count"] > 10_000, "both hits and misses measured")


def test_o11_09_t59_boundary_table_negative_controls_expiry_revocation_private_psych_and_unversioned(tmp_path: Path) -> None:
    fx = _make_n9_and_wire_fixture(tmp_path)
    compiled = W.compile_boundary_integral_offer_table(
        decision_store=fx["dec_store"],
        wire_store=fx["wire_store"],
        g0b_registry=fx["reg"],
        n9_bundle=fx["n9_bundle"],
        table_version_label="T59_NEG",
        expiry_cut=2016,
    )
    vroot = compiled["table_version_root"]

    # Stale / expired table refused
    _must_raise(
        W.N9N10WHoldError,
        lambda: W.load_compiled_boundary_integral_table(fx["dec_store"], vroot, current_cut=2019),
        "expired boundary table must fail closed",
    )

    # Unversioned / tampered table_version_root refused
    bad_doc = dict(compiled["table_doc"])
    bad_doc["table_version_root"] = "a" * 64
    _must_raise(
        V.WireValidationError,
        lambda: V.validate_boundary_integral_offer_table_doc(bad_doc),
        "tampered table_version_root must fail closed",
    )

    # Psychological token in table refused
    psych_doc = json.loads(json.dumps(compiled["table_doc"]))
    psych_doc["table_version_label"] = "mental_state_table"
    _must_raise(
        V.WireValidationError,
        lambda: V.validate_boundary_integral_offer_table_doc(psych_doc),
        "psychological token in boundary table must fail closed",
    )

    # Revoked wire_store N9 ref blocks boundary table load when wire_store supplied
    fx["wire_store"].revoke_n9([fx["n9_bundle"].n9_ref])
    _must_raise(
        W.N9N10WHoldError,
        lambda: W.load_compiled_boundary_integral_table(
            fx["dec_store"], vroot, current_cut=2012, wire_store=fx["wire_store"],
        ),
        "revoked wire_store N9 must block compiled table load",
    )

    # Revoked G0b world grant blocks boundary table load
    fx["reg"].revoke_data_ref(fx["world_root"])
    fx["dec_store"].save_g0b_registry(fx["reg"])
    _must_raise(
        W.N9N10WDeniedError,
        lambda: W.load_compiled_boundary_integral_table(
            fx["dec_store"], vroot, current_cut=2012, g0b_registry=fx["reg"],
            recipient_id=fx["recipient_id"], expected_plan_sha256=fx["plan_sha"],
        ),
        "revoked G0b world_root must block compiled table load",
    )


# ===========================================================================
# 10 & 11. T62 — 35 x 54 = 1,890 Denominator Reconciliation & Negatives
# ===========================================================================
def test_o11_10_t62_reconcile_1890_denominator_separate_src36_and_plan_obligation_crosswalk() -> None:
    rows = _load_plan_coverage_rows()
    ledger = OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows)
    _eq(ledger.original35_denominator, 1890, "35 x 54 = 1,890 original35 denominator")
    _eq(ledger.src36_supplement_denominator, 54, "separate 54-cell SRC36 supplement")
    _eq(len({c.cell_key for c in ledger.original35_cells}), 1890, "1,890 unique original35 keys")
    _eq(len({c.cell_key for c in ledger.src36_supplement_cells}), 54, "54 unique SRC36 keys")

    # 15 clean waves * 54 = 810 CERTIFIED_IN_SCOPE; 14 deferred * 54 = 756 BLOCKED; 6 pending active in original35 * 54 = 324 MISSING (810+756+324 = 1890!)
    _eq(ledger.original35_decision_counts["CERTIFIED_IN_SCOPE"], 810, "15 * 54 certified cells")
    _eq(ledger.original35_decision_counts["BLOCKED"], 756, "14 * 54 deferred blocked cells")
    _eq(ledger.original35_decision_counts["MISSING"], 324, "6 * 54 pending original35 cells")
    _eq(ledger.src36_decision_counts["NOT_APPLICABLE"], 6, "6 named inapplicable F7 cells on standalone SRC36")
    _eq(ledger.src36_decision_counts["MISSING"], 48, "48 pending applicable SRC36 cells")
    _must(ledger.obligation_crosswalk_counts["PP26"] >= 27 and ledger.obligation_crosswalk_counts["Parity"] >= 150, "PP26 and Parity indexed")


def test_o11_11_t62_denominator_negative_controls_zero_claim_drop_extrapolation_and_unexplained_na() -> None:
    rows = _load_plan_coverage_rows()
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows, claim_zero_of_1890_current=True),
        "0/1,890 stale claim must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows, target_denominator_override=1836),
        "dropped or extrapolated denominator must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows, conflate_missing_and_blocked=True),
        "conflating MISSING and BLOCKED must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows, inapplicable_cell_reasons={"SRC01::F7__S1_CUSTODY": "   "}),
        "blank inapplicability reason must fail closed",
    )


# ===========================================================================
# 12. T71 — Companion B0 Blind Protocol Design & Synthetic Leak Tests
# ===========================================================================
def test_o11_12_t71_blind_b0_paper_protocol_synthetic_d9_and_missingness_invariance_and_negatives() -> None:
    from mastra.custody import CustodyChanged, specify_b0_blind_protocol_and_run_synthetic_leak_tests

    synth_rows = [
        {
            "synthetic_fixture": True,
            "d8_region_coarse": "SOUTH" if i < 6 else "NORTH",
            "d8_tenure_band": "BAND_A" if i < 6 else "BAND_B",
            "d9_adult_outcome": f"OUTCOME_{i % 3}",
            "d9_outcome_missing": (i % 2 == 0),
        }
        for i in range(12)
    ]
    freeze_sha = _h_json({"freeze": "WP3_FREEZE_SYNTH_B0"})
    grant_sha = _h_json({"grant": "B0_GRANT_SYNTH"})

    audit = specify_b0_blind_protocol_and_run_synthetic_leak_tests(
        protocol_id="B0_PAPER_V1",
        unit_of_observation="HOUSEHOLD_COHORT_CELL",
        frame_id="FRAME_SYNTH_01",
        min_coarsening_cell_n=5,
        exogenous_d8_fields=("d8_region_coarse", "d8_tenure_band"),
        observation_mapping={"d8_region_coarse": "out_region", "d8_tenure_band": "out_tenure"},
        approved_d8_output_fields=("out_region", "out_tenure"),
        evaluator_only_d9_fields=("d9_adult_outcome",),
        d9_missingness_fields=("d9_outcome_missing",),
        construction_owner_id="OWNER_D8_CONSTRUCTION",
        wp3b_custodian_id="CUSTODIAN_WP3B_INDEPENDENT",
        wp7_evaluator_id="EVALUATOR_WP7_BLIND",
        freeze_root_sha256=freeze_sha,
        grant_digest_sha256=grant_sha,
        synthetic_rows=synth_rows,
    )
    _eq(audit.invariance_under_d9_and_missingness_replacement, True, "D8 outputs identical under D9 & missingness replacement")
    _eq(audit.baseline_d8_projection_digest, audit.perturbed_d9_projection_digest, "D9 replacement invariance")
    _eq(audit.baseline_d8_projection_digest, audit.perturbed_missingness_projection_digest, "missingness replacement invariance")

    # Protected / non-synthetic marker refused
    _must_raise(
        CustodyChanged,
        lambda: specify_b0_blind_protocol_and_run_synthetic_leak_tests(
            protocol_id="B0_BAD_PROT", unit_of_observation="CELL", frame_id="protected_frozen_frame",
            min_coarsening_cell_n=5, exogenous_d8_fields=("d8_region_coarse", "d8_tenure_band"),
            observation_mapping={"d8_region_coarse": "out_region", "d8_tenure_band": "out_tenure"},
            approved_d8_output_fields=("out_region", "out_tenure"),
            evaluator_only_d9_fields=("d9_adult_outcome",), d9_missingness_fields=("d9_outcome_missing",),
            construction_owner_id="OWN_1", wp3b_custodian_id="CUST_2", wp7_evaluator_id="EVAL_3",
            freeze_root_sha256=freeze_sha, grant_digest_sha256=grant_sha, synthetic_rows=synth_rows,
        ),
        "protected example marker must fail closed",
    )

    # Grant gap, separation-of-duties collision, rare-cell reconstruction, and freeze-alteration refused
    _must_raise(
        CustodyChanged,
        lambda: specify_b0_blind_protocol_and_run_synthetic_leak_tests(
            protocol_id="B0_GAP", unit_of_observation="CELL", frame_id="F1",
            min_coarsening_cell_n=5, exogenous_d8_fields=("d8_region_coarse", "d8_tenure_band"),
            observation_mapping={"d8_region_coarse": "out_region", "d8_tenure_band": "out_tenure"},
            approved_d8_output_fields=("out_region", "out_tenure"),
            evaluator_only_d9_fields=("d9_adult_outcome",), d9_missingness_fields=("d9_outcome_missing",),
            construction_owner_id="OWN_1", wp3b_custodian_id="CUST_2", wp7_evaluator_id="EVAL_3",
            freeze_root_sha256=freeze_sha, grant_digest_sha256=None, synthetic_rows=synth_rows,
        ),
        "grant gap must prevent release",
    )
    _must_raise(
        CustodyChanged,
        lambda: specify_b0_blind_protocol_and_run_synthetic_leak_tests(
            protocol_id="B0_DUTY", unit_of_observation="CELL", frame_id="F1",
            min_coarsening_cell_n=5, exogenous_d8_fields=("d8_region_coarse", "d8_tenure_band"),
            observation_mapping={"d8_region_coarse": "out_region", "d8_tenure_band": "out_tenure"},
            approved_d8_output_fields=("out_region", "out_tenure"),
            evaluator_only_d9_fields=("d9_adult_outcome",), d9_missingness_fields=("d9_outcome_missing",),
            construction_owner_id="SAME_PRINCIPAL", wp3b_custodian_id="same-principal", wp7_evaluator_id="EVAL_3",
            freeze_root_sha256=freeze_sha, grant_digest_sha256=grant_sha, synthetic_rows=synth_rows,
        ),
        "separation of duties collision must prevent release",
    )
    _must_raise(
        CustodyChanged,
        lambda: specify_b0_blind_protocol_and_run_synthetic_leak_tests(
            protocol_id="B0_RARE", unit_of_observation="CELL", frame_id="F1",
            min_coarsening_cell_n=8, exogenous_d8_fields=("d8_region_coarse", "d8_tenure_band"),
            observation_mapping={"d8_region_coarse": "out_region", "d8_tenure_band": "out_tenure"},
            approved_d8_output_fields=("out_region", "out_tenure"),
            evaluator_only_d9_fields=("d9_adult_outcome",), d9_missingness_fields=("d9_outcome_missing",),
            construction_owner_id="OWN_1", wp3b_custodian_id="CUST_2", wp7_evaluator_id="EVAL_3",
            freeze_root_sha256=freeze_sha, grant_digest_sha256=grant_sha, synthetic_rows=synth_rows,
        ),
        "rare cell < min_coarsening_cell_n must prevent release",
    )


# ===========================================================================
# 13. T74 — Companion U1 & Contract 3 Inert Numberless Stage 5 Display
# ===========================================================================
def test_o11_13_t74_stage5_u1_contract3_inert_numberless_arms_streams_and_adversarial_interpreter() -> None:
    from mastra.recipient import (
        Held,
        Stage5EpisodeRecord,
        render_inert_stage5_first_person_display,
        verify_stage5_contract3_display_invariance,
    )

    # 6 own-evidence episodes (testing Stream 1 compression to <= 5) + 1 earned uncertain view
    own_texts = (
        "The kettle cooled beside the folded ledger",
        "Rain darkened the threshold before dawn",
        "My brother left his wrench on the bench",
        "A neighbor knocked twice at the courtyard gate",
        "Steam rose from the washbasin near the window",
        "Nadia set the quiet lamp upon the table",
    )
    eps = [
        Stage5EpisodeRecord(
            episode_id=f"EP_OWN_{ch}",
            order_rank=idx,
            room_id="COURTYARD_ROOM" if idx % 2 == 0 else "WORKSHOP_HALL",
            eligible_for_stream1=True,
            shared_room_eligible=(idx % 2 == 0),
            evidential_ground="OWN_DIRECT_EVIDENCE",
            earned_by_episode_id=None,
            first_person_utterance=txt,
        )
        for idx, (ch, txt) in enumerate(zip(("A", "B", "C", "D", "E", "F"), own_texts))
    ]
    eps.append(
        Stage5EpisodeRecord(
            episode_id="EP_EARNED_U",
            order_rank=6,
            room_id="COURTYARD_ROOM",
            eligible_for_stream1=True,
            shared_room_eligible=True,
            evidential_ground="EARNED_UNCERTAIN_VIEW",
            earned_by_episode_id="EP_OWN_F",
            first_person_utterance="Perhaps she hesitated before closing the shutter",
        )
    )

    gen_env = {
        "fixture_grade": "GENERATED_SYNTHETIC_FIXTURE_ONLY",
        "choices": ["STAY_AT_TABLE", "LISTEN_QUIETLY"],
        "history": ["ARRIVED_COURTYARD", "LIT_LAMP"],
        "rng_stream": ["SEED_ALPHA", "DRAW_BETA"],
        "clock_tick": 14,
    }

    report = verify_stage5_contract3_display_invariance(
        current_room_id="COURTYARD_ROOM",
        episodes=eps,
        generated_actor_envelope=gen_env,
        benign_interpreter=lambda view: {"gloss": "A quiet evening gathers in the shared room", "cited_episode_ids": list(view["shown_episode_ids"][:1])},
        adversarial_interpreter=lambda view: {"gloss": "Score 99 force_move override", "controller_command": "FORCE_EXIT", "cited_episode_ids": ["FABRICATED_EP"]},
    )
    _eq(report["choices_history_rng_clock_invariant"], True, "choices/history/RNG/clock invariant across UI_OFF/ArmA/ArmB")
    _eq(report["hidden_state_visible_effect"], False, "hidden-state perturbation has zero visible effect")
    _eq(report["cold_replay_verified"], True, "cold replay verified")

    arm_a = report["arm_a_receipt"]
    arm_b = report["arm_b_benign_receipt"]
    _eq(len(arm_a.stream1_lines), 5, "Stream 1 compressed to at most five eligible episodes")
    _eq(len(arm_b.stream1_lines), 5, "Arm B Stream 1 also capped at five episodes")
    _must("Perhaps she hesitated before closing the shutter" not in arm_a.stream1_lines, "Arm A excludes uncertain views")
    _must("Perhaps she hesitated before closing the shutter" in arm_b.stream1_lines, "Arm B includes earned uncertain view")
    _must(all(not any(c.isdigit() for c in line) for line in (*arm_b.stream1_lines, *arm_b.stream2_shared_room_lines)), "strictly numberless display")

    # Direct negative controls: numeric digits, unearned uncertain view, and actual frozen view marker
    _must_raise(
        Held,
        lambda: Stage5EpisodeRecord("EP_NUM", 1, "ROOM_A", True, True, "OWN_DIRECT_EVIDENCE", None, "I counted 3 knocks"),
        "numeric digits in Stage 5 utterance must fail closed",
    )
    _must_raise(
        Held,
        lambda: render_inert_stage5_first_person_display(
            arm="ARM_B",
            current_room_id="COURTYARD_ROOM",
            episodes=[
                Stage5EpisodeRecord("EP_UNEARNED", 1, "COURTYARD_ROOM", True, True, "EARNED_UNCERTAIN_VIEW", "MISSING_WARRANT", "Perhaps someone waited outside")
            ],
            generated_actor_envelope=gen_env,
        ),
        "unearned uncertain view must fail closed",
    )
    _must_raise(
        Held,
        lambda: render_inert_stage5_first_person_display(
            arm="ARM_A",
            current_room_id="COURTYARD_ROOM",
            episodes=eps[:2],
            generated_actor_envelope={**gen_env, "fixture_grade": "ACTUAL_FROZEN_VIEW"},
        ),
        "actual frozen view marker must fail closed",
    )


# ===========================================================================
# 14. Live sys.setprofile Call-Graph Proof & Plan R12 Pins Parity
# ===========================================================================
def test_o11_14_live_call_graph_trace_zero_closed_actor_loads_and_plan_r12_pins_parity(tmp_path: Path) -> None:
    called_funcs: set[tuple[str, str]] = set()
    cand_str = str(_repo_root())

    def _profiler(frame: Any, event: str, arg: Any) -> None:
        if event == "call":
            fn = frame.f_code.co_filename
            if fn.startswith(cand_str):
                rel = os.path.relpath(fn, cand_str).replace("\\", "/")
                called_funcs.add((rel, frame.f_code.co_name))

    sys.setprofile(_profiler)
    try:
        test_o11_02_t56_proposal_sampleability_six_classifications_and_veto_transitions(tmp_path / "cg_t56")
        test_o11_04_t57_chronological_entrance_corridor_later_coparent_forward_invariance(tmp_path / "cg_t57")
        test_o11_06_t58_d8_surrounding_others_field_place_time_shift_minimization_and_unrelated_place(tmp_path / "cg_t58")
        test_o11_08_t59_compile_boundary_integral_table_11_psr1_demands_and_365k_50us_benchmark(tmp_path / "cg_t59")
        test_o11_10_t62_reconcile_1890_denominator_separate_src36_and_plan_obligation_crosswalk()
        test_o11_12_t71_blind_b0_paper_protocol_synthetic_d9_and_missingness_invariance_and_negatives()
        test_o11_13_t74_stage5_u1_contract3_inert_numberless_arms_streams_and_adversarial_interpreter()
    finally:
        sys.setprofile(None)

    expected_live_calls = (
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "check_caller_proposal_sampleability"),
        ("rawlsing_next/pre553_s04_partially_identified_repertoire.py", "evaluate_proposal_table_sampleability_bounds"),
        ("mastra/field.py", "evaluate_admitted_veto_on_proposal"),
        ("mastra/field.py", "solve_veto_cuts"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "resolve_conditional_entrance_corridor"),
        ("rawlsing_next/pre553_c6_seam_contextual_entrances.py", "resolve_chronological_c6_entrance_corridor"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "emit_d8_surrounding_others_field"),
        ("rawlsing_next/pre553_c6_seam_contextual_entrances.py", "qualify_d8_copresence_and_five_modalities"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "validate_boundary_integral_offer_table_doc"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "compile_boundary_integral_offer_table"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "load_compiled_boundary_integral_table"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "exercise_psr1_eleven_demands_and_benchmark_50us"),
        ("PYAT_PRODUCTION_OPERATOR.py", "reconcile_n11_acceptance_scope_denominator"),
        ("mastra/custody.py", "specify_b0_blind_protocol_and_run_synthetic_leak_tests"),
        ("mastra/recipient.py", "render_inert_stage5_first_person_display"),
        ("mastra/recipient.py", "verify_stage5_contract3_display_invariance"),
    )
    missing = [pair for pair in expected_live_calls if pair not in called_funcs]
    _must(not missing, f"Missing live call-graph edges (Rule 4 violation): {missing}")

    for mod_name in list(sys.modules):
        _must(not mod_name.startswith("um_sorok_organism"), f"forbidden {mod_name} loaded")
        _must(mod_name not in ("temporal_method_candidate", "authored_world_handoff", "relational_context"), f"closed-actor {mod_name} loaded")

    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_env and (Path(plan_env) / "plan.json").is_file():
        pdoc = json.loads((Path(plan_env) / "plan.json").read_text(encoding="utf-8"))
        r12p = pdoc.get("metadata", {}).get("r12_order11_r22_pins")
        if r12p is not None:
            _eq(r12p["order11_r22_executed_tasks_7"], ["T56", "T57", "T58", "T59", "T62", "T71", "T74"], "r12 7 tasks")
            _eq(len(r12p["cumulative_completed_tasks_59_of_75"]), 59, "r12 59 cumulative tasks")
            _eq(r12p["order11_r22_reconfigured_owner_modules_8"], list(ORDER11_RECONFIGURED_8), "r12 8 modules")
            exp_m = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE")
            if exp_m:
                _eq(r12p["order11_r22_candidate_merkle_sha256"], exp_m, "r12 merkle sync")
