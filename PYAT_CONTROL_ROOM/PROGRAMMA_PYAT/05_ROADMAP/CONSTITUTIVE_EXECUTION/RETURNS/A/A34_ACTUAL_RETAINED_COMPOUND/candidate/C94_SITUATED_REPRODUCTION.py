"""Derive bounded reproductive courses from situated practice and need relations.
No actual need, preference, bearer or realized course is inferred from a role.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat, digest
from C73_RELATIONAL_POSITIONS import Claim, PositionIntent, TerminalIntent, LineageTerminalIntent
from C93_SITUATED_OPPORTUNITIES import dependencies as opportunity_dependencies, verify as verify_opportunities, basis


@dataclass(frozen=True)
class Stage:
    alternatives: tuple[tuple[str,str], ...]  # template, claimant role
    first: int
    last: int
    warrant: str


@dataclass(frozen=True)
class Continuity:
    earlier: int
    later: int
    earlier_role: str
    later_role: str
    same: bool
    warrant: str  # independently warranted cross-practice bearer relation


@dataclass(frozen=True)
class Need:
    key: str
    bearer: str
    stages: tuple[Stage, ...]
    continuity: tuple[Continuity, ...]
    warrant: str  # independently warranted modeled reproductive need


@dataclass(frozen=True)
class Search:
    root: TerminalIntent | LineageTerminalIntent
    needs: tuple[Need, ...]
    warrant: str  # complete bounded need/course correspondence, not population coverage


@dataclass(frozen=True)
class Prepared:
    search: object
    claims: tuple[Claim, ...]
    absent: tuple[str, ...]
    visited: int
    node_budget: int
    course_budget: int
    state: str
    grade: str = 'DERIVED_BOUNDED_REPRODUCTIVE_COURSES__EXTERNAL_ADMISSION_REQUIRED'


def source_dependencies(s):
    if type(s) is not Search:
        from C99_INTERINSTITUTIONAL_REPRODUCTION import Search as JoinedSearch, source_dependencies as joined_dependencies
        if type(s) is JoinedSearch:return joined_dependencies(s)
        raise DiscoveryHold('unbound situated reproductive search')
    return (s,s.root,*opportunity_dependencies(s.root.derivation),*s.needs,
            *(x for n in s.needs for x in (*n.stages,*n.continuity)))


def dependencies(p):
    return (p,*source_dependencies(p.search),*p.claims)


def _course_paths(menus, continuity, visited, total, node_budget, course_budget):
    """Prune impossible prefixes while charging every original product leaf.

    Inputs are the validated stage menus in incumbent traversal order, with
    rows (tick, roles, activity). Neither denied nor unresolved access is
    filtered here. Only chronology and explicit bearer continuity prune.
    """
    if any(not menu for menu in menus):return (),visited,total,False
    n=len(menus)
    # Public prepare requires at least one stage. Preserve product's empty
    # tuple semantics nevertheless, including the two original budgets.
    if not n:
        if visited>=node_budget:return (),visited,total,True
        visited+=1
        if total>=course_budget:return (),visited,total,True
        return ((),),visited,total+1,False
    suffix=[1]*(n+1)
    for j in range(n-1,-1,-1):suffix[j]=min(node_budget+1,len(menus[j])*suffix[j+1])
    rows=tuple(tuple((tick,dict(roles),key) for tick,roles,key in menu) for menu in menus)
    checks=[[] for _ in menus]
    for c in continuity:checks[c.later].append(c)
    # Iterative depth-first traversal, same order as itertools.product.
    cursor=[0]*n;chosen=[None]*n;depth=0;paths=[];seen=set()
    while depth>=0:
        if cursor[depth]>=len(rows[depth]):
            cursor[depth]=0;depth-=1
            if depth>=0:cursor[depth]+=1
            continue
        if visited>=node_budget:return (),visited,total,True
        tick,roles,key=rows[depth][cursor[depth]]
        if ((depth and chosen[depth-1][0]>=tick) or
                any((chosen[c.earlier][1][c.earlier_role]==roles[c.later_role])!=c.same
                    for c in checks[depth])):
            block=suffix[depth+1]
            if block>node_budget-visited:return (),node_budget,total,True
            visited+=block;cursor[depth]+=1;continue
        chosen[depth]=(tick,roles,key)
        if depth+1<n:
            depth+=1;continue
        visited+=1
        path=tuple(x[2] for x in chosen)
        if path not in seen:
            if total>=course_budget:return (),visited,total,True
            seen.add(path);paths.append(path);total+=1
        cursor[depth]+=1
    return tuple(paths),visited,total,False


def prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,course_budget=4096):
    if type(s) is not Search:
        from C99_INTERINSTITUTIONAL_REPRODUCTION import Search as JoinedSearch, prepare as joined_prepare
        if type(s) is JoinedSearch:return joined_prepare(s,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,node_budget=node_budget,course_budget=course_budget)
        raise DiscoveryHold('unbound situated reproductive search')
    if (s not in admitted or not s.warrant or not s.needs
            or type(s.root) not in (TerminalIntent,LineageTerminalIntent)
            or not all(_nat(n) and n for n in (node_budget,course_budget))
            or any(x not in admitted for x in source_dependencies(s))):
        raise DiscoveryHold('unadmitted situated reproductive search')
    verify_opportunities(s.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    p=basis(s.root);templates={t.key:t for t in p.search.templates}
    if len({n.key for n in s.needs})!=len(s.needs):raise DiscoveryHold('duplicate situated need')
    menus=[]
    for n in s.needs:
        if type(n) is not Need or not n.key or not n.bearer or not n.warrant or not n.stages:
            raise DiscoveryHold('invalid situated need')
        stage_menus=[]
        for st in n.stages:
            if (type(st) is not Stage or not st.warrant or type(st.first) is not int or type(st.last) is not int
                    or st.first>st.last or not st.alternatives or len(set(st.alternatives))!=len(st.alternatives)
                    or any(t not in templates or r not in templates[t].roles for t,r in st.alternatives)):
                raise DiscoveryHold('invalid situated realization stage')
            # Retain known false/unknown access in the course inventory; actual Field adjudicates.
            stage_menus.append(tuple((a,o) for a,o in p.assignments if st.first<=a.tick<=st.last
                                     and any(a.template==t and dict(a.roles)[r]==n.bearer for t,r in st.alternatives)))
        if len(set(n.continuity))!=len(n.continuity) or any(type(c) is not Continuity or not c.warrant
                or not _nat(c.earlier) or not _nat(c.later) or not c.earlier<c.later<len(n.stages)
                or type(c.same) is not bool
                or any(c.earlier_role not in templates[t].roles for t,_ in n.stages[c.earlier].alternatives)
                or any(c.later_role not in templates[t].roles for t,_ in n.stages[c.later].alternatives)
                for c in n.continuity):raise DiscoveryHold('unbound cross-stage bearer continuity')
        menus.append(stage_menus)
    rows=[];absent=[];visited=0;courses=0;token=digest(s)
    def finish(state):
        return Prepared(s,tuple(rows) if state!='UNSEARCHED' else (),tuple(absent) if state!='UNSEARCHED' else (),
                        visited,node_budget,course_budget,state)
    for n,stage_menus in zip(s.needs,menus):
        stage_rows=tuple(tuple((a.tick,a.roles,o.key) for a,o in menu) for menu in stage_menus)
        alternatives,visited,courses,held=_course_paths(stage_rows,n.continuity,visited,courses,node_budget,course_budget)
        if held:return finish('UNSEARCHED')
        if not alternatives:absent.append(n.key)
        rows.append(Claim(n.key,n.bearer,tuple(alternatives),'derived independently warranted reproductive course: '+token+':'+digest(n)))
    if any(x not in admitted for x in source_dependencies(s)):raise DiscoveryHold('situated need admission changed')
    return finish('COMPLETE_BOUNDED_REPRODUCTIVE_COURSES')


def _verify(p,root,claims,*,admitted,history_limits=None,lineage_limits=None,joined_inventory=False):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES'
            or p.search.root!=root or p.claims!=claims or any(x not in admitted for x in dependencies(p))):
        raise DiscoveryHold('unadmitted or changed situated reproductive derivation')
    inventory=None
    if joined_inventory:
        from C99_INTERINSTITUTIONAL_REPRODUCTION import Search as JoinedSearch, _prepare_inventory
        joined_inventory=type(p.search) is JoinedSearch
    if joined_inventory:
        actual,inventory=_prepare_inventory(p.search,admitted=admitted,history_limits=history_limits,
                        lineage_limits=lineage_limits,node_budget=p.node_budget,course_budget=p.course_budget)
    else:
        actual=prepare(p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       node_budget=p.node_budget,course_budget=p.course_budget)
    if actual!=p:raise DiscoveryHold('unadmitted or changed situated reproductive derivation')
    return inventory


def verify(p,root,claims,*,admitted,history_limits=None,lineage_limits=None):
    _verify(p,root,claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)


def _verify_joined_inventory(p,root,claims,*,admitted,history_limits=None,lineage_limits=None):
    """Private same-operation derivation replay, never caller-supplied evidence."""
    return _verify(p,root,claims,admitted=admitted,history_limits=history_limits,
                   lineage_limits=lineage_limits,joined_inventory=True)


def receive(p,*,admitted,withdrawals,warrant,history_limits=None,lineage_limits=None):
    if type(p) is not Prepared or not warrant:raise DiscoveryHold('invalid reproductive position request')
    verify(p,p.search.root,p.claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    return PositionIntent(p.search.root,p.claims,withdrawals,warrant,p)
