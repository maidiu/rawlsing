"""End-to-end PYAT-KLASSIK Universal Multi-Wave Court (PK-1 through PK-7).

Executes real multi-wave empirical data across TWO distinct survey families:
- SRC04 (Arab Barometer Wave 1, R157 Round 3 config + R2 EffectiveOD + HARMONIZER)
- SRC33 (World Values Survey Wave 1, R157 Round 3 config + R10 EffectiveOD + HARMONIZER)

Modularized into 4 pytest functions sharing a module-scoped multi-wave fixture:
1. PK-1 & PK-2: BoundWaveEstate R157/C11 preflight/reopen, O/D + HARMONIZER zero-CRISJ
   axis compilation, GD07-B23-01 held-field fail-closed blocking (q207/q217/q612),
   GD07-B23-02 cryptographic slot-pin tamper detection, and DK / REFUSAL conservation.
2. PK-3 & SC-07: Multi-field F1-F4 (4-way joint, 2-way joint, unary, conditional on DK/substantive)
   + I05 PAIR_RESPONSE_COTRAVEL discovery execution across SRC04 & SRC33, verified 100%
   cell-for-cell against an independent direct SQLite binary oracle (zero private cell counts emitted).
3. PK-3 & PK-6: MASTRA Study (learn, investigate), study_reentry full cold replay,
   mastra.formation.discover_breaks, S04DynamicResearchSession.from_retained_product,
   mastra.recipient.c6 contextual entrance, and live LOCAL_RESULT_SERVE revocation guard.
4. PK-4, PK-5 & PK-7: External structural context attachment (native_priority_readers),
   HARMONIZER cross-wave SRC04 <-> SRC33 P07 comparator + mastra.history.backfill,
   and unified PYAT_PRODUCTION_OPERATOR CLI subcommands (dependencies, wave-preflight).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
from typing import Any, Mapping

import pytest

from mastra import formation as mastra_formation
from mastra import recipient as mastra_recipient
from mastra.families import Held
from NATIVE_RETAINED_MASTRA_ADAPTER import recruit_scientific_study
from PYAT_CROSSWAVE_FIELD_HISTORY import (
    attach_external_structural_context,
    build_crosswave_p07_comparator,
    resolve_harmonizer_axis_links,
    run_crosswave_historical_backfill,
)
from PYAT_OD_HARMONIZER_COMPILER import (
    DiscoveryRuleSpec,
    QueryRecipeSpec,
    RedAdjudicationHoldError,
    StateMapAuthenticationError,
    compile_axis_spec_from_od,
    compile_qualified_axis,
    compile_universal_multifield_workload,
    load_harmonizer_memberships,
    parse_code_scalar,
    write_country_issuance_bundle,
)
from PYAT_PRODUCTION_OPERATOR import (
    WaveEstateSpec,
    WavePartitionExecutionSpec,
    execute_universal_wave_workload,
    main as operator_main,
    open_wave_estate,
)
from PYAT_WAVE_R157_ADAPTER import load_packet, make_pinned_result_use_resolver, open_country_product
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT
from rawlsing_next.pre553_country_numeric_carrier import _read_dictionary, _unpack
from rawlsing_next.pre553_durable_empirical_closure import _read_verified_manifest
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, exact_ref, semantic_hash
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicQuestion,
    S04DynamicResearchError,
    S04DynamicResearchSession,
    SOURCEFREE_ONLY_ASSERTION,
)
from rawlsing_next.pre553_saved_durable_delivery import SavedDeliveryError
import study_reentry

WORKSPACE = Path("/working_dir/c_dfa7dcc2e0f37213")
R3_ROOT = WORKSPACE / "round3_build"
DL_ROOT = WORKSPACE / "downloads"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _disk_reserve_for_path(p: Path) -> int:
    free_b = shutil.disk_usage(p).free
    return 8 * 1024**3 if free_b >= 9 * 1024**3 else 1 * 1024**3


def _write_bound_profile(
    out_dir: Path,
    *,
    source_id: str,
    partition_variable: str,
    carrier_dir: Path,
    receipt_index_path: Path,
    config_path: Path,
    od_path: Path,
    parent_path: Path,
) -> tuple[Path, str]:
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig, canonical_config_hash

    cfg_raw = config_path.read_bytes()
    cfg_obj = SourceConfig(json.loads(cfg_raw), path=config_path)
    profile_doc = {
        "schema": "GOLDDUST_BOUND_SOURCE_INPUTS@1",
        "source_id": source_id,
        "partition_variable": partition_variable,
        "carrier_directory": str(carrier_dir.resolve()),
        "receipt_index_path": str(receipt_index_path.resolve()),
        "receipt_index_sha256": _sha256_bytes(receipt_index_path.read_bytes()),
        "qualified_config_path": str(config_path.resolve()),
        "qualified_config_file_sha256": _sha256_bytes(cfg_raw),
        "qualified_config_canonical_sha256": canonical_config_hash(cfg_obj),
        "effective_od_path": str(od_path.resolve()),
        "effective_od_file_sha256": _sha256_bytes(od_path.read_bytes()),
        "effective_od_parent_path": str(parent_path.resolve()),
        "effective_od_parent_file_sha256": _sha256_bytes(parent_path.read_bytes()),
    }
    p = out_dir / f"{source_id}.bound_profile.json"
    raw = (json.dumps(profile_doc, sort_keys=True, indent=2) + "\n").encode("utf-8")
    p.write_bytes(raw)
    return p, _sha256_bytes(raw)


def _direct_sqlite_oracle_rows(sqlite_path: Path, var_names: tuple[str, ...]) -> list[dict[str, int | str | None]]:
    """Independent SC-07 direct SQLite binary decoder (zero C11/I03/S04 imports)."""
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        ord_by_lower = {
            name.lower(): ordinal
            for ordinal, name in con.execute("SELECT ordinal, name FROM vars")
        }
        ordinals = {vn: ord_by_lower[vn.lower()] for vn in var_names}
        rows_out: list[dict[str, int | str | None]] = []
        for block_id, n_rows, _ in con.execute("SELECT id, n, rows FROM blocks ORDER BY id"):
            col_vals: dict[str, list[int | str | None]] = {}
            for vn, ord_id in ordinals.items():
                width, dict_blob, codes_blob = con.execute(
                    "SELECT width, dict, codes FROM lanes WHERE block=? AND ordinal=?",
                    (block_id, ord_id),
                ).fetchone()
                tdict = _read_dictionary(dict_blob, typed=True)
                ids = tuple(range(n_rows)) if width == 0 else _unpack(codes_blob, width, n_rows)
                vals: list[int | str | None] = []
                for idx in ids:
                    raw_val, _, _, _ = tdict.decoded(idx)
                    vals.append(None if raw_val is None else parse_code_scalar(raw_val))
                col_vals[vn] = vals
            for i in range(n_rows):
                rows_out.append({vn: col_vals[vn][i] for vn in var_names})
        return rows_out
    finally:
        con.close()


def _fact_cell_counter(cold_product, query_ref: ExactRef) -> tuple[Counter, int]:
    """Extract (Counter of tuple(coords) -> raw_numerator_support, raw_denominator_support) from cold S04 read."""
    read = cold_product.read_s04(query_ref)
    fact = read.first_consumer.execution.facts[0]
    c: Counter = Counter()
    for row in fact.target_topology["complete_cell_semantic_projection"]:
        n = int(row["raw_numerator_support"])
        if n > 0:
            cell_v = row["cell"]
            if isinstance(cell_v, Mapping) and "components" in cell_v:
                coords = tuple(cell_v["components"])
            elif isinstance(cell_v, (list, tuple)):
                coords = tuple(cell_v)
            else:
                coords = (cell_v,)
            c[coords] = n
    denom = int(fact.raw_denominator_support)
    return c, denom


def _reopen_existing_closure(
    iss_dir: Path,
    prod_dir: Path,
    prep,
    rev_box: dict[str, bool],
) -> dict[str, Any] | None:
    pkt = iss_dir / "issued_packet.json"
    dec = iss_dir / "issued_decision.json"
    ru = iss_dir / "result_use_grant.json"
    cl_dirs = list((prod_dir / "closures").glob("closure-*")) if (prod_dir / "closures").is_dir() else []
    if not (pkt.is_file() and dec.is_file() and ru.is_file() and len(cl_dirs) == 1):
        return None
    ru_doc = json.loads(ru.read_bytes())
    wl, res, _ = load_packet(
        pkt,
        _sha256_bytes(pkt.read_bytes()),
        dec,
        _sha256_bytes(dec.read_bytes()),
        projection=prep.projection,
        physical_receipt=prep.physical_receipt,
        release_identity=prep.release_identity,
        host="USER_LOCAL_MAC",
        purpose="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
    )
    cl_dir = cl_dirs[0]
    _, _, _, _, root_id, _, _, _ = _read_verified_manifest(cl_dir, expected_root=None, allow_unpinned=True)
    ru_fn = make_pinned_result_use_resolver(ru, _sha256_bytes(ru.read_bytes()), is_revoked=lambda: rev_box["flag"])
    cold = open_country_product(
        cl_dir,
        expected_root=root_id,
        expected_release_ref=prep.release_identity.release_ref,
        country_receipt=prep.physical_receipt,
        workload=wl,
        resolver=res,
        host="USER_LOCAL_MAC",
        purpose="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
        allow_partial=False,
        original_delivery_current=ru_fn,
        recipe_binding=ru_doc["recipe_binding"],
    )
    return {"cold_product": cold, "closure_path": str(cl_dir), "root_identity": root_id}


@pytest.fixture(scope="module")
def multiwave_klassik_ctx(tmp_path_factory) -> dict[str, Any]:
    if not (R3_ROOT / "waves/SRC04/carriers_ro").is_dir():
        pytest.skip("real multi-wave carriers not staged")

    if R3_ROOT.is_dir():
        run_dir = R3_ROOT / "pytest_multiwave_scratch"
        run_dir.mkdir(parents=True, exist_ok=True)
    else:
        run_dir = tmp_path_factory.mktemp("multiwave_klassik")

    reserve_b = _disk_reserve_for_path(run_dir)

    src04_prof, src04_prof_sha = _write_bound_profile(
        run_dir,
        source_id="SRC04",
        partition_variable="country",
        carrier_dir=R3_ROOT / "waves/SRC04/carriers_ro",
        receipt_index_path=R3_ROOT / "waves/SRC04/physical-receipt-index-r1.json",
        config_path=R3_ROOT / "waves/SRC04/SRC04.r157_round3.config.json",
        od_path=R3_ROOT / "waves/SRC04/SRC04.received_od_post_dec15_r2.json",
        parent_path=R3_ROOT / "waves/SRC04/SRC04.parent_round3.json",
    )
    src33_prof, src33_prof_sha = _write_bound_profile(
        run_dir,
        source_id="SRC33",
        partition_variable="V2",
        carrier_dir=R3_ROOT / "waves/SRC33/carriers_ro",
        receipt_index_path=R3_ROOT / "waves/SRC33/retained-index.json",
        config_path=R3_ROOT / "waves/SRC33/SRC33.r157_round3.config.json",
        od_path=DL_ROOT / "SRC33.effective_od.selected_R10.json",
        parent_path=R3_ROOT / "waves/SRC33/SRC33.parent_round3.json",
    )

    estate04 = open_wave_estate(WaveEstateSpec(src04_prof, src04_prof_sha, disk_reserve_bytes=reserve_b))
    estate33 = open_wave_estate(WaveEstateSpec(src33_prof, src33_prof_sha, disk_reserve_bytes=reserve_b, verify_od_binding=False))

    src04_lroot = (
        (R3_ROOT / "waves/SRC04/src04_logical_cached")
        if (R3_ROOT / "waves/SRC04/src04_logical_cached").is_dir()
        else (run_dir / "src04_logical")
    )
    src04_proot = (
        (R3_ROOT / "waves/SRC04/src04_pins_cached")
        if (R3_ROOT / "waves/SRC04/src04_pins_cached").is_dir()
        else (run_dir / "src04_pins")
    )
    prep04 = estate04.prepare_or_reopen_partition(
        8,
        logical_root=src04_lroot,
        pin_root=src04_proot,
        verify_cold_reopen=False,
    )

    src33_lroot = (
        (R3_ROOT / "waves/SRC33/src33_logical_cached")
        if (R3_ROOT / "waves/SRC33/src33_logical_cached").is_dir()
        else (run_dir / "src33_logical")
    )
    src33_proot = (
        (R3_ROOT / "waves/SRC33/src33_pins_cached")
        if (R3_ROOT / "waves/SRC33/src33_pins_cached").is_dir()
        else (run_dir / "src33_pins")
    )
    prep33 = estate33.prepare_or_reopen_partition(
        752,
        logical_root=src33_lroot,
        pin_root=src33_proot,
        verify_cold_reopen=False,
    )

    h_index = load_harmonizer_memberships([
        DL_ROOT / "A1_HARMONIZER_12_WVS1_WVS4_POLITICAL_RELIGION_DELTA_R2.json",
        DL_ROOT / "HARMONIZER_A_PRIORITY_ARABBAR1_RESIDUAL_R2_20261214_DELTA.json",
    ])
    od04 = estate04.load_effective_od()
    od33 = estate33.load_effective_od()

    axes04_names = ("q101", "q102", "q103", "q2133")
    specs04 = [
        compile_axis_spec_from_od(
            source_id="SRC04",
            od_document=od04,
            projection=prep04.projection,
            field_name=fn,
            harmonizer_index=h_index,
        )
        for fn in axes04_names
    ]
    axes33_names = ("V64", "V119")
    specs33 = [
        compile_axis_spec_from_od(
            source_id="SRC33",
            od_document=od33,
            projection=prep33.projection,
            field_name=fn,
            harmonizer_index=h_index,
        )
        for fn in axes33_names
    ]

    def _mk_ref(kind: str, tag: str) -> ExactRef:
        h = semantic_hash({"kind": kind, "tag": tag})
        return ExactRef(kind, f"urn:rawlsing:pyat-klassik:{tag}:{h}", h)

    recipes04 = (
        QueryRecipeSpec("F3_4WAY_BASIS", ("q101", "q102", "q103", "q2133")),
        QueryRecipeSpec("F2_ECON_JOINT", ("q101", "q103")),
        QueryRecipeSpec("F1_Q101_UNARY", ("q101",)),
        QueryRecipeSpec("F1_Q103_UNARY", ("q103",)),
        QueryRecipeSpec("F4_Q103_GIVEN_Q101_GOOD", ("q103",), condition_axis="q101", condition_codes=(1, 2)),
        QueryRecipeSpec("F4_Q103_GIVEN_Q101_DK_OR_REF", ("q103",), condition_axis="q101", condition_codes=(98, 99)),
    )
    disc04 = (
        DiscoveryRuleSpec("COTRAVEL_Q101_GOOD_TO_Q103", condition_axis="q101", condition_codes=(1, 2), target_axis="q103"),
    )
    compiled04 = compile_universal_multifield_workload(
        source_id="SRC04",
        partition_key=prep04.partition_key,
        projection=prep04.projection,
        release_identity=prep04.release_identity,
        physical_receipt=prep04.physical_receipt,
        axis_specs=specs04,
        query_recipes=recipes04,
        discovery_rules=disc04,
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "src04-c8"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "src04-c8"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "src04-c8"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "src04-c8"),
    )

    recipes33 = (
        QueryRecipeSpec("F2_SAT_BOYCOTT", ("V64", "V119")),
        QueryRecipeSpec("F1_V64_UNARY", ("V64",)),
        QueryRecipeSpec("F1_V119_UNARY", ("V119",)),
        QueryRecipeSpec("F4_V119_GIVEN_HIGH_SAT", ("V119",), condition_axis="V64", condition_codes=(8, 9, 10)),
    )
    disc33 = (
        DiscoveryRuleSpec("COTRAVEL_V64_HIGH_TO_V119", condition_axis="V64", condition_codes=(8, 9, 10), target_axis="V119"),
    )
    compiled33 = compile_universal_multifield_workload(
        source_id="SRC33",
        partition_key=prep33.partition_key,
        projection=prep33.projection,
        release_identity=prep33.release_identity,
        physical_receipt=prep33.physical_receipt,
        axis_specs=specs33,
        query_recipes=recipes33,
        discovery_rules=disc33,
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "src33-752"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "src33-752"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "src33-752"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "src33-752"),
    )

    revoked04 = {"flag": False}
    revoked33 = {"flag": False}
    cached: dict[str, Any] = {}

    def get_res04():
        if "res04" not in cached:
            res = _reopen_existing_closure(run_dir / "src04_issuance", run_dir / "src04_products", prep04, revoked04)
            if res is None:
                bundle04 = write_country_issuance_bundle(
                    compiled04,
                    output_dir=run_dir / "src04_issuance",
                    physical_receipt=prep04.physical_receipt,
                    release_identity=prep04.release_identity,
                    product_root=run_dir / "src04_products",
                    recipe_id="SRC04_C8_MULTIFIELD_KLASSIK",
                )
                ru_fn04 = make_pinned_result_use_resolver(
                    bundle04["result_use_path"],
                    bundle04["result_use_sha256"],
                    is_revoked=lambda: revoked04["flag"],
                )
                res = execute_universal_wave_workload(WavePartitionExecutionSpec(
                    profile_path=src04_prof,
                    profile_sha256=src04_prof_sha,
                    partition_selector=8,
                    logical_root=src04_lroot,
                    pin_root=src04_proot,
                    packet_path=bundle04["packet_path"],
                    packet_sha256=bundle04["packet_sha256"],
                    decision_path=bundle04["decision_path"],
                    decision_sha256=bundle04["decision_sha256"],
                    product_root=run_dir / "src04_products",
                    recipe_binding=bundle04["recipe_binding"],
                    result_use_current=ru_fn04,
                    disk_reserve_bytes=reserve_b,
                    estate=estate04,
                    prepared=prep04,
                ))
            cached["res04"] = res
        return cached["res04"]

    def get_res33():
        if "res33" not in cached:
            res = _reopen_existing_closure(run_dir / "src33_issuance", run_dir / "src33_products", prep33, revoked33)
            if res is None:
                bundle33 = write_country_issuance_bundle(
                    compiled33,
                    output_dir=run_dir / "src33_issuance",
                    physical_receipt=prep33.physical_receipt,
                    release_identity=prep33.release_identity,
                    product_root=run_dir / "src33_products",
                    recipe_id="SRC33_752_MULTIFIELD_KLASSIK",
                )
                ru_fn33 = make_pinned_result_use_resolver(
                    bundle33["result_use_path"],
                    bundle33["result_use_sha256"],
                    is_revoked=lambda: revoked33["flag"],
                )
                res = execute_universal_wave_workload(WavePartitionExecutionSpec(
                    profile_path=src33_prof,
                    profile_sha256=src33_prof_sha,
                    partition_selector=752,
                    logical_root=src33_lroot,
                    pin_root=src33_proot,
                    packet_path=bundle33["packet_path"],
                    packet_sha256=bundle33["packet_sha256"],
                    decision_path=bundle33["decision_path"],
                    decision_sha256=bundle33["decision_sha256"],
                    product_root=run_dir / "src33_products",
                    recipe_binding=bundle33["recipe_binding"],
                    result_use_current=ru_fn33,
                    disk_reserve_bytes=reserve_b,
                    estate=estate33,
                    prepared=prep33,
                ))
            cached["res33"] = res
        return cached["res33"]

    return {
        "run_dir": run_dir,
        "reserve_b": reserve_b,
        "src04_prof": src04_prof,
        "src04_prof_sha": src04_prof_sha,
        "src33_prof": src33_prof,
        "src33_prof_sha": src33_prof_sha,
        "estate04": estate04,
        "estate33": estate33,
        "prep04": prep04,
        "prep33": prep33,
        "h_index": h_index,
        "od04": od04,
        "od33": od33,
        "axes04_names": axes04_names,
        "axes33_names": axes33_names,
        "specs04": specs04,
        "specs33": specs33,
        "compiled04": compiled04,
        "compiled33": compiled33,
        "get_res04": get_res04,
        "get_res33": get_res33,
        "revoked04": revoked04,
    }


def test_pk1_pk2_multiwave_estates_and_od_harmonizer_guards(multiwave_klassik_ctx, capsys):
    ctx = multiwave_klassik_ctx
    assert operator_main(["dependencies"]) == 0
    assert operator_main([
        "wave-preflight",
        "--profile-file", str(ctx["src04_prof"]),
        "--profile-sha256", ctx["src04_prof_sha"],
    ]) == 0
    _ = capsys.readouterr()

    assert len(ctx["estate04"].list_partitions()) == 7
    assert len(ctx["estate33"].list_partitions()) == 10
    assert ctx["prep04"].partition_scalar == 8
    assert ctx["prep33"].partition_scalar == 752

    # GD07-B23-01 negative control: held fields q207, q217, q612 fail closed
    for held_var in ("q207", "q217", "q612"):
        with pytest.raises(RedAdjudicationHoldError):
            compile_axis_spec_from_od(
                source_id="SRC04",
                od_document=ctx["od04"],
                projection=ctx["prep04"].projection,
                field_name=held_var,
                harmonizer_index=ctx["h_index"],
            )

    # DK (98) and REFUSAL (99) are preserved distinctly, never flattened
    q101_spec = ctx["specs04"][0]
    assert q101_spec.response_state_by_code["98"] == "DK"
    assert q101_spec.response_state_by_code["99"] == "REFUSAL"
    assert "98" in q101_spec.allowed_raw_codes and "99" in q101_spec.allowed_raw_codes

    dk_qual = compile_qualified_axis(q101_spec, contrast_mode="epistemic_nonresponse")
    assert canonical_json(98) in dk_qual.reading.positive and canonical_json(99) in dk_qual.reading.positive

    # GD07-B23-02 negative control: forging state_by_code fails cryptographic slot pin validation
    tampered = replace(
        q101_spec,
        response_state_by_code={**q101_spec.response_state_by_code, "98": "SUBSTANTIVE_RESPONSE"},
    )
    with pytest.raises(StateMapAuthenticationError):
        tampered.validate(ctx["prep04"].projection.cache_identity)

    # Confirm HARMONIZER membership bound onto WVS1 V64 & V119 without any CRISJ record
    assert any(m.node_id == "res_satisfaction" for m in ctx["specs33"][0].harmonizer_memberships)
    assert any(m.node_id == "pol_action_modality" for m in ctx["specs33"][1].harmonizer_memberships)


def test_pk3_sc07_multifield_execution_and_direct_sqlite_oracle(multiwave_klassik_ctx):
    ctx = multiwave_klassik_ctx
    cold04 = ctx["get_res04"]()["cold_product"]
    cold33 = ctx["get_res33"]()["cold_product"]
    assert cold04.complete and cold04._record.scope == "ORIGINAL_SOURCE_GRANTED"
    assert cold33.complete and cold33._record.scope == "ORIGINAL_SOURCE_GRANTED"

    # Independent SC-07 SQLite oracle cell-for-cell parity check on SRC04
    oracle_rows04 = _direct_sqlite_oracle_rows(ctx["prep04"].carrier_path, ctx["axes04_names"])
    assert len(oracle_rows04) == ctx["prep04"].physical_receipt.country_rows
    qmap04 = ctx["compiled04"]["queries_by_recipe"]

    expected_u101 = Counter((r["q101"],) for r in oracle_rows04 if r["q101"] is not None)
    got_u101, denom_u101 = _fact_cell_counter(cold04, qmap04["F1_Q101_UNARY"].ref)
    assert got_u101 == expected_u101 and denom_u101 == sum(expected_u101.values())

    expected_j2 = Counter(
        (r["q101"], r["q103"])
        for r in oracle_rows04
        if r["q101"] is not None and r["q103"] is not None
    )
    got_j2, denom_j2 = _fact_cell_counter(cold04, qmap04["F2_ECON_JOINT"].ref)
    assert got_j2 == expected_j2 and denom_j2 == sum(expected_j2.values())

    expected_j4 = Counter(
        (r["q101"], r["q102"], r["q103"], r["q2133"])
        for r in oracle_rows04
        if all(r[k] is not None for k in ctx["axes04_names"])
    )
    got_j4, denom_j4 = _fact_cell_counter(cold04, qmap04["F3_4WAY_BASIS"].ref)
    assert got_j4 == expected_j4 and denom_j4 == sum(expected_j4.values())

    expected_cond = Counter(
        (r["q103"],)
        for r in oracle_rows04
        if r["q101"] in (1, 2) and r["q103"] is not None
    )
    got_cond, denom_cond = _fact_cell_counter(cold04, qmap04["F4_Q103_GIVEN_Q101_GOOD"].ref)
    assert got_cond == expected_cond and denom_cond == sum(expected_cond.values())

    expected_dk_cond = Counter(
        (r["q103"],)
        for r in oracle_rows04
        if r["q101"] in (98, 99) and r["q103"] is not None
    )
    got_dk_cond, denom_dk_cond = _fact_cell_counter(cold04, qmap04["F4_Q103_GIVEN_Q101_DK_OR_REF"].ref)
    assert got_dk_cond == expected_dk_cond and denom_dk_cond == sum(expected_dk_cond.values())

    # Independent SC-07 SQLite oracle cell-for-cell parity check on SRC33 (including ORDINAL_CONTEXT_SINGLE V119)
    oracle_rows33 = _direct_sqlite_oracle_rows(ctx["prep33"].carrier_path, ctx["axes33_names"])
    assert len(oracle_rows33) == ctx["prep33"].physical_receipt.country_rows
    qmap33 = ctx["compiled33"]["queries_by_recipe"]

    expected33_j2 = Counter(
        (r["V64"], r["V119"])
        for r in oracle_rows33
        if r["V64"] is not None and r["V119"] is not None
    )
    got33_j2, denom33_j2 = _fact_cell_counter(cold33, qmap33["F2_SAT_BOYCOTT"].ref)
    assert got33_j2 == expected33_j2 and denom33_j2 == sum(expected33_j2.values())


def test_pk3_pk6_study_reentry_breaks_dynamic_s04_c6_and_revocation(multiwave_klassik_ctx):
    ctx = multiwave_klassik_ctx
    cold04 = ctx["get_res04"]()["cold_product"]
    qmap04 = ctx["compiled04"]["queries_by_recipe"]

    quals04 = tuple(compile_qualified_axis(s) for s in ctx["specs04"])
    recruited04 = recruit_scientific_study(
        cold04,
        qmap04["F3_4WAY_BASIS"].ref,
        quals04,
        positions=("q101", "q102"),
    )

    init_header = study_reentry.start(recruited04.study)
    panel04 = recruited04.study.learn(("q101", "q102", "q103", "q2133"))
    step_learn = study_reentry.learn_step(panel04)

    itinerary_json = study_reentry.recipe(recruited04.study, init_header, (step_learn,))
    itinerary_pin = semantic_hash(json.loads(itinerary_json))

    resumed = study_reentry.resume(
        cold04,
        recruited04.basis_query_ref,
        recruited04.study.refs,
        recruited04.study.meanings,
        recruited04.study.positions,
        products={},
        receipt=itinerary_json,
        expected_hash=itinerary_pin,
    )
    assert ("q101", "q102", "q103", "q2133") in resumed.study.panels

    breaks04 = mastra_formation.discover_breaks(
        recruited04.study, panel04.axes, tolerance=F(1, 20), budget=1, extent_budget=1
    )
    assert breaks04 is not None

    with S04DynamicResearchSession.from_retained_product(
        product=cold04,
        sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
    ) as dyn_sess:
        q_spec = qmap04["F2_ECON_JOINT"]
        dyn_ans = dyn_sess.ask(S04DynamicQuestion(
            query_ref=q_spec.ref,
            predicate_ref=exact_ref(q_spec.condition_predicate_ref),
            conditioner_index=0,
        ))
        assert dyn_ans.original.knowledge is not None
        assert dyn_sess.stats()["inquiry_source_mode"] == "RETAINED_ORIGINAL_LOCAL_SERVE_ONLY__NO_NEW_I03"

    # Live LOCAL_RESULT_SERVE revocation blocks cold S04, study_reentry, and dynamic session
    ctx["revoked04"]["flag"] = True
    try:
        with pytest.raises(SavedDeliveryError):
            cold04.read_s04(qmap04["F1_Q101_UNARY"].ref)
        with pytest.raises((Held, SavedDeliveryError)):
            study_reentry.start(recruited04.study)
        with pytest.raises((S04DynamicResearchError, SavedDeliveryError)):
            with S04DynamicResearchSession.from_retained_product(
                product=cold04,
                sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
            ):
                pass
    finally:
        ctx["revoked04"]["flag"] = False


def test_pk6_study_investigate_and_c6_contextual_entrance(multiwave_klassik_ctx):
    ctx = multiwave_klassik_ctx
    cold04 = ctx["get_res04"]()["cold_product"]
    qmap04 = ctx["compiled04"]["queries_by_recipe"]

    quals04 = tuple(compile_qualified_axis(s) for s in ctx["specs04"])
    recruited04 = recruit_scientific_study(
        cold04,
        qmap04["F3_4WAY_BASIS"].ref,
        quals04,
        positions=("q101", "q102"),
    )
    panel04 = recruited04.study.learn(("q101", "q102", "q103", "q2133"))
    q_inq = recruited04.study._question(("q103", "q2133"), (panel04.receipt.ref,), F(1, 10))
    finding04 = recruited04.study.investigate(q_inq, require_observed=True)
    assert finding04.disposition in {"FRACTURE", "RETAIN", "NEGATE"}

    oracle_rows04 = _direct_sqlite_oracle_rows(ctx["prep04"].carrier_path, ctx["axes04_names"])
    expected_j4 = Counter(
        (r["q101"], r["q102"], r["q103"], r["q2133"])
        for r in oracle_rows04
        if all(r[k] is not None for k in ctx["axes04_names"])
    )
    top_pos_pair = max(expected_j4.items(), key=lambda kv: kv[1])[0][:2]
    c6_packet = mastra_recipient.c6(
        recruited04.study,
        finding04,
        top_pos_pair,
        entrance=ENTRY_PARENT,
        seed=7,
        slot="ab1_c8_econ_clinic_slot",
        min_disclosure_cell_n=2,
    )
    mat = c6_packet.material()
    assert mat["entrance"] == ENTRY_PARENT
    assert mat["world_or_actor_issuer"] is None and mat["actor_state_transition"] is None


def test_pk4_pk5_external_structural_context_and_crosswave_history(multiwave_klassik_ctx):
    ctx = multiwave_klassik_ctx
    cold04 = ctx["get_res04"]()["cold_product"]
    cold33 = ctx["get_res33"]()["cold_product"]
    qmap04 = ctx["compiled04"]["queries_by_recipe"]
    qmap33 = ctx["compiled33"]["queries_by_recipe"]

    quals04 = tuple(compile_qualified_axis(s) for s in ctx["specs04"])
    quals33 = tuple(compile_qualified_axis(s) for s in ctx["specs33"])

    recruited04 = recruit_scientific_study(
        cold04,
        qmap04["F3_4WAY_BASIS"].ref,
        quals04,
        positions=("q101", "q102"),
    )
    recruited33 = recruit_scientific_study(
        cold33,
        qmap33["F2_SAT_BOYCOTT"].ref,
        quals33,
        positions=("V64",),
    )

    struct_ctx = attach_external_structural_context(
        recruited04,
        country_iso3="LBN",
        year=2006,
        preloaded_structural_indicators={"wbl_source": "WBL1-0-1971-2024"},
    )
    assert struct_ctx["schema"] == "PYAT_STRUCTURAL_FIELD_CONTEXT_BINDING@1"

    links = resolve_harmonizer_axis_links(
        ctx["specs04"],
        ctx["specs33"],
        explicit_pairs=(
            ("material_appraisal", "q103", "V64", "Household financial/economic appraisal across AB1 q103 and WVS1 V64"),
            ("civic_repertoire", "q2133", "V119", "Institutional/civic practice contrast across AB1 q2133 and WVS1 V119"),
        ),
    )
    p07_cmp = build_crosswave_p07_comparator(
        recruited04,
        recruited33,
        position_link=links[0],
        repertoire_link=links[1],
    )
    cmp_receipt = p07_cmp()
    assert cmp_receipt["state"] == "COMPARED_DESCRIPTIVE_ENDPOINTS_NO_LINKAGE"
    assert len(cmp_receipt["movement"]["positions"]) == 3

    hist_out = run_crosswave_historical_backfill(
        recruited04,
        recruited33,
        position_link=links[0],
        repertoire_link=links[1],
        premise="Comparative endpoint sensitivity between ArabBar1 C8 and WVS1 752",
    )
    assert hist_out["grade"] == "HYPOTHETICAL_PATH_FAMILY"
    assert hist_out["comparison"]["receipt_hash"] == cmp_receipt["receipt_hash"]
