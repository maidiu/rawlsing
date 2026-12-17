"""Collective consent/withdrawal power over entire modeled reproductive configurations.

Uses the complete C124 terminal schedule census; no new material solver,
coalition behavior, empirical class assignment, probability or authority.
"""
from dataclasses import dataclass
from itertools import combinations
import json
from C115_BECOMING_FORMATIONS import require, episode_id
from C124_FORWARD_RECIPIENT import History, replay, material_histories
from C188_MATERIAL_TRAJECTORY_COMPARISON import _project, _token


@dataclass(frozen=True)
class Condition:
    field: str
    key: str | None
    operator: str
    values: tuple  # exact canonical tokens; no missing-to-zero conversion
    warrant: str


@dataclass(frozen=True)
class Target:
    name: str
    alternatives: tuple  # OR of nonempty AND tuples of Conditions
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    history: History
    targets: tuple
    warrant: str
    work_budget: int = 200000


def _text(x):return type(x) is str and 0<len(x.strip())<=4096


def _validate(t,admitted):
    require(type(t) is Target and t in admitted and _text(t.name) and _text(t.warrant)
            and type(t.alternatives) is tuple and 1<=len(t.alternatives)<=64,'unadmitted collective target')
    for group in t.alternatives:
        require(type(group) is tuple and 1<=len(group)<=64 and len(set(group))==len(group),'invalid target conjunction')
        for c in group:
            require(type(c) is Condition and c in admitted and _text(c.field) and (c.key is None or _text(c.key))
                    and _text(c.warrant) and c.operator in ('IN','CONTAINS_ALL','AT_LEAST','AT_MOST')
                    and type(c.values) is tuple and 1<=len(c.values)<=256,'unadmitted target condition')
            for v in c.values:_token(v)
            require(len(set(c.values))==len(c.values),'duplicate target value')
            if c.operator in ('AT_LEAST','AT_MOST'):
                require(len(c.values)==1 and type(json.loads(c.values[0])) is int,'exact integer threshold required')


def _cell(e,c):
    from UNIVERSAL_EVIDENCE_INTERFACE import canonical
    v=_project(e,c)
    if v is None:return None
    if c.operator=='IN':return v in c.values
    value=json.loads(v)
    if c.operator=='CONTAINS_ALL':
        if type(value) is not list:return None
        return set(c.values)<={canonical(x) for x in value}
    if type(value) is not int:return None
    threshold=json.loads(c.values[0])
    return value>=threshold if c.operator=='AT_LEAST' else value<=threshold


def _target(e,t):
    # Three-valued DNF; a false conjunct defeats an unknown conjunct.
    rows=tuple(tuple(_cell(e,c) for c in g) for g in t.alternatives)
    state=('MATCH' if any(all(x is True for x in g) for g in rows) else
           'UNMAPPED' if any(all(x is not False for x in g) for g in rows) else 'NO_MATCH')
    return state,rows


class Budget:
    def __init__(self,n):self.limit=n;self.used=0
    def charge(self):
        if self.used==self.limit:return False
        self.used+=1;return True


def _minimal(edges,budget):
    out=[]
    for edge in sorted(set(edges),key=lambda x:(len(x),tuple(sorted(x)))):
        if not budget.charge():return tuple(out),False
        skip=False
        for prior in out:
            if not budget.charge():return tuple(out),False
            if prior<=edge:skip=True;break
        if not skip:out.append(edge)
    return tuple(out),True


def _cuts(edges,budget):
    # Enumerate in cardinality order: every published cut is already minimal,
    # even if larger cuts remain unsearched. Empty edge means no veto can block.
    if not edges:return (frozenset(),),True
    if any(not x for x in edges):return (),True
    actors=tuple(sorted(set().union(*edges)));out=[]
    for size in range(1,len(actors)+1):
        for row in combinations(actors,size):
            if not budget.charge():return tuple(out),False
            cut=frozenset(row);skip=False
            for prior in out:
                if not budget.charge():return tuple(out),False
                if prior<=cut:skip=True;break
            if skip:continue
            for edge in edges:
                if not budget.charge():return tuple(out),False
                if not cut&edge:break
            else:out.append(cut)
    return tuple(out),True


def _tier(rows,budget):
    matched={};outer={}
    for r in rows:
        if r['state']=='NO_MATCH':continue
        edge=frozenset(r['controllers']);outer.setdefault(edge,[]).append(r['episode'])
        if r['state']=='MATCH':matched.setdefault(edge,[]).append(r['episode'])
    # Known witness support and conservative outer envelope are never conflated.
    low,lc=_minimal(matched,budget);high,hc=_minimal(outer,budget)
    cuts,cc=_cuts(high,budget) if hc else ((),False)
    def pack(edges,index):return tuple((tuple(sorted(e)),tuple(index[e])) for e in edges)
    return dict(witnessed_minimal_consent=pack(low,matched),witnessed_complete=lc,
                outer_minimal_consent=pack(high,outer),outer_complete=hc,
                outer_minimal_blockers=tuple(tuple(sorted(x)) for x in cuts),blocker_complete=cc,
                target_classification_complete=all(r['state']!='UNMAPPED' for r in rows),
                grade='OUTER_BLOCKERS_CONSERVATIVE_IF_TARGET_UNMAPPED')


def read(q,*,admitted):
    require(type(admitted) is tuple and type(q) is Inquiry and q in admitted and type(q.history) is History
            and q.history in admitted and _text(q.warrant) and type(q.targets) is tuple and 1<=len(q.targets)<=64
            and type(q.work_budget) is int and 1<=q.work_budget<=2000000,'unadmitted collective power inquiry')
    for t in q.targets:_validate(t,admitted)
    require(len({t.name for t in q.targets})==len(q.targets),'duplicate collective target')
    family,pairs=replay(q.history,admitted=admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return dict(state=family.state,groups=(),selected=None,probability=None,actual_history=None)
    ids=tuple(episode_id(e) for e,f in pairs);challenges=dict(material_histories(family))
    require(len(ids)==len(set(ids)) and set(ids)==set(challenges),'changed terminal material census')
    groups={};budget=Budget(q.work_budget)
    for e,f in pairs:
        require(e.scope==f.scope and set(e.schedule)<=set(f.rules),'unbound material schedule')
        expected={v for k in e.schedule if k not in f.committed for v in f.rules[k].veto}
        require(expected==set(e.controllers) and len(e.controllers)==len(expected),'changed schedule veto census')
        groups.setdefault(id(f),[]).append((e,f))
    results=[]
    for group in groups.values():
        field=group[0][1];controllers=tuple(sorted({v for k,a in field.rules.items() if k not in field.committed for v in a.veto}))
        targets=[]
        for target in q.targets:
            rows=[]
            for e,f in group:
                state,cells=_target(e,target);eid=episode_id(e)
                rows.append(dict(episode=eid,controllers=e.controllers,state=state,conditions=cells,
                    current_resolved=not e.unresolved,path_uncontingent=not(e.unresolved or e.prior_unresolved or e.access_contingent),
                    material_challenge=challenges[eid]))
            tiers=tuple((name,_tier(tuple(r for r in rows if include(r)),budget)) for name,include in (
                ('all_modeled',lambda r:True),('current_access_resolved',lambda r:r['current_resolved']),
                ('path_access_uncontingent',lambda r:r['path_uncontingent'])))
            targets.append(dict(target=target,rows=tuple(rows),tiers=tiers))
        results.append(dict(scope=field.scope,controllers=controllers,episode_ids=tuple(episode_id(e) for e,f in group),targets=tuple(targets)))
    complete=all(all(t[k] for k in ('witnessed_complete','outer_complete','blocker_complete','target_classification_complete'))
                 for g in results for x in g['targets'] for _,t in x['tiers'])
    return dict(state='COMPLETE_BOUNDED_COLLECTIVE_POWER' if complete else 'PARTIAL_COLLECTIVE_POWER',
                groups=tuple(results),work_used=budget.used,selected=None,probability=None,actual_history=None,
                grade='MODELED_CONSENT_AND_WITHDRAWAL_CONDITIONS_NOT_ACTUAL_COLLECTIVE_ACTION')
