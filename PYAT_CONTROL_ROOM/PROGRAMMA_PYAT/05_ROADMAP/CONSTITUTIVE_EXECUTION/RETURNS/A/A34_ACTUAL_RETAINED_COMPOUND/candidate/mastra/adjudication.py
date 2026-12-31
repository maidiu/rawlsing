"""Generated-only M1 test of a raw cell fraction within an exact prefix.

The selector is exploratory. No inference about institutions, persons,
population rates or independence of a replication follows from this test.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from json import loads

from rawlsing_next import pre553_learned_empirical_adjudication as m1
from rawlsing_next.pre553_empirical_objects import ExactRef,canonical_json,semantic_hash,exact_ref
from rawlsing_next.pre553_discovery_exact import _cell_counts
from mastra.families import Held

FAMILY = "GENERATED_RAW_CONDITIONAL_CELL"
RULE = "STRICTLY_ABOVE_LIMIT"
ALGORITHM = "MASTRA_EXACT_PREFIX_FRACTION@1"


@dataclass(frozen=True)
class Retest:
    receipt: ExactRef
    fact: ExactRef
    original: ExactRef
    role: ExactRef
    cell: tuple
    prefix_length: int
    limit: F

    def material(self):
        return dict(receipt=self.receipt,fact=self.fact,original=self.original,role=self.role,
                    cell=self.cell,prefix_length=self.prefix_length,limit=self.limit)

    @property
    def ref(self):
        digest = semantic_hash(self.material())
        return ExactRef("M1_VALIDATOR_PARAMETERS","urn:mastra:generated:prefix:"+digest,digest)

    def validate(self,ctx):
        b,rule = ctx.input_bundle,ctx.family_rule_binding
        if (rule.claim_family_id!=FAMILY or rule.claim_rule_id!=RULE
                or rule.validator_algorithm_identity_if_required!=ALGORITHM
                or rule.validator_parameters_ref!=self.ref
                or tuple(r.ref for r in b.discovery_receipts)!=(self.receipt,)
                or tuple(f.ref for f in b.empirical_facts)!=(self.fact,)
                or canonical_json(b.requested_scope)!=canonical_json(self.material())):
            raise Held("different empirical question or validator parameters")
        fact, = b.empirical_facts
        receipt, = b.discovery_receipts
        validation = receipt.candidate_identity["validation"]
        if (validation["kind"]!="TARGET_CELL_SUPPORTED"
                or canonical_json(validation["target_cell"])!=canonical_json(self.cell)
                or fact.measure_kind!="RAW" or fact.typed_state!="SUPPORTED"
                or receipt.typed_state!="DISCOVERED_RESULT_SUPPORTED"):
            raise Held("expected one supported exact RAW discovery")
        counts,total = _cell_counts(fact)
        num = counts[canonical_json(self.cell)]
        prefix = self.cell[:self.prefix_length]
        den = sum(v for k,v in counts.items() if tuple(loads(k))[:self.prefix_length]==prefix)
        if not 0<num<=den<=total or sum(counts.values())!=total:
            raise Held("incomplete or unsupported cell fraction")
        above = num>self.limit*den
        return m1.FamilyValidationResult(
            claim_family_id=FAMILY,claim_rule_id=RULE,family_rule_binding_ref=rule.ref,
            validator_authority_ref=rule.validator_authority_ref,
            validator_algorithm_identity=ALGORITHM,
            adjudication_outcome="RULE_SATISFIED" if above else "RULE_NOT_SATISFIED",
            reason_code="ABOVE_RAW_LIMIT" if above else "AT_OR_BELOW_RAW_LIMIT",
            relation_proposition_identity_ref=None,semantic_claim_identity_ref=None,
            semantic_assertion_polarity_or_state="NONE",semantic_ceiling=rule.semantic_ceiling,
            determinant_material=dict(parameters=self.material(),numerator=num,denominator=den),
            explanation_material=dict(fraction=num/den,limit=self.limit,
                                      grade="EXPLORATORY_SAME_FRAME_RETEST"),
            effects=dict(m1._FALSE_EFFECTS))


def nominate(original,discovery,receipt,*,cell,prefix_length,limit):
    """Require a separately issued BASE role on the same retained measurement."""
    if (type(limit) is not F or not 0<=limit<=1 or type(prefix_length) is not int
            or not 0<prefix_length<len(cell) or not all(type(x) is str for x in cell)):
        raise Held("exact scalar configuration and threshold required")
    result,role = discovery.read_i05_role(receipt,"BASE")
    x,y = original.material(),result.material()
    ignored = {"query_ref","replay_ref","fact_ref"}
    changed = {k for k in x.keys()|y.keys() if k not in ignored and x.get(k)!=y.get(k)}
    if changed:
        raise Held("retest differs: "+str(sorted(changed)))
    if (y["measure_kind"]!="RAW" or len(cell)!=y["target_arity"]
            or y["raw_fully_resolved_joint_n"]!=y["raw_eligible_condition_denominator"]):
        raise Held("complete common RAW frame required")
    return Retest(receipt,exact_ref(y["fact_ref"]),original.ref,role.ref,
                  tuple(cell),prefix_length,limit)


def exception_cell(study,local):
    """Nominate a single scalar exception only if its raw prefix really
    denotes the same count fraction. A broader motif needs a different rule.
    """
    from mastra.predict import cells
    if local.conclusion!="CONTRADICTED" or local.observation is None:
        raise Held("observed exception required")
    ref,(n,low,high),exceptions = local.observation
    if len(exceptions)!=1 or low!=high:
        raise Held("requires an exact single exception cell")
    (cell,count), = exceptions
    pos = dict(local.account.position)
    success = local.account.success
    if (len(cell)!=len(pos)+2 or local.focus[-2]!=success.axis or
            success.reading.positive!=frozenset([cell[-2]]) or
            dict(zip(local.focus[:-2],cell[:-2]))!=pos):
        raise Held("position is not a complete scalar prefix")
    study._roles(local.focus)
    read = study._read(local.focus)
    if read["answer"].ref!=ref:
        raise Held("different measured projection")
    owner = next(p for p in (study.cold,*study.acquired)
                 if p._question_root()==read["selected_product_root"])
    query = owner._question_query(read["selected_query_ref"])
    if tuple(map(exact_ref,query.target_refs))!=tuple(study.refs[k] for k in local.focus):
        raise Held("retest requires the original ordered joint")
    table = dict(cells(read["answer"]))
    if (table.get(cell)!=count or count!=low or
            sum(v for c,v in table.items() if c[:-1]==cell[:-1])!=n):
        raise Held("reported fraction differs from the measured cell")
    return query,tuple(map(loads,cell))


# ===========================================================================
# Order 12 (R24) T64 & T65 — Independent N11 Decision & Separate N12 Wake/Defer
# ===========================================================================
from collections.abc import Sequence as _AdjSequence
from dataclasses import field as _adj_field
import re as _adj_re
import unicodedata as _adj_unicode
import hashlib as _adj_hl
import json as _adj_json


def _adj_tok(v, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise Held(f"{label} must be non-empty trimmed str")
    return v


def _adj_hex64(v, label: str) -> str:
    if type(v) is not str or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise Held(f"{label} must be lowercase hex64")
    return v


def _adj_principal(v, label: str) -> str:
    text = _adj_unicode.normalize("NFKC", _adj_tok(v, label)).casefold()
    normalized = _adj_re.sub(r"[\s_-]+", "_", text).strip("_")
    if not normalized or not text.isprintable():
        raise Held(f"Invalid principal {label}")
    return normalized


def _adj_sha(obj) -> str:
    return _adj_hl.sha256(
        _adj_json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()


_N11_SCHEMA = "MASTRA_T64_INDEPENDENT_N11_DECISION@2.0.0"
_N12_SCHEMA = "MASTRA_T65_SEPARATE_N12_WAKE_OR_DEFER@2.0.0"


def _adj_tokens(items, name):
    if isinstance(items, (str, bytes, bytearray)) or not isinstance(items, _AdjSequence):
        raise Held(f"{name} requires a sequence of tokens")
    out = tuple(_adj_tok(x, name) for x in items)
    if len(out) != len(set(out)):
        raise Held(f"duplicate {name}")
    return out


def _adj_seal(schema, values):
    payload = {"schema": schema, **values}
    return dict(payload_json=_adj_json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False),
                content_hash=_adj_sha(payload))


def _adj_verify(receipt, schema, derived):
    for name, value in {**derived, **_adj_seal(schema, derived)}.items():
        actual = getattr(receipt, name)
        if isinstance(value, tuple):
            actual = _adj_tokens(actual, name)
        if type(actual) is not type(value) or actual != value:
            raise Held(f"{schema} inconsistent {name}")
        object.__setattr__(receipt, name, value)


def _n11_result(matrix, candidate, author, reviewer, mode, source, science, external, replay,
                expiry, preserved, hold, exceptions):
    from PYAT_PRODUCTION_OPERATOR import F1F8EvidenceMatrixReceipt
    if type(matrix) is not F1F8EvidenceMatrixReceipt:
        raise Held("T64 requires the exact T63 receipt")
    _adj_hex64(candidate, "candidate_merkle_sha256")
    if _adj_principal(author, "author") == _adj_principal(reviewer, "adjudicator"):
        raise Held("T64 author self-acceptance prohibited")
    if _adj_tok(mode, "requested_acceptance_mode") not in ("FULL_UNSCOPED", "SCOPED"):
        raise Held("Invalid T64 acceptance mode")
    if type(expiry) is not int or expiry <= 0 or type(preserved) is not bool or type(hold) is not bool:
        raise Held("T64 requires a positive expiry clock and strict flags")
    if type(exceptions) is not int or exceptions != 0:
        raise Held("T64 unjustified exceptions prohibited")
    for name, value in (("source", source), ("science", science), ("external", external), ("replay", replay)):
        if value is not None:
            _adj_hex64(value, name)
    missing = None
    if not preserved:
        missing = "MISSING_PRESERVED_NEGATIVE_CONTROLS"
    elif hold:
        missing = "ORIGINAL_SOURCE_HOLD_BLOCKS_ACCEPTANCE"
    elif source is None:
        missing = "MISSING_SOURCE_AUTHORITY_DIGEST"
    elif science is None:
        missing = "MISSING_SCIENCE_AUTHORITY_DIGEST"
    elif external != matrix.external_17_evidence_digest:
        missing = "MISSING_OR_MISMATCHED_EXTERNAL_17_EVIDENCE"
    elif replay is None:
        missing = "MISSING_INDEPENDENT_REPLAY"
    elif matrix.original35_refused_count:
        missing = "MATRIX_CONTAINS_REFUSED_CELLS"
    elif mode == "FULL_UNSCOPED" and (matrix.original35_explicit_measured_count != 1890 or
            matrix.matrix_submission_state != "COMPLETE_READY_FOR_FULL_N11"):
        missing = matrix.first_unresolved_or_deferred_cell_key or "INCOMPLETE_1890_ESTATE_CELLS"
    elif not matrix.measured_waves:
        missing = "ZERO_MEASURED_SCOPED_CELLS"
    waves = () if missing else matrix.measured_waves
    if missing:
        decision = "N11_NOT_READY"
    elif mode == "FULL_UNSCOPED":
        decision = "N11_FULL_ACCEPTANCE"
    else:
        decision = "N11_SCOPED_ACCEPTANCE"
    return dict(candidate_merkle_sha256=candidate, author_principal_id=author, adjudicator_principal_id=reviewer,
                matrix_content_hash=matrix.content_hash, requested_acceptance_mode=mode, decision=decision,
                accepted_waves_scope=waves, accepted_cell_count=54 * len(waves),
                first_missing_witness=missing or matrix.first_unresolved_or_deferred_cell_key,
                source_authority_digest=source, science_authority_digest=science,
                external_17_evidence_digest=external, independent_replay_digest=replay,
                n11_expiry_clock=expiry, preserved_negatives_verified=preserved, original_source_hold_active=hold,
                unjustified_exceptions_count=exceptions, judged_tree_mutated=False, architecture_admission="CLOSED")


@dataclass(frozen=True)
class IndependentN11DecisionReceipt:
    candidate_merkle_sha256: str
    author_principal_id: str
    adjudicator_principal_id: str
    matrix_content_hash: str
    decision: str
    accepted_waves_scope: tuple[str, ...]
    accepted_cell_count: int
    first_missing_witness: str | None
    external_17_evidence_digest: str | None
    independent_replay_digest: str | None
    n11_expiry_clock: int
    judged_tree_mutated: bool
    architecture_admission: str
    payload_json: str
    content_hash: str

    requested_acceptance_mode: str
    source_authority_digest: str | None
    science_authority_digest: str | None
    preserved_negatives_verified: bool
    original_source_hold_active: bool
    unjustified_exceptions_count: int
    f1_f8_matrix_receipt: object = _adj_field(repr=False)

    def __post_init__(self):
        fields = _n11_result(self.f1_f8_matrix_receipt, self.candidate_merkle_sha256,
                self.author_principal_id, self.adjudicator_principal_id, self.requested_acceptance_mode,
                self.source_authority_digest, self.science_authority_digest, self.external_17_evidence_digest,
                self.independent_replay_digest, self.n11_expiry_clock, self.preserved_negatives_verified,
                self.original_source_hold_active, self.unjustified_exceptions_count)
        _adj_verify(self, _N11_SCHEMA, fields)


def adjudicate_independent_n11_decision(
    *,
    candidate_merkle_sha256: str,
    author_principal_id: str,
    adjudicator_principal_id: str,
    f1_f8_matrix_receipt: object,
    requested_acceptance_mode: str,
    source_authority_digest: str | None,
    science_authority_digest: str | None,
    external_17_evidence_digest: str | None,
    independent_replay_digest: str | None,
    n11_expiry_clock: int,
    preserved_negatives_verified: bool = True,
    original_source_hold_active: bool = False,
    unjustified_exceptions_count: int = 0,
) -> IndependentN11DecisionReceipt:
    """Derive a scoped decision over the submitted immutable matrix without writing the judged tree."""
    fields = _n11_result(f1_f8_matrix_receipt, candidate_merkle_sha256, author_principal_id,
            adjudicator_principal_id, requested_acceptance_mode, source_authority_digest, science_authority_digest,
            external_17_evidence_digest, independent_replay_digest, n11_expiry_clock,
            preserved_negatives_verified, original_source_hold_active, unjustified_exceptions_count)
    return IndependentN11DecisionReceipt(f1_f8_matrix_receipt=f1_f8_matrix_receipt,
            **fields, **_adj_seal(_N11_SCHEMA, fields))


def _n12_result(n11, owner, clock, action, waves, products, consumer, authorization):
    if type(n11) is not IndependentN11DecisionReceipt:
        raise Held("T65 requires an independent N11 receipt")
    if _adj_principal(owner, "owner") == _adj_principal(n11.author_principal_id, "author"):
        raise Held("T65 author-as-owner prohibited")
    if type(clock) is not int or clock <= 0:
        raise Held("T65 requires a positive current_clock")
    if _adj_tok(action, "requested_action") not in ("WAKE", "DEFER"):
        raise Held("Invalid T65 action")
    waves = tuple(sorted(_adj_tokens(waves, "requested_wave")))
    products = tuple(sorted(_adj_tokens(products, "permitted_product")))
    if consumer is not None:
        _adj_tok(consumer, "approved_next_consumer")
    if authorization is not None:
        _adj_hex64(authorization, "owner_authorization_digest")
    reason = None
    if action == "DEFER":
        reason = "EXPLICIT_OWNER_DEFER"
    elif n11.decision == "N11_NOT_READY":
        reason = "N11_NOT_READY_BLOCKS_WAKE"
    elif clock > n11.n11_expiry_clock:
        reason = "N11_ACCEPTANCE_EXPIRED_BLOCKS_WAKE"
    elif not waves or not set(waves) <= set(n11.accepted_waves_scope):
        raise Held("T65 requires a nonempty subset of accepted waves")
    elif not products or consumer is None or authorization is None:
        raise Held("T65 WAKE requires explicit products, consumer and owner authorization")
    return dict(n11_decision_hash=n11.content_hash, n12_owner_principal_id=owner, current_clock=clock,
                requested_action=action, requested_waves_scope=waves, requested_products=products,
                requested_next_consumer=consumer, owner_authorization_digest=authorization,
                decision="N12_DEFER" if reason else "N12_WAKE_SCOPED",
                approved_waves_scope=() if reason else waves, permitted_products=() if reason else products,
                approved_next_consumer=None if reason else consumer, defer_reason_or_null=reason,
                architecture_admission="CLOSED", other_gates_changed=False)


@dataclass(frozen=True)
class SeparateN12WakeOrDeferReceipt:
    n11_decision_hash: str
    n12_owner_principal_id: str
    current_clock: int
    decision: str
    approved_waves_scope: tuple[str, ...]
    permitted_products: tuple[str, ...]
    approved_next_consumer: str | None
    defer_reason_or_null: str | None
    owner_authorization_digest: str | None
    architecture_admission: str
    other_gates_changed: bool
    payload_json: str
    content_hash: str

    requested_action: str
    requested_waves_scope: tuple[str, ...]
    requested_products: tuple[str, ...]
    requested_next_consumer: str | None
    n11_receipt: IndependentN11DecisionReceipt = _adj_field(repr=False)

    def __post_init__(self):
        fields = _n12_result(self.n11_receipt, self.n12_owner_principal_id, self.current_clock, self.requested_action,
                self.requested_waves_scope, self.requested_products, self.requested_next_consumer,
                self.owner_authorization_digest)
        _adj_verify(self, _N12_SCHEMA, fields)


def decide_separate_n12_wake_or_defer(
    *,
    n11_receipt: IndependentN11DecisionReceipt,
    n12_owner_principal_id: str,
    current_clock: int,
    requested_action: str,
    requested_waves_scope: _AdjSequence[str] = (),
    permitted_products: _AdjSequence[str] = (),
    approved_next_consumer: str | None = None,
    owner_authorization_digest: str | None = None,
    auto_activate_from_n11_or_tests_or_offer: bool = False,
    attempt_open_architecture_admission: bool = False,
) -> SeparateN12WakeOrDeferReceipt:
    """Evaluate an explicit owner request against N11. No other gate changes."""
    for flag in (auto_activate_from_n11_or_tests_or_offer, attempt_open_architecture_admission):
        if type(flag) is not bool or flag:
            raise Held("T65 automatic activation or opening architecture admission prohibited")
    fields = _n12_result(n11_receipt, n12_owner_principal_id, current_clock, requested_action,
            requested_waves_scope, permitted_products, approved_next_consumer, owner_authorization_digest)
    return SeparateN12WakeOrDeferReceipt(n11_receipt=n11_receipt, **fields, **_adj_seal(_N12_SCHEMA, fields))
