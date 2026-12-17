"""Retained experimental experience with explicit cross-receipt alignment.

Join evidence grades, not model assignments from different experimental units.
Only an independently admitted alignment licenses comparing the receipts as
readings of one conditional prediction vector. Contradiction can reopen a
previously narrowed support; this is not monotone deletion of mechanisms.
"""
from dataclasses import asdict, dataclass, replace
from B163_STRUCTURAL_EXPERIMENT import Plan
from B164_STRUCTURAL_RECEIVING import Result, _contract


@dataclass(frozen=True)
class Alignment:
    plan: str
    results: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class Experience:
    alignment: Alignment
    cells: tuple
    candidates: tuple
    surviving: tuple[str, ...]
    status: str
    predecessor: str | None
    grade: str
    identity: str


_GRADES = {
    'UNRESOLVED': (False, False),
    'SUPPORTED_ONLY': (True, False),
    'COUNTERSUPPORTED_ONLY': (False, True),
    'CONFLICTED': (True, True),
}


def _merge(planned, results, alignment, admitted, hold):
    if (type(planned) is not Plan or type(results) is not tuple or not 1 <= len(results) <= 64
            or any(type(r) is not Result or r.receipt.plan != planned.identity for r in results)
            or type(alignment) is not Alignment or alignment not in admitted
            or alignment.plan != planned.identity or type(alignment.results) is not tuple
            or alignment.results != tuple(r.identity for r in results)
            or len(set(alignment.results)) != len(results)
            or type(alignment.warrant) is not str or not alignment.warrant.strip()
            or len(alignment.warrant) > 4096):
        raise hold('unadmitted or unrelated cross-receipt alignment')
    cells = {}
    for r in results:
        for i, j, k, p, observed, label in r.readings:
            if (type(i) is not int or type(j) is not int or not 0 <= i < len(planned.design.experiments)
                    or not 0 <= j < len(planned.design.experiments[i].probes)
                    or planned.design.experiments[i].key != k
                    or planned.design.experiments[i].probes[j] != p or label not in _GRADES):
                raise hold('unbound retained experiment reading')
            cells.setdefault((i, j, k, p), []).append((r.identity, r.receipt.observation_pin, observed, label))
    merged = []
    for (i, j, k, p), readings in sorted(cells.items()):
        flags = tuple(any(_GRADES[x[3]][n] for x in readings) for n in (0, 1))
        grade = next(key for key, v in _GRADES.items() if v == flags)
        merged.append((i, j, k, p, grade, tuple(readings)))
    constraints = tuple((i, j, k, p, 'aligned receipt experience', label) for i,j,k,p,label,_ in merged)
    return tuple(merged), _contract(planned.outcome_support, constraints)


def _build(planned, results, alignment, admitted, hold, digest, predecessor):
    cells, (candidates, surviving, status) = _merge(planned, results, alignment, admitted, hold)
    e = Experience(alignment, cells, candidates, surviving, status, predecessor,
                   'ALIGNED_CONDITIONAL_EXPERIENCE_NOT_CAUSAL_IDENTIFICATION', '')
    return replace(e, identity=digest({k: v for k,v in asdict(e).items() if k != 'identity'}))


def _replay_frames(planned, baseline, baseline_fabric, results, frames, baseline_admitted):
    from B164_STRUCTURAL_RECEIVING import verify
    from B155_OBSERVATION_SCIENCE import ScienceHold
    if (type(results) is not tuple or type(frames) is not tuple or len(results) != len(frames)
            or not 1 <= len(results) <= 64 or type(baseline_admitted) is not tuple):
        raise ScienceHold('exact independent receiving frames required')
    for r, frame in zip(results, frames):
        if type(frame) is not tuple or len(frame) != 2 or type(frame[1]) is not tuple:
            raise ScienceHold('invalid independent receiving frame')
        verify(r, planned, baseline, baseline_fabric, frame[0],
               baseline_admitted=baseline_admitted, admitted=frame[1])


def consolidate(planned, baseline, baseline_fabric, results, frames, alignment, *, baseline_admitted, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if type(admitted) is not tuple:
        raise ScienceHold('independent alignment admissions required')
    _replay_frames(planned, baseline, baseline_fabric, results, frames, baseline_admitted)
    return _build(planned, results, alignment, admitted, ScienceHold, digest, None)


def verify_history(history, planned, baseline, baseline_fabric, results, frames, *, baseline_admitted, admitted):
    """Replay every retained revision as a strict prefix of the supplied receipt census."""
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if type(history) is not tuple or not history or len(history) > 64 or type(admitted) is not tuple:
        raise ScienceHold('bounded retained experience history required')
    _replay_frames(planned, baseline, baseline_fabric, results, frames, baseline_admitted)
    previous = None
    size = 0
    for item in history:
        if type(item) is not Experience or type(item.alignment) is not Alignment:
            raise ScienceHold('invalid retained experience revision')
        n = len(item.alignment.results)
        if not size < n <= len(results):
            raise ScienceHold('non-growing experiment receipt history')
        expected = _build(planned, results[:n], item.alignment, admitted, ScienceHold, digest,
                          None if previous is None else previous.identity)
        if item != expected:
            raise ScienceHold('changed retained experiment experience')
        previous, size = item, n
    if size != len(results):
        raise ScienceHold('omitted experiment receipt revision')
    return previous


def extend(history, planned, baseline, baseline_fabric, results, frames, alignment, *, baseline_admitted, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if type(history) is not tuple or not history or len(history) >= 64 or type(results) is not tuple or type(frames) is not tuple:
        raise ScienceHold('bounded previous experience and new receiving census required')
    last = history[-1]
    if type(last) is not Experience or type(last.alignment) is not Alignment:
        raise ScienceHold('invalid prior experience')
    n = len(last.alignment.results)
    if n >= len(results) or len(results) != len(frames):
        raise ScienceHold('new independently received result required')
    verify_history(history, planned, baseline, baseline_fabric, results[:n], frames[:n],
                   baseline_admitted=baseline_admitted, admitted=admitted)
    _replay_frames(planned, baseline, baseline_fabric, results[n:], frames[n:], baseline_admitted)
    next_item = _build(planned, results, alignment, admitted, ScienceHold, digest, last.identity)
    return (*history, next_item)
