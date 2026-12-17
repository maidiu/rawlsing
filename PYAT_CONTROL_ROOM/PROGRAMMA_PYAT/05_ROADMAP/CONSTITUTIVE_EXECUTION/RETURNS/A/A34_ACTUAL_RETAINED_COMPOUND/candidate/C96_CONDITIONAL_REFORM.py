"""Conditional institutional transformation through earlier material practices.
Use actual C69/Field; no automatic reform, authority grant, or enacted politics.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat, digest
from C69_CONTROL_CONSTITUTION import Filing
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent


@dataclass(frozen=True)
class Reform:
    target: str  # later gated ordinary activity
    trigger: tuple[str, ...]  # all earlier ordinary activities must occur
    filing: Filing  # independently warranted conditional access channel
    warrant: str  # exact conditional sufficiency, not actual legal enactment


@dataclass(frozen=True)
class Plan:
    root: TerminalIntent | LineageTerminalIntent
    reforms: tuple[Reform, ...]
    warrant: str
    derivation: object | None = None


@dataclass(frozen=True)
class Prepared:
    plan: Plan
    constitution: object
    grade: str = 'DERIVED_CONDITIONAL_REFORM_CONSTITUTION__EXTERNAL_ADMISSION_REQUIRED'


def validate(c,*,admitted):
    ops={o.key:o for o in c.schedule.opportunities};bindings={b.opportunity:b for b in c.gates}
    menus={m.binding.opportunity:m for m in c.filings};resources=set(dict(c.schedule.stocks))
    channels={k:{f.key for f in m.filings} for k,m in menus.items()}
    for q in c.reforms:
        if (type(q) is not Reform or q not in admitted or not q.warrant or q.target not in menus
                or not q.trigger or len(set(q.trigger))!=len(q.trigger) or not set(q.trigger)<=ops.keys()
                or any(ops[k].tick>=bindings[q.target].grant_tick for k in q.trigger)):
            raise DiscoveryHold('unadmitted or temporally invalid conditional reform')
        f=q.filing
        if (type(f) is not Filing or f not in admitted or not f.key or not f.warrant or f.key in channels[q.target]
                or len(set(f.coalition))!=len(f.coalition) or not set(f.coalition)<=set(bindings[q.target].discovery.premise.actors)
                or any(len(dict(v))!=len(v) or any(not k or not _nat(n) for k,n in v) for v in (f.uses,f.requires,f.burdens))
                or not (set(dict(f.uses))|set(dict(f.requires)))<=resources):
            raise DiscoveryHold('unadmitted or invalid conditional filing')
        channels[q.target].add(f.key)
    for q in c.reforms:
        f=q.filing
        if len(set(f.excludes))!=len(f.excludes) or f.key in f.excludes or not set(f.excludes)<=channels[q.target]:
            raise DiscoveryHold('unbound conditional filing exclusion')


def _token(key):return '@C69:C96:trigger:'+sha256(key.encode()).hexdigest()


def apply(c,stocks,acts,*,admitted):
    """Extend the actual local Field activity compilation, not its solver.
    A trigger standing matures only after the actual modeled trigger tick.
    It records conditional institutional standing, not physical production.
    """
    from mastra.field import Activity
    validate(c,admitted=admitted)
    bindings={b.opportunity:b for b in c.gates}
    for k in sorted({k for q in c.reforms for k in q.trigger}):
        token=_token(k)
        if token in stocks:raise DiscoveryHold('reserved reform standing collision')
        stocks[token]=0;a=acts[k];y=dict(a.yields);y[token]=1
        acts[k]=replace(a,yields=y,source=a.source+':conditional-standing:'+token)
    for q in c.reforms:
        b=bindings[q.target];f=q.filing;tag='@C69:'+digest(b)+':stable';key=tag+':filing:'+f.key
        if key in acts:raise DiscoveryHold('reserved conditional filing collision')
        req=dict(f.requires);req.update({_token(k):1 for k in q.trigger})
        acts[key]=Activity(key,b.grant_tick,tuple(dict.fromkeys((b.office,*f.coalition))),
                'conditional institutional reform:'+digest(q),uses=dict(f.uses),requires=req,
                yields={tag+':standing':1},burdens=dict(f.burdens),veto=f.coalition,
                admitted=True,admission_known_at=c.material.premise.as_of,
                excludes=tuple(tag+':filing:'+k for k in f.excludes))
    if any(x not in admitted for q in c.reforms for x in (q,q.filing)):
        raise DiscoveryHold('conditional reform admission changed during compilation')


def source_dependencies(p):
    from C93_SITUATED_OPPORTUNITIES import dependencies
    derived=()
    if p.derivation is not None:
        from C96R_COLLECTIVE_FORMATION import dependencies as collective_dependencies
        derived=collective_dependencies(p.derivation)
    return (p,p.root,*dependencies(p.root.derivation),*derived,*(x for q in p.reforms for x in (q,q.filing)))


def dependencies(p):return (p,p.constitution,*source_dependencies(p.plan))


def prepare(p,*,admitted,history_limits=None,lineage_limits=None):
    from C93_SITUATED_OPPORTUNITIES import verify
    if (type(p) is not Plan or p not in admitted or not p.warrant or not p.reforms
            or type(p.root) not in (TerminalIntent,LineageTerminalIntent) or p.root.constitution.reforms
            or any(x not in admitted for x in source_dependencies(p))):
        raise DiscoveryHold('unadmitted or nonbase conditional reform plan')
    verify(p.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if p.derivation is not None:
        from C96R_COLLECTIVE_FORMATION import verify_plan
        verify_plan(p,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    c=replace(p.root.constitution,reforms=p.reforms,warrant='derived conditional reform constitution:'+digest(p))
    validate(c,admitted=admitted)
    return Prepared(p,c)


def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or not warrant or any(x not in admitted for x in dependencies(p))
            or prepare(p.plan,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)!=p):
        raise DiscoveryHold('unadmitted or changed conditional reform derivation')
    return replace(p.plan.root,constitution=p.constitution,warrant=warrant,derivation=p)


def verify(root,*,admitted,history_limits=None,lineage_limits=None):
    p=root.derivation
    if (type(p) is not Prepared or receive(p,admitted=admitted,warrant=root.warrant,
            history_limits=history_limits,lineage_limits=lineage_limits)!=root):
        raise DiscoveryHold('changed conditional reform terminal root')
