"""Carbon Independent C3 Round-2h Seventh-Order Falsification Suite for Immutable Order 5 R8.

Placed strictly outside the immutable 878-file R8 tree (`c823d2030c8c9ba467dce0ac0bcb0c3bdf7bfbb70f2ab43b987d55f3abe9a4fa`).
Zero `ast.Assert` statements so every check executes identically under `python3 -B` and `python3 -B -O`.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
import inspect
from pathlib import Path
import typing

import pytest

import PYAT_C1_CONVERGENCE_GATE as c1
import PYAT_F6_CROSS_SOURCE_COMPOSITION as f
import PYAT_F7_HISTORICAL_CHANGE as f7
import PYAT_N9_N10W_WORLD_SERVICE as n
import PYAT_SEAM_PROPOSED_WIRE_V1 as w
import test_REVIEWER_B_C3_ROUND2_ORDER5 as p2a
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
import test_REVIEWER_B_C3_ROUND2G_ORDER5_R7 as g
import test_REVIEWER_CARBON_C3_ROUND2F_ORDER5_R6 as r2f

world = p2a.world


def check(cond: object, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


# ============================================================================
# H01 (8 cases): G01 Multi-Constraint Delimiter Collision & Selective Auxiliary Withdrawal
# ============================================================================
@pytest.mark.parametrize("withdrawn_target", ["aux:alpha:1", "aux:alpha"])
@pytest.mark.parametrize("withdraw_via", ["own_service", "peer_service", "wire_store", "f6_catalog"])
def test_H01_multi_constraint_colon_boundaries_and_selective_withdrawal(
    world, withdrawn_target: str, withdraw_via: str
) -> None:
    pair = g.source_pair()
    c_one = f.F6AdditionalConstraint(
        source_id="aux:alpha:1",
        event_axes=("A", "B"),
        event_cells=((1, 1),),
        lower=Q(2, 5),
        upper=Q(2, 5),
        warrant="obs::alpha:1",
    )
    c_two = f.F6AdditionalConstraint(
        source_id="aux:alpha",
        event_axes=("A", "B"),
        event_cells=((1, 1),),
        lower=Q(2, 5),
        upper=Q(2, 5),
        warrant="1:obs::alpha:1",
    )
    c_primary_dup = f.F6AdditionalConstraint(
        source_id=pair[0].source_id,
        event_axes=("A", "B"),
        event_cells=((1, 1),),
        lower=Q(2, 5),
        upper=Q(2, 5),
        warrant="primary:self:check",
    )
    bundle = g.compose(pair, (c_one, c_two, c_primary_dup))
    extracted = f.f6_constraint_source_ids(bundle["composition"])
    check(
        extracted == {"aux:alpha:1", "aux:alpha", pair[0].source_id},
        f"Unexpected extracted constraint sources: {extracted}",
    )

    cat = world.svc.f6_catalog
    pub = cat.publish_composed_field(
        field_id="FIELD_MULTI_COLON",
        left=pair[0],
        right=pair[1],
        composed_bundle=bundle["composition"],
        clock_as_of="2006",
        allow_unsealed_premises=True,
    )
    check(
        pub["source_dependencies"] == [pair[0].source_id, pair[1].source_id, "aux:alpha", "aux:alpha:1"],
        f"Unexpected catalog source_dependencies: {pub['source_dependencies']}",
    )

    served = p2a.serve(world, f6_bundle=bundle)
    emp = p2a.empirical(world)
    check(
        {"aux:alpha", "aux:alpha:1", pair[0].source_id, pair[1].source_id} <= world.svc.claim_sources[served.n9_ref],
        "N9 claim_sources omitted multi-colon auxiliary constraint IDs",
    )

    # Unrelated prefix withdrawal ("aux" and "aux:beta") must preserve both N9 and catalog field
    g.peer(world).withdraw_source("aux")
    g.peer(world).withdraw_source("aux:beta")
    check(
        cat.read_for_n9_consumer("FIELD_MULTI_COLON")["state"] == "ACTIVE_VERSIONED_F6_COMPOSED_FIELD",
        "Unrelated prefix withdrawal invalidated active multi-constraint catalog field",
    )
    proj_ok = g.project(world, served)
    check(
        (proj_ok[1]["kind"] if isinstance(proj_ok, tuple) else proj_ok["kind"]) == "PUBLIC_ALTERNATIVE",
        "Unrelated prefix withdrawal blocked public offer",
    )
    dec_ok = p2a.join(world, served, emp)
    check(dec_ok.selected_option_id == p2a.CREDIT, "Unrelated prefix withdrawal blocked N10W join")

    # Withdraw one exact multi-colon auxiliary constraint source
    if withdraw_via == "own_service":
        rec = world.svc.withdraw_source(withdrawn_target)
        check(served.n9_ref in rec["invalidated_n9_refs"], "Own service did not invalidate N9 ref")
    elif withdraw_via == "peer_service":
        rec = g.peer(world).withdraw_source(withdrawn_target)
        check(served.n9_ref in rec["invalidated_n9_refs"], "Peer service did not invalidate N9 ref")
    elif withdraw_via == "wire_store":
        inv_refs, _ = world.store.withdraw_source_claims(withdrawn_target)
        check(served.n9_ref in inv_refs, "Wire store did not invalidate N9 ref")
    else:
        cat.withdraw_source(withdrawn_target, reason="round2h_catalog_withdrawal")

    cat_state = cat.read_for_n9_consumer("FIELD_MULTI_COLON")
    check(
        cat_state["state"] == "INVALIDATED_COMPOSED_JOINT__SURVIVING_SOURCE_PRESERVED"
        and cat_state["invalidated_by_withdrawn_sources"] == [withdrawn_target]
        and cat_state["composed_joint_bounds"] is None,
        f"Catalog failed to invalidate on {withdrawn_target} via {withdraw_via}: {cat_state}",
    )
    with pytest.raises(f.F6CompositionError):
        cat.publish_composed_field(
            field_id="FIELD_MULTI_COLON_RETRY",
            left=pair[0],
            right=pair[1],
            composed_bundle=bundle["composition"],
            clock_as_of="2006",
            allow_unsealed_premises=True,
        )

    if withdraw_via != "f6_catalog":
        with pytest.raises(p2a.HELD):
            g.project(world, served)
        with pytest.raises(p2a.HELD):
            p2a.join(world, served, emp)
        st = n.VersionedPYATDecisionStore(world.tmp / f"st_h01_{withdraw_via}")
        with pytest.raises(p2a.HELD):
            r2f.save_decision(world, st, dec_ok)


# ============================================================================
# H02 (8 cases): G01 Malformed & Tampered Constraint Assumptions Fail-Closed Parity
# ============================================================================
@pytest.mark.parametrize(
    "tamper_kind,bad_assumptions",
    [
        ("bare_string_not_sequence", "ADDITIONAL_CONSTRAINT:aux:reason"),
        ("dict_not_sequence", {"kind": "ADDITIONAL_CONSTRAINT", "source_id": "aux", "warrant": "reason"}),
        ("legacy_four_parts", ["ADDITIONAL_CONSTRAINT:aux:sub:reason"]),
        ("wrong_dict_kind", [{"kind": "OTHER_CONSTRAINT", "source_id": "aux", "warrant": "reason"}]),
        ("missing_warrant_key", [{"kind": "ADDITIONAL_CONSTRAINT", "source_id": "aux"}]),
        ("padded_source_id", [{"kind": "ADDITIONAL_CONSTRAINT", "source_id": "aux ", "warrant": "reason"}]),
        ("unicode_whitespace_warrant", [{"kind": "ADDITIONAL_CONSTRAINT", "source_id": "aux", "warrant": "\u2003"}]),
        ("post_serve_n10w_tamper", ["ADDITIONAL_CONSTRAINT:aux:a:ambiguous"]),
    ],
)
def test_H02_malformed_and_post_serve_constraint_assumptions_fail_closed(
    world, tamper_kind: str, bad_assumptions: object
) -> None:
    pair = g.source_pair()
    base_bundle = g.compose(pair)
    if tamper_kind == "post_serve_n10w_tamper":
        served = p2a.serve(world, f6_bundle=base_bundle)
        emp = p2a.empirical(world)
        mutated_comp = deepcopy(served.f6_composition)
        mutated_comp["additional_assumptions"] = bad_assumptions
        tampered_n9 = replace(served, f6_composition=r2f.rehash_f6(mutated_comp))
        with pytest.raises((p2a.HELD, p2a.INVALID)):
            p2a.join(world, tampered_n9, emp)
        return

    bad_comp = deepcopy(base_bundle["composition"])
    bad_comp["additional_assumptions"] = bad_assumptions
    reh = r2f.rehash_f6(bad_comp)
    with pytest.raises(f.F6CompositionError):
        f.f6_constraint_source_ids(reh)
    with pytest.raises(f.F6CompositionError):
        world.svc.f6_catalog.publish_composed_field(
            field_id="BAD_ASSUMPTIONS_FIELD",
            left=pair[0],
            right=pair[1],
            composed_bundle=reh,
            clock_as_of="2006",
            allow_unsealed_premises=True,
        )
    with pytest.raises(p2a.HELD, match="INVALID_CONSTRAINT_PROVENANCE"):
        p2a.serve(world, f6_bundle=dict(base_bundle, composition=reh))


# ============================================================================
# H03 (10 cases): G02 Multi-Hop Linked Graph & Full _INLINE_FIELDS Confidentiality Closure
# ============================================================================
def _build_context_pair_graph(world) -> tuple[dict, str, str, str, dict]:
    s = world.store
    cut, scope = p2a.cut_scope()
    scope_ref = s.put("Scope", scope)
    ev_rec = p2a.public(world)["evidence"][0]
    ev_ref = s.put("Evidence", ev_rec)
    ent_l = {
        "locus_id": "LOC_ROUND2H_L",
        "basis": "MODELED_JOINT",
        "support_ref": p2a.h("r2h_sup"),
        "route_ref": p2a.h("r2h_rt"),
        "coexposure_ref": p2a.h("r2h_cx"),
        "availability_ref": p2a.h("r2h_av"),
        "history_refs": [p2a.h("r2h_h1")],
        "constraint_refs": [p2a.h("r2h_c1")],
    }
    ent_r = dict(ent_l, locus_id="LOC_ROUND2H_R")
    ent_l_ref = s.put("Entrance", ent_l)
    ent_r_ref = s.put("Entrance", ent_r)
    slot_rec = {
        "id": "slot_r2h_inline",
        "locus_id": "LOC_ROUND2H_L",
        "account_id": "acct_r2h",
        "site_id": "site_r2h",
        "start": 0,
        "end": 45,
        "amount": [45, 1],
        "unit": "MINUTES",
        "exclusivity_id": "excl_r2h",
        "gate_ref": p2a.h("r2h_gate"),
        "substitute_refs": [],
        "status": "COMPETING",
    }
    pair_rec = {
        "id": "pair_r2h",
        "left_ref": ent_l_ref,
        "right_ref": ent_r_ref,
        "pairing_basis": "MODELED_LINK",
        "pairing_warrant_ref": ev_ref,
        "common_refs": [p2a.h("r2h_common")],
        "binding_refs": [],
        "slots": [slot_rec],
        "link_history_refs": [],
        "residual_refs": [],
    }
    pair_ref = s.put("Pair", pair_rec)
    ctx_cut = dict(cut, branch="R2H_INERT_CONTEXT_BRANCH")
    ctx_rec = {
        "schema": w.INERT_CONTEXT_SCHEMA,
        "cut": ctx_cut,
        "scope_ref": scope_ref,
        "grant_ref": p2a.h("r2h_ctx_grant"),
        "evidence_refs": [ev_ref],
        "alternatives": [pair_ref],
    }
    ctx_ref = s.put("Context", ctx_rec)
    args = p2a.boundary(world)
    off = deepcopy(args["offer"])
    off["evidence"][0]["source_ref"] = ctx_ref
    off_ref = s.put("Offer", off)
    return dict(args, offer=off), off_ref, ctx_ref, pair_ref, {"slot": slot_rec, "ctx_cut": ctx_cut, "entrance": ent_l}


@pytest.mark.parametrize("target_kind", ["Slot", "ContextCut", "Entrance"])
def test_H03_multihop_offer_context_pair_withholding_blocks_all_gates(world, target_kind: str) -> None:
    args, off_ref, ctx_ref, pair_ref, parts = _build_context_pair_graph(world)
    s = world.store
    off = args["offer"]
    _, _, dec = b.case(world)

    check(s.require_typed_ref(off_ref, frozenset({"Offer"}), public_only=True) == off, "Positive Offer public read failed")
    check(
        w.evaluate_seam_boundary_request(operation="READ", **args)["disposition"] == "ACCEPTED_REPLAY_ONLY",
        "Positive SEAM READ failed",
    )

    if target_kind == "Slot":
        s.put("Slot", parts["slot"], private_withheld=True)
    elif target_kind == "ContextCut":
        s.put("Cut", parts["ctx_cut"], private_withheld=True)
    else:
        s.put("Entrance", parts["entrance"], private_withheld=True)

    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(off_ref, frozenset({"Offer"}), public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(ctx_ref, frozenset({"Context"}), public_only=True)
    if target_kind != "ContextCut":
        with pytest.raises(w.WireReverseEdgeError):
            s.require_typed_ref(pair_ref, frozenset({"Pair"}), public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(off, store=s)
    for op in ("READ", "REPLAY_OFFER"):
        with pytest.raises(w.WireReverseEdgeError):
            w.evaluate_seam_boundary_request(operation=op, **args)

    st = n.VersionedPYATDecisionStore(world.tmp / f"st_blocked_{target_kind}")
    with pytest.raises(w.WireReverseEdgeError):
        r2f.save_decision(world, st, dec, offer=off)
    check(
        not list(st.cas_dir.iterdir()) and not list(st.decisions_dir.iterdir()),
        "Failed persist wrote private/CAS files",
    )


def test_H03_multihop_inline_slot_invalidation_without_standalone_slot_cas(world) -> None:
    args, off_ref, _, _, parts = _build_context_pair_graph(world)
    _, _, dec = b.case(world)
    slot_ref = w.compute_record_ref("Slot", parts["slot"])
    check(slot_ref not in world.store._records, "Inline Slot unexpectedly stored as standalone record")

    st = n.VersionedPYATDecisionStore(world.tmp / "st_slot_inv")
    r2f.save_decision(world, st, dec, offer=args["offer"])
    check(b.cold_read(st, dec)["returncode"] == 0, "Baseline cold read failed")
    check(not (st.cas_dir / f"Slot__{slot_ref}.json").exists(), "Unexpected standalone Slot CAS file")

    inv = st.invalidate_dependency_and_descendants(slot_ref)
    check(off_ref in inv["transitive_invalidated_refs"], "Inline Slot invalidation missed transitive Offer")
    for warm in (True, False):
        with pytest.raises(p2a.HELD, match="INVALIDATED"):
            st.read_decision(dec.decision_ref, prefer_warm_cache=warm)
    check(b.cold_read(st, dec)["returncode"] == 2, "Subprocess cold reopen escaped inline Slot invalidation")


@pytest.mark.parametrize("ic_child_kind", ["Coupling", "Access", "Slot", "Initiator"])
def test_H03_multihop_offer_context_initial_context_withheld_children(world, ic_child_kind: str) -> None:
    s = world.store
    cut, scope = p2a.cut_scope()
    scope_ref = s.put("Scope", scope)
    ev_ref = s.put("Evidence", p2a.public(world)["evidence"][0])

    coup = {
        "source_event_ref": p2a.h("ic_ev"),
        "channel_id": next(iter(sorted(w.VALID_SOMATIC_COUPLING_CHANNELS))),
        "interval_ref": p2a.h("ic_int"),
        "lag": 0,
        "bound_ref": p2a.h("ic_bnd"),
        "warrant_ref": p2a.h("ic_war"),
    }
    acc = {
        "locus_id": "LOC_IC_1",
        "site_id": "SITE_IC_1",
        "channel_id": "CHAN_IC_1",
        "interval_ref": p2a.h("ic_aint"),
        "gate_ref": p2a.h("ic_agate"),
        "reach_ref": p2a.h("ic_areach"),
    }
    slot = {
        "id": "slot_ic_1",
        "locus_id": "LOC_IC_1",
        "account_id": "acct_ic_1",
        "site_id": "site_ic_1",
        "start": 0,
        "end": 30,
        "amount": [30, 1],
        "unit": "MINUTES",
        "exclusivity_id": "excl_ic_1",
        "gate_ref": p2a.h("ic_sgate"),
        "substitute_refs": [],
        "status": "PROPOSED",
    }
    init = {
        "locus_id": "LOC_IC_OTHER",
        "independent_history_ref": p2a.h("ic_hist"),
        "opportunity_refs": [p2a.h("ic_opp")],
        "gate_refs": [p2a.h("ic_igate")],
    }
    c_ref = s.put("Coupling", coup)
    a_ref = s.put("Access", acc)
    s_ref = s.put("Slot", slot)
    i_ref = s.put("Initiator", init)

    ic = {
        "id": "ic_r2h",
        "locus_id": "LOC_IC_1",
        "clock_ref": p2a.h("ic_clk"),
        "envelope": [[1, 1], [3, 2], [2, 1], [1, 3]],
        "coupling_refs": [c_ref],
        "need_refs": [],
        "access_refs": [a_ref],
        "provision_refs": [s_ref],
        "other_refs": [i_ref],
        "open_refs": [],
    }
    ic_ref = s.put("InitialContext", ic)
    ctx_ref = s.put(
        "Context",
        {
            "schema": w.INERT_CONTEXT_SCHEMA,
            "cut": dict(cut, branch="IC_BRANCH"),
            "scope_ref": scope_ref,
            "grant_ref": p2a.h("ic_grant"),
            "evidence_refs": [ev_ref],
            "alternatives": [ic_ref],
        },
    )
    args = p2a.boundary(world)
    off = deepcopy(args["offer"])
    off["evidence"][0]["source_ref"] = ctx_ref
    off_ref = s.put("Offer", off)
    check(s.require_typed_ref(off_ref, frozenset({"Offer"}), public_only=True) == off, "Positive IC Offer read failed")

    target_body = {"Coupling": coup, "Access": acc, "Slot": slot, "Initiator": init}[ic_child_kind]
    s.put(ic_child_kind, target_body, private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(off_ref, frozenset({"Offer"}), public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        w.evaluate_seam_boundary_request(operation="READ", **dict(args, offer=off))


def test_H03_linked_inner_offer_fact_proposal_quantity_withholding(world) -> None:
    s = world.store
    inner_premise = deepcopy(g.offer_for(world, "PUBLIC_PREMISE"))
    qty = {
        "sort_id": "qty_r2h_private",
        "unit": "PROBABILITY",
        "lo": [1, 4],
        "hi": [3, 4],
        "lo_closed": True,
        "hi_closed": True,
    }
    inner_premise["payload"]["quantities"] = [qty]
    inner_premise["projection_ref"] = w.compute_record_ref("FactProposal", inner_premise["payload"])
    inner_ref = s.put("Offer", inner_premise)
    outer = deepcopy(p2a.public(world))
    outer["evidence"][0]["source_ref"] = inner_ref
    outer_ref = s.put("Offer", outer)
    check(s.require_typed_ref(outer_ref, frozenset({"Offer"}), public_only=True) == outer, "Positive nested Offer read")

    s.put("Quantity", qty, private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        s.require_typed_ref(outer_ref, frozenset({"Offer"}), public_only=True)
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(outer, store=s)


def test_H03_diamond_linked_scope_graph_converges_and_enforces_leaf_window_withholding(world) -> None:
    s = world.store
    _, base_scope = p2a.cut_scope()
    win_b = {"area": "DIAMOND_LEAF_WINDOW", "from_year": 2006, "through_year": 2009}
    leaf_ref = s.put("Scope", dict(base_scope, window=win_b))
    branch_left = s.put("Scope", dict(base_scope, population_ref=leaf_ref, grain="LEFT_STRATUM"))
    branch_right = s.put("Scope", dict(base_scope, population_ref=leaf_ref, grain="RIGHT_STRATUM"))
    off = deepcopy(p2a.public(world))
    off["evidence"][0]["source_ref"] = branch_left
    off["evidence"][0]["construct_ref"] = branch_right
    refs, linked = s.public_record_closure("Offer", off)
    check(
        {leaf_ref, branch_left, branch_right} <= set(linked.keys())
        and w.compute_record_ref("Window", win_b) in refs,
        "Diamond Scope closure omitted shared leaf or inline Window",
    )
    s.put("Window", win_b, private_withheld=True)
    with pytest.raises(w.WireReverseEdgeError):
        s.public_record_closure("Offer", off)


# ============================================================================
# H04 (5 cases): G03 Exhaustive 5-Module Runtime Type-Hint & AST/Arithmetic Purity
# ============================================================================
@pytest.mark.parametrize("mod", [c1, f7, n, w, f])
def test_H04_five_production_modules_type_hints_and_ast_purity(mod) -> None:
    src_path = Path(mod.__file__).resolve()
    tree = ast.parse(src_path.read_text(encoding="utf-8"), filename=src_path.name)
    coupled = (
        "um_sorok_organism",
        "C175_MATERIAL_WORLD_PREVIEW",
        "SOROK_OWNER_DEPENDENCY",
        "temporal_method_candidate",
        "authored_world_handoff",
    )
    dyn_calls = {"__import__", "import_module", "exec", "eval"}

    check(sum(isinstance(x, ast.Assert) for x in ast.walk(tree)) == 0, f"ast.Assert found in {mod.__name__}")
    check(sum(isinstance(x, ast.Div) for x in ast.walk(tree)) == 0, f"ast.Div found in {mod.__name__}")
    check(
        sum(isinstance(x, ast.Constant) and type(x.value) is float for x in ast.walk(tree)) == 0,
        f"float literal found in {mod.__name__}",
    )
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                check(not any(c in alias.name for c in coupled), f"Coupled import {alias.name} in {mod.__name__}")
        elif isinstance(node, ast.ImportFrom) and node.module:
            check(not any(c in node.module for c in coupled), f"Coupled from-import {node.module} in {mod.__name__}")
        elif isinstance(node, ast.Call):
            fn_name = (
                node.func.id
                if isinstance(node.func, ast.Name)
                else (node.func.attr if isinstance(node.func, ast.Attribute) else "")
            )
            check(fn_name not in dyn_calls, f"Dynamic call {fn_name} in {mod.__name__}")
            check(not any(c in fn_name for c in coupled), f"Coupled call {fn_name} in {mod.__name__}")

    resolved_count = 0
    for _, obj in vars(mod).items():
        if inspect.isfunction(obj) and obj.__module__ == mod.__name__:
            typing.get_type_hints(obj)
            resolved_count += 1
        elif inspect.isclass(obj) and obj.__module__ == mod.__name__:
            typing.get_type_hints(obj)
            for _, mobj in vars(obj).items():
                fn = mobj.__func__ if isinstance(mobj, (staticmethod, classmethod)) else mobj
                if inspect.isfunction(fn):
                    typing.get_type_hints(fn)
                    resolved_count += 1
    check(resolved_count > 0, f"Zero callables resolved in {mod.__name__}")


# ============================================================================
# H05 (1 case): Standing Hard Gates & WP3_SEALED_ROOT_LOCK Integrity on R8
# ============================================================================
def test_H05_standing_hard_gates_and_wp3_root_lock_unchanged(world) -> None:
    check(
        dict(w.WP3_SEALED_ROOT_LOCK) == {
            "contracts_sha256": "cabdfe33212601041a075d436ccad697e5e431af5daf66245f4c2889c58dffe1",
            "integral_sha256": "d539b8053cac457673ef23fc3638178fc1e0f42136e2d813b968c64ea3f52aef",
            "contract0_sha256": "65358cad81dd0cd6d4cac30ee7b35403774f5eae377cb340ffef5f8e9156f28b",
            "contract1_sha256": "463d82bd26817be125a3dad56d621a611425b5f92783e095b20768a21dd5fb24",
        },
        f"Unexpected WP3_SEALED_ROOT_LOCK: {w.WP3_SEALED_ROOT_LOCK}",
    )

    args = p2a.boundary(world)
    write_grant = replace(args["preview_grant"], allowed_operations=("READ", "REPLAY_OFFER", "WRITE"))
    res_write = w.evaluate_seam_boundary_request(
        operation="WRITE",
        **dict(args, preview_grant=write_grant),
    )
    check(
        res_write["disposition"] == "REJECTED"
        and res_write["reason_code"] == "ARCHITECTURE_ADMISSION_CLOSED"
        and res_write["effect_count"] == 0
        and args["trap"].total_effects() == 0,
        f"WRITE was not rejected with zero receiver touches: {res_write}",
    )
    with pytest.raises(w.WireValidationError, match="STANDING_GATE_VIOLATION_ADMISSION_MUST_REMAIN_CLOSED"):
        w.evaluate_seam_boundary_request(
            operation="READ",
            architecture_admission_state="OPEN",
            **args,
        )
