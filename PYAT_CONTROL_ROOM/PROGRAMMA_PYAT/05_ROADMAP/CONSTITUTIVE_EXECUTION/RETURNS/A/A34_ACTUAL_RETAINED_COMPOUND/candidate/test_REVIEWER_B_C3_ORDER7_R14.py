"""Independent Hostile Reviewer B Court — C3 Order 7 / R14 & Plan R4 (AV-01 .. AV-10).

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of runtime, cryptographic, AST, call-graph, and boundary checks without
bytecode optimization stripping.

Covers:
  - 6 GREEN_VERIFIED architectural, call-graph, `_abi()`, exact-rational, Bayes, ZAK02,
    sparse-128x129, and Plan-DAG positive/control invariants.
  - 18 defect-exposing hostile countermodels across RVB-R14-01 .. RVB-R14-10 (AV-01 .. AV-10),
    each failing on unmodified R14 (BEFORE_REPAIR) for its exact documented defect and
    passing on repaired R15 / Plan R5 (AFTER_REPAIR).
"""
from __future__ import annotations

import ast
import copy
from dataclasses import replace
from fractions import Fraction
from functools import wraps
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Callable

from PYAT_OPERATOR_COLD_FF01_WELD import (
    build_synthetic_binary_estate_and_workload,
)
from PYAT_PRODUCTION_OPERATOR import (
    HistoricalFunctionDemandSpec,
    OperatorInputError,
    evaluate_historical_function_disposition,
)
from PYAT_WAVE_R157_ADAPTER import (
    WaveR157AdapterError,
    execute_multi_packet_wave_partition_pipeline,
)
from rawlsing_next._pre553_country_preparation import _OWNERS, _abi
from rawlsing_next.pre553_batch_runner import (
    BatchIntegrityError,
    BatchManifest,
    BatchUnitSpec,
    IssuedUnitAttemptRecord,
    execute_checkpointed_batch_with_fate_accounting,
    reconcile_batch_unit_fates,
)
from rawlsing_next.pre553_discovery_exact import (
    ExactBoundedDiscoveryResult,
)
from rawlsing_next.pre553_distinct_cold_s04_batch import SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_durable_empirical_closure import (
    AtomicClosurePointerStore,
    CurrentPointerBinding,
    DurableEmpiricalClosureError,
    DurableEmpiricalClosureUntrusted,
)
from rawlsing_next.pre553_empirical_authority import (
    AuthorityRegistry,
    Pre553AuthorityError,
)
from rawlsing_next.pre553_empirical_objects import (
    DiscoveryResultReceipt,
    EmpiricalQuerySpec,
    ExactRef,
    exact_ref,
    semantic_hash,
)
from rawlsing_next.pre553_empirical_query import (
    I03GroupedExecutionScope,
    execute_empirical_query,
)
from rawlsing_next.pre553_prepared_saved_i03 import (
    AuthorizedScopeSessionKey,
    PreparedSavedI03Error,
    ScopedSavedOperationRequest,
    execute_scoped_prepared_saved_batches,
)
from rawlsing_next.pre553_recursive_handoff import (
    execute_exact_bounded_discovery_with_handoffs,
    recursive_parent_atom,
)
from rawlsing_next.pre553_runtime_authority import (
    SurveyDesignSidecarSpec,
    qualify_survey_design_and_variance_sidecar,
)
from rawlsing_next.pre553_s04_dhikr_comparative import (
    DHIKRExplorationError,
    qualify_s04_statistical_evidence,
    read_dhikr_sample_estimate,
)
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicQuestion,
    S04DynamicResearchSession,
)
import rawlsing_next.pre553_s04_first_consumer as fc_mod
from rawlsing_next.pre553_s04_first_consumer import (
    derive_first_consumer_e0_incidence,
)
from rawlsing_next.pre553_s04_general_joint_algebra import (
    S04GeneralAlgebraError,
    S04GeneralJointWorkspace,
    S04Projection,
    derive_bidirectional_f2_conditionals,
)
from rawlsing_next.pre553_s04_i05_reception import (
    S04I05ReceptionError,
    reconcile_i05_frontier_and_recursive_roles,
)
from rawlsing_next.pre553_s04_observed_research import (
    AdaptiveStoppingMethodRecord,
    CommonRiskMIMethodRecord,
    MultiplicityRankStabilityMethodRecord,
    S04KnowledgeError,
    classify_sparse_s04_cell_state,
    derive_e0_f1_typed_incidence,
    receive_s04_i03_research,
)
from rawlsing_next.tests import test_pre553_discovery_exact as disc_ex
from rawlsing_next.tests import test_pre553_empirical_query as native_q


EXPECTED_ABI_1527_CONVERGED = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_R13_WELD_SHA256 = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
EXPECTED_SMM_SHA256 = "e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1"
EXPECTED_GOLDDUST_BLOB_SHA1 = "a5e6040a76bec5d793c7ef3355e54ec7f5fff4bd"
EXPECTED_MODEL_FREEZE_SHA256 = "3db2ccbe213e9ce0567c028e7ace4ac5c0129d846307c0433d4d486adf2f5f74"

ORDER7_RECONFIGURED_MODULES_14 = (
    "PYAT_PRODUCTION_OPERATOR.py",
    "PYAT_WAVE_R157_ADAPTER.py",
    "rawlsing_next/pre553_runtime_authority.py",
    "rawlsing_next/pre553_prepared_saved_i03.py",
    "rawlsing_next/pre553_durable_empirical_closure.py",
    "rawlsing_next/pre553_s04_i05_reception.py",
    "rawlsing_next/pre553_batch_runner.py",
    "rawlsing_next/_pre553_query_common.py",
    "rawlsing_next/_pre553_query_eval.py",
    "rawlsing_next/pre553_s04_observed_research.py",
    "rawlsing_next/pre553_s04_first_consumer.py",
    "rawlsing_next/pre553_s04_general_joint_algebra.py",
    "rawlsing_next/pre553_s04_dynamic_research.py",
    "rawlsing_next/pre553_s04_dhikr_comparative.py",
)


def _check(ok: Any, msg: str = "Reviewer B Order 7 check failed") -> None:
    if not ok:
        raise AssertionError(msg)


def _check_raises(
    exc_types: type[BaseException] | tuple[type[BaseException], ...],
    fn: Callable[[], Any],
    *,
    match: str | None = None,
    label: str = "expected exception",
) -> BaseException:
    try:
        res = fn()
    except exc_types as exc:
        if match is not None and match.lower() not in str(exc).lower():
            raise AssertionError(
                f"{label}: expected {match!r} in {type(exc).__name__}({exc})"
            ) from exc
        return exc
    except BaseException as exc:
        raise AssertionError(
            f"{label}: expected {exc_types}, got {type(exc).__name__}: {exc}"
        ) from exc
    raise AssertionError(f"{label}: did not raise {exc_types}; returned {res!r}")


def _cand_root() -> Path:
    env_r = os.environ.get("C3_CANDIDATE_ROOT", "").strip()
    if env_r:
        return Path(env_r).resolve()
    return Path(__file__).resolve().parent


def _plan_dir() -> Path:
    env_p = os.environ.get("C3_PLAN_BUNDLE_DIR", "").strip()
    if env_p and Path(env_p).is_dir():
        return Path(env_p).resolve()
    cand = _cand_root()
    candidates = [
        cand.parent.parent / "plan_r5_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R5",
        cand.parent / "plan_r5_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R5",
        cand.parent.parent / "plan_r4_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4",
        cand.parent / "plan_r4_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4",
        Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r5_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R5"),
        Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r4_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4"),
        Path("/working_dir/c_dfa7dcc2e0f37213/artifacts/file_generation/ttl=63d/intermediate/plan_r4_work/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4"),
    ]
    for p in candidates:
        if (p / "plan.json").is_file():
            return p.resolve()
    raise AssertionError("Could not locate C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4/R5 bundle directory")


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rvb-o7:{kind.lower()}:{tag}:{h[:16]}", h)


def _mk_allow_snapshot(
    auth_id: str,
    auth_kind: str,
    families: tuple[str, ...] = ("EmpiricalFact@1.0.0",),
):
    return native_q._auth(auth_id, auth_kind, families=families)


def _mk_pointer_binding(slot: str, tag: str = "t16") -> CurrentPointerBinding:
    return CurrentPointerBinding(
        source_ref=_mk_ref("C11LogicalRelease", f"{tag}-rel"),
        transport_id="S2F_ATOMIC_CLOSURE",
        pointer_slot=slot,
        authority_digest="1" * 64,
        registry_digest="2" * 64,
        semantics_ref=_mk_ref("RESPONSE_STATE_SEMANTICS", f"{tag}-sem"),
        schema_version="C11@1",
        compiler_digest="3" * 64,
    )


def _make_sparse_query(
    dense_q: EmpiricalQuerySpec,
    *,
    structural_impossibility_cells: Any = (),
    suppressed_cells: Any = (),
    sparse_flag: Any = True,
) -> EmpiricalQuerySpec:
    topo = {
        **dict(dense_q.target_arity_and_topology),
        "sparse_observed_support": sparse_flag,
    }
    if structural_impossibility_cells != ():
        topo["structural_impossibility_cells"] = structural_impossibility_cells
    if suppressed_cells != ():
        topo["suppressed_cells"] = suppressed_cells
    sem = {
        **dict(dense_q.semantic_fields),
        "target_arity_and_topology": topo,
    }
    return EmpiricalQuerySpec(
        typed_state=dense_q.typed_state,
        authority_snapshot_refs=dense_q.authority_snapshot_refs,
        dependency_refs=dense_q.dependency_refs,
        producer_replay_locator_or_reference_root=_mk_ref("SparseQReplay", dense_q.content_hash[:16]),
        **sem,
    )


def _frac(d: dict[str, Any]) -> Fraction:
    pair = d["$exact_fraction"]
    return Fraction(int(pair[0]), int(pair[1]))


# ===========================================================================
# GROUP A: 6 GREEN_VERIFIED ARCHITECTURAL, CALL-GRAPH, BAYES & PARITY CONTROLS
# ===========================================================================


def test_av01_rule2_rule4_standing_abi_locks_zero_weld_diff_and_ast_zero_assert():
    """Verify 14 _abi()/C1 locks, frozen PYAT_OPERATOR_COLD_FF01_WELD.py, Order-5 decoupling, and 0 ast.Assert."""
    root = _cand_root()
    _check(len(_OWNERS) == 12, f"expected 12 _OWNERS, got {len(_OWNERS)}")
    _check(
        _abi() == EXPECTED_ABI_1527_CONVERGED,
        f"_abi() drifted: {_abi()} != {EXPECTED_ABI_1527_CONVERGED}",
    )

    smm = root / "rawlsing_next/pre553_source_mapping_metadata.py"
    _check(
        hashlib.sha256(smm.read_bytes()).hexdigest() == EXPECTED_SMM_SHA256,
        "pre553_source_mapping_metadata.py SHA-256 drifted",
    )

    gd_bytes = (root / "tools/golddust.py").read_bytes()
    gd_blob = hashlib.sha1(f"blob {len(gd_bytes)}\0".encode("utf-8") + gd_bytes).hexdigest()
    _check(
        gd_blob == EXPECTED_GOLDDUST_BLOB_SHA1,
        f"tools/golddust.py git blob drifted: {gd_blob}",
    )

    weld_path = root / "PYAT_OPERATOR_COLD_FF01_WELD.py"
    weld_bytes = weld_path.read_bytes()
    _check(
        len(weld_bytes) == 93878
        and hashlib.sha256(weld_bytes).hexdigest() == EXPECTED_R13_WELD_SHA256,
        "Rule 4 violation: PYAT_OPERATOR_COLD_FF01_WELD.py modified from R13 SHA-256",
    )

    mf_path = root / "MODEL_FREEZE.json"
    if mf_path.is_file():
        _check(
            hashlib.sha256(mf_path.read_bytes()).hexdigest() == EXPECTED_MODEL_FREEZE_SHA256,
            "MODEL_FREEZE.json SHA-256 drifted",
        )

    sub_code = (
        "import importlib, json, sys\n"
        "from pathlib import Path\n"
        "for m in ('PYAT_C1_CONVERGENCE_GATE','PYAT_F7_HISTORICAL_CHANGE','PYAT_N9_N10W_WORLD_SERVICE','PYAT_SEAM_PROPOSED_WIRE_V1','PYAT_F6_CROSS_SOURCE_COMPOSITION'):\n"
        "    importlib.import_module(m)\n"
        "pins = sys.modules['PYAT_N9_N10W_WORLD_SERVICE'].pin_runtime_import_origins(Path.cwd().resolve())\n"
        "banned = ('_test_only_gss_slice_fixture','authored_world_handoff','c175_material_world_preview','sorok_owner_dependency','temporal_method_candidate','um_sorok_organism','um_sorok_organism_r3')\n"
        "coupled = sorted(k for k in sys.modules if any(b in k.lower() for b in banned))\n"
        "print(json.dumps({'pin_count': len(pins['module_pins']), 'coupled': coupled}))\n"
    )
    proc = subprocess.run(
        [sys.executable, "-B", "-c", sub_code],
        cwd=root,
        env={**os.environ, "PYTHONPATH": str(root), "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc.stdout)
    _check(out["pin_count"] == 16 and out["coupled"] == [], f"Order-5 decoupling drift: {out}")

    for rel in (*ORDER7_RECONFIGURED_MODULES_14, "PYAT_OPERATOR_COLD_FF01_WELD.py"):
        tree = ast.parse((root / rel).read_bytes())
        n_assert = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
        _check(n_assert == 0, f"{rel} contains {n_assert} ast.Assert node(s)")

    self_tree = ast.parse(Path(__file__).resolve().read_bytes())
    self_asserts = sum(isinstance(n, ast.Assert) for n in ast.walk(self_tree))
    _check(self_asserts == 0, f"Reviewer B court contains {self_asserts} ast.Assert node(s)")


def test_av01_live_call_graph_canonical_owner_traversal_and_no_shadow_engines(tmp_path):
    """Rule 3 & Rule 4: prove live call-graph traversal across canonical owners and zero weld shadow functions."""
    root = _cand_root()
    weld_tree = ast.parse((root / "PYAT_OPERATOR_COLD_FF01_WELD.py").read_bytes())
    weld_defs = {
        n.name for n in ast.walk(weld_tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    forbidden_shadow_symbols = {
        "evaluate_historical_function_disposition",
        "qualify_survey_design_and_variance_sidecar",
        "execute_scoped_prepared_saved_batches",
        "AtomicClosurePointerStore",
        "reconcile_i05_frontier_and_recursive_roles",
        "execute_checkpointed_batch_with_fate_accounting",
        "derive_e0_f1_typed_incidence",
        "derive_bidirectional_f2_conditionals",
        "classify_sparse_s04_cell_state",
        "qualify_s04_statistical_evidence",
    }
    _check(
        not (weld_defs & forbidden_shadow_symbols),
        f"Shadow symbols leaked into PYAT_OPERATOR_COLD_FF01_WELD.py: {weld_defs & forbidden_shadow_symbols}",
    )

    import rawlsing_next.pre553_s04_general_joint_algebra as gja_mod
    import rawlsing_next.pre553_s04_observed_research as obs_mod

    hits = {"e0_owner": 0, "f2_owner": 0}
    orig_e0 = obs_mod.derive_e0_f1_typed_incidence
    orig_f2 = gja_mod.derive_bidirectional_f2_conditionals

    @wraps(orig_e0)
    def _wrap_e0(*args, **kwargs):
        hits["e0_owner"] += 1
        return orig_e0(*args, **kwargs)

    @wraps(orig_f2)
    def _wrap_f2(*args, **kwargs):
        hits["f2_owner"] += 1
        return orig_f2(*args, **kwargs)

    obs_mod.derive_e0_f1_typed_incidence = _wrap_e0
    gja_mod.derive_bidirectional_f2_conditionals = _wrap_f2
    try:
        rows_u = [{"id": "R1", "responses": {"Q": 1}}, {"id": "R2", "responses": {"Q": 0}}]
        src_u = native_q._build_source("AV01_U", rows_u, question_namespace="NS_AV01_U")
        qa_u = native_q._query_authority("AV01_U")
        pr_u = native_q._branch_predicate(src_u, qa_u, tag="all")
        qu = native_q._query(src_u, qa_u, pr_u, ("Q",), tag="qu", asked_eligible_raw=True)
        ex_u = native_q._run(src_u, qa_u, pr_u, qu)
        derive_first_consumer_e0_incidence(
            query=qu,
            execution=ex_u,
            declared_substantive_menu=["0", "1"],
            scope_grain="POOLED_WAVE",
        )

        fx = build_synthetic_binary_estate_and_workload(
            tag="AV01F2",
            rows=[{"A": 1, "B": 0, "C": 1}, {"A": 0, "B": 1, "C": 0}],
            variables=("A", "B", "C"),
            estate_root=tmp_path / "av01_f2_estate",
            joint_targets=("A", "B", "C"),
            conditional_target="C",
            conditional_filters={"A": 1},
        )
        adm = fx["make_admission"]()
        jq = fx["joint_query"]
        with S04DynamicResearchSession(
            executor=adm._executor,
            sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
        ) as sess:
            sess.ask_bidirectional_f2(
                S04DynamicQuestion(query_ref=jq.ref, predicate_ref=exact_ref(jq.condition_predicate_ref)),
                left_axes=(0, 1),
                right_axes=(2,),
                scope_grain="POOLED_WAVE",
            )
    finally:
        obs_mod.derive_e0_f1_typed_incidence = orig_e0
        gja_mod.derive_bidirectional_f2_conditionals = orig_f2

    _check(
        hits["e0_owner"] == 1 and hits["f2_owner"] == 1,
        f"Canonical owner delegation bypassed: {hits}",
    )


def test_av03_t07_exact_rational_taylor_brr_jkn_and_r03_two_leaf_separation():
    """Independently verify exact rational Taylor, BRR, JKn formulas and R-03 two-leaf separation."""
    rel_ref = _mk_ref("C11LogicalRelease", "rvb-t07-rel")
    pop_snap = _mk_allow_snapshot("RVB_T07_POP", "WEIGHT_DESIGN_ESTIMAND")
    var_snap = _mk_allow_snapshot("RVB_T07_VAR", "WEIGHT_DESIGN_ESTIMAND")
    reg = AuthorityRegistry((pop_snap, var_snap))

    # 4 respondents: R1(w=2, y=1), R2(w=2, y=0), R3(w=1, y=1), R4(w=3, y=0)
    # W = 8, weighted_total = 3, weighted_mean = 3/8.
    roster = {"R1": 1, "R2": 0, "R3": 1, "R4": 0}
    weights = {"R1": "2", "R2": "2", "R3": "1", "R4": "3"}
    strata = {"R1": "S1", "R2": "S1", "R3": "S2", "R4": "S2"}
    psus = {"R1": "P1", "R2": "P2", "R3": "P3", "R4": "P4"}

    # Taylor exact hand calculation:
    # y_bar = 3/8, W = 8
    # z1 = 2*(5/8)/8 = 5/32, z2 = 2*(-3/8)/8 = -3/32 -> zbar_S1 = 1/32 -> S1 contrib = 1/16
    # z3 = 1*(5/8)/8 = 5/64, z4 = 3*(-3/8)/8 = -9/64 -> zbar_S2 = -2/64 -> S2 contrib = 49/1024
    # Total Var(y_bar) = 64/1024 + 49/1024 = 113/1024.
    spec_t = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="RVB_TAYLOR",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME_A",
        eligibility_rule_id="ELIG_A",
        target_population_estimand="EST_A",
        variance_rule="TAYLOR_STRAT_CLUSTER",
        replicate_scheme="TAYLOR_LINEARIZED",
        psu_by_respondent=psus,
        stratum_by_respondent=strata,
        weight_by_respondent=weights,
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    mt = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_t, roster_outcomes=roster, authority_registry=reg
    ).material()
    _check(_frac(mt["weighted_mean"]) == Fraction(3, 8), "weighted mean mismatch")
    _check(
        _frac(mt["sampling_variance"]["sampling_variance_of_mean"]) == Fraction(113, 1024),
        f"Taylor variance != 113/1024: {mt['sampling_variance']}",
    )

    pop_only = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_t,
        roster_outcomes=roster,
        authority_registry=reg,
        requested_inference="POPULATION_WEIGHTED_ONLY",
    ).material()
    _check(
        pop_only["r03_two_leaf_gate"] == "POPULATION_LEAF_ONLY__VARIANCE_HELD"
        and pop_only["sampling_variance"] is None,
        "POPULATION_WEIGHTED_ONLY leaked variance without second leaf check",
    )

    # JKN exact hand calculation with R=2 replicates -> Var = (1/2)*((3/4 - 3/8)^2 + (0 - 3/8)^2) = 9/64
    spec_jkn = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="RVB_JKN",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME_A",
        eligibility_rule_id="ELIG_A",
        target_population_estimand="EST_A",
        variance_rule="JKN_REPLICATE",
        replicate_scheme="JKN",
        weight_by_respondent=weights,
        replicate_weights_by_respondent={
            "R1": ("4", "0"),
            "R2": ("0", "4"),
            "R3": ("2", "0"),
            "R4": ("2", "4"),
        },
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    mj = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_jkn, roster_outcomes=roster, authority_registry=reg
    ).material()
    _check(
        _frac(mj["sampling_variance"]["sampling_variance_of_mean"]) == Fraction(9, 64),
        f"JKN variance != 9/64: {mj['sampling_variance']}",
    )


def test_av08_t25_exact_bayes_joint_conservation_on_positive_asymmetric_support():
    """Verify exact rational Bayes conservation P(A,B|D)*P(D) == P(D|A,B)*P(A,B) == P(A,B,D)."""
    rows = [
        {"id": "R1", "responses": {"A": 0, "B": 0, "D": 0}},
        {"id": "R2", "responses": {"A": 0, "B": 0, "D": 0}},
        {"id": "R3", "responses": {"A": 0, "B": 0, "D": 1}},
        {"id": "R4", "responses": {"A": 0, "B": 1, "D": 1}},
        {"id": "R5", "responses": {"A": 1, "B": 0, "D": 1}},
        {"id": "R6", "responses": {"A": 1, "B": 1, "D": 0}},
        {"id": "R7", "responses": {"A": 1, "B": 1, "D": 1}},
    ]
    src = native_q._build_source("RVB_BAYES", rows, question_namespace="NS_BAYES")
    qa = native_q._query_authority("RVB_BAYES")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pr, ("A", "B", "D"), tag="q3")
    s04 = receive_s04_i03_research(query=q, execution=native_q._run(src, qa, pr, q))
    ws = S04GeneralJointWorkspace(knowledge=s04, expected_knowledge_ref=s04.ref)

    f2 = derive_bidirectional_f2_conditionals(
        ws, left_axes=(0, 1), right_axes=(2,), scope_grain="POOLED_WAVE"
    ).material()
    n_tot = Fraction(int(f2["shared_overlap_resolved_n"]), 1)
    joint_proj = ws.query(S04Projection((0, 1, 2), {})).material()["complete_output_cells"]
    p_joint = {tuple(c["output_states"]): Fraction(int(c["raw_count"]), 1) / n_tot for c in joint_proj}

    fwd_map = {tuple(t["given_right_states"]): t for t in f2["forward_left_given_right"]}
    rev_map = {tuple(t["given_left_states"]): t for t in f2["reverse_right_given_left"]}

    for (a, b, d), p_abd in p_joint.items():
        ft = fwd_map[(d,)]
        p_d = Fraction(int(ft["conditional_denominator_n"]), 1) / n_tot
        f_cell = next(c for c in ft["distribution_cells"] if tuple(c["output_states"]) == (a, b))
        p_ab_given_d = (
            Fraction(0, 1)
            if f_cell["raw_fraction_of_selected_full_cases"] is None
            else _frac(f_cell["raw_fraction_of_selected_full_cases"])
        )

        rt = rev_map[(a, b)]
        p_ab = Fraction(int(rt["conditional_denominator_n"]), 1) / n_tot
        r_cell = next(c for c in rt["distribution_cells"] if tuple(c["output_states"]) == (d,))
        p_d_given_ab = (
            Fraction(0, 1)
            if r_cell["raw_fraction_of_selected_full_cases"] is None
            else _frac(r_cell["raw_fraction_of_selected_full_cases"])
        )
        _check(
            p_ab_given_d * p_d == p_abd and p_d_given_ab * p_ab == p_abd,
            f"Bayes conservation violated at {(a, b, d)}: {p_ab_given_d * p_d} vs {p_d_given_ab * p_ab} vs {p_abd}",
        )


def test_av09_t26_t27_zak02_common_risk_zero_mi_and_sparse_128x129_xor_controls():
    """Verify ZAK02 common-risk constant-Y yields 0 MI despite whole-table Y variance, plus UNRESOLVED sparse cell."""
    rows = [
        {"id": "R1", "responses": {"S": 0, "X": 0, "Y": 0}},
        {"id": "R2", "responses": {"S": 0, "X": 1, "Y": 0}},
        {"id": "R3", "responses": {"S": 1, "X": 0, "Y": 1}},
        {"id": "R4", "responses": {"S": 1, "X": 0, "Y": 1}},
        {"id": "R5", "responses": {"S": 1, "X": 1, "Y": 1}},
        {"id": "R6", "responses": {"S": 1, "X": 1, "Y": 1}},
    ]
    src = native_q._build_source("RVB_ZAK02", rows, question_namespace="NS_ZAK02")
    qa = native_q._query_authority("RVB_ZAK02")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pr, ("S", "X", "Y"), tag="q3")
    s04 = receive_s04_i03_research(query=q, execution=native_q._run(src, qa, pr, q))
    ws = S04GeneralJointWorkspace(knowledge=s04, expected_knowledge_ref=s04.ref)

    unc_snap = _mk_allow_snapshot("RVB_ZAK02_UNC", "UNCERTAINTY_METHOD")
    reg = AuthorityRegistry((unc_snap,))
    res = qualify_s04_statistical_evidence(
        workspace=ws,
        target_axis=2,
        predictor_axes=(1,),
        fixed_context={0: "1"},
        authority_registry=reg,
        mi_method=CommonRiskMIMethodRecord("M_ZAK02", unc_snap.authority_ref, "ASSOCIATION"),
    ).material()
    pred_diag = res["common_risk_mi_diagnostics"]["predictors"]["1"]
    _check(
        read_dhikr_sample_estimate(pred_diag["target_entropy_bits_on_common_risk"]) == 0
        and read_dhikr_sample_estimate(pred_diag["common_risk_mi_bits"]) == 0,
        f"ZAK02 common-risk constant Y leaked positive MI: {pred_diag}",
    )

    empty_pred = native_q._branch_predicate(src, qa, members=(), tag="empty")
    q_empty = native_q._query(src, qa, empty_pred, ("X", "Y"), tag="qe")
    s04_empty = receive_s04_i03_research(query=q_empty, execution=native_q._run(src, qa, empty_pred, q_empty))
    _check(
        classify_sparse_s04_cell_state(s04_empty, ["0", "0"]) == "UNRESOLVED",
        "Non-supported S04 knowledge must classify cells as UNRESOLVED",
    )


def test_av10_plan_r4_offline_bundle_dag_xor_and_existing_mutations():
    """Verify 75-task Plan DAG, T68 Phase IV layer=11 (index 10) after T35+T41, standing gates, and SHA256SUMS."""
    pdir = _plan_dir()
    plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
    meta = plan["metadata"]
    _check(
        meta["architecture"] == "CLOSED"
        and meta["A124"] == "NONE_PROVEN"
        and meta["receiving_status"] == "HQ_CURRENTNESS_HOLD",
        f"Plan standing governance gates drifted: {meta}",
    )
    tasks = {t["id"]: t for t in plan["tasks"]}
    _check(len(tasks) == 75 and len(plan["coverage"]) == 854, "plan task/coverage counts")
    _check(
        "T35" in tasks["T68"]["requires"] and "T41" in tasks["T68"]["requires"],
        f"Rule 1 violation: T68 must require T35 and T41, got {tasks['T68']['requires']}",
    )
    req_layers = plan["required_layers"]
    t68_layer_1based = next(idx + 1 for idx, layer in enumerate(req_layers) if "T68" in layer)
    _check(t68_layer_1based == 11, f"T68 1-based layer drifted from 11: {t68_layer_1based}")

    sums_lines = [ln.strip() for ln in (pdir / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if ln.strip()]
    _check(len(sums_lines) >= 13, "SHA256SUMS incomplete")
    for ln in sums_lines:
        expected_sha, fname = ln.split()
        actual_sha = hashlib.sha256((pdir / fname.lstrip("*")).read_bytes()).hexdigest()
        _check(actual_sha == expected_sha, f"Plan SHA256SUMS mismatch on {fname}")


# ===========================================================================
# GROUP B: 18 BUG-TARGETING FALSIFICATION CASES (RVB-R14-01 .. RVB-R14-10)
# ===========================================================================


def test_rvb_r14_01a_t03_case_padded_and_implicit_nonadoption_revival_refused():
    """RVB-R14-01a (AV-02/T03): Case/whitespace-padded or undeclared locked nonadoption IDs must never revive."""
    plan = json.loads((_plan_dir() / "plan.json").read_text(encoding="utf-8"))
    cov = plan["coverage"]
    root = _cand_root()

    # 1. Lowercase + whitespace-padded locked nonadoption_id with REUSE_EXISTING_OWNER
    d_padded = HistoricalFunctionDemandSpec(
        demand_id="DEM_PAD_REVIVAL",
        old_executable_or_symbol="legacy_v550.py:run",
        historical_pin_sha256="5ef8786178f6f756",
        modern_owner_module="PYAT_PRODUCTION_OPERATOR",
        modern_owner_callable="evaluate_historical_function_disposition",
        disposition="REUSE_EXISTING_OWNER",
        matched_positive_example={"case": "pos"},
        discriminating_counterexample={"case": "neg"},
        nonadoption_id="  pyat-pc-r9-07  ",
    )
    _check_raises(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(d_padded,), plan_coverage_rows=cov, candidate_root=root
        ),
        match="LOCKED_NONADOPTION_MUST_REJECT",
        label="RVB-R14-01a lowercase/padded nonadoption_id revival",
    )

    # 2. Omitting nonadoption_id=None while embedding a locked nonadoption key in old_executable_or_symbol
    d_implicit = HistoricalFunctionDemandSpec(
        demand_id="DEM_IMPLICIT_R15_23",
        old_executable_or_symbol="PYAT-PC-R15-23::legacy_shadow_pipeline",
        historical_pin_sha256="53517c4acecf6246",
        modern_owner_module="PYAT_PRODUCTION_OPERATOR",
        modern_owner_callable="evaluate_historical_function_disposition",
        disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
        matched_positive_example={"case": "pos"},
        discriminating_counterexample={"case": "neg"},
        nonadoption_id=None,
    )
    _check_raises(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(d_implicit,), plan_coverage_rows=cov, candidate_root=root
        ),
        match="LOCKED_NONADOPTION",
        label="RVB-R14-01a implicit locked nonadoption revival via symbol",
    )


def test_rvb_r14_01b_t03_noncallable_attribute_nonhex_pin_and_symlink_owner_refused(tmp_path):
    """RVB-R14-01b (AV-02/T03): Non-callable module constants, non-hex historical pins, and symlinked owners must fail closed."""
    plan = json.loads((_plan_dir() / "plan.json").read_text(encoding="utf-8"))
    cov = plan["coverage"]
    root = _cand_root()

    # 1. String constant T03_DISPOSITION_SCHEMA passed as modern_owner_callable
    d_const = HistoricalFunctionDemandSpec(
        demand_id="DEM_NONCALLABLE",
        old_executable_or_symbol="legacy.py:fn",
        historical_pin_sha256="53517c4acecf6246",
        modern_owner_module="PYAT_PRODUCTION_OPERATOR",
        modern_owner_callable="T03_DISPOSITION_SCHEMA",
        disposition="REUSE_EXISTING_OWNER",
        matched_positive_example={"case": "pos"},
        discriminating_counterexample={"case": "neg"},
    )
    _check_raises(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(d_const,), plan_coverage_rows=cov, candidate_root=root
        ),
        match="callable",
        label="RVB-R14-01b non-callable constant accepted as modern_owner_callable",
    )

    # 2. Non-hex historical_pin_sha256
    d_bad_hex = HistoricalFunctionDemandSpec(
        demand_id="DEM_BAD_HEX",
        old_executable_or_symbol="legacy.py:fn",
        historical_pin_sha256="ZZZZZZZZ_NOT_HEX",
        modern_owner_module="PYAT_PRODUCTION_OPERATOR",
        modern_owner_callable="evaluate_historical_function_disposition",
        disposition="REUSE_EXISTING_OWNER",
        matched_positive_example={"case": "pos"},
        discriminating_counterexample={"case": "neg"},
    )
    _check_raises(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(d_bad_hex,), plan_coverage_rows=cov, candidate_root=root
        ),
        match="historical_pin_sha256",
        label="RVB-R14-01b non-hex historical_pin_sha256",
    )

    # 3. Symlinked owner file inside fake candidate_root escaping to another directory
    fake_root = tmp_path / "fake_cand"
    fake_root.mkdir()
    outside = tmp_path / "outside_target.py"
    outside.write_text("def evaluate_historical_function_disposition(): pass\n", encoding="utf-8")
    (fake_root / "PYAT_PRODUCTION_OPERATOR.py").symlink_to(outside)
    d_sym = HistoricalFunctionDemandSpec(
        demand_id="DEM_SYMLINK_OWNER",
        old_executable_or_symbol="legacy.py:fn",
        historical_pin_sha256="53517c4acecf6246",
        modern_owner_module="PYAT_PRODUCTION_OPERATOR",
        modern_owner_callable="evaluate_historical_function_disposition",
        disposition="REUSE_EXISTING_OWNER",
        matched_positive_example={"case": "pos"},
        discriminating_counterexample={"case": "neg"},
    )
    _check_raises(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(d_sym,), plan_coverage_rows=cov, candidate_root=fake_root
        ),
        label="RVB-R14-01b symlinked owner file escaping candidate_root",
    )


def test_rvb_r14_02a_t07_bool_none_psu_strata_household_and_duplicate_eligible_refused():
    """RVB-R14-02a (AV-03/T07): bool/None PSU, stratum, or household IDs and duplicate eligible_respondents must fail closed."""
    rel_ref = _mk_ref("C11LogicalRelease", "rvb-02a-rel")
    pop_snap = _mk_allow_snapshot("RVB_02A_POP", "WEIGHT_DESIGN_ESTIMAND")
    var_snap = _mk_allow_snapshot("RVB_02A_VAR", "WEIGHT_DESIGN_ESTIMAND")
    reg = AuthorityRegistry((pop_snap, var_snap))
    roster = {"R1": 0, "R2": 1, "R3": 1, "R4": 0}
    weights = {"R1": "1", "R2": "1", "R3": "1", "R4": "1"}

    # 1. bool PSU values (True/False silently coerced to "True"/"False" strings on R14!)
    spec_bool_psu = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_BOOL_PSU",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME",
        eligibility_rule_id="ELIG",
        target_population_estimand="EST",
        variance_rule="TAYLOR",
        replicate_scheme="TAYLOR_LINEARIZED",
        psu_by_respondent={"R1": True, "R2": False, "R3": True, "R4": False},  # type: ignore[dict-item]
        stratum_by_respondent={"R1": "S1", "R2": "S1", "R3": "S2", "R4": "S2"},
        weight_by_respondent=weights,
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    _check_raises(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=spec_bool_psu, roster_outcomes=roster, authority_registry=reg
        ),
        label="RVB-R14-02a bool PSU IDs silently coerced to 'True'/'False'",
    )

    # 2. None household values silently coerced to "None"
    spec_none_hh = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_NONE_HH",
        respondent_key_field="id",
        household_key_field="hh",
        sample_frame_id="FRAME",
        eligibility_rule_id="ELIG",
        target_population_estimand="EST",
        variance_rule=None,
        weight_by_respondent=weights,
        household_by_respondent={"R1": None, "R2": "H2", "R3": "H3", "R4": "H4"},  # type: ignore[dict-item]
        population_estimand_authority_ref=pop_snap.authority_ref,
    )
    _check_raises(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=spec_none_hh,
            roster_outcomes=roster,
            authority_registry=reg,
            requested_inference="POPULATION_WEIGHTED_ONLY",
        ),
        label="RVB-R14-02a None household ID silently coerced to 'None'",
    )

    # 3. Duplicate respondent IDs in eligible_respondents silently deduplicated via set()
    spec_dup_elig = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_DUP_ELIG",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME",
        eligibility_rule_id="ELIG",
        target_population_estimand="EST",
        variance_rule=None,
        weight_by_respondent=weights,
        eligible_respondents=("R1", "R1", "R2"),
        population_estimand_authority_ref=pop_snap.authority_ref,
    )
    _check_raises(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=spec_dup_elig,
            roster_outcomes=roster,
            authority_registry=reg,
            requested_inference="POPULATION_WEIGHTED_ONLY",
        ),
        label="RVB-R14-02a duplicate eligible_respondents silently deduplicated",
    )


def test_rvb_r14_02b_t07_surrogate_variance_variants_whitespace_ids_and_string_replicates_refused():
    """RVB-R14-02b (AV-03/T07): Surrogate variance rule variants, whitespace-only design metadata, and bare-str replicates must refuse."""
    rel_ref = _mk_ref("C11LogicalRelease", "rvb-02b-rel")
    pop_snap = _mk_allow_snapshot("RVB_02B_POP", "WEIGHT_DESIGN_ESTIMAND")
    var_snap = _mk_allow_snapshot("RVB_02B_VAR", "WEIGHT_DESIGN_ESTIMAND")
    reg = AuthorityRegistry((pop_snap, var_snap))
    roster = {"R1": 0, "R2": 1, "R3": 1, "R4": 0}
    weights = {"R1": "1", "R2": "2", "R3": "3", "R4": "4"}
    strata = {"R1": "S1", "R2": "S1", "R3": "S2", "R4": "S2"}
    psus = {"R1": "P1", "R2": "P2", "R3": "P3", "R4": "P4"}

    for bad_vrule in ("RAW_SUPPORT_COUNT", "kish_effective_n_v2", "CONFIDENCE_SCORE_PROXY", "SIMPLE_RANDOM_SAMPLE_ASSUMED", "   "):
        spec_sur = SurveyDesignSidecarSpec(
            release_ref=rel_ref,
            operation_id="OP_SUR_VR",
            respondent_key_field="id",
            household_key_field=None,
            sample_frame_id="FRAME",
            eligibility_rule_id="ELIG",
            target_population_estimand="EST",
            variance_rule=bad_vrule,
            replicate_scheme="TAYLOR_LINEARIZED",
            psu_by_respondent=psus,
            stratum_by_respondent=strata,
            weight_by_respondent=weights,
            population_estimand_authority_ref=pop_snap.authority_ref,
            variance_design_authority_ref=var_snap.authority_ref,
        )
        _check_raises(
            Pre553AuthorityError,
            lambda s=spec_sur: qualify_survey_design_and_variance_sidecar(
                sidecar=s, roster_outcomes=roster, authority_registry=reg
            ),
            label=f"RVB-R14-02b surrogate/blank variance_rule {bad_vrule!r}",
        )

    spec_blank_frame = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_BLANK_FRAME",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="   ",
        eligibility_rule_id="ELIG",
        target_population_estimand="EST",
        variance_rule=None,
        weight_by_respondent=weights,
        population_estimand_authority_ref=pop_snap.authority_ref,
    )
    _check_raises(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=spec_blank_frame,
            roster_outcomes=roster,
            authority_registry=reg,
            requested_inference="POPULATION_WEIGHTED_ONLY",
        ),
        label="RVB-R14-02b whitespace-only sample_frame_id",
    )

    spec_str_rep = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_STR_REP",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME",
        eligibility_rule_id="ELIG",
        target_population_estimand="EST",
        variance_rule="BRR_HADAMARD",
        replicate_scheme="BRR",
        weight_by_respondent=weights,
        replicate_weights_by_respondent={"R1": "21", "R2": "12", "R3": "21", "R4": "12"},  # type: ignore[dict-item]
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    _check_raises(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=spec_str_rep, roster_outcomes=roster, authority_registry=reg
        ),
        label="RVB-R14-02b bare string accepted as replicate weight vector",
    )


def test_rvb_r14_03a_t15_default_batch_opens_one_physical_admission_and_rejects_padded_nonhex_keys(tmp_path):
    """RVB-R14-03a (AV-01/AV-04/T15): Default batch must open strictly 1 physical admission (not 1+N) and reject non-hex/padded scope keys."""
    fx = build_synthetic_binary_estate_and_workload(
        tag="RVBT15",
        rows=[{"X": 0, "Y": 0, "Z": 0}, {"X": 1, "Y": 1, "Z": 0}],
        variables=("X", "Y", "Z"),
        estate_root=tmp_path / "rvb_t15_estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    rel_ref = exact_ref(fx["estate_receipt"].reconstructed_v1_release_ref)
    jq = fx["joint_query"]
    cq = fx["cond_query"]
    sem_ref = exact_ref(jq.requested_output_grain["response_state_semantics_ref"])

    _check_raises(
        PreparedSavedI03Error,
        lambda: AuthorizedScopeSessionKey(
            edition_sha256="NOT_64_HEX",
            scope_id="SCOPE_A",
            permission_digest="b" * 64,
            release_ref=rel_ref,
            selector_digest="sel_1",
            authority_epoch=1,
            registry_digest="reg_1",
            semantics_ref=sem_ref,
            schema_version="C11@1",
            compiler_digest="comp_1",
            transport_id="S2C_PARQUET",
        ),
        label="RVB-R14-03a non-64-hex edition_sha256",
    )
    _check_raises(
        PreparedSavedI03Error,
        lambda: AuthorizedScopeSessionKey(
            edition_sha256="a" * 64,
            scope_id=" SCOPE_A ",
            permission_digest="b" * 64,
            release_ref=rel_ref,
            selector_digest="sel_1",
            authority_epoch=1,
            registry_digest="reg_1",
            semantics_ref=sem_ref,
            schema_version="C11@1",
            compiler_digest="comp_1",
            transport_id="S2C_PARQUET",
        ),
        label="RVB-R14-03a whitespace-padded scope_id",
    )

    key_ok = AuthorizedScopeSessionKey(
        edition_sha256="a" * 64,
        scope_id="SCOPE_A",
        permission_digest="b" * 64,
        release_ref=rel_ref,
        selector_digest="sel_1",
        authority_epoch=1,
        registry_digest="reg_1",
        semantics_ref=sem_ref,
        schema_version="C11@1",
        compiler_digest="comp_1",
        transport_id="S2C_PARQUET",
    )
    reqs = (
        ScopedSavedOperationRequest("OP1", key_ok, "QUERY", query_ref=jq.ref, predicate_ref=jq.condition_predicate_ref),
        ScopedSavedOperationRequest("OP2", key_ok, "QUERY", query_ref=cq.ref, predicate_ref=cq.condition_predicate_ref),
    )
    physical_opens = {"n": 0}

    def _counted_factory():
        physical_opens["n"] += 1
        return fx["make_admission"]()

    res_default = execute_scoped_prepared_saved_batches(
        requests=reqs,
        admission_factories_by_group={key_ok.compatibility_tuple(): _counted_factory},
    )
    _check(
        physical_opens["n"] == 1 and res_default["admissions_opened"] == 1,
        f"RVB-R14-03a default batch opened {physical_opens['n']} physical admissions while reporting {res_default['admissions_opened']}",
    )

    _check_raises(
        PreparedSavedI03Error,
        lambda: execute_scoped_prepared_saved_batches(
            requests=reqs,
            admission_factories_by_group={key_ok.compatibility_tuple(): _counted_factory},
            production_mode=False,
            allow_test_only="false",  # type: ignore[arg-type]
        ),
        label="RVB-R14-03a non-bool allow_test_only string accepted",
    )


def test_rvb_r14_03b_t15_wave_pipeline_bool_flag_and_symlink_product_root_refused(tmp_path):
    """RVB-R14-03b (AV-04/T15): execute_multi_packet_wave_partition_pipeline must reject non-bool allow_test_only and symlinked product_root."""
    _check_raises(
        WaveR157AdapterError,
        lambda: execute_multi_packet_wave_partition_pipeline(
            None,  # type: ignore[arg-type]
            None,  # type: ignore[arg-type]
            packets=(
                {
                    "packet_path": str(tmp_path / "p.json"),
                    "packet_sha256": "a" * 64,
                    "decision_path": str(tmp_path / "d.json"),
                    "decision_sha256": "b" * 64,
                    "product_root": str(tmp_path / "out"),
                    "result_use_current": lambda: True,
                    "recipe_binding": {},
                },
            ),
            allow_test_only=0,  # type: ignore[arg-type]
        ),
        match="BOOL",
        label="RVB-R14-03b non-bool allow_test_only=0 not rejected cleanly",
    )

    real_target = tmp_path / "real_out"
    real_target.mkdir()
    sym_root = tmp_path / "sym_out"
    sym_root.symlink_to(real_target)
    _check_raises(
        WaveR157AdapterError,
        lambda: execute_multi_packet_wave_partition_pipeline(
            None,  # type: ignore[arg-type]
            None,  # type: ignore[arg-type]
            packets=(
                {
                    "packet_path": str(tmp_path / "missing.json"),
                    "packet_sha256": "a" * 64,
                    "decision_path": str(tmp_path / "missing_d.json"),
                    "decision_sha256": "b" * 64,
                    "product_root": str(sym_root),
                    "result_use_current": lambda: True,
                    "recipe_binding": {},
                },
            ),
            allow_test_only=False,
        ),
        match="SYMLINK",
        label="RVB-R14-03b symlinked product_root not refused pre-execution",
    )


def test_rvb_r14_04a_t16_symlink_store_root_nonhex_traversal_root_id_and_backslash_slot_refused(tmp_path):
    """RVB-R14-04a (AV-05/T16): AtomicClosurePointerStore must refuse symlinked store_root, 64-char non-hex traversal root_identity, and backslash/NUL slots."""
    real_dir = tmp_path / "real_store"
    real_dir.mkdir()
    sym_store = tmp_path / "sym_store"
    sym_store.symlink_to(real_dir)

    _check_raises(
        DurableEmpiricalClosureUntrusted,
        lambda: AtomicClosurePointerStore(sym_store),
        label="RVB-R14-04a symlinked store_root followed silently",
    )

    store = AtomicClosurePointerStore(tmp_path / "clean_store")
    src_body = tmp_path / "body_src"
    src_body.mkdir()
    (src_body / "PAYLOAD.json").write_text('{"ok":true}\n', encoding="utf-8")
    bind = _mk_pointer_binding("slot_clean", "rvb04a")

    traversal_64 = "../" * 21 + "a"
    _check(len(traversal_64) == 64, "traversal length sanity")
    _check_raises(
        (DurableEmpiricalClosureError, DurableEmpiricalClosureUntrusted),
        lambda: store.stage_and_promote(
            binding=bind,
            source_closure_dir=src_body,
            root_identity=traversal_64,
            expected_previous_root=None,
        ),
        label="RVB-R14-04a 64-char non-hex path traversal root_identity",
    )
    _check_raises(
        (DurableEmpiricalClosureError, DurableEmpiricalClosureUntrusted),
        lambda: store.revoke_root(traversal_64, reason="bad"),
        label="RVB-R14-04a 64-char non-hex root_identity in revoke_root",
    )

    for bad_slot in ("slot\\escape", "slot\x00null", "slot:colon"):
        bad_bind = _mk_pointer_binding(bad_slot, "rvb04a")
        _check_raises(
            DurableEmpiricalClosureError,
            lambda b=bad_bind: store.stage_and_promote(
                binding=b,
                source_closure_dir=src_body,
                root_identity="a" * 64,
                expected_previous_root=None,
            ),
            label=f"RVB-R14-04a unsafe pointer_slot {bad_slot!r}",
        )


def test_rvb_r14_04b_t16_expected_generation_cas_and_poisoned_eviction_pointer_refused(tmp_path):
    """RVB-R14-04b (AV-05/T16): stage_and_promote must enforce expected_generation CAS and evict_unreferenced must refuse poisoned pointers."""
    store = AtomicClosurePointerStore(tmp_path / "cas_store")
    bind = _mk_pointer_binding("slot_cas", "rvb04b")
    b1 = tmp_path / "b1"
    b1.mkdir()
    r1 = "a" * 64
    (b1 / "ROOT_IDENTITY.txt").write_text(r1, encoding="utf-8")

    b2 = tmp_path / "b2"
    b2.mkdir()
    r2 = "b" * 64
    (b2 / "ROOT_IDENTITY.txt").write_text(r2, encoding="utf-8")

    _check_raises(
        DurableEmpiricalClosureError,
        lambda: store.stage_and_promote(
            binding=bind,
            source_closure_dir=b1,
            root_identity=r1,
            expected_previous_root=None,
            expected_generation=5,
        ),
        match="CAS",
        label="RVB-R14-04b wrong expected_generation on initial promotion",
    )
    p1 = store.stage_and_promote(
        binding=bind,
        source_closure_dir=b1,
        root_identity=r1,
        expected_previous_root=None,
        expected_generation=0,
    )
    _check(p1["generation"] == 1, "generation 1 expected")

    _check_raises(
        DurableEmpiricalClosureError,
        lambda: store.stage_and_promote(
            binding=bind,
            source_closure_dir=b2,
            root_identity=r2,
            expected_previous_root=r1,
            expected_generation=0,
        ),
        match="CAS",
        label="RVB-R14-04b stale expected_generation=0 on gen-1 pointer",
    )

    ptr_file = tmp_path / "cas_store/pointers/slot_cas.current.json"
    tampered = json.loads(ptr_file.read_text(encoding="utf-8"))
    tampered["root_identity"] = "c" * 64
    ptr_file.write_text(json.dumps(tampered), encoding="utf-8")
    _check_raises(
        DurableEmpiricalClosureUntrusted,
        lambda: store.evict_unreferenced(),
        label="RVB-R14-04b poisoned pointer allowed evict_unreferenced to delete active body",
    )
    _check((tmp_path / "cas_store/bodies" / r1).is_dir(), "active body r1 was unlawfully evicted!")


def test_rvb_r14_05a_t21_contradictory_valid_empty_with_positive_denominator_or_bool_denom_refused():
    """RVB-R14-05a (AV-06/T21): Contradictory VALID_EMPTY receipt with positive denominator or bool False denominator must fail closed."""
    rows = [
        {"id": "R1", "responses": {"G": 0, "Y": 1}},
        {"id": "R2", "responses": {"G": 1, "Y": 0}},
    ]
    src = native_q._build_source("RVB_T21_A", rows, question_namespace="NS_T21_A")
    qauth = native_q._query_authority("RVB_T21_A")
    dauth = disc_ex._d_auth("rvb-t21-a")
    all_p = native_q._branch_predicate(src, qauth, tag="all")
    yq = native_q._query(src, qauth, all_p, ("Y",), tag="y")
    g2_p = native_q._predicate(src, qauth, native_q._response_leaf(src, qauth, "G", 2), tag="g2")
    grammar = disc_ex._grammar(
        operation="I03-OP-rvb-t21-a",
        atoms=[disc_ex._atom("ALL", all_p, "BRANCH"), disc_ex._atom("G_2", g2_p, "RESPONSE")],
        templates=[disc_ex._qt("Y", yq)],
        rules=[
            disc_ex._rule(
                "r1",
                "RECURSIVE_SUBGROUP_FORK",
                "SINGLE_ATOM",
                atom_ids=("G_2",),
                baseline_atom_id="ALL",
                query_template_id="Y",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    disc_auth = disc_ex._discovery_authority(src, grammar, dauth, tag="rvb-t21-a")
    reg = native_q._registry(src, qauth, dauth)
    ho_res = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"],
        discovery_authority=disc_auth,
        authority_registry=reg,
        release_refs=(src["release_ref"],),
        predicate_catalog=(all_p, g2_p),
        query_template_catalog=(yq,),
    )
    orig_res = ho_res.discovery_result
    orig_rec = orig_res.receipts[0]

    # Forge contradictory support_uncertainty_state: fact_states claims ZERO_SUPPORT while raw_denominators are BOTH positive [10, 25]!
    bad_sup = {
        **dict(orig_rec.support_uncertainty_state),
        "fact_states": ["SUPPORTED", "ZERO_SUPPORT"],
        "raw_denominators": [10, 25],
    }
    sem_fields = {
        **dict(orig_rec.semantic_fields),
        "support_uncertainty_state": bad_sup,
    }
    bad_rec = DiscoveryResultReceipt(
        typed_state="VALID_EMPTY",
        authority_snapshot_refs=orig_rec.authority_snapshot_refs,
        dependency_refs=orig_rec.dependency_refs,
        producer_replay_locator_or_reference_root=orig_rec.producer_replay_locator_or_reference_root,
        **sem_fields,
    )
    bad_disc = replace(orig_res, receipts=(bad_rec,))
    _check_raises(
        S04I05ReceptionError,
        lambda: reconcile_i05_frontier_and_recursive_roles(
            discovery=bad_disc,
            discovery_authority=disc_auth,
        ),
        label="RVB-R14-05a contradictory VALID_EMPTY with positive denominator 25",
    )


def test_rvb_r14_05b_t21_omitted_parent_ancestry_census_refused():
    """RVB-R14-05b (AV-06/T21): Recursive child candidate with DiscoveryBranchReplayBinding ancestry cannot bypass parent check via omitted parent_handoffs_by_candidate."""
    rows = [
        {"id": "R0a", "responses": {"G": 0, "H": 1, "Y": 1}},
        {"id": "R0b", "responses": {"G": 0, "H": 0, "Y": 0}},
        {"id": "R1a", "responses": {"G": 1, "H": 0, "Y": 0}},
    ]
    src = native_q._build_source("RVB_T21_B", rows, question_namespace="NS_T21_B")
    qauth = native_q._query_authority("RVB_T21_B")
    dauth1 = disc_ex._d_auth("rvb-b1")
    dauth2 = disc_ex._d_auth("rvb-b2")
    all_p = native_q._branch_predicate(src, qauth, tag="all")
    yq = native_q._query(src, qauth, all_p, ("Y",), tag="y")
    g0_p = native_q._predicate(src, qauth, native_q._response_leaf(src, qauth, "G", 0), tag="g0")
    h1_p = native_q._predicate(src, qauth, native_q._response_leaf(src, qauth, "H", 1), tag="h1")

    g1 = disc_ex._grammar(
        operation="I03-OP-rvb-b1",
        atoms=[disc_ex._atom("ALL", all_p, "BRANCH"), disc_ex._atom("G_0", g0_p, "RESPONSE")],
        templates=[disc_ex._qt("Y", yq)],
        rules=[
            disc_ex._rule(
                "r1", "RECURSIVE_SUBGROUP_FORK", "SINGLE_ATOM",
                atom_ids=("G_0",), baseline_atom_id="ALL", query_template_id="Y",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    da1 = disc_ex._discovery_authority(src, g1, dauth1, tag="rvb-b1")
    reg = native_q._registry(src, qauth, dauth1, dauth2)
    res1 = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"], discovery_authority=da1, authority_registry=reg,
        release_refs=(src["release_ref"],), predicate_catalog=(all_p, g0_p), query_template_catalog=(yq,),
    )
    ho0 = res1.handoffs[0]

    parent_atom = recursive_parent_atom(ho0, "PARENT_G0")
    yq_child = native_q._query(src, qauth, ho0.winning_predicate, ("Y",), tag="yc")
    g2 = disc_ex._grammar(
        operation="I03-OP-rvb-b2",
        atoms=[parent_atom, disc_ex._atom("H1", h1_p, "RESPONSE")],
        templates=[disc_ex._qt("YC", yq_child)],
        rules=[
            disc_ex._rule(
                "r2", "RECURSIVE_SUBGROUP_FORK", "SINGLE_ATOM",
                atom_ids=("H1",), baseline_atom_id="PARENT_G0", query_template_id="YC",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    da2 = disc_ex._discovery_authority(src, g2, dauth2, tag="rvb-b2")
    res2 = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"], discovery_authority=da2, authority_registry=reg,
        release_refs=(src["release_ref"],), predicate_catalog=(ho0.winning_predicate, h1_p, all_p, g0_p),
        query_template_catalog=(yq_child,),
    )

    _check_raises(
        S04I05ReceptionError,
        lambda: reconcile_i05_frontier_and_recursive_roles(
            discovery=res2.discovery_result,
            discovery_authority=da2,
            recursive_handoffs=res2.handoffs,
            parent_handoffs_by_candidate={},
        ),
        match="PARENT_ANCESTRY",
        label="RVB-R14-05b recursive child bypassed parent ancestry verification when omitted from dict",
    )


def test_rvb_r14_06a_t22_noncompleted_consumer_root_pollution_and_tampered_checkpoint_hash_refused():
    """RVB-R14-06a (AV-07/T22): Non-COMPLETED fates must never carry consumer_root and tampered prior_checkpoint must fail hash check."""
    rel_ref = _mk_ref("C11LogicalRelease", "rvb-t22-rel")
    units = tuple(
        BatchUnitSpec(
            job_kind="QUERY",
            job_ref=_mk_ref("EmpiricalQuerySpec@1.0.0", f"q{i}"),
            release_refs=(rel_ref,),
            semantic_input_refs=(_mk_ref("EmpiricalPredicate@1.0.0", f"p{i}"),),
        )
        for i in range(2)
    )
    manifest = BatchManifest(units=units)
    u0 = manifest.units[0].unit_hash

    _check_raises(
        BatchIntegrityError,
        lambda: IssuedUnitAttemptRecord(
            unit_hash=u0,
            attempt_number=1,
            attempt_kind="NEW_WORK",
            fate="REFUSED",
            consumer_root="c" * 64,
            detail="refused must not publish consumer_root",
        ),
        label="RVB-R14-06a REFUSED unit carrying non-None consumer_root",
    )

    part1 = execute_checkpointed_batch_with_fate_accounting(
        manifest=manifest,
        expected_release_refs=(rel_ref,),
        unit_evaluator=lambda u, _att: ("COMPLETED", hashlib.sha256(u.unit_hash.encode("utf-8")).hexdigest(), "ok"),
        max_units_budget=1,
    )
    tampered_cp = copy.deepcopy(part1)
    tampered_cp["attempts"][0]["consumer_root"] = "f" * 64
    _check_raises(
        BatchIntegrityError,
        lambda: execute_checkpointed_batch_with_fate_accounting(
            manifest=manifest,
            expected_release_refs=(rel_ref,),
            unit_evaluator=lambda u, _att: ("COMPLETED", hashlib.sha256(u.unit_hash.encode("utf-8")).hexdigest(), "ok"),
            prior_checkpoint=tampered_cp,
        ),
        match="CHECKPOINT_HASH",
        label="RVB-R14-06a tampered prior_checkpoint accepted without checkpoint_hash verification",
    )


def test_rvb_r14_06b_t22_direct_reconcile_cross_release_and_nonbool_claim_complete_refused():
    """RVB-R14-06b (AV-07/T22): reconcile_batch_unit_fates called directly must reject cross-release expected_release_refs and non-bool claim_complete."""
    rel_a = _mk_ref("C11LogicalRelease", "rvb-t22-rel-a")
    rel_b = _mk_ref("C11LogicalRelease", "rvb-t22-rel-b")
    u = BatchUnitSpec(
        job_kind="QUERY",
        job_ref=_mk_ref("EmpiricalQuerySpec@1.0.0", "q0"),
        release_refs=(rel_a,),
        semantic_input_refs=(_mk_ref("EmpiricalPredicate@1.0.0", "p0"),),
    )
    manifest = BatchManifest(units=(u,))

    _check_raises(
        BatchIntegrityError,
        lambda: reconcile_batch_unit_fates(
            manifest=manifest,
            expected_release_refs=(rel_b,),
            attempts=(),
        ),
        label="RVB-R14-06b reconcile_batch_unit_fates accepted cross-release expected_release_refs",
    )
    _check_raises(
        BatchIntegrityError,
        lambda: reconcile_batch_unit_fates(
            manifest=manifest,
            expected_release_refs=(rel_a,),
            attempts=(),
            claim_complete="false",  # type: ignore[arg-type]
        ),
        label="RVB-R14-06b non-bool claim_complete='false' accepted",
    )


def test_rvb_r14_07a_t24_first_consumer_forwarding_not_administered_contradiction_and_blank_labels_refused():
    """RVB-R14-07a (AV-08/T24): derive_first_consumer_e0_incidence must export & forward all T24 kwargs, and NOT_ADMINISTERED with positive answers must refuse."""
    _check(
        "derive_first_consumer_e0_incidence" in fc_mod.__all__,
        "derive_first_consumer_e0_incidence missing from pre553_s04_first_consumer.__all__",
    )
    rows = [
        {"id": "R1", "responses": {"Q": 1}},
        {"id": "R2", "responses": {"Q": 99}},
    ]
    src = native_q._build_source("RVB_T24", rows, question_namespace="NS_RVB_T24")
    src["target_domains"] = {"Q": ("0", "1", "99")}
    qa = native_q._query_authority("RVB_T24")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pr, ("Q",), tag="q", asked_eligible_raw=True)
    ex = native_q._run(src, qa, pr, q)

    rec = derive_first_consumer_e0_incidence(
        query=q,
        execution=ex,
        declared_substantive_menu=["0", "1"],
        scope_grain="POOLED_WAVE",
        occurrence_id="OCC_BATTERY_2",
        multiple_mentions_cells=["99"],
    ).material()
    _check(
        rec["occurrence_id"] == "OCC_BATTERY_2"
        and rec["typed_nonanswer_cells"]["MULTIPLE_MENTIONS"] == 1,
        f"derive_first_consumer_e0_incidence failed to forward kwargs: {rec}",
    )

    _check_raises(
        S04KnowledgeError,
        lambda: derive_e0_f1_typed_incidence(
            query=q,
            execution=ex,
            declared_substantive_menu=["0", "1"],
            scope_grain="POOLED_WAVE",
            administration_status="NOT_ADMINISTERED",
            multiple_mentions_cells=["99"],
        ),
        match="NOT_ADMINISTERED",
        label="RVB-R14-07a NOT_ADMINISTERED accepted with positive recorded responses",
    )

    _check_raises(
        S04KnowledgeError,
        lambda: derive_e0_f1_typed_incidence(
            query=q,
            execution=ex,
            declared_substantive_menu=["0", "1"],
            scope_grain="POOLED_WAVE",
            strata_label="   ",
            multiple_mentions_cells=["99"],
        ),
        label="RVB-R14-07a whitespace-only strata_label accepted",
    )

    # INTEGRITY_FAILURE execution must NOT be laundered into actual_substantive_zeros_retained!
    src_bad = native_q._build_source("RVB_T24_IF", rows, question_namespace="NS_RVB_T24_IF")
    src_bad["target_domains"] = {"Q": ("0", "1")}
    qa_b = native_q._query_authority("RVB_T24_IF")
    pr_b = native_q._branch_predicate(src_bad, qa_b, tag="all")
    q_b = native_q._query(src_bad, qa_b, pr_b, ("Q",), tag="qb", asked_eligible_raw=True)
    ex_b = native_q._run(src_bad, qa_b, pr_b, q_b)
    _check(ex_b.facts[0].typed_state == "INTEGRITY_FAILURE", "expected INTEGRITY_FAILURE fixture")
    _check_raises(
        S04KnowledgeError,
        lambda: derive_e0_f1_typed_incidence(
            query=q_b,
            execution=ex_b,
            declared_substantive_menu=["0", "1"],
            scope_grain="POOLED_WAVE",
        ),
        label="RVB-R14-07a INTEGRITY_FAILURE execution laundered into observed zeros",
    )


def test_rvb_r14_07b_t25_sparse_vs_dense_zero_support_conditioning_slice_parity_and_flag_types():
    """RVB-R14-07b (AV-08/T25): Zero-support conditioning slices (<=16,384) must be preserved identically across dense and sparse workspaces."""
    rows = [
        {"id": "R1", "responses": {"A": 0, "B": 0, "D": 0}},
        {"id": "R2", "responses": {"A": 0, "B": 1, "D": 0}},
        {"id": "R3", "responses": {"A": 1, "B": 0, "D": 0}},
        {"id": "R4", "responses": {"A": 1, "B": 1, "D": 0}},
    ]
    src = native_q._build_source("RVB_T25_Z", rows, question_namespace="NS_RVB_T25_Z")
    src["target_domains"] = {"A": ("0", "1"), "B": ("0", "1"), "D": ("0", "1")}
    qa = native_q._query_authority("RVB_T25_Z")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q_dense = native_q._query(src, qa, pr, ("A", "B", "D"), tag="qd")
    q_sparse = _make_sparse_query(q_dense)

    s04_d = receive_s04_i03_research(query=q_dense, execution=native_q._run(src, qa, pr, q_dense))
    s04_s = receive_s04_i03_research(query=q_sparse, execution=native_q._run(src, qa, pr, q_sparse))
    ws_d = S04GeneralJointWorkspace(knowledge=s04_d, expected_knowledge_ref=s04_d.ref)
    ws_s = S04GeneralJointWorkspace(knowledge=s04_s, expected_knowledge_ref=s04_s.ref)

    f2_d = derive_bidirectional_f2_conditionals(ws_d, left_axes=(0, 1), right_axes=(2,), scope_grain="POOLED_WAVE").material()
    f2_s = derive_bidirectional_f2_conditionals(ws_s, left_axes=(0, 1), right_axes=(2,), scope_grain="POOLED_WAVE").material()

    fwd_d_slices = [(t["given_right_states"], t["conditional_denominator_n"]) for t in f2_d["forward_left_given_right"]]
    fwd_s_slices = [(t["given_right_states"], t["conditional_denominator_n"]) for t in f2_s["forward_left_given_right"]]
    _check(
        fwd_d_slices == [(['0'], 4), (['1'], 0)] and fwd_s_slices == fwd_d_slices,
        f"RVB-R14-07b sparse F2 silently dropped zero-support conditioning slice D='1': dense={fwd_d_slices}, sparse={fwd_s_slices}",
    )

    _check_raises(
        S04GeneralAlgebraError,
        lambda: derive_bidirectional_f2_conditionals(
            ws_d, left_axes=(0, 1), right_axes=(2,), claim_causal_direction=0  # type: ignore[arg-type]
        ),
        label="RVB-R14-07b non-bool claim_causal_direction=0 accepted",
    )


def test_rvb_r14_08_t26_grouped_weighted_sparse_materialization_and_malformed_descriptor_cells_refused():
    """RVB-R14-08 (AV-09/T26): Grouped GOVERNED_WEIGHTED sparse I03 must not KeyError/fallback, and out-of-domain/overlapping descriptor cells must refuse."""
    rows = [
        {"id": "R1", "responses": {"A": 0, "B": 1}},
        {"id": "R2", "responses": {"A": 1, "B": 0}},
    ]
    src = native_q._build_source(
        "RVB_T26_GW",
        rows,
        question_namespace="NS_RVB_T26_GW",
        weights={"R1": ("WEIGHT_VALID_AUTHORIZED", "2"), "R2": ("WEIGHT_VALID_AUTHORIZED", "3")},
    )
    qa = native_q._query_authority("RVB_T26_GW")
    pr = native_q._branch_predicate(src, qa, tag="all")
    qw_dense = native_q._query(src, qa, pr, ("A", "B"), measure="GOVERNED_WEIGHTED", tag="gwd")
    qw_sparse = _make_sparse_query(qw_dense)
    reg = native_q._registry(src, qa)

    with I03GroupedExecutionScope() as scope:
        res_g1 = execute_empirical_query(
            repository=src["repo"],
            query=qw_sparse,
            predicate=pr,
            authority_registry=reg,
            release_refs=(src["release_ref"],),
            group_scope=scope,
        )
        res_g2 = execute_empirical_query(
            repository=src["repo"],
            query=qw_sparse,
            predicate=pr,
            authority_registry=reg,
            release_refs=(src["release_ref"],),
            group_scope=scope,
        )
        s_rec = scope.receipt()

    _check(
        res_g1.facts[0].typed_state == "SUPPORTED"
        and res_g1.facts[0].ref == res_g2.facts[0].ref
        and s_rec["weighted_materializations"] == 2
        and s_rec["fallbacks"] == 0,
        f"RVB-R14-08 grouped weighted sparse query hit KeyError fallback: {s_rec}",
    )

    q_ood_excl = _make_sparse_query(
        native_q._query(src, qa, pr, ("A", "B"), tag="ood"),
        structural_impossibility_cells=[["999_OUT_OF_DOMAIN", "0"]],
    )
    res_ood = native_q._run(src, qa, pr, q_ood_excl)
    _check(
        res_ood.facts[0].typed_state == "INTEGRITY_FAILURE",
        f"RVB-R14-08 out-of-domain structural_impossibility_cells accepted as {res_ood.facts[0].typed_state}",
    )

    q_overlap = _make_sparse_query(
        native_q._query(src, qa, pr, ("A", "B"), tag="ovl"),
        structural_impossibility_cells=[["0", "0"]],
        suppressed_cells=[["0", "0"]],
    )
    res_ovl = native_q._run(src, qa, pr, q_overlap)
    _check(
        res_ovl.facts[0].typed_state == "INTEGRITY_FAILURE",
        f"RVB-R14-08 overlapping impossible+suppressed cell accepted as {res_ovl.facts[0].typed_state}",
    )


def test_rvb_r14_09a_t27_revoked_workspace_and_bool_spoofed_method_records_refused():
    """RVB-R14-09a (AV-09/T27): qualify_s04_statistical_evidence must check live workspace currency and refuse bool/invalid method parameters."""
    rows = [
        {"id": f"R{i}", "responses": {"X": i % 2, "Y": i % 2}}
        for i in range(1, 9)
    ]
    src = native_q._build_source("RVB_T27_REV", rows, question_namespace="NS_RVB_T27_REV")
    qa = native_q._query_authority("RVB_T27_REV")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pr, ("X", "Y"), tag="q2")
    s04 = receive_s04_i03_research(query=q, execution=native_q._run(src, qa, pr, q))

    live = {"ok": True}
    ws = S04GeneralJointWorkspace(
        knowledge=s04,
        expected_knowledge_ref=s04.ref,
        current_guard=lambda: live["ok"],
    )
    live["ok"] = False

    _check_raises(
        (DHIKRExplorationError, S04GeneralAlgebraError),
        lambda: qualify_s04_statistical_evidence(workspace=ws, target_axis=1, predictor_axes=(0,)),
        label="RVB-R14-09a revoked S04GeneralJointWorkspace bypassed currency check in T27",
    )

    live["ok"] = True
    unc_snap = _mk_allow_snapshot("RVB_T27_UNC", "UNCERTAINTY_METHOD")
    stop_snap = _mk_allow_snapshot("RVB_T27_STOP", "DISCOVERY_FRONTIER")
    reg = AuthorityRegistry((unc_snap, stop_snap))

    _check_raises(
        (DHIKRExplorationError, S04KnowledgeError),
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=1,
            predictor_axes=(0,),
            authority_registry=reg,
            stopping_method=AdaptiveStoppingMethodRecord(
                method_id="M_BOOL",
                authority_ref=stop_snap.authority_ref,
                min_branch_support_n=True,  # type: ignore[arg-type]
                min_information_gain_bits_milli=-10,
                max_tree_depth=True,  # type: ignore[arg-type]
            ),
        ),
        label="RVB-R14-09a bool/negative thresholds accepted in AdaptiveStoppingMethodRecord",
    )

    _check_raises(
        (DHIKRExplorationError, S04KnowledgeError),
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=1,
            predictor_axes=(0,),
            authority_registry=reg,
            mi_method=CommonRiskMIMethodRecord("M_MI", unc_snap.authority_ref),
            multiplicity_method=MultiplicityRankStabilityMethodRecord(
                method_id="M_MULT_BAD",
                authority_ref=unc_snap.authority_ref,
                family_size_m=2,
                alpha_rational=(150, 100),
            ),
        ),
        label="RVB-R14-09a alpha_rational > 1 accepted in MultiplicityRankStabilityMethodRecord",
    )


def test_rvb_r14_09b_t27_zero_support_mi_uncalibrated_multiplicity_and_predictive_gain_in_sample_reuse_refused():
    """RVB-R14-09b (AV-09/T27): Zero/small common-risk support MI, uncalibrated hypothesis family, and PREDICTIVE_GAIN without disjoint holdout must refuse."""
    rows = [
        {"id": f"R{i}", "responses": {"S": 0, "X1": i % 2, "X2": (i // 2) % 2, "Y": i % 2}}
        for i in range(1, 9)
    ]
    src = native_q._build_source("RVB_T27_BND", rows, question_namespace="NS_RVB_T27_BND")
    src["target_domains"] = {"S": ("0", "1"), "X1": ("0", "1"), "X2": ("0", "1"), "Y": ("0", "1")}
    qa = native_q._query_authority("RVB_T27_BND")
    pr = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pr, ("S", "X1", "X2", "Y"), tag="q4")
    s04 = receive_s04_i03_research(query=q, execution=native_q._run(src, qa, pr, q))
    ws = S04GeneralJointWorkspace(knowledge=s04, expected_knowledge_ref=s04.ref)

    unc_snap = _mk_allow_snapshot("RVB_T27_B_UNC", "UNCERTAINTY_METHOD")
    reg = AuthorityRegistry((unc_snap,))

    _check_raises(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(1, 2),
            fixed_context={0: "1"},
            authority_registry=reg,
            mi_method=CommonRiskMIMethodRecord("M_ZERO", unc_snap.authority_ref, "ASSOCIATION"),
        ),
        match="SUPPORT",
        label="RVB-R14-09b MI issued on 0 common-risk support",
    )

    _check_raises(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(1, 2),
            fixed_context={0: "0"},
            authority_registry=reg,
            mi_method=CommonRiskMIMethodRecord("M_PG_NONE", unc_snap.authority_ref, "PREDICTIVE_GAIN"),
            heldout_workspace=None,
        ),
        match="HOLDOUT",
        label="RVB-R14-09b PREDICTIVE_GAIN without heldout_workspace",
    )
    _check_raises(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(1, 2),
            fixed_context={0: "0"},
            authority_registry=reg,
            mi_method=CommonRiskMIMethodRecord("M_PG_SAME", unc_snap.authority_ref, "PREDICTIVE_GAIN"),
            heldout_workspace=ws,
        ),
        match="HOLDOUT",
        label="RVB-R14-09b PREDICTIVE_GAIN reusing identical in-sample workspace as holdout",
    )

    _check_raises(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(1, 2),
            fixed_context={0: "0"},
            authority_registry=reg,
            mi_method=CommonRiskMIMethodRecord("M_UNMULT", unc_snap.authority_ref, "ASSOCIATION"),
            declared_hypothesis_family_size=12,
            multiplicity_method=None,
        ),
        match="MULTIPLICITY",
        label="RVB-R14-09b declared_hypothesis_family_size=12 without multiplicity_method",
    )


def test_rvb_r14_10_plan_validator_rejects_duplicate_14_files_wrong_abi_and_wrong_weld_sha():
    """RVB-R14-10 (AV-10/Plan): validate.py proof() must reject duplicate fake 14-file lists and corrupted _abi() / weld SHA-256 pins."""
    pdir = _plan_dir()
    plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in plan["tasks"]}
    cov = plan["coverage"]
    meta = plan["metadata"]

    spec = importlib.util.spec_from_file_location("plan_validate_mod", pdir / "validate.py")
    _check(spec is not None and spec.loader is not None, "failed to load validate.py spec")
    old_argv = list(sys.argv)
    sys.argv = [str(pdir / "validate.py"), str(pdir)]
    try:
        vmod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vmod)
    finally:
        sys.argv = old_argv

    m_dup = copy.deepcopy(meta)
    m_dup["architectural_ownership_and_anti_duplication_rules"][1]["pinned_14_files"] = ["fake_dup.py"] * 14
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_dup),
        label="RVB-R14-10 validate.py accepted 14 duplicate fake filenames in Rule 2",
    )

    m_abi = copy.deepcopy(meta)
    m_abi["architectural_ownership_and_anti_duplication_rules"][1]["abi_sha256"] = "0" * 64
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_abi),
        label="RVB-R14-10 validate.py accepted corrupted Rule 2 abi_sha256",
    )

    m_weld = copy.deepcopy(meta)
    m_weld["architectural_ownership_and_anti_duplication_rules"][3]["frozen_weld_r13_sha256"] = "f" * 64
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_weld),
        label="RVB-R14-10 validate.py accepted corrupted Rule 4 frozen_weld_r13_sha256",
    )
