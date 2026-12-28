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
