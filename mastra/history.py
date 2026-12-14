"""P07 comparison plus separately hypothesized trajectories. No linkage."""
from dataclasses import dataclass
from fractions import Fraction as F
from rawlsing_next.pre553_empirical_objects import canonical_json
from mastra.families import Basis, Bound, Event, Held, identify, match


@dataclass(frozen=True)
class Regime:
    before: str
    after: str
    allowed: frozenset
    warrant: str


def backfill(compare, *, premise, times, left, right, regimes, event,
             given=match(), cell_budget=65536):
    """Conditional model sensitivity, including pre-anchor and rupture times.

    compare is the live P07 owner invocation, not its saved output. The
    imposed endpoint masses are descriptive calibrations. A caller supplies
    the ordered domains, time mapping, transition support and premise.
    """
    receipt = compare()
    movement = receipt["movement"]
    if movement is None:
        raise Held(receipt["state"])
    if not premise or left not in times or right not in times or list(times).index(left)>=list(times).index(right):
        raise ValueError("explicit path hypothesis and ordered anchor mapping required")
    basis = Basis(receipt["use_ref"]["content_hash"],canonical_json(list(times)),
                  "modeled mass calibrated to raw sample",premise)
    bs = []
    for position in movement["positions"]:
        for cell in position["cells"]:
            state = canonical_json([position["position"],cell["repertoire"]])
            for name,axis in [("left",left),("right",right)]:
                weight = F(*cell[name+"_joint"]["$exact_fraction"])
                bs.append(Bound(basis,receipt["receipt_hash"],match(**{axis:state}),weight,weight))
    edges = list(zip(times,list(times)[1:]))
    if [(r.before,r.after) for r in regimes]!=edges:
        raise ValueError("missing regime, no automatic continuity")
    for r in regimes:
        bs.append(Bound(basis,r.warrant,Event((r.before,r.after),r.allowed),1,1))
    outcome = identify(times,basis,bs,event,given,cell_budget=cell_budget)
    if compare()!=receipt:
        raise Held("changed temporal comparison")
    return dict(grade="HYPOTHETICAL_PATH_FAMILY",premise=premise,anchors=(left,right),
                comparison=receipt,answer=outcome,observed_transitions=None,interpolation=None)
