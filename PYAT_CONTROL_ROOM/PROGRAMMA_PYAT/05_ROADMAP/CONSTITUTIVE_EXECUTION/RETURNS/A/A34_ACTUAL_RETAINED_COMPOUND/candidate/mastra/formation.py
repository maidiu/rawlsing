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
class Condition:
    """Standing required of a specified party before an office."""
    bearer: str
    office: str
    slot: str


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
    conditions: tuple = ()
    work: str = ""  # exact public content, without an uptake claim

    def requirements(self):
        return tuple(Condition(self.bearer,self.provider,s) for s in self.slots)+self.conditions


@dataclass(frozen=True)
class Recognition:
    office: str
    slot: str
    issuer: str
    standing: str
    start: int
    end: int  # exclusive
    veto: tuple = ()
    work: str = ""  # when specified, the standing alone is insufficient


@dataclass(frozen=True)
class Document:
    ref: str
    site: str
    published: int
    text: str


@dataclass(frozen=True)
class Ruling:
    """An isolated decision on a complete bundle for this particular slot."""
    office: str
    slot: str
    day: int
    presented: tuple  # (issuer, standing) pairs
    accepted: bool


@dataclass(frozen=True)
class Tally:
    """Possible numbers of separately recognized items, not joint awards."""
    office: str
    slot: str
    day: int
    items: tuple
    totals: tuple


@dataclass(frozen=True)
class Dispatch:
    """A standing circular on issue, or on validation for a named slot.

    Start, end and arrival are activity ticks. Each eligible act sends
    a distinct receipt. Non-arrival is observable at the deadline.
    """
    edition: str
    issuer: str
    standing: str
    bearer: str
    audience: str
    start: int
    end: int
    arrival: int
    veto: tuple
    validation: Condition | None = None
    work: str = ""


@dataclass(frozen=True)
class Interpretation:
    document: str
    excerpt: str
    origin: str
    term: Practice | Recognition | Ruling | Tally | Dispatch


@dataclass(frozen=True)
class Formation:
    field: object
    selected: tuple
    open_slots: tuple
    withheld: tuple
    demand: str
    archive: tuple
    transmissions: tuple
    initial: tuple

    def trace(self, route):
        """Public acts and recognitions on one witness, in date order."""
        return tuple(step for key,step in self.transmissions if key in route.activities)


def constitute(documents, readings, *, site, edition, as_of, stocks, demand,
               admitted, committed=(), include=()):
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
        if not t.standing or not all(t.veto) or type(t.work) is not str:
            raise Held("unbound standing or control")
        if isinstance(t,Practice):
            if (not known or not t.name or t.name in acts or not t.bearer or not t.provider
                    or type(t.day) is not int or len(set(t.slots))!=len(t.slots)
                    or not all(t.slots) or len(dict(t.spend))!=len(t.spend)):
                raise Held("unconfirmed or ambiguous opportunity")
            req = t.requirements()
            if (len(set(req))!=len(req) or any(type(c) is not Condition or
                    not all((c.bearer,c.office,c.slot)) for c in req)):
                raise Held("unbound or repeated standing condition")
            acts[t.name] = t
            producers[t.provider,t.standing,t.bearer].append(t)
        else:
            if (not all((t.office,t.slot,t.issuer)) or type(t.start) is not int
                    or type(t.end) is not int or t.start>=t.end):
                raise Held("unbound recognition")
            charters[t.office,t.slot].append(t)

    committed = tuple(committed)
    include = tuple(include)
    if not {demand,*committed,*include} <= acts.keys():
        raise Held("unlocated historical demand or commitments")
    # Copy no premise from a respondent. Join documentary offers and
    # recognition rules through *the same bearer*, office, and effective time.
    todo = [demand,*committed,*include]
    seen, used, gaps, rules = set(),[],[],[]
    steps = {}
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
        steps[name] = a
        for c in a.requirements():
            port = channel("accept",name,asdict(c))
            needs[port] = 1
            initial[port] = 0
            candidates = []
            for law in charters[c.office,c.slot]:
                if not law.start <= a.day < law.end:
                    continue
                for prior in producers[law.issuer,law.standing,c.bearer]:
                    if prior.day < a.day and (not law.work or law.work==prior.work):
                        candidates.append((law,prior))
            if not candidates:
                gaps.append((name,c))
            for law,prior in candidates:
                todo.append(prior.name)
                edge = sources[law]
                used.append(edge)
                key = channel(port,prior.name,edge[2])
                steps[key] = (prior.name,law,c,name)
                rules.append(Activity(key,2*a.day-1,
                    (c.bearer,law.office,law.issuer),edge[2],
                    requires={channel("standing",prior.name):1},yields={port:1},
                    veto=law.veto,admitted=True if edge[1] else None,
                    admission_known_at=as_of))
        rules.append(Activity(name,2*a.day,(a.provider,a.bearer),src[2],
                              requires=needs,yields={token:1},uses=dict(a.spend),
                              veto=a.veto,admission_known_at=as_of))
    f = Field(site,edition,as_of,initial,rules,committed=committed)
    ordered = sorted(steps.items(),key=lambda p:(f.rules[p[0]].at,p[0]))
    return Formation(f,tuple(dict.fromkeys(used)),tuple(gaps),tuple(withheld),demand,
                     tuple(sources.values()),tuple(ordered),tuple(initial.items()))


@dataclass(frozen=True)
class Inquiry:
    discovery: SearchResult
    fracture: Break
    formation: Formation
    alternatives: tuple
    revisions: tuple


def _menu(study,focus,package_budget):
    # Only projections of this report question. Skip subsets
    # already implied by a retained complete common-frame panel.
    menu = []
    for size in range(1,len(focus)+1):
        for axes in combinations(focus,size):
            if any(set(axes)<=set(panel) for panel in study.panels):
                continue
            if len(menu)>=package_budget:
                raise Held("incomplete projection menu")
            menu.append(axes)
    return tuple(menu)


def reopen(study, discovery, fracture, formation, links, *, correspondence,
           issuer=None, jobs=0, route_budget=128, package_budget=None, fresh_cells=None):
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
    if formation.open_slots:
        # Absence of a producer in the archive is not a prohibition.
        return Inquiry(discovery,fracture,formation,(),())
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
    trial = confront(study,[(f,a)],offers=(),route_budget=route_budget)[0]
    t = trial.tests[0]
    if t.conclusion == "NO_SUFFICIENT_OFFER":
        focus = t.focus
        offers = (focus,)
        if package_budget is not None:
            offers = _menu(study,focus,package_budget)
        revisions = confront(study,[(f,a)],offers=offers,issuer=issuer,jobs=jobs,
                             route_budget=route_budget,package_budget=package_budget,
                             fresh_cells=fresh_cells,adaptive=package_budget is not None)
    else:
        revisions = (trial,)
    current()
    return Inquiry(discovery,fracture,formation,alternatives,revisions)


@dataclass(frozen=True)
class Question:
    site: str
    edition: str
    as_of: int
    day: int
    office: str
    slot: str
    issuer: str
    standing: str
    grounds: tuple  # alternative documentary derivations
    work: str = ""


@dataclass(frozen=True)
class Investigation:
    before: Inquiry
    questions: tuple
    returns: tuple
    after: Inquiry
    deductions: tuple
    explanations: tuple


@dataclass(frozen=True)
class Explanation:
    required: tuple
    # Conditional enabling histories, never actual performances.
    paths: tuple
    # Counts still incompatible even granting all proposed substitutions.
    residual: int
    # Sharp conditional rate of explicit failures on retained evidence.
    conflict: object
    robust: bool
    # Conditions on a route outside the measured focus still need testing.
    untested: tuple


def _questions(study, before, links, site, edition, as_of, documents, readings,
               admitted, stocks, committed, route_budget):
    """Which missing recognitions together could remove the measured contradiction?

    Follow earlier offers even behind a conjectured acceptance, respecting
    the holder of each standing. Only admitted terms can ground analogies.
    """
    f,b = before.formation,before.fracture
    if (not before.revisions or
            before.revisions[-1].tests[0].conclusion!="CONTRADICTED"):
        return (),()
    evidence = {r.term:(r,digest) for r,known,digest in f.archive if known}
    by_slot,peers,offers = defaultdict(list),defaultdict(list),defaultdict(list)
    acts = {}
    for t in evidence:
        if isinstance(t,Recognition):
            by_slot[t.office,t.slot].append(t)
            peers[t.slot,t.issuer,t.standing,t.work].append(t)
        else:
            acts[t.name] = t
            offers[t.provider,t.standing,t.bearer].append(t)
    paths = defaultdict(list)
    todo = [acts[f.demand]]
    visited = set()
    while todo:
        goal = todo.pop()
        if goal in visited:
            continue
        visited.add(goal)
        day = goal.day
        def live(t):
            return t.start<=day<t.end
        for c in goal.requirements():
            def prior(law):
                return [a for a in offers[law.issuer,law.standing,c.bearer]
                        if a.day<day and (not law.work or law.work==a.work)]
            local_rules = [t for t in by_slot[c.office,c.slot] if live(t)]
            present = {(r.term.issuer,r.term.standing,r.term.work) for r,_,_ in f.archive
                       if isinstance(r.term,Recognition) and live(r.term)
                       and (r.term.office,r.term.slot)==(c.office,c.slot)}
            for local in local_rules:
                originals = prior(local)
                todo.extend(originals)
                if not originals:
                    continue
                for shared in peers[c.slot,local.issuer,local.standing,local.work]:
                    if not live(shared) or shared.office==c.office:
                        continue
                    for alt in by_slot[shared.office,c.slot]:
                        if (not live(alt) or (alt.issuer,alt.standing,alt.work) in present
                                or (alt.issuer,alt.standing,"") in present):
                            continue
                        for substitute in prior(alt):
                            # A work-specific precedent cannot establish a
                            # general recognition for another public work.
                            law = Recognition(c.office,c.slot,alt.issuer,alt.standing,
                                              day,day+1,work=alt.work)
                            todo.append(substitute)
                            for original in originals:
                                paths[law].append(tuple(evidence[t] for t in
                                    (goal,original,local,shared,alt,substitute)))
    if not paths:
        return (),()
    questions,proposals = {},[]
    for law,grounds in paths.items():
        questions[law] = Question(site,edition,as_of,law.start,law.office,law.slot,
                                  law.issuer,law.standing,tuple(grounds),law.work)
        precedent = grounds[0][4][0]
        proposals.append(Interpretation(precedent.document,precedent.excerpt,
                                         "hypothetical transfer only",law))
    hypothetical = constitute(documents,[*readings,*proposals],site=site,edition=edition,
                       as_of=as_of,stocks=stocks,demand=f.demand,admitted=admitted,committed=committed)
    edges = {k:step[1] for k,step in hypothetical.transmissions
             if type(step) is tuple and step[1] in questions}
    forbidden = hypothetical.field.unknown-edges.keys()
    access = hypothetical.field.options((f.demand,),forbidden=forbidden,budget=route_budget)
    if not access.exhaustive:
        raise Held("incomplete counterfactual routes")
    return _explanations(study,before,questions,hypothetical,access.routes,edges,
                         links,route_budget)


def _explanations(study,before,questions,hypothetical,routes,edges,links,budget):
    """Invert the lower reporting test over ALL retained compatible tables."""
    from itertools import product
    from math import prod
    from mastra.predict import monotone_boundary
    from mastra.referrals import _marker_status
    from mastra.families import Event,identify
    laws = tuple(law for law in questions if law in {
        edges[k] for route in routes for k in route.activities if k in edges})
    if not laws:
        return (),()
    basis,domains,bounds = study.evidence()
    b = before.fracture
    threshold = before.discovery.tolerance
    success = links[hypothetical.demand]
    position = dict(b.local.position)
    marker = {}
    options = []
    for route in routes:
        need = frozenset(edges[k] for k in route.activities if k in edges)
        reported,missing = set(),set()
        for k,r in links.items():
            if k==hypothetical.demand or k not in route.activities:
                continue
            if r.axis==success.axis or marker.setdefault(r.axis,r)!=r:
                raise Held("ambiguous counterfactual marker")
            if _marker_status(study,r,domains):
                missing.add(r.axis)
            else:
                reported.add(r.axis)
        options.append((need,reported,frozenset(missing),route))
    names = tuple(sorted(set().union(*(v for _,v,_,_ in options))))
    study._roles((*position,success.axis,*names))
    given = Event((*position,success.axis),frozenset((*position.values(),v)
                  for v in success.reading.positive))
    if prod(len(domains[a]) for a in names)>65536:
        raise Held("unsearched counterfactual support")
    signatures = {}
    for row in product(*(domains[a] for a in names)):
        signatures[row] = {a for a,v in zip(names,row) if v in marker[a].reading.negative}
    cache = {}
    def remaining(indices):
        if indices not in cache:
            if len(cache)>=budget:
                return None
            chosen = {laws[i] for i in indices}
            active = [reports for need,reports,_,_ in options if need<=chosen]
            denied = frozenset(row for row,d in signatures.items()
                               if all(d.intersection(reports) for reports in active))
            answer = identify(domains,basis,bounds,Event(names,denied),given)
            if answer.may_be_undefined or answer.lower is None:
                raise Held("unresolved reporting denominator")
            cache[indices] = answer
        return cache[indices]
    found = {}
    for bound in ("lower","upper"):
        minima,_,todo = monotone_boundary(tuple(range(len(laws))),remaining,
                                         lambda r:getattr(r,bound)<=threshold)
        if todo is not None:
            raise Held("incomplete documentary explanation search")
        found.update(minima)
    explanations = []
    for indices,conflict in found.items():
        if not indices:
            raise Held("baseline already escapes the claimed conflict")
        chosen = {laws[i] for i in indices}
        paths = tuple((hypothetical.trace(route),missing)
                      for need,_,missing,route in options if need and need<=chosen)
        residual = b.local.successes*conflict.lower
        if residual.denominator!=1:
            raise Held("incompatible success count")
        explanations.append(Explanation(tuple(questions[laws[i]] for i in indices),
                         tuple(p for p,_ in paths),int(residual),conflict,conflict.upper<=threshold,
                         tuple(u for _,u in paths)))
    explanations = tuple(explanations)
    return tuple(dict.fromkeys(q for e in explanations for q in e.required)),explanations


@dataclass(frozen=True)
class Register:
    """Independent scenario warrant for comparable, deterministic decisions.

    Within this cut acceptance is increasing with the presented bundle,
    empty presentation fails, and a sufficient subbundle of at most
    max_size credentials exists in every accepted case. Veto is separately
    warranted. None imposes no size limit.
    """
    site: str
    edition: str
    office: str
    slot: str
    day: int
    warrant: str
    veto: tuple
    max_size: int | None = None


@dataclass(frozen=True)
class Docket:
    register: Register
    cases: tuple  # (Document, Interpretation) pairs


@dataclass(frozen=True)
class Deduction:
    question: Question
    docket: Docket
    conclusion: str
    # For each positive decision, a sufficient bundle in one possible
    # policy that never has to accept the queried singleton, if any.
    counterpolicy: tuple
    derived: tuple | None


def _cases(docket, admitted, site, edition, as_of, office, slot, day):
    h = docket.register
    if (h not in admitted or not h.warrant or not all(h.veto) or
            (h.site,h.edition,h.office,h.slot,h.day)!=(site,edition,office,slot,day)
            or (h.max_size is not None and (type(h.max_size) is not int or h.max_size<1))):
        raise Held("unqualified decision regime")
    positive,negative = [],[]
    seen = set()
    for d,r in docket.cases:
        t = r.term
        if ((d,r) not in admitted or not d.ref or d.ref in seen or d.site!=site
                or d.published>as_of or d.ref!=r.document or not r.origin
                or not r.excerpt.strip() or r.excerpt not in d.text or type(t) is not Ruling
                or (t.office,t.slot,t.day)!=(h.office,h.slot,h.day)
                or type(t.accepted) is not bool or len(set(t.presented))!=len(t.presented)
                or any(type(k) is not tuple or len(k)!=2 or not all(k) for k in t.presented)):
            raise Held("unqualified decision evidence")
        seen.add(d.ref)
        if t.accepted:
            positive.append((d,r))
        else:
            negative.append(frozenset(t.presented))
    return positive,negative


def infer_recognition(q, docket, admitted):
    """Sharp answer for a singleton under the register's policy class.

    A denial forbids every subset. A positive requires some surviving
    subbundle. Witnesses may be combined by union of their upward cones.
    """
    from dataclasses import asdict
    from hashlib import sha256
    import json
    if q.work:
        raise Held("register lacks work-specific rulings")
    h = docket.register
    positive,negative = _cases(docket,admitted,q.site,q.edition,q.as_of,q.office,q.slot,q.day)
    wanted = frozenset(((q.issuer,q.standing),))
    def allowed(bundle):
        return not any(bundle<=n for n in negative)
    counter = []
    forced = None
    for d,r in positive:
        keys = r.term.presented
        n = min(h.max_size or len(keys),len(keys))
        # Checking largest permitted bundles suffices by monotonicity.
        # A non-singleton cannot be a subset of the queried singleton.
        witness = next((b for b in combinations(keys,n)
                        if b and frozenset(b)!=wanted and allowed(frozenset(b))),None)
        if witness:
            counter.append(witness)
        elif wanted<=set(keys) and allowed(wanted):
            forced = d,r
        else:
            return Deduction(q,docket,"INCONSISTENT",(),None)
    if not forced:
        return Deduction(q,docket,"OPEN" if allowed(wanted) else "DENIED",tuple(counter),None)
    # Keep the actual positive excerpt and bind *all* decisions and the
    # model warrant. A derivation never masquerades as a quoted statute.
    d,r = forced
    key = sha256(json.dumps(asdict(docket),sort_keys=True).encode()).hexdigest()
    rule = Recognition(q.office,q.slot,q.issuer,q.standing,q.day,q.day+1,h.veto)
    result = Interpretation(d.ref,r.excerpt,"derived under register "+key,rule)
    return Deduction(q,docket,"ENTAILED",(),(d,result))


def investigate(study, discovery, fracture, *, documents, readings, admitted,
                site, edition, as_of, stocks, links, correspondence, consult,
                demand=None, committed=(), issuer=None, jobs=0, route_budget=128,
                package_budget=None, fresh_cells=None):
    """Test grounded premises and seek documentary evidence for contradictions.

    consult(question) returns None, a document and reading, or a Docket.
    Admission is external, never inferred from the return or later fit.
    """
    documents,readings,admitted = list(documents),list(readings),frozenset(admitted)
    if demand is None:
        names = {r.term.name for r in readings if type(r.term) is Practice and
                 r.term.name in links and links[r.term.name].axis==fracture.outcome
                 and any(d.ref==r.document and d.site==site and d.published<=as_of
                         and (d,r) in admitted for d in documents)}
        if len(names)!=1:
            raise Held("ambiguous or absent outcome correspondence")
        demand, = names
    committed = tuple(committed)
    def examine(jobs):
        f = constitute(documents,readings,site=site,edition=edition,as_of=as_of,
                       stocks=stocks,demand=demand,admitted=admitted,committed=committed)
        if f.field.unknown:
            jobs = 0
        return reopen(study,discovery,fracture,f,links,correspondence=correspondence,
                      issuer=issuer,jobs=jobs,route_budget=route_budget,
                      package_budget=package_budget,fresh_cells=fresh_cells)
    # A known alternative can itself require measurement before the
    # contradiction that motivates a documentary question is identifiable.
    initial_calls = study.calls
    before = examine(jobs)
    jobs -= study.calls-initial_calls
    if fresh_cells is not None and before.revisions:
        fresh_cells -= before.revisions[-1].spent
    questions,explanations = _questions(study,before,links,site,edition,as_of,documents,readings,
                                         admitted,stocks,committed,route_budget)
    returns,deductions = [],[]
    for q in questions:
        result = consult(q)
        if result is None:
            continue
        if type(result) is Docket:
            decision = infer_recognition(q,result,admitted)
            deductions.append(decision)
            if not decision.derived:
                continue
            result = decision.derived
            admitted = admitted | {result}
        d,r = result
        t = r.term
        if (d.site!=site or d.published>as_of or d.ref!=r.document or
                not isinstance(t,Recognition) or not t.start<=q.day<t.end or t.work!=q.work or
                (t.office,t.slot,t.issuer,t.standing)!=(q.office,q.slot,q.issuer,q.standing)):
            raise Held("return does not answer the documentary question")
        returns.append((q,d,r,(d,r) in admitted))
        if d not in documents:
            documents.append(d)
        if r not in readings:
            readings.append(r)
    # A proposal alone may expose sensitivity. Do not spend a new job on it.
    after = before
    if returns:
        after = examine(jobs if all(entry[-1] for entry in returns) else 0)
    return Investigation(before,questions,tuple(returns),after,tuple(deductions),explanations)


def _grounds(study,inquiry):
    if not inquiry.revisions:
        raise Held("no tested report implication")
    t = inquiry.revisions[-1].tests[0]
    d,b = inquiry.discovery,inquiry.fracture
    if not t.focus:
        raise Held("requires a measured joint")
    if (study.positions!=d.positions or study._read(d.axes)["answer"].ref!=d.receipt or
            tuple(study.meanings[k] for k in d.axes)!=d.readings):
        raise Held("changed discovery grounds")
    for _,r in t.account.markers:
        if r.axis in t.focus and (study.refs[r.axis]!=r.target or study.meanings[r.axis]!=r.reading):
            raise Held("changed marker")
    study._roles(t.focus)
    return t,b


@dataclass(frozen=True)
class Comparison:
    roles: tuple
    denominators: tuple
    numerators: tuple
    greater: object
    proofs: tuple


@dataclass(frozen=True)
class Loss:
    broader: tuple
    denominators: tuple
    lost: object
    proof: object


def losses(study,inquiry,*,package_budget=128):
    """Where does a broader positive report contrast vanish in the intersection?"""
    return _compare(study,inquiry,package_budget,True)


def contrast(study,inquiry,*,package_budget=128):
    """Among deniers, compare alternative reporting with vs without success.

    The discovery panel fixes both denominators. Each numerator and
    the direction have separate proofs over the same compatible family.
    """
    return _compare(study,inquiry,package_budget,False)


def _compare(study,inquiry,package_budget,across):
    from mastra.families import separate_each
    t,b = _grounds(study,inquiry)
    position = dict(b.local.position)
    extra = set(t.focus)-set(position)-{b.outcome}-set(b.markers)
    if (len(b.markers)!=1 or len(extra)!=1 or
            t.clauses!=(frozenset((*b.markers,*extra)),)):
        raise Held("requires one report alternative")
    y,z,p = b.outcome,b.markers[0],next(iter(extra))
    basis,domains,bounds = study.evidence()
    meanings = study.meanings
    for k in (y,z,p):
        study._partition(k,domains[k])

    def totals(axes,rows,alternative,where):
        result = [0,0]
        for key,n in rows:
            row = dict(zip(axes,key))
            if (all(row[a]==v for a,v in where) and
                    row[z] in meanings[z].negative and
                    (not alternative or row[p] in meanings[p].positive)):
                result[int(row[y] in meanings[y].negative)] += n
        return tuple(result)

    axes = inquiry.discovery.axes
    measured = cells(study.panels[axes].receipt)
    local = b.local.position
    den = totals(axes,measured,False,local)
    broader = tuple(dict.fromkeys(c.position for c in (b.root,*b.parents)))
    groups = tuple((pos,totals(axes,measured,False,pos)) for pos in broader) if across else ()
    if not all(den):
        if across:
            return tuple(Loss(pos,d,None,None) for pos,d in groups)
        return Comparison((y,z,p),den,(None,None),None,())
    def decisions(table):
        a,c = totals(t.focus,table.items(),True,local)
        difference = a*den[1]-c*den[0]
        if not across:
            return difference>0,a,c
        # Joint decision. Separate marginal verdicts can obscure that the
        # conjunction is impossible on any single compatible table.
        from z3 import And
        for_group = []
        for pos,d in groups:
            u,v = totals(t.focus,table.items(),True,pos)
            gain = u*d[1]-v*d[0]
            for_group.append((gain>0 and difference<=0) if type(gain) is int
                             else And(gain>0,difference<=0))
        return tuple(for_group)
    proofs = separate_each(domains,basis,bounds,t.focus,decisions,
                           _menu(study,t.focus,package_budget),package_budget=package_budget)
    if across:
        return tuple(Loss(pos,d,value if proof.selected==() else None,proof)
                     for (pos,d),value,proof in zip(groups,decisions(proofs[0].example),proofs))
    greater,a,c = (value if proof.selected==() else None
                   for value,proof in zip(decisions(proofs[0].example),proofs))
    return Comparison((y,z,p),den,(a,c),greater,proofs)


def _measured(study,inquiry):
    t,b = _grounds(study,inquiry)
    if not t.observation:
        raise Held("requires a measured joint")
    panel = next((p for p in study.panels.values() if p.receipt.ref==t.observation[0]),None)
    if panel is None or study._read(panel.axes)["answer"].ref!=t.observation[0]:
        raise Held("changed report joint")
    return panel,t,b


def reanalyse(study, inquiry, *, budget=128, tolerance=Fraction(0)):
    """What, if anything, determines the original outcome on the new joint?

    Return the pooled and local boundaries. Positions remain available
    predictors outside the local conditioning set. Spend per extent.
    """
    from mastra.predict import determinants
    panel,t,b = _measured(study,inquiry)
    axes = panel.axes
    def boundary(position):
        return determinants(panel.receipt,(axes.index(b.outcome),),
            tuple(axes.index(k) for k in t.focus if k!=b.outcome and k not in dict(position)),
            context=tuple((axes.index(k),v) for k,v in position),
            tolerance=tolerance,budget=budget,numerical=study.numerical)
    return axes,boundary(()),boundary(b.local.position)


def distinguish(study, inquiry, authority):
    """R16 rival. Does the additional marker actually distinguish successes
    among people who deny the original marker in the discovered position?
    This conditional contrast has its own denominator and can be undefined.
    """
    from relational_context import develop_social_concept
    from rawlsing_next.pre553_empirical_objects import canonical_json,exact_ref
    from rawlsing_next.pre553_s04_dynamic_research import (
        S04DynamicQuestion,S04DynamicResearchSession,SOURCEFREE_ONLY_ASSERTION)
    panel,t,b = _measured(study,inquiry)
    axes = panel.axes
    position = dict(b.local.position)
    extra = set(t.focus)-set(position)-{b.outcome}-set(b.markers)
    if (len(position)!=2 or len(b.markers)!=1 or len(extra)!=1 or
            set(t.focus)!=set(axes) or t.clauses!=(frozenset((*b.markers,*extra)),)):
        raise Held("requires an observed two-position, two-alternative report test")
    y,z,p = b.outcome,b.markers[0],next(iter(extra))
    read = study._read(axes)
    owner = next(o for o in (study.cold,*study.acquired)
                 if o._question_root()==read["selected_product_root"])
    query = owner._question_query(read["selected_query_ref"])
    if tuple(map(exact_ref,query.target_refs))!=tuple(study.refs[a] for a in axes):
        raise Held("requires the issued joint in exact order")
    meanings = study.meanings
    action,original,other = (meanings[k].meaning for k in (y,z,p))
    concept = f"Among those denying [{original}], [{other}] is more frequent with [{action}]"
    rival = f"[{other}] is equally or more frequent without [{action}] in this comparison"
    where = {axes.index(k):v for k,v in position.items()}
    roles = tuple(axes.index(k) for k in (y,z,p))
    question = S04DynamicQuestion(query.ref,exact_ref(query.condition_predicate_ref),min(where))
    spec = dict(question=question,description=concept+" within "+canonical_json(b.local.position),
                position_axes=tuple(sorted(where)),repertoire_axes=roles,
                axis_meanings={i:meanings[a].meaning for i,a in enumerate(axes)},
                active_ancestry={i:meanings[a].ancestry for i,a in enumerate(axes)},
                budget=3,max_position_order=2,min_position_n=2)
    contrasts = {}
    def interpret(view):
        if tuple(view["repertoire_axes"])!=roles:
            raise Held("changed output roles")
        for item in view["contexts"]:
            key = tuple(sorted((i,canonical_json(v)) for i,v in item["conditions"]))
            counts = [0]*4  # neither, alternative only, success only, both
            for row in item["repertoire"]["cells"]:
                codes = tuple(map(canonical_json,row["output_states"]))
                if any(v not in meanings[a].positive|meanings[a].negative
                       for a,v in zip((y,z,p),codes)):
                    raise Held("unclassified alternative response")
                if codes[1] in meanings[z].negative:
                    index = 2*(codes[0] in meanings[y].positive)+(codes[2] in meanings[p].positive)
                    counts[index] += row["raw_count"]
            contrasts[key] = tuple(counts)
        return dict(concept=concept,rival=rival,question="Does the contrast survive intersection?",
                    preferred_axis=next(iter(view["eligible_extension_axes"]),None))

    def revise(view,proposal,motifs):
        return dict(interpretation="Compare conditional reports for "+canonical_json(proposal["motifs"]),
                    remaining_question="Does the alternative distinguish reported success?",
                    recipient_possibility="Preserve both reported configurations")

    def develop(view):
        key = tuple(sorted(where.items()))
        counts = contrasts.get(key)
        verdict,reason = "UNRESOLVED","Position unavailable or one denominator empty"
        if counts:
            neither,alone,only,both = counts
            if neither+alone and only+both:
                verdict = "RETAIN" if both*neither>alone*only else "NEGATE"
                reason = f"With success {both}/{both+only}, without {alone}/{alone+neither}"
        return dict(concept=concept if verdict!="NEGATE" else rival,rival=rival if verdict!="NEGATE" else concept,
                    disposition=verdict,reason=reason,next_inquiry=None,
                    measurement_question="Would the contrast survive a different period or eligibility rule?")

    auth,registry,root,child = authority
    with S04DynamicResearchSession.from_retained_product(
            product=owner,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION) as session:
        record = develop_social_concept(session,inquiries={"alternative":spec},seed="alternative",
                    initial_concept=concept,discovery_authority=auth,authority_registry=registry,
                    root_rule=root,child_rule=child,query_budget=1,interpret=interpret,
                    revise=revise,develop=develop,observation_diagnostics=True)
    _measured(study,inquiry)
    return record,contrasts


@dataclass(frozen=True)
class Passage:
    losses: tuple
    practice: str
    earlier: object
    continuations: tuple


def passage(study,inquiry,record,*,admitted,common=None,budget=128,package_budget=128):
    """Who could still block the transition after an alternative practice?

    A lost contrast nominates a historical question. Only a separate
    record can locate it in time or establish participation and exclusions.
    """
    relevant,practice,original,worlds = _histories(study,inquiry,record,admitted,budget,package_budget,common)
    if not all(_member(w,practice,original) for w in worlds):
        raise Held("record does not establish the historical comparison")
    f = inquiry.formation.field
    demand = inquiry.formation.demand
    # Compare initial power over the course including participation
    # with power remaining after all past choices have been fixed.
    earlier = f.options((practice,demand),forbidden=original,budget=budget)
    later = tuple((w.prefix,w.options((demand,),budget=budget)) for w in worlds)
    if any(not answer.exhaustive or (answer.routes and answer.cuts is None)
           for answer in (earlier,*(answer for _,answer in later))):
        raise Held("incomplete blocking comparison")
    return Passage(relevant,practice,earlier,later)


def _histories(study,inquiry,record,admitted,budget,package_budget,common):
    contrasts = losses(study,inquiry,package_budget=package_budget)
    relevant = tuple(x for x in contrasts if x.lost is True)
    if not relevant:
        raise Held("no established contrast loss")
    t,b = _grounds(study,inquiry)
    f = inquiry.formation.field
    demand = inquiry.formation.demand
    original = {k for k,r in t.account.markers if r.axis in b.markers}
    other = {k for k,r in t.account.markers if r.axis in t.focus and r.axis not in b.markers}
    if len(other)!=1 or not original:
        raise Held("ambiguous historical counterpart")
    practice, = other
    if common is None:
        worlds = f.prefixes(record,admitted=admitted,budget=budget)
    else:
        from mastra.horizon import Horizon
        admitted = frozenset(admitted)
        worlds = f.prefixes(common,admitted=admitted,budget=budget)
        Horizon._check_archive({f.scope:f},common.through,(record,),admitted)
        worlds = tuple(w for w in worlds if all((k in w.prefix.occurred)==v
                                                for k,v in record.decisions))
        if not worlds:
            raise Held("no compatible archival case")
    if (not f.rules[practice].at<=record.through<f.rules[demand].at or
            any(f.rules[k].at>record.through for k in original)):
        raise Held("record outside comparison period")
    return relevant,practice,original,worlds


def _member(world,practice,original):
    past = world.prefix.occurred
    return practice in past and not original & past


@dataclass(frozen=True)
class Filing:
    menu: tuple
    cases: tuple
    differences: tuple
    packages: tuple


def filings(study,inquiry,record,*,admitted,common=None,available=None,budget=128,package_budget=128):
    """Which past filings suffice for membership and remaining veto power?

    Only a menu of questions. A missing record is never a negative answer.
    """
    from mastra.field import minimal_hits
    _,practice,original,worlds = _histories(study,inquiry,record,admitted,budget,package_budget,common)
    formation = inquiry.formation
    eligible = {k:step for k,step in formation.transmissions
                if formation.field.rules[k].at<=record.through and k not in dict(record.decisions)
                and (common is None or k not in dict(common.decisions))}
    keys = tuple(eligible if available is None else dict.fromkeys(available))
    if not set(keys)<=eligible.keys():
        raise Held("not an open historical question")
    rows = []
    for w in worlds:
        verdict = None
        if _member(w,practice,original):
            answer = w.options((formation.demand,),budget=budget)
            if not answer.exhaustive or (answer.routes and answer.cuts is None):
                raise Held("incomplete blocking comparison")
            verdict = (answer.state,frozenset(answer.cuts or ()))
        rows.append((w.prefix,verdict))
    differences = {}
    for (i,(left,a)),(j,(right,b)) in combinations(enumerate(rows),2):
        if a!=b:
            edge = (left.occurred ^ right.occurred).intersection(keys)
            differences.setdefault(edge,(i,j))
    packages = minimal_hits(differences,package_budget)
    if packages is None:
        raise Held("incomplete filing search")
    return Filing(tuple((k,eligible[k]) for k in keys),tuple(rows),
                  tuple(differences.items()),packages)


def circulation(study,inquiry,record,*,common,admitted,offices,correspondence,
                channels,admitted_channels,budget=128,package_budget=128,carriers=None):
    """Minimal notice sets for a common policy in the nominated cases.

    The admitted private record restricts scoring alone. Every policy
    must remain feasible across all pasts under the common record.
    With an explicit Notice -> veto holders map, search cooperation
    instead of notices. Complements of maximal failures are minimal cuts.
    """
    admitted = frozenset(admitted)
    channels = tuple(channels)
    if len(set(channels))!=len(channels) or not set(channels)<=set(admitted_channels):
        raise Held("duplicate or unwarranted channel")
    condition = passage(study,inquiry,record,admitted=admitted,common=common,budget=budget,
                        package_budget=package_budget)
    f = inquiry.formation.field
    demand = inquiry.formation.demand
    if carriers is None:
        menu = channels
    else:
        if set(carriers)!=set(channels):
            raise Held("missing or extraneous channel control")
        control = {n:frozenset(carriers[n]) for n in channels}
        if any(isinstance(carriers[n],str) for n in channels):
            raise Held("expected a set of channel controllers")
        prospective = {v for k,a in f.rules.items()
                       if a.at>common.through and k not in f.obligations for v in a.veto}
        holders = prospective.union(*control.values())
        if any(type(v) is not str or not v for v in holders):
            raise Held("unbound channel controller")
        menu = tuple(sorted(holders))
    def compose(keep):
        if carriers is None:
            return keep,()
        return tuple(n for n in channels if control[n]<=set(keep)),holders.difference(keep)
    return (condition,*_policies(f,demand,menu,compose,record,common,admitted,offices,
                                 correspondence,budget,package_budget))


def _policies(f,demand,menu,compose,record,common,admitted,offices,
              correspondence,budget,package_budget):
    from mastra.horizon import Horizon
    from mastra.predict import monotone_boundary
    cache = {}
    def trial(indices):
        if indices not in cache:
            if len(cache)>=package_budget:
                return None
            news,withdrawn = compose(tuple(menu[i] for i in indices))
            cache[indices] = Horizon.prospects((f,),offices,news,
                {demand:((demand,),)},correspondence=correspondence,records=(common,),
                admitted=admitted,given=(record,),budget=budget,withdrawn=withdrawn)
        return cache[indices]
    good,bad,todo = monotone_boundary(tuple(range(len(menu))),trial,
                                      lambda x:x.security.guaranteed_same==1)
    def named(rows):
        return tuple((tuple(menu[i] for i in indices),result) for indices,result in rows)
    return named(good),named(bad),todo


@dataclass(frozen=True)
class Distribution:
    scope: tuple
    # Notice, controlling parties, document, reading and triggering step.
    channels: tuple
    withheld: tuple
    unmatched: tuple


def distribution(formation,readings,*,admitted):
    """Join admitted dispatch rules to the actual dated transmission graph."""
    from dataclasses import asdict
    from hashlib import sha256
    from json import dumps
    from mastra.horizon import Notice
    f = formation.field
    site,edition,cut,_ = f.scope
    steps = dict(formation.transmissions)
    admitted = frozenset(admitted)
    channels,withheld,unmatched = [],[],[]
    docs = {}
    for d,r in readings:
        t = r.term
        if (not d.ref or docs.setdefault(d.ref,d)!=d or r.document!=d.ref
                or type(t) is not Dispatch or type(d.published) is not int):
            raise Held("ambiguous dispatch source")
        if (d.site!=site or t.edition!=edition or d.published>cut or (d,r) not in admitted):
            withheld.append((d,r))
            continue
        if (not r.origin or not r.excerpt.strip() or r.excerpt not in d.text
                or not all((t.issuer,t.standing,t.bearer,t.audience))
                or type(t.veto) is not tuple or not all(t.veto)
                or not all(type(i) is int for i in (t.start,t.end,t.arrival))
                or t.start>=t.end or (t.validation is not None and type(t.validation) is not Condition)):
            raise Held("unbound dispatch")
        found = False
        for key,step in formation.transmissions:
            if not t.start<=f.rules[key].at<t.end:
                continue
            if isinstance(step,Practice):
                if t.validation is not None:
                    continue
                source = step
            else:
                prior,law,condition,_ = step
                if t.validation!=condition:
                    continue
                source = steps[prior]
            if ((source.provider,source.standing,source.bearer)!=(t.issuer,t.standing,t.bearer)
                    or (t.work and t.work!=source.work)):
                continue
            if f.rules[key].at>=t.arrival or key in f.unknown:
                raise Held("unresolved or mistimed dispatch")
            digest = sha256(dumps([f.scope,key,asdict(d),asdict(r)],sort_keys=True).encode()).hexdigest()
            notice = Notice(t.arrival,t.audience,digest,(source.standing,),(key,))
            channels.append((notice,t.veto,d,r,step))
            found = True
        if not found:
            unmatched.append((d,r))
    return Distribution(f.scope,tuple(channels),tuple(withheld),tuple(unmatched))


def documented_circulation(study,inquiry,record,*,common,admitted,offices,correspondence,
                            readings,budget=128,package_budget=128):
    """Reconstitute channels in this formation, with this admission set."""
    admitted = frozenset(admitted)
    archive = distribution(inquiry.formation,readings,admitted=admitted)
    channels = tuple(n for n,*_ in archive.channels)
    carriers = {n:v for n,v,*_ in archive.channels}
    return archive,circulation(study,inquiry,record,common=common,admitted=admitted,
        offices=offices,correspondence=correspondence,channels=channels,
        admitted_channels=channels,carriers=carriers,budget=budget,package_budget=package_budget)


@dataclass(frozen=True)
class DeliveryQuestion:
    scope: tuple
    event: str
    step: object
    audience: str
    by: int
    independent_of: frozenset


def missing_news(study,inquiry,record,*,common,admitted,offices,correspondence,
                 readings,withdrawn=(),budget=128,package_budget=128):
    """Which dated receipts along the alternative could restore a guarantee?

    Search hypothetical observability after specified withdrawals. Neither
    propose permissions nor export a policy based on hypothetical channels.
    """
    from mastra.horizon import Notice
    admitted = frozenset(admitted)
    h = passage(study,inquiry,record,common=common,admitted=admitted,budget=budget,
                package_budget=package_budget)
    formation = inquiry.formation
    f = formation.field
    archive = distribution(formation,readings,admitted=admitted)
    withdrawn = frozenset(withdrawn)
    known = tuple(n for n,v,*_ in archive.channels if not withdrawn.intersection(v))
    steps = dict(formation.transmissions)
    questions = {}
    for prefix,options in h.continuations:
        for route in options.routes:
            # An issue can be communicated directly or via each subsequent
            # validation and practice on the same enabling history.
            ancestors = {h.practice:{h.practice}}
            for key,step in formation.transmissions:
                if key in route.activities and type(step) is tuple:
                    prior,_,_,target = step
                    if prior in ancestors:
                        ancestors[key] = ancestors[prior] | {key}
                        ancestors.setdefault(target,{target}).update(ancestors[key])
            for key,sources in ancestors.items():
                at = f.rules[key].at
                if at<=record.through or key in f.obligations:
                    continue
                for src in sorted(sources-{key}):
                    office = offices[key]
                    if any(n.via==(src,) and n.audience==office and n.at<=at for n in known):
                        continue
                    q = DeliveryQuestion(f.scope,src,steps[src],office,at,withdrawn)
                    if q not in questions:
                        if len(questions)>=package_budget:
                            raise Held("incomplete delivery menu")
                        questions[q] = Notice(at,office,"hypothetical receipt",("file",),(src,))
    def compose(chosen):
        return known+tuple(questions[q] for q in chosen),withdrawn
    good,bad,todo = _policies(f,formation.demand,tuple(questions),compose,record,common,
                              admitted,offices,correspondence,budget,package_budget)
    if todo is not None:
        raise Held("incomplete delivery search")
    return tuple(qs for qs,_ in good),tuple(qs for qs,_ in bad)


@dataclass(frozen=True)
class CorrespondenceSearch:
    rounds: tuple
    returns: tuple
    readings: tuple
    remaining: tuple


def seek_circulars(study,inquiry,record,*,common,admitted,offices,correspondence,
                   readings,consult,lookups,withdrawn=(),budget=128,package_budget=128):
    """Ask shared questions first and re-solve after each admitted return.

    The callback returns one (document, reading) pair or None. The
    independent admission set is frozen before the first consultation.
    """
    if type(lookups) is not int or lookups<0:
        raise ValueError("nonnegative lookup budget required")
    admitted = frozenset(admitted)
    withdrawn = frozenset(withdrawn)
    papers = list(readings)
    rounds,answers,asked = [],[],set()
    def reopen():
        result = missing_news(study,inquiry,record,common=common,admitted=admitted,
            offices=offices,correspondence=correspondence,readings=papers,
            withdrawn=withdrawn,budget=budget,package_budget=package_budget)
        rounds.append(result)
        return result[0]
    packages = reopen()
    while packages and () not in packages and len(asked)<lookups:
        live = [qs for qs in packages if not asked.intersection(qs)]
        # Silence does not refute a possibility. Once every package
        # has an unanswered item, remaining lookups can still narrow it.
        candidates = tuple(dict.fromkeys(q for qs in (live or packages) for q in qs if q not in asked))
        if not candidates:
            break
        q = max(candidates,key=lambda item:sum(item in qs for qs in (live or packages)))
        asked.add(q)
        pair = consult(q)
        if pair is None:
            answers.append((q,None,"MISSING"))
            continue
        archive = distribution(inquiry.formation,[pair],admitted=admitted)
        if archive.withheld:
            answers.append((q,pair,"WITHHELD"))
            continue
        if not any(n.via==(q.event,) and n.audience==q.audience and n.at<=q.by
                   for n,*_ in archive.channels):
            raise Held("return does not answer the delivery question")
        if withdrawn.intersection(pair[1].term.veto):
            answers.append((q,pair,"DEPENDENT"))
            continue
        answers.append((q,pair,"ADMITTED"))
        papers.append(pair)
        packages = reopen()
    return CorrespondenceSearch(tuple(rounds),tuple(answers),tuple(papers),packages)


@dataclass(frozen=True)
class Challenge:
    readings: tuple
    # Each round includes its own dated distribution and policy proofs.
    rounds: tuple
    inquiries: tuple
    untested: tuple


def challenge_powers(study,inquiry,record,*,common,admitted,offices,correspondence,
                     readings,consult,lookups,budget=128,package_budget=128):
    """Let apparent minimal blockers provoke searches for independent carriers."""
    if type(lookups) is not int or lookups<0:
        raise ValueError("nonnegative lookup budget required")
    papers = tuple(readings)
    args = dict(common=common,admitted=frozenset(admitted),offices=offices,
                correspondence=correspondence,budget=budget,package_budget=package_budget)
    rounds,searches = [],[]
    tested = set()
    # Extra warranted channels cannot make an already defeated coalition
    # sufficient. A new minimal blocker may nevertheless contain an old one.
    while True:
        current = documented_circulation(study,inquiry,record,readings=papers,**args)
        rounds.append(current)
        _,(_,supports,failures,unfinished) = current
        if unfinished is not None:
            raise Held("incomplete cooperation search")
        pending = {p.security.withdrawn for _,p in failures}-tested
        while pending and lookups and len(searches)<package_budget:
            cut = min(pending,key=lambda x:(len(x),sorted(x)))
            pending.remove(cut)
            response = seek_circulars(study,inquiry,record,readings=papers,
                consult=consult,lookups=lookups,withdrawn=cut,**args)
            tested.add(cut)
            searches.append((cut,response))
            lookups -= len(response.returns)
            if response.readings!=papers:
                papers = response.readings
                break
        else:
            return Challenge(papers,tuple(rounds),tuple(searches),tuple(sorted(pending,key=sorted)))


def dated_distribution(formation,record,*,offices,correspondence,readings,admitted,budget=128):
    """Bind the current admitted receipts to a single edition for succession.

    Assumes cooperation with delivery. Transfer across editions still
    requires a separately grounded Succession identifying each channel.
    """
    from mastra.horizon import DatedInquiry
    f = formation.field
    admitted = frozenset(admitted)
    if record.scope!=f.scope or record not in admitted or formation.open_slots or f.unknown:
        raise Held("unresolved dated distribution")
    archive = distribution(formation,readings,admitted=admitted)
    inquiry = DatedInquiry((f,),tuple(offices.items()),tuple(n for n,*_ in archive.channels),
                           correspondence,(record,),budget)
    return archive,inquiry
