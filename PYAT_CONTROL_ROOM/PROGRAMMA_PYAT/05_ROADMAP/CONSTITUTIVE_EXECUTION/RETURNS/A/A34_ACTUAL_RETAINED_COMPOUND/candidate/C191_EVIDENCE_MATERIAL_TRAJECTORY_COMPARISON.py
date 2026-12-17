"""Retained evidence qualifies the C190 historical material/structural court.

Exact source projection belongs to D63. Semantic translations and derived
inquiries require distinct admissions. Missing is not denial; contradicted or
unmapped assertions never silently become unconstrained modeled premises.
"""
from dataclasses import dataclass, replace
from C188_MATERIAL_TRAJECTORY_COMPARISON import Inquiry, Rival, TemporalRival, _plan, _token, _text, _require, read as compare
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralEvidenceBinding, TemporalCoordinate, project_structural_evidence


@dataclass(frozen=True)
class Correspondence:
    slot: str
    time: str
    variable: str
    meanings: tuple
    warrant: str


@dataclass(frozen=True)
class RivalBinding:
    rival: object
    correspondences: tuple
    warrant: str


@dataclass(frozen=True)
class Request:
    inquiry: Inquiry
    snapshot_digest: str
    bindings: tuple
    rivals: tuple
    warrant: str


@dataclass(frozen=True)
class Prepared:
    request: Request
    projection: object
    audits: tuple
    inquiry: Inquiry | None
    state: str
    grade: str = 'RETAINED_SOURCE_ASSERTIONS_AND_MODELED_MATERIAL_COMPARISON_NOT_IDENTIFICATION'


@dataclass(frozen=True)
class Approval:
    prepared: Prepared
    warrant: str


def _correspondences(plan, rival, request, admitted):
    _require(type(plan) is RivalBinding and plan in admitted and plan.rival == rival and _text(plan.warrant)
             and type(plan.correspondences) is tuple and len(plan.correspondences) == len(request.bindings),
             'unadmitted or incomplete rival evidence correspondence')
    account,_,_,_ = _plan(rival,request.inquiry.cells,request.inquiry.times,admitted)
    slots = {b.variable for b in request.bindings}; out = {}
    for c in plan.correspondences:
        _require(type(c) is Correspondence and c in admitted and c.slot in slots and c.slot not in out
                 and c.time in request.inquiry.times and _text(c.variable) and _text(c.warrant)
                 and type(c.meanings) is tuple and 1 <= len(c.meanings) <= 256,
                 'unadmitted or ambiguous source-to-structural correspondence')
        name = TemporalCoordinate(c.time,c.variable).name if type(rival) is TemporalRival else c.variable
        _require(name in account._domain_map,'unknown structural evidence target')
        table = {}
        for pair in c.meanings:
            _require(type(pair) is tuple and len(pair) == 2,'invalid source meaning pair')
            k,v = map(_token,pair)
            _require(k not in table,'ambiguous source meaning')
            table[k] = v
        out[c.slot] = (c,table,account._domain_map[name])
    return out


def prepare(fabric, request, *, admitted):
    _require(type(admitted) is tuple and type(fabric) is EvidenceFabric and fabric in admitted
             and type(request) is Request and request in admitted and type(request.inquiry) is Inquiry
             and request.inquiry in admitted and request.inquiry.history in admitted
             and _text(request.warrant) and request.snapshot_digest == fabric.snapshot_digest
             and type(request.bindings) is tuple and 1 <= len(request.bindings) <= 256
             and all(type(b) is StructuralEvidenceBinding and b in admitted and 'MODELED' not in b.modes for b in request.bindings)
             and len({b.variable for b in request.bindings}) == len(request.bindings)
             and type(request.rivals) is tuple and 2 <= len(request.rivals) == len(request.inquiry.rivals) <= 8,
             'unadmitted, stale or invalid retained evidence inquiry')
    plans = tuple(_correspondences(p,r,request,admitted) for p,r in zip(request.rivals,request.inquiry.rivals))
    projection = project_structural_evidence(fabric,request.bindings)
    _require(projection.snapshot_digest == request.snapshot_digest and tuple(x.binding for x in projection.resolutions) == request.bindings,
             'changed retained evidence projection')
    held = projection.state == 'HELD_EVIDENCE'; audits = []; rivals = []
    for rival,plan in zip(request.inquiry.rivals,plans):
        base = {(t,v):value for t,v,value in rival.baseline}; rows = []
        for resolution in projection.resolutions:
            c,table,domain = plan[resolution.binding.variable]; target = (c.time,c.variable); mapped = None
            state = resolution.state
            if state == 'ASSERTED':
                raw = resolution.asserted_values[0]
                if raw not in table:
                    state = 'HELD_UNMAPPED_ASSERTION'; held = True
                else:
                    mapped = table[raw]
                    if mapped not in domain:
                        state = 'HELD_ASSERTION_OUTSIDE_RIVAL_DOMAIN'; held = True
                    elif target in base and base[target] != mapped:
                        state = 'HELD_SOURCE_PREMISE_DISAGREEMENT'; held = True
                    else:
                        state = 'ASSERTION_MAPPED'; base[target] = mapped
            rows.append((c,resolution,state,mapped))
        audits.append((rival,tuple(rows)))
        rivals.append(replace(rival,baseline=tuple((t,v,value) for (t,v),value in sorted(base.items()))))
    result = None if held else replace(request.inquiry,rivals=tuple(rivals))
    _require(fabric.snapshot_digest == request.snapshot_digest,'changed retained evidence snapshot')
    state = ('HELD_EVIDENCE_OR_CORRESPONDENCE' if held else 'PARTIAL_EVIDENCE_BACKGROUND' if projection.state == 'PARTIAL_BACKGROUND'
             else 'ASSERTED_EVIDENCE_BACKGROUND')
    return Prepared(request,projection,tuple(audits),result,state)


def read(fabric, prepared, *, admitted):
    _require(type(admitted) is tuple and type(prepared) is Prepared and prepared in admitted,
             'unadmitted retained evidence preparation')
    fresh = prepare(fabric,prepared.request,admitted=admitted)
    _require(fresh == prepared,'stale or changed evidence-conditioned material inquiry')
    result = None
    if fresh.inquiry is not None:
        q = fresh.inquiry
        _require(q in admitted and all(r in admitted for r in q.rivals)
                 and any(type(a) is Approval and a.prepared == fresh and _text(a.warrant) for a in admitted),
                 'derived material inquiry requires separate admission')
        result = compare(q,admitted=admitted)
        _require(prepare(fabric,prepared.request,admitted=admitted) == fresh,'changed evidence during material comparison')
    return dict(prepared=fresh,comparison=result,selected=None,actual_history=None,probability=None,
                grade=fresh.grade)
