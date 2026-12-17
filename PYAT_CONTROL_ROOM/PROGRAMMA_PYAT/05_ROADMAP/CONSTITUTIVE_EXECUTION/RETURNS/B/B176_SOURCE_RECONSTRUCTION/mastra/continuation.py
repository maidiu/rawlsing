"""Admit hypothetical laws of circumstances through the retained recipient.

The experiment varies institutions at a FIXED measured joint, with one ex
ante source of common randomness independent of both regime and measured tip.
It is not a comparison of populations selected into different institutions.
"""
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction as F

import z3 as z
from rawlsing_next.pre553_empirical_objects import canonical_json

from mastra.families import Event, Held
from mastra.horizon import Horizon, Notice
from mastra.plans import Courses
from mastra.predict import cells
from mastra.recipient import Calibration, _calibration, _resolve, refine


@dataclass(frozen=True)
class Disclosure:
    """A warranted, possibly coarse signal. No implicit access to any item."""
    event: Event
    audience: str
    at: int
    source: str
    via: tuple = ()


@dataclass(frozen=True)
class Indicator:
    """Specified state iff some listed course occurs. Binary domain."""
    axis: str
    state: object
    paths: tuple
    warrant: str


@dataclass(frozen=True)
class Fact:
    """An imposed circumstance. Its value is not a notice to the offices."""
    axis: str
    state: object
    warrant: str


@dataclass(frozen=True)
class Arm:
    model: Calibration
    readings: tuple
    proposals: tuple = ()


@dataclass(frozen=True)
class Experiment:
    horizon_scope: tuple
    arms: tuple
    # Explicit premises for transport of the intact measured distribution
    # and the common pre-intervention lottery independent of the tip.
    transport: str
    independent_lottery: str
    disclosures: tuple = ()


def _validate(event,domains):
    if (len(set(event.axes))!=len(event.axes) or not set(event.axes)<=domains.keys()
            or any(len(c)!=len(event.axes) or any(x not in domains[a]
                   for a,x in zip(event.axes,c)) for c in event.cells)):
        raise Held("unbound event in calibrated experiment")


def _measured(event,axes,c):
    return tuple(c[axes.index(a)] for a in event.axes) in event.cells


def _expand(horizon,signals,groups):
    """One matched scenario per distinct potential message vector and arm."""
    if not signals:
        return horizon
    _,offices,news,warrant = horizon.scope
    rows = tuple(f for f in horizon.fields for _ in groups)
    notices = [replace(n,contents=tuple(v for v in n.contents for _ in groups)) for n in news]
    for j,s in enumerate(signals):
        contents = tuple(str(g[j]) for _ in horizon.fields for g in groups)
        notices.append(Notice(s.at,s.audience,s.source,contents,s.via))
    return Horizon(rows,dict(offices),notices,correspondence=warrant)


def _readings(arm,domains,axes,keys):
    readings = {r.axis:r for r in arm.readings}
    if len(readings)!=len(arm.readings) or readings.keys()!=domains.keys()-set(axes):
        raise Held("each circumstance needs one independent reading")
    for a,r in readings.items():
        states = domains[a]
        if not r.warrant or r.state not in states or len(set(states))!=len(states):
            raise Held("unqualified material reading")
        if type(r) is Fact:
            continue
        if (type(r) is not Indicator or len(states)!=2 or not r.paths or
                any(not p or not set(p)<=keys for p in r.paths)):
            raise Held("unbound material course")
    return readings


def _state(r,row,value):
    if type(r) is Fact:
        return z.BoolVal(value==r.state)
    active = z.Or(*(z.And(*(row[k] for k in p)) for p in r.paths))
    return active if value==r.state else z.Not(active)


def continuation(s,finding,request,horizon,experiment,*,slice_ref,configuration,
                 query,given=(),withdrawn=(),budget=256,branch_budget=256):
    """query and given are conjunctions of (arm index, Event) on external
    circumstances. All probabilities are conditional on the proposed tip.
    Prior calibration and proposal constraints still cover the entire joint.
    """
    query,given,withdrawn = tuple(query),tuple(given),frozenset(withdrawn)
    if (not query or not experiment.transport or not experiment.independent_lottery
            or len(experiment.arms)!=len(horizon.fields) or experiment.horizon_scope!=horizon.scope):
        raise Held("matched histories and independent lottery premise required")
    base = refine(s,finding,horizon.fields[0],request,slice_ref=slice_ref,proposed=configuration,
                  withdrawn=withdrawn)
    if base["empirical_state"]!="OBSERVED":
        raise Held("no measured configuration to extend")
    raw = cells(finding.receipt)
    axes = finding.question.axes
    tip = tuple(map(canonical_json,(*request.position,*configuration)))
    measured = {a:{c[i] for c,n in raw} for i,a in enumerate(axes)}
    signals = experiment.disclosures
    for signal in signals:
        _validate(signal.event,measured)
    # The lottery cannot be correlated with hidden distinctions. Quotient
    # by possible disclosures, then enforce actual delivery and audience
    # constraints on the expanded Horizon (including absent messages).
    group = {c:tuple(_measured(x.event,axes,c) for x in signals) for c,n in raw if n}
    groups = tuple(dict.fromkeys(group.values()))
    if type(branch_budget) is not int or len(groups)*len(horizon.fields)>branch_budget:
        raise Held("historical branch budget exceeded")
    by_group = {g:i for i,g in enumerate(groups)}
    world = _expand(horizon,signals,groups)
    compiled = []
    readings = []
    for arm,f in zip(experiment.arms,horizon.fields):
        domains,bs = _calibration(finding,f,arm.model,arm.proposals,raw)
        readings.append(_readings(arm,domains,axes,f.rules.keys()))
        for b in bs:
            if (b.basis!=arm.model.basis or not b.source or
                any(type(p) not in (int,F) for p in (b.lo,b.hi)) or not 0<=b.lo<=b.hi<=1):
                raise Held("unqualified experimental constraint")
            _validate(b.event,domains)
            _validate(b.given,domains)
        compiled.append(bs)
    for h,e in (*query,*given):
        if type(h) is not int or not 0<=h<len(readings):
            raise Held("outside historical alternatives")
        _validate(e,dict(experiment.arms[h].model.domains))

    def test(h,g,external):
        row = world.rows[h*len(groups)+by_group[g]]
        return z.Or(*(z.And(*(_state(readings[h][a],row,v) for a,v in cell))
                      for cell in external))

    total = sum(n for c,n in raw)
    def project(e,c):
        # Eliminate measured columns by substitution, preserving the joint
        # structure of every remaining disjunction.
        return frozenset(tuple((a,v) for a,v in zip(e.axes,values) if a not in measured)
                         for values in e.cells
                         if all(a not in measured or c[axes.index(a)]==v
                                for a,v in zip(e.axes,values)))

    def mass(h,*events):
        bins = Counter()
        for c,n in raw:
            if n:
                tests = tuple(project(e,c) for e in events)
                if all(tests):
                    bins[group[c],tests] += n
        return z.Sum([z.If(z.And(*(test(h,g,e) for e in tests)),z.RealVal(F(n,total)),0)
                      for (g,tests),n in bins.items()]+[z.RealVal(0)])

    hard,supports,restrictions,required = [],[],[],[]
    for h,(arm,bs) in enumerate(zip(experiment.arms,compiled)):
        for b in bs:
            n,d = mass(h,b.event,b.given),mass(h,b.given)
            # Keep both signs for equality. Omit the tautological sides.
            if b.lo>0:
                hard.append(n-z.RealVal(b.lo)*d)
                restrictions.append((h,b,"lower"))
            if b.hi<1:
                hard.append(z.RealVal(b.hi)*d-n)
                restrictions.append((h,b,"upper"))
        for p in arm.proposals:
            supports.append(mass(h,p.given))
            required.append((h,p.given))
    def at_tip(terms):
        return z.If(z.And(*(test(h,group[tip],project(e,tip)) for h,e in terms)),
                    z.RealVal(1),z.RealVal(0))
    pool = Courses(world,withdrawn=withdrawn,budget=budget)
    result = pool.envelope(hard,supports,at_tip((*given,*query)),at_tip(given))
    _resolve(s,finding)
    return dict(grade="HYPOTHETICAL_MATCHED_INTERVENTIONS",empirical=base,configuration=configuration,
                experiment=experiment,withdrawn=withdrawn,query=query,given=given,
                restrictions=tuple(restrictions),required=(*required,("selected tip",given)),
                row_order=tuple((h,g) for h in range(len(readings)) for g in groups),
                answer=result,columns=len(pool.columns),oracle_checks=pool.checks,
                selected_law=None,observed_joint_with_context=None,actor=None)
