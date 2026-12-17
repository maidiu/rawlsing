"""Exact bounded joint attainment and burden distributions over actual Fields.
Schedules are witnesses, not enacted histories, frequencies or selections.
"""
from collections import Counter
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold,_nat
from C73_RELATIONAL_POSITIONS import PositionIntent,Claim
from C94_SITUATED_REPRODUCTION import verify,dependencies
from C70_CONSTITUTIVE_RECIPIENT import _root_fields


@dataclass(frozen=True)
class Outcome:
    attained: tuple
    gross: tuple
    burdens: tuple
    controllers: tuple
    unresolved: tuple
    schedules: tuple


@dataclass(frozen=True)
class Case:
    scope: tuple
    origins: tuple
    withdrawn: tuple
    outcomes: tuple[Outcome,...]
    capacity: tuple


@dataclass(frozen=True)
class Reading:
    intent: PositionIntent
    cases: tuple[Case,...]
    visited: int
    state: str
    selected: None=None
    probability: None=None


def read(intent,*,admitted,schedule_budget=4096,history_limits=None,lineage_limits=None):
    import z3 as z
    from mastra.families import Held
    if (type(intent) is not PositionIntent or intent not in admitted or not intent.warrant
            or intent.derivation is None or not _nat(schedule_budget) or not schedule_budget
            or not intent.claims or not intent.withdrawals or () not in intent.withdrawals
            or len({frozenset(w) for w in intent.withdrawals})!=len(intent.withdrawals)
            or len({c.key for c in intent.claims})!=len(intent.claims)):
        raise DiscoveryHold('unadmitted derived joint distribution')
    def live():
        verify(intent.derivation,intent.terminal,intent.claims,admitted=admitted,
               history_limits=history_limits,lineage_limits=lineage_limits)
        limits={k:v for k,v in (('history_limits',history_limits),('lineage_limits',lineage_limits)) if v is not None}
        return _root_fields(intent.terminal,admitted,limits)
    cases,controls=live();claims=intent.claims
    if not cases or any(len(set(w))!=len(w) or not set(w)<=controls for w in intent.withdrawals):
        raise DiscoveryHold('unbound distribution constitution or withdrawal')
    visited=0;result=[]
    def finish(state):
        if intent not in admitted or any(x not in admitted for x in dependencies(intent.derivation)):
            raise DiscoveryHold('joint distribution admission changed')
        return Reading(intent,tuple(result) if state=='COMPLETE_BOUNDED_JOINT_DISTRIBUTION' else (),visited,state)
    for f,_,_,origins in cases:
        if any(type(c) is not Claim or any(not set(path)<=f.rules.keys() or not any(c.bearer in f.rules[k].parties for k in path)
                   for path in c.alternatives) for c in claims):raise DiscoveryHold('unbound distribution claim')
        # The empty-withdrawal outcomes are an exhaustive partition of the
        # feasible schedules. Each group's controllers are the union of vetoes
        # on chosen, uncommitted rules; withdrawal therefore retains or rejects
        # the entire group. Reuse only within this field and this live call.
        unrestricted=None
        for w in intent.withdrawals:
            if unrestricted is not None:
                withdrawn=set(w)
                outcomes=tuple(o for o in unrestricted if withdrawn.isdisjoint(o.controllers))
                charge=sum(len(o.schedules) for o in outcomes)
                if charge>schedule_budget-visited:
                    visited=schedule_budget
                    return finish('UNSEARCHED_SCHEDULE_BUDGET')
                visited+=charge
            else:
                revoked={k for k,a in f.rules.items() if k not in f.committed and set(w)&set(a.veto)}
                solver=z.Solver();solver.set(timeout=10000);solver.add(*f.solver.assertions(),*(z.Not(f.choices[k]) for k in revoked))
                groups={}
                while True:
                    status=solver.check()
                    if status==z.unsat:break
                    if status!=z.sat:return finish('UNSEARCHED_OWNER_HOLD')
                    if visited>=schedule_budget:return finish('UNSEARCHED_SCHEDULE_BUDGET')
                    visited+=1;m=solver.model();chosen=frozenset(k for k,x in f.choices.items() if z.is_true(m.eval(x,model_completion=True)))
                    solver.add(z.Or(*(x!=(k in chosen) for k,x in f.choices.items())))
                    attained=tuple(c.key for c in claims if any(set(path)<=chosen for path in c.alternatives))
                    uses=Counter();yields=Counter();burdens=Counter();veto=set()
                    for k in chosen:
                        a=f.rules[k];uses.update(a.uses);yields.update(a.yields);burdens.update(a.burdens)
                        if k not in f.committed:veto.update(a.veto)
                    gross=tuple((k,uses[k],yields[k]) for k in sorted(uses.keys()|yields.keys()))
                    key=(attained,gross,tuple(sorted(burdens.items())),tuple(sorted(veto)),tuple(sorted(chosen&f.unknown)))
                    groups.setdefault(key,[]).append(tuple(sorted(chosen)))
                outcomes=tuple(Outcome(*k,tuple(sorted(v))) for k,v in sorted(groups.items()))
                if not w:
                    unrestricted=outcomes
            cap=(max((len(o.attained) for o in outcomes if not o.unresolved),default=None),
                 max((len(o.attained) for o in outcomes),default=None))
            ds={c.key:c.alternatives for c in claims if c.alternatives}
            if ds:
                try:owner=f.capacity(ds,withdrawn=w)
                except Held:return finish('UNSEARCHED_OWNER_HOLD')
                if cap!=owner:raise DiscoveryHold('joint distribution contradicts owner capacity')
            result.append(Case(f.scope,origins,w,outcomes,cap))
    fresh,_=live()
    if tuple((f.scope,h) for f,_,_,h in fresh)!=tuple((f.scope,h) for f,_,_,h in cases):
        raise DiscoveryHold('joint distribution source changed')
    return finish('COMPLETE_BOUNDED_JOINT_DISTRIBUTION')
