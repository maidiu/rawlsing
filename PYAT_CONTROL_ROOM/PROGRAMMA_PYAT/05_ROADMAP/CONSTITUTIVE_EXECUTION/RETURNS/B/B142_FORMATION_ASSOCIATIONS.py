"""Exact bounded incidence of independently compiled scientific and material IDs.

The owning JointProposal binds the parent, scientific cut and proposal packets.
This is only a pure relation compiler; no admission, world, source or science
owner, no automatic Cartesian association and no conjunction calculation.
"""
from dataclasses import dataclass, replace
from mastra.families import Held


@dataclass(frozen=True)
class Association:
    rival_id: str
    material_id: str
    rationale: str
    warrant: str = ''


@dataclass(frozen=True)
class Relation:
    rival_ids: tuple[str, ...]
    material_ids: tuple[str, ...]
    edges: tuple[Association, ...]
    unsearched: tuple[tuple[str, str], ...]
    unadmitted: tuple[tuple[str, str], ...]


def _text(value, cap=512):
    return type(value) is str and bool(value.strip()) and len(value) <= cap


def _require(ok, reason):
    if not ok:
        raise Held(reason)


def _ids(values, minimum):
    return (type(values) is tuple and minimum <= len(values) <= 8
            and all(_text(v) for v in values) and len(set(values)) == len(values))


def compile_relation(rival_ids, material_ids, proposed, accepted, *, admitted, edge_budget=64):
    """Conserve the complete finite pair census, without inferring any edge.

    `proposed` has empty warrants; `accepted` explicitly supplies exact copies
    with independently warranted admission. Each accepted edge must match its
    proposed IDs and rationale. It contributes only while present in the fixed
    admitted tuple. Absence/revocation leaves that candidate unadmitted, not
    disproved, and does not affect other edges or material alternatives.

    Owner must bind the exact parent/cut/proposal context and recheck live
    admission; this operation does not mint or authenticate that authority.
    Budget caps offered/accepted edges; the full pair census is at most 64.
    Output uses scientific-ID order, then material-ID order.
    """
    _require(_ids(rival_ids, 2) and _ids(material_ids, 1),
             'distinct bounded scientific and material identity censuses required')
    _require(type(edge_budget) is int and 1 <= edge_budget <= 64
             and type(proposed) is tuple and type(accepted) is tuple
             and len(accepted) <= len(proposed) <= edge_budget
             and type(admitted) is tuple, 'bounded explicit association offers and admissions required')
    candidates = {}
    for edge in proposed:
        _require(type(edge) is Association and _text(edge.rival_id) and _text(edge.material_id)
                 and edge.rival_id in rival_ids and edge.material_id in material_ids
                 and _text(edge.rationale, 3000) and type(edge.warrant) is str and edge.warrant == '',
                 'unbound or already warranted association candidate')
        pair = (edge.rival_id, edge.material_id)
        _require(pair not in candidates, 'duplicate proposed association pair')
        candidates[pair] = edge
    chosen = {}
    for edge in accepted:
        _require(type(edge) is Association and _text(edge.rival_id) and _text(edge.material_id)
                 and _text(edge.rationale, 3000) and _text(edge.warrant, 3000),
                 'exact independently warranted association required')
        pair = (edge.rival_id, edge.material_id)
        _require(pair in candidates and pair not in chosen
                 and replace(edge, warrant='') == candidates[pair],
                 'changed or duplicate accepted association')
        chosen[pair] = edge
    # Exact typed equality, not foreign-object equality or a copied warrant.
    # Filter only valid association records; unrelated admitted owner objects
    # are not consulted and cannot impersonate an association.
    live = {a for a in admitted if type(a) is Association and _text(a.rival_id)
            and _text(a.material_id) and _text(a.rationale, 3000) and _text(a.warrant, 3000)}
    edges, unsearched, unadmitted = [], [], []
    for rid in rival_ids:
        for mid in material_ids:
            pair = (rid, mid)
            if pair not in candidates:
                unsearched.append(pair)
            elif pair not in chosen or chosen[pair] not in live:
                unadmitted.append(pair)
            else:
                edges.append(chosen[pair])
    return Relation(rival_ids, material_ids, tuple(edges), tuple(unsearched), tuple(unadmitted))
