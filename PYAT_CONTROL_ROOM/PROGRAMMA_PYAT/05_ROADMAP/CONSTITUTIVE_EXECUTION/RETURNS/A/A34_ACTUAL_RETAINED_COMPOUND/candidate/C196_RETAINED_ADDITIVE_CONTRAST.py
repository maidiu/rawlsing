"""Exact bounded additive contrasts of independently qualified retained measures.

Generic local partitions, not a class ontology or inferred partition. Explicit
radii bound numerical reporting uncertainty only, not sampling uncertainty.
"""
from dataclasses import dataclass
from fractions import Fraction
from decimal import Decimal
import json
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralEvidenceBinding,project_structural_evidence


@dataclass(frozen=True)
class Measure:
    binding: StructuralEvidenceBinding
    radius: tuple  # nonnegative exact rational half-width
    warrant: str


@dataclass(frozen=True)
class Partition:
    name: str
    total: Measure
    components: tuple
    residual: str
    warrant: str
    nonnegative: bool=True


@dataclass(frozen=True)
class Contrast:
    snapshot: str
    left: Partition
    right: Partition
    warrant: str


def _check(ok,message):
    if not ok:raise ValueError(message)


def _text(v):return type(v) is str and 0<len(v.strip())<=4096


def _radius(v):
    _check(type(v) is tuple and len(v)==2 and all(type(x) is int for x in v)
           and 0<=v[0]<=10**12 and 1<=v[1]<=10**12,'bounded exact reporting radius required')
    return Fraction(*v)


def _numeric(token):
    _check(type(token) is str and len(token)<=256,'bounded numeric assertion required')
    raw=json.loads(token,parse_float=Decimal)
    _check(type(raw) in (int,Decimal),'numeric assertion required')
    if type(raw) is Decimal:
        _check(raw.is_finite() and abs(raw.adjusted())<=30 and abs(raw.as_tuple().exponent)<=30,'bounded numeric exponent required')
    x=Fraction(raw)
    _check(abs(x)<=10**30,'bounded numeric assertion required')
    return x


def _pack(x):return (x.numerator,x.denominator)


def _bounds(lo,hi):return (_pack(lo),_pack(hi))


def _validate(p,admitted):
    _check(type(p) is Partition and p in admitted and _text(p.name) and _text(p.residual) and _text(p.warrant)
           and type(p.nonnegative) is bool and type(p.components) is tuple and 1<=len(p.components)<=64,
           'unadmitted or invalid additive partition')
    measures=(p.total,*p.components)
    for m in measures:
        _check(type(m) is Measure and m in admitted and _text(m.warrant) and type(m.binding) is StructuralEvidenceBinding
               and m.binding in admitted and 'MODELED' not in m.binding.modes and _text(m.binding.unit),
               'unadmitted retained numeric measure')
        _radius(m.radius)
    total=p.total.binding
    _check(all((m.binding.entity,m.binding.at,m.binding.context,m.binding.unit)==(total.entity,total.at,total.context,total.unit) for m in measures)
           and len({m.binding.coordinate() for m in measures})==len(measures),
           'partition requires distinct exact measures of same subject, time, context and unit')
    return measures


def _partition(p,resolutions):
    rows=[];issues=[]
    for m in (p.total,*p.components):
        r=resolutions[m.binding.variable]
        if r.state!='ASSERTED':issues.append((m.binding.variable,r.state));continue
        try:value=_numeric(r.asserted_values[0])
        except (ValueError,TypeError,OverflowError):issues.append((m.binding.variable,'NON_NUMERIC_ASSERTION'));continue
        radius=_radius(m.radius);lo,hi=value-radius,value+radius
        if p.nonnegative:
            if value<0:issues.append((m.binding.variable,'NEGATIVE_ASSERTION'));continue
            lo=max(Fraction(0),lo)
        rows.append((m.binding.variable,value,lo,hi))
    audit=tuple((k,_pack(v),_bounds(lo,hi)) for k,v,lo,hi in rows)
    if issues:return dict(state='HELD_OR_PARTIAL_PARTITION',partition=p,issues=tuple(issues),measures=audit),None
    _,t,tlo,thi=rows[0];point=t-sum(x[1] for x in rows[1:]);lo=tlo-sum(x[3] for x in rows[1:]);hi=thi-sum(x[2] for x in rows[1:])
    if p.nonnegative:lo=max(Fraction(0),lo)
    if lo>hi:return dict(state='ADDITIVE_PARTITION_INCOMPATIBLE',partition=p,issues=(),measures=audit),None
    return dict(state='BOUNDED_ADDITIVE_PARTITION',partition=p,measures=audit,residual_point=_pack(point),
                residual_bounds=_bounds(lo,hi),issues=()),(point,lo,hi)


def compare(fabric,q,*,admitted):
    _check(type(admitted) is tuple and type(fabric) is EvidenceFabric and fabric in admitted
           and type(q) is Contrast and q in admitted and _text(q.warrant) and q.snapshot==fabric.snapshot_digest,
           'unadmitted or stale additive contrast')
    l,r=_validate(q.left,admitted),_validate(q.right,admitted)
    _check(q.left.name!=q.right.name and q.left.total.binding.unit==q.right.total.binding.unit
           and q.left.nonnegative==q.right.nonnegative,'incompatible comparative partition units or constraints')
    bindings=tuple(m.binding for m in (*l,*r))
    _check(len({b.variable for b in bindings})==len(bindings) and len({b.coordinate() for b in bindings})==len(bindings),
           'distinct explicit comparative evidence slots required')
    projection=project_structural_evidence(fabric,bindings)
    _check(projection.snapshot_digest==q.snapshot and tuple(x.binding for x in projection.resolutions)==bindings,
           'changed additive evidence projection')
    by={x.binding.variable:x for x in projection.resolutions}
    left,lv=_partition(q.left,by);right,rv=_partition(q.right,by)
    result=dict(contrast=q,projection=projection,left=left,right=right,selected=None,probability=None,actual_history=None,
                grade='CONDITIONAL_ADDITIVE_REPORTING_BOUNDS_NOT_SAMPLING_OR_CAUSAL_INFERENCE')
    if lv is None or rv is None:return dict(result,state='HELD_OR_INCOMPATIBLE_LOCAL_PARTITION',difference=None,equality=None)
    lp,ll,lh=lv;rp,rl,rh=rv;lo,hi=ll-rh,lh-rl;overlap=(max(ll,rl),min(lh,rh))
    return dict(result,state='COMPLETE_CONDITIONAL_ADDITIVE_CONTRAST',difference=dict(point=_pack(lp-rp),bounds=_bounds(lo,hi)),
                equality='COMPATIBLE_WITH_DECLARED_BOUNDS' if overlap[0]<=overlap[1] else 'INCOMPATIBLE_WITH_DECLARED_BOUNDS',
                common_residual=_bounds(*overlap) if overlap[0]<=overlap[1] else None,
                necessary_order='LEFT_GREATER' if lo>0 else 'RIGHT_GREATER' if hi<0 else 'NOT_IDENTIFIED')
