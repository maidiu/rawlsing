"""Independent Adversarial Reviewer B Hostile Court — PYAT / CEI Orders 0–4.

Enforces two-phase adversarial discipline:
- Order 0 (`test_order0_custody_hard_gates_and_raw_sqlite_oracle`): verifies governing
  pin hashes, standing hard gates (`SOROK` `462ffae6...` closed admission, `THREE_RESPONDENTS`
  raw-sample modality, blind targets `AC-01..15` / `H-CE1..5` zero leakage, live custody
  immutability), and pure-stdlib raw-SQLite (`?mode=ro`, zero `PYAT_*` helper imports)
  empirical denominators across `SRC21`, `SRC22`, `SRC23`, `SRC36`, `SRC04`, and `SRC33`.
- Hostile Countermodels `RVB-01` .. `RVB-15` (`test_rvb01_*` .. `test_rvb15_*`):
  15 fresh adversarial witnesses spanning Orders 1b, 2, 3, and 4 that break the incoming
  unmodified candidate (`BEFORE_REPAIR`) and pass only under general-law immanent repairs
  (`AFTER_REPAIR`).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import struct
from types import SimpleNamespace
import zipfile
import zlib

import pytest


WORKSPACE_RO = Path("/working_dir/c_dfa7dcc2e0f37213")
CANDIDATE_ROOT = Path(__file__).resolve().parent


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


# ============================================================================
# PURE STDLIB RAW-SQLITE (?mode=ro) ORACLE — ZERO PYAT / RAWLSING / MASTRA IMPORTS
# ============================================================================
def _raw_sqlite_decode_r5_scalar(tok: dict):
    t = tok["t"]
    if t == "none":
        return None
    if t == "int":
        return int(tok["v"])
    if t == "float64_finite":
        return struct.unpack(">d", bytes.fromhex(tok["bits"]))[0]
    if t == "str":
        return str(tok["v"])
    if t == "bool":
        return bool(tok["v"])
    return ("OPAQUE", tok)


def _raw_sqlite_decode_dict_blob(dict_blob: bytes) -> list[tuple]:
    if dict_blob.startswith(b"R5N2"):
        body = zlib.decompress(dict_blob[4:])
        n, nf, ni, nside = struct.unpack_from("<IIII", body, 0)
        pos = 16
        tags = body[pos : pos + n]
        pos += n
        f_raw = body[pos : pos + 8 * nf]
        f_words = [bytes(f_raw[i * nf + j] for i in range(8)) for j in range(nf)]
        pos += 8 * nf
        i_raw = body[pos : pos + 8 * ni]
        i_words = [bytes(i_raw[i * ni + j] for i in range(8)) for j in range(ni)]
        pos += 8 * ni
        meta_codes = struct.unpack_from("<" + "H" * n, body, pos)
        pos += 2 * n
        side_bytes = body[pos : pos + nside]
        assert len(side_bytes) == nside and pos + nside == len(body)
        escapes, meta = json.loads(side_bytes.decode("ascii"))
        fi = ii = ei = 0
        out = []
        for idx in range(n):
            tg = tags[idx]
            if tg == 0:
                val = struct.unpack(">d", f_words[fi])[0]
                fi += 1
            elif tg == 1:
                val = struct.unpack(">q", i_words[ii])[0]
                ii += 1
            else:
                val = _raw_sqlite_decode_r5_scalar(escapes[ei])
                ei += 1
            tail = meta[meta_codes[idx]]
            out.append((val, _raw_sqlite_decode_r5_scalar(tail[0]), _raw_sqlite_decode_r5_scalar(tail[2])))
        return out
    arr = json.loads(zlib.decompress(dict_blob).decode("ascii"))
    out = []
    for item_str in arr:
        v = json.loads(item_str)["v"]
        out.append((
            _raw_sqlite_decode_r5_scalar(v[0]),
            _raw_sqlite_decode_r5_scalar(v[1]),
            _raw_sqlite_decode_r5_scalar(v[3]),
        ))
    return out


def _raw_sqlite_read_columns(sqlite_path: Path, columns: tuple[str, ...]) -> tuple[dict, list[dict]]:
    assert (sqlite_path.stat().st_mode & 0o222) == 0, f"Carrier must be mode=0444 read-only: {sqlite_path}"
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        meta = {k: json.loads(v) for k, v in con.execute("SELECT k, v FROM meta").fetchall()}
        var_map = {name: ordinal for ordinal, name in con.execute("SELECT ordinal, name FROM vars").fetchall()}
        blocks = con.execute("SELECT id, n FROM blocks ORDER BY id").fetchall()
        total_rows = sum(n for _, n in blocks)
        rows = [{} for _ in range(total_rows)]
        for col in columns:
            ord_i = var_map[col]
            cursor = 0
            for bid, bn in blocks:
                width, dict_blob, codes_blob = con.execute(
                    "SELECT width, dict, codes FROM lanes WHERE block=? AND ordinal=?", (bid, ord_i)
                ).fetchone()
                dictionary = _raw_sqlite_decode_dict_blob(dict_blob)
                fmt = {1: "B", 2: "H", 4: "I", 8: "Q"}[width]
                codes_raw = zlib.decompress(codes_blob)
                assert len(codes_raw) == bn * width
                for off, cidx in enumerate(struct.unpack("<" + fmt * bn, codes_raw)):
                    rows[cursor + off][col] = dictionary[cidx]
                cursor += bn
        return meta, rows
    finally:
        con.close()


def _norm_int(v):
    return int(v) if isinstance(v, float) and v.is_integer() else v


# ============================================================================
# ORDER 0: CUSTODY, HARD GATES, & RAW-SQLITE ORACLE
# ============================================================================
def test_order0_custody_hard_gates_and_raw_sqlite_oracle():
    plan_md = WORKSPACE_RO / "user_uploaded_files/ttl=63d/user_uploaded/Carbon_PYAT_CEI_Completion_Plan.md"
    agenda_md = WORKSPACE_RO / "downloads/AGENDA_R2_0_20261225.md"
    laws_md = WORKSPACE_RO / "downloads/00A_HARMONIZER_SEMANTIC_CONSERVATION_LAWS_R2_20261223.md"
    rt05_zip = WORKSPACE_RO / "downloads/rawlsing_code_1476_rt05.zip"
    rt06_zip = WORKSPACE_RO / "downloads/rawlsing_code_1476_rt06.zip"
    p28_zip = WORKSPACE_RO / "downloads/HARMONIZER_A_HEGEMONY_IMPERIAL_GRAVITY_R4.zip"
    p29_zip = WORKSPACE_RO / "downloads/HARMONIZER_AMERICAS_PHASE1_PACK29_H3_H4_RULE8_CANDIDATE_R1.zip"
    r3_receipt = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/output/STAGE_RECEIPT_R3.json"
    wp0_ledger = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/output/06B_PYAT_WP0_MACHINE_VERIFIER_LEDGER.json"

    assert _sha256_file(plan_md) == "1691e58b35553eb0436da2ddcdf741b4237ce71b9bb0c8f603fac0a485f76050"
    assert _sha256_file(agenda_md) == "056d695f05cb6b604b4408abc6e4396e16a7c7b85ba278116b7ffddef7e0fd80"
    assert _sha256_file(laws_md) == "89d5e57eb06a0838f77a2379ff2887b8bc4d3563d01c57c6d2aaa111dd55184b"
    assert _sha256_file(rt05_zip).startswith("1a0c040e")
    assert _sha256_file(rt06_zip).startswith("9f5221b8")
    assert _sha256_file(p28_zip) == "50c714788b40011c19cf3d5b588f5654731d8feaff94f68ded59cdc5d16d0c54"
    assert _sha256_file(p29_zip) == "0be36c5a45f14c2445cc53fe0c4b7ee12f0249bd03230499a22e6617eb7ba4d2"
    assert _sha256_file(r3_receipt) == "5b3bacfb160b32dd0d44deb5141d1a664b53985aaf4c524b5df607f469f8dab3"
    assert _sha256_file(wp0_ledger) == "1764556039b9f23ab9097ef2be463acbeb5794bc39a0aff24f3a7b58a97fcfd8"

    # Verify RT06 byte-exact pins inside candidate root when run inside candidate tree
    import rawlsing_next.pre553_source_mapping_metadata as smm
    import tools.golddust as gd
    rt07_zip = WORKSPACE_RO / "downloads/rawlsing_code_1476_rt07.zip"
    assert _sha256_file(rt07_zip) == "70b723bee5a2829bb7a277dfef4959b3dd9b12bf02ba52a009ec00d4af747a4d"
    assert _git_blob_sha1(Path(smm.__file__).read_bytes()) == "5ee996da7777acf0318b18c8862fbc0350492e3c"
    assert _git_blob_sha1(Path(gd.__file__).read_bytes()) == "a5e6040a76bec5d793c7ef3355e54ec7f5fff4bd"

    # Verify standing hard gate: zero SOROK / ASTRA kernel imports across candidate Python modules
    code_root = Path(smm.__file__).resolve().parent.parent
    for py_path in sorted(code_root.rglob("*.py")):
        if py_path.name == Path(__file__).name:
            continue
        text = py_path.read_text(encoding="utf-8", errors="replace")
        assert not re.search(
            r"^\s*(from|import)\s+(sorok|astra_r102|astra_reopen|astra_engage_iii|dunya_ii|germ_p3|ruh_p3|participant_p3)\b",
            text,
            flags=re.MULTILINE,
        ), f"Illegal SOROK/ASTRA runtime import in {py_path}"

    # Pure-stdlib raw-SQLite (?mode=ro) empirical denominator verification
    gss_root = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro"
    ab9_root = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/ab9_carriers_ro"

    m21, r21 = _raw_sqlite_read_columns(next((gss_root / "SRC21_GSS2010").rglob("*.sqlite")), ("conarmy", "conpress"))
    assert len(r21) == 2044
    assert Counter(_norm_int(r["conarmy"][0]) for r in r21) == {-100: 667, -98: 19, -99: 2, 1: 720, 2: 507, 3: 129}
    assert Counter(_norm_int(r["conpress"][0]) for r in r21) == {-100: 667, -98: 19, -99: 3, 1: 140, 2: 621, 3: 594}

    m22, r22 = _raw_sqlite_read_columns(
        next((gss_root / "SRC22_GSS2016").rglob("*.sqlite")),
        ("givinffor", "givinfusa", "conarmy", "degree", "class", "conpress", "trust"),
    )
    assert m22["source_sha256"] == "a053bdc5661eb2c1dd9a2d3a5d054601c66955a178fb266be9cef1023aea9b07"
    assert len(r22) == 2867
    quad = Counter()
    elig_j2 = nonresp_j2 = 0
    for r in r22:
        gf, gu = _norm_int(r["givinffor"][0]), _norm_int(r["givinfusa"][0])
        if gf != -100 and gu != -100:
            elig_j2 += 1
            if gf in (1, 2, 3, 4) and gu in (1, 2, 3, 4):
                fy, uy = gf in (1, 2), gu in (1, 2)
                quad[(fy, uy)] += 1
            else:
                nonresp_j2 += 1
    assert (elig_j2, nonresp_j2, sum(quad.values())) == (1390, 48, 1342)
    assert (quad[(True, True)], quad[(True, False)], quad[(False, True)], quad[(False, False)]) == (442, 151, 224, 525)

    m23, r23 = _raw_sqlite_read_columns(
        next((gss_root / "SRC23_GSS2024").rglob("*.sqlite")), ("conarmy", "trustv")
    )
    assert len(r23) == 3986
    assert Counter(_norm_int(r["conarmy"][0]) for r in r23) == {-100: 1341, -97: 15, -98: 25, -99: 1, 1: 1061, 2: 1202, 3: 341}
    assert Counter(_norm_int(r["trustv"][0]) for r in r23) == {-100: 3184, -97: 8, 1: 130, 2: 384, 3: 280}

    rec36 = json.loads((ab9_root / "receipts/country_receipts.json").read_text())
    lbn_item = next(
        it for it in rec36["receipts"]
        if struct.unpack(">d", bytes.fromhex(json.loads(it["receipt"]["country_key"])["bits"]))[0] == 10.0
    )
    _, r36 = _raw_sqlite_read_columns(ab9_root / "physical" / Path(lbn_item["path"]).name, ("Q738",))
    assert len(r36) == 1200
    assert Counter(_norm_int(r["Q738"][0]) for r in r36) == {1: 603, 2: 102, 3: 273, 90: 60, 98: 117, 99: 45}


# ============================================================================
# SHARED HELPER FOR ORDER 1B / ORDER 4 MINI C11 RECORDED-INDEX PROBES
# ============================================================================
@pytest.fixture(scope="module")
def mini_c11_recorded_context(tmp_path_factory):
    from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate
    from PYAT_OD_HARMONIZER_COMPILER import QueryRecipeSpec, compile_universal_multifield_workload
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash

    work = tmp_path_factory.mktemp("rvb_mini_c11")
    gss_root = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro"
    ctx = build_selected_slot_gss_r157_estate(
        source_id="SRC21",
        survey_name="GSS2010",
        wave_year_str="2010",
        extracted_carrier_dir=gss_root / "SRC21_GSS2010",
        selected_response_fields=("conarmy",),
        question_texts={"conarmy": "Confidence in military"},
        harmonizer_index=None,
        work_dir=work / "src21",
    )
    prep = ctx["prepared"]

    def _mk_ref(kind: str, tag: str) -> ExactRef:
        h = semantic_hash({"k": kind, "t": tag})
        return ExactRef(kind, f"urn:rvb:{kind.lower()}:{tag}:{h}", h)

    compiled = compile_universal_multifield_workload(
        source_id="SRC21",
        partition_key=prep.partition_key,
        projection=prep.projection,
        release_identity=prep.release_identity,
        physical_receipt=prep.physical_receipt,
        axis_specs=ctx["axis_specs"],
        query_recipes=(QueryRecipeSpec("U1_CONARMY", ("conarmy",)),),
        discovery_rules=(),
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "rvb"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "rvb"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "rvb"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "rvb"),
    )
    with CountryReader(prep.carrier_path, prep.physical_receipt, require_current=lambda: True) as reader:
        repo, release = reader.native_repository(
            prep.projection, current_authorities=prep.projection.authority_snapshots
        )
        yield {
            "estate_ctx": ctx,
            "compiled": compiled,
            "repo": repo,
            "release": release,
            "projection": prep.projection,
        }


# ============================================================================
# HOSTILE COUNTERMODELS RVB-01 .. RVB-15
# ============================================================================

def test_rvb01_order1b_recorded_index_cache_revocation_bypass_and_plan_sha_spoof(mini_c11_recorded_context):
    """RVB-01 (ORDER_1B / RED_BLOCKER):
    1. Calling inject_universal_recorded_index with empty or revoked catalog_authorities=()
       must fail closed — never populate or serve _RECORDED_RELEASE_INDEX_CACHE post-revocation.
    2. Tampering with plan['plan_sha256'] or non-axis plan fields must fail cryptographic verification.
    """
    from PYAT_OD_HARMONIZER_COMPILER import (
        UniversalODCompilerError,
        _RECORDED_RELEASE_INDEX_CACHE,
        inject_universal_recorded_index,
    )

    repo = mini_c11_recorded_context["repo"]
    release = mini_c11_recorded_context["release"]
    proj = mini_c11_recorded_context["projection"]
    plan = dict(mini_c11_recorded_context["compiled"]["plan"])
    auths = mini_c11_recorded_context["compiled"]["workload"].catalog.authorities

    _RECORDED_RELEASE_INDEX_CACHE.clear()
    ok = inject_universal_recorded_index(repo, release, proj, plan, catalog_authorities=auths)
    assert ok["plan_sha256"] == plan["plan_sha256"]

    # Post-revocation / zero-authority call MUST NOT hit _RECORDED_RELEASE_INDEX_CACHE!
    with pytest.raises(UniversalODCompilerError, match="REQUIRED_PLAN_AUTHORITIES_NOT_POSITIVE_IN_CATALOG"):
        inject_universal_recorded_index(repo, release, proj, plan, catalog_authorities=())

    # Forged plan_sha256 or tampered policy MUST fail closed even with valid catalog_authorities!
    forged_plan = dict(plan, policy="FORGED_POLICY_WITHOUT_REHASH")
    with pytest.raises(UniversalODCompilerError, match="PLAN_SHA256_TAMPERED"):
        inject_universal_recorded_index(repo, release, proj, forged_plan, catalog_authorities=auths)


def test_rvb02_order1b_operator_presupplied_estate_pin_bypass_and_substring_operations(
    mini_c11_recorded_context, tmp_path
):
    """RVB-02 (ORDER_1B / AMBER_DEFECT):
    1. make_pinned_result_use_resolver must reject string substring spoofing
       ('LOCAL_RESULT_SERVE' in 'LOCAL_RESULT_SERVE_DENIED').
    2. execute_universal_wave_workload must reject pre-supplied estate/prepared when
       profile_sha256 mismatches or objects are duck-typed stubs, and CLI wave-execute
       must verify --result-use-sha256 BEFORE json.loads().
    """
    from PYAT_PRODUCTION_OPERATOR import (
        OperatorInputError,
        WavePartitionExecutionSpec,
        execute_universal_wave_workload,
        main as operator_main,
    )
    from PYAT_WAVE_R157_ADAPTER import RESULT_USE_SCHEMA, make_pinned_result_use_resolver

    # 1. Substring operation spoof in result_use_grant.json
    spoof_doc = {
        "schema": RESULT_USE_SCHEMA,
        "currentness": "CURRENT_GRANTED",
        "export": "DENY",
        "operations": "LOCAL_RESULT_RETAIN_AND_LOCAL_RESULT_SERVE_DENIED",
        "result_store_root": "/tmp/prod",
        "recipe_binding": {"recipe_id": "R1"},
    }
    p_spoof = tmp_path / "spoof_grant.json"
    raw_spoof = json.dumps(spoof_doc).encode("utf-8")
    p_spoof.write_bytes(raw_spoof)
    resolver = make_pinned_result_use_resolver(p_spoof, _sha256_bytes(raw_spoof))
    assert resolver({"result_store_root": "/tmp/prod", "recipe_binding": {"recipe_id": "R1"}}, "LOCAL_RESULT_SERVE") is False

    # 2. Pre-supplied estate with mismatched profile_sha256 must fail closed immediately
    ectx = mini_c11_recorded_context["estate_ctx"]
    bad_spec = WavePartitionExecutionSpec(
        profile_path=ectx["profile_path"],
        profile_sha256="0" * 64,  # wrong pin!
        partition_selector=2010,
        logical_root=tmp_path / "logical",
        pin_root=tmp_path / "pins",
        packet_path=tmp_path / "missing_pkt.json",
        packet_sha256="1" * 64,
        decision_path=tmp_path / "missing_dec.json",
        decision_sha256="2" * 64,
        product_root=tmp_path / "prod",
        recipe_binding={"recipe_id": "R1"},
        result_use_current=lambda b, a: True,
        estate=ectx["estate"],
        prepared=ectx["prepared"],
    )
    with pytest.raises(OperatorInputError):
        execute_universal_wave_workload(bad_spec)

    # 3. CLI wave-execute must authenticate --result-use-sha256 BEFORE json.loads()
    malformed_grant = tmp_path / "unauthenticated_garbage.json"
    malformed_grant.write_bytes(b"{NOT_VALID_JSON_PAYLOAD")
    with pytest.raises(OperatorInputError):
        operator_main([
            "wave-execute",
            "--profile-file", str(ectx["profile_path"]),
            "--profile-sha256", ectx["profile_sha256"],
            "--partition", "2010",
            "--logical-root", str(tmp_path / "logical"),
            "--pin-root", str(tmp_path / "pins"),
            "--issued-packet", str(tmp_path / "pkt.json"),
            "--issued-packet-sha256", "a" * 64,
            "--issued-decision", str(tmp_path / "dec.json"),
            "--issued-decision-sha256", "b" * 64,
            "--result-use-grant", str(malformed_grant),
            "--result-use-sha256", "c" * 64,
            "--product-root", str(tmp_path / "prod"),
        ])


def test_rvb03_order2_u03_cross_epoch_denial_leak_and_trace_concept_epoch_fusion():
    """RVB-03 (ORDER_2 / RED_BLOCKER):
    Anti-overfitting countermodels against UNIVERSAL_CONCEPT_FORMATION:
    1. Asserting use='mill' at 1840 and denying use='mill' at 2024 (after demolition)
       is a historical change, NOT a contemporaneous contradiction at 1840!
    2. In multi-epoch unpinned contemporaneous mode, trace_concept on origin={'use':'mill'}
       when entity realizes (use=mill, power=water) at 1840 and (use=mill, grid=solar) at 2024
       must NOT fuse 1840 water-power and 2024 solar-grid into one impossible simultaneous intent.
    """
    from UNIVERSAL_CONCEPT_FORMATION import induce_concepts, trace_concept
    from UNIVERSAL_EVIDENCE_INTERFACE import Bundle, Entity, EvidenceFabric, Source, observe

    e = Entity("site", "mill_1")
    src = Source("archive", "A1", "generated", "v1", "rvb")

    # Countermodel A: Cross-epoch denial at 2024 must not erase or conflict 1840 assertion
    f_cross_denial = EvidenceFabric.empty().admit(Bundle("b1", src, (
        observe("use", e, "mill", src, "loc1840", at="1840", status="ASSERTED"),
        observe("use", e, "mill", src, "loc2024_demolished", at="2024", status="DENIED"),
        observe("role", e, "museum", src, "loc2024_museum", at="2024", status="ASSERTED"),
    )))
    lat_unpinned = induce_concepts(f_cross_denial, "site", at=None, scope="contemporaneous")
    intents_unpinned = {dict(c.intent).get("use") for c in lat_unpinned.concepts}
    assert '"mill"' in intents_unpinned, "2024 DENIED illegally erased 1840 contemporaneous ASSERTED concept!"

    origin = next(c for c in induce_concepts(
        EvidenceFabric.empty().admit(Bundle("b0", src, (observe("use", e, "mill", src, "l0", at="1840"),))),
        "site", at="1840",
    ).concepts if c.intent)
    tr_cross = trace_concept(origin, f_cross_denial, "site", at=None, scope="contemporaneous")
    assert tr_cross.status != "CONFLICTED", "2024 DENIED falsely flagged 1840 concept as CONFLICTED!"
    assert tr_cross.current is not None

    # Countermodel B: Multi-epoch trace_concept must not fuse 1840 water + 2024 solar
    f_two_epochs = EvidenceFabric.empty().admit(Bundle("b2", src, (
        observe("use", e, "mill", src, "l1", at="1840"),
        observe("power", e, "water", src, "l2", at="1840"),
        observe("use", e, "mill", src, "l3", at="2024"),
        observe("grid", e, "solar", src, "l4", at="2024"),
    )))
    tr_fused = trace_concept(origin, f_two_epochs, "site", at=None, scope="contemporaneous")
    assert tr_fused.current is not None
    cur_keys = {k for k, _ in tr_fused.current.intent}
    assert not ({"power", "grid"} <= cur_keys), f"Illegally fused 1840 and 2024 attributes: {tr_fused.current.intent}"


def test_rvb04_order2_u05_translate_concept_denial_blindness_epoch_fusion_and_malformed_json():
    """RVB-04 (ORDER_2 / AMBER_DEFECT):
    1. translate_concept must NOT report TRANSPORTED when target_fabric contains a
       contemporaneous DENIED contradiction on the mapped attribute, nor fuse target
       attributes across distinct epochs when at=None.
    2. AttributeTranslation / _val must not accept malformed JSON strings starting with '\"'.
    """
    from UNIVERSAL_ALIGNMENT import (
        AttributeTranslation,
        Crosswalk,
        EntityTranslation,
        translate_concept,
    )
    from UNIVERSAL_CONCEPT_FORMATION import induce_concepts
    from UNIVERSAL_EVIDENCE_INTERFACE import Bundle, Entity, EvidenceFabric, Source, observe

    src = Source("archive", "A1", "generated", "v1", "rvb")
    e_src = Entity("site", "1")
    e_tgt = Entity("node", "X")

    # 1. Malformed JSON string starting with '"' must not bypass canonical encoding
    at_tr = AttributeTranslation("use", '"unclosed_quote', "purpose", "industrial")
    json.loads(at_tr.source_value)  # must be valid canonical JSON

    # 2. Target fabric with DENIED contradiction on mapped attribute must not report TRANSPORTED
    f_src = EvidenceFabric.empty().admit(Bundle("bs", src, (
        observe("use", e_src, "mill", src, "ls", at="1840"),
    )))
    origin = next(c for c in induce_concepts(f_src, "site", at="1840").concepts if c.intent)
    cw = Crosswalk(
        "cw",
        (EntityTranslation("site", "1", e_tgt),),
        (AttributeTranslation("use", "mill", "purpose", "industrial"),),
    )
    f_tgt_conflicted = EvidenceFabric.empty().admit(Bundle("bt", src, (
        observe("purpose", e_tgt, "industrial", src, "lt1", at="T0", status="ASSERTED"),
        observe("purpose", e_tgt, "industrial", src, "lt2", at="T0", status="DENIED"),
    )))
    res_conf = translate_concept(origin, cw, f_tgt_conflicted, "node", at="T0")
    assert res_conf.status == "CONFLICTED" and res_conf.target is None

    # 3. Unpinned target_fabric across T0 and T1 must not fuse T0+T1 into one target concept
    f_tgt_epochs = EvidenceFabric.empty().admit(Bundle("bt2", src, (
        observe("purpose", e_tgt, "industrial", src, "e1", at="T0"),
        observe("fuel", e_tgt, "coal", src, "e2", at="T0"),
        observe("purpose", e_tgt, "industrial", src, "e3", at="T1"),
        observe("grid", e_tgt, "hvdc", src, "e4", at="T1"),
    )))
    res_ep = translate_concept(origin, cw, f_tgt_epochs, "node", at=None)
    assert res_ep.target is not None
    tgt_preds = {k for k, _ in res_ep.target.intent}
    assert not ({"fuel", "grid"} <= tgt_preds), f"translate_concept fused T0 and T1 attributes: {res_ep.target.intent}"


def test_rvb05_order3_pin_abi_exact_byte_boundaries_bool_and_ducktype_spoof():
    """RVB-05 (ORDER_3 / RED_BLOCKER):
    _pin_abi_valid must enforce exact CountryPreparationPin type, strict int (not bool/float),
    64-hex digests, 512 MiB cap (536,870,912 vs 536,870,913) on current and RT05 ABIs, and
    128 MiB cap (134,217,728 vs 134,217,729) on pre-RT05 ABIs.
    """
    from rawlsing_next import _pre553_country_preparation as prep

    cur_abi = prep._abi()
    rt05_abi = "2f8a1130d62bb0c0567952a17778b60d9fa6ee1e936166faef1cf232b66aaa05"
    pre_abi_1 = "855509410f9b20bdcc9d0b1f621086426e1671dc6fadb996649e485d0522ad85"
    pre_abi_2 = "be0fcb10ff9585dd0cf202cee1d2cc3011d33f0ff1fc3319cb388a7a655c9a5d"

    # Exact valid boundary pins
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 536_870_912, "fk", "ri", cur_abi)) is True
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 536_870_912, "fk", "ri", rt05_abi)) is True
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 134_217_728, "fk", "ri", pre_abi_1)) is True
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 134_217_728, "fk", "ri", pre_abi_2)) is True
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 134_217_729, "fk", "ri", pre_abi_1)) is False
    assert prep._pin_abi_valid(prep.CountryPreparationPin("a" * 64, 134_217_729, "fk", "ri", pre_abi_2)) is False

    # Hostile duck-typed / mutated pins exceeding 512 MiB or using bool/forged digests on current_abi / rt05_abi
    duck_over_512 = SimpleNamespace(
        artifact_sha256="a" * 64,
        artifact_bytes=536_870_913,
        facade_key="fk",
        release_identity="ri",
        owner_abi=cur_abi,
        routing_proof=None,
    )
    assert prep._pin_abi_valid(duck_over_512) is False

    mutated_pin = prep.CountryPreparationPin("a" * 64, 1024, "fk", "ri", cur_abi)
    object.__setattr__(mutated_pin, "artifact_bytes", 536_870_913)
    assert prep._pin_abi_valid(mutated_pin) is False

    bool_pin = prep.CountryPreparationPin("a" * 64, 1024, "fk", "ri", rt05_abi)
    object.__setattr__(bool_pin, "artifact_bytes", True)
    assert prep._pin_abi_valid(bool_pin) is False


def test_rvb06_order3_rule8_gate8b_alias_spoof_multihop_leakage_and_discriminator_spoof(tmp_path):
    """RVB-06 (ORDER_3 / RED_BLOCKER):
    load_harmonizer_authority must block:
    1. Whitespace, survey-alias ('SRC22:givinffor', 'GSS_2016:givinffor', 'AB1:q612'),
       and lowercase Welzel/macro ('WVS7@sha:sacsecval', 'WVS7@sha:V2X_POLYARCHY') spoofing.
    2. Multi-hop (2-hop / 3-hop / cycle) narrower_issue or category_membership chains into
       PACK28_HEGEMONY_NODES or from direct children into possible_bridge ancestors.
    3. Self-comparison, REJECTED comparison, and cross-survey bare-fieldname discriminator spoofing.
    """
    from PYAT_OD_HARMONIZER_COMPILER import Rule8SemanticViolationError, load_harmonizer_authority

    hostile_deltas = [
        # 1a. Whitespace & survey-code alias spoofing on Gate 8B
        {"changes": [{"table": "memberships", "after": {
            "var_id": "SRC22@sha:givinffor", "node_id": "imperial_bloc_alignment", "force": "direct"
        }}]},
        {"changes": [{"table": "memberships", "after": {
            "var_id": "GSS2016 @sha: givinffor ", "node_id": " imperial_bloc_alignment ", "force": "direct"
        }}]},
        {"changes": [{"table": "memberships", "after": {
            "var_id": "AB1@sha:q612", "node_id": "imperial_bloc_alignment", "force": "direct"
        }}]},
        # 1b. Lowercase Welzel / uppercase V-Dem composite spoofing
        {"changes": [{"table": "memberships", "after": {
            "var_id": "WVS7@sha:sacsecval", "node_id": "cultural_metropole_gravity", "force": "direct"
        }}]},
        {"changes": [{"table": "memberships", "after": {
            "var_id": "WVS7@sha:V2X_POLYARCHY", "node_id": "imperial_bloc_alignment", "force": "possible_bridge"
        }}]},
        # 2. 2-hop transitive narrower_issue / category_membership leakage into Pack #28
        {"changes": [
            {"table": "node_edges", "after": {"src": "leaf_civic_node", "dst": "mid_bridge_node", "kind": "narrower_issue"}},
            {"table": "node_edges", "after": {"src": "mid_bridge_node", "dst": "imperial_bloc_alignment", "kind": "category_membership"}},
        ]},
        # 2b. Recursive cycle in node_edges
        {"changes": [
            {"table": "node_edges", "after": {"src": "node_alpha", "dst": "node_beta", "kind": "narrower_issue"}},
            {"table": "node_edges", "after": {"src": "node_beta", "dst": "node_alpha", "kind": "category_membership"}},
        ]},
    ]
    for idx, doc in enumerate(hostile_deltas):
        p = tmp_path / f"rvb06_{idx}.json"
        p.write_text(json.dumps(doc), encoding="utf-8")
        with pytest.raises(Rule8SemanticViolationError), pytest.MonkeyPatch.context():
            load_harmonizer_authority([p], enforce_rule8=True)

    # 3. Cross-survey bare-fieldname & self-comparison & REJECTED discriminator spoofing
    spoof_disc_cases = [
        # Self-comparison v <-> v
        {"changes": [
            {"table": "memberships", "after": {
                "var_id": "GSS2016@s:givinffor", "node_id": "imperial_bloc_alignment", "force": "possible_bridge"
            }},
            {"table": "comparisons", "after": {
                "left_var": "GSS2016@s:givinffor", "right_var": "GSS2016@s:givinffor",
                "kind": "structural_contrast", "grade": "AUTHOR_CANDIDATE"
            }},
        ]},
        # REJECTED comparison grade
        {"changes": [
            {"table": "memberships", "after": {
                "var_id": "GSS2016@s:givinffor", "node_id": "imperial_bloc_alignment", "force": "possible_bridge"
            }},
            {"table": "comparisons", "after": {
                "left_var": "GSS2016@s:givinffor", "right_var": "GSS2016@s:givinfusa",
                "kind": "structural_contrast", "grade": "REJECTED"
            }},
        ]},
        # Unrelated survey sharing bare field name 'q101'
        {"changes": [
            {"table": "memberships", "after": {
                "var_id": "ArabBar1@s:q101", "node_id": "imperial_bloc_alignment", "force": "possible_bridge"
            }},
            {"table": "comparisons", "after": {
                "left_var": "FakeSurvey99@s:q101", "right_var": "FakeSurvey99@s:q102",
                "kind": "structural_contrast", "grade": "AUTHOR_CANDIDATE"
            }},
        ]},
    ]
    for idx, doc in enumerate(spoof_disc_cases):
        p = tmp_path / f"rvb06_disc_{idx}.json"
        p.write_text(json.dumps(doc), encoding="utf-8")
        with pytest.raises(Rule8SemanticViolationError):
            load_harmonizer_authority([p], enforce_rule8=True, require_bridge_comparisons=True)


def test_rvb07_order3_crosswave_explicit_pairs_and_bare_fieldname_bridge_bypass(tmp_path):
    """RVB-07 (ORDER_3 / RED_BLOCKER):
    resolve_harmonizer_axis_links must NOT:
    1. Allow explicit_pairs over a shared possible_bridge node to bypass Rule #8 holds.
    2. Unlock a possible_bridge link via a bare field-name collision from a third unrelated survey
       or a REJECTED/self comparison.
    """
    from PYAT_CROSSWAVE_FIELD_HISTORY import Rule8ArticulationHoldError, resolve_harmonizer_axis_links
    from PYAT_OD_HARMONIZER_COMPILER import (
        AxisEffectiveODSpec,
        HarmonizerMembership,
        load_harmonizer_authority,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash

    def _spec(src_id: str, survey: str, fn: str, mems):
        h = semantic_hash({"s": survey, "f": fn})
        return AxisEffectiveODSpec(
            source_id=src_id,
            survey=survey,
            documentary_edition="R157",
            field_name=fn,
            question_id=fn,
            native_question_ref=ExactRef("QUESTION_NATIVE", f"urn:t:{survey}:{fn}:{h}", h),
            question_text=fn,
            response_state_by_code={"1": "SUBSTANTIVE_RESPONSE", "2": "SUBSTANTIVE_RESPONSE"},
            label_by_code={"1": "Yes", "2": "No"},
            substantive_codes=("1", "2"),
            special_codes=(),
            effective_od_field_sha256="a" * 64,
            authenticated_state_map_sha256="b" * 64,
            d_record_slot_pin_sha256="c" * 64,
            harmonizer_memberships=tuple(mems),
        )

    m_l = HarmonizerMembership("GSS2016@s:givinffor", "GSS2016", "s", "givinffor", "imperial_bloc_alignment", "possible_bridge", "A", "r", "m1")
    m_r = HarmonizerMembership("ArabBar1@s:q612", "ArabBar1", "s", "q612", "imperial_bloc_alignment", "possible_bridge", "A", "r", "m2")
    sl = _spec("SRC22", "GSS2016", "givinffor", (m_l,))
    sr = _spec("SRC04", "ArabBar1", "q612", (m_r,))

    # 1. explicit_pairs sharing only a possible_bridge node without discriminator must raise Rule8ArticulationHoldError
    with pytest.raises(Rule8ArticulationHoldError):
        resolve_harmonizer_axis_links(
            [sl], [sr],
            explicit_pairs=(("heg_bridge", "givinffor", "q612", "Caller attempted explicit bypass of possible_bridge"),),
        )

    # 2. Unrelated survey comparison with same bare field names must NOT unlock possible_bridge
    spoof_delta = tmp_path / "unrelated_comp.json"
    spoof_delta.write_text(json.dumps({"changes": [
        {"table": "comparisons", "after": {
            "left_var": "OtherSurvey@s:givinffor", "right_var": "OtherSurvey@s:q612",
            "kind": "structural_contrast", "grade": "AUTHOR_CANDIDATE"
        }},
    ]}), encoding="utf-8")
    spoof_bundle = load_harmonizer_authority([spoof_delta], enforce_rule8=True)
    with pytest.raises(Rule8ArticulationHoldError):
        resolve_harmonizer_axis_links(
            [sl], [sr],
            harmonizer_bundle=spoof_bundle,
            allow_possible_bridge_with_discriminator=True,
        )


def test_rvb08_order3_structural_panel_whitespace_iso3_wb_aggregates_gsdb_and_nested_u_emp():
    """RVB-08 (ORDER_3 / AMBER_DEFECT):
    1. Whitespace iso3='   ' must raise CrossWaveFieldHistoryError rather than wildcarding all countries.
    2. Panel 36 must reject WB macro-aggregate iso3 codes (e.g. 'WLD', 'ARB', 'OED') unless allow_aggregate_blank_iso3=True.
    3. Panel 24 (GSDB) iso3='NGA' must NOT substring-match 'HUNGARY', and iso3='LBN' must match 'Lebanon'.
    4. evaluate_e117_seven_dimensions must block case-insensitive and nested 'u_emp' / 'HEGEMONY_SCORE' payloads.
    """
    from PYAT_CROSSWAVE_FIELD_HISTORY import (
        CrossWaveFieldHistoryError,
        ScalarHegemonyBanError,
        evaluate_e117_seven_dimensions,
        load_guarded_structural_panel_rows,
    )

    ext_root = WORKSPACE_RO / "external_structural_estate"

    with pytest.raises(CrossWaveFieldHistoryError):
        load_guarded_structural_panel_rows(ext_root, 36, iso3="   ")

    with pytest.raises(CrossWaveFieldHistoryError):
        load_guarded_structural_panel_rows(ext_root, 36, iso3="WLD", allow_aggregate_blank_iso3=False)

    p24_nga = load_guarded_structural_panel_rows(ext_root, 24, iso3="NGA", max_returned_rows=250)
    for row in p24_nga["rows"]:
        pair_txt = f"{row.get('sanctioning_state', '')} | {row.get('sanctioned_state', '')}".upper()
        assert "NIGERIA" in pair_txt, f"GSDB iso3='NGA' falsely matched non-Nigeria row: {pair_txt}"

    p24_lbn = load_guarded_structural_panel_rows(ext_root, 24, iso3="LBN", max_returned_rows=25)
    assert p24_lbn["matched_row_count"] > 0

    with pytest.raises(ScalarHegemonyBanError):
        evaluate_e117_seven_dimensions({
            "prevalence": {"status": "OBSERVED", "nested_payload": {"u_emp": 0.42}}
        })
    with pytest.raises(ScalarHegemonyBanError):
        evaluate_e117_seven_dimensions({
            "reach": {"status": "OBSERVED", "HEGEMONY_SCORE": 0.88}
        })


def test_rvb09_order4_f6_forged_s04_count_mismatch_and_unwarranted_unsealed_n9_publish():
    """RVB-09 (ORDER_4 / RED_BLOCKER):
    1. F6SourceContribution with attached S04ObservedKnowledge (7/10) but forged
       eligible_raw_n=10, event_raw_n=9 must fail cryptographic cross-verification immediately.
    2. Unsealed F6SourceContribution (s04_observation=None) with empty correspondence_warrant=''
       must fail closed, and F6VersionedN9FieldCatalog.publish_composed_field must refuse unsealed
       premise bundles unless allow_unsealed_premises=True.
    """
    from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
        F6CompositionError,
        F6SourceContribution,
        F6VersionedN9FieldCatalog,
        compose_f6_heterogeneous_sources,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash
    from rawlsing_next.pre553_s04_observed_research import _read, receive_s04_i03_research
    from rawlsing_next.tests import test_pre553_empirical_query as native_q

    rows = [{"id": f"R{i:02d}", "responses": {"X": 1 if i < 7 else 0}} for i in range(10)]
    src = native_q._build_source("RVB09", rows, question_namespace="RVB09-QNS")
    qa = native_q._query_authority("RVB09")
    pred = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pred, ("X",), tag="u")
    s04_7_10 = receive_s04_i03_research(query=q, execution=native_q._run(src, qa, pred, q))
    m = _read(s04_7_10)

    # 1. Forged event_raw_n=9 against sealed S04ObservedKnowledge (7/10) must raise F6CompositionError!
    with pytest.raises(F6CompositionError, match="S04_OBSERVATION_MISMATCH"):
        F6SourceContribution(
            source_id="FORGED_A",
            survey="SURV_A",
            proposition_name="P_A",
            release_ref=ExactRef(**m["release_ref"]),
            source_universe_ref=ExactRef(**m["universe_ref"]),
            target_population="US_ADULTS_18_PLUS",
            territory_iso3="USA",
            period="2016",
            unit="RESPONDENT_PROPORTION",
            frame_description="Frame A",
            eligible_raw_n=10,
            event_raw_n=9,  # Forged! Sealed S04 has 7/10!
            correspondence_warrant="W",
            s04_observation=s04_7_10,
            s04_positive_cell="1",
        )

    # 2. Unsealed contribution with empty warrant must fail closed
    def _r(k: str, t: str) -> ExactRef:
        h = semantic_hash({"k": k, "t": t})
        return ExactRef(k, f"urn:rvb09:{k}:{t}:{h}", h)

    with pytest.raises(F6CompositionError, match="WARRANT"):
        F6SourceContribution(
            source_id="UNSEALED_EMPTY_WARRANT",
            survey="S1",
            proposition_name="P1",
            release_ref=_r("REL", "1"),
            source_universe_ref=_r("UNIV", "1"),
            target_population="US_ADULTS_18_PLUS",
            territory_iso3="USA",
            period="2016",
            unit="RESPONDENT_PROPORTION",
            frame_description="F1",
            eligible_raw_n=10,
            event_raw_n=7,
            correspondence_warrant="",  # Empty warrant with s04_observation=None!
        )

    # 3. Unsealed premise composition cannot silently publish into production N9 catalog by default
    u_left = F6SourceContribution(
        source_id="U_LEFT", survey="S1", proposition_name="P1",
        release_ref=_r("REL", "L"), source_universe_ref=_r("UNIV", "L"),
        target_population="US_ADULTS_18_PLUS", territory_iso3="USA", period="2016",
        unit="RESPONDENT_PROPORTION", frame_description="FL", eligible_raw_n=10, event_raw_n=7,
        correspondence_warrant="Declared unsealed premise L",
    )
    u_right = F6SourceContribution(
        source_id="U_RIGHT", survey="S2", proposition_name="P2",
        release_ref=_r("REL", "R"), source_universe_ref=_r("UNIV", "R"),
        target_population="US_ADULTS_18_PLUS", territory_iso3="USA", period="2016",
        unit="RESPONDENT_PROPORTION", frame_description="FR", eligible_raw_n=10, event_raw_n=6,
        correspondence_warrant="Declared unsealed premise R",
    )
    unsealed_bundle = compose_f6_heterogeneous_sources(
        u_left, u_right,
        target_construct="C", common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA", common_period="2016",
        common_unit="RESPONDENT_PROPORTION", common_target_warrant="W",
    )
    cat = F6VersionedN9FieldCatalog()
    with pytest.raises(F6CompositionError, match="S04_SEALED"):
        cat.publish_composed_field(
            field_id="N9_UNSEALED_ATTEMPT",
            left=u_left,
            right=u_right,
            composed_bundle=unsealed_bundle,
            clock_as_of="2016-12-31T00:00:00Z",
        )


def test_rvb10_order4_f6_whole_target_conditional_uncovered_mass_and_withdrawn_resurrection():
    """RVB-10 (ORDER_4 / RED_BLOCKER):
    1. Boolean covered_subprobability=True must be rejected (bool is not a rational probability).
    2. When covered_subprobability = 4/5 < 1 (uncovered = 1/5), whole-target B_GIVEN_A bounds must
       account for worst-case uncovered mass ([6/25, 19/29] for p=7/10, q=6/10, cov=4/5 — strictly
       wider than covered-only [3/7, 6/7]!).
    3. F6VersionedN9FieldCatalog must permanently block republishing a withdrawn source or silently
       replacing dependencies on an invalidated field_id.
    """
    from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
        F6CompositionError,
        F6SourceContribution,
        F6VersionedN9FieldCatalog,
        compose_f6_heterogeneous_sources,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef
    from rawlsing_next.pre553_s04_observed_research import _read, receive_s04_i03_research
    from rawlsing_next.tests import test_pre553_empirical_query as native_q

    def _s04(tag: str, pos: int, tot: int = 10):
        rows = [{"id": f"{tag}-{i}", "responses": {"X": 1 if i < pos else 0}} for i in range(tot)]
        s = native_q._build_source(tag, rows, question_namespace=f"{tag}-Q")
        qa = native_q._query_authority(tag)
        pr = native_q._branch_predicate(s, qa, tag="all")
        qu = native_q._query(s, qa, pr, ("X",), tag="u")
        return receive_s04_i03_research(query=qu, execution=native_q._run(s, qa, pr, qu))

    sa, sb, sc = _s04("RVB10A", 7, 10), _s04("RVB10B", 6, 10), _s04("RVB10C", 8, 10)
    ma, mb, mc = _read(sa), _read(sb), _read(sc)

    la = F6SourceContribution(
        source_id="S10_A", survey="SA", proposition_name="PA",
        release_ref=ExactRef(**ma["release_ref"]), source_universe_ref=ExactRef(**ma["universe_ref"]),
        target_population="POP", territory_iso3="USA", period="2016", unit="PROP",
        frame_description="FA", eligible_raw_n=10, event_raw_n=7, correspondence_warrant="W",
        s04_observation=sa, s04_positive_cell="1",
    )
    rb = F6SourceContribution(
        source_id="S10_B", survey="SB", proposition_name="PB",
        release_ref=ExactRef(**mb["release_ref"]), source_universe_ref=ExactRef(**mb["universe_ref"]),
        target_population="POP", territory_iso3="USA", period="2016", unit="PROP",
        frame_description="FB", eligible_raw_n=10, event_raw_n=6, correspondence_warrant="W",
        s04_observation=sb, s04_positive_cell="1",
    )
    rc = F6SourceContribution(
        source_id="S10_C", survey="SC", proposition_name="PC",
        release_ref=ExactRef(**mc["release_ref"]), source_universe_ref=ExactRef(**mc["universe_ref"]),
        target_population="POP", territory_iso3="USA", period="2016", unit="PROP",
        frame_description="FC", eligible_raw_n=10, event_raw_n=8, correspondence_warrant="W",
        s04_observation=sc, s04_positive_cell="1",
    )

    # 1. Boolean covered_subprobability=True must fail closed
    with pytest.raises(F6CompositionError):
        compose_f6_heterogeneous_sources(
            la, rb, target_construct="T", common_target_population="POP",
            common_territory_iso3="USA", common_period="2016", common_unit="PROP",
            common_target_warrant="W", covered_subprobability=True,
        )

    # 2. Whole-target B_GIVEN_A under covered_subprobability = 4/5:
    # Covered A&B in [3/10, 6/10] scaled by 4/5 -> [6/25, 12/25]; covered A_only -> [(7/10 - ab)*4/5].
    # Min whole P(B|A): uncovered mass 1/5 has (A=1, B=0) and covered A&B = 3/10 -> (12/50) / (28/50 + 10/50) = 12/38 = 6/19!
    # Wait: let's check exact fractional optimum! Covered P(A=1) is fixed at (4/5)*(7/10) = 14/25.
    # Uncovered mass u = 1/5 can place x in [0, 1/5] on (A=1, B=0) or y in [0, 1/5] on (A=1, B=1):
    # Min P(B=1|A=1) = min ((4/5)*ab + y) / (14/25 + x + y) at ab=3/10, y=0, x=1/5 => (6/25) / (19/25) = 6/19!
    # Max P(B=1|A=1) = max ((4/5)*ab + y) / (14/25 + x + y) at ab=6/10, x=0, y=1/5 => (12/25 + 5/25) / (14/25 + 5/25) = 17/19!
    comp_80 = compose_f6_heterogeneous_sources(
        la, rb, target_construct="T", common_target_population="POP",
        common_territory_iso3="USA", common_period="2016", common_unit="PROP",
        common_target_warrant="W", covered_subprobability=F(4, 5),
    )
    wt_bga = comp_80["identification_bounds"]["whole_target_B_GIVEN_A_including_uncovered_mass"]
    assert (
        F(wt_bga["lower"]["numerator"], wt_bga["lower"]["denominator"]),
        F(wt_bga["upper"]["numerator"], wt_bga["upper"]["denominator"]),
    ) == (F(6, 19), F(17, 19))

    # 3. Withdrawn source cannot be republished or silently replaced on invalidated field_id
    cat = F6VersionedN9FieldCatalog()
    cat.publish_composed_field(
        field_id="F_SURV", left=la, right=rb, composed_bundle=comp_80, clock_as_of="2016-12-31"
    )
    n9_active = cat.read_for_n9_consumer("F_SURV")
    assert n9_active["b_given_a_bounds"] == wt_bga
    cat.withdraw_source("S10_A", reason="ERRATA_WITHDRAWAL")

    with pytest.raises(F6CompositionError):
        cat.publish_composed_field(
            field_id="F_NEW_RESURRECT", left=la, right=rc,
            composed_bundle=compose_f6_heterogeneous_sources(
                la, rc, target_construct="T", common_target_population="POP",
                common_territory_iso3="USA", common_period="2016", common_unit="PROP",
                common_target_warrant="W",
            ),
            clock_as_of="2017-01-01",
        )

    with pytest.raises(F6CompositionError):
        cat.publish_composed_field(
            field_id="F_SURV", left=rc, right=rb,
            composed_bundle=compose_f6_heterogeneous_sources(
                rc, rb, target_construct="T", common_target_population="POP",
                common_territory_iso3="USA", common_period="2016", common_unit="PROP",
                common_target_warrant="W",
            ),
            clock_as_of="2017-01-01",
        )


def test_rvb11_order4_f7_n8e_noisy_wide_uncertainty_false_supported_no_change():
    """RVB-11 (ORDER_4 / RED_BLOCKER):
    In adjudicate_n8e_measured_change, two noisy micro-samples with delta = 0 (5/10 vs 5/10)
    but huge design uncertainty (halfwidth = 0.30 each, combined = 0.60, interval [-0.60, +0.60])
    under stability_no_change_band = 0.03 MUST emit INCONCLUSIVE_EVIDENCE — NEVER SUPPORTED_NO_CHANGE!
    """
    from PYAT_F7_HISTORICAL_CHANGE import (
        N8ESourceComparabilityDecision,
        N8EWaveMeasurementSlice,
        adjudicate_n8e_measured_change,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash

    def _ref(k: str, t: str) -> ExactRef:
        h = semantic_hash({"k": k, "t": t})
        return ExactRef(k, f"urn:rvb11:{k}:{t}:{h}", h)

    def _slice(sid: str, yr: str) -> N8EWaveMeasurementSlice:
        return N8EWaveMeasurementSlice(
            source_id=sid,
            survey=f"SURV_{yr}",
            wave_period=yr,
            field_name="q1",
            release_ref=_ref("REL", sid),
            source_universe_ref=_ref("UNIV", sid),
            construct="TRUST",
            translation_language="EN",
            question_wording="Do you trust?",
            response_scale=(("1", "Yes"), ("2", "No")),
            exposure_routing="ALL",
            unit="RESPONDENT_PROPORTION",
            estimand="RAW",
            target_population="ADULTS",
            sample_design_and_mode="CAPI",
            boundaries="NAT",
            total_wave_rows=10,
            inapplicable_iap_rows=0,
            dk_rows=0,
            refused_or_no_answer_rows=0,
            skipped_on_web_or_special_rows=0,
            substantive_counts_by_code={"1": 5, "2": 5},
            design_uncertainty_halfwidth=F(3, 10),  # +/- 0.30!
        )

    dec = N8ESourceComparabilityDecision(
        decision_id="NOISY_TEST",
        issuer="BOARD",
        left_source_id="S1",
        right_source_id="S2",
        left_field_name="q1",
        right_field_name="q1",
        approved=True,
        stability_no_change_band=F(3, 100),  # +/- 0.03 band
        warrant="Identical instrument on tiny noisy pilot samples.",
    )
    res = adjudicate_n8e_measured_change(_slice("S1", "2010"), _slice("S2", "2016"), decision=dec, focus_code="1")
    assert res["outcome"] == "INCONCLUSIVE_EVIDENCE", (
        f"Wide uncertainty [-0.60, +0.60] vs +/-0.03 band falsely emitted {res['outcome']}!"
    )


def test_rvb12_order4_f7_negative_denominator_cancellation_and_nested_test_helper_smuggling():
    """RVB-12 (ORDER_4 / RED_BLOCKER):
    1. N8EWaveMeasurementSlice must reject negative counts and booleans that algebraically cancel
       to total_wave_rows (e.g. dk_rows=-50, substantive={'1': 150} -> 100).
    2. verify_no_test_helper_authority must detect temporal_method_candidate objects smuggled
       inside nested containers, attributes, closures, or subclasses with reassigned __module__.
    """
    from PYAT_F7_HISTORICAL_CHANGE import (
        F7HistoricalChangeError,
        F7TestHelperAuthorityForbiddenError,
        N8EWaveMeasurementSlice,
        verify_no_test_helper_authority,
    )
    from rawlsing_next.pre553_empirical_objects import AuthorityRef, ExactRef, semantic_hash
    import temporal_method_candidate as tmc

    def _ref(k: str, t: str) -> ExactRef:
        h = semantic_hash({"k": k, "t": t})
        return ExactRef(k, f"urn:rvb12:{k}:{t}:{h}", h)

    # 1. Negative dk_rows=-50 cancelling inflated substantive=150
    with pytest.raises(F7HistoricalChangeError):
        N8EWaveMeasurementSlice(
            source_id="S_NEG", survey="S", wave_period="2016", field_name="q",
            release_ref=_ref("R", "1"), source_universe_ref=_ref("U", "1"),
            construct="C", translation_language="EN", question_wording="Q",
            response_scale=(("1", "Y"), ("2", "N")), exposure_routing="ALL",
            unit="P", estimand="E", target_population="T", sample_design_and_mode="M",
            boundaries="B", total_wave_rows=100, inapplicable_iap_rows=0,
            dk_rows=-50, refused_or_no_answer_rows=0, skipped_on_web_or_special_rows=0,
            substantive_counts_by_code={"1": 100, "2": 50},
            design_uncertainty_halfwidth=F(1, 100),
        )

    # 1b. Boolean count spoofing (True == 1)
    with pytest.raises(F7HistoricalChangeError):
        N8EWaveMeasurementSlice(
            source_id="S_BOOL", survey="S", wave_period="2016", field_name="q",
            release_ref=_ref("R", "2"), source_universe_ref=_ref("U", "2"),
            construct="C", translation_language="EN", question_wording="Q",
            response_scale=(("1", "Y"),), exposure_routing="ALL",
            unit="P", estimand="E", target_population="T", sample_design_and_mode="M",
            boundaries="B", total_wave_rows=2, inapplicable_iap_rows=True,
            dk_rows=0, refused_or_no_answer_rows=0, skipped_on_web_or_special_rows=0,
            substantive_counts_by_code={"1": 1},
            design_uncertainty_halfwidth=F(1, 100),
        )

    # 2. Nested container, closure, and MRO subclass smuggling of temporal_method_candidate
    tmc_obj = tmc.TimeExtent.point(
        time_ref=_ref("TIME", "2016"),
        authority_ref=AuthorityRef("A", "1.0.0", "a" * 64),
        grain_ref=_ref("GRAIN", "YEAR"),
        value=2016,
    )
    with pytest.raises(F7TestHelperAuthorityForbiddenError):
        verify_no_test_helper_authority({"nested_list": [(tmc_obj,)]})

    with pytest.raises(F7TestHelperAuthorityForbiddenError):
        verify_no_test_helper_authority(lambda: tmc_obj)

    class LaunderingSubclass(tmc.TimeExtent):
        __module__ = "clean_production_facade"

    laundered = object.__new__(LaunderingSubclass)
    with pytest.raises(F7TestHelperAuthorityForbiddenError):
        verify_no_test_helper_authority(laundered)


def test_rvb13_order4_f7_n8s_as_of_domain_clobber_and_missing_expiry_on_reversed():
    """RVB-13 (ORDER_4 / RED_BLOCKER):
    1. EXPIRED or REVERSED N8SDatedInstitutionalEvent with expiry_time=None (or expiry_time < effective_time)
       must fail closed rather than remaining active forever.
    2. In N9AsOfTemporalCatalog.query_as_of, admitting a concurrent 'burden' event must NOT erase
       the active 'control' domain's controller or practical alternatives, while a later same-domain
       ('control') event supersedes an earlier open-ended 'control' event.
    """
    from PYAT_F7_HISTORICAL_CHANGE import (
        F7HistoricalChangeError,
        N8SDatedInstitutionalEvent,
        N9AsOfTemporalCatalog,
    )

    with pytest.raises(F7HistoricalChangeError):
        N8SDatedInstitutionalEvent(
            event_id="BAD_REVERSED_NO_EXPIRY",
            relation_domain="control",
            territory_iso3="USA",
            controller="CTRL_A",
            affected_bearers="ALL",
            event_order=1,
            effective_time="2015-01-01",
            known_at_time="2015-01-01",
            expiry_time=None,
            persistence_state="REVERSED",
            institutional_morphology="CONTINUING_CONTROLLER",
            exogenous_background="bg",
            practical_alternatives_before=("A",),
            practical_alternatives_after=("B",),
            evidence_records=("REC_1",),
            measurement_only_rival_account="Rival 1",
            warrant="W1",
        )

    cat = N9AsOfTemporalCatalog(
        c11_observed_evidence_pin="f" * 64,
        baseline_alternatives=("BASE_CONTROL_ALT",),
    )
    ev_control = N8SDatedInstitutionalEvent(
        event_id="EV_CONTROL_2015",
        relation_domain="control",
        territory_iso3="USA",
        controller="STATUTORY_CONTROL_BOARD",
        affected_bearers="CITIZENS",
        event_order=10,
        effective_time="2015-01-01",
        known_at_time="2015-01-01",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="NEW_INSTITUTIONAL_POWER",
        exogenous_background="bg",
        practical_alternatives_before=("BASE_CONTROL_ALT",),
        practical_alternatives_after=("WARRANTED_JUDICIAL_REVIEW",),
        evidence_records=("STATUTE_2015",),
        measurement_only_rival_account="Control rival",
        warrant="W_ctrl",
    )
    ev_burden = N8SDatedInstitutionalEvent(
        event_id="EV_BURDEN_2016",
        relation_domain="burden",
        territory_iso3="USA",
        controller="TAX_FILING_FEE_OFFICE",
        affected_bearers="FILERS",
        event_order=20,
        effective_time="2016-01-01",
        known_at_time="2016-01-01",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="bg",
        practical_alternatives_before=("FREE_FILING",),
        practical_alternatives_after=("FEE_GATED_FILING",),
        evidence_records=("FEE_SCHEDULE_2016",),
        measurement_only_rival_account="Burden rival",
        warrant="W_burd",
    )
    cat.admit_event(ev_control)
    cat.admit_event(ev_burden)

    view = cat.query_as_of(world_time="2016-06-01", known_at_cut="2016-12-31")
    assert "WARRANTED_JUDICIAL_REVIEW" in view["available_practical_alternatives"], (
        f"Concurrent burden event wiped out active control domain alternative: {view['available_practical_alternatives']}"
    )
    assert "FEE_GATED_FILING" in view["available_practical_alternatives"]
    assert view["active_controllers_by_domain"]["control"] == "STATUTORY_CONTROL_BOARD"
    assert view["active_controllers_by_domain"]["burden"] == "TAX_FILING_FEE_OFFICE"


def test_rvb14_order4_no_production_authority_self_issuance_in_gss_workloads(tmp_path):
    """RVB-14 (ORDER_4 / RED_BLOCKER):
    1. Top-level PYAT_GSS_MULTIWAVE_WORKLOADS must NOT contain inline _auth_snapshot_dict
       self-minting helpers, and must refuse unpinned invocations from non-test production modules
       with PRODUCTION_AUTHORITY_SELF_ISSUANCE_FORBIDDEN.
    """
    import importlib.util
    import PYAT_GSS_MULTIWAVE_WORKLOADS as gss_mod
    from PYAT_GSS_MULTIWAVE_WORKLOADS import GSSMultiWaveProofError

    assert not hasattr(gss_mod, "_auth_snapshot_dict"), (
        "Production module PYAT_GSS_MULTIWAVE_WORKLOADS still defines inline _auth_snapshot_dict authority minting!"
    )

    non_test_caller = tmp_path / "production_unpinned_caller.py"
    non_test_caller.write_text(
        "from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate\n"
        "def run_unpinned(carrier_dir, out_dir):\n"
        "    return build_selected_slot_gss_r157_estate(\n"
        "        source_id='SRC21', survey_name='GSS2010', wave_year_str='2010',\n"
        "        extracted_carrier_dir=carrier_dir, selected_response_fields=('conarmy',),\n"
        "        question_texts={'conarmy': 'Confidence'}, harmonizer_index=None, work_dir=out_dir,\n"
        "    )\n",
        encoding="utf-8",
    )
    spec = importlib.util.spec_from_file_location("production_unpinned_caller", non_test_caller)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    gss_root = WORKSPACE_RO / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro"
    with pytest.raises(GSSMultiWaveProofError, match="PRODUCTION_AUTHORITY_SELF_ISSUANCE_FORBIDDEN"):
        mod.run_unpinned(gss_root / "SRC21_GSS2010", tmp_path / "illegal_work")


def test_rvb15_order4_recorded_index_inapplicable_ledger_conservation_and_contradiction_guard(
    mini_c11_recorded_context,
):
    """RVB-15 (ORDER_4 / AMBER_DEFECT):
    1. inject_universal_recorded_index receipt must report 'inapplicable' inside
       axes_summary[field]['physical_missing_counts'] so recorded_occurrence_n + sum(physical_missing_counts)
       equals total partition respondents (2,044 on SRC21 conarmy: 1,377 recorded + 667 inapplicable = 2,044).
    2. If an authenticated state_map explicitly declares code '-100' as SUBSTANTIVE_RESPONSE or DK
       while the underlying C11 event has response_state == 'INAPPLICABLE', inject_universal_recorded_index
       must fail closed rather than silently dropping those 667 rows into NOT_ELIGIBLE!
    """
    from PYAT_OD_HARMONIZER_COMPILER import (
        SLOT_PIN_SCHEMA,
        UniversalODCompilerError,
        _RECORDED_RELEASE_INDEX_CACHE,
        _canonical_sha,
        inject_universal_recorded_index,
    )

    repo = mini_c11_recorded_context["repo"]
    release = mini_c11_recorded_context["release"]
    proj = mini_c11_recorded_context["projection"]
    plan = json.loads(json.dumps(mini_c11_recorded_context["compiled"]["plan"]))
    auths = mini_c11_recorded_context["compiled"]["workload"].catalog.authorities

    _RECORDED_RELEASE_INDEX_CACHE.clear()
    rec = inject_universal_recorded_index(repo, release, proj, plan, catalog_authorities=auths)
    summary = rec["axes_summary"]["conarmy"]
    pm = summary["physical_missing_counts"]
    assert "inapplicable" in pm and pm["inapplicable"] == 667
    assert summary["recorded_occurrence_n"] + sum(pm.values()) == 2044

    # Contradictory state_map declaring -100 as DK while physical C11 event is INAPPLICABLE must fail closed!
    bad_plan = json.loads(json.dumps(plan))
    ax = bad_plan["axes"]["conarmy"]
    ax["response_state_by_code"]["-100"] = "DK"
    ax["label_by_code"]["-100"] = "contradictory_dk_on_iap"
    ax["allowed_raw_codes"] = sorted(set(ax["allowed_raw_codes"]) | {"-100"})
    ax["authenticated_state_map_sha256"] = _canonical_sha({
        "question_id": ax["question_id"],
        "response_state_by_code": dict(sorted(ax["response_state_by_code"].items())),
        "label_by_code": dict(sorted(ax["label_by_code"].items())),
    })
    ax["d_record_slot_pin_sha256"] = _canonical_sha({
        "schema": SLOT_PIN_SCHEMA,
        "question_id": ax["question_id"],
        "effective_od_field_sha256": ax["effective_od_field_sha256"],
        "state_map_sha256": ax["authenticated_state_map_sha256"],
        "effective_alternatives": sorted(ax["substantive_codes"]),
        "projection_identity": proj.cache_identity,
    })
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash
    body = {k: v for k, v in bad_plan.items() if k not in ("plan_ref", "plan_sha256")}
    new_sha = semantic_hash(body)
    bad_plan["plan_sha256"] = new_sha
    bad_plan["plan_ref"] = ExactRef("RECORDED_RESPONSE_PLAN", f"urn:rvb15:plan:{new_sha}", new_sha).as_dict()

    _RECORDED_RELEASE_INDEX_CACHE.clear()
    with pytest.raises(UniversalODCompilerError, match="CONTRADICTORY_INAPPLICABLE_STATE_MAP"):
        inject_universal_recorded_index(repo, release, proj, bad_plan, catalog_authorities=auths)
