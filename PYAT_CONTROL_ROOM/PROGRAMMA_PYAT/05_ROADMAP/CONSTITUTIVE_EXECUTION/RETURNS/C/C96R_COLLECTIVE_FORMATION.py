"""Discover collective reform courses from bounded situated participation.
Count distinct bearers, not activities or survey memberships. No enacted reform,
coalition preference, or inferred access. Actual C69/C96 Field adjudicates cost,
exclusion, timing and independent controllers after compilation.
"""
from dataclasses import dataclass, replace
from itertools import combinations, product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat, digest
from C69_CONTROL_CONSTITUTION import Filing
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent
from C93_SITUATED_OPPORTUNITIES import basis, verify as verify_root, dependencies as root_dependencies
from C96_CONDITIONAL_REFORM import Reform, Plan


@dataclass(frozen=True)
class Stage:
    alternatives: tuple[tuple[str,str], ...]  # situated template, participating role
    first: int
    last: int
    eligible: tuple[str, ...]
    minimum_distinct: int
    maximum_acts: int
    warrant: str


@dataclass(frozen=True)
class Overlap:
    earlier: int
    later: int
    minimum_shared: int
    warrant: str


@dataclass(frozen=True)
class Rule:
    key: str
    target: str
    stages: tuple[Stage, ...]
    overlap: tuple[Overlap, ...]
    filing: Filing  # independently warranted conditional channel schema
    warrant: str


@dataclass(frozen=True)
class Search:
    root: TerminalIntent | LineageTerminalIntent
    rules: tuple[Rule, ...]
    warrant: str


@dataclass(frozen=True)
class Course:
    rule: str
    stages: tuple  # (exact activities, exact distinct participating bearers)
    reform: Reform


@dataclass(frozen=True)
class Prepared:
    search: Search
    courses: tuple[Course, ...]
    reforms: tuple[Reform, ...]
    absent: tuple[str, ...]
    visited: int
    node_budget: int
    course_budget: int
    state: str
    grade: str = 'DERIVED_BOUNDED_COLLECTIVE_COURSES__EXTERNAL_ADMISSION_REQUIRED'


def source_dependencies(s):
    return (s,s.root,*root_dependencies(s.root.derivation),
            *(x for r in s.rules for x in (r,r.filing,*r.stages,*r.overlap)))


def dependencies(p):
    return (p,*source_dependencies(p.search),*(x for r in p.reforms for x in (r,r.filing)))


def prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,course_budget=4096):
    if (type(s) is not Search or s not in admitted or not s.warrant or not s.rules
            or type(s.root) not in (TerminalIntent,LineageTerminalIntent) or s.root.constitution.reforms
            or not all(_nat(n) and n for n in (node_budget,course_budget))
            or any(x not in admitted for x in source_dependencies(s))):
        raise DiscoveryHold('unadmitted or nonbase collective search')
    verify_root(s.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    p=basis(s.root);templates={t.key:t for t in p.search.templates};bindings={b.opportunity:b for b in s.root.constitution.gates}
    if len({r.key for r in s.rules})!=len(s.rules):raise DiscoveryHold('duplicate collective rule')
    menus=[]
    for r in s.rules:
        if (type(r) is not Rule or not r.key or not r.warrant or r.target not in bindings or not r.stages
                or type(r.filing) is not Filing or not r.filing.key or not r.filing.warrant):
            raise DiscoveryHold('unbound collective transformation rule')
        grant=bindings[r.target].grant_tick;stage_menus=[]
        for st in r.stages:
            if (type(st) is not Stage or not st.warrant or type(st.first) is not int or type(st.last) is not int
                    or not p.schedule.premise.as_of<st.first<=st.last<grant
                    or not st.alternatives or len(set(st.alternatives))!=len(st.alternatives)
                    or any(t not in templates or role not in templates[t].roles for t,role in st.alternatives)
                    or not st.eligible or not all(st.eligible) or len(set(st.eligible))!=len(st.eligible)
                    or not _nat(st.minimum_distinct) or not 1<=st.minimum_distinct<=len(st.eligible)
                    or not _nat(st.maximum_acts) or not st.maximum_acts):
                raise DiscoveryHold('invalid dated collective stage')
            choices=[]
            for a,o in p.assignments:
                if not st.first<=a.tick<=st.last:continue
                bearers={dict(a.roles)[role] for t,role in st.alternatives if a.template==t}
                bearers&=set(st.eligible)
                if bearers:choices.append((a,o,frozenset(bearers)))
            stage_menus.append(tuple(choices))
        if len(set(r.overlap))!=len(r.overlap) or any(type(c) is not Overlap or not c.warrant
                or not _nat(c.earlier) or not _nat(c.later) or not c.earlier<c.later<len(r.stages)
                or not _nat(c.minimum_shared) for c in r.overlap):
            raise DiscoveryHold('unbound collective bearer continuity')
        menus.append(stage_menus)
    rows=[];reforms={};absent=[];visited=0
    def finish(state):
        complete=state=='COMPLETE_BOUNDED_COLLECTIVE_COURSES'
        return Prepared(s,tuple(rows) if complete else (),tuple(reforms.values()) if complete else (),
                        tuple(absent) if complete else (),visited,node_budget,course_budget,state)
    for r,stage_menus in zip(s.rules,menus):
        local=[];before=len(rows)
        for st,choices in zip(r.stages,stage_menus):
            possible=[]
            for n in range(1,min(st.maximum_acts,len(choices))+1):
                for selected in combinations(choices,n):
                    if visited>=node_budget:return finish('UNSEARCHED')
                    visited+=1
                    a=tuple(x[0] for x in selected);os=tuple(x[1] for x in selected)
                    keys={o.key for o in os};bearers=set().union(*(x[2] for x in selected))
                    if len(bearers)<st.minimum_distinct or any(keys.intersection(o.excludes) for o in os):continue
                    possible.append((tuple(sorted(keys)),tuple(sorted(bearers)),min(x.tick for x in a),max(x.tick for x in a)))
            local.append(possible)
        for selected in product(*local):
            if visited>=node_budget:return finish('UNSEARCHED')
            visited+=1
            if any(a[3]>=b[2] for a,b in zip(selected,selected[1:])):continue
            if any(len(set(selected[c.earlier][1])&set(selected[c.later][1]))<c.minimum_shared for c in r.overlap):continue
            trigger=tuple(sorted(k for stage in selected for k in stage[0]))
            if len(rows)>=course_budget:return finish('UNSEARCHED')
            # Channel identity depends on actual trigger identities, not mutable access receipt.
            anchor=digest(TriggerKey(r.key,r.target,trigger));key=r.filing.key+':collective:'+anchor
            f=replace(r.filing,key=key)
            q=Reform(r.target,trigger,f,'derived independently warranted collective sufficiency:'+digest(r)+':'+anchor)
            old=reforms.setdefault((r.key,trigger),q)
            if old!=q:raise DiscoveryHold('aliased collective trigger')
            rows.append(Course(r.key,tuple((a,b) for a,b,_,_ in selected),q))
        if len(rows)==before:absent.append(r.key)
    if any(x not in admitted for x in source_dependencies(s)):raise DiscoveryHold('collective source admission changed')
    return finish('COMPLETE_BOUNDED_COLLECTIVE_COURSES')


@dataclass(frozen=True)
class TriggerKey:
    rule: str
    target: str
    trigger: tuple[str, ...]


def verify_plan(plan,*,admitted,history_limits=None,lineage_limits=None):
    p=plan.derivation
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_COLLECTIVE_COURSES'
            or not p.reforms or plan.root!=p.search.root or plan.reforms!=p.reforms
            or any(x not in admitted for x in dependencies(p))
            or prepare(p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       node_budget=p.node_budget,course_budget=p.course_budget)!=p):
        raise DiscoveryHold('unadmitted or changed collective derivation')


def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    if type(p) is not Prepared or not warrant:raise DiscoveryHold('invalid collective reception')
    plan=Plan(p.search.root,p.reforms,warrant,p)
    verify_plan(plan,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    return plan
