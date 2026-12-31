"""Universal 36-wave EffectiveOD + HARMONIZER compiler for PYAT-KLASSIK (PK-2).

Compiles wave-agnostic multi-field F1-F4 EmpiricalQuerySpec catalogs, I05
DiscoveryAuthority grammars, read-time recorded-response C11 release index
overlays, QualifiedAxis + mastra.inquiry.Reading bindings, HARMONIZER
cross-wave semantic memberships, and mechanical issuance packets directly from
MINE1-2 / EffectiveOD JSONs and R157 GovernedC11Projection objects.

Invariants enforced:
- Zero MINE3 or CRISJ dependency.
- Zero wave, country, or variable hardcoding.
- Preserves 'Don't know', 'Refused', and source-specific special codes as
  distinct substantively informative recorded answer states (never flattened or
  dropped), while keeping physical system-missing / absent occurrences separate
  under UNKNOWN_ROUTING_IS_NOT_ELIGIBILITY.
- Cryptographic EFFECTIVE_OD_D_RECORD_SLOT_PIN@1 authentication (GD07-B23-02)
  and explicit held-field fail-closed blocking (GD07-B23-01).
- Clean live-object interop across frozen MappingProxyType refs (LIVE-RT-01),
  DiscoveryAuthority catalog entries (LIVE-RT-02), tuple target_refs + full
  predicate catalog (LIVE-RT-03), and single-occurrence R157 carrier topologies
  (SCALAR / SCALAR_SINGULAR / ORDINAL_CONTEXT_SINGLE / NOMINAL_SINGLE / etc.).
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
import os
from pathlib import Path
import re
from types import MappingProxyType
from typing import Any, Iterable, Mapping, Sequence

from mastra.inquiry import Reading
from NATIVE_RETAINED_MASTRA_ADAPTER import QualifiedAxis
from PYAT_COUNTRY_ISSUED_PACKET import PACKET_SCHEMA
from rawlsing_next._pre553_query_predicate import _build_release_index
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_discovery_exact import CANDIDATE_GRAMMAR_SCHEMA, COVERAGE_CLAIM
from rawlsing_next.pre553_empirical_objects import (
    AuthoritySnapshot,
    DiscoveryAuthority,
    EmpiricalPredicate,
    EmpiricalQuerySpec,
    ExactRef,
    RespondentEvent,
    RoutingEligibilityFact,
    authority_ref,
    canonical_json,
    exact_ref,
    make_empirical_predicate,
    semantic_hash,
)
from rawlsing_next.pre553_empirical_query import _i03_index_attestation
from rawlsing_next.pre553_issued_workload import (
    IssuedWorkloadRecord,
    NativeWorkload,
    OriginalWaveIdentity,
    canonical,
    material,
    operation_jobs,
)
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest

CODEC = R5TypedValueCodec()
UNIVERSAL_PLAN_SCHEMA = "PYAT_UNIVERSAL_EFFECTIVE_OD_PLAN@1"
SLOT_PIN_SCHEMA = "EFFECTIVE_OD_D_RECORD_SLOT_PIN@1"
RESULT_USE_SCHEMA = "PYAT_ORIGINAL_COUNTRY_RESULT_USE@1"

DEFAULT_HELD_FIELDS_BY_WAVE: dict[str, frozenset[str]] = {
    "SRC04": frozenset({"q207", "q217", "q612"}),
}

_SINGLE_OCCURRENCE_KINDS = frozenset({
    "SCALAR",
    "SCALAR_SINGULAR",
    "ORDINAL_CONTEXT_SINGLE",
    "NOMINAL_SINGLE",
    "BINARY_SINGLE",
    "INTERVAL_RATIO_SINGLE",
    "NUMERIC_CONTINUOUS_SINGLE",
    "COUNT_SINGLE",
})

_CANONICAL_INT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
_RECORDED_RELEASE_INDEX_CACHE: dict[tuple[int, str, str, str], tuple[Any, Any, Any, dict[str, Any]]] = {}


class UniversalODCompilerError(ValueError):
    """Base fail-closed error for universal EffectiveOD + HARMONIZER compilation."""


class RedAdjudicationHoldError(UniversalODCompilerError):
    """Raised when a requested field is under explicit RED adjudication hold."""


class StateMapAuthenticationError(UniversalODCompilerError):
    """Raised when an axis state/label map disagrees with its EffectiveOD pin."""


class Rule8SemanticViolationError(UniversalODCompilerError):
    """Raised when a HARMONIZER delta, ledger, or axis reading violates 00A R2 Rule #8 or Pack #28 R4."""


PACK28_HEGEMONY_NODES: tuple[str, ...] = (
    "imperial_bloc_alignment",
    "multipolar_counterweight_orientation",
    "international_financial_aid_gatekeeping",
    "cultural_metropole_gravity",
    "comprador_oligarchy_and_asset_capture",
    "anti_hegemonic_material_practice",
)

SUPERSEDED_PACK28_NODES: frozenset[str] = frozenset({
    "sovereignty_autonomy_commitment",
    "survey_sponsor_instrument_frame",
})

MEMBERSHIP_FORCES: tuple[str, ...] = (
    "direct",
    "position_context",
    "possible_bridge",
    "instrument",
    "derived_context",
    "external_context",
    "unreviewed_retrieval_lead",
)

NODE_EDGE_KINDS: tuple[str, ...] = (
    "category_membership",
    "narrower_issue",
    "related_issue",
    "contrast",
    "complementarity",
)

R4_LEDGER_DIMENSIONS: tuple[str, ...] = (
    "referential_explicitness",
    "semantic_determinacy",
    "structural_relevance",
    "historical_conditionality",
    "interpretive_underdetermination",
    "discriminating_relationships",
)

GATE8B_FORBIDDEN_DIRECT_ON_HEGEMONY: frozenset[tuple[str, str]] = frozenset({
    ("WVS1", "V124"), ("WVS7", "Q42"), ("Latino2024", "P4ST"),
    ("WVS1", "V110"), ("WVS1", "V136"), ("WVS1", "V141"), ("WVS1", "V114"), ("WVS1", "V205"),
    ("WVS4", "V126"), ("WVS4", "V130"),
    ("WVS7", "Q65"), ("WVS7", "Q69"), ("WVS7", "Q45"), ("WVS7", "Q151"), ("WVS7", "Q254"),
    ("ArabBar1", "q221"), ("ArabBar1", "q234"), ("ArabBar1", "q306"), ("ArabBar1", "q6133"),
    ("GSS2016", "givinffor"), ("GSS2016", "givinfusa"), ("GSS2016", "conarmy"),
    ("ArabBar1", "q6031"), ("ArabBar1", "q6032"), ("ArabBar1", "q6033"), ("ArabBar1", "q6034"), ("ArabBar1", "q6035"),
    ("ArabBar1", "q301"), ("ArabBar1", "q3021"), ("ArabBar1", "q3022"),
    ("WVS1", "V203"), ("WVS1", "V204"),
    ("WVS7", "Q255"), ("WVS7", "Q256"), ("WVS7", "Q257"), ("WVS7", "Q258"), ("WVS7", "Q259"),
    ("ArabBar1", "q5043"), ("ArabBar1", "q612"),
    ("GSS2016", "polgbeco"), ("GSS2016", "confinan"),
    ("WVS7", "Q78"), ("LiTSI", "q303_8"),
    ("AsianBar1", "q142"), ("AsianBar1", "q067"),
    ("WVS4", "V143"), ("WVS7", "Q110"), ("GSS2016", "getahead"), ("GSS2016", "goodlife"),
    ("LiTSI", "q306"), ("LiTSI", "q307"), ("LiTSI", "q308"),
    ("WVS1", "V57"), ("ArabBar1", "q3033"), ("WVS7", "Q34"),
    ("Latino2024", "P33ST.A"), ("Latino2024", "P33ST.B"), ("Latino2024", "P34ST"),
    ("GSS2016", "obeylaw"), ("GSS2016", "union"), ("GSS2016", "union1"),
    ("WVS1", "V31"), ("WVS1", "V192"), ("WVS1", "V193"), ("WVS1", "V194"),
    ("WVS7", "Q97"), ("WVS7", "Q177"), ("WVS7", "Q178"), ("WVS7", "Q179"), ("WVS7", "Q180"),
})

WELZEL_AND_MACRO_PREFIXES: tuple[str, ...] = (
    "SACSECVAL", "RESEMAVAL", "DEFIANCE", "DISBELIEF", "RELATIVISM", "SCEPTICISM",
    "AUTONOMY", "EQUALITY", "CHOICE", "VOICE", "Y001", "Y002", "Y003",
    "v2x_", "polity", "easeofbusiness", "btiregime",
)

NOMINAL_MENU_FIELDS: frozenset[str] = frozenset({
    "gvinflu1", "gvinflu2", "q118_1", "q118_2",
})


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _canonical_sha(obj: Any) -> str:
    return _sha256_bytes(_canonical_bytes(obj))


def parse_code_scalar(raw_code: Any) -> int | str:
    if isinstance(raw_code, bool) or raw_code is None:
        raise UniversalODCompilerError(f"invalid survey code scalar: {raw_code!r}")
    if isinstance(raw_code, int):
        return raw_code
    if isinstance(raw_code, float):
        if raw_code.is_integer():
            return int(raw_code)
        return str(raw_code)
    text = str(raw_code).strip()
    if not text:
        raise UniversalODCompilerError("empty survey code token")
    if _CANONICAL_INT_RE.fullmatch(text):
        return int(text)
    try:
        fval = float(text)
        if fval.is_integer() and "." in text:
            return int(fval)
    except ValueError:
        pass
    return text


def unwrap_raw_event_value(value: Any) -> Any:
    """Decode live R5/R157 $raw_physical_value wrappers (including MappingProxyType)."""
    if isinstance(value, Mapping) and "$raw_physical_value" in value:
        inner = value["$raw_physical_value"]
        if not isinstance(inner, Mapping) or "token" not in inner:
            raise UniversalODCompilerError("invalid $raw_physical_value wrapper")
        token = dict(inner["token"]) if isinstance(inner["token"], Mapping) else inner["token"]
        decoded = CODEC.decode(token)
        if isinstance(decoded, float) and decoded.is_integer():
            return int(decoded)
        return decoded
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def normalize_single_occurrence_topology(fields: Any) -> dict[str, Any]:
    """Normalize single-occurrence R157 carrier topology kinds to SCALAR_SINGULAR for I03."""
    if not isinstance(fields, Mapping):
        raise UniversalODCompilerError("RespondentEvent lacks multiplicity_order_rank_fields mapping")
    kind = str(fields.get("kind") or "").strip()
    idx = fields.get("index", 0)
    if kind not in _SINGLE_OCCURRENCE_KINDS or idx not in (None, 0):
        raise UniversalODCompilerError(
            f"unsupported non-singular carrier topology for scalar recorded transform: {dict(fields)!r}"
        )
    out = dict(fields)
    if kind != "SCALAR_SINGULAR":
        out.setdefault("original_carrier_topology_kind", kind)
    out["kind"] = "SCALAR_SINGULAR"
    out["index"] = 0
    return out


def _parse_pipe_options(spec: Any) -> dict[str, str]:
    if not isinstance(spec, str) or not spec.strip():
        return {}
    out: dict[str, str] = {}
    for chunk in spec.split("|"):
        part = chunk.strip()
        if not part or "=" not in part:
            continue
        code_raw, label_raw = part.split("=", 1)
        code_key = str(parse_code_scalar(code_raw))
        out[code_key] = label_raw.strip()
    return out


def _classify_special_label(label: str, disposition: str | None = None) -> str:
    disp = (disposition or "").upper()
    low = label.lower()
    if "REFUS" in disp or "refus" in low or "decline" in low or "no answer" in low:
        return "REFUSAL"
    if "UNCERTAINTY" in disp or "NOT_SURE" in disp or "don't know" in low or "dont know" in low or "don’t know" in low or "can't choose" in low or "cant choose" in low or "not sure" in low:
        return "DK"
    return "SOURCE_SPECIFIC_SPECIAL"


def _expand_missing_declaration_codes(nmd_raw: Any) -> list[str]:
    if not nmd_raw:
        return []
    nmd = json.loads(nmd_raw) if isinstance(nmd_raw, str) else nmd_raw
    if not isinstance(nmd, Mapping):
        return []
    kind = str(nmd.get("kind") or "none")
    vals = nmd.get("values") or nmd.get("numeric_declarations") or []
    codes: list[str] = []
    if kind == "discrete":
        for v in vals:
            try:
                codes.append(str(parse_code_scalar(v)))
            except UniversalODCompilerError:
                continue
    elif kind in ("inclusive_range", "inclusive_range_plus_discrete") and len(vals) >= 2:
        try:
            lo = int(parse_code_scalar(vals[0]))
            hi = int(parse_code_scalar(vals[1]))
            if lo <= hi and (hi - lo) <= 64:
                codes.extend(str(c) for c in range(lo, hi + 1))
            for extra in vals[2:]:
                codes.append(str(parse_code_scalar(extra)))
        except (ValueError, TypeError, UniversalODCompilerError):
            pass
    return codes


@dataclass(frozen=True)
class HarmonizerMembership:
    var_id: str
    survey: str
    edition: str
    field_name: str
    node_id: str
    force: str
    grade: str
    reason: str
    membership_id: str


@dataclass(frozen=True)
class HarmonizerComparison:
    comparison_id: str
    left_var: str
    right_var: str
    kind: str
    reason: str
    grade: str
    limits: str = ""


@dataclass(frozen=True)
class HarmonizerNodeEdge:
    edge_id: str
    src: str
    dst: str
    kind: str
    reason: str
    grade: str


@dataclass(frozen=True)
class HarmonizerAuthorityBundle:
    nodes_by_id: Mapping[str, Mapping[str, Any]]
    node_edges: tuple[HarmonizerNodeEdge, ...]
    memberships: tuple[HarmonizerMembership, ...]
    memberships_by_key: Mapping[str, tuple[HarmonizerMembership, ...]]
    comparisons: tuple[HarmonizerComparison, ...]
    comparisons_by_var_key: Mapping[str, tuple[HarmonizerComparison, ...]]
    ledger_summary: Mapping[str, Any] | None = None


def _extract_delta_rows(doc: Any) -> Sequence[Any]:
    if isinstance(doc, list):
        return doc
    if isinstance(doc, Mapping):
        for key in ("changes", "deltas", "rows"):
            val = doc.get(key)
            if isinstance(val, list):
                return val
    return ()


_SURVEY_CANONICAL_ALIASES: Mapping[str, str] = {
    "src04": "arabbar1",
    "ab1": "arabbar1",
    "arabbarometer1": "arabbar1",
    "arabbar1": "arabbar1",
    "src21": "gss2010",
    "norcgss2010": "gss2010",
    "gss2010": "gss2010",
    "src22": "gss2016",
    "norcgss2016": "gss2016",
    "gss2016": "gss2016",
    "src23": "gss2024",
    "norcgss2024": "gss2024",
    "gss2024": "gss2024",
    "src33": "wvs1",
    "worldvaluessurvey1": "wvs1",
    "wvs1": "wvs1",
    "src34": "wvs4",
    "worldvaluessurvey4": "wvs4",
    "wvs4": "wvs4",
    "src35": "wvs7",
    "worldvaluessurvey7": "wvs7",
    "wvs7": "wvs7",
    "src36": "arabbar9",
    "ab9": "arabbar9",
    "arabbarometer9": "arabbar9",
    "arabbar9": "arabbar9",
    "latino2024": "latino2024",
    "latinobarometro2024": "latino2024",
    "litsi": "litsi",
    "lits1": "litsi",
    "asianbar1": "asianbar1",
    "asianbarometer1": "asianbar1",
}


def canonical_harmonizer_survey_key(raw_survey: str) -> str:
    collapsed = re.sub(r"[\s_\-]+", "", (raw_survey or "").strip()).lower()
    return _SURVEY_CANONICAL_ALIASES.get(collapsed, collapsed)


def _var_lookup_keys(var_id: str) -> tuple[str, str]:
    left, field_name = var_id.rsplit(":", 1)
    survey = left.split("@", 1)[0].strip()
    fn = field_name.strip().lower()
    return fn, f"{canonical_harmonizer_survey_key(survey)}:{fn}"


def is_valid_discriminating_comparison(comp: HarmonizerComparison) -> bool:
    if comp.grade.strip().upper() in {"REJECTED", "INVALID", "REVOKED", "WITHDRAWN"}:
        return False
    if comp.kind.strip().lower() in {"", "rejected", "noncomparable", "invalid"}:
        return False
    if ":" not in comp.left_var or ":" not in comp.right_var:
        return False
    _, l_sk = _var_lookup_keys(comp.left_var)
    _, r_sk = _var_lookup_keys(comp.right_var)
    if not l_sk or not r_sk or l_sk == r_sk:
        return False
    return True


def load_harmonizer_authority(
    delta_paths: Sequence[str | Path] = (),
    *,
    ledger_path: str | Path | None = None,
    enforce_rule8: bool = True,
    require_bridge_comparisons: bool = False,
) -> HarmonizerAuthorityBundle:
    """Load HARMONIZER changes/deltas + optional R4 scope ledger and enforce 00A R2 Rule #8 & Pack #28 R4."""
    nodes_by_id: dict[str, Mapping[str, Any]] = {}
    edges: list[HarmonizerNodeEdge] = []
    mems: list[HarmonizerMembership] = []
    by_key: dict[str, list[HarmonizerMembership]] = {}
    comps: list[HarmonizerComparison] = []
    comp_by_var: dict[str, list[HarmonizerComparison]] = {}

    gate8b_canon = {
        (canonical_harmonizer_survey_key(s), f.strip().lower())
        for s, f in GATE8B_FORBIDDEN_DIRECT_ON_HEGEMONY
    }
    welzel_prefixes_low = tuple(p.lower() for p in WELZEL_AND_MACRO_PREFIXES)
    heg_set = set(PACK28_HEGEMONY_NODES)

    for p in delta_paths:
        doc = json.loads(Path(p).read_text(encoding="utf-8"))
        for entry in _extract_delta_rows(doc):
            if not isinstance(entry, Mapping):
                continue
            tbl = entry.get("table")
            after = entry.get("after")
            if not isinstance(after, Mapping):
                continue
            if tbl == "nodes":
                nid = str(after.get("id") or "").strip()
                if enforce_rule8 and nid in SUPERSEDED_PACK28_NODES:
                    raise Rule8SemanticViolationError(f"SUPERSEDED_PACK28_NODE_FORBIDDEN:{nid}")
                if nid:
                    nodes_by_id[nid] = dict(after)
            elif tbl == "node_edges":
                ekind = str(after.get("kind") or "").strip()
                src = str(after.get("src") or "").strip()
                dst = str(after.get("dst") or "").strip()
                if enforce_rule8:
                    if ekind not in NODE_EDGE_KINDS:
                        raise Rule8SemanticViolationError(f"INVALID_NODE_EDGE_KIND:{ekind}")
                    if src in SUPERSEDED_PACK28_NODES or dst in SUPERSEDED_PACK28_NODES:
                        raise Rule8SemanticViolationError(f"SUPERSEDED_NODE_IN_EDGE:{src}->{dst}")
                    if ekind in ("narrower_issue", "category_membership") and dst in heg_set:
                        raise Rule8SemanticViolationError(
                            f"RECURSIVE_ISSUE_LEAKAGE_INTO_PACK28_FORBIDDEN:{ekind}:{src}->{dst}"
                        )
                edges.append(
                    HarmonizerNodeEdge(
                        edge_id=str(after.get("id") or f"{src}->{dst}:{ekind}"),
                        src=src,
                        dst=dst,
                        kind=ekind,
                        reason=str(after.get("reason") or ""),
                        grade=str(after.get("grade") or "").strip(),
                    )
                )
            elif tbl == "memberships":
                var_id = str(after.get("var_id") or "").strip()
                if ":" not in var_id:
                    continue
                left, field_raw = var_id.rsplit(":", 1)
                survey_raw, edition_raw = (left.split("@", 1) + [""])[:2]
                survey = survey_raw.strip()
                edition = edition_raw.strip()
                field_name = field_raw.strip()
                canon_survey = canonical_harmonizer_survey_key(survey)
                fn_low = field_name.lower()
                node_id = str(after.get("node_id") or "").strip()
                force = str(after.get("force") or "direct").strip()
                reason = str(after.get("reason") or "")
                if enforce_rule8:
                    if node_id in SUPERSEDED_PACK28_NODES:
                        raise Rule8SemanticViolationError(f"SUPERSEDED_PACK28_NODE_MEMBERSHIP:{node_id}:{var_id}")
                    if force not in MEMBERSHIP_FORCES:
                        raise Rule8SemanticViolationError(f"BARRED_OR_UNKNOWN_MEMBERSHIP_FORCE:{force}:{var_id}")
                    if any(fn_low == pref or fn_low.startswith(pref) for pref in welzel_prefixes_low):
                        if force in ("direct", "possible_bridge"):
                            raise Rule8SemanticViolationError(
                                f"WELZEL_OR_MACRO_COMPOSITE_MUST_BE_DERIVED_OR_EXTERNAL_CONTEXT:{var_id}:{force}"
                            )
                    if node_id in heg_set and force == "direct" and (canon_survey, fn_low) in gate8b_canon:
                        raise Rule8SemanticViolationError(
                            f"GATE8B_UNDERDETERMINED_PREDICATE_FORBIDDEN_DIRECT_ON_PACK28:{survey}:{field_name}->{node_id}"
                        )
                mem = HarmonizerMembership(
                    var_id=var_id,
                    survey=survey,
                    edition=edition,
                    field_name=field_name,
                    node_id=node_id,
                    force=force,
                    grade=str(after.get("grade") or "AUTHOR_CANDIDATE").strip(),
                    reason=reason,
                    membership_id=str(after.get("id") or ""),
                )
                mems.append(mem)
                for k in dict.fromkeys((fn_low, f"{survey.lower()}:{fn_low}", f"{canon_survey}:{fn_low}")):
                    by_key.setdefault(k, []).append(mem)
            elif tbl == "comparisons":
                lv = str(after.get("left_var") or "").strip()
                rv = str(after.get("right_var") or "").strip()
                comp = HarmonizerComparison(
                    comparison_id=str(after.get("id") or ""),
                    left_var=lv,
                    right_var=rv,
                    kind=str(after.get("kind") or "").strip(),
                    reason=str(after.get("reason") or ""),
                    grade=str(after.get("grade") or "").strip(),
                    limits=str(after.get("limits") or ""),
                )
                comps.append(comp)
                if is_valid_discriminating_comparison(comp):
                    for vref in (lv, rv):
                        _, canon_sk = _var_lookup_keys(vref)
                        raw_survey = vref.rsplit(":", 1)[0].split("@", 1)[0].strip().lower()
                        fn_low = vref.rsplit(":", 1)[1].strip().lower()
                        for sk in dict.fromkeys((canon_sk, f"{raw_survey}:{fn_low}")):
                            comp_by_var.setdefault(sk, []).append(comp)

    if enforce_rule8:
        # Multi-hop transitive closure & cycle guard over recursive node_edges
        rec_adj: dict[str, set[str]] = {}
        for ed in edges:
            if ed.kind in ("narrower_issue", "category_membership"):
                rec_adj.setdefault(ed.src, set()).add(ed.dst)
        reachable_ancestors: dict[str, set[str]] = {}
        for start_node in rec_adj:
            seen_anc: set[str] = set()
            frontier = list(rec_adj.get(start_node, ()))
            while frontier:
                cur = frontier.pop()
                if cur == start_node:
                    raise Rule8SemanticViolationError(f"RECURSIVE_NODE_EDGE_CYCLE_FORBIDDEN:{start_node}")
                if cur in heg_set:
                    raise Rule8SemanticViolationError(
                        f"RECURSIVE_TRANSITIVE_ISSUE_LEAKAGE_INTO_PACK28_FORBIDDEN:{start_node}->>{cur}"
                    )
                if cur not in seen_anc:
                    seen_anc.add(cur)
                    frontier.extend(rec_adj.get(cur, ()))
            reachable_ancestors[start_node] = seen_anc

        # Block direct child membership transitively leaking into a node where the same variable is only possible_bridge
        possible_bridge_by_var: dict[str, set[str]] = {}
        for mem in mems:
            if mem.force == "possible_bridge":
                vkey = f"{canonical_harmonizer_survey_key(mem.survey)}:{mem.field_name.lower()}"
                possible_bridge_by_var.setdefault(vkey, set()).add(mem.node_id)
        for mem in mems:
            if mem.force == "direct" and mem.node_id in reachable_ancestors:
                vkey = f"{canonical_harmonizer_survey_key(mem.survey)}:{mem.field_name.lower()}"
                leaked = reachable_ancestors[mem.node_id] & possible_bridge_by_var.get(vkey, set())
                if leaked:
                    raise Rule8SemanticViolationError(
                        f"TRANSITIVE_DIRECT_TO_POSSIBLE_BRIDGE_LEAKAGE:{mem.var_id}:{mem.node_id}->>{sorted(leaked)[0]}"
                    )

        if require_bridge_comparisons:
            for mem in mems:
                if mem.force == "possible_bridge":
                    canon_sk = f"{canonical_harmonizer_survey_key(mem.survey)}:{mem.field_name.lower()}"
                    if not comp_by_var.get(canon_sk):
                        raise Rule8SemanticViolationError(
                            f"POSSIBLE_BRIDGE_MISSING_DISCRIMINATING_COMPARISON:{mem.var_id}->{mem.node_id}"
                        )

    ledger_summary: dict[str, Any] | None = None
    if ledger_path is not None:
        ldoc = json.loads(Path(ledger_path).read_text(encoding="utf-8"))
        const_nodes = tuple(str(n.get("id") or "") for n in ldoc.get("constitutive_pack28_nodes", ()))
        if enforce_rule8:
            if set(const_nodes) != heg_set or any(n in SUPERSEDED_PACK28_NODES for n in const_nodes):
                raise Rule8SemanticViolationError(f"R4_LEDGER_CONSTITUTIVE_NODES_MISMATCH:{const_nodes!r}")
            for s_entry in ldoc.get("surveys", ()):
                ncm = s_entry.get("node_coverage_matrix") or {}
                for nid, cell in ncm.items():
                    if nid in SUPERSEDED_PACK28_NODES:
                        raise Rule8SemanticViolationError(f"R4_LEDGER_SUPERSEDED_NODE:{nid}")
                    if cell.get("zero_salience_imputation_permitted") is not False:
                        raise Rule8SemanticViolationError(
                            f"R4_LEDGER_ZERO_SALIENCE_IMPUTATION_FORBIDDEN:{s_entry.get('survey')}:{nid}"
                        )
                    dims = cell.get("orthogonal_epistemic_dimensions") or {}
                    if set(dims.keys()) != set(R4_LEDGER_DIMENSIONS) or any(
                        not isinstance(dims[d], str) or not dims[d].strip() for d in R4_LEDGER_DIMENSIONS
                    ):
                        raise Rule8SemanticViolationError(
                            f"R4_LEDGER_DIMENSIONS_INCOMPLETE:{s_entry.get('survey')}:{nid}"
                        )
        ledger_summary = {
            "artifact_id": ldoc.get("artifact_id"),
            "schema_version": ldoc.get("schema_version"),
            "constitutive_pack28_nodes": const_nodes,
            "surveys_count": len(ldoc.get("surveys", ())),
        }

    return HarmonizerAuthorityBundle(
        nodes_by_id=nodes_by_id,
        node_edges=tuple(edges),
        memberships=tuple(mems),
        memberships_by_key={k: tuple(v) for k, v in by_key.items()},
        comparisons=tuple(comps),
        comparisons_by_var_key={k: tuple(v) for k, v in comp_by_var.items()},
        ledger_summary=ledger_summary,
    )


def load_harmonizer_memberships(delta_paths: Sequence[str | Path] = ()) -> dict[str, tuple[HarmonizerMembership, ...]]:
    """Index HARMONIZER delta JSON files (both 'changes' and 'deltas'/'rows') by lowercase field_name and 'survey:field'."""
    bundle = load_harmonizer_authority(delta_paths, enforce_rule8=False)
    return dict(bundle.memberships_by_key)


@dataclass(frozen=True)
class AxisEffectiveODSpec:
    source_id: str
    survey: str
    documentary_edition: str
    field_name: str
    question_id: str
    native_question_ref: ExactRef
    question_text: str
    response_state_by_code: Mapping[str, str]
    label_by_code: Mapping[str, str]
    substantive_codes: tuple[str, ...]
    special_codes: tuple[str, ...]
    effective_od_field_sha256: str
    authenticated_state_map_sha256: str
    d_record_slot_pin_sha256: str
    harmonizer_memberships: tuple[HarmonizerMembership, ...] = ()
    off_scale_substantive_codes: tuple[str, ...] = ()
    is_nominal_menu: bool = False

    @property
    def allowed_raw_codes(self) -> tuple[str, ...]:
        def _sort_key(c: str) -> tuple[int, int | str]:
            sc = parse_code_scalar(c)
            return (0, sc) if isinstance(sc, int) else (1, str(sc))
        return tuple(sorted(self.response_state_by_code.keys(), key=_sort_key))

    @property
    def domain_scalars(self) -> tuple[int | str, ...]:
        return tuple(parse_code_scalar(c) for c in self.allowed_raw_codes)

    def validate(self, projection_identity: str, *, held_fields: Iterable[str] = ()) -> None:
        held_lower = {f.lower() for f in held_fields}
        if self.field_name.lower() in held_lower or self.question_id.lower() in held_lower:
            raise RedAdjudicationHoldError(
                f"RED_ADJUDICATION_FIELD_HELD: axis {self.field_name!r} is held pending adjudication"
            )
        if not self.response_state_by_code:
            raise StateMapAuthenticationError(f"EMPTY_AXIS_DOMAIN:{self.field_name}")
        recomputed_map_sha = _canonical_sha({
            "question_id": self.question_id,
            "response_state_by_code": dict(sorted(self.response_state_by_code.items())),
            "label_by_code": dict(sorted(self.label_by_code.items())),
        })
        if recomputed_map_sha != self.authenticated_state_map_sha256:
            raise StateMapAuthenticationError(
                f"STATE_MAP_DIGEST_MISMATCH: axis {self.field_name!r} recomputed {recomputed_map_sha} != {self.authenticated_state_map_sha256}"
            )
        recomputed_slot_pin = _canonical_sha({
            "schema": SLOT_PIN_SCHEMA,
            "question_id": self.question_id,
            "effective_od_field_sha256": self.effective_od_field_sha256,
            "state_map_sha256": self.authenticated_state_map_sha256,
            "effective_alternatives": sorted(self.substantive_codes),
            "projection_identity": projection_identity,
        })
        if recomputed_slot_pin != self.d_record_slot_pin_sha256:
            raise StateMapAuthenticationError(
                f"D_RECORD_SLOT_PIN_MISMATCH: axis {self.field_name!r} recomputed {recomputed_slot_pin} != {self.d_record_slot_pin_sha256}"
            )


def compile_axis_spec_from_od(
    *,
    source_id: str,
    od_document: Mapping[str, Any],
    projection: Any,
    field_name: str,
    harmonizer_index: Mapping[str, Sequence[HarmonizerMembership]] | None = None,
    numeric_domain_fallback: tuple[int, int] | None = None,
    held_fields: Iterable[str] | None = None,
) -> AxisEffectiveODSpec:
    """Compile and cryptographically pin one axis directly from EffectiveOD + R157 projection."""
    active_holds = (
        DEFAULT_HELD_FIELDS_BY_WAVE.get(source_id, frozenset())
        if held_fields is None
        else frozenset(x.lower() for x in held_fields)
    )
    if field_name.lower() in {h.lower() for h in active_holds}:
        raise RedAdjudicationHoldError(
            f"RED_ADJUDICATION_FIELD_HELD: field {field_name!r} on {source_id} is held"
        )

    slot_map = {s.slot.name.lower(): s for s in projection.response_slots}
    slot = slot_map.get(field_name.lower())
    if slot is None:
        raise UniversalODCompilerError(f"FIELD_NOT_IN_R157_RESPONSE_SLOTS:{source_id}:{field_name}")

    native_qref = exact_ref(slot.question_binding.native_question_ref)
    fields_dict = od_document.get("fields") or {}
    od_key_map = {k.lower(): k for k in fields_dict}
    od_key = od_key_map.get(field_name.lower())
    if od_key is None:
        raise UniversalODCompilerError(f"FIELD_NOT_IN_EFFECTIVE_OD:{source_id}:{field_name}")

    f_entry = fields_dict[od_key]
    field_sha = _canonical_sha(f_entry)
    row = f_entry.get("row") or {}
    ans = f_entry.get("answer_space") or {}

    q_text = (
        str(row.get("effective_question_text") or "").strip()
        or str(row.get("question_text") or "").strip()
        or str(row.get("native_variable_label") or "").strip()
        or f"{source_id}:{od_key}"
    )

    sub_opts = _parse_pipe_options(
        row.get("effective_response_options_substantive") or row.get("response_options_substantive")
    )
    spc_opts = _parse_pipe_options(
        row.get("effective_response_options_special") or row.get("response_options_special")
    )

    nvl_raw = row.get("native_value_labels_json")
    nvl: dict[str, str] = {}
    if isinstance(nvl_raw, str) and nvl_raw.strip():
        parsed_nvl = json.loads(nvl_raw)
        if isinstance(parsed_nvl, Mapping):
            nvl = {str(parse_code_scalar(k)): str(v).strip() for k, v in parsed_nvl.items()}
    elif isinstance(nvl_raw, Mapping):
        nvl = {str(parse_code_scalar(k)): str(v).strip() for k, v in nvl_raw.items()}

    ssd_raw = row.get("special_state_dispositions_json")
    ssd: dict[str, str] = {}
    if isinstance(ssd_raw, str) and ssd_raw.strip():
        parsed_ssd = json.loads(ssd_raw)
        if isinstance(parsed_ssd, Mapping):
            ssd = {str(parse_code_scalar(k)): str(v) for k, v in parsed_ssd.items()}
    elif isinstance(ssd_raw, Mapping):
        ssd = {str(parse_code_scalar(k)): str(v) for k, v in ssd_raw.items()}

    # Support structured answer_space variants (R10/R2/SRC36 & SRC06 0035) if populated
    for ak in ("effective_alternatives", "effective_substantive", "substantive_or_flag"):
        if isinstance(ans.get(ak), Mapping):
            for k, v in ans[ak].items():
                ck = str(parse_code_scalar(k))
                lbl = v.get("label", str(v)) if isinstance(v, Mapping) else str(v)
                sub_opts.setdefault(ck, lbl)
    for ak in ("special_states", "effective_special", "semantic_special"):
        if isinstance(ans.get(ak), Mapping):
            for k, v in ans[ak].items():
                ck = str(parse_code_scalar(k))
                lbl = v.get("label", str(v)) if isinstance(v, Mapping) else str(v)
                spc_opts.setdefault(ck, lbl)

    state_by_code: dict[str, str] = {}
    label_by_code: dict[str, str] = {}

    for ck, lbl in sub_opts.items():
        state_by_code[ck] = "SUBSTANTIVE_RESPONSE"
        label_by_code[ck] = lbl or nvl.get(ck, ck)

    for ck, lbl in spc_opts.items():
        if ck not in state_by_code:
            use_lbl = lbl or nvl.get(ck, ck)
            state_by_code[ck] = _classify_special_label(use_lbl, ssd.get(ck))
            label_by_code[ck] = use_lbl

    for ck, lbl in nvl.items():
        if ck not in state_by_code:
            if ck in ssd:
                state_by_code[ck] = _classify_special_label(lbl, ssd[ck])
            else:
                low = lbl.lower()
                if any(tok in low for tok in ("don't know", "don’t know", "cant choose", "can't choose", "refus", "decline", "no answer", "not asked", "missing", "inapplicable", "not clear")):
                    state_by_code[ck] = _classify_special_label(lbl, None)
                else:
                    state_by_code[ck] = "SUBSTANTIVE_RESPONSE"
            label_by_code[ck] = lbl

    # Include declared numeric missing range tokens (e.g. WVS [-5..-1] where -1/-3 may be unlabeled in nvl)
    for ck in _expand_missing_declaration_codes(row.get("native_missing_declarations_json")):
        if ck not in state_by_code:
            lbl = nvl.get(ck, f"declared_missing_{ck}")
            state_by_code[ck] = _classify_special_label(lbl, ssd.get(ck, "NATIVE_USER_MISSING"))
            label_by_code[ck] = lbl

    # Documented numeric domain or caller-provided bounded integer range for continuous items (e.g. age)
    if not state_by_code or numeric_domain_fallback is not None:
        dnd_raw = row.get("documented_numeric_domain_json")
        if isinstance(dnd_raw, str) and dnd_raw.strip():
            try:
                dnd = json.loads(dnd_raw)
                if isinstance(dnd, Mapping) and "min" in dnd and "max" in dnd:
                    lo, hi = int(dnd["min"]), int(dnd["max"])
                    if lo <= hi and (hi - lo) <= 500:
                        for c in range(lo, hi + 1):
                            ck = str(c)
                            state_by_code.setdefault(ck, "SUBSTANTIVE_RESPONSE")
                            label_by_code.setdefault(ck, str(c))
            except Exception:
                pass
        if numeric_domain_fallback is not None:
            lo, hi = numeric_domain_fallback
            for c in range(int(lo), int(hi) + 1):
                ck = str(c)
                state_by_code.setdefault(ck, "SUBSTANTIVE_RESPONSE")
                label_by_code.setdefault(ck, str(c))

    if not state_by_code:
        raise UniversalODCompilerError(
            f"NO_DECLARED_CODED_DOMAIN_IN_OD:{source_id}:{od_key} (supply numeric_domain_fallback for unlabeled continuous fields)"
        )

    substantive_codes = tuple(sorted(c for c, st in state_by_code.items() if st == "SUBSTANTIVE_RESPONSE"))
    special_codes = tuple(sorted(c for c, st in state_by_code.items() if st != "SUBSTANTIVE_RESPONSE"))

    survey_name = str(od_document.get("survey") or source_id)
    doc_edition = str(od_document.get("selected_documentary_edition") or od_document.get("scientific_edition") or "R157")
    question_id = od_key

    map_sha = _canonical_sha({
        "question_id": question_id,
        "response_state_by_code": dict(sorted(state_by_code.items())),
        "label_by_code": dict(sorted(label_by_code.items())),
    })
    slot_pin_sha = _canonical_sha({
        "schema": SLOT_PIN_SCHEMA,
        "question_id": question_id,
        "effective_od_field_sha256": field_sha,
        "state_map_sha256": map_sha,
        "effective_alternatives": sorted(substantive_codes),
        "projection_identity": projection.cache_identity,
    })

    h_members: tuple[HarmonizerMembership, ...] = ()
    if harmonizer_index:
        h_members = tuple(
            harmonizer_index.get(f"{survey_name.lower()}:{od_key.lower()}")
            or harmonizer_index.get(od_key.lower())
            or ()
        )

    spec = AxisEffectiveODSpec(
        source_id=source_id,
        survey=survey_name,
        documentary_edition=doc_edition,
        field_name=od_key,
        question_id=question_id,
        native_question_ref=native_qref,
        question_text=q_text,
        response_state_by_code=dict(sorted(state_by_code.items())),
        label_by_code=dict(sorted(label_by_code.items())),
        substantive_codes=substantive_codes,
        special_codes=special_codes,
        effective_od_field_sha256=field_sha,
        authenticated_state_map_sha256=map_sha,
        d_record_slot_pin_sha256=slot_pin_sha,
        harmonizer_memberships=h_members,
    )
    spec.validate(projection.cache_identity, held_fields=active_holds)
    return spec


def compile_qualified_axis(
    spec: AxisEffectiveODSpec,
    *,
    positive_codes: Sequence[int | str] | None = None,
    negative_codes: Sequence[int | str] | None = None,
    contrast_mode: str = "substantive_polarity",
    shared_contrast: str | None = None,
) -> QualifiedAxis:
    """Compile a verified QualifiedAxis + mastra.inquiry.Reading from EffectiveOD + HARMONIZER.

    Zero hand-typed meanings and zero CRISJ/MINE3 dependency.
    Exhaustively and disjointly partitions spec.allowed_raw_codes into positive/negative
    so mastra.inquiry.Study._partition and Study._comparison succeed natively.
    """
    all_codes = list(spec.allowed_raw_codes)
    ordered_sub = [c for c in all_codes if spec.response_state_by_code[c] == "SUBSTANTIVE_RESPONSE"]
    ordered_dk_ref = [c for c in all_codes if spec.response_state_by_code[c] in ("DK", "REFUSAL")]

    if contrast_mode == "epistemic_nonresponse":
        chosen_pos = list(positive_codes) if positive_codes is not None else (ordered_dk_ref or list(spec.special_codes) or all_codes[:1])
        pos_list = [parse_code_scalar(c) for c in chosen_pos]
        default_contrast = "EFFECTIVE_OD_EPISTEMIC_NONRESPONSE_VS_SUBSTANTIVE_CONTRAST"
    else:
        if positive_codes is None and (spec.is_nominal_menu or spec.field_name.lower() in NOMINAL_MENU_FIELDS):
            raise Rule8SemanticViolationError(
                f"NOMINAL_MENU_REQUIRES_EXPLICIT_CODE_SELECTION:{spec.survey}:{spec.field_name}"
            )
        off_scale_set = {str(c) for c in spec.off_scale_substantive_codes}
        on_scale_sub = [c for c in ordered_sub if str(c) not in off_scale_set]
        if positive_codes is not None:
            pos_list = [parse_code_scalar(c) for c in positive_codes]
        elif len(on_scale_sub) >= 2:
            mid = max(1, len(on_scale_sub) // 2)
            pos_list = [parse_code_scalar(c) for c in on_scale_sub[:mid]]
        else:
            pos_list = [parse_code_scalar(c) for c in (on_scale_sub[:1] or ordered_sub[:1] or all_codes[:1])]
        default_contrast = "EFFECTIVE_OD_AFFIRMATIVE_POLARITY_VS_COMPLEMENT_CONTRAST"

    pos_strs = {str(x) for x in pos_list}
    if negative_codes is not None:
        neg_list = [parse_code_scalar(c) for c in negative_codes]
    else:
        neg_list = [parse_code_scalar(c) for c in all_codes if c not in pos_strs]

    pos_labels = [f"{c}={spec.label_by_code.get(str(c), str(c))}" for c in pos_list]
    neg_labels = [f"{c}={spec.label_by_code.get(str(c), str(c))}" for c in neg_list]

    h_tag = ""
    ancestry_tokens = [f"{spec.source_id}:{spec.field_name}"]
    if spec.harmonizer_memberships:
        m0 = spec.harmonizer_memberships[0]
        h_tag = f" [HARMONIZER node={m0.node_id} force={m0.force}: {m0.reason}]"
        ancestry_tokens.append(f"harmonizer:{m0.node_id}:{spec.source_id}:{spec.field_name}")

    meaning_text = (
        f"{spec.survey} {spec.field_name}: {spec.question_text}{h_tag} | "
        f"Positive=[{', '.join(pos_labels)}] | Negative=[{', '.join(neg_labels)}]"
    )
    contrast_text = shared_contrast or default_contrast
    reading = Reading(
        meaning=meaning_text,
        ancestry=tuple(ancestry_tokens),
        edition=f"{spec.survey}@{spec.documentary_edition[:16]}",
        positive=frozenset(canonical_json(c) for c in pos_list),
        contrast=contrast_text,
        negative=frozenset(canonical_json(c) for c in neg_list),
    )
    qual_ref = f"urn:rawlsing:od-slot-pin:{spec.source_id}:{spec.field_name}:sha256:{spec.d_record_slot_pin_sha256}"
    warrant = (
        f"EffectiveOD D-record slot pin {spec.d_record_slot_pin_sha256[:16]} "
        f"(state_map={spec.authenticated_state_map_sha256[:16]}, field={spec.effective_od_field_sha256[:16]})"
    )
    return QualifiedAxis(
        name=spec.field_name,
        ref=spec.native_question_ref,
        reading=reading,
        qualification_ref=qual_ref,
        warrant=warrant,
    )


def positive_projection_overlay(
    snapshot: AuthoritySnapshot,
    *,
    principal_decision_ref: ExactRef,
) -> AuthoritySnapshot:
    """Overlay principal authorization onto retained R157 DEFER projection authorities."""
    if type(snapshot) is not AuthoritySnapshot:
        raise UniversalODCompilerError("exact AuthoritySnapshot required")
    return AuthoritySnapshot(
        typed_state="ALLOW",
        authority_snapshot_refs=(),
        dependency_refs=(principal_decision_ref,),
        producer_replay_locator_or_reference_root=snapshot.producer_replay_locator_or_reference_root,
        authority_id=snapshot.authority_id,
        authority_version=snapshot.authority_version,
        authority_content_hash=snapshot.authority_content_hash,
        authority_kind=snapshot.authority_kind,
        decision_state="ALLOW",
        governed_operations=snapshot.governed_operations,
        governed_object_families=snapshot.governed_object_families,
        scope_envelope=dict(snapshot.scope_envelope),
        effective_time_or_interval=snapshot.effective_time_or_interval,
        parent_authority_refs=snapshot.parent_authority_refs,
        negative_limit_refs=snapshot.negative_limit_refs,
        supersession_refs=snapshot.supersession_refs,
        interpretation_semantics_fingerprint=snapshot.interpretation_semantics_fingerprint,
        replay_protocol_ref=snapshot.replay_protocol_ref,
    )


def _mint_scoped_authority(
    *,
    source_id: str,
    authority_id: str,
    kind: str,
    operation: str,
    families: tuple[str, ...],
    scope: Mapping[str, Any],
    principal_decision_ref: ExactRef,
) -> AuthoritySnapshot:
    content = semantic_hash({
        "schema": "PYAT_UNIVERSAL_RECORDED_RESPONSE_AUTHORITY@1",
        "source_id": source_id,
        "authority_id": authority_id,
        "authority_kind": kind,
        "operation": operation,
        "scope": dict(scope),
        "principal_decision_ref": principal_decision_ref.as_dict(),
    })
    replay_ref = ExactRef(
        "REPLAY_PROTOCOL",
        f"urn:rawlsing:{source_id.lower()}:universal:{authority_id}:replay",
        semantic_hash({
            "authority_id": authority_id,
            "scope": dict(scope),
            "principal_decision_ref": principal_decision_ref.as_dict(),
        }),
    )
    return AuthoritySnapshot(
        typed_state="ALLOW",
        authority_snapshot_refs=(),
        dependency_refs=(principal_decision_ref,),
        producer_replay_locator_or_reference_root=replay_ref,
        authority_id=authority_id,
        authority_version="1.0.0",
        authority_content_hash=content,
        authority_kind=kind,
        decision_state="ALLOW",
        governed_operations=(operation,),
        governed_object_families=families,
        scope_envelope=dict(scope),
        effective_time_or_interval="2026-12-22_PRINCIPAL_DECISION_CURRENT",
        parent_authority_refs=(),
        negative_limit_refs=(),
        supersession_refs=(),
        interpretation_semantics_fingerprint=content,
        replay_protocol_ref=replay_ref,
    )


@dataclass(frozen=True)
class QueryRecipeSpec:
    recipe_id: str
    axes: tuple[str, ...]
    condition_axis: str | None = None
    condition_codes: tuple[int | str, ...] | None = None


@dataclass(frozen=True)
class DiscoveryRuleSpec:
    rule_id: str
    condition_axis: str
    condition_codes: tuple[int | str, ...]
    target_axis: str
    validation_kind: str = "DISTRIBUTION_DIFFERS_FROM_BASELINE"


def compile_universal_multifield_workload(
    *,
    source_id: str,
    partition_key: str,
    projection: Any,
    release_identity: Any,
    physical_receipt: Any,
    axis_specs: Sequence[AxisEffectiveODSpec],
    query_recipes: Sequence[QueryRecipeSpec],
    discovery_rules: Sequence[DiscoveryRuleSpec] = (),
    principal_decision_ref: ExactRef,
    source_permission_ref: ExactRef,
    scientific_permission_refs: tuple[ExactRef, ...],
    source_factory_ref: ExactRef,
    host: str = "USER_LOCAL_MAC",
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
    held_fields: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Compile a complete multi-field F1-F4 + I05 NativeWorkload & universal recorded plan."""
    if not axis_specs or not query_recipes:
        raise UniversalODCompilerError("nonempty axis_specs and query_recipes required")

    active_holds = (
        DEFAULT_HELD_FIELDS_BY_WAVE.get(source_id, frozenset())
        if held_fields is None
        else frozenset(x.lower() for x in held_fields)
    )
    by_name: dict[str, AxisEffectiveODSpec] = {}
    for spec in axis_specs:
        spec.validate(projection.cache_identity, held_fields=active_holds)
        key = spec.field_name.lower()
        if key in by_name:
            raise UniversalODCompilerError(f"duplicate axis_spec: {spec.field_name}")
        by_name[key] = spec

    universe_ref = projection.universes[0].ref
    rel_dict = release_identity.as_dict() if hasattr(release_identity, "as_dict") else dict(release_identity)
    release_ref = exact_ref(rel_dict["release_ref"])
    replay_ref = exact_ref(rel_dict["replay_ref"])
    part_hash12 = hashlib.sha256(partition_key.encode("utf-8")).hexdigest()[:12]
    op = f"{source_id}-P{part_hash12}-UNIVERSAL-OD-MULTIFIELD"

    axes_payload = {
        spec.field_name: {
            "question_id": spec.question_id,
            "native_question_ref": spec.native_question_ref.as_dict(),
            "allowed_raw_codes": list(spec.allowed_raw_codes),
            "substantive_codes": list(spec.substantive_codes),
            "special_codes": list(spec.special_codes),
            "response_state_by_code": dict(spec.response_state_by_code),
            "label_by_code": dict(spec.label_by_code),
            "effective_od_field_sha256": spec.effective_od_field_sha256,
            "authenticated_state_map_sha256": spec.authenticated_state_map_sha256,
            "d_record_slot_pin_sha256": spec.d_record_slot_pin_sha256,
        }
        for spec in sorted(axis_specs, key=lambda s: s.field_name.lower())
    }

    scope = {
        "operation": op,
        "source_id": source_id,
        "partition_key": partition_key,
        "projection_identity": projection.cache_identity,
        "source_sha256": physical_receipt.source_sha256,
        "physical_sha256": physical_receipt.sha256,
        "source_universe_refs": [universe_ref.as_dict()],
        "release": release_ref.key,
        "replay": replay_ref.key,
        "host": host,
        "purpose": purpose,
        "principal_decision_ref": principal_decision_ref.as_dict(),
        "axes": sorted(axes_payload.keys()),
        "negative_limits": [
            "UNKNOWN_ROUTING_IS_NOT_ELIGIBILITY",
            "PHYSICAL_NONE_EXCLUDED_AND_SEPARATELY_TALLIED",
            "DISTINCT_DK_REFUSAL_SPECIAL_CODES_CONSERVED",
            "NO_WEIGHTS_OR_POPULATION_INFERENCE",
            "NO_EXTERNAL_EXPORT",
            "NO_MINE3_OR_CRISJ_FABRICATION",
        ],
    }

    source_auth = _mint_scoped_authority(
        source_id=source_id,
        authority_id=f"{op}-SOURCE",
        kind="SOURCE_SEMANTICS_TOPOLOGY",
        operation=op,
        families=(
            "EmpiricalUniverse@1.0.0",
            "RespondentEvent@1.0.0",
            "RoutingEligibilityFact@1.0.0",
            "EmpiricalPredicate@1.0.0",
            "EmpiricalQuerySpec@1.0.0",
            "EmpiricalFact@1.0.0",
        ),
        scope=scope,
        principal_decision_ref=principal_decision_ref,
    )
    routing_auth = _mint_scoped_authority(
        source_id=source_id,
        authority_id=f"{op}-ROUTING",
        kind="ROUTING_RISK_SET",
        operation=op,
        families=("RoutingEligibilityFact@1.0.0",),
        scope=scope,
        principal_decision_ref=principal_decision_ref,
    )
    query_auth = _mint_scoped_authority(
        source_id=source_id,
        authority_id=f"{op}-QUERY",
        kind="PREDICATE_GRAMMAR",
        operation=op,
        families=("EmpiricalFact@1.0.0", "EmpiricalPredicate@1.0.0", "EmpiricalQuerySpec@1.0.0"),
        scope=scope,
        principal_decision_ref=principal_decision_ref,
    )
    disc_snap = _mint_scoped_authority(
        source_id=source_id,
        authority_id=f"{op}-DISCOVERY",
        kind="DISCOVERY_FRONTIER",
        operation=op,
        families=("DiscoveryAuthority@1.0.0", "DiscoveryResultReceipt@1.0.0"),
        scope=scope,
        principal_decision_ref=principal_decision_ref,
    )

    ns_prefix = f"urn:rawlsing:{source_id.lower()}:p-{part_hash12}"
    transform_ref = ExactRef(
        "RECORDED_RESPONSE_TRANSFORM",
        f"{ns_prefix}:universal-recorded-transform",
        semantic_hash({"scope": scope, "axes": axes_payload, "release_identity": rel_dict}),
    )
    risk_set_ref = ExactRef(
        "RISK_SET",
        f"{ns_prefix}:per-target-recorded-membership",
        semantic_hash({
            "scope": scope,
            "policy": "PER_TARGET_OBSERVED__COMMON_ELIGIBLE_ON_JOINTS__PHYSICAL_MISSING_SEPARATE",
            "release_identity": rel_dict,
        }),
    )
    routing_rule_ref = ExactRef(
        "ROUTING_RULE",
        f"{ns_prefix}:per-target-recorded-rule",
        semantic_hash({"scope": scope, "transform_ref": transform_ref.as_dict()}),
    )
    response_state_semantics_ref = ExactRef(
        "RECORDED_RESPONSE_STATE_SEMANTICS",
        f"{ns_prefix}:raw-recorded-states",
        semantic_hash({"scope": scope, "transform_ref": transform_ref.as_dict()}),
    )
    measure_basis_ref = ExactRef(
        "MEASURE_BASIS",
        f"{ns_prefix}:raw",
        semantic_hash({"scope": scope, "measure": "RAW"}),
    )

    plan_body = {
        "schema": UNIVERSAL_PLAN_SCHEMA,
        "source_id": source_id,
        "partition_key": partition_key,
        "projection_identity": projection.cache_identity,
        "operation": op,
        "universe_ref": universe_ref.as_dict(),
        "source_sha256": physical_receipt.source_sha256,
        "release_ref": release_ref.as_dict(),
        "replay_ref": replay_ref.as_dict(),
        "axes": axes_payload,
        "held_fields": sorted(active_holds),
        "principal_decision_ref": principal_decision_ref.as_dict(),
        "source_authority_ref": source_auth.authority_ref.as_dict(),
        "routing_authority_ref": routing_auth.authority_ref.as_dict(),
        "query_authority_ref": query_auth.authority_ref.as_dict(),
        "transform_ref": transform_ref.as_dict(),
        "risk_set_ref": risk_set_ref.as_dict(),
        "routing_rule_ref": routing_rule_ref.as_dict(),
        "response_state_semantics_ref": response_state_semantics_ref.as_dict(),
        "measure_basis_ref": measure_basis_ref.as_dict(),
        "policy": "RECORDED_MEMBERSHIP__UNKNOWN_ROUTING_NOT_ELIGIBILITY__PHYSICAL_MISSING_SEPARATE",
    }
    plan_sha = semantic_hash(plan_body)
    plan_ref = ExactRef(
        "RECORDED_RESPONSE_PLAN",
        f"{ns_prefix}:plan:sha256:{plan_sha}",
        plan_sha,
    )
    plan = {**plan_body, "plan_ref": plan_ref.as_dict(), "plan_sha256": plan_sha}

    # All-respondents baseline branch predicate
    member_refs = tuple(sorted((exact_ref(r.ref) for r in projection.respondents), key=lambda r: r.key))
    membership_ref = ExactRef(
        "BRANCH_MEMBERSHIP",
        f"{ns_prefix}:all-respondents",
        semantic_hash({"respondents": [r.as_dict() for r in member_refs], "plan_ref": plan_ref.as_dict()}),
    )
    branch_replay_ref = ExactRef(
        "BRANCH_REPLAY",
        f"{ns_prefix}:all-respondents-replay",
        semantic_hash({"membership": membership_ref.as_dict(), "plan_ref": plan_ref.as_dict()}),
    )
    op_sem_ref = ExactRef(
        "OPERATOR_SEMANTICS",
        "BOOLEAN-AND-OR-NOT",
        semantic_hash({"operator": "BOOLEAN-AND-OR-NOT"}),
    )

    def _build_predicate(cond_axis: str | None, cond_codes: tuple[int | str, ...] | None, tag: str) -> EmpiricalPredicate:
        if cond_axis is None:
            ast = {
                "op": "LEAF",
                "leaf_type": "DERIVED_BRANCH_COHORT",
                "branch_definition_id": "BRANCH-RECORDED-ALL",
                "resolved_predicate_hash_or_exact_membership_ref": membership_ref.as_dict(),
                "parent_ancestry_ref": ExactRef("BRANCH_PARENT", membership_ref.object_id, membership_ref.content_hash).as_dict(),
                "branch_algorithm_authority_ref": query_auth.authority_ref.as_dict(),
                "branch_membership_replay_ref": branch_replay_ref.as_dict(),
                "branch_source_scope_ref": universe_ref.as_dict(),
                "exact_member_respondent_refs": [r.as_dict() for r in member_refs],
            }
        else:
            cspec = by_name[cond_axis.lower()]
            vals = [parse_code_scalar(c) for c in (cond_codes or ())]
            if not vals or not ({str(v) for v in vals} <= set(cspec.allowed_raw_codes)):
                raise UniversalODCompilerError(f"condition_codes {vals!r} outside allowed domain for {cspec.field_name}")
            ast = {
                "op": "LEAF",
                "leaf_type": "SURVEY_RESPONSE_EVENT",
                "empirical_universe_ref": universe_ref.as_dict(),
                "question_semantic_ref": cspec.native_question_ref.as_dict(),
                "component_or_event_selector_ref": ExactRef(
                    "EVENT_SELECTOR",
                    f"{ns_prefix}:{cspec.field_name}:any-occurrence",
                    semantic_hash({"question": cspec.native_question_ref.as_dict(), "plan_ref": plan_ref.as_dict()}),
                ).as_dict(),
                "response_value_or_state_ref": ExactRef(
                    "VALUE_REF",
                    f"{ns_prefix}:{cspec.field_name}:values:{tag}",
                    semantic_hash({"values": vals, "plan_ref": plan_ref.as_dict(), "tag": tag}),
                ).as_dict(),
                "response_topology_authority_ref": source_auth.authority_ref.as_dict(),
                "response_semantic_authority_ref": source_auth.authority_ref.as_dict(),
                "operator": "IN",
                "exact_values": vals,
            }
        pred_replay = ExactRef(
            "REPLAY_ROOT",
            f"{ns_prefix}:predicate-replay:{tag}",
            semantic_hash({"plan_ref": plan_ref.as_dict(), "tag": tag, "ast": ast}),
        )
        return make_empirical_predicate(
            predicate_ast=ast,
            typed_state="PREDICATE_RESOLVED_AUTHORIZED",
            authority_snapshot_refs=(query_auth.authority_ref,),
            dependency_refs=(principal_decision_ref, plan_ref),
            producer_replay_locator_or_reference_root=pred_replay,
            grammar_authority_ref=query_auth.authority_ref,
            coordinate_question_value_refs=(),
            risk_set_refs=(risk_set_ref,),
            scope_refs=(universe_ref,),
            same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
            operator_semantics_refs=(op_sem_ref,),
        )

    base_predicate = _build_predicate(None, None, "ALL")
    predicates_by_key: dict[str, EmpiricalPredicate] = {base_predicate.ref.key: base_predicate}
    queries_by_recipe: dict[str, EmpiricalQuerySpec] = {}
    requests_list: list[I03ExecutionRequest] = []

    included_states = sorted({"SUBSTANTIVE_RESPONSE", "DK", "REFUSAL", "SOURCE_SPECIFIC_SPECIAL"})

    for qspec in query_recipes:
        if not qspec.axes:
            raise UniversalODCompilerError(f"empty axes in recipe {qspec.recipe_id}")
        target_specs = [by_name[a.lower()] for a in qspec.axes]
        if len({s.native_question_ref.key for s in target_specs}) != len(target_specs):
            raise UniversalODCompilerError(f"duplicate target axis in recipe {qspec.recipe_id}")

        if qspec.condition_axis is None:
            pred = base_predicate
        else:
            pred = _build_predicate(qspec.condition_axis, qspec.condition_codes, f"recipe-{qspec.recipe_id}")
            predicates_by_key[pred.ref.key] = pred

        components = []
        for tspec in target_specs:
            dom = list(tspec.domain_scalars)
            dom_replay = ExactRef(
                "TARGET_DOMAIN",
                f"{ns_prefix}:{tspec.field_name}:domain",
                semantic_hash({"domain": dom, "plan_ref": plan_ref.as_dict(), "field": tspec.field_name}),
            )
            components.append({
                "target_ref": tspec.native_question_ref.as_dict(),
                "topology": "SCALAR_SINGULAR",
                "domain": dom,
                "target_domain_replay_ref": dom_replay.as_dict(),
                "topology_authority_refs": [source_auth.authority_ref.as_dict()],
                "response_semantic_authority_refs": [source_auth.authority_ref.as_dict()],
                "included_states": included_states,
            })

        risk_set_type = "COMMON_ELIGIBLE_RISK_SET" if len(target_specs) > 1 else "CUSTOM_GOVERNED_RISK_SET"
        q_op = op
        grain = {
            "source_scope_mode": "SINGLE_UNIVERSE",
            "measure_kind": "RAW",
            "risk_set_type": risk_set_type,
            "response_state_semantics_ref": response_state_semantics_ref.as_dict(),
            "recorded_transform_ref": transform_ref.as_dict(),
            "uncertainty_method_or_typed_state": "UNCERTAINTY_UNQUANTIFIED",
            "query_operation": q_op,
            "recipe_id": qspec.recipe_id,
            "recorded_response_plan_ref": plan_ref.as_dict(),
            "recorded_response_plan_sha256": plan_sha,
            "recorded_response_plan": dict(plan),
        }
        q_replay = ExactRef(
            "REPLAY_ROOT",
            f"{ns_prefix}:query-replay:{qspec.recipe_id}",
            semantic_hash({"plan_ref": plan_ref.as_dict(), "recipe_id": qspec.recipe_id, "predicate_ref": pred.ref.as_dict()}),
        )
        query = EmpiricalQuerySpec(
            typed_state="QUERY_AUTHORIZED_RESOLVABLE",
            authority_snapshot_refs=(query_auth.authority_ref,),
            dependency_refs=(pred.ref, principal_decision_ref, plan_ref),
            producer_replay_locator_or_reference_root=q_replay,
            target_refs=tuple(s.native_question_ref for s in target_specs),
            target_arity_and_topology={
                "arity": len(target_specs),
                "joint_order_semantics": "SEMANTIC_ORDERED",
                "components": components,
            },
            condition_predicate_ref=pred.ref,
            risk_set_ref=risk_set_ref,
            empirical_universe_refs=(universe_ref,),
            scope_refs=(universe_ref,),
            measure_basis_ref=measure_basis_ref,
            requested_output_grain=grain,
            query_authority_refs=(query_auth.authority_ref,),
        )
        queries_by_recipe[qspec.recipe_id] = query
        requests_list.append(I03ExecutionRequest(query.ref, pred.ref))

    # Optional I05 Exact Bounded Discovery compilation
    discoveries_list: list[DiscoveryAuthority] = []
    if discovery_rules:
        atoms = [{"atom_id": "ALL", "predicate_ref": base_predicate.ref, "kind": "BRANCH", "ancestry_refs": ()}]
        templates_by_id: dict[str, dict[str, Any]] = {}
        rules_built = []
        for dspec in discovery_rules:
            atom_pred = _build_predicate(dspec.condition_axis, dspec.condition_codes, f"disc-atom-{dspec.rule_id}")
            predicates_by_key[atom_pred.ref.key] = atom_pred
            atom_id = f"ATOM_{dspec.rule_id}"
            atoms.append({"atom_id": atom_id, "predicate_ref": atom_pred.ref, "kind": "RESPONSE", "ancestry_refs": ()})

            tspec = by_name[dspec.target_axis.lower()]
            # Reuse or build baseline unary query template for target_axis
            unary_q = next(
                (
                    q for q in queries_by_recipe.values()
                    if len(q.target_refs) == 1
                    and exact_ref(q.target_refs[0]) == tspec.native_question_ref
                    and exact_ref(q.condition_predicate_ref) == base_predicate.ref
                ),
                None,
            )
            if unary_q is None:
                raise UniversalODCompilerError(
                    f"discovery target {tspec.field_name!r} requires a baseline unary query recipe in query_recipes"
                )
            tpl_id = f"TPL_{tspec.field_name}"
            templates_by_id[tpl_id] = {"template_id": tpl_id, "query_ref": unary_q.ref}
            rules_built.append({
                "rule_id": dspec.rule_id,
                "family": "PAIR_RESPONSE_COTRAVEL",
                "form": "SINGLE_ATOM",
                "atom_ids": (atom_id,),
                "baseline_atom_id": "ALL",
                "query_template_id": tpl_id,
                "validation": {"kind": dspec.validation_kind},
            })

        grammar = {
            "schema": CANDIDATE_GRAMMAR_SCHEMA,
            "discovery_operation": op,
            "atoms": tuple(atoms),
            "query_templates": tuple(templates_by_id.values()),
            "rules": tuple(rules_built),
            "limits": {
                "maximum_conditioner_arity_K": 3,
                "maximum_target_arity_J": max(len(q.target_refs) for q in queries_by_recipe.values()),
            },
            "allow_empty_frontier": True,
        }
        g_digest = semantic_hash(grammar)
        grammar_ref = ExactRef("PRE553_I05_CANDIDATE_GRAMMAR", f"{ns_prefix}:i05-grammar:{g_digest}", g_digest)
        disc_obj = DiscoveryAuthority(
            typed_state="EXACT_BOUNDED_AUTHORIZED",
            authority_snapshot_refs=(disc_snap.authority_ref,),
            dependency_refs=(principal_decision_ref, plan_ref),
            producer_replay_locator_or_reference_root=ExactRef(
                "REPLAY_ROOT",
                f"{ns_prefix}:i05-authority-replay",
                semantic_hash({"grammar_ref": grammar_ref.as_dict(), "plan_ref": plan_ref.as_dict()}),
            ),
            candidate_grammar_ref=grammar_ref,
            candidate_universe_definition=grammar,
            source_universe_scope={"allowed_universe_refs": (universe_ref,)},
            risk_set_scope={"allowed_risk_set_refs": (risk_set_ref,)},
            topology_scope={"maximum_target_arity_J": grammar["limits"]["maximum_target_arity_J"]},
            measure_scope={"allowed_measure_kinds": ("RAW",)},
            support_rules={"minimum_raw_denominator": 1},
            validation_rules={"kinds": (
                "DISTRIBUTION_DIFFERS_FROM_BASELINE",
                "JOINT_NOT_PRODUCT_OF_MARGINALS",
                "CONDITIONAL_REVERSAL",
                "TARGET_CELL_SUPPORTED",
            )},
            coverage_claim=COVERAGE_CLAIM,
            pruning_contract={"kind": "NONE_EXACT_EVALUATE_ALL"},
            algorithm_identity_if_semantically_required="PRE553_I05_EXACT_BOUNDED_DISCOVERY@1.0.0",
            tie_order_rules="CANONICAL_CANDIDATE_HASH_ORDER",
            rng_policy_if_any="NONE",
            mode="EXACT_BOUNDED",
            candidate_scoring_or_ranking_rule_if_any={"kind": "NONE", "controls_frontier": False},
        )
        discoveries_list.append(disc_obj)

    overlaid_projection_authorities = tuple(
        positive_projection_overlay(a, principal_decision_ref=principal_decision_ref)
        for a in projection.authority_snapshots
    )
    extra_snaps = [source_auth, routing_auth, query_auth]
    if discoveries_list:
        extra_snaps.append(disc_snap)

    catalog = RuntimeObjectCatalog(
        (*overlaid_projection_authorities, *extra_snaps),
        tuple(predicates_by_key.values()),
        tuple(queries_by_recipe.values()),
        tuple(discoveries_list),
    )

    requests_tuple = tuple(requests_list)
    discovery_refs = tuple(d.ref for d in discoveries_list)
    jobs = operation_jobs(requests_tuple, discovery_refs)
    u_root = semantic_hash({"source_id": source_id, "partition_key": partition_key, "plan_sha256": plan_sha})
    frontier_root = semantic_hash({"jobs": jobs, "u_root": u_root})

    wave_identity = OriginalWaveIdentity(
        source_id,
        physical_receipt.source_sha256,
        projection.instrument_release_id,
        partition_key,
    )
    descriptor = canonical({
        "source_edition": physical_receipt.source_sha256,
        "native_item_ids": [s.field_name for s in axis_specs],
        "release_tag": projection.instrument_release_id,
        "routing_and_risk": {"policy": plan["policy"]},
        "carrier": {"kind": "COUNTRY_NUMERIC", "physical_sha256": physical_receipt.sha256},
        "country_and_population": {"source_id": source_id, "partition_key": partition_key},
        "weight_design_estimand": {"measure": "RAW"},
        "missing_and_occurrence_policy": {"dk_refusal_special": "CONSERVED_DISTINCT_RAW_CODES"},
        "target_conditioner_roles": {r.recipe_id: list(r.axes) for r in query_recipes},
    })

    workload = NativeWorkload(
        decision_ref=principal_decision_ref,
        source_factory_ref=source_factory_ref,
        descriptor=descriptor,
        projection=projection,
        catalog=catalog,
        requests=requests_tuple,
        discoveries=discovery_refs,
        original_u_root=u_root,
        expected_frontier_root=frontier_root,
        original_wave_identity=wave_identity,
    )
    issued_record = IssuedWorkloadRecord(
        decision_ref=principal_decision_ref,
        source_permission_ref=source_permission_ref,
        scientific_permission_refs=scientific_permission_refs,
        host=host,
        purpose=purpose,
        source_sha256=physical_receipt.source_sha256,
        envelope_sha256=semantic_hash(workload.envelope()),
        original_u_root=u_root,
        expected_frontier_root=frontier_root,
        expected_jobs=jobs,
        currentness="CURRENT_GRANTED",
        scope="ORIGINAL_SOURCE_GRANTED",
        original_wave_identity=wave_identity,
        native_universe_refs=(universe_ref,),
    )

    return {
        "plan": plan,
        "workload": workload,
        "issued_record": issued_record,
        "wave_identity": wave_identity,
        "queries_by_recipe": queries_by_recipe,
        "discoveries": tuple(discoveries_list),
        "axis_specs": {s.field_name: s for s in axis_specs},
    }


def write_country_issuance_bundle(
    compiled: Mapping[str, Any],
    *,
    output_dir: str | Path,
    physical_receipt: Any,
    release_identity: Any,
    product_root: str | Path | None = None,
    recipe_id: str = "UNIVERSAL_MULTIFIELD_BUNDLE",
    tranche_sha256: str | None = None,
) -> dict[str, Any]:
    """Write private (0600) packet, issued decision record, and optional result-use grant."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    os.chmod(out, 0o700)

    workload: NativeWorkload = compiled["workload"]
    record: IssuedWorkloadRecord = compiled["issued_record"]
    rel_dict = release_identity.as_dict() if hasattr(release_identity, "as_dict") else dict(release_identity)

    env = workload.envelope()
    env.pop("projection", None)
    packet_doc = {
        "schema": PACKET_SCHEMA,
        "physical_sha256": physical_receipt.sha256,
        "country_key": physical_receipt.country_key,
        "projection_identity": workload.projection.cache_identity,
        "release_identity": rel_dict,
        "decision_ref": workload.decision_ref.as_dict(),
        "envelope": env,
    }
    record_doc = material(record)

    def _write_private(filename: str, payload: Any) -> tuple[Path, str]:
        p = out / filename
        raw = canonical(payload)
        if p.exists():
            os.chmod(p, 0o600)
        p.write_bytes(raw)
        os.chmod(p, 0o600)
        return p, _sha256_bytes(raw)

    packet_path, packet_sha = _write_private("issued_packet.json", packet_doc)
    decision_path, decision_sha = _write_private("issued_decision.json", record_doc)

    bundle = {
        "packet_path": packet_path,
        "packet_sha256": packet_sha,
        "decision_path": decision_path,
        "decision_sha256": decision_sha,
    }

    if product_root is not None:
        plan_sha = compiled["plan"]["plan_sha256"]
        t_sha = tranche_sha256 or plan_sha
        r_sha = _canonical_sha({"recipe_id": recipe_id, "plan_sha256": plan_sha})
        recipe_binding = {
            "tranche_sha256": t_sha,
            "recipe_id": recipe_id,
            "recipe_sha256": r_sha,
        }
        result_use_doc = {
            "schema": RESULT_USE_SCHEMA,
            "result_store_root": str(Path(product_root).resolve()),
            "operations": ["LOCAL_RESULT_RETAIN", "LOCAL_RESULT_SERVE"],
            "currentness": "CURRENT_GRANTED",
            "export": "DENY",
            "recipe_binding": recipe_binding,
            "decision_ref": workload.decision_ref.as_dict(),
        }
        ru_path, ru_sha = _write_private("result_use_grant.json", result_use_doc)
        bundle["recipe_binding"] = recipe_binding
        bundle["result_use_path"] = ru_path
        bundle["result_use_sha256"] = ru_sha

    return bundle


def _select_events_for_targets(
    seq: Any,
    target_qrefs: Mapping[str, ExactRef],
    lane_cache: dict[int, dict[int, str]] | None = None,
) -> dict[str, list[Any]]:
    """Exact O(1) compact-lane-aware event extractor (zero id() aliasing, zero mappingproxy errors)."""
    found: dict[str, list[Any]] = {k: [] for k in target_qrefs}
    if hasattr(seq, "rows") and hasattr(seq, "lane"):
        rows = seq.rows
        lane = seq.lane
        selectors = lane.selectors
        if hasattr(selectors, "payloads") and hasattr(selectors, "codes"):
            lid = id(selectors)
            code_to_qkey = lane_cache.get(lid) if lane_cache is not None else None
            if code_to_qkey is None:
                target_identities = {
                    (qref.kind, qref.object_id, qref.content_hash): qkey
                    for qkey, qref in target_qrefs.items()
                }
                code_to_qkey = {}
                for code_idx, payload in enumerate(selectors.payloads):
                    if len(payload) > 1 and payload[1] in target_identities:
                        code_to_qkey[code_idx] = target_identities[payload[1]]
                if lane_cache is not None:
                    lane_cache[lid] = code_to_qkey
            codes = selectors.codes
            for row in rows:
                qk = code_to_qkey.get(codes[row])
                if qk is not None:
                    found[qk].append(lane.materialize(row))
            return found
        for row in rows:
            try:
                sel = selectors[row]
            except Exception:
                continue
            qref_raw = getattr(sel, "native_question_ref", None)
            if qref_raw is None:
                continue
            qk = exact_ref(qref_raw).key
            if qk in found:
                found[qk].append(lane.materialize(row))
        return found
    for ev in seq:
        qref_raw = getattr(ev, "native_question_ref", None)
        if qref_raw is None:
            continue
        qk = exact_ref(qref_raw).key
        if qk in found:
            found[qk].append(ev)
    return found


def inject_universal_recorded_index(
    repository: Any,
    release: Any,
    projection: Any,
    plan: Mapping[str, Any],
    *,
    catalog_authorities: Sequence[Any] = (),
) -> dict[str, Any]:
    """Install a multi-field EffectiveOD recorded-response I03 index into a fresh C11Repository.

    Verifies cryptographic D-record slot pins for every axis, preserves non-target
    coordinate facts intact, never mutates prepared sidecar or SQLite bytes, and
    resolves LIVE-RT-01..04 cleanly.
    """
    if not isinstance(plan, Mapping) or plan.get("schema") != UNIVERSAL_PLAN_SCHEMA:
        raise UniversalODCompilerError("exact PYAT_UNIVERSAL_EFFECTIVE_OD_PLAN@1 required")

    if "plan_sha256" not in plan or "plan_ref" not in plan:
        raise UniversalODCompilerError("PLAN_SHA256_TAMPERED:missing_plan_digest")
    recomputed_plan_sha = semantic_hash({k: v for k, v in plan.items() if k not in ("plan_ref", "plan_sha256")})
    plan_ref_checked = exact_ref(plan["plan_ref"], "plan_ref")
    if plan["plan_sha256"] != recomputed_plan_sha or plan_ref_checked.content_hash != recomputed_plan_sha:
        raise UniversalODCompilerError("PLAN_SHA256_TAMPERED")

    # Verify positive catalog authorities unconditionally before any cache hit or build (RVB-01)
    positive_auth_keys: set[str] = set()
    for auth in catalog_authorities:
        if isinstance(auth, AuthoritySnapshot):
            if auth.typed_state == "ALLOW" and auth.decision_state == "ALLOW":
                positive_auth_keys.add(auth.authority_ref.key)
        elif isinstance(auth, DiscoveryAuthority):
            if auth.typed_state == "EXACT_BOUNDED_AUTHORIZED":
                for sref in auth.authority_snapshot_refs:
                    positive_auth_keys.add(authority_ref(sref).key)

    source_ref = authority_ref(plan["source_authority_ref"], "source_authority_ref")
    routing_ref = authority_ref(plan["routing_authority_ref"], "routing_authority_ref")
    query_ref_auth = authority_ref(plan["query_authority_ref"], "query_authority_ref")
    if not catalog_authorities or not ({source_ref.key, routing_ref.key, query_ref_auth.key} <= positive_auth_keys):
        raise UniversalODCompilerError("REQUIRED_PLAN_AUTHORITIES_NOT_POSITIVE_IN_CATALOG")

    universe_ref = exact_ref(plan["universe_ref"], "universe_ref")
    transform_ref = exact_ref(plan["transform_ref"], "transform_ref")
    risk_set_ref = exact_ref(plan["risk_set_ref"], "risk_set_ref")
    routing_rule_ref = exact_ref(plan["routing_rule_ref"], "routing_rule_ref")
    proj_id = projection.cache_identity
    if plan.get("projection_identity") != proj_id:
        raise UniversalODCompilerError("PLAN_PROJECTION_IDENTITY_MISMATCH")

    held_lower = {str(h).lower() for h in plan.get("held_fields", ())}
    axes_cfg: dict[str, dict[str, Any]] = {}
    target_qrefs: dict[str, ExactRef] = {}

    for field_name, ainfo in sorted(plan["axes"].items()):
        if field_name.lower() in held_lower or str(ainfo["question_id"]).lower() in held_lower:
            raise RedAdjudicationHoldError(f"HELD_FIELD_IN_PLAN:{field_name}")
        recomputed_map_sha = _canonical_sha({
            "question_id": ainfo["question_id"],
            "response_state_by_code": dict(sorted(ainfo["response_state_by_code"].items())),
            "label_by_code": dict(sorted(ainfo["label_by_code"].items())),
        })
        if recomputed_map_sha != ainfo["authenticated_state_map_sha256"]:
            raise StateMapAuthenticationError(f"PLAN_STATE_MAP_TAMPERED:{field_name}")
        recomputed_pin = _canonical_sha({
            "schema": SLOT_PIN_SCHEMA,
            "question_id": ainfo["question_id"],
            "effective_od_field_sha256": ainfo["effective_od_field_sha256"],
            "state_map_sha256": ainfo["authenticated_state_map_sha256"],
            "effective_alternatives": sorted(ainfo["substantive_codes"]),
            "projection_identity": proj_id,
        })
        if recomputed_pin != ainfo["d_record_slot_pin_sha256"]:
            raise StateMapAuthenticationError(f"PLAN_SLOT_PIN_TAMPERED:{field_name}")

        qref = exact_ref(ainfo["native_question_ref"], f"native_question_ref:{field_name}")
        target_qrefs[qref.key] = qref
        axes_cfg[field_name] = {
            "qref": qref,
            "allowed_set": set(str(x) for x in ainfo["allowed_raw_codes"]),
            "state_map": dict(ainfo["response_state_by_code"]),
            "recorded_n": 0,
            "system_missing": 0,
            "inapplicable": 0,
            "absent": 0,
        }

    cache_key = (id(release), release.release_ref.key, universe_ref.key, plan["plan_sha256"])
    cached_pair = _RECORDED_RELEASE_INDEX_CACHE.get(cache_key)
    if cached_pair is not None and cached_pair[0] is release:
        _, cached_idx, cached_att, cached_receipt = cached_pair
        key = (release.release_ref, universe_ref)
        repository._i03_release_indices[key] = cached_idx
        repository._i03_index_attestations[key] = cached_att
        return dict(cached_receipt)

    base_index = _build_release_index(release, universe_ref)
    if base_index.universe.ref != universe_ref:
        raise UniversalODCompilerError("release index universe mismatch")

    events_by_respondent: dict[str, tuple[RespondentEvent, ...]] = {}
    routing_by_respondent: dict[str, tuple[RoutingEligibilityFact, ...]] = {}
    plan_sha = plan["plan_sha256"]
    lane_cache: dict[int, dict[int, str]] = {}

    for resp_key, respondent in sorted(base_index.respondents.items()):
        seq = base_index.events_by_respondent.get(resp_key, ())
        matched_by_qkey = _select_events_for_targets(seq, target_qrefs, lane_cache)
        resp_events: list[RespondentEvent] = []
        resp_routing: list[RoutingEligibilityFact] = []

        for field_name in sorted(axes_cfg.keys()):
            acfg = axes_cfg[field_name]
            qref: ExactRef = acfg["qref"]
            evs = matched_by_qkey[qref.key]
            if len(evs) > 1:
                raise UniversalODCompilerError(f"duplicate respondent occurrence for {field_name}")

            recorded_event: RespondentEvent | None = None
            raw_val: Any = None
            if evs:
                orig_ev = evs[0]
                raw_val = unwrap_raw_event_value(orig_ev.raw_response_value)
                orig_resp_state = getattr(orig_ev, "response_state", None)
                orig_typed_state = getattr(orig_ev, "typed_state", None)
                if isinstance(raw_val, bool):
                    raise UniversalODCompilerError(
                        f"UNDECLARED_RECORDED_RAW_CODE:{field_name}:{raw_val!r}"
                    )
                if raw_val is None:
                    acfg["system_missing"] += 1
                else:
                    mapped_state = acfg["state_map"].get(str(raw_val))
                    is_orig_inapp = orig_resp_state == "INAPPLICABLE" or orig_typed_state == "INAPPLICABLE"
                    if is_orig_inapp and mapped_state is not None and mapped_state != "INAPPLICABLE":
                        raise UniversalODCompilerError(
                            f"CONTRADICTORY_INAPPLICABLE_STATE_MAP:{field_name}:{raw_val!r}->{mapped_state}"
                        )
                    if is_orig_inapp or mapped_state == "INAPPLICABLE":
                        acfg["inapplicable"] += 1
                    else:
                        if str(raw_val) not in acfg["allowed_set"]:
                            raise UniversalODCompilerError(
                                f"UNDECLARED_RECORDED_RAW_CODE:{field_name}:{raw_val!r}"
                            )
                        raw_scalar = parse_code_scalar(raw_val)
                        sem_fields = dict(orig_ev.semantic_fields)
                        sem_fields.pop("typed_state", None)
                        sem_fields.pop("response_state", None)
                        sem_fields["multiplicity_order_rank_fields"] = normalize_single_occurrence_topology(
                            sem_fields.get("multiplicity_order_rank_fields")
                        )
                        sem_fields["raw_response_value"] = raw_scalar
                        sem_fields["response_state"] = "SUBSTANTIVE_RESPONSE"
                        sem_fields["canonical_response_value_if_authorized"] = None
                        sem_fields["value_transform_authority_ref"] = transform_ref
                        recorded_event = RespondentEvent(
                            typed_state="SUBSTANTIVE_RESPONSE",
                            authority_snapshot_refs=(source_ref,),
                            dependency_refs=(exact_ref(orig_ev.ref),),
                            producer_replay_locator_or_reference_root=transform_ref,
                            **sem_fields,
                        )
                        acfg["recorded_n"] += 1
                        resp_events.append(recorded_event)
            else:
                acfg["absent"] += 1

            r_state = "ELIGIBLE_APPLICABLE" if recorded_event is not None else "NOT_ELIGIBLE"
            dep = (recorded_event.ref,) if recorded_event is not None else ()
            m_replay = ExactRef(
                "MEMBER_SET_REPLAY",
                f"universal-{plan['source_id'].lower()}-{plan_sha[:16]}-{field_name}-{respondent.ref.content_hash[:16]}",
                semantic_hash({
                    "plan_sha256": plan_sha,
                    "field_name": field_name,
                    "respondent": respondent.ref.as_dict(),
                    "raw_code": raw_val,
                    "state": r_state,
                }),
            )
            resp_routing.append(
                RoutingEligibilityFact(
                    typed_state=r_state,
                    authority_snapshot_refs=(routing_ref,),
                    dependency_refs=dep,
                    producer_replay_locator_or_reference_root=transform_ref,
                    empirical_universe_ref=universe_ref,
                    scoped_respondent_ref=exact_ref(respondent.ref),
                    question_or_target_ref=qref,
                    risk_set_ref=risk_set_ref,
                    routing_rule_ref=routing_rule_ref,
                    applicability_state=r_state,
                    routing_state=r_state,
                    parent_predicate_refs=(),
                    member_set_replay_ref=m_replay,
                )
            )

        events_by_respondent[resp_key] = tuple(resp_events)
        routing_by_respondent[resp_key] = tuple(resp_routing)

    new_index = replace(
        base_index,
        events_by_respondent=MappingProxyType(events_by_respondent),
        routing_by_respondent=MappingProxyType(routing_by_respondent),
        routing_lookup=None,
    )
    key = (release.release_ref, universe_ref)
    att = _i03_index_attestation(new_index)
    repository._i03_release_indices[key] = new_index
    repository._i03_index_attestations[key] = att

    receipt_out = {
        "schema": "PYAT_UNIVERSAL_RECORDED_INDEX_RECEIPT@1",
        "plan_sha256": plan_sha,
        "source_id": plan["source_id"],
        "partition_key": plan["partition_key"],
        "release_ref": release.release_ref.as_dict(),
        "universe_ref": universe_ref.as_dict(),
        "axes_summary": {
            fn: {
                "recorded_occurrence_n": acfg["recorded_n"],
                "physical_missing_counts": {
                    "system_missing": acfg["system_missing"],
                    "inapplicable": acfg["inapplicable"],
                    "absent": acfg["absent"],
                },
            }
            for fn, acfg in sorted(axes_cfg.items())
        },
        "respondent_values_emitted": False,
    }
    if len(_RECORDED_RELEASE_INDEX_CACHE) >= 8:
        _RECORDED_RELEASE_INDEX_CACHE.clear()
    _RECORDED_RELEASE_INDEX_CACHE[cache_key] = (release, new_index, att, receipt_out)
    return dict(receipt_out)


# ===========================================================================
# Order 12 (R24) T09 & T11 — Selected-Edition Registrar Anti-Join Repair &
# 6-Domain Candidate Estate Requalification (0 ast.Assert, D-01..D-10 Hardened)
# ===========================================================================
from collections.abc import Mapping as _O12HMapping, Sequence as _O12HSequence
import os as _o12h_os
import tempfile as _o12h_tempfile
from types import MappingProxyType as _O12HProxy

T09_VALID_DISCREPANCY_CLASSES: tuple[str, ...] = (
    "CONSERVED",
    "REVIEWED_REBIND",
    "SUPERSEDED",
    "HELD",
)
T09_REPORTED_BASELINE_STALE_MEMBERSHIPS: int = 5631
T09_REPORTED_BASELINE_STALE_COMPARISONS: int = 986

T11_MANDATORY_SIX_DOMAINS: tuple[str, ...] = (
    "labor",
    "household",
    "care",
    "power",
    "recognition",
    "counterpatterns",
)
T11_MANDATORY_SIX_REM_TRACKS: tuple[str, ...] = (
    "REM-01",
    "REM-02",
    "REM-03",
    "REM-04",
    "REM-05",
    "REM-06",
)
T11_CANDIDATE_22_WAVES: tuple[str, ...] = (
    "SRC01", "SRC02", "SRC03", "SRC04", "SRC05", "SRC06", "SRC07", "SRC08",
    "SRC09", "SRC10", "SRC16", "SRC17", "SRC21", "SRC22", "SRC23", "SRC24",
    "SRC25", "SRC26", "SRC33", "SRC34", "SRC35", "SRC36",
)
T11_MAX_VARS_PER_BOUNDED_PACK: int = 180

_T11_RULE8_BANNED_TOKENS: tuple[str, ...] = (
    "psychological_float",
    "attitude_inheritance",
    "hegemony_score",
    "scalar_collapse",
    "outcome_propensity",
    "membership_count_target_only",
)


def _o12h_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise UniversalODCompilerError(f"{label} must be non-empty trimmed str")
    return v


def _o12h_hex64(v: Any, label: str) -> str:
    if type(v) is not str or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise UniversalODCompilerError(f"{label} must be lowercase hex64")
    return v


def _o12h_int(v: Any, label: str, *, min_value: int = 0) -> int:
    if type(v) is not int or v < min_value:
        raise UniversalODCompilerError(f"{label} must be strict int >= {min_value}")
    return v


def _o12h_seq(v: Any, label: str, *, allow_empty: bool = False) -> tuple[Any, ...]:
    if isinstance(v, (str, bytes)) or not isinstance(v, _O12HSequence):
        raise UniversalODCompilerError(f"{label} must be non-str Sequence")
    out = tuple(v)
    if not allow_empty and not out:
        raise UniversalODCompilerError(f"{label} must be non-empty Sequence")
    return out


def _o12h_freeze(obj: Any, label: str = "value") -> Any:
    if obj is None or type(obj) is bool or type(obj) is int or type(obj) is str:
        return obj
    if type(obj) is float:
        raise UniversalODCompilerError(f"{label} cannot contain float")
    if isinstance(obj, _O12HMapping):
        out: dict[str, Any] = {}
        for k in sorted(obj.keys(), key=lambda x: str(x)):
            ks = _o12h_token(k, f"{label}.key")
            out[ks] = _o12h_freeze(obj[k], f"{label}.{ks}")
        return _O12HProxy(out)
    if isinstance(obj, (list, tuple)):
        return tuple(_o12h_freeze(x, label) for x in obj)
    raise UniversalODCompilerError(f"unsupported container in {label}: {type(obj).__name__}")


def _o12h_unfreeze(obj: Any) -> Any:
    if isinstance(obj, _O12HMapping):
        return {k: _o12h_unfreeze(obj[k]) for k in sorted(obj.keys())}
    if isinstance(obj, (list, tuple)):
        return [_o12h_unfreeze(x) for x in obj]
    return obj


def _o12h_no_symlink_chain(path: Path) -> Path:
    cur = path
    while True:
        if cur.is_symlink():
            raise UniversalODCompilerError(f"symlink forbidden in custody path: {cur}")
        if cur == cur.parent:
            break
        cur = cur.parent
    return path


def _o12h_snapshot_name(value: str) -> str:
    name = _o12h_token(value, "snapshot_id")
    if name in (".", "..") or any(c in name for c in ("/", "\\", "\x00")):
        raise UniversalODCompilerError("T09 snapshot_id must be a local name")
    return name


def _o12h_atomic_write_bytes(path: Path, raw: bytes) -> None:
    _o12h_no_symlink_chain(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True)
    _o12h_no_symlink_chain(path)
    fd, tmp_s = _o12h_tempfile.mkstemp(prefix=".tmp_o12h_", dir=str(path.parent))
    tmp_p = Path(tmp_s)
    try:
        with _o12h_os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            _o12h_os.fsync(f.fileno())
        _o12h_os.replace(tmp_p, path)
    except BaseException:
        tmp_p.unlink(missing_ok=True)
        raise


def _o12h_norm_principal(p: Any, label: str) -> str:
    s = _o12h_token(p, label)
    return s.casefold().replace("-", "_").replace(" ", "_")


@dataclass(frozen=True)
class SelectedEditionDiscrepancyRecord:
    row_kind: str
    row_id: str
    source_id: str
    row_edition_id: str
    selected_edition_id: str
    is_orphaned: bool
    classification: str
    target_edition_or_null: str | None
    relation_effect_id: str
    review_authority_ref: str | None

    def __post_init__(self) -> None:
        if self.row_kind not in ("MEMBERSHIP", "COMPARISON"):
            raise UniversalODCompilerError(f"T09 invalid row_kind {self.row_kind!r}")
        _o12h_token(self.row_id, "T09.row_id")
        _o12h_token(self.source_id, "T09.source_id")
        _o12h_token(self.row_edition_id, "T09.row_edition_id")
        _o12h_token(self.selected_edition_id, "T09.selected_edition_id")
        if type(self.is_orphaned) is not bool:
            raise UniversalODCompilerError("T09.is_orphaned must be strict bool")
        if self.classification not in T09_VALID_DISCREPANCY_CLASSES:
            raise UniversalODCompilerError(f"T09 invalid classification {self.classification!r}")
        _o12h_token(self.relation_effect_id, "T09.relation_effect_id")
        if self.classification == "CONSERVED":
            if self.review_authority_ref is not None:
                raise UniversalODCompilerError("T09 CONSERVED row cannot carry a resolution")
            if self.is_orphaned or self.row_edition_id != self.selected_edition_id:
                raise UniversalODCompilerError("T09 CONSERVED row cannot be orphaned or stale")
            if self.target_edition_or_null != self.selected_edition_id:
                raise UniversalODCompilerError("T09 CONSERVED target_edition_or_null must match selected_edition_id")
        elif self.classification == "REVIEWED_REBIND":
            if self.review_authority_ref is None:
                raise UniversalODCompilerError("T09 REVIEWED_REBIND requires review_authority_ref")
            _o12h_hex64(self.review_authority_ref, "T09.review_authority_ref")
            if self.target_edition_or_null != self.selected_edition_id:
                raise UniversalODCompilerError("T09 REVIEWED_REBIND must bind to selected_edition_id")
        elif self.classification == "SUPERSEDED":
            if self.review_authority_ref is None:
                raise UniversalODCompilerError("T09 SUPERSEDED requires review_authority_ref")
            _o12h_hex64(self.review_authority_ref, "T09.review_authority_ref")
            if self.target_edition_or_null is not None:
                raise UniversalODCompilerError("T09 SUPERSEDED row must have target_edition_or_null=None")
        else:
            if self.target_edition_or_null is not None:
                raise UniversalODCompilerError("T09 HELD row cannot activate target_edition_or_null")
            if self.review_authority_ref is not None:
                _o12h_hex64(self.review_authority_ref, "T09.review_authority_ref")


@dataclass(frozen=True)
class HarmonizerSelectedEditionRepairSnapshot:
    snapshot_id: str
    immutable_baseline_sha256: str
    staged_snapshot_sha256: str
    pointer_sha256: str
    reported_baseline_stale_memberships: int
    reported_baseline_stale_comparisons: int
    reconciled_stale_memberships: int
    reconciled_stale_comparisons: int
    active_stale_rows_after_repair: int
    active_orphan_rows_after_repair: int
    preserved_relation_effects: tuple[str, ...]
    classification_counts: _O12HMapping[str, int]
    discrepancies: tuple[SelectedEditionDiscrepancyRecord, ...]
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        _o12h_snapshot_name(self.snapshot_id)
        _o12h_hex64(self.immutable_baseline_sha256, "T09.immutable_baseline_sha256")
        _o12h_hex64(self.staged_snapshot_sha256, "T09.staged_snapshot_sha256")
        _o12h_hex64(self.pointer_sha256, "T09.pointer_sha256")
        if self.immutable_baseline_sha256 == self.staged_snapshot_sha256:
            raise UniversalODCompilerError("T09 staged snapshot must not overwrite immutable baseline digest")
        _o12h_int(self.reported_baseline_stale_memberships, "reported_baseline_stale_memberships")
        _o12h_int(self.reported_baseline_stale_comparisons, "reported_baseline_stale_comparisons")
        _o12h_int(self.reconciled_stale_memberships, "reconciled_stale_memberships")
        _o12h_int(self.reconciled_stale_comparisons, "reconciled_stale_comparisons")
        if (
            self.reported_baseline_stale_memberships != T09_REPORTED_BASELINE_STALE_MEMBERSHIPS
            or self.reported_baseline_stale_comparisons != T09_REPORTED_BASELINE_STALE_COMPARISONS
            or self.reconciled_stale_memberships != T09_REPORTED_BASELINE_STALE_MEMBERSHIPS
            or self.reconciled_stale_comparisons != T09_REPORTED_BASELINE_STALE_COMPARISONS
        ):
            raise UniversalODCompilerError("T09 baseline 5,631 memberships and 986 comparisons reconciliation mismatch")
        if type(self.active_stale_rows_after_repair) is not int or self.active_stale_rows_after_repair != 0:
            raise UniversalODCompilerError("T09 repaired snapshot must have zero active stale rows")
        if type(self.active_orphan_rows_after_repair) is not int or self.active_orphan_rows_after_repair != 0:
            raise UniversalODCompilerError("T09 repaired snapshot must have zero active orphan rows")

        effs = tuple(_o12h_token(x, "preserved_relation_effect") for x in _o12h_seq(self.preserved_relation_effects, "preserved_relation_effects"))
        discs = tuple(_o12h_seq(self.discrepancies, "discrepancies"))
        if any(type(d) is not SelectedEditionDiscrepancyRecord for d in discs):
            raise UniversalODCompilerError("T09 discrepancies must contain SelectedEditionDiscrepancyRecord items")
        if len({(d.row_kind, d.row_id) for d in discs}) != len(discs):
            raise UniversalODCompilerError("T09 duplicate discrepancy (row_kind, row_id)")
        active = {d.relation_effect_id for d in discs if d.classification in ("CONSERVED", "REVIEWED_REBIND")}
        if effs != tuple(sorted(active)):
            raise UniversalODCompilerError("T09 effect inventory disagrees with selected rows")
        object.__setattr__(self, "preserved_relation_effects", effs)
        object.__setattr__(self, "discrepancies", discs)

        exp_counts = {c: sum(1 for d in discs if d.classification == c) for c in T09_VALID_DISCREPANCY_CLASSES}
        if (not isinstance(self.classification_counts, _O12HMapping)
                or any(type(n) is not int for n in self.classification_counts.values())
                or dict(self.classification_counts) != exp_counts):
            raise UniversalODCompilerError("T09 classification_counts mismatch")
        object.__setattr__(self, "classification_counts", _O12HProxy(exp_counts))

        pay = {
            "schema": "HARMONIZER_T09_SELECTED_EDITION_REPAIR_SNAPSHOT@1.0.0",
            "snapshot_id": self.snapshot_id,
            "immutable_baseline_sha256": self.immutable_baseline_sha256,
            "staged_snapshot_sha256": self.staged_snapshot_sha256,
            "pointer_sha256": self.pointer_sha256,
            "reported_baseline_stale_memberships": self.reported_baseline_stale_memberships,
            "reported_baseline_stale_comparisons": self.reported_baseline_stale_comparisons,
            "reconciled_stale_memberships": self.reconciled_stale_memberships,
            "reconciled_stale_comparisons": self.reconciled_stale_comparisons,
            "active_stale_rows_after_repair": 0,
            "active_orphan_rows_after_repair": 0,
            "preserved_relation_effects": list(effs),
            "classification_counts": exp_counts,
            "discrepancies_digest": _canonical_sha([
                [
                    d.row_kind, d.row_id, d.source_id, d.row_edition_id, d.selected_edition_id,
                    d.is_orphaned, d.classification, d.target_edition_or_null, d.relation_effect_id,
                    d.review_authority_ref,
                ]
                for d in discs
            ]),
        }
        ej = _canonical_bytes(pay).decode("utf-8")
        eh = _canonical_sha(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise UniversalODCompilerError("T09 payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise UniversalODCompilerError("T09 content_hash mismatch")


def repair_selected_edition_registrar_joins(
    *,
    staging_dir: Path,
    baseline_db_path: Path,
    snapshot_id: str,
    survey_selection: _O12HMapping[str, str],
    membership_rows: _O12HSequence[_O12HMapping[str, Any]],
    comparison_rows: _O12HSequence[_O12HMapping[str, Any]],
    wave_stale_ledger_rows: _O12HSequence[_O12HMapping[str, Any]],
    rebind_resolutions: _O12HMapping[str, _O12HMapping[str, Any]] | None = None,
    verify_clean_only: bool = False,
) -> HarmonizerSelectedEditionRepairSnapshot:
    """T09: Anti-join selected editions (including non-orphaned stale rows), reconcile 5,631/986 baseline, and stage reversible snapshot leaving old DB immutable."""
    if type(verify_clean_only) is not bool:
        raise UniversalODCompilerError("T09 verify_clean_only must be strict bool")
    snap_id = _o12h_snapshot_name(snapshot_id)
    if not isinstance( baseline_db_path, Path ):
        baseline_db_path = Path(baseline_db_path)
    if not isinstance(staging_dir, Path):
        staging_dir = Path(staging_dir)
    _o12h_no_symlink_chain(baseline_db_path)
    _o12h_no_symlink_chain(staging_dir)
    if not baseline_db_path.is_file():
        raise UniversalODCompilerError("T09 immutable baseline_db_path must exist as regular file")
    snap_path = staging_dir / f"{snap_id}.snapshot.json"
    pointer_path = staging_dir / "ACTIVE_HARMONIZER_POINTER.json"
    for target in (snap_path, pointer_path):
        _o12h_no_symlink_chain(target)
        if target.exists() and (not target.is_file() or target.samefile(baseline_db_path)):
            raise UniversalODCompilerError("T09 staging target conflicts with immutable baseline or regular-file custody")

    baseline_bytes_before = baseline_db_path.read_bytes()
    baseline_sha = _sha256_bytes(baseline_bytes_before)

    if not isinstance(survey_selection, _O12HMapping) or not survey_selection:
        raise UniversalODCompilerError("T09 survey_selection must be non-empty Mapping")
    sel_map = {_o12h_token(k, "survey_selection.source_id"): _o12h_token(v, "survey_selection.edition_id") for k, v in survey_selection.items()}

    # Reconcile reported 5,631 stale memberships and 986 stale comparisons across baseline wave ledger
    ledger_seq = _o12h_seq(wave_stale_ledger_rows, "wave_stale_ledger_rows")
    stale_mem_total = 0
    stale_cmp_total = 0
    seen_wave_ids: set[str] = set()
    wave_counts = {}
    for wrow in ledger_seq:
        if not isinstance(wrow, _O12HMapping):
            raise UniversalODCompilerError("T09 wave_stale_ledger_row must be Mapping")
        wid = _o12h_token(wrow.get("id"), "wave_ledger.id")
        if wid in seen_wave_ids:
            raise UniversalODCompilerError(f"T09 duplicate wave_ledger id {wid}")
        seen_wave_ids.add(wid)
        # The offline plan encodes unspecified zero counts as empty CSV cells.
        sm = wrow.get("reported_stale_memberships")
        sc = wrow.get("reported_stale_comparisons")
        sm = _o12h_int(0 if sm == "" else sm, f"{wid}.reported_stale_memberships")
        sc = _o12h_int(0 if sc == "" else sc, f"{wid}.reported_stale_comparisons")
        stale_mem_total += sm
        stale_cmp_total += sc
        wave_counts[wid] = [sm, sc]
    if seen_wave_ids != {f"SRC{i:02d}" for i in range(1, 37)} or not set(sel_map) <= seen_wave_ids:
        raise UniversalODCompilerError("T09 incomplete wave ledger or selection outside the estate")
    if stale_mem_total != T09_REPORTED_BASELINE_STALE_MEMBERSHIPS or stale_cmp_total != T09_REPORTED_BASELINE_STALE_COMPARISONS:
        raise UniversalODCompilerError(
            f"T09 stale ledger totals ({stale_mem_total}, {stale_cmp_total}) != ({T09_REPORTED_BASELINE_STALE_MEMBERSHIPS}, {T09_REPORTED_BASELINE_STALE_COMPARISONS})"
        )

    res_map: dict[str, _O12HMapping[str, Any]] = {}
    if rebind_resolutions is not None:
        if not isinstance(rebind_resolutions, _O12HMapping):
            raise UniversalODCompilerError("T09 rebind_resolutions must be Mapping")
        for rk, rv in rebind_resolutions.items():
            if not isinstance(rv, _O12HMapping):
                raise UniversalODCompilerError("T09 resolution entry must be Mapping")
            res_map[_o12h_token(rk, "resolution_row_id")] = rv

    mem_seq = _o12h_seq(membership_rows, "membership_rows")
    cmp_seq = _o12h_seq(comparison_rows, "comparison_rows")

    discrepancies: list[SelectedEditionDiscrepancyRecord] = []
    active_repaired_rows: list[dict[str, Any]] = []
    required_valid_effects: set[tuple[str, str]] = set()
    preserved_effects: set[tuple[str, str]] = set()
    resolved_ids: set[str] = set()
    seen_rows: set[tuple[str, str]] = set()
    selected_counts = {wid: [0, 0] for wid in sel_map}

    for rkind, seq in (("MEMBERSHIP", mem_seq), ("COMPARISON", cmp_seq)):
        for raw_row in seq:
            if not isinstance(raw_row, _O12HMapping):
                raise UniversalODCompilerError(f"T09 {rkind} row must be Mapping")
            rid = _o12h_token(raw_row.get("row_id"), f"{rkind}.row_id")
            if (rkind, rid) in seen_rows:
                raise UniversalODCompilerError("T09 duplicate discrepancy (row_kind, row_id)")
            seen_rows.add((rkind, rid))
            sid = _o12h_token(raw_row.get("source_id"), f"{rkind}.source_id")
            red = _o12h_token(raw_row.get("edition_id"), f"{rkind}.edition_id")
            eff = _o12h_token(raw_row.get("relation_effect_id"), f"{rkind}.relation_effect_id")
            known_editions_raw = raw_row.get("known_source_editions", (red,))
            known_eds = {_o12h_token(x, "known_edition") for x in _o12h_seq(known_editions_raw, "known_source_editions")}
            if sid not in sel_map:
                raise UniversalODCompilerError(f"T09 row {rid} references unselected source {sid}")
            sel_ed = sel_map[sid]
            is_orphan = red not in known_eds
            is_stale = red != sel_ed
            valid_on_selected = bool(raw_row.get("valid_on_selected_wave", not is_orphan))
            if type(raw_row.get("valid_on_selected_wave", True)) is not bool:
                raise UniversalODCompilerError("T09 valid_on_selected_wave must be strict bool")
            if valid_on_selected and not is_stale and not is_orphan:
                required_valid_effects.add((sid, eff))

            if not is_orphan and not is_stale:
                rec = SelectedEditionDiscrepancyRecord(
                    row_kind=rkind,
                    row_id=rid,
                    source_id=sid,
                    row_edition_id=red,
                    selected_edition_id=sel_ed,
                    is_orphaned=False,
                    classification="CONSERVED",
                    target_edition_or_null=sel_ed,
                    relation_effect_id=eff,
                    review_authority_ref=None,
                )
                discrepancies.append(rec)
                active_repaired_rows.append({
                    "row_kind": rkind, "row_id": rid, "source_id": sid,
                    "edition_id": sel_ed, "relation_effect_id": eff,
                })
                preserved_effects.add((sid, eff))
            else:
                selected_counts[sid][0 if rkind == "MEMBERSHIP" else 1] += 1
                if rid in resolved_ids:
                    raise UniversalODCompilerError("T09 ambiguous resolution row_id across row kinds")
                resolved_ids.add(rid)
                if verify_clean_only:
                    # Negative control: even 0 orphans with 1 stale edition fails clean verification!
                    raise UniversalODCompilerError(
                        f"T09_STALE_OR_ORPHAN_EDITION_DETECTED:{rkind}:{rid}:row={red}!=selected={sel_ed}:orphan={is_orphan}"
                    )
                res = res_map.get(rid)
                if res is None:
                    raise UniversalODCompilerError(f"T09 unresolved stale/orphan row {rid} lacks explicit disposition")
                cls_name = _o12h_token(res.get("classification"), f"{rid}.classification")
                if cls_name == "CONSERVED":
                    raise UniversalODCompilerError(f"T09 stale/orphan row {rid} cannot be classified CONSERVED")
                auth_ref = res.get("review_authority_ref")
                target = sel_ed if cls_name == "REVIEWED_REBIND" else None
                if (res.get("target_edition_or_null", target) != target
                        or res.get("source_id", sid) != sid or res.get("row_kind", rkind) != rkind
                        or res.get("selected_edition_id", sel_ed) != sel_ed):
                    raise UniversalODCompilerError("T09 resolution does not cover this selected edition and row")
                if target is not None and target not in known_eds:
                    raise UniversalODCompilerError("T09 reviewed target edition absent from known editions")
                if cls_name == "REVIEWED_REBIND":
                    rec = SelectedEditionDiscrepancyRecord(
                        row_kind=rkind,
                        row_id=rid,
                        source_id=sid,
                        row_edition_id=red,
                        selected_edition_id=sel_ed,
                        is_orphaned=is_orphan,
                        classification="REVIEWED_REBIND",
                        target_edition_or_null=sel_ed,
                        relation_effect_id=eff,
                        review_authority_ref=_o12h_hex64(auth_ref, f"{rid}.review_authority_ref"),
                    )
                    discrepancies.append(rec)
                    active_repaired_rows.append({
                        "row_kind": rkind, "row_id": rid, "source_id": sid,
                        "edition_id": sel_ed, "relation_effect_id": eff,
                    })
                    preserved_effects.add((sid, eff))
                elif cls_name == "SUPERSEDED":
                    if valid_on_selected and res.get("replacement_effect_preserved") is not True:
                        raise UniversalODCompilerError(f"T09 SUPERSEDED row {rid} dropped valid relation effect {eff}")
                    rec = SelectedEditionDiscrepancyRecord(
                        row_kind=rkind,
                        row_id=rid,
                        source_id=sid,
                        row_edition_id=red,
                        selected_edition_id=sel_ed,
                        is_orphaned=is_orphan,
                        classification="SUPERSEDED",
                        target_edition_or_null=None,
                        relation_effect_id=eff,
                        review_authority_ref=_o12h_hex64(auth_ref, f"{rid}.review_authority_ref"),
                    )
                    discrepancies.append(rec)
                elif cls_name == "HELD":
                    if valid_on_selected:
                        required_valid_effects.add((sid, eff))
                    rec = SelectedEditionDiscrepancyRecord(
                        row_kind=rkind,
                        row_id=rid,
                        source_id=sid,
                        row_edition_id=red,
                        selected_edition_id=sel_ed,
                        is_orphaned=is_orphan,
                        classification="HELD",
                        target_edition_or_null=None,
                        relation_effect_id=eff,
                        review_authority_ref=_o12h_hex64(auth_ref, f"{rid}.review_authority_ref") if auth_ref is not None else None,
                    )
                    discrepancies.append(rec)
                else:
                    raise UniversalODCompilerError(f"T09 invalid discrepancy classification {cls_name!r}")

    if set(res_map) != resolved_ids:
        raise UniversalODCompilerError("T09 unbound reviewed resolution")
    if set(sel_map) == seen_wave_ids and selected_counts != wave_counts:
        raise UniversalODCompilerError("T09 full estate rows do not reconcile to the wave ledger")
    if not (required_valid_effects <= preserved_effects):
        missing_effs = sorted(required_valid_effects - preserved_effects)
        raise UniversalODCompilerError(f"T09 valid relation effects lost during repair: {missing_effs}")
    if not active_repaired_rows:
        raise UniversalODCompilerError("T09 repaired snapshot has zero active rows")

    # Verify zero stale and zero orphan rows in active_repaired_rows
    for arow in active_repaired_rows:
        if arow["edition_id"] != sel_map[arow["source_id"]]:
            raise UniversalODCompilerError("T09 active repaired row still carries stale edition")

    staged_doc = {
        "schema": "HARMONIZER_T09_STAGED_REGISTRAR_SNAPSHOT@1.0.0",
        "snapshot_id": snap_id,
        "immutable_baseline_path": baseline_db_path.name,
        "immutable_baseline_sha256": baseline_sha,
        "survey_selection": dict(sorted(sel_map.items())),
        "baseline_counts_by_wave": dict(sorted(wave_counts.items())),
        "selected_discrepancies_by_wave": dict(sorted(selected_counts.items())),
        "full_ledger_coverage": set(sel_map) == seen_wave_ids,
        "active_rows": active_repaired_rows,
        "held_row_ids": sorted(d.row_id for d in discrepancies if d.classification == "HELD"),
        "superseded_row_ids": sorted(d.row_id for d in discrepancies if d.classification == "SUPERSEDED"),
    }
    staged_bytes = _canonical_bytes(staged_doc)
    staged_sha = _sha256_bytes(staged_bytes)

    pointer_doc = {
        "schema": "HARMONIZER_T09_REVERSIBLE_SNAPSHOT_POINTER@1.0.0",
        "active_snapshot_id": snap_id,
        "active_snapshot_file": snap_path.name,
        "active_snapshot_sha256": staged_sha,
        "rollback_immutable_baseline_file": str(baseline_db_path.resolve()),
        "rollback_immutable_baseline_sha256": baseline_sha,
        "reversible": True,
    }
    pointer_bytes = _canonical_bytes(pointer_doc)
    pointer_sha = _sha256_bytes(pointer_bytes)
    effs_sorted = tuple(sorted({eff for _, eff in preserved_effects}))
    cls_counts = {c: sum(1 for d in discrepancies if d.classification == c) for c in T09_VALID_DISCREPANCY_CLASSES}
    pay = {
        "schema": "HARMONIZER_T09_SELECTED_EDITION_REPAIR_SNAPSHOT@1.0.0",
        "snapshot_id": snap_id,
        "immutable_baseline_sha256": baseline_sha,
        "staged_snapshot_sha256": staged_sha,
        "pointer_sha256": pointer_sha,
        "reported_baseline_stale_memberships": T09_REPORTED_BASELINE_STALE_MEMBERSHIPS,
        "reported_baseline_stale_comparisons": T09_REPORTED_BASELINE_STALE_COMPARISONS,
        "reconciled_stale_memberships": stale_mem_total,
        "reconciled_stale_comparisons": stale_cmp_total,
        "active_stale_rows_after_repair": 0,
        "active_orphan_rows_after_repair": 0,
        "preserved_relation_effects": list(effs_sorted),
        "classification_counts": cls_counts,
        "discrepancies_digest": _canonical_sha([
            [
                d.row_kind, d.row_id, d.source_id, d.row_edition_id, d.selected_edition_id,
                d.is_orphaned, d.classification, d.target_edition_or_null, d.relation_effect_id,
                d.review_authority_ref,
            ]
            for d in discrepancies
        ]),
    }
    result = HarmonizerSelectedEditionRepairSnapshot(
        snapshot_id=snap_id,
        immutable_baseline_sha256=baseline_sha,
        staged_snapshot_sha256=staged_sha,
        pointer_sha256=pointer_sha,
        reported_baseline_stale_memberships=T09_REPORTED_BASELINE_STALE_MEMBERSHIPS,
        reported_baseline_stale_comparisons=T09_REPORTED_BASELINE_STALE_COMPARISONS,
        reconciled_stale_memberships=stale_mem_total,
        reconciled_stale_comparisons=stale_cmp_total,
        active_stale_rows_after_repair=0,
        active_orphan_rows_after_repair=0,
        preserved_relation_effects=effs_sorted,
        classification_counts=cls_counts,
        discrepancies=tuple(discrepancies),
        payload_json=_canonical_bytes(pay).decode("utf-8"),
        content_hash=_canonical_sha(pay),
    )

    # Validate the complete receipt before publication. A snapshot is immutable.
    # The atomic pointer replacement is the only visibility change for readers.
    import fcntl
    staging_dir.mkdir(parents=True, exist_ok=True)
    fd = _o12h_os.open(staging_dir, _o12h_os.O_RDONLY | _o12h_os.O_DIRECTORY | _o12h_os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        for target in (snap_path, pointer_path):
            _o12h_no_symlink_chain(target)
            if target.exists() and target.samefile(baseline_db_path):
                raise UniversalODCompilerError("T09 staging target collides with immutable baseline")
        exists = snap_path.exists()
        if exists and snap_path.read_bytes() != staged_bytes:
            raise UniversalODCompilerError("T09 snapshot id already bound to distinct content")
        try:
            if not exists:
                _o12h_atomic_write_bytes(snap_path, staged_bytes)
            _o12h_no_symlink_chain(baseline_db_path)
            if baseline_db_path.read_bytes() != baseline_bytes_before:
                raise UniversalODCompilerError("T09 immutable baseline changed before publication")
            _o12h_atomic_write_bytes(pointer_path, pointer_bytes)
        except BaseException:
            if not exists:
                snap_path.unlink(missing_ok=True)
            raise
    finally:
        _o12h_os.close(fd)
    return result


@dataclass(frozen=True)
class DomainPackRequalificationRecord:
    pack_id: str
    domain: str
    variable_count: int
    rule8_violations: int
    source_to_use_comparison_fresh: bool
    semantic_regression_detected: bool
    reviewer_signed: bool
    pack_digest: str

    def __post_init__(self) -> None:
        _o12h_token(self.pack_id, "T11.pack_id")
        if self.domain not in T11_MANDATORY_SIX_DOMAINS:
            raise UniversalODCompilerError(f"T11 unknown domain {self.domain!r}")
        vc = _o12h_int(self.variable_count, "T11.variable_count", min_value=1)
        if vc > T11_MAX_VARS_PER_BOUNDED_PACK:
            raise Rule8SemanticViolationError(f"T11 pack {self.pack_id} exceeds 180-variable tranche cap ({vc})")
        rv = _o12h_int(self.rule8_violations, "T11.rule8_violations", min_value=0)
        if rv != 0:
            raise Rule8SemanticViolationError(f"T11 pack {self.pack_id} has {rv} Rule 8 violations")
        for bname, bval in (
            ("source_to_use_comparison_fresh", self.source_to_use_comparison_fresh),
            ("semantic_regression_detected", self.semantic_regression_detected),
            ("reviewer_signed", self.reviewer_signed),
        ):
            if type(bval) is not bool:
                raise UniversalODCompilerError(f"T11.{bname} must be strict bool")
        if not self.source_to_use_comparison_fresh or self.semantic_regression_detected or not self.reviewer_signed:
            raise UniversalODCompilerError(f"T11 pack {self.pack_id} failed freshness/regression/review check")
        _o12h_hex64(self.pack_digest, "T11.pack_digest")


@dataclass(frozen=True)
class CandidateEstateRequalificationReceipt:
    harmonizer_owner_id: str
    separate_reviewer_id: str
    t09_snapshot_hash: str
    product_transition_hash: str
    domains_covered: tuple[str, ...]
    packs: tuple[DomainPackRequalificationRecord, ...]
    remediation_tracks_status: _O12HMapping[str, str]
    unaffected_products_preserved_bit_for_bit: bool
    recomputed_changed_descendants: tuple[str, ...]
    unaffected_product_ids: tuple[str, ...]
    certified_waves: tuple[str, ...]
    pending_t10_waves: tuple[str, ...]
    twenty_two_wave_cut_disposition: str
    separate_cut_acceptance_digest: str | None
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        own_n = _o12h_norm_principal(self.harmonizer_owner_id, "T11.harmonizer_owner_id")
        rev_n = _o12h_norm_principal(self.separate_reviewer_id, "T11.separate_reviewer_id")
        if own_n == rev_n:
            raise UniversalODCompilerError("T11 separate_reviewer_id must be distinct from harmonizer_owner_id")
        _o12h_hex64(self.t09_snapshot_hash, "T11.t09_snapshot_hash")
        _o12h_hex64(self.product_transition_hash, "T11.product_transition_hash")
        doms = tuple(_o12h_token(d, "T11.domain") for d in _o12h_seq(self.domains_covered, "T11.domains_covered"))
        if set(doms) != set(T11_MANDATORY_SIX_DOMAINS) or len(doms) != 6:
            raise UniversalODCompilerError("T11 must cover all 6 mandatory substantive domains")
        pks = tuple(_o12h_seq(self.packs, "T11.packs"))
        if any(type(p) is not DomainPackRequalificationRecord for p in pks):
            raise UniversalODCompilerError("T11.packs requires DomainPackRequalificationRecord items")
        if len({p.pack_id for p in pks}) != len(pks):
            raise UniversalODCompilerError("T11 duplicate reviewed pack")
        if {p.domain for p in pks} != set(T11_MANDATORY_SIX_DOMAINS):
            raise UniversalODCompilerError("T11 packs must cover every mandatory domain")
        object.__setattr__(self, "domains_covered", doms)
        object.__setattr__(self, "packs", pks)

        if not isinstance(self.remediation_tracks_status, _O12HMapping):
            raise UniversalODCompilerError("T11.remediation_tracks_status must be Mapping")
        rem_d = {_o12h_token(k, "rem_key"): _o12h_token(v, "rem_status") for k, v in self.remediation_tracks_status.items()}
        if set(rem_d.keys()) != set(T11_MANDATORY_SIX_REM_TRACKS):
            raise UniversalODCompilerError("T11 must reconcile all 6 remediation tracks REM-01..REM-06")
        if any(v not in ("RECONCILED_CLOSED", "SCOPED_ACTIVE_HOLD_PENDING_T10") for v in rem_d.values()):
            raise UniversalODCompilerError("T11 invalid remediation track status")
        object.__setattr__(self, "remediation_tracks_status", _O12HProxy(rem_d))

        if type(self.unaffected_products_preserved_bit_for_bit) is not bool or not self.unaffected_products_preserved_bit_for_bit:
            raise UniversalODCompilerError("T11 unaffected products must remain bit-for-bit identical")
        recomp = tuple(_o12h_token(x, "changed_descendant") for x in _o12h_seq(self.recomputed_changed_descendants, "recomputed_changed_descendants", allow_empty=True))
        unaff = tuple(_o12h_token(x, "unaffected_product") for x in _o12h_seq(self.unaffected_product_ids, "unaffected_product_ids", allow_empty=True))
        if (recomp != tuple(sorted(set(recomp))) or unaff != tuple(sorted(set(unaff))) or not (recomp or unaff)):
            raise UniversalODCompilerError("T11 noncanonical product partition")
        if set(recomp) & set(unaff):
            raise UniversalODCompilerError("T11 product cannot be both recomputed and unaffected")
        object.__setattr__(self, "recomputed_changed_descendants", recomp)
        object.__setattr__(self, "unaffected_product_ids", unaff)

        cwaves = tuple(_o12h_token(w, "certified_wave") for w in _o12h_seq(self.certified_waves, "certified_waves"))
        pwaves = tuple(_o12h_token(w, "pending_wave") for w in _o12h_seq(self.pending_t10_waves, "pending_t10_waves", allow_empty=True))
        if cwaves != tuple(sorted(set(cwaves))) or pwaves != tuple(sorted(set(pwaves))):
            raise UniversalODCompilerError("T11 duplicate or noncanonical wave partition")
        if set(cwaves) & set(pwaves) or (set(cwaves) | set(pwaves)) != set(T11_CANDIDATE_22_WAVES):
            raise UniversalODCompilerError("T11 certified_waves + pending_t10_waves must partition T11_CANDIDATE_22_WAVES")
        object.__setattr__(self, "certified_waves", cwaves)
        object.__setattr__(self, "pending_t10_waves", pwaves)

        if len(pwaves) == 0:
            if any(status != "RECONCILED_CLOSED" for status in rem_d.values()):
                raise UniversalODCompilerError("T11 unresolved remediation blocks full acceptance")
            if self.separate_cut_acceptance_digest in (self.t09_snapshot_hash, self.product_transition_hash,
                                                       *(p.pack_digest for p in pks)):
                raise UniversalODCompilerError("T11 acceptance must be separate from product or input receipts")
            if self.twenty_two_wave_cut_disposition != "ACCEPTED_22_WAVE_CUT" or self.separate_cut_acceptance_digest is None:
                raise UniversalODCompilerError("T11 full 22-wave cut requires ACCEPTED_22_WAVE_CUT and acceptance digest")
            _o12h_hex64(self.separate_cut_acceptance_digest, "separate_cut_acceptance_digest")
        else:
            if self.twenty_two_wave_cut_disposition != "SCOPED_ACTIVE_WAVES_QUALIFIED__FULL_22_CUT_GATED_ON_T10":
                raise UniversalODCompilerError("T11 partial wave closure cannot claim full 22-wave cut acceptance")
            if self.separate_cut_acceptance_digest is not None:
                _o12h_hex64(self.separate_cut_acceptance_digest, "separate_cut_acceptance_digest")

        pay = {
            "schema": "HARMONIZER_T11_CANDIDATE_ESTATE_REQUALIFICATION@1.0.0",
            "harmonizer_owner_id": self.harmonizer_owner_id,
            "separate_reviewer_id": self.separate_reviewer_id,
            "t09_snapshot_hash": self.t09_snapshot_hash,
            "product_transition_hash": self.product_transition_hash,
            "domains_covered": list(doms),
            "packs": [
                {
                    "pack_id": p.pack_id,
                    "domain": p.domain,
                    "variable_count": p.variable_count,
                    "rule8_violations": p.rule8_violations,
                    "pack_digest": p.pack_digest,
                }
                for p in pks
            ],
            "remediation_tracks_status": dict(sorted(rem_d.items())),
            "unaffected_products_preserved_bit_for_bit": True,
            "recomputed_changed_descendants": list(recomp),
            "unaffected_product_ids": list(unaff),
            "certified_waves": list(cwaves),
            "pending_t10_waves": list(pwaves),
            "twenty_two_wave_cut_disposition": self.twenty_two_wave_cut_disposition,
            "separate_cut_acceptance_digest": self.separate_cut_acceptance_digest,
        }
        ej = _canonical_bytes(pay).decode("utf-8")
        eh = _canonical_sha(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise UniversalODCompilerError("T11 payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise UniversalODCompilerError("T11 content_hash mismatch")


def requalify_candidate_estate_and_extend_domain_mappings(
    *,
    harmonizer_owner_id: str,
    separate_reviewer_id: str,
    t09_snapshot: HarmonizerSelectedEditionRepairSnapshot,
    domain_packs: _O12HSequence[_O12HMapping[str, Any]],
    product_dag_edges: _O12HMapping[str, _O12HSequence[str]],
    product_digests_before: _O12HMapping[str, str],
    product_digests_after: _O12HMapping[str, str],
    changed_root_products: _O12HSequence[str],
    remediation_tracks_status: _O12HMapping[str, str],
    certified_waves: _O12HSequence[str],
    separate_cut_acceptance_digest: str | None = None,
    membership_count_target_only: bool = False,
) -> CandidateEstateRequalificationReceipt:
    """T11: Extend reviewed mappings across 6 domains, enforce Rule 8, verify bit-for-bit preservation of unaffected products & exact changed-descendant recomputation, and reconcile REM-01..REM-06."""
    if type(membership_count_target_only) is not bool:
        raise UniversalODCompilerError("T11 membership_count_target_only must be strict bool")
    if membership_count_target_only:
        raise UniversalODCompilerError("T11_MEMBERSHIP_COUNT_TARGET_ALONE_CANNOT_QUALIFY_ESTATE")
    if type(t09_snapshot) is not HarmonizerSelectedEditionRepairSnapshot:
        raise UniversalODCompilerError("T11 requires verified HarmonizerSelectedEditionRepairSnapshot from T09")

    own_id = _o12h_token(harmonizer_owner_id, "harmonizer_owner_id")
    rev_id = _o12h_token(separate_reviewer_id, "separate_reviewer_id")
    if _o12h_norm_principal(own_id, "owner") == _o12h_norm_principal(rev_id, "reviewer"):
        raise UniversalODCompilerError("T11_SELF_REVIEW_FORBIDDEN")

    raw_packs = _o12h_seq(domain_packs, "domain_packs")
    built_packs: list[DomainPackRequalificationRecord] = []
    seen_pack_ids: set[str] = set()
    for rp in raw_packs:
        if not isinstance(rp, _O12HMapping):
            raise UniversalODCompilerError("T11 domain_pack must be Mapping")
        pid = _o12h_token(rp.get("pack_id"), "pack.pack_id")
        if pid in seen_pack_ids:
            raise UniversalODCompilerError(f"T11 duplicate pack_id {pid}")
        seen_pack_ids.add(pid)
        dom = _o12h_token(rp.get("domain"), "pack.domain")
        variables = _o12h_seq(rp.get("variables"), f"{pid}.variables")
        var_ids = set()
        for var_spec in variables:
            if not isinstance(var_spec, _O12HMapping):
                raise UniversalODCompilerError(f"T11 {pid} variable entry must be Mapping")
            vname = _o12h_token(var_spec.get("var_id"), f"{pid}.var_id")
            if vname in var_ids:
                raise UniversalODCompilerError("T11 duplicate variable in bounded pack")
            var_ids.add(vname)
            od_qual = _o12h_token(var_spec.get("od_qualification"), f"{pid}.{vname}.od_qualification")
            low_blob = "_".join(f"{vname} {od_qual}".casefold().replace("-", "_").split())
            if any(bt in low_blob for bt in _T11_RULE8_BANNED_TOKENS):
                raise Rule8SemanticViolationError(f"T11 Rule 8 violation in {pid}/{vname}: {od_qual}")
            if var_spec.get("rule8_violation", False) is not False:
                raise Rule8SemanticViolationError(f"T11 explicit Rule 8 violation in {pid}/{vname}")
        fresh = rp.get("source_to_use_comparison_fresh")
        reg = rp.get("semantic_regression_detected")
        rev_ok = rp.get("reviewer_signed")
        p_dig = _canonical_sha({"pack_id": pid, "domain": dom, "variables": _o12h_unfreeze(_o12h_freeze(list(variables), pid))})
        built_packs.append(
            DomainPackRequalificationRecord(
                pack_id=pid,
                domain=dom,
                variable_count=len(variables),
                rule8_violations=0,
                source_to_use_comparison_fresh=fresh,
                semantic_regression_detected=reg,
                reviewer_signed=rev_ok,
                pack_digest=p_dig,
            )
        )

    if {p.domain for p in built_packs} != set(T11_MANDATORY_SIX_DOMAINS):
        missing_doms = sorted(set(T11_MANDATORY_SIX_DOMAINS) - {p.domain for p in built_packs})
        raise UniversalODCompilerError(f"T11 partial domain review blocks expansion; missing: {missing_doms}")

    # Compute exact transitive changed descendants in product_dag_edges
    if not isinstance(product_dag_edges, _O12HMapping) or not isinstance(product_digests_before, _O12HMapping) or not isinstance(product_digests_after, _O12HMapping):
        raise UniversalODCompilerError("T11 product DAG and digest mappings required")
    before_d = {_o12h_token(k, "prod_before"): _o12h_hex64(v, f"before.{k}") for k, v in product_digests_before.items()}
    after_d = {_o12h_token(k, "prod_after"): _o12h_hex64(v, f"after.{k}") for k, v in product_digests_after.items()}
    if set(before_d.keys()) != set(after_d.keys()) or not before_d:
        raise UniversalODCompilerError("T11 product_digests_before and after must have identical non-empty key sets")

    adj: dict[str, tuple[str, ...]] = {}
    for pk, ch_seq in product_dag_edges.items():
        pks = _o12h_token(pk, "dag_parent")
        if pks not in before_d:
            raise UniversalODCompilerError(f"T11 unknown DAG node {pks}")
        chs = tuple(_o12h_token(c, "dag_child") for c in _o12h_seq(ch_seq, f"dag.{pks}", allow_empty=True))
        if len(set(chs)) != len(chs):
            raise UniversalODCompilerError("T11 duplicate dependency edge")
        if any(c not in before_d for c in chs):
            raise UniversalODCompilerError(f"T11 unknown DAG child in {pks}")
        adj[pks] = chs

    color: dict[str, int] = {}
    for node_k in before_d:
        if color.get(node_k, 0) != 0:
            continue
        dfs_st: list[tuple[str, int]] = [(node_k, 0)]
        while dfs_st:
            u_n, st_i = dfs_st.pop()
            if st_i == 0:
                color[u_n] = 1
                dfs_st.append((u_n, 1))
                for v_n in adj.get(u_n, ()):
                    c_v = color.get(v_n, 0)
                    if c_v == 1:
                        raise UniversalODCompilerError(f"T11 product_dag_edges contains cycle involving {v_n}")
                    if c_v == 0:
                        dfs_st.append((v_n, 0))
            else:
                color[u_n] = 2

    roots = {_o12h_token(r, "changed_root") for r in _o12h_seq(changed_root_products, "changed_root_products", allow_empty=True)}
    if not (roots <= set(before_d.keys())):
        raise UniversalODCompilerError("T11 changed_root_products outside known products")
    expected_changed: set[str] = set()
    stack = list(roots)
    while stack:
        cur = stack.pop()
        if cur in expected_changed:
            continue
        expected_changed.add(cur)
        for nxt in adj.get(cur, ()):
            if nxt not in expected_changed:
                stack.append(nxt)

    expected_unaffected = sorted(set(before_d.keys()) - expected_changed)
    expected_changed_sorted = sorted(expected_changed)
    for u_id in expected_unaffected:
        if before_d[u_id] != after_d[u_id]:
            raise UniversalODCompilerError(f"T11 unaffected product {u_id} drifted bit-for-bit")
    for c_id in expected_changed_sorted:
        if before_d[c_id] == after_d[c_id]:
            raise UniversalODCompilerError(f"T11 changed descendant {c_id} was not recomputed (stale product)")

    cwaves_set = {_o12h_token(w, "certified_wave") for w in _o12h_seq(certified_waves, "certified_waves")}
    if len(cwaves_set) != len(certified_waves):
        raise UniversalODCompilerError("T11 duplicate certified wave")
    if not (cwaves_set <= set(T11_CANDIDATE_22_WAVES)):
        raise UniversalODCompilerError("T11 certified_waves outside T11_CANDIDATE_22_WAVES")
    cwaves_sorted = tuple(sorted(cwaves_set))
    pwaves_sorted = tuple(sorted(set(T11_CANDIDATE_22_WAVES) - cwaves_set))

    if len(pwaves_sorted) == 0:
        if separate_cut_acceptance_digest is None:
            raise UniversalODCompilerError("T11 full 22-wave cut requires separate_cut_acceptance_digest")
        acc_dig = _o12h_hex64(separate_cut_acceptance_digest, "separate_cut_acceptance_digest")
        cut_disp = "ACCEPTED_22_WAVE_CUT"
    else:
        acc_dig = _o12h_hex64(separate_cut_acceptance_digest, "separate_cut_acceptance_digest") if separate_cut_acceptance_digest is not None else None
        cut_disp = "SCOPED_ACTIVE_WAVES_QUALIFIED__FULL_22_CUT_GATED_ON_T10"

    rem_norm = {_o12h_token(k, "rem_key"): _o12h_token(v, "rem_val") for k, v in remediation_tracks_status.items()} if isinstance(remediation_tracks_status, _O12HMapping) else {}
    transition_hash = _canonical_sha({
        "before": before_d, "after": after_d, "roots": sorted(roots),
        "edges": {k: sorted(adj.get(k, ())) for k in sorted(before_d)},
    })
    doms_tuple = tuple(T11_MANDATORY_SIX_DOMAINS)
    pay = {
        "schema": "HARMONIZER_T11_CANDIDATE_ESTATE_REQUALIFICATION@1.0.0",
        "harmonizer_owner_id": own_id,
        "separate_reviewer_id": rev_id,
        "t09_snapshot_hash": t09_snapshot.content_hash,
        "product_transition_hash": transition_hash,
        "domains_covered": list(doms_tuple),
        "packs": [
            {
                "pack_id": p.pack_id,
                "domain": p.domain,
                "variable_count": p.variable_count,
                "rule8_violations": p.rule8_violations,
                "pack_digest": p.pack_digest,
            }
            for p in built_packs
        ],
        "remediation_tracks_status": dict(sorted(rem_norm.items())),
        "unaffected_products_preserved_bit_for_bit": True,
        "recomputed_changed_descendants": expected_changed_sorted,
        "unaffected_product_ids": expected_unaffected,
        "certified_waves": list(cwaves_sorted),
        "pending_t10_waves": list(pwaves_sorted),
        "twenty_two_wave_cut_disposition": cut_disp,
        "separate_cut_acceptance_digest": acc_dig,
    }
    return CandidateEstateRequalificationReceipt(
        harmonizer_owner_id=own_id,
        separate_reviewer_id=rev_id,
        t09_snapshot_hash=t09_snapshot.content_hash,
        product_transition_hash=transition_hash,
        domains_covered=doms_tuple,
        packs=tuple(built_packs),
        remediation_tracks_status=rem_norm,
        unaffected_products_preserved_bit_for_bit=True,
        recomputed_changed_descendants=tuple(expected_changed_sorted),
        unaffected_product_ids=tuple(expected_unaffected),
        certified_waves=cwaves_sorted,
        pending_t10_waves=pwaves_sorted,
        twenty_two_wave_cut_disposition=cut_disp,
        separate_cut_acceptance_digest=acc_dig,
        payload_json=_canonical_bytes(pay).decode("utf-8"),
        content_hash=_canonical_sha(pay),
    )
