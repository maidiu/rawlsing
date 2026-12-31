"""Detached repair candidate for the incumbent Study acquisition boundary.

Guard the ordinary mutable local scientific graph during an authorized issuer
callback; reject changes before adopting its returned product. On a failed
learn or adapter transaction, restore local containers in place, conserving
returned-call accounting. This is NOT an in-process security sandbox or a
rollback of external issuance or mutation of opaque owner objects.
"""
from collections import Counter,defaultdict
from dataclasses import fields,is_dataclass
from fractions import Fraction
from contextlib import contextmanager

# Explicitly owned local Study fields. Owner carrier and admitted products are
# reference-pinned, not recursively copied or restored as external resources.
_ROOTS=('cold','basis_ref','refs','meanings','positions','acquired','panels','findings','numerical','calls')
_GRAPH=('refs','meanings','positions','panels','findings','numerical')
_LOCAL_RECORDS={'Panel','Forecast','Pattern','Finding','Question','Reading'}


class CustodyChanged(Exception): pass


def _same(a,b):
    # Value identity for immutable primitives; reference identity otherwise.
    if type(a) is not type(b): return False
    return a==b if type(a) in (str,int,bool,bytes,Fraction,type(None)) else a is b


class LocalState:
    """Preserve exact local references, order, nested containers and aliases.

    Local record receipt fields are opaque owner references. Product internals
    are deliberately outside this guard; existing live owner admission must
    still run. Arbitrary callback access to Python globals is out of scope.
    """
    def __init__(self,study,*,node_cap=100000):
        if type(node_cap) is not int or node_cap<1: raise ValueError('positive local custody cap required')
        self.study=study; self.root=tuple((k,getattr(study,k)) for k in _ROOTS)
        self.extra=tuple((k,v) for k,v in vars(study).items() if k not in _ROOTS)
        self.nodes=[]; self.seen=set(); self.cap=node_cap
        for k,v in self.root:
            if k in _GRAPH:self._visit(v)
            elif k=='acquired':self._visit(v,descend=False)

    @property
    def calls(self): return dict(self.root)['calls']

    def _visit(self,v,descend=True):
        if id(v) in self.seen:return
        t=type(v)
        # Only owned builtin containers and known scientific records are
        # traversed. Never call deepcopy on an owner, lock or external carrier.
        if t in (dict,Counter,defaultdict): kind='dict'; data=tuple(v.items()); kids=tuple(x for _,x in data)
        elif t is list:kind='list';data=tuple(v);kids=data
        elif t is set:kind='set';data=frozenset(v);kids=tuple(data)
        elif t in (tuple,frozenset):kind='immutable';data=();kids=tuple(v)
        elif is_dataclass(v) and not isinstance(v,type) and t.__name__ in _LOCAL_RECORDS:
            kind='record';data=tuple((f.name,getattr(v,f.name)) for f in fields(v));kids=tuple(x for k,x in data if k not in ('receipt',))
        else:return
        self.seen.add(id(v))
        if len(self.seen)>self.cap:raise CustodyChanged('local scientific custody snapshot cap')
        if kind!='immutable':self.nodes.append((v,kind,data))
        if descend:
            for x in kids:self._visit(x)

    def unchanged(self):
        s=self.study
        if any(not hasattr(s,k) or not _same(v,getattr(s,k)) for k,v in self.root):return False
        extras=tuple((k,v) for k,v in vars(s).items() if k not in _ROOTS)
        if len(extras)!=len(self.extra) or any(k!=j or not _same(v,w) for (k,v),(j,w) in zip(extras,self.extra)):return False
        for v,kind,data in self.nodes:
            if kind=='dict':
                now=tuple(v.items())
                if len(now)!=len(data) or any(not _same(a,c) or not _same(b,d) for (a,b),(c,d) in zip(data,now)):return False
            elif kind=='list':
                if len(v)!=len(data) or any(not _same(a,b) for a,b in zip(data,v)):return False
            elif kind=='set':
                if v!=data:return False
            elif any(not _same(x,getattr(v,k)) for k,x in data):return False
        return True

    def restore(self,*,returned=0):
        if type(returned) is not int or returned<0:raise ValueError('exact returned-call delta required')
        # Restore same containers, including prior external references to a
        # panel's local scores/forecast counts. Never mutate product objects.
        for v,kind,data in reversed(self.nodes):
            if kind=='dict':v.clear();dict.update(v,data)
            elif kind=='list':v[:]=data
            elif kind=='set':v.clear();v.update(data)
            else:
                for k,x in data:
                    if not _same(x,getattr(v,k)):object.__setattr__(v,k,x)
        s=self.study; allowed={k for k,_ in self.root+self.extra}
        for k in tuple(vars(s)):
            if k not in allowed:delattr(s,k)
        for k,v in self.root+self.extra:setattr(s,k,v)
        s.calls=self.calls+returned


def guarded_receive(study,request,issuer,*,held=CustodyChanged,custody_hold=None,node_cap=100000):
    """Proposed replacement body of mastra.rivals._receive.

    Same retained-first acquisition semantics. A returned issuer invocation
    counts once even if the local product is refused or learn fails. An issuer
    exception leaves external spend unknown; retain existing counter semantics.
    """
    custody_hold = held if custody_hold is None else custody_hold
    read=study.project(request)
    if read['answer'] is None and not read['route'].startswith('NO_SINGLE_RETAINED_JOINT'):raise held(read['route'])
    if read['answer'] is None and issuer is None:return False,0
    state=LocalState(study,node_cap=node_cap); returned=0
    try:
        if read['answer'] is None:
            fresh=issuer(request);returned=1
            if not state.unchanged():raise custody_hold('changed Study custody: issuer mutated local scientific state before adoption')
            study.calls=state.calls+1;study.acquired.append(fresh)
        study.learn(request)
    except Exception:
        state.restore(returned=returned)
        raise
    return True,returned


@contextmanager
def local_transaction(study,*,node_cap=100000):
    """Wrap an owner adapter's adoption plus post-checks, not external calls.

    Use only with guarded_receive so that calls represents verified returned
    invocations. On adapter refusal, restore local state and preserve their
    nonnegative count. Opaque owner effects remain separate.
    """
    state=LocalState(study,node_cap=node_cap)
    try:yield
    except Exception:
        now=study.calls
        delta=now-state.calls if type(now) is int and now>=state.calls else 0
        state.restore(returned=delta)
        raise


def guarded_issuer(study, request, issuer, *, held=CustodyChanged):
    """Return one external product without adopting it into a changed Study."""
    state = LocalState(study)
    returned = 0
    try:
        fresh = issuer(request)
        returned = 1
        if not state.unchanged():
            raise held('changed Study custody: issuer mutated local scientific state before adoption')
    except Exception:
        state.restore(returned=returned)
        raise
    study.calls = state.calls + 1
    return fresh

# ===========================================================================
# Order 11 (R22) T71 — Companion B0 Blind Protocol Design & Synthetic Leak Tests
# ===========================================================================
from collections.abc import Mapping as _B0Mapping, Sequence as _B0Sequence
from dataclasses import dataclass as _b0_dataclass
import hashlib as _b0_hashlib
import json as _b0_json
from types import MappingProxyType as _B0Proxy

_FORBIDDEN_REAL_PROTECTED_MARKERS = (
    "protected_frozen",
    "wp3b_sealed_real",
    "evaluator_real_holdout",
    "actual_frozen_d9",
    "live_sealed_target",
)


def _b0_is_strict_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _b0_is_hex64(v) -> bool:
    return type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def _b0_norm_token(v, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise CustodyChanged(f"B0 {label} must be non-empty trimmed str")
    low = v.casefold()
    for bad in _FORBIDDEN_REAL_PROTECTED_MARKERS:
        if bad in low:
            raise CustodyChanged(f"B0 protected/non-synthetic example forbidden in paper protocol: {v!r}")
    return v


def _b0_freeze(v):
    if isinstance(v, float):
        raise CustodyChanged("B0 float forbidden in blind protocol specification")
    if isinstance(v, _B0Mapping):
        return _B0Proxy({
            _b0_norm_token(k, "mapping_key"): _b0_freeze(sub)
            for k, sub in sorted(v.items(), key=lambda kv: str(kv[0]))
        })
    if isinstance(v, (list, tuple)):
        return tuple(_b0_freeze(x) for x in v)
    if isinstance(v, str):
        low = v.casefold()
        for bad in _FORBIDDEN_REAL_PROTECTED_MARKERS:
            if bad in low:
                raise CustodyChanged(f"B0 protected/non-synthetic value forbidden: {v!r}")
        return v
    if isinstance(v, (int, bool)) or v is None:
        return v
    raise CustodyChanged(f"B0 unsupported type {type(v).__name__}")


def _b0_unfreeze(v):
    if isinstance(v, _B0Mapping):
        return {k: _b0_unfreeze(sub) for k, sub in sorted(v.items())}
    if isinstance(v, (list, tuple)):
        return [_b0_unfreeze(x) for x in v]
    return v


def _b0_sha256(obj) -> str:
    raw = _b0_json.dumps(_b0_unfreeze(obj), sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return _b0_hashlib.sha256(raw).hexdigest()


@_b0_dataclass(frozen=True)
class BlindProtocolB0Specification:
    protocol_id: str
    unit_of_observation: str
    frame_id: str
    min_coarsening_cell_n: int
    exogenous_d8_fields: tuple[str, ...]
    observation_mapping: _B0Mapping[str, str]
    approved_d8_output_fields: tuple[str, ...]
    evaluator_only_d9_fields: tuple[str, ...]
    d9_missingness_fields: tuple[str, ...]
    construction_owner_id: str
    wp3b_custodian_id: str
    wp7_evaluator_id: str
    freeze_root_sha256: str
    grant_digest_sha256: str
    precommitment_sha256: str
    synthetic_only: bool
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        pid = _b0_norm_token(self.protocol_id, "protocol_id")
        unit = _b0_norm_token(self.unit_of_observation, "unit_of_observation")
        fid = _b0_norm_token(self.frame_id, "frame_id")
        if not _b0_is_strict_int(self.min_coarsening_cell_n) or self.min_coarsening_cell_n < 5:
            raise CustodyChanged("B0 min_coarsening_cell_n must be strict int >= 5 to prevent rare-cell reconstruction")
        if self.synthetic_only is not True:
            raise CustodyChanged("B0 paper protocol must enforce synthetic_only=True")
        if not _b0_is_hex64(self.freeze_root_sha256) or not _b0_is_hex64(self.grant_digest_sha256) or not _b0_is_hex64(self.precommitment_sha256):
            raise CustodyChanged("B0 freeze_root_sha256, grant_digest_sha256, and precommitment_sha256 must be lowercase hex64")

        c_own = _b0_norm_token(self.construction_owner_id, "construction_owner_id")
        c_wp3 = _b0_norm_token(self.wp3b_custodian_id, "wp3b_custodian_id")
        c_wp7 = _b0_norm_token(self.wp7_evaluator_id, "wp7_evaluator_id")
        norm_roles = {
            c_own.casefold().replace("-", "_").replace(" ", "_"),
            c_wp3.casefold().replace("-", "_").replace(" ", "_"),
            c_wp7.casefold().replace("-", "_").replace(" ", "_"),
        }
        if len(norm_roles) != 3:
            raise CustodyChanged("B0 separation of duties violated: construction, WP-3B custodian, and WP-7 evaluator must be 3 distinct principals")

        for flbl, fseq in (
            ("exogenous_d8_fields", self.exogenous_d8_fields),
            ("approved_d8_output_fields", self.approved_d8_output_fields),
            ("evaluator_only_d9_fields", self.evaluator_only_d9_fields),
            ("d9_missingness_fields", self.d9_missingness_fields),
        ):
            if isinstance(fseq, (str, bytes)) or not isinstance(fseq, _B0Sequence):
                raise CustodyChanged(f"B0 {flbl} must be sequence of field names")
        d8_f = tuple(sorted({_b0_norm_token(x, "d8_field") for x in self.exogenous_d8_fields}))
        out_f = tuple(sorted({_b0_norm_token(x, "approved_d8_output") for x in self.approved_d8_output_fields}))
        d9_f = tuple(sorted({_b0_norm_token(x, "d9_field") for x in self.evaluator_only_d9_fields}))
        miss_f = tuple(sorted({_b0_norm_token(x, "d9_missingness_field") for x in self.d9_missingness_fields}))
        if not d8_f or not out_f or not d9_f or not miss_f:
            raise CustodyChanged("B0 d8_fields, approved_d8_output_fields, d9_fields, and d9_missingness_fields must all be non-empty")
        protected = set(d9_f) | set(miss_f)
        if (set(d8_f) & protected) or (set(out_f) & protected) or (set(d9_f) & set(miss_f)):
            raise CustodyChanged("B0 field overlap forbidden between D8 construction/outputs, D9 outcomes, and D9 missingness")

        if not isinstance(self.observation_mapping, _B0Mapping) or not self.observation_mapping:
            raise CustodyChanged("B0 observation_mapping must be non-empty Mapping")
        obs_map = {_b0_norm_token(k, "raw_col"): _b0_norm_token(v, "mapped_col") for k, v in sorted(self.observation_mapping.items())}
        if set(obs_map.keys()) != set(d8_f) or set(obs_map.values()) != set(out_f):
            raise CustodyChanged("B0 observation_mapping must map exogenous_d8_fields onto approved_d8_output_fields without side channels")
        object.__setattr__(self, "exogenous_d8_fields", d8_f)
        object.__setattr__(self, "approved_d8_output_fields", out_f)
        object.__setattr__(self, "evaluator_only_d9_fields", d9_f)
        object.__setattr__(self, "d9_missingness_fields", miss_f)
        object.__setattr__(self, "observation_mapping", _B0Proxy(obs_map))

        exp_precommit = _b0_sha256({
            "protocol_id": pid,
            "freeze_root_sha256": self.freeze_root_sha256,
            "grant_digest_sha256": self.grant_digest_sha256,
            "exogenous_d8_fields": list(d8_f),
            "approved_d8_output_fields": list(out_f),
            "evaluator_only_d9_fields": list(d9_f),
            "d9_missingness_fields": list(miss_f),
            "min_coarsening_cell_n": self.min_coarsening_cell_n,
            "roles": [c_own, c_wp3, c_wp7],
        })
        if self.precommitment_sha256 != exp_precommit:
            raise CustodyChanged("B0 precommitment_sha256 mismatch or freeze altered after precommitment")

        pay = {
            "schema": "MASTRA_CUSTODY_T71_BLIND_B0_SPEC@1.0.0",
            "protocol_id": pid,
            "unit_of_observation": unit,
            "frame_id": fid,
            "min_coarsening_cell_n": self.min_coarsening_cell_n,
            "exogenous_d8_fields": list(d8_f),
            "observation_mapping": obs_map,
            "approved_d8_output_fields": list(out_f),
            "evaluator_only_d9_fields": list(d9_f),
            "d9_missingness_fields": list(miss_f),
            "construction_owner_id": c_own,
            "wp3b_custodian_id": c_wp3,
            "wp7_evaluator_id": c_wp7,
            "freeze_root_sha256": self.freeze_root_sha256,
            "grant_digest_sha256": self.grant_digest_sha256,
            "precommitment_sha256": exp_precommit,
            "synthetic_only": True,
        }
        ej = _b0_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _b0_sha256(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise CustodyChanged("BlindProtocolB0Specification payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise CustodyChanged("BlindProtocolB0Specification content_hash mismatch")


@_b0_dataclass(frozen=True)
class SyntheticBlindLeakAuditReceipt:
    protocol_spec: BlindProtocolB0Specification
    baseline_d8_projection_digest: str
    perturbed_d9_projection_digest: str
    perturbed_missingness_projection_digest: str
    d8_outputs: tuple[_B0Mapping[str, object], ...]
    invariance_under_d9_and_missingness_replacement: bool
    min_observed_coarsened_cell_n: int
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.protocol_spec) is not BlindProtocolB0Specification:
            raise CustodyChanged("protocol_spec must be BlindProtocolB0Specification")
        for lbl, hv in (
            ("baseline_d8_projection_digest", self.baseline_d8_projection_digest),
            ("perturbed_d9_projection_digest", self.perturbed_d9_projection_digest),
            ("perturbed_missingness_projection_digest", self.perturbed_missingness_projection_digest),
        ):
            if not _b0_is_hex64(hv):
                raise CustodyChanged(f"{lbl} must be lowercase hex64")
        if (
            self.invariance_under_d9_and_missingness_replacement is not True
            or self.baseline_d8_projection_digest != self.perturbed_d9_projection_digest
            or self.baseline_d8_projection_digest != self.perturbed_missingness_projection_digest
        ):
            raise CustodyChanged("B0 D8 construction output leaked D9 outcome or D9 missingness")
        if not _b0_is_strict_int(self.min_observed_coarsened_cell_n) or self.min_observed_coarsened_cell_n < self.protocol_spec.min_coarsening_cell_n:
            raise CustodyChanged("B0 coarsened cell count fell below min_coarsening_cell_n (reconstruction risk)")
        frozen_rows = tuple(_b0_freeze(r) for r in self.d8_outputs)
        object.__setattr__(self, "d8_outputs", frozen_rows)
        pay = {
            "schema": "MASTRA_CUSTODY_T71_SYNTHETIC_LEAK_AUDIT@1.0.0",
            "protocol_hash": self.protocol_spec.content_hash,
            "baseline_d8_projection_digest": self.baseline_d8_projection_digest,
            "perturbed_d9_projection_digest": self.perturbed_d9_projection_digest,
            "perturbed_missingness_projection_digest": self.perturbed_missingness_projection_digest,
            "d8_outputs": _b0_unfreeze(frozen_rows),
            "invariance_under_d9_and_missingness_replacement": True,
            "min_observed_coarsened_cell_n": self.min_observed_coarsened_cell_n,
        }
        ej = _b0_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _b0_sha256(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise CustodyChanged("SyntheticBlindLeakAuditReceipt payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise CustodyChanged("SyntheticBlindLeakAuditReceipt content_hash mismatch")


def specify_b0_blind_protocol_and_run_synthetic_leak_tests(
    *,
    protocol_id: str,
    unit_of_observation: str,
    frame_id: str,
    min_coarsening_cell_n: int,
    exogenous_d8_fields: _B0Sequence[str],
    observation_mapping: _B0Mapping[str, str],
    approved_d8_output_fields: _B0Sequence[str],
    evaluator_only_d9_fields: _B0Sequence[str],
    d9_missingness_fields: _B0Sequence[str],
    construction_owner_id: str,
    wp3b_custodian_id: str,
    wp7_evaluator_id: str,
    freeze_root_sha256: str,
    grant_digest_sha256: str | None,
    synthetic_rows: _B0Sequence[_B0Mapping[str, object]],
    require_freeze_alteration: bool = False,
) -> SyntheticBlindLeakAuditReceipt:
    """T71: Specify Companion B0 blind protocol on paper and prove synthetic D8 invariance under D9 & missingness replacement."""
    if type(require_freeze_alteration) is not bool:
        raise CustodyChanged("B0 require_freeze_alteration must be strict bool")
    if require_freeze_alteration:
        raise CustodyChanged("B0_REQUIREMENT_TO_ALTER_FREEZE_PREVENTS_RELEASE")
    if grant_digest_sha256 is None or not _b0_is_hex64(grant_digest_sha256):
        raise CustodyChanged("B0_GRANT_GAP_PREVENTS_RELEASE")

    for flbl, fseq in (
        ("exogenous_d8_fields", exogenous_d8_fields),
        ("approved_d8_output_fields", approved_d8_output_fields),
        ("evaluator_only_d9_fields", evaluator_only_d9_fields),
        ("d9_missingness_fields", d9_missingness_fields),
    ):
        if isinstance(fseq, (str, bytes)) or not isinstance(fseq, _B0Sequence):
            raise CustodyChanged(f"B0 {flbl} must be sequence of field names")
    d8_f = tuple(sorted({_b0_norm_token(x, "d8_field") for x in exogenous_d8_fields}))
    out_f = tuple(sorted({_b0_norm_token(x, "approved_d8_output") for x in approved_d8_output_fields}))
    d9_f = tuple(sorted({_b0_norm_token(x, "d9_field") for x in evaluator_only_d9_fields}))
    miss_f = tuple(sorted({_b0_norm_token(x, "d9_missingness_field") for x in d9_missingness_fields}))
    obs_map = {_b0_norm_token(k, "raw_col"): _b0_norm_token(v, "mapped_col") for k, v in sorted(observation_mapping.items())}

    precommit = _b0_sha256({
        "protocol_id": _b0_norm_token(protocol_id, "protocol_id"),
        "freeze_root_sha256": freeze_root_sha256,
        "grant_digest_sha256": grant_digest_sha256,
        "exogenous_d8_fields": list(d8_f),
        "approved_d8_output_fields": list(out_f),
        "evaluator_only_d9_fields": list(d9_f),
        "d9_missingness_fields": list(miss_f),
        "min_coarsening_cell_n": min_coarsening_cell_n,
        "roles": [
            _b0_norm_token(construction_owner_id, "construction_owner_id"),
            _b0_norm_token(wp3b_custodian_id, "wp3b_custodian_id"),
            _b0_norm_token(wp7_evaluator_id, "wp7_evaluator_id"),
        ],
    })
    spec_pay = {
        "schema": "MASTRA_CUSTODY_T71_BLIND_B0_SPEC@1.0.0",
        "protocol_id": protocol_id,
        "unit_of_observation": unit_of_observation,
        "frame_id": frame_id,
        "min_coarsening_cell_n": min_coarsening_cell_n,
        "exogenous_d8_fields": list(d8_f),
        "observation_mapping": obs_map,
        "approved_d8_output_fields": list(out_f),
        "evaluator_only_d9_fields": list(d9_f),
        "d9_missingness_fields": list(miss_f),
        "construction_owner_id": construction_owner_id,
        "wp3b_custodian_id": wp3b_custodian_id,
        "wp7_evaluator_id": wp7_evaluator_id,
        "freeze_root_sha256": freeze_root_sha256,
        "grant_digest_sha256": grant_digest_sha256,
        "precommitment_sha256": precommit,
        "synthetic_only": True,
    }
    spec = BlindProtocolB0Specification(
        protocol_id=protocol_id,
        unit_of_observation=unit_of_observation,
        frame_id=frame_id,
        min_coarsening_cell_n=min_coarsening_cell_n,
        exogenous_d8_fields=d8_f,
        observation_mapping=obs_map,
        approved_d8_output_fields=out_f,
        evaluator_only_d9_fields=d9_f,
        d9_missingness_fields=miss_f,
        construction_owner_id=construction_owner_id,
        wp3b_custodian_id=wp3b_custodian_id,
        wp7_evaluator_id=wp7_evaluator_id,
        freeze_root_sha256=freeze_root_sha256,
        grant_digest_sha256=grant_digest_sha256,
        precommitment_sha256=precommit,
        synthetic_only=True,
        payload_json=_b0_json.dumps(spec_pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_b0_sha256(spec_pay),
    )

    if isinstance(synthetic_rows, (str, bytes)) or not isinstance(synthetic_rows, _B0Sequence) or not synthetic_rows:
        raise CustodyChanged("B0 synthetic_rows must be non-empty sequence")

    frozen_rows = []
    for r in synthetic_rows:
        if not isinstance(r, _B0Mapping):
            raise CustodyChanged("B0 synthetic row must be Mapping")
        fr = _b0_freeze(r)
        if fr.get("synthetic_fixture") is not True:
            raise CustodyChanged("B0 refuses non-synthetic or unlabeled rows (do not inspect any protected example)")
        for req_k in (*d8_f, *d9_f, *miss_f):
            if req_k not in fr:
                raise CustodyChanged(f"B0 synthetic row missing declared column {req_k!r}")
        frozen_rows.append(fr)

    def _project_d8(rows_in) -> tuple[list[dict[str, object]], int]:
        cell_counts: Counter = Counter()
        projected: list[dict[str, object]] = []
        for row in rows_in:
            # Filter/drop-on-D9-missingness is strictly forbidden; projection reads ONLY exogenous_d8_fields!
            out_row = {obs_map[src_k]: row[src_k] for src_k in d8_f}
            cell_sig = _b0_json.dumps(
                {k: _b0_unfreeze(out_row[k]) for k in sorted(out_row)},
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            )
            cell_counts[cell_sig] += 1
            projected.append(out_row)
        min_cell = min(cell_counts.values()) if cell_counts else 0
        if min_cell < spec.min_coarsening_cell_n:
            raise CustodyChanged(f"B0_RARE_CELL_RECONSTRUCTION_RISK:min_cell={min_cell}<{spec.min_coarsening_cell_n}")
        return projected, min_cell

    base_proj, min_cell_n = _project_d8(frozen_rows)
    base_dig = _b0_sha256(base_proj)

    # Perturbation 1: Replace every synthetic protected D9 outcome answer
    d9_replaced = [
        {**dict(r), **{k: f"SYNTH_ALT_D9_{idx}_{k}" for k in d9_f}}
        for idx, r in enumerate(frozen_rows)
    ]
    d9_proj, _ = _project_d8(d9_replaced)
    d9_dig = _b0_sha256(d9_proj)

    # Perturbation 2: Flip every synthetic D9 outcome-missingness indicator
    miss_replaced = [
        {**dict(r), **{k: (not bool(r[k])) for k in miss_f}}
        for r in frozen_rows
    ]
    miss_proj, _ = _project_d8(miss_replaced)
    miss_dig = _b0_sha256(miss_proj)

    rec_pay = {
        "schema": "MASTRA_CUSTODY_T71_SYNTHETIC_LEAK_AUDIT@1.0.0",
        "protocol_hash": spec.content_hash,
        "baseline_d8_projection_digest": base_dig,
        "perturbed_d9_projection_digest": d9_dig,
        "perturbed_missingness_projection_digest": miss_dig,
        "d8_outputs": _b0_unfreeze(base_proj),
        "invariance_under_d9_and_missingness_replacement": (base_dig == d9_dig == miss_dig),
        "min_observed_coarsened_cell_n": min_cell_n,
    }
    return SyntheticBlindLeakAuditReceipt(
        protocol_spec=spec,
        baseline_d8_projection_digest=base_dig,
        perturbed_d9_projection_digest=d9_dig,
        perturbed_missingness_projection_digest=miss_dig,
        d8_outputs=tuple(base_proj),
        invariance_under_d9_and_missingness_replacement=(base_dig == d9_dig == miss_dig),
        min_observed_coarsened_cell_n=min_cell_n,
        payload_json=_b0_json.dumps(rec_pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_b0_sha256(rec_pay),
    )


# ===========================================================================
# Order 12 (R24) T70 — Companion E3 Empirical Campaign Definition & B1 Hold
# ===========================================================================
from collections.abc import Mapping as _T70Mapping, Sequence as _T70Sequence
from dataclasses import dataclass as _t70_dataclass
import json as _t70_json


_T70_SOURCES = frozenset(f"SRC{i:02d}" for i in range(1, 37))


def _t70_principal(value, name):
    import re
    import unicodedata
    value = unicodedata.normalize("NFKC", _b0_norm_token(value, name)).casefold()
    normalized = re.sub(r"[\s_-]+", "_", value).strip("_")
    if not normalized or not value.isprintable():
        raise CustodyChanged("T70 invalid campaign principal")
    return normalized


def _t70_seq_str(v, label: str, *, allow_empty: bool = False) -> tuple[str, ...]:
    if isinstance(v, (str, bytes, bytearray)) or not isinstance(v, _T70Sequence):
        raise CustodyChanged(f"T70 {label} must be non-str Sequence")
    out = tuple(_b0_norm_token(x, label) for x in v)
    if not allow_empty and not out:
        raise CustodyChanged(f"T70 {label} must be non-empty")
    if len(set(out)) != len(out):
        raise CustodyChanged(f"T70 {label} contains duplicates")
    return out


@_t70_dataclass(frozen=True)
class EmpiricalEvaluationCampaignSpec:
    campaign_id: str
    campaign_owner_id: str
    independent_reviewer_id: str
    eligible_sources: tuple[str, ...]
    comparisons_digest: str
    grants_by_source: _T70Mapping[str, str]
    exact_partitions_by_source: _T70Mapping[str, tuple[str, ...]]
    mine_field_gates: tuple[str, ...]
    wave_harmonizer_receipts: _T70Mapping[str, str]
    c11_release_digests: _T70Mapping[str, str]
    pyat_readers: tuple[str, ...]
    exclusions: tuple[str, ...]
    c12_hold_active: bool
    lits_route_required: bool
    h_ce4_lits_evidence_digest: str | None
    right_to_supply_d8: bool
    confers_n11_acceptance: bool

    def __post_init__(self) -> None:
        _b0_norm_token(self.campaign_id, "campaign_id")
        own = _t70_principal(self.campaign_owner_id, "campaign_owner_id")
        rev = _t70_principal(self.independent_reviewer_id, "independent_reviewer_id")
        if own == rev:
            raise CustodyChanged("T70 independent_reviewer_id must be distinct from campaign_owner_id")
        srcs = _t70_seq_str(self.eligible_sources, "eligible_sources", allow_empty=True)
        if not set(srcs) <= _T70_SOURCES:
            raise CustodyChanged("T70 unknown eligible source")
        object.__setattr__(self, "eligible_sources", srcs)
        if not _b0_is_hex64(self.comparisons_digest):
            raise CustodyChanged("T70 comparisons_digest must be lowercase hex64")
        mfg = _t70_seq_str(self.mine_field_gates, "mine_field_gates")
        rdr = _t70_seq_str(self.pyat_readers, "pyat_readers")
        exc = _t70_seq_str(self.exclusions, "exclusions", allow_empty=True)
        if not set(exc) <= _T70_SOURCES:
            raise CustodyChanged("T70 unknown exclusion key")
        object.__setattr__(self, "mine_field_gates", mfg)
        object.__setattr__(self, "pyat_readers", rdr)
        object.__setattr__(self, "exclusions", exc)

        for b_lbl, b_val in (
            ("c12_hold_active", self.c12_hold_active),
            ("lits_route_required", self.lits_route_required),
            ("right_to_supply_d8", self.right_to_supply_d8),
            ("confers_n11_acceptance", self.confers_n11_acceptance),
        ):
            if type(b_val) is not bool:
                raise CustodyChanged(f"T70 {b_lbl} must be strict bool")
        if not self.c12_hold_active:
            raise CustodyChanged("T70 C12 hold must remain active in E3 campaign spec")
        if self.right_to_supply_d8:
            raise CustodyChanged("T70 H-CE4/E3 campaign cannot confer right_to_supply_d8")
        if self.confers_n11_acceptance:
            raise CustodyChanged("T70 scoped evaluation campaign cannot confer N11 acceptance")
        if self.h_ce4_lits_evidence_digest is not None and not _b0_is_hex64(self.h_ce4_lits_evidence_digest):
            raise CustodyChanged("T70 h_ce4_lits_evidence_digest must be lowercase hex64 or None")

        for m_lbl in ("grants_by_source", "wave_harmonizer_receipts", "c11_release_digests"):
            mv = getattr(self, m_lbl)
            if not isinstance(mv, _T70Mapping):
                raise CustodyChanged(f"T70 {m_lbl} must be Mapping")
            norm_m: dict[str, str] = {}
            for k, v in mv.items():
                ks = _b0_norm_token(k, f"{m_lbl}.key")
                if not _b0_is_hex64(v):
                    raise CustodyChanged(f"T70 {m_lbl}[{ks!r}] must be lowercase hex64")
                norm_m[ks] = v
            object.__setattr__(self, m_lbl, _b0_freeze(norm_m))

        if not isinstance(self.exact_partitions_by_source, _T70Mapping):
            raise CustodyChanged("T70 exact_partitions_by_source must be Mapping")
        norm_p: dict[str, tuple[str, ...]] = {}
        for k, pseq in self.exact_partitions_by_source.items():
            ks = _b0_norm_token(k, "exact_partitions.source")
            norm_p[ks] = _t70_seq_str(pseq, f"exact_partitions[{ks}]", allow_empty=True)
        object.__setattr__(self, "exact_partitions_by_source", _b0_freeze(norm_p))


@_t70_dataclass(frozen=True)
class CampaignScopeDispositionReceipt:
    campaign_id: str
    b1_status: str
    hold_reason_or_null: str | None
    verified_source_keys: tuple[str, ...]
    lits_route_required: bool
    h_ce4_lits_separated_from_d8_supply: bool
    c12_hold_active: bool
    confers_n11_acceptance: bool
    payload_json: str
    content_hash: str

    spec: EmpiricalEvaluationCampaignSpec
    reviewed_clean_sources: tuple[str, ...]
    campaign_spec_digest: str
    right_to_supply_d8: bool

    def __post_init__(self) -> None:
        expected = _t70_disposition(self.spec, self.reviewed_clean_sources)
        for name, value in expected.items():
            actual = getattr(self, name)
            if isinstance(value, tuple):
                actual = _t70_seq_str(actual, name, allow_empty=True)
            if type(actual) is not type(value) or actual != value:
                raise CustodyChanged(f"T70 unbound {name}")
            object.__setattr__(self, name, value)


def _t70_disposition(spec, reviewed_clean_sources):
    if type(spec) is not EmpiricalEvaluationCampaignSpec:
        raise CustodyChanged("T70 requires an exact campaign specification")
    clean_set = set(_t70_seq_str(reviewed_clean_sources, "reviewed_clean_sources", allow_empty=True))
    if not clean_set <= _T70_SOURCES:
        raise CustodyChanged("T70 unknown reviewed source")
    elig = spec.eligible_sources

    hold_reason: str | None = None
    if len(elig) == 0:
        hold_reason = "UNSPECIFIED_EMPTY_CAMPAIGN_SCOPE"
    elif not (set(elig) <= clean_set):
        unrev = sorted(set(elig) - clean_set)[0]
        hold_reason = f"UNREVIEWED_SOURCE_IN_CAMPAIGN:{unrev}"
    elif set(elig) & set(spec.exclusions):
        overlap = sorted(set(elig) & set(spec.exclusions))[0]
        hold_reason = f"ELIGIBLE_SOURCE_LISTED_IN_EXCLUSIONS:{overlap}"
    else:
        for sid in elig:
            if sid not in spec.grants_by_source:
                hold_reason = f"MISSING_SOURCE_GRANT:{sid}"
                break
            if sid not in spec.wave_harmonizer_receipts:
                hold_reason = f"MISSING_HARMONIZER_RECEIPT:{sid}"
                break
            if sid not in spec.c11_release_digests:
                hold_reason = f"MISSING_C11_RELEASE:{sid}"
                break
            parts = spec.exact_partitions_by_source.get(sid, ())
            if len(parts) == 0:
                hold_reason = f"MISSING_REQUIRED_PARTITION:{sid}"
                break
        if hold_reason is None:
            for label in ("grants_by_source", "exact_partitions_by_source", "wave_harmonizer_receipts",
                          "c11_release_digests"):
                extra = set(getattr(spec, label)) - set(elig)
                if extra:
                    hold_reason = f"OUT_OF_SCOPE_KEY:{label}:{min(extra)}"
                    break
        if hold_reason is None and spec.lits_route_required and spec.h_ce4_lits_evidence_digest is None:
            hold_reason = "MISSING_REQUIRED_H_CE4_LITS_EVIDENCE"

    b1_st = "B1_HELD" if hold_reason is not None else "B1_SCOPE_DISPOSED_READY"
    ver_keys = () if hold_reason is not None else tuple(sorted(elig))
    fields = dict(campaign_id=spec.campaign_id, campaign_spec_digest=_b0_sha256(vars(spec)),
                  reviewed_clean_sources=tuple(sorted(clean_set)), verified_source_keys=ver_keys,
                  b1_status=b1_st, hold_reason_or_null=hold_reason, lits_route_required=spec.lits_route_required,
                  h_ce4_lits_separated_from_d8_supply=True, c12_hold_active=True,
                  right_to_supply_d8=False, confers_n11_acceptance=False)
    payload = {"schema": "MASTRA_T70_COMPANION_E3_CAMPAIGN_DISPOSITION@2.0.0", **fields}
    return dict(**fields, content_hash=_b0_sha256(payload),
                payload_json=_t70_json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False))


def define_empirical_evaluation_campaign_e3(
    *,
    spec: EmpiricalEvaluationCampaignSpec,
    reviewed_clean_sources: _T70Sequence[str],
    confer_d8_supply_right_from_lits: bool = False,
    confer_n11_acceptance_from_scoped_campaign: bool = False,
) -> CampaignScopeDispositionReceipt:
    """T70: Evaluate Companion E3 empirical campaign spec, keeping H-CE4 LiTS separate from D8 supply, holding B1 on missing/unreviewed inputs, and never conferring N11 acceptance."""
    if type(spec) is not EmpiricalEvaluationCampaignSpec:
        raise CustodyChanged("T70 exact EmpiricalEvaluationCampaignSpec required")
    for b_lbl, b_val in (
        ("confer_d8_supply_right_from_lits", confer_d8_supply_right_from_lits),
        ("confer_n11_acceptance_from_scoped_campaign", confer_n11_acceptance_from_scoped_campaign),
    ):
        if type(b_val) is not bool:
            raise CustodyChanged(f"T70 {b_lbl} must be strict bool")
    if confer_d8_supply_right_from_lits:
        raise CustodyChanged("T70_LITS_EVIDENCE_CANNOT_CONFER_D8_SUPPLY_RIGHT")
    if confer_n11_acceptance_from_scoped_campaign:
        raise CustodyChanged("T70_SCOPED_EVALUATION_CANNOT_CONFER_N11_ACCEPTANCE")

    return CampaignScopeDispositionReceipt(spec=spec, **_t70_disposition(spec, reviewed_clean_sources))
