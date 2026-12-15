"""Detached discovery of defeasible report implications and public routes.

No inferred institution, exposure, population estimate or source admission.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from json import loads

from mastra.families import Held
from mastra.predict import cells
from mastra.rivals import _positions


@dataclass(frozen=True)
class Contrast:
    position: tuple
    cases: int
    successes: int
    covered: int
    marked: int

    @property
    def exception_rate(self):
        return Fraction(self.successes-self.covered, self.successes) if self.successes else None

    @property
    def reverse(self):
        return Fraction(self.covered, self.marked) if self.marked else None


@dataclass(frozen=True)
class Break:
    outcome: str
    markers: tuple
    root: Contrast
    local: Contrast
    parents: tuple


@dataclass(frozen=True)
class SearchResult:
    axes: tuple
    receipt: object
    readings: tuple
    positions: tuple
    tolerance: Fraction
    breaks: tuple
    # Counts refer to directed disjunctions, not independent tests.
    considered: int
    subsumed: int
    unvisited: int
    atlas: object


def discover_breaks(study, panel, *, tolerance, budget=256, extent_budget=128):
    """Find minimal near-necessary alternatives that fail inside a position.

    Search all non-position outcomes in round-robin order within each arity.
    Supersets of a pooled cover cannot be *minimal* pooled covers. No
    predictor-score cut or majority-only descent. All counts are full-case.
    """
    axes = tuple(panel)
    positions = tuple(study.positions)
    if (type(tolerance) is not Fraction or not 0 <= tolerance < 1 or
            type(budget) is not int or budget < 1 or type(extent_budget) is not int
            or extent_budget < 1 or axes not in study.panels or not positions
            or not set(positions) <= set(axes)):
        raise ValueError("learned panel, positions, finite budgets and exact tolerance required")
    study._roles(axes)
    targets = tuple(a for a in axes if a not in positions)
    if len(targets) < 2:
        raise ValueError("need at least two report axes")
    answer = study.panels[axes].receipt
    rows = cells(answer)
    for a in targets:
        study._partition(a, {row[axes.index(a)] for row,n in rows})
    # One bit per observed full cell. Bits stand for weighted-by-count
    # configurations, not respondent identities.
    support = [(dict(zip(axes,c)), n) for c,n in rows if n]
    positive = {a:sum(1 << i for i,(c,n) in enumerate(support)
                      if c[a] in study.meanings[a].positive) for a in targets}

    def mass(mask):
        total = 0
        while mask:
            bit = mask & -mask
            total += support[bit.bit_length()-1][1]
            mask ^= bit
        return total

    # All outcomes share the same extent search. Event counts on the
    # atlas refer only to its explicitly named anchor.
    anchor = targets[0]
    atlas,names = _positions(study,axes,anchor,loads(min(study.meanings[anchor].positive)),
                             positions,extent_budget)
    contexts = {}
    def extent(pos):
        if pos not in contexts:
            contexts[pos] = sum(1 << i for i,(c,n) in enumerate(support)
                                if all(c[k]==v for k,v in pos))
        return contexts[pos]
    locations = tuple(tuple((names[j],v) for j,v in m.generator) for m in atlas.motifs)
    minima = defaultdict(list)
    found = []
    seen = skipped = 0
    size = len(targets)
    opportunity = size * (2**(size-1)-1)

    def candidates():
        for arity in range(1,size):
            streams = {a:combinations([b for b in targets if b!=a],arity) for a in targets}
            for group in zip(*streams.values()):
                yield from zip(targets, group)

    for a,markers in candidates():
        if seen+skipped >= budget:
            break
        if any(prev.issubset(markers) for prev in minima[a]):
            skipped += 1
            continue
        seen += 1
        marked = 0
        for b in markers:
            marked |= positive[b]

        def measure(pos):
            mask = extent(pos)
            success = mask & positive[a]
            return Contrast(pos,mass(mask),mass(success),mass(success & marked),mass(mask & marked))

        root = measure(())
        if not root.successes or root.exception_rate > tolerance:
            continue
        minima[a].append(frozenset(markers))
        if root.covered == root.successes:
            continue
        for pos in locations:
            if not pos:
                continue
            local = measure(pos)
            if not local.successes or local.exception_rate <= tolerance:
                continue
            # A deleted literal may give an extent already named differently.
            parents = []
            for i in range(len(pos)):
                parent = pos[:i]+pos[i+1:]
                parents.append(measure(parent))
            if all(p.exception_rate <= tolerance for p in parents):
                found.append(Break(a,markers,root,local,tuple(parents)))
    if study._read(axes)["answer"].ref != answer.ref:
        raise Held("discovery grounds changed")
    return SearchResult(axes,answer.ref,tuple(study.meanings[a] for a in axes),
                        positions,tolerance,tuple(found),seen,skipped,
                        opportunity-seen-skipped,atlas)


@dataclass(frozen=True)
class Practice:
    """One dated opportunity for a bearer to obtain a public standing.

    Slots are conjunctive. Standing is non-rival here, means are not.
    A standing can license many subsequent acts without being consumed.
    """
    name: str
    day: int
    bearer: str
    provider: str
    standing: str
    slots: tuple = ()
    spend: tuple = ()
    veto: tuple = ()


@dataclass(frozen=True)
class Recognition:
    office: str
    slot: str
    issuer: str
    standing: str
    start: int
    end: int  # exclusive
    veto: tuple = ()


@dataclass(frozen=True)
class Document:
    ref: str
    site: str
    published: int
    text: str


@dataclass(frozen=True)
class Interpretation:
    document: str
    excerpt: str
    origin: str
    term: Practice | Recognition


@dataclass(frozen=True)
class Formation:
    field: object
    selected: tuple
    open_slots: tuple
    withheld: tuple
    demand: str


def constitute(documents, readings, *, site, edition, as_of, stocks, demand,
               admitted, committed=()):
    """Backward slice of dated evidence under one proposed reading.

    'admitted' is supplied independently of proposal, at scenario grade
    only. A conjectured acceptance supports a possible route. Unconfirmed
    specifications of an act cannot define its mandatory prerequisites.
    """
    from mastra.field import Activity, Field
    from hashlib import sha256
    from dataclasses import asdict
    import json

    def digest(value):
        return sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

    docs = {}
    for d in documents:
        if not d.ref or not d.text or d.ref in docs or type(d.published) is not int:
            raise Held("missing or ambiguous document")
        docs[d.ref] = d
    if type(as_of) is not int or not site or not edition:
        raise Held("unbound historical cut")
    admitted = frozenset(admitted)
    sources, acts = {}, {}
    producers, charters = defaultdict(list),defaultdict(list)
    withheld = []
    for r in readings:
        d = docs.get(r.document)
        if d is None:
            raise Held("no document for interpretation")
        if d.site != site or d.published > as_of:
            withheld.append(d.ref)
            continue
        if not r.origin or not r.excerpt.strip() or r.excerpt not in d.text:
            raise Held("unlocated interpretation")
        t = r.term
        if type(t) not in (Practice,Recognition):
            raise Held("untyped interpretation")
        if t in sources:
            raise Held("resolve duplicate interpretations before composition")
        # A changed source or reading cannot silently inherit an old decision.
        known = (d,r) in admitted
        sources[t] = (r,known,digest([asdict(d),asdict(r),known]))
        if not t.standing or not all(t.veto):
            raise Held("unbound standing or control")
        if isinstance(t,Practice):
            if (not known or not t.name or t.name in acts or not t.bearer or not t.provider
                    or type(t.day) is not int or len(set(t.slots))!=len(t.slots)
                    or not all(t.slots) or len(dict(t.spend))!=len(t.spend)):
                raise Held("unconfirmed or ambiguous opportunity")
            acts[t.name] = t
            producers[t.provider,t.standing,t.bearer].append(t)
        else:
            if (not all((t.office,t.slot,t.issuer)) or type(t.start) is not int
                    or type(t.end) is not int or t.start>=t.end):
                raise Held("unbound recognition")
            charters[t.office,t.slot].append(t)

    committed = tuple(committed)
    if not {demand,*committed} <= acts.keys():
        raise Held("unlocated historical demand or commitments")
    # Copy no premise from a respondent. Join documentary offers and
    # recognition rules through *the same bearer*, office, and effective time.
    todo = [demand,*committed]
    seen, used, gaps, rules = set(),[],[],[]
    initial = dict(stocks)
    def channel(*args):
        return "@"+digest(args)
    if any(not k or k.startswith("@") for k in (*acts,*initial)):
        raise Held("reserved internal identity")
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        a = acts[name]
        src = sources[a]
        used.append(src)
        token = channel("standing",name)
        initial[token] = 0
        needs = {}
        for slot in a.slots:
            port = channel("accept",name,slot)
            needs[port] = 1
            initial[port] = 0
            candidates = []
            for law in charters[a.provider,slot]:
                if not law.start <= a.day < law.end:
                    continue
                for prior in producers[law.issuer,law.standing,a.bearer]:
                    if prior.day < a.day:
                        candidates.append((law,prior))
            if not candidates:
                gaps.append((name,slot))
            for law,prior in candidates:
                todo.append(prior.name)
                edge = sources[law]
                used.append(edge)
                rules.append(Activity(channel(name,slot,prior.name,edge[2]),2*a.day-1,
                    (a.bearer,law.office,law.issuer),edge[2],
                    requires={channel("standing",prior.name):1},yields={port:1},
                    veto=law.veto,admitted=True if edge[1] else None,
                    admission_known_at=as_of))
        rules.append(Activity(name,2*a.day,(a.provider,a.bearer),src[2],
                              requires=needs,yields={token:1},uses=dict(a.spend),
                              veto=a.veto,admission_known_at=as_of))
    f = Field(site,edition,as_of,initial,rules,committed=committed)
    return Formation(f,tuple(dict.fromkeys(used)),tuple(gaps),tuple(withheld),demand)


@dataclass(frozen=True)
class Inquiry:
    discovery: SearchResult
    fracture: Break
    formation: Formation
    alternatives: tuple
    revisions: tuple


def reopen(study, discovery, fracture, formation, links, *, correspondence,
           issuer=None, jobs=0, route_budget=128):
    """Ask which report(s) an independent alternative would require.

    links binds acts to separately interpreted reports. No inferred role
    from a matching string. No report is demanded from an unmarked route.
    """
    from mastra.referrals import Account, confront

    def current():
        if (study.positions != discovery.positions or
                tuple(study.meanings[k] for k in discovery.axes)!=discovery.readings or
                study._read(discovery.axes)["answer"].ref!=discovery.receipt):
            raise Held("changed discovery evidence or meaning")
    current()
    if fracture not in discovery.breaks or not correspondence:
        raise Held("no grounded exception")
    f = formation.field
    success = links[formation.demand]
    if success.axis != fracture.outcome:
        raise Held("wrong outcome")
    markers = tuple((k,r) for k,r in links.items() if k in f.rules and k!=formation.demand)
    access = f.options((formation.demand,),budget=route_budget)
    if not access.exhaustive:
        raise Held("incomplete route search")
    # The alternative must not itself require any member of the
    # challenged disjunction. Other, non-reporting acts may be pivotal.
    alternatives = tuple(r for r in access.routes if not any(
        k in r.activities and m.axis in fracture.markers for k,m in markers))
    a = Account(formation.demand,f.scope,study.basis_ref,(formation.demand,),success,
                markers,discovery.tolerance,correspondence,position=fracture.local.position)
    # Let the actual necessary clauses determine which axes are relevant.
    # The first pass can settle the question with no further measurement.
    _,domains,_ = study.evidence()
    prefix = tuple(k for k,_ in a.position)
    offered = tuple(dict.fromkeys((*prefix,success.axis,*sorted({
        m.axis for k,m in markers if m.axis in domains and
        any(k in r.activities for r in access.routes)}))))
    trial = confront(study,[(f,a)],offers=(),route_budget=route_budget)[0]
    t = trial.tests[0]
    if t.conclusion == "NO_SUFFICIENT_OFFER":
        focus = t.focus
        if not set(focus)<=set(offered):
            raise Held("unbound measurement")
        revisions = confront(study,[(f,a)],offers=(focus,),issuer=issuer,jobs=jobs,
                             route_budget=route_budget)
    else:
        revisions = (trial,)
    current()
    return Inquiry(discovery,fracture,formation,alternatives,revisions)
